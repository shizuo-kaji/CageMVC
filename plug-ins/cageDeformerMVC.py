# -*- coding: utf-8 -*-
from __future__ import print_function, division

"""
Cage deformer plugin for Autodesk Maya based on 3D Mean Value Coordinates
(Ju, Schaefer, Warren - SIGGRAPH 2005).

Compatible with Maya 2014 - 2027 (Python 2.7 and Python 3.x).
Uses vectorized NumPy when available, with a pure-Python math fallback.

Legacy usage:
    import maya.cmds as cmds
    cmds.loadPlugin("cageDeformerMVC")
    deformer = cmds.deformer(type="cageDeformerMVC")[0]
    cmds.connectAttr(cage_shape + ".worldMesh[0]", deformer + ".cageMesh")
"""

import math
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    np = None
    _HAS_NUMPY = False

ON = 0
OFF = 10


def _deformer_attr(name):
    """Resolve MPxDeformerNode / MPxGeometryFilter static attribute cross-version."""
    cvar = getattr(OpenMayaMPx, "cvar", None)
    if cvar is not None:
        for prefix in ("MPxGeometryFilter_", "MPxDeformerNode_"):
            attr = getattr(cvar, prefix + name, None)
            if isinstance(attr, OpenMaya.MObject):
                return attr
    for cls_name in ("MPxGeometryFilter", "MPxDeformerNode"):
        cls = getattr(OpenMayaMPx, cls_name, None)
        if cls is not None:
            attr = getattr(cls, name, None)
            if isinstance(attr, OpenMaya.MObject):
                return attr
    raise AttributeError("Could not resolve MObject attribute '{0}' on MPxDeformerNode/MPxGeometryFilter".format(name))


