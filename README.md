# CageMVC

3D Mean Value Coordinates cage deformer (`cageDeformerMVC`) for Autodesk Maya (2014–2027), written in Python.

Implements the Ju–Schaefer–Warren (SIGGRAPH 2005) algorithm with vectorized NumPy acceleration (and a pure-Python fallback if NumPy is unavailable), per-instance state, `worldMode`, `envelope`, and paintable per-vertex weights.

<p align="center">
  <img src="docs/cageMVC.png" alt="CageMVC" width="560">
</p>

## Installation & Usage / 導入と使い方

1. Download [**`CageMVC-all-platforms.zip`**](https://github.com/shizuo-kaji/CageMVC/releases/latest/download/CageMVC-all-platforms.zip) from [GitHub Releases](https://github.com/shizuo-kaji/CageMVC/releases/latest) (or **Code → Download ZIP**), extract it, and drag and drop `install.mel` into the Maya viewport.
   - On Windows, extract to an ASCII-only folder path (spaces are supported, e.g. `C:/MayaPlugins/...`; Maya's module and Python plugin loaders on Windows do not load from paths containing non-ASCII characters).
   - Works on Windows, macOS, and Linux (Maya 2014–2027); registers Maya versions in one `.mod` file and clears macOS Gatekeeper quarantine.
2. Select a closed cage mesh first, Shift-select the target mesh last, and click **Create cageDeformerMVC**.
   - Sample scene (`examples/cageMVC_sample.ma`) can be opened from the **Samples** menu in the UI.
- **Note (Rest Pose)**: The cage bind pose is computed in memory when the scene first evaluates. Save scenes and start batch renders from the cage rest pose (use **Rebind** if you intentionally edit the rest cage).
- **Updating**: Extract the new Release ZIP (into a separate folder or overwrite the existing folder) and drag and drop `install.mel` into Maya to update the `.mod` path, shelf button, UI, and Python plugin.

### 日本語
1. [GitHub Releases](https://github.com/shizuo-kaji/CageMVC/releases/latest) の [**`CageMVC-all-platforms.zip`**](https://github.com/shizuo-kaji/CageMVC/releases/latest/download/CageMVC-all-platforms.zip)（または **Code → Download ZIP**）を展開し、`install.mel` を Maya のビューポートにドラッグ＆ドロップするとモジュールが登録されます（Windows / macOS / Linux 共通）。
   - Windows では非 ASCII 文字（日本語フォルダ名など）を含まないパスへ展開してください（スペースは可。例: `C:/MayaPlugins/...`）。
2. ケージメッシュ → 対象メッシュの順に選択し、「cageDeformerMVC を作成」をクリックします。
   - サンプルシーン（`examples/cageMVC_sample.ma`）は UI の **サンプル** メニューから開けます。
- **注意（レストポーズ）**: ケージのバインド姿勢はシーンの初回評価時にメモリ上で計算されます。シーンの保存やバッチレンダリングの開始フレームはケージのレストポーズに合わせてください（レストケージ変更時は **再バインド** を実行）。
- **アップデート方法**: 新しい Release ZIP を展開し（別フォルダでも既存フォルダの上書きでも可）、`install.mel` を Maya にドラッグ＆ドロップすると `.mod`・シェルフ・UI・Python プラグインが更新されます。

## Directory Structure

```text
├── plug-ins/          # Python deformer plugin (cageDeformerMVC.py)
├── scripts/           # PyMEL-free bilingual UI (ui_cageMVC.py)
├── icons/             # Shelf icon (cageMVC.svg)
├── examples/          # Sample scene (cageMVC_sample.ma)
├── docs/              # Example image (cageMVC.png)
└── install.mel        # Drag-and-drop Maya module installer
```

## Legacy Usage / 従来の起動方法

Fixed `MTypeId` is `0x00000201` (distinct from `shapeMatching` `0x00000020`):

```python
import maya.cmds as cmds
cmds.loadPlugin("cageDeformerMVC")
deformer = cmds.deformer(type="cageDeformerMVC")[0]
cmds.connectAttr(cage_shape + ".worldMesh[0]", deformer + ".cageMesh")
```

Or open the bilingual UI:

```python
import ui_cageMVC as ui
ui.UI_CageMVC()
```

## References

- T. Ju, S. Schaefer, and J. Warren, *Mean value coordinates for closed triangular meshes*, ACM SIGGRAPH 2005.

## License

MIT License.
