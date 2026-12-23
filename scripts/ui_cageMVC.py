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
            "1. Select the closed cage mesh first, then Shift-select the target mesh last.\n"
            "2. Click 'Create cageDeformerMVC'.\n"
            "3. Click 'Edit Cage Vertices (F9)' (or press F9 / right-click cage -> Vertex)\n"
            "   and move/rotate/scale cage vertices to deform.\n"
            "   (In Object Mode [F8], moving the cage moves it rigidly when World Mode is ON,\n"
            "   or has no effect when World Mode is OFF.)"
        ),
        "create": "Create cageDeformerMVC",
        "paint": "Paint Weights",
        "gen_cage": "Generate Bounding Cage",
        "open_sample_btn": "Open Sample Scene",
        "refresh": "Refresh",
        "lang_btn": "日本語",
        "edit_cage": "Edit Cage Vertices (F9)",
        "cage_disp": "Cage Display",
        "sel_target": "Target",
        "select": "Select",
        "rebind": "Rebind",
        "reset_cage": "Reset Cage",
        "set_cage": "Set Cage",
        "paint_card": "Paint",
        "delete": "Delete",
        "empty": "No cageDeformerMVC nodes in the current scene.",
        "sel_none": "Selection: none (select cage -> target, or select 1 target mesh for Generate Cage)",
        "sel_one": "Selection: Target = {0} (click 'Generate Bounding Cage' or select cage first)",
        "sel_ready": "Ready: Cage = {0}  ->  Target = {1}",
        "card_conn": "Cage: {0}  ->  Target: {1}",
        "warn_sel": "Select the cage mesh first, then Shift-select the target mesh last.",
        "warn_sel_target_for_cage": "Select a polygon target mesh first to generate a bounding cage.",
        "warn_cage": "Select a polygon cage mesh transform or shape (not the deformed target itself).",
        "warn_no_cage": "No cage mesh is connected to {0}. Select a cage mesh and click 'Set Cage'.",
        "warn_no_target": "No target mesh is connected to {0}.",
        "warn_no_rest": "No stored rest cage points found on {0}. Click 'Rebind' first.",
        "warn_node_missing": "Node '{0}' no longer exists. Refreshing list.",
        "warn_disp_blocked": "Could not modify display overrides on '{0}' (locked or driven by a display layer).",
        "warn_missing": "Could not load 'cageDeformerMVC.py'. Ensure it sits alongside ui_cageMVC.py or in MAYA_PLUG_IN_PATH.",
        "msg_created": "Created cageDeformerMVC: {0}",
        "msg_cage_gen": "Generated cage '{0}' ({1}x{1}x{1}) for '{2}'.",
        "msg_cage_disp": "Cage '{0}' display mode: {1}",
        "msg_rebound": "Rebound rest cage for {0}",
        "msg_cage_reset": "Restored cage '{0}' to stored rest pose.",
        "msg_edit_cage": "Vertex mode enabled on '{0}'. Select and move/rotate/scale cage vertices.",
        "msg_sel_target": "Selected target mesh '{0}'.",
        "msg_sample_opened": "Opened sample '{0}'. Scrub timeline to view animation, or use Samples -> Unkey Sample Handles to pose freely.",
        "msg_keys_released": "Cleared animation keys on {0} sample handle(s) at frame {1}.",
        "menu_create": "CageMVC",
        "menu_samples": "Samples",
        "menu_unkey_sample": "Unkey Sample Handles (Free Pose)",
        "menu_help": "Help",
        "menu_help_guide": "Usage Guide...",
        "help_win_title": "Cage MVC Deformer - Usage Guide",
        "close": "Close",
        "help_detail": (
            "Cage MVC Deformer - Usage Guide\n"
            "===============================\n\n"
            "1. Creating the Deformer\n"
            "  - First select a closed polygon cage mesh surrounding the target.\n"
            "  - Shift-select the target mesh to deform last.\n"
            "  - Click 'Create cageDeformerMVC'.\n\n"
            "2. How to Deform (IMPORTANT)\n"
            "  - Click 'Edit Cage Vertices (F9)' on the deformer card, OR press F9\n"
            "    (right-click cage -> Vertex) to enter Component Mode on the cage.\n"
            "  - Select cage vertices and move (W), rotate (E), or scale (R) them.\n"
            "  - Moving the cage as a whole in Object Mode (F8) only moves the mesh rigidly\n"
            "    when World Mode is ON, and does nothing when World Mode is OFF\n"
            "    (object space reads local vertex tweaks only).\n"
            "  - You can also deform the cage mesh using clusters, lattices, or joints.\n\n"
            "3. Parameters\n"
            "  - Envelope: Overall blend factor (0 = rest pose, 1 = full deformation).\n"
            "  - World Mode: Evaluate cage points in world space (ON) or local object space (OFF).\n"
            "  - Blend Mode: Enable (MVC) or bypass (off) deformation.\n"
            "  - Rebind: Save the current cage pose in restCagePoints and recompute MVC weights (undoable).\n"
            "  - Reset Cage: Move cage vertices back to the stored restCagePoints.\n"
            "  - Set Cage: Connect the selected polygon mesh as the cage and rebind.\n\n"
            "4. Implementation & Caveats\n"
            "  - Uses NumPy vectorization automatically when NumPy is installed in Maya's Python;\n"
            "    otherwise falls back to a pure-Python implementation.\n"
            "  - Use 'Paint Weights' (or per-card 'Paint') to paint per-vertex deformer influence.\n"
            "  - Deformers created/rebound from this UI store restCagePoints and restGeomMatrix\n"
            "    so scenes saved in a deformed pose reopen cleanly and Rebind can be undone."
        ),
        "confirm_sample": "Open sample scene '{0}'?\nUnsaved changes in the current scene will be lost.",
        "warn_no_sample": "Sample scene not found: {0}",
    },
    "ja": {
        "title": "Cage MVC Deformer",
        "how_title": "使い方",
        "how_body": (
            "1. 閉じたケージメッシュを選択し、最後に変形対象メッシュを Shift+選択します。\n"
            "2. 「cageDeformerMVC を作成」をクリックします。\n"
            "3. 「ケージ頂点を編集 (F9)」を押すか（F9 キー / ケージ右クリック → 頂点）、\n"
            "   ケージの頂点を移動・回転・拡大縮小すると変形します。\n"
            "   （※ F8 のオブジェクトモードでは、World Mode ON で剛体移動、OFF では変化しません）"
        ),
        "create": "cageDeformerMVC を作成",
        "paint": "ウェイトペイント",
        "gen_cage": "簡易ケージ生成",
        "open_sample_btn": "サンプルシーンを開く",
        "refresh": "更新",
        "lang_btn": "EN",
        "edit_cage": "ケージ頂点を編集 (F9)",
        "cage_disp": "ケージ表示切替",
        "sel_target": "対象選択",
        "select": "選択",
        "rebind": "再バインド",
        "reset_cage": "初期形状へ",
        "set_cage": "ケージ設定",
        "paint_card": "ペイント",
        "delete": "削除",
        "empty": "シーン内に cageDeformerMVC ノードがありません。",
        "sel_none": "選択中: なし（ケージ → 対象の順に選択、または対象1つを選んで簡易ケージ生成）",
        "sel_one": "選択中: 対象 = {0}（「簡易ケージ生成」を押すか、先にケージを選択）",
        "sel_ready": "準備完了: ケージ = {0}  →  対象 = {1}",
        "card_conn": "ケージ: {0}  →  対象: {1}",
        "warn_sel": "ケージメッシュを選択し、最後に変形対象メッシュを Shift+選択してください。",
        "warn_sel_target_for_cage": "簡易ケージを作成する対象ポリゴンメッシュを選択してください。",
        "warn_cage": "ケージにするポリゴンメッシュを選択してください（変形対象自身は接続できません）。",
        "warn_no_cage": "{0} にケージメッシュが接続されていません。ケージを選択して「ケージ設定」を押してください。",
        "warn_no_target": "{0} に対象メッシュが接続されていません。",
        "warn_no_rest": "{0} に保存済みの初期ケージ座標がありません。先に「再バインド」を実行してください。",
        "warn_node_missing": "ノード '{0}' は存在しません。一覧を更新します。",
        "warn_disp_blocked": "'{0}' の表示オーバーライドを変更できませんでした（ロックまたはディスプレイレイヤー接続）。",
        "warn_missing": "'cageDeformerMVC.py' を読み込めませんでした。ui_cageMVC.py と同じフォルダまたは MAYA_PLUG_IN_PATH を確認してください。",
        "msg_created": "cageDeformerMVC を作成しました: {0}",
        "msg_cage_gen": "'{2}' 用の簡易ケージ '{0}' ({1}x{1}x{1}) を生成しました。",
        "msg_cage_disp": "ケージ '{0}' の表示モード: {1}",
        "msg_rebound": "{0} のケージ初期形状を再バインドしました",
        "msg_cage_reset": "ケージ '{0}' を保存済みの初期形状へ戻しました。",
        "msg_edit_cage": "'{0}' を頂点選択モードに切り替えました。頂点を選んで移動・回転・拡大縮小してください。",
        "msg_sel_target": "対象メッシュ '{0}' を選択しました。",
        "msg_sample_opened": "サンプル '{0}' を開きました。タイムラインでアニメーションを確認できます。自由に編集する場合は「サンプル → サンプルのキー解除」を使用してください。",
        "msg_keys_released": "フレーム {1} でサンプルハンドル {0} 個のキーを解除しました。",
        "menu_create": "CageMVC",
        "menu_samples": "サンプル",
        "menu_unkey_sample": "サンプルのキー解除（自由変形）",
        "menu_help": "ヘルプ",
        "menu_help_guide": "使い方ガイド...",
        "help_win_title": "Cage MVC Deformer - 使い方ガイド",
        "close": "閉じる",
        "help_detail": (
            "Cage MVC Deformer - 使い方ガイド\n"
            "================================\n\n"
            "1. デフォーマの作成\n"
            "  - 最初に変形対象を包む閉じたポリゴンケージメッシュを選択します。\n"
            "  - 最後に Shift キーを押しながら変形対象メッシュを選択します。\n"
            "  - 「cageDeformerMVC を作成」をクリックします。\n\n"
            "2. 変形操作の方法（重要）\n"
            "  - カード内の「ケージ頂点を編集 (F9)」ボタンを押すか、F9 キー\n"
            "    （ケージ右クリック → 頂点）で頂点コンポーネントモードに切り替えます。\n"
            "  - ケージの頂点を選んで移動 (W)・回転 (E)・拡大縮小 (R) すると対象が変形します。\n"
            "  - オブジェクトモード (F8) でケージ全体を移動した場合、World Mode ON では\n"
            "    剛体移動になり、OFF ではローカル頂点移動のみ参照するため変形しません。\n"
            "  - ケージにクラスター、ラティス、ジョイント等を設定して変形することもできます。\n\n"
            "3. 主なパラメータ\n"
            "  - Envelope: 全体の適用率（0 = 元形状、1 = 最大変形）。\n"
            "  - World Mode: ワールド空間 (ON) またはローカル空間 (OFF) で評価します。\n"
            "  - Blend Mode: 変形の有効 (MVC) / 無効 (off) を切り替えます。\n"
            "  - 再バインド: 現在のケージ形状を restCagePoints に保存し MVC ウェイトを再計算します（Ctrl+Z 対応）。\n"
            "  - 初期形状へ: ケージ頂点を保存済みの restCagePoints に戻します。\n"
            "  - ケージ設定: 選択中のポリゴンメッシュをケージに接続して再バインドします。\n\n"
            "4. 実装と注意点\n"
            "  - Maya の Python に NumPy があればベクトル化計算を自動で使用し、\n"
            "    なければ純粋 Python 実装で動作します。\n"
            "  - 「ウェイトペイント」（または各カードの「ペイント」）で頂点ごとの影響度を塗ることができます。\n"
            "  - UI から作成・再バインドしたノードは restCagePoints / restGeomMatrix をシーン内に保持します。"
        ),
        "confirm_sample": "サンプルシーン '{0}' を開きますか？\n現在のシーンの未保存の変更は失われます。",
        "warn_no_sample": "サンプルシーンが見つかりません: {0}",
    },
}