def _compute_mvc_numpy(pts, cage_pts, tris, eps=1e-8, face_eps=1e-7, chunk_size=1024):
    """Vectorized Ju-Schaefer-Warren 3D Mean Value Coordinates using NumPy."""
    P = np.asarray(pts, dtype=np.float64)
    Q = np.asarray(cage_pts, dtype=np.float64)
    T = np.asarray(tris, dtype=np.int64)
    n_pts = P.shape[0]
    n_cage = Q.shape[0]
    n_tri = T.shape[0]
    W = np.zeros((n_pts, n_cage), dtype=np.float64)
    if n_pts == 0 or n_cage == 0 or n_tri == 0:
        return W

    i0, i1, i2 = T[:, 0], T[:, 1], T[:, 2]
    for start in range(0, n_pts, chunk_size):
        end = min(start + chunk_size, n_pts)
        pc = P[start:end]  # (C, 3)
        C = end - start

        diff = Q[None, :, :] - pc[:, None, :]  # (C, Q, 3)
        d = np.linalg.norm(diff, axis=2)  # (C, Q)
        coinc = d < eps
        coinc_any = np.any(coinc, axis=1)

        d_safe = np.where(coinc, 1.0, d)
        u = diff / d_safe[:, :, None]  # (C, Q, 3)

        u0 = u[:, i0, :]  # (C, F, 3)
        u1 = u[:, i1, :]
        u2 = u[:, i2, :]
        d0 = d_safe[:, i0]  # (C, F)
        d1 = d_safe[:, i1]
        d2 = d_safe[:, i2]

        t0 = 2.0 * np.arctan2(np.linalg.norm(u1 - u2, axis=2), np.linalg.norm(u1 + u2, axis=2))
        t1 = 2.0 * np.arctan2(np.linalg.norm(u2 - u0, axis=2), np.linalg.norm(u2 + u0, axis=2))
        t2 = 2.0 * np.arctan2(np.linalg.norm(u0 - u1, axis=2), np.linalg.norm(u0 + u1, axis=2))
        h = 0.5 * (t0 + t1 + t2)

        on_face = (math.pi - h) < face_eps  # (C, F)

        sin_h = np.sin(h)
        st0 = np.sin(t0)
        st1 = np.sin(t1)
        st2 = np.sin(t2)

        denom0 = st1 * st2
        denom1 = st2 * st0
        denom2 = st0 * st1
        valid_denom = (np.abs(denom0) > 1e-15) & (np.abs(denom1) > 1e-15) & (np.abs(denom2) > 1e-15)

        c0 = np.where(valid_denom, (2.0 * sin_h * np.sin(h - t0)) / np.where(valid_denom, denom0, 1.0) - 1.0, 1.0)
        c1 = np.where(valid_denom, (2.0 * sin_h * np.sin(h - t1)) / np.where(valid_denom, denom1, 1.0) - 1.0, 1.0)
        c2 = np.where(valid_denom, (2.0 * sin_h * np.sin(h - t2)) / np.where(valid_denom, denom2, 1.0) - 1.0, 1.0)

        s0_sq = 1.0 - c0 * c0
        s1_sq = 1.0 - c1 * c1
        s2_sq = 1.0 - c2 * c2
        valid = valid_denom & (~on_face) & (s0_sq > 1e-16) & (s1_sq > 1e-16) & (s2_sq > 1e-16)

        det = np.einsum("cfi,cfi->cf", np.cross(u0, u1), u2)
        det_sign = np.where(det >= 0.0, 1.0, -1.0)

        s0 = det_sign * np.sqrt(np.maximum(s0_sq, 0.0))
        s1 = det_sign * np.sqrt(np.maximum(s1_sq, 0.0))
        s2 = det_sign * np.sqrt(np.maximum(s2_sq, 0.0))

        den_w0 = d0 * st1 * s2
        den_w1 = d1 * st2 * s0
        den_w2 = d2 * st0 * s1
        valid = valid & (np.abs(den_w0) > 1e-15) & (np.abs(den_w1) > 1e-15) & (np.abs(den_w2) > 1e-15)

        w0 = np.where(valid, (t0 - c1 * t2 - c2 * t1) / np.where(valid, den_w0, 1.0), 0.0)
        w1 = np.where(valid, (t1 - c2 * t0 - c0 * t2) / np.where(valid, den_w1, 1.0), 0.0)
        w2 = np.where(valid, (t2 - c0 * t1 - c1 * t0) / np.where(valid, den_w2, 1.0), 0.0)

        Wc = np.zeros((C, n_cage), dtype=np.float64)
        rows = np.arange(C)[:, None]
        np.add.at(Wc, (rows, i0[None, :]), w0)
        np.add.at(Wc, (rows, i1[None, :]), w1)
        np.add.at(Wc, (rows, i2[None, :]), w2)

        wsum = np.sum(Wc, axis=1)
        good_sum = np.abs(wsum) > 1e-15
        Wc[good_sum] /= wsum[good_sum, None]
        Wc[~good_sum] = 0.0
        valid_rows = good_sum.copy()

        # Override rows lying on a cage face
        on_face_any = np.any(on_face, axis=1)
        if np.any(on_face_any):
            for r in np.nonzero(on_face_any)[0]:
                if coinc_any[r]:
                    continue
                f = int(np.nonzero(on_face[r])[0][0])
                wl0 = st0[r, f] * d1[r, f] * d2[r, f]
                wl1 = st1[r, f] * d2[r, f] * d0[r, f]
                wl2 = st2[r, f] * d0[r, f] * d1[r, f]
                ws = wl0 + wl1 + wl2
                Wc[r, :] = 0.0
                if abs(ws) > 1e-15:
                    Wc[r, i0[f]] = wl0 / ws
                    Wc[r, i1[f]] = wl1 / ws
                    Wc[r, i2[f]] = wl2 / ws
                    valid_rows[r] = True
                else:
                    valid_rows[r] = False

        # Override rows coinciding with a cage vertex
        if np.any(coinc_any):
            for r in np.nonzero(coinc_any)[0]:
                v = int(np.nonzero(coinc[r])[0][0])
                Wc[r, :] = 0.0
                Wc[r, v] = 1.0
                valid_rows[r] = True

        # Leave degenerate zero-sum rows undeformed instead of collapsing to origin
        if not np.all(valid_rows):
            for r in np.nonzero(~valid_rows)[0]:
                Wc[r, :] = np.nan

        W[start:end] = Wc
    return W


