# -*- coding: utf-8 -*-
from __future__ import print_function, division, unicode_literals

"""
PyMEL-free bilingual (EN / JP) UI for CageMVC Python deformer (Maya 2014 - 2027).

Usage:
    import ui_cageMVC as ui
    ui.UI_CageMVC()
"""

import os
import maya.cmds as cmds
import maya.mel as mel

OPT_LANG = "kaji_maya_ui_lang"

_TEXT = {
    "en": {
        "title": "Cage MVC Deformer",
        "how_title": "How to Use",
        "how_body": (
            "1. Select the closed cage mesh first.\n"
            "2. Shift-select the target mesh to deform last.\n"
            "3. Click 'Create cageDeformerMVC' and deform the cage mesh.\n"
            "   (Uses NumPy vectorization when available.)"
        ),
        "create": "Create cageDeformerMVC",
        "paint": "Paint Weights",
        "refresh": "Refresh",
        "lang_btn": "日本語",
        "select": "Select",
        "rebind": "Rebind Cage",
        "set_cage": "Set Selected as Cage",
        "delete": "Delete",
        "empty": "No cageDeformerMVC nodes in the current scene.",
        "warn_sel": "Select the cage mesh first, then Shift-select the target mesh last.",
        "warn_cage": "Select a polygon cage mesh transform or shape.",
        "warn_missing": "Could not load 'cageDeformerMVC.py'. Ensure it sits alongside ui_cageMVC.py or in MAYA_PLUG_IN_PATH.",
        "msg_created": "Created cageDeformerMVC: {0}",
        "msg_rebound": "Rebound rest cage for {0}",
        "menu_samples": "Samples",
        "confirm_sample": "Open sample scene '{0}'?\nUnsaved changes in the current scene will be lost.",
        "warn_no_sample": "Sample scene not found: {0}",
    },
    "ja": {
        "title": "Cage MVC Deformer",
        "how_title": "使い方",
        "how_body": (
            "1. 最初に閉じたケージメッシュを選択します。\n"
            "2. Shift キーを押しながら変形対象メッシュを選択します。\n"
            "3. 「cageDeformerMVC を作成」を押し、ケージを変形します。\n"
            "   （NumPy が利用可能な場合はベクトル化計算を使用します）"
        ),
        "create": "cageDeformerMVC を作成",
        "paint": "ウェイトペイント",
        "refresh": "更新",
        "lang_btn": "EN",
        "select": "選択",
        "rebind": "ケージ再バインド",
        "set_cage": "選択をケージに設定",
        "delete": "削除",
        "empty": "シーン内に cageDeformerMVC ノードがありません。",
        "warn_sel": "ケージメッシュを選択し、最後に変形対象メッシュを Shift+選択してください。",
        "warn_cage": "ケージにするポリゴンメッシュを選択してください。",
        "warn_missing": "'cageDeformerMVC.py' を読み込めませんでした。ui_cageMVC.py と同じフォルダまたは MAYA_PLUG_IN_PATH を確認してください。",
        "msg_created": "cageDeformerMVC を作成しました: {0}",
        "msg_rebound": "{0} のケージ初期形状を再バインドしました",
        "menu_samples": "サンプル",
        "confirm_sample": "サンプルシーン '{0}' を開きますか？\n現在のシーンの未保存の変更は失われます。",
        "warn_no_sample": "サンプルシーンが見つかりません: {0}",
    },
}


def _script_dir():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except Exception:
        return ""


def _get_lang():
    if cmds.optionVar(exists=OPT_LANG):
        val = cmds.optionVar(query=OPT_LANG)
        if val in _TEXT:
            return val
    try:
        if str(cmds.about(uiLanguage=True)).lower().startswith("ja"):
            return "ja"
    except Exception:
        pass
    return "en"