_ANN = {
    "en": {
        "refresh": "Reload the list of cageDeformerMVC nodes in the current scene.",
        "lang_btn": "Switch UI language between English and Japanese.",
        "help_btn": "Open the detailed usage and parameter guide.",
        "create": "Create a cageDeformerMVC node (select closed cage mesh first, then Shift-select target mesh).",
        "paint": "Open the Paint Attributes tool for the deformer's per-vertex weights.",
        "gen_cage": "Generate an X-Ray bounding-box cage around the selected mesh and select [cage, target].",
        "cage_div": "Subdivisions along X/Y/Z for the generated bounding cage.",
        "open_sample_btn": "Open the bundled sample scene to try this deformer.",
        "edit_cage": "Switch the connected cage mesh to Vertex Component Mode (F9) with the Move tool active.",
        "cage_disp": "Cycle connected cage display between X-Ray, Wireframe, and Solid.",
        "sel_target": "Switch back to Object Mode (F8) and select the deformed target mesh.",
        "select": "Select this deformer node in Maya.",
        "rebind": "Store the current cage pose in restCagePoints and recompute MVC weights (undoable).",
        "reset_cage": "Move the cage vertices back to the stored restCagePoints pose.",
        "set_cage": "Connect the selected polygon mesh as this deformer's cage mesh and rebind (target itself is excluded).",
        "paint_card": "Open the Paint Attributes tool specifically for this deformer node.",
        "delete": "Delete this deformer node from the scene.",
        "envelope": "Global blend weight of the deformer (0 = rest pose, 1 = full deformation).",
        "worldMode": "ON: evaluate cage in world space. OFF: local object space (moving cage transform has no effect).",
        "blendMode": "Enable (MVC) or bypass (off) Mean Value Coordinates deformation.",
    },
    "ja": {
        "refresh": "シーン内の cageDeformerMVC ノード一覧を更新します。",
        "lang_btn": "UI 表示言語を英語 / 日本語で切り替えます。",
        "help_btn": "詳しい使い方とパラメータ解説ウィンドウを開きます。",
        "create": "cageDeformerMVC ノードを作成します（閉じたケージ → 対象メッシュの順に選択）。",
        "paint": "対象メッシュのデフォーマウェイトをペイントするツールを開きます。",
        "gen_cage": "選択メッシュを囲む X-Ray 表示の簡易ケージを作成し、[ケージ, 対象] を選択します。",
        "cage_div": "簡易ケージの X/Y/Z 分割数。",
        "open_sample_btn": "同梱のサンプルシーンを開きます。",
        "edit_cage": "接続されたケージメッシュを頂点コンポーネントモード (F9) にして移動ツールに切り替えます。",
        "cage_disp": "接続ケージの表示を X-Ray / ワイヤーフレーム / ソリッドで切り替えます。",
        "sel_target": "オブジェクトモード (F8) に戻って変形対象メッシュを選択します。",
        "select": "このデフォーマノードを選択します。",
        "rebind": "現在のケージ頂点位置を restCagePoints に保存して再バインドします（Ctrl+Z で戻せます）。",
        "reset_cage": "ケージ頂点を保存済みの初期形状（restCagePoints）へ戻します。",
        "set_cage": "選択中のポリゴンメッシュをケージに接続して再バインドします（対象自身は除外）。",
        "paint_card": "このデフォーマノードのウェイトペイントツールを開きます。",
        "delete": "このデフォーマノードをシーンから削除します。",
        "envelope": "デフォーマ全体の適用率（0 = 変形なし、1 = 最大変形）。",
        "worldMode": "ON: ワールド空間で評価。OFF: ローカル空間（ケージ全体のトランスフォーム移動は反映されません）。",
        "blendMode": "Mean Value Coordinates 変形の有効 (MVC) / 無効 (off) を切り替えます。",
    },
}