def _compute_mvc_pure_python(pts, cage_pts, tris, eps=1e-8, face_eps=1e-7):
    """Pure-Python Ju-Schaefer-Warren 3D Mean Value Coordinates (no NumPy required)."""
    n_pts = len(pts)
    n_cage = len(cage_pts)
    W = [[0.0] * n_cage for _ in range(n_pts)]
    if n_pts == 0 or n_cage == 0 or not tris:
        return W

    for j in range(n_pts):
        px, py, pz = pts[j]
        d = [0.0] * n_cage
        u = [None] * n_cage
        coincident = -1
        for i in range(n_cage):
            qx, qy, qz = cage_pts[i]
            dx, dy, dz = qx - px, qy - py, qz - pz
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist < eps:
                coincident = i
                break
            d[i] = dist
            u[i] = (dx / dist, dy / dist, dz / dist)

        if coincident >= 0:
            W[j][coincident] = 1.0
            continue

        mu = [0.0] * n_cage
        on_face = False
        for i0, i1, i2 in tris:
            u0, u1, u2 = u[i0], u[i1], u[i2]
            t0 = 2.0 * math.atan2(
                math.sqrt((u1[0] - u2[0]) ** 2 + (u1[1] - u2[1]) ** 2 + (u1[2] - u2[2]) ** 2),
                math.sqrt((u1[0] + u2[0]) ** 2 + (u1[1] + u2[1]) ** 2 + (u1[2] + u2[2]) ** 2),
            )
            t1 = 2.0 * math.atan2(
                math.sqrt((u2[0] - u0[0]) ** 2 + (u2[1] - u0[1]) ** 2 + (u2[2] - u0[2]) ** 2),
                math.sqrt((u2[0] + u0[0]) ** 2 + (u2[1] + u0[1]) ** 2 + (u2[2] + u0[2]) ** 2),
            )
            t2 = 2.0 * math.atan2(
                math.sqrt((u0[0] - u1[0]) ** 2 + (u0[1] - u1[1]) ** 2 + (u0[2] - u1[2]) ** 2),
                math.sqrt((u0[0] + u1[0]) ** 2 + (u0[1] + u1[1]) ** 2 + (u0[2] + u1[2]) ** 2),
            )
            h = 0.5 * (t0 + t1 + t2)

            st0, st1, st2 = math.sin(t0), math.sin(t1), math.sin(t2)
            if math.pi - h < face_eps:
                wl0 = st0 * d[i1] * d[i2]
                wl1 = st1 * d[i2] * d[i0]
                wl2 = st2 * d[i0] * d[i1]
                ws = wl0 + wl1 + wl2
                row = [0.0] * n_cage
                if abs(ws) > 1e-15:
                    row[i0] = wl0 / ws
                    row[i1] = wl1 / ws
                    row[i2] = wl2 / ws
                W[j] = row
                on_face = True
                break

            d0, d1, d2 = st1 * st2, st2 * st0, st0 * st1
            if abs(d0) < 1e-15 or abs(d1) < 1e-15 or abs(d2) < 1e-15:
                continue
            sin_h = math.sin(h)
            c0 = (2.0 * sin_h * math.sin(h - t0)) / d0 - 1.0
            c1 = (2.0 * sin_h * math.sin(h - t1)) / d1 - 1.0
            c2 = (2.0 * sin_h * math.sin(h - t2)) / d2 - 1.0
            s0_sq, s1_sq, s2_sq = 1.0 - c0 * c0, 1.0 - c1 * c1, 1.0 - c2 * c2
            if s0_sq <= 1e-16 or s1_sq <= 1e-16 or s2_sq <= 1e-16:
                continue

            cx = u0[1] * u1[2] - u0[2] * u1[1]
            cy = u0[2] * u1[0] - u0[0] * u1[2]
            cz = u0[0] * u1[1] - u0[1] * u1[0]
            det = cx * u2[0] + cy * u2[1] + cz * u2[2]
            sgn = 1.0 if det >= 0.0 else -1.0
            s0 = sgn * math.sqrt(s0_sq)
            s1 = sgn * math.sqrt(s1_sq)
            s2 = sgn * math.sqrt(s2_sq)

            dw0 = d[i0] * st1 * s2
            dw1 = d[i1] * st2 * s0
            dw2 = d[i2] * st0 * s1
            if abs(dw0) < 1e-15 or abs(dw1) < 1e-15 or abs(dw2) < 1e-15:
                continue
            mu[i0] += (t0 - c1 * t2 - c2 * t1) / dw0
            mu[i1] += (t1 - c2 * t0 - c0 * t2) / dw1
            mu[i2] += (t2 - c0 * t1 - c1 * t0) / dw2

        if not on_face:
            smu = sum(mu)
            if abs(smu) > 1e-15:
                W[j] = [m / smu for m in mu]
            else:
                W[j] = None
    return W