def _ensure_plugin_loaded(quiet=False):
    for c in ("cageDeformerMVC", "cageDeformerMVC.py"):
        try:
            if cmds.pluginInfo(c, query=True, loaded=True):
                return True
        except Exception:
            pass
    base = _script_dir()
    if base:
        root = os.path.dirname(base) if os.path.basename(base).lower() == str("scripts") else base
        for cand in (os.path.join(root, str("plug-ins"), str("cageDeformerMVC.py")),
                     os.path.join(base, str("cageDeformerMVC.py"))):
            if os.path.isfile(cand):
                try:
                    cmds.loadPlugin(cand, quiet=True)
                    return True
                except Exception as exc:
                    if not quiet:
                        cmds.warning(str(exc))
    try:
        cmds.loadPlugin("cageDeformerMVC", quiet=True)
        return True
    except Exception:
        pass
    if not quiet:
        cmds.warning(_TEXT[_get_lang()]["warn_missing"])
    return False


def _get_mesh_shape(node):
    if not node or not cmds.objExists(node):
        return None
    if cmds.nodeType(node) == "mesh":
        return node
    shapes = cmds.listRelatives(node, shapes=True, noIntermediate=True, type="mesh", fullPath=True) or []
    return shapes[0] if shapes else None


def _notify(msg):
    try:
        if not cmds.about(batch=True):
            cmds.inViewMessage(amg=msg, pos="topCenter", fade=True, fadeStayTime=1800)
    except Exception:
        pass
    print(msg)


def _safe_attr_ctrl(node, attr, label):
    plug = "{0}.{1}".format(node, attr)
    if cmds.objExists(plug):
        cmds.attrControlGrp(label=label, attribute=plug)