_LBL = {
    "en": {
        "cage_div": "Divisions",
        "envelope": "Envelope",
        "worldMode": "World Mode",
        "blendMode": "Enable / Off",
    },
    "ja": {
        "cage_div": "分割数",
        "envelope": "エンベロープ",
        "worldMode": "ワールド空間",
        "blendMode": "有効 / 無効",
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
    if not node:
        return None
    if "." in node:
        node = (cmds.ls(node, long=True, objectsOnly=True) or [node.split(".", 1)[0]])[0]
    if not cmds.objExists(node):
        return None
    if cmds.nodeType(node) == "mesh":
        return node
    shapes = cmds.listRelatives(node, shapes=True, noIntermediate=True, type="mesh", fullPath=True) or []
    return shapes[0] if shapes else None


def _set_if_free(plug, value):
    if not cmds.objExists(plug):
        return False
    try:
        if not cmds.getAttr(plug, settable=True):
            return False
        cmds.setAttr(plug, value)
        return True
    except Exception:
        return False


def _store_rest_cage(node, cage_shape=None):
    if not node or not cmds.objExists(node):
        return False
    ok = False
    if cmds.objExists(node + ".restCagePoints"):
        if not cage_shape:
            conns = cmds.listConnections(node + ".cageMesh", source=True, destination=False, shapes=True) or []
            cage_shape = _get_mesh_shape(conns[0]) if conns else None
        if cage_shape and cmds.objExists(cage_shape):
            n = int(cmds.polyEvaluate(cage_shape, vertex=True) or 0)
            if n > 0:
                is_world = True
                if cmds.objExists(node + ".worldMode"):
                    try:
                        is_world = bool(cmds.getAttr(node + ".worldMode"))
                    except Exception:
                        is_world = True
                flat = cmds.xform("{0}.vtx[0:{1}]".format(cage_shape, n - 1), q=True, ws=is_world, os=not is_world, t=True)
                pts = [(flat[i], flat[i + 1], flat[i + 2], 1.0) for i in range(0, len(flat), 3)]
                cmds.setAttr(node + ".restCagePoints", len(pts), *pts, type="pointArray")
                ok = True
    if cmds.objExists(node + ".restGeomMatrix"):
        geoms = cmds.deformer(node, query=True, geometry=True) or []
        for idx, g in enumerate(geoms):
            parents = cmds.listRelatives(g, parent=True, fullPath=True) or []
            tr = parents[0] if parents else g
            if cmds.objExists(tr + ".worldMatrix[0]"):
                mat = cmds.getAttr(tr + ".worldMatrix[0]")
                cmds.setAttr("{0}.restGeomMatrix[{1}]".format(node, idx), mat, type="matrix")
    return ok


def _notify(msg):
    try:
        if not cmds.about(batch=True):
            cmds.inViewMessage(amg=msg, pos="topCenter", fade=True, fadeStayTime=1800)
    except Exception:
        pass
    print(msg)


def _safe_attr_ctrl(node, attr, label, ann=""):
    plug = "{0}.{1}".format(node, attr)
    if cmds.objExists(plug):
        if ann:
            cmds.attrControlGrp(label=label, attribute=plug, annotation=ann)
        else:
            cmds.attrControlGrp(label=label, attribute=plug)


class UI_CageMVC(object):
    uiID = "CageMVC"
    title = "CageMVCPlugin"

    def __init__(self):
        self.lang = _get_lang()
        self._childLayout = None
        self._how_collapsed = False
        self._sel_status_ctrl = None
        self._cage_div_menu = None
        self._refresh_pending = False
        self._lang_pending = False
        self._collapsed_cards = {}
        self._cards = {}
        _ensure_plugin_loaded(quiet=True)
        if not cmds.about(batch=True):
            self._build_window()

    def _require_node(self, node):
        if not node or not cmds.objExists(node):
            cmds.warning(self._tr("warn_node_missing").format(node))
            self.updateUI()
            return False
        return True

    def _resolve_create_selection(self):
        meshes = [m for m in (cmds.ls(selection=True, type="transform", long=True) or []) if _get_mesh_shape(m)]
        if not meshes:
            return None, None, "none"
        if len(meshes) == 1:
            return None, meshes[0], "one"
        return meshes[-2], meshes[-1], "ready"

    def _tr(self, key):
        return _TEXT[self.lang][key]

    def _ann(self, key):
        return _ANN[self.lang][key]

    def _lbl(self, key):
        return _LBL[self.lang][key]

    def getHelpText(self):
        return self._tr("help_detail")

    def showHelp(self):
        text = self.getHelpText()
        if cmds.about(batch=True):
            return text
        help_id = self.uiID + "HelpWin"
        if cmds.window(help_id, exists=True):
            cmds.deleteUI(help_id)
        win = cmds.window(help_id, title=self._tr("help_win_title"), widthHeight=(560, 480), sizeable=True)
        form = cmds.formLayout(numberOfDivisions=100)
        sf = cmds.scrollField(editable=False, wordWrap=True, text=text)
        btn = cmds.button(
            label=self._tr("close"),
            height=26,
            command=lambda _x, wid=help_id: cmds.deleteUI(wid) if cmds.window(wid, exists=True) else None,
        )
        cmds.formLayout(
            form,
            edit=True,
            attachForm=[
                (sf, "top", 6), (sf, "left", 6), (sf, "right", 6),
                (btn, "left", 6), (btn, "right", 6), (btn, "bottom", 6),
            ],
            attachControl=[(sf, "bottom", 6, btn)],
        )
        cmds.showWindow(win)
        return text

    def _build_window(self):
        if cmds.window(self.uiID, exists=True):
            cmds.deleteUI(self.uiID)
        win = cmds.window(self.uiID, title=self._tr("title"), menuBar=True, widthHeight=(460, 540), sizeable=True)
        cmds.menu(label=self._tr("menu_create"), tearOff=True)
        cmds.menuItem(label="cageDeformerMVC", annotation=self._ann("create"), command=lambda _x: self.initPlugin())
        self._build_samples_menu()
        cmds.menu(label=self._tr("menu_help"), helpMenu=True, tearOff=True)
        cmds.menuItem(label=self._tr("menu_help_guide"), annotation=self._ann("help_btn"), command=lambda _x: self.showHelp())

        self._root = cmds.formLayout(numberOfDivisions=100)
        self._header = cmds.columnLayout(adjustableColumn=True, rowSpacing=4)

        cmds.rowLayout(numberOfColumns=4, adjustableColumn=1, columnAttach=[(1, "both", 2), (2, "both", 2), (3, "both", 2), (4, "both", 2)])
        cmds.text(label="<b>Cage MVC Deformer</b>  (Python)", align="left")
        cmds.button(label=self._tr("refresh"), width=68, annotation=self._ann("refresh"), command=lambda _x: self.updateUI())
        cmds.button(label=self._tr("lang_btn"), width=60, annotation=self._ann("lang_btn"), command=lambda _x: self._toggle_lang())
        cmds.button(label="?", width=28, annotation=self._ann("help_btn"), command=lambda _x: self.showHelp())
        cmds.setParent("..")

        cmds.frameLayout(
            label=self._tr("how_title"),
            collapsable=True,
            collapse=self._how_collapsed,
            collapseCommand=lambda: setattr(self, "_how_collapsed", True),
            expandCommand=lambda: setattr(self, "_how_collapsed", False),
            marginWidth=6,
            marginHeight=4,
        )
        cmds.text(label=self._tr("how_body"), align="left")
        cmds.setParent("..")

        self._sel_status_ctrl = cmds.text(label="", align="left")
        self.updateSelectionStatus()

        cmds.rowLayout(numberOfColumns=2, adjustableColumn=1, columnWidth2=(270, 155))
        cmds.button(label=self._tr("gen_cage"), height=24, annotation=self._ann("gen_cage"), command=lambda _x: self.createBoundingCage())
        self._cage_div_menu = cmds.optionMenu(label=self._lbl("cage_div"), annotation=self._ann("cage_div"))
        cmds.menuItem(label="1x1x1")
        cmds.menuItem(label="2x2x2")
        cmds.menuItem(label="3x3x3")
        cmds.optionMenu(self._cage_div_menu, edit=True, select=2)
        cmds.setParent("..")

        cmds.rowLayout(numberOfColumns=2, adjustableColumn=1, columnWidth2=(215, 205))
        cmds.button(
            label=self._tr("create"),
            height=28,
            backgroundColor=(0.24, 0.42, 0.56),
            annotation=self._ann("create"),
            command=lambda _x: self.initPlugin(),
        )
        cmds.button(label=self._tr("paint"), height=28, annotation=self._ann("paint"), command=lambda _x: self._paint_weights())
        cmds.setParent("..")

        cmds.separator(style="in", height=8)
        cmds.setParent(self._root)

        self._scroll = cmds.scrollLayout(childResizable=True, horizontalScrollBarThickness=0)
        self._parentLayout = cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        self.createUISet()

        cmds.formLayout(
            self._root,
            edit=True,
            attachForm=[
                (self._header, "top", 6), (self._header, "left", 6), (self._header, "right", 6),
                (self._scroll, "left", 4), (self._scroll, "right", 4), (self._scroll, "bottom", 6),
            ],
            attachControl=[(self._scroll, "top", 4, self._header)],
        )
        if not cmds.about(batch=True):
            for ev, cb in (
                ("SelectionChanged", lambda: self._on_selection_changed()),
                ("SceneOpened", lambda: self._on_scene_changed()),
                ("NewSceneOpened", lambda: self._on_scene_changed()),
                ("Undo", lambda: self.updateUI()),
                ("Redo", lambda: self.updateUI()),
                ("NameChanged", lambda: self.updateUI()),
            ):
                try:
                    cmds.scriptJob(event=[ev, cb], parent=win, protected=True)
                except Exception:
                    pass
        cmds.showWindow(win)

    def _on_selection_changed(self):
        self.updateSelectionStatus()
        self._sync_cards()

    def _sync_cards(self):
        if cmds.about(batch=True) or not self._cards:
            return
        active = set()
        for s in cmds.ls(selection=True, long=True, objectsOnly=True) or []:
            try:
                near = (cmds.listHistory(s, pruneDagObjects=True) or []) + (cmds.listHistory(s, future=True, pruneDagObjects=True) or [])
            except Exception:
                near = []
            for h in near:
                if cmds.objExists(h) and cmds.nodeType(h) == "cageDeformerMVC":
                    active.add(h)
        if active:
            for node, frame in self._cards.items():
                if cmds.frameLayout(frame, exists=True):
                    col = node not in active
                    cmds.frameLayout(frame, edit=True, collapse=col)
                    self._collapsed_cards[node] = col

    def _on_scene_changed(self):
        self.updateSelectionStatus()
        self.updateUI()

    def updateSelectionStatus(self):
        cage, target, state = self._resolve_create_selection()
        if state == "none":
            msg = self._tr("sel_none")
        elif state == "one":
            msg = self._tr("sel_one").format(target.rsplit("|", 1)[-1])
        else:
            msg = self._tr("sel_ready").format(cage.rsplit("|", 1)[-1], target.rsplit("|", 1)[-1])
        if not cmds.about(batch=True) and self._sel_status_ctrl:
            try:
                if cmds.text(self._sel_status_ctrl, exists=True):
                    cmds.text(self._sel_status_ctrl, edit=True, label=msg)
            except Exception:
                pass
        return msg

    def _has_samples(self):
        ex_dir = self._examples_dir()
        if not ex_dir or not os.path.isdir(ex_dir):
            return False
        return any(f.lower().endswith(".ma") for f in os.listdir(ex_dir))

    def _toggle_lang(self):
        self.lang = "ja" if self.lang == "en" else "en"
        cmds.optionVar(stringValue=(OPT_LANG, self.lang))
        if cmds.about(batch=True) or getattr(self, "_lang_pending", False):
            return
        self._lang_pending = True
        cmds.evalDeferred(self._rebuild_lang_now, lowestPriority=True)

    def _rebuild_lang_now(self):
        self._lang_pending = False
        self._build_window()
        if cmds.window(self.uiID + "HelpWin", exists=True):
            self.showHelp()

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
        cmds.menuItem(divider=True)
        cmds.menuItem(label=self._tr("menu_unkey_sample"), command=lambda _x: self.releaseSampleKeys())

    def releaseSampleKeys(self):
        handles = []
        for n in (cmds.ls(type="cageDeformerMVC") or []):
            c = self._get_cage_transform(n)
            if c:
                handles.append(c)
        for n in (cmds.ls(type="transform") or []):
            short = n.rsplit("|", 1)[-1]
            if short.endswith("_Handle") or "Cage_Handle" in short or short.endswith("_cage"):
                if n not in handles:
                    handles.append(n)
        handles = [h for h in handles if cmds.objExists(h)]
        if not handles:
            return 0
        t0 = cmds.playbackOptions(query=True, minTime=True)
        cmds.undoInfo(openChunk=True)
        try:
            cmds.currentTime(t0)
            cmds.cutKey(handles, clear=True)
            cmds.select(handles[0], replace=True)
        finally:
            cmds.undoInfo(closeChunk=True)
        _notify(self._tr("msg_keys_released").format(len(handles), t0))
        return len(handles)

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
        if not cmds.about(batch=True):
            ns = cmds.ls(type="cageDeformerMVC") or []
            if ns:
                cage_tr = self._get_cage_transform(ns[0])
                if cage_tr:
                    try:
                        cmds.select(cage_tr, replace=True)
                        cmds.setToolTo("Move")
                    except Exception:
                        pass
            _notify(self._tr("msg_sample_opened").format(filename))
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
        if target_node and cmds.objExists(target_node) and cmds.nodeType(target_node) in deformer_types:
            geoms = cmds.deformer(target_node, query=True, geometry=True) or []
            if geoms:
                parents = cmds.listRelatives(geoms[0], parent=True, fullPath=True) or []
                cmds.select(parents[0] if parents else geoms[0], replace=True)
            chosen_dtype, chosen_node = cmds.nodeType(target_node), target_node
        if not chosen_node:
            sel = cmds.ls(selection=True, long=True, objectsOnly=True) or []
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

    def _get_cage_transform(self, node):
        if not node or not cmds.objExists(node):
            return None
        conns = cmds.listConnections(node + ".cageMesh", source=True, destination=False, shapes=True) or []
        if not conns:
            return None
        if cmds.nodeType(conns[0]) == "mesh":
            parents = cmds.listRelatives(conns[0], parent=True, fullPath=True) or []
            return parents[0] if parents else conns[0]
        return (cmds.ls(conns[0], long=True) or [conns[0]])[0]

    def _get_target_transform(self, node):
        if not node or not cmds.objExists(node):
            return None
        geoms = cmds.deformer(node, query=True, geometry=True) or []
        if not geoms:
            return None
        if cmds.nodeType(geoms[0]) == "transform":
            return (cmds.ls(geoms[0], long=True) or [geoms[0]])[0]
        parents = cmds.listRelatives(geoms[0], parent=True, fullPath=True) or []
        return parents[0] if parents else geoms[0]

    def createUISet(self):
        cmds.setParent(self._parentLayout)
        self._cards = {}
        self._childLayout = cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        if not (cmds.pluginInfo("cageDeformerMVC", query=True, loaded=True) or cmds.pluginInfo("cageDeformerMVC.py", query=True, loaded=True)):
            cmds.text(label=self._tr("empty"), align="center", height=36)
            if self._has_samples():
                cmds.button(label=self._tr("open_sample_btn"), height=26, annotation=self._ann("open_sample_btn"), command=lambda _x: self.loadSampleScene())
            return
        nodes = cmds.ls(type="cageDeformerMVC") or []
        if not nodes:
            cmds.text(label=self._tr("empty"), align="center", height=36)
            if self._has_samples():
                cmds.button(label=self._tr("open_sample_btn"), height=26, annotation=self._ann("open_sample_btn"), command=lambda _x: self.loadSampleScene())
            return
        for node in nodes:
            is_col = self._collapsed_cards.get(node, False)
            card = cmds.frameLayout(
                label=node,
                collapsable=True,
                collapse=is_col,
                collapseCommand=lambda n=node: self._collapsed_cards.__setitem__(n, True),
                expandCommand=lambda n=node: self._collapsed_cards.__setitem__(n, False),
                marginWidth=4,
                marginHeight=4,
            )
            self._cards[node] = card
            cmds.columnLayout(adjustableColumn=True, rowSpacing=3)
            cage_tr = self._get_cage_transform(node)
            tgt_tr = self._get_target_transform(node)
            cage_lbl = cage_tr.rsplit("|", 1)[-1] if cage_tr else "-"
            tgt_lbl = tgt_tr.rsplit("|", 1)[-1] if tgt_tr else "-"
            cmds.text(label=self._tr("card_conn").format(cage_lbl, tgt_lbl), align="left")
            cmds.rowLayout(numberOfColumns=2, adjustableColumn=1, columnWidth2=(270, 140))
            cmds.button(
                label=self._tr("edit_cage"),
                height=26,
                backgroundColor=(0.22, 0.48, 0.42),
                annotation=self._ann("edit_cage"),
                command=lambda _x, n=node: self.editCageVertices(n),
            )
            cmds.button(
                label=self._tr("cage_disp"),
                height=26,
                annotation=self._ann("cage_disp"),
                command=lambda _x, n=node: self.toggleCageDisplay(n),
            )
            cmds.setParent("..")
            cmds.rowLayout(numberOfColumns=6, columnWidth6=(56, 48, 70, 76, 84, 54))
            cmds.button(label=self._tr("sel_target"), annotation=self._ann("sel_target"), command=lambda _x, n=node: self.selectTargetMesh(n))
            cmds.button(label=self._tr("select"), annotation=self._ann("select"), command=lambda _x, n=node: cmds.select(n, replace=True) if self._require_node(n) else None)
            cmds.button(label=self._tr("rebind"), annotation=self._ann("rebind"), command=lambda _x, n=node: self.rebindCage(n))
            cmds.button(label=self._tr("reset_cage"), annotation=self._ann("reset_cage"), command=lambda _x, n=node: self.resetCageToRest(n))
            cmds.button(label=self._tr("set_cage"), annotation=self._ann("set_cage"), command=lambda _x, n=node: self.setCage(n))
            cmds.button(label=self._tr("delete"), backgroundColor=(0.52, 0.24, 0.24), annotation=self._ann("delete"), command=lambda _x, n=node: self.deleteNode(n))
            cmds.setParent("..")
            cmds.button(label=self._tr("paint_card"), height=22, annotation=self._ann("paint_card"), command=lambda _x, n=node: self._paint_weights(target_node=n) if self._require_node(n) else None)
            _safe_attr_ctrl(node, "envelope", self._lbl("envelope"), self._ann("envelope"))
            _safe_attr_ctrl(node, "worldMode", self._lbl("worldMode"), self._ann("worldMode"))
            _safe_attr_ctrl(node, "blendMode", self._lbl("blendMode"), self._ann("blendMode"))
            cmds.setParent("..")
            cmds.setParent("..")

    def createBoundingCage(self, divisions=None, padding=0.12):
        meshes = [m for m in (cmds.ls(selection=True, type="transform", long=True) or []) if _get_mesh_shape(m)]
        if not meshes:
            cmds.warning(self._tr("warn_sel_target_for_cage"))
            return None
        target = meshes[-1]
        if divisions is None:
            divisions = 2
            if not cmds.about(batch=True) and self._cage_div_menu:
                try:
                    if cmds.optionMenu(self._cage_div_menu, exists=True):
                        val = cmds.optionMenu(self._cage_div_menu, query=True, value=True)
                        divisions = int(str(val).split("x")[0])
                except Exception:
                    divisions = 2
        divisions = max(1, int(divisions))
        bb = cmds.exactWorldBoundingBox(target)
        cx = 0.5 * (bb[0] + bb[3])
        cy = 0.5 * (bb[1] + bb[4])
        cz = 0.5 * (bb[2] + bb[5])
        span = max(bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2], 0.2)
        min_thick = max(0.1, span * 0.1)
        w = max((bb[3] - bb[0]) * (1.0 + 2.0 * padding), min_thick)
        h = max((bb[4] - bb[1]) * (1.0 + 2.0 * padding), min_thick)
        d = max((bb[5] - bb[2]) * (1.0 + 2.0 * padding), min_thick)
        short_tgt = target.rsplit("|", 1)[-1]
        cmds.undoInfo(openChunk=True)
        try:
            cage = cmds.polyCube(
                w=w, h=h, d=d,
                sx=divisions, sy=divisions, sz=divisions,
                name="{0}_cage".format(short_tgt),
            )[0]
            cmds.xform(cage, worldSpace=True, translation=(cx, cy, cz))
            cmds.makeIdentity(cage, apply=True, t=True, r=True, s=True)
            cmds.delete(cage, constructionHistory=True)
            try:
                cmds.displaySurface(cage, xRay=True)
            except Exception:
                pass
            cmds.select([cage, target], replace=True)
            self.updateSelectionStatus()
            _notify(self._tr("msg_cage_gen").format(cage, divisions, short_tgt))
            return cage
        finally:
            cmds.undoInfo(closeChunk=True)

    def toggleCageDisplay(self, node):
        if not self._require_node(node):
            return None
        cage_tr = self._get_cage_transform(node)
        if not cage_tr:
            cmds.warning(self._tr("warn_no_cage").format(node))
            return None
        cage_sh = _get_mesh_shape(cage_tr) or cage_tr
        try:
            xr_res = cmds.displaySurface(cage_tr, query=True, xRay=True)
            is_xray = bool(xr_res[0]) if isinstance(xr_res, (list, tuple)) and xr_res else bool(xr_res)
        except Exception:
            is_xray = False
        try:
            ov_en = bool(cmds.getAttr(cage_sh + ".overrideEnabled"))
            ov_sh = bool(cmds.getAttr(cage_sh + ".overrideShading"))
            is_wire = ov_en and (not ov_sh)
        except Exception:
            is_wire = False

        blocked = False
        cmds.undoInfo(openChunk=True)
        try:
            if is_xray:
                mode = "wire"
                try:
                    cmds.displaySurface(cage_tr, xRay=False)
                except Exception:
                    pass
                if not (_set_if_free(cage_sh + ".overrideEnabled", True) and _set_if_free(cage_sh + ".overrideShading", False)):
                    blocked = True
            elif is_wire:
                mode = "solid"
                try:
                    cmds.displaySurface(cage_tr, xRay=False)
                except Exception:
                    pass
                if not (_set_if_free(cage_sh + ".overrideEnabled", False) and _set_if_free(cage_sh + ".overrideShading", True)):
                    blocked = True
            else:
                mode = "xray"
                if not (_set_if_free(cage_sh + ".overrideEnabled", False) and _set_if_free(cage_sh + ".overrideShading", True)):
                    blocked = True
                try:
                    cmds.displaySurface(cage_tr, xRay=True)
                except Exception:
                    pass
        finally:
            cmds.undoInfo(closeChunk=True)
        if blocked:
            cmds.warning(self._tr("warn_disp_blocked").format(cage_tr.rsplit("|", 1)[-1]))
        _notify(self._tr("msg_cage_disp").format(cage_tr.rsplit("|", 1)[-1], mode))
        return mode

    def selectTargetMesh(self, node):
        if not self._require_node(node):
            return None
        tgt_tr = self._get_target_transform(node)
        if not tgt_tr:
            cmds.warning(self._tr("warn_no_target").format(node))
            return None
        cage_tr = self._get_cage_transform(node)
        if cage_tr:
            try:
                cmds.hilite(cage_tr, unHilite=True)
            except Exception:
                pass
        cmds.selectMode(object=True)
        if not cmds.about(batch=True):
            try:
                mel.eval('if (`exists "setSelectMode"`) setSelectMode("objects", "Objects");')
            except Exception:
                pass
        cmds.select(tgt_tr, replace=True)
        _notify(self._tr("msg_sel_target").format(tgt_tr.rsplit("|", 1)[-1]))
        return tgt_tr

    def editCageVertices(self, node):
        if not self._require_node(node):
            return None
        cage_tr = self._get_cage_transform(node)
        if not cage_tr:
            cmds.warning(self._tr("warn_no_cage").format(node))
            return None
        cmds.select(clear=True)
        cmds.hilite(cage_tr, replace=True)
        cmds.selectMode(component=True)
        cmds.selectType(allComponents=False, polymeshVertex=True, vertex=True)
        if not cmds.about(batch=True):
            try:
                mel.eval(
                    'if (`exists "setSelectMode"`) setSelectMode("components", "Components"); '
                    'if (!`exists "doMenuComponentSelection"`) source "dagMenuProc.mel"; '
                    'doMenuComponentSelection("{0}", "vertex");'.format(cage_tr)
                )
            except Exception:
                pass
            try:
                cmds.setToolTo("Move")
            except Exception:
                pass
        _notify(self._tr("msg_edit_cage").format(cage_tr.rsplit("|", 1)[-1]))
        return cage_tr

    def initPlugin(self):
        if not _ensure_plugin_loaded():
            return None
        cage_tr_sel, target, state = self._resolve_create_selection()
        if state != "ready":
            cmds.warning(self._tr("warn_sel"))
            return None
        cage_shape = _get_mesh_shape(cage_tr_sel)
        if not cage_shape:
            cmds.warning(self._tr("warn_cage"))
            return None
        cmds.undoInfo(openChunk=True)
        try:
            cmds.select(target, replace=True)
            deformer = cmds.deformer(type="cageDeformerMVC")[0]
            cmds.connectAttr(cage_shape + ".worldMesh[0]", deformer + ".cageMesh", force=True)
            _store_rest_cage(deformer, cage_shape)
            cmds.makePaintable("cageDeformerMVC", "weights", attrType="multiFloat", shapeMode="deformer")
            if not cmds.about(batch=True):
                cage_tr = self._get_cage_transform(deformer)
                if cage_tr:
                    try:
                        xr_res = cmds.displaySurface(cage_tr, query=True, xRay=True)
                        is_xray = bool(xr_res[0]) if isinstance(xr_res, (list, tuple)) and xr_res else bool(xr_res)
                        c_sh = _get_mesh_shape(cage_tr) or cage_tr
                        is_wire = bool(cmds.getAttr(c_sh + ".overrideEnabled")) and not bool(cmds.getAttr(c_sh + ".overrideShading"))
                        if not is_xray and not is_wire:
                            cmds.displaySurface(cage_tr, xRay=True)
                    except Exception:
                        pass
                self.editCageVertices(deformer)
            _notify(self._tr("msg_created").format(deformer))
            self.updateUI()
            return deformer
        finally:
            cmds.undoInfo(closeChunk=True)

    def _pick_cage_shape(self, node):
        own = set(cmds.ls(cmds.deformer(node, query=True, geometry=True) or [], long=True) or [])
        sel = cmds.ls(selection=True, long=True, objectsOnly=True) or []
        for item in reversed(sel):
            sh = _get_mesh_shape(item)
            sh = (cmds.ls(sh, long=True) or [sh])[0] if sh else None
            if sh and sh not in own:
                return sh
        return None

    def setCage(self, node):
        if not self._require_node(node):
            return
        shape = self._pick_cage_shape(node)
        if not shape:
            cmds.warning(self._tr("warn_cage"))
            return
        cmds.undoInfo(openChunk=True)
        try:
            cmds.connectAttr(shape + ".worldMesh[0]", node + ".cageMesh", force=True)
            _store_rest_cage(node, shape)
            if cmds.objExists(node + ".rebindCage"):
                plug = node + ".rebindCage"
                cmds.setAttr(plug, int(cmds.getAttr(plug)) + 1)
            self.updateUI()
        finally:
            cmds.undoInfo(closeChunk=True)

    def rebindCage(self, node):
        if not self._require_node(node):
            return
        cmds.undoInfo(openChunk=True)
        try:
            stored = _store_rest_cage(node)
            if not stored and cmds.objExists(node + ".rebindCage"):
                plug = node + ".rebindCage"
                cmds.setAttr(plug, int(cmds.getAttr(plug)) + 1)
            cmds.dgdirty(node)
            _notify(self._tr("msg_rebound").format(node))
        finally:
            cmds.undoInfo(closeChunk=True)

    def resetCageToRest(self, node):
        if not self._require_node(node):
            return False
        cage_tr = self._get_cage_transform(node)
        if not cage_tr:
            cmds.warning(self._tr("warn_no_cage").format(node))
            return False
        cage_sh = _get_mesh_shape(cage_tr) or cage_tr
        if not cmds.objExists(node + ".restCagePoints"):
            cmds.warning(self._tr("warn_no_rest").format(node))
            return False
        rest_pts = cmds.getAttr(node + ".restCagePoints") or []
        n = int(cmds.polyEvaluate(cage_sh, vertex=True) or 0)
        if not rest_pts or len(rest_pts) != n:
            cmds.warning(self._tr("warn_no_rest").format(node))
            return False
        is_world = True
        if cmds.objExists(node + ".worldMode"):
            try:
                is_world = bool(cmds.getAttr(node + ".worldMode"))
            except Exception:
                is_world = True
        cmds.undoInfo(openChunk=True)
        try:
            for i in range(n):
                p = rest_pts[i]
                cmds.xform("{0}.vtx[{1}]".format(cage_sh, i), ws=is_world, os=not is_world, t=(p[0], p[1], p[2]))
            _notify(self._tr("msg_cage_reset").format(cage_tr.rsplit("|", 1)[-1]))
            return True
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
        if getattr(self, "_refresh_pending", False):
            return
        self._refresh_pending = True
        cmds.evalDeferred(self._refresh_now, lowestPriority=True)

    def _refresh_now(self):
        self._refresh_pending = False
        if cmds.about(batch=True) or not cmds.window(self.uiID, exists=True) or not self._childLayout:
            return
        if cmds.columnLayout(self._childLayout, exists=True):
            cmds.deleteUI(self._childLayout)
        self.createUISet()


def show():
    return UI_CageMVC()