def compute_mvc_weights(pts, cage_pts, tris, force_pure_python=False):
    """Compute 3D Mean Value Coordinates (NumPy accelerated when available)."""
    if _HAS_NUMPY and not force_pure_python:
        return _compute_mvc_numpy(pts, cage_pts, tris)
    return _compute_mvc_pure_python(pts, cage_pts, tris)


class CageDeformerNode(OpenMayaMPx.MPxDeformerNode):
    kPluginNodeId = OpenMaya.MTypeId(0x00000201)
    kPluginNodeName = "cageDeformerMVC"

    aCageMesh = OpenMaya.MObject()
    aBlendMode = OpenMaya.MObject()
    aWorldMode = OpenMaya.MObject()
    aReconstructCage = OpenMaya.MObject()
    aRebindCage = OpenMaya.MObject()
    aRestCagePoints = OpenMaya.MObject()
    aRestGeomMatrix = OpenMaya.MObject()

    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
        # Per-geometry instance state keyed by mIndex (never shared across meshes or nodes!)
        self._cache = {}
        self._reconstruct_gen = 1

    def deform(self, data, itGeo, localToWorldMatrix, mIndex):
        env_attr = _deformer_attr("envelope")
        env = data.inputValue(env_attr).asFloat()
        if env <= 0.0:
            return

        blend_mode = data.inputValue(CageDeformerNode.aBlendMode).asShort()
        if blend_mode == OFF:
            return

        cage_obj = data.inputValue(CageDeformerNode.aCageMesh).asMesh()
        if cage_obj.isNull():
            return

        world_mode = data.inputValue(CageDeformerNode.aWorldMode).asBool()
        rebind_val = data.inputValue(CageDeformerNode.aRebindCage).asInt()

        if not data.isClean(CageDeformerNode.aReconstructCage):
            self._reconstruct_gen += 1
            data.setClean(CageDeformerNode.aReconstructCage)

        cage_mesh = OpenMaya.MFnMesh(cage_obj)
        q_space = OpenMaya.MSpace.kWorld if world_mode else OpenMaya.MSpace.kObject
        q_mpts = OpenMaya.MPointArray()
        cage_mesh.getPoints(q_mpts, q_space)
        num_cage = q_mpts.length()
        tris = self._get_triangles(cage_mesh)
        num_tris = len(tris)
        if num_cage == 0 or num_tris == 0:
            return

        mpts = OpenMaya.MPointArray()
        itGeo.allPositions(mpts)
        num_pts = mpts.length()
        if num_pts == 0:
            return

        cache = self._cache.setdefault(
            mIndex,
            {
                "w": None,
                "init_num_cage_pts": -1,
                "init_num_tris": -1,
                "init_num_pts": -1,
                "prev_world_mode": None,
                "applied_gen": 0,
                "last_rebind": rebind_val,
                "bind_sig": None,
            },
        )
        cage_pts = [(q_mpts[i].x, q_mpts[i].y, q_mpts[i].z) for i in range(num_cage)]

        # Optional persisted restCagePoints / restGeomMatrix (enables undoable Rebind & posed-scene reopen)
        has_persisted_rest = False
        bind_cage_pts = cage_pts
        bind_l2w = localToWorldMatrix
        rest_sig = None
        try:
            o_rest = data.inputValue(CageDeformerNode.aRestCagePoints).data()
            if not o_rest.isNull():
                fn_rest = OpenMaya.MFnPointArrayData(o_rest)
                if fn_rest.length() == num_cage:
                    r_arr = fn_rest.array()
                    bind_cage_pts = [(r_arr[i].x, r_arr[i].y, r_arr[i].z) for i in range(num_cage)]
                    has_persisted_rest = True
                    rmat_sig = None
                    if world_mode:
                        try:
                            h_rmat = data.inputArrayValue(CageDeformerNode.aRestGeomMatrix)
                            h_rmat.jumpToElement(mIndex)
                            bind_l2w = h_rmat.inputValue().asMatrix()
                        except Exception:
                            bind_l2w = OpenMaya.MMatrix()
                        rmat_sig = tuple(bind_l2w(r, c) for r in range(4) for c in range(4))
                    rest_sig = (tuple(bind_cage_pts), rmat_sig)
        except Exception:
            has_persisted_rest = False

        rebind_req = rebind_val != cache["last_rebind"]
        need_rebuild = (
            cache["w"] is None
            or rebind_req
            or cache["applied_gen"] != self._reconstruct_gen
            or cache["init_num_cage_pts"] != num_cage
            or cache["init_num_tris"] != num_tris
            or cache["init_num_pts"] != num_pts
            or cache["prev_world_mode"] != world_mode
            or cache["bind_sig"] != rest_sig
        )

        if need_rebuild:
            if world_mode:
                world_pts = []
                for i in range(num_pts):
                    wp = mpts[i] * bind_l2w
                    world_pts.append((wp.x, wp.y, wp.z))
                pts_for_mvc = world_pts
            else:
                pts_for_mvc = [(mpts[i].x, mpts[i].y, mpts[i].z) for i in range(num_pts)]

            cache["w"] = compute_mvc_weights(pts_for_mvc, bind_cage_pts, tris)
            cache["init_num_cage_pts"] = num_cage
            cache["init_num_tris"] = num_tris
            cache["init_num_pts"] = num_pts
            cache["prev_world_mode"] = world_mode
            cache["applied_gen"] = self._reconstruct_gen
            cache["last_rebind"] = rebind_val
            cache["bind_sig"] = rest_sig

        # Read painted per-vertex weights * envelope
        v_weights = [env] * num_pts
        i = 0
        while not itGeo.isDone():
            v_weights[i] = env * self.weightValue(data, mIndex, itGeo.index())
            i += 1
            itGeo.next()

        # Runtime deformation (transform the few cage vertices to local space once when world_mode is on)
        if world_mode:
            w2l = localToWorldMatrix.inverse()
            local_cage = []
            for qx, qy, qz in cage_pts:
                lq = OpenMaya.MPoint(qx, qy, qz) * w2l
                local_cage.append((lq.x, lq.y, lq.z))
        else:
            local_cage = cage_pts

        w_cur = cache["w"]
        if _HAS_NUMPY and isinstance(w_cur, np.ndarray):
            Q = np.asarray(local_cage, dtype=np.float64)
            valid_mask = ~np.isnan(w_cur[:, 0]) if w_cur.shape[1] > 0 else np.zeros(num_pts, dtype=bool)
            w_safe = np.where(np.isnan(w_cur), 0.0, w_cur)
            deformed = w_safe.dot(Q)  # (N, 3) in target local space
            P = np.array([(mpts[i].x, mpts[i].y, mpts[i].z) for i in range(num_pts)], dtype=np.float64)
            env_w = np.asarray(v_weights, dtype=np.float64)[:, None] * valid_mask[:, None]
            out = P + (deformed - P) * env_w
            for i, (ox, oy, oz) in enumerate(out.tolist()):
                mpts.set(i, ox, oy, oz)
        else:
            for i in range(num_pts):
                wi = w_cur[i]
                if wi is None:
                    continue
                dx = 0.0
                dy = 0.0
                dz = 0.0
                for j in range(num_cage):
                    wj = wi[j]
                    if wj != 0.0:
                        qj = local_cage[j]
                        dx += wj * qj[0]
                        dy += wj * qj[1]
                        dz += wj * qj[2]
                wv = v_weights[i]
                mpts[i].x = mpts[i].x + (dx - mpts[i].x) * wv
                mpts[i].y = mpts[i].y + (dy - mpts[i].y) * wv
                mpts[i].z = mpts[i].z + (dz - mpts[i].z) * wv

        itGeo.setAllPositions(mpts)

    @staticmethod
    def _get_triangles(mesh):
        count = OpenMaya.MIntArray()
        tl = OpenMaya.MIntArray()
        mesh.getTriangles(count, tl)
        num = tl.length() // 3
        return [(tl[3 * i], tl[3 * i + 1], tl[3 * i + 2]) for i in range(num)]