class UI_CageMVC(object):
    uiID = "CageMVC"
    title = "CageMVCPlugin"

    def __init__(self):
        self.lang = _get_lang()
        self._childLayout = None
        _ensure_plugin_loaded(quiet=True)
        if not cmds.about(batch=True):
            self._build_window()

    def _tr(self, key):
        return _TEXT[self.lang][key]

    def _build_window(self):
        if cmds.window(self.uiID, exists=True):
            cmds.deleteUI(self.uiID)
        win = cmds.window(self.uiID, title=self._tr("title"), menuBar=True, widthHeight=(430, 360), sizeable=True)
        self._build_samples_menu()

        root = cmds.columnLayout(adjustableColumn=True, rowSpacing=6, columnOffset=("both", 6))
        cmds.rowLayout(numberOfColumns=3, adjustableColumn=1)
        cmds.text(label="<b>Cage MVC Deformer</b>  (Python)", align="left")
        cmds.button(label=self._tr("refresh"), width=68, command=lambda _x: self.updateUI())
        cmds.button(label=self._tr("lang_btn"), width=68, command=lambda _x: self._toggle_lang())
        cmds.setParent("..")

        cmds.frameLayout(label=self._tr("how_title"), collapsable=True, collapse=True, marginWidth=6, marginHeight=4)
        cmds.text(label=self._tr("how_body"), align="left")
        cmds.setParent("..")

        cmds.rowLayout(numberOfColumns=2, columnWidth2=(210, 195))
        cmds.button(label=self._tr("create"), height=28, backgroundColor=(0.24, 0.42, 0.56), command=lambda _x: self.initPlugin())
        cmds.button(label=self._tr("paint"), height=28, command=lambda _x: self._paint_weights())
        cmds.setParent("..")

        cmds.separator(style="in")
        self._parentLayout = cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        self.createUISet()
        cmds.showWindow(win)

    def _toggle_lang(self):
        self.lang = "ja" if self.lang == "en" else "en"
        cmds.optionVar(stringValue=(OPT_LANG, self.lang))
        self._build_window()

    def _examples_dir(self):
        try:
            return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), str("examples"))
        except Exception:
            return ""

    def _build_samples_menu(self):
        ex_dir = self._examples_dir()
        if not ex_dir or not os.path.isdir(ex_dir):
            return
        files = sorted(f for f in os.listdir(ex_dir) if f.lower().endswith(".ma"))
        if not files:
            return
        cmds.menu(label=self._tr("menu_samples"), tearOff=True)
        for fname in files:
            cmds.menuItem(label=fname, command=lambda _x, fn=fname: self.loadSampleScene(fn))

    def loadSampleScene(self, filename=None, force=False):
        ex_dir = self._examples_dir()
        if not ex_dir or not os.path.isdir(ex_dir):
            cmds.warning(self._tr("warn_no_sample").format(filename or "examples/"))
            return None
        if filename is None:
            files = sorted(f for f in os.listdir(ex_dir) if f.lower().endswith(".ma"))
            if not files:
                cmds.warning(self._tr("warn_no_sample").format("*.ma"))
                return None
            filename = files[0]
        sample_path = os.path.join(ex_dir, str(filename))
        if not os.path.isfile(sample_path):
            cmds.warning(self._tr("warn_no_sample").format(sample_path))
            return None
        _ensure_plugin_loaded(quiet=True)
        if not force and not cmds.about(batch=True) and cmds.file(query=True, modified=True):
            res = cmds.confirmDialog(
                title=self._tr("title"),
                message=self._tr("confirm_sample").format(filename),
                button=["OK", "Cancel"],
                defaultButton="OK",
                cancelButton="Cancel",
                dismissString="Cancel",
            )
            if res != "OK":
                return None
        cmds.file(sample_path, open=True, force=True)
        if cmds.window(self.uiID, exists=True):
            self.updateUI()
        return sample_path

    def _paint_weights(self, target_node=None):
        deformer_types = ["cageDeformerMVC"]
        loaded_types = []
        for dt in deformer_types:
            try:
                if cmds.pluginInfo(dt, query=True, loaded=True) or cmds.pluginInfo(dt + ".py", query=True, loaded=True):
                    loaded_types.append(dt)
                    cmds.makePaintable(dt, "weights", attrType="multiFloat", shapeMode="deformer")
            except Exception:
                pass
        chosen_dtype, chosen_node = None, None
        sel = cmds.ls(selection=True, long=True) or []
        for s in sel:
            try:
                hist = cmds.listHistory(s, pruneDagObjects=True) or []
            except Exception:
                hist = []
            for h in hist:
                nt = cmds.nodeType(h)
                if nt in deformer_types:
                    chosen_dtype, chosen_node = nt, h
                    break
            if chosen_node:
                break
        if not chosen_node:
            candidates = []
            if target_node and cmds.objExists(target_node) and cmds.nodeType(target_node) in deformer_types:
                candidates.append((cmds.nodeType(target_node), target_node))
            for dt in loaded_types:
                for n in (cmds.ls(type=dt) or []):
                    candidates.append((dt, n))
            for dt, n in candidates:
                geoms = cmds.deformer(n, query=True, geometry=True) or []
                if geoms:
                    parents = cmds.listRelatives(geoms[0], parent=True, fullPath=True) or []
                    sel_target = parents[0] if parents else geoms[0]
                    cmds.select(sel_target, replace=True)
                    chosen_dtype, chosen_node = dt, n
                    break
        if cmds.about(batch=True):
            return chosen_node
        try:
            if mel.eval('exists "ArtPaintAttrToolOptions"'):
                mel.eval("ArtPaintAttrToolOptions;")
            else:
                mel.eval('artAttrToolScript 3 "";')
            if chosen_dtype and chosen_node:
                try:
                    mel.eval(
                        'if (!`exists "artSetToolAndSelectAttr"`) source "artAttrCreateMenuItems.mel"; '
                        'artSetToolAndSelectAttr("artAttrCtx", "{0}.{1}.weights");'.format(chosen_dtype, chosen_node)
                    )
                except Exception:
                    pass
        except Exception as exc:
            cmds.warning(str(exc))
        return chosen_node

    def createUISet(self):
        cmds.setParent(self._parentLayout)
        self._childLayout = cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        if not (cmds.pluginInfo("cageDeformerMVC", query=True, loaded=True) or cmds.pluginInfo("cageDeformerMVC.py", query=True, loaded=True)):
            cmds.text(label=self._tr("empty"), align="center", height=36)
            return
        nodes = cmds.ls(type="cageDeformerMVC") or []
        if not nodes:
            cmds.text(label=self._tr("empty"), align="center", height=36)
            return
        for node in nodes:
            cmds.frameLayout(label=node, collapsable=True, marginWidth=4, marginHeight=4)
            cmds.columnLayout(adjustableColumn=True, rowSpacing=3)
            cmds.rowLayout(numberOfColumns=4, columnWidth4=(60, 118, 145, 65))
            cmds.button(label=self._tr("select"), command=lambda _x, n=node: cmds.select(n, replace=True))
            cmds.button(label=self._tr("rebind"), command=lambda _x, n=node: self.rebindCage(n))
            cmds.button(label=self._tr("set_cage"), command=lambda _x, n=node: self.setCage(n))
            cmds.button(label=self._tr("delete"), backgroundColor=(0.52, 0.24, 0.24), command=lambda _x, n=node: self.deleteNode(n))
            cmds.setParent("..")
            _safe_attr_ctrl(node, "envelope", "Envelope")
            _safe_attr_ctrl(node, "worldMode", "World Mode")
            _safe_attr_ctrl(node, "blendMode", "Blend Mode")
            cmds.setParent("..")
            cmds.setParent("..")

    def initPlugin(self):
        if not _ensure_plugin_loaded():
            return None
        meshes = cmds.ls(selection=True, type="transform") or []
        if len(meshes) < 2:
            cmds.warning(self._tr("warn_sel"))
            return None
        cmds.undoInfo(openChunk=True)
        try:
            cmds.select(meshes[-1], replace=True)
            deformer = cmds.deformer(type="cageDeformerMVC")[0]
            cage_shape = _get_mesh_shape(meshes[-2])
            if cage_shape:
                cmds.connectAttr(cage_shape + ".worldMesh[0]", deformer + ".cageMesh", force=True)
            cmds.makePaintable("cageDeformerMVC", "weights", attrType="multiFloat", shapeMode="deformer")
            _notify(self._tr("msg_created").format(deformer))
            self.updateUI()
            return deformer
        finally:
            cmds.undoInfo(closeChunk=True)

    def setCage(self, node):
        sel = cmds.ls(selection=True) or []
        shape = _get_mesh_shape(sel[-1]) if sel else None
        if not shape:
            cmds.warning(self._tr("warn_cage"))
            return
        cmds.undoInfo(openChunk=True)
        try:
            cmds.connectAttr(shape + ".worldMesh[0]", node + ".cageMesh", force=True)
            if cmds.objExists(node + ".rebindCage"):
                plug = node + ".rebindCage"
                cmds.setAttr(plug, int(cmds.getAttr(plug)) + 1)
            self.updateUI()
        finally:
            cmds.undoInfo(closeChunk=True)

    def rebindCage(self, node):
        cmds.undoInfo(openChunk=True)
        try:
            if cmds.objExists(node + ".rebindCage"):
                plug = node + ".rebindCage"
                cmds.setAttr(plug, int(cmds.getAttr(plug)) + 1)
                cmds.dgdirty(node)
                _notify(self._tr("msg_rebound").format(node))
        finally:
            cmds.undoInfo(closeChunk=True)

    def deleteNode(self, node):
        if cmds.objExists(node):
            cmds.undoInfo(openChunk=True)
            try:
                cmds.delete(node)
            finally:
                cmds.undoInfo(closeChunk=True)
        self.updateUI()

    def updateUI(self):
        if cmds.about(batch=True) or not self._childLayout:
            return
        if cmds.columnLayout(self._childLayout, exists=True):
            cmds.deleteUI(self._childLayout)
        self.createUISet()


def show():
    return UI_CageMVC()