def creator():
    return OpenMayaMPx.asMPxPtr(CageDeformerNode())


def initialize():
    outputGeom = _deformer_attr("outputGeom")

    tAttr = OpenMaya.MFnTypedAttribute()
    nAttr = OpenMaya.MFnNumericAttribute()
    eAttr = OpenMaya.MFnEnumAttribute()

    CageDeformerNode.aReconstructCage = nAttr.create("reconstructCage", "reconstructCage", OpenMaya.MFnNumericData.kBoolean, True)
    nAttr.setHidden(True)
    nAttr.setStorable(False)
    nAttr.setKeyable(False)
    CageDeformerNode.addAttribute(CageDeformerNode.aReconstructCage)

    CageDeformerNode.aRebindCage = nAttr.create("rebindCage", "rbc", OpenMaya.MFnNumericData.kInt, 0)
    nAttr.setStorable(False)
    nAttr.setKeyable(False)
    CageDeformerNode.addAttribute(CageDeformerNode.aRebindCage)
    CageDeformerNode.attributeAffects(CageDeformerNode.aRebindCage, outputGeom)

    CageDeformerNode.aCageMesh = tAttr.create("cageMesh", "cm", OpenMaya.MFnData.kMesh)
    tAttr.setStorable(False)
    CageDeformerNode.addAttribute(CageDeformerNode.aCageMesh)
    CageDeformerNode.attributeAffects(CageDeformerNode.aCageMesh, outputGeom)

    CageDeformerNode.aWorldMode = nAttr.create("worldMode", "wrldmd", OpenMaya.MFnNumericData.kBoolean, True)
    nAttr.setStorable(True)
    CageDeformerNode.addAttribute(CageDeformerNode.aWorldMode)
    CageDeformerNode.attributeAffects(CageDeformerNode.aWorldMode, outputGeom)
    CageDeformerNode.attributeAffects(CageDeformerNode.aWorldMode, CageDeformerNode.aReconstructCage)

    CageDeformerNode.aBlendMode = eAttr.create("blendMode", "bm", ON)
    eAttr.addField("MVC", ON)
    eAttr.addField("off", OFF)
    eAttr.setStorable(True)
    CageDeformerNode.addAttribute(CageDeformerNode.aBlendMode)
    CageDeformerNode.attributeAffects(CageDeformerNode.aBlendMode, outputGeom)

    CageDeformerNode.aRestCagePoints = tAttr.create("restCagePoints", "rcp", OpenMaya.MFnData.kPointArray)
    tAttr.setStorable(True)
    tAttr.setHidden(True)
    CageDeformerNode.addAttribute(CageDeformerNode.aRestCagePoints)
    CageDeformerNode.attributeAffects(CageDeformerNode.aRestCagePoints, outputGeom)
    CageDeformerNode.attributeAffects(CageDeformerNode.aRestCagePoints, CageDeformerNode.aReconstructCage)

    mAttr = OpenMaya.MFnMatrixAttribute()
    CageDeformerNode.aRestGeomMatrix = mAttr.create("restGeomMatrix", "rgm")
    mAttr.setArray(True)
    mAttr.setStorable(True)
    mAttr.setHidden(True)
    mAttr.setUsesArrayDataBuilder(True)
    CageDeformerNode.addAttribute(CageDeformerNode.aRestGeomMatrix)
    CageDeformerNode.attributeAffects(CageDeformerNode.aRestGeomMatrix, outputGeom)
    CageDeformerNode.attributeAffects(CageDeformerNode.aRestGeomMatrix, CageDeformerNode.aReconstructCage)


def initializePlugin(obj):
    plugin = OpenMayaMPx.MFnPlugin(obj, "Shizuo KAJI", "0.3", "Any")
    try:
        plugin.registerNode(
            CageDeformerNode.kPluginNodeName,
            CageDeformerNode.kPluginNodeId,
            creator,
            initialize,
            OpenMayaMPx.MPxNode.kDeformerNode,
        )
    except Exception:
        raise RuntimeError("Failed to register cageDeformerMVC node")
    OpenMaya.MGlobal.executeCommand("makePaintable -attrType multiFloat -sm deformer cageDeformerMVC weights;")


def uninitializePlugin(obj):
    plugin = OpenMayaMPx.MFnPlugin(obj)
    try:
        plugin.deregisterNode(CageDeformerNode.kPluginNodeId)
    except Exception:
        raise RuntimeError("Failed to deregister cageDeformerMVC node")
