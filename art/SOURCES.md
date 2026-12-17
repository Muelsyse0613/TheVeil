# 《天幕 · 北线回电》美术、音频与许可

首次制作与取得外部资源为 2026-12-16，界面仪器制作于 2026-12-17（新加坡时间）。所有游戏素材随项目本地提供，游戏运行时不调用在线服务。

## 本项目的原创内容

| 输出 | 制作方式与源文件 |
| --- | --- |
| `art/models/works.glb`、`region_A.glb` 至 `region_E.glb`、`region_W.glb` 及对应 JSON | 按场景手工定坐标、截面、建筑细节与实例。自有网格工具见 `tools/model/forge.py`，入口为 `tools/model/build.py`。站房、厂房、民居、穹顶、货物、列车、码头、田地、矿架和人物分别建模。JSON 含实例、地标、灯位与轨迹 |
| 大陆测绘与 `art/surfaces/{terrain_field,survey_index,alignment}.png` | `tools/model/{atlas,relief,survey_maps,lines,survey_land,survey_towns,survey_lines,post_road}.py`。固定构图、河网、山脊、侵蚀、坡向场、界线和真实轨道距离 |
| `art/shaders/`、`art/surfaces/{growth,stratus}.png` | 自编材质、程序植被和气象场。见 `tools/grow.gd`、`tools/weather.gd`、`tools/model/railway.py` 和着色器目录 |
| `art/engravings/` | `tools/model/engravings.py` 以建筑几何、隐线剔除、排线和点刻生成七张透底单色插图 |
| `art/insignia/`、`art/crests/`、`art/gauges/` | 自绘罗盘、封蜡、角花、精密表盘及物资和指令图标。分别见 `tools/insignia.py`、`tools/crests.py`、`tools/gauges.py` |
| `art/stationery/` | `tools/stationery.py` 合成纸张纤维、污渍、金属、烤漆和磨损 |
| `art/instruments/` | `tools/instruments/` 生成计数器、时计、天幕仪、五个扳键及五挡机械调速器。使用 Blender 5.2.1 自建几何、材质和灯光，Cycles 透明底正交渲染。文字、指针、操作反馈由游戏绘制 |
|  `art/{mark.svg,frontispiece.svg,icon.png,splash.png}` | 原创天幕与观测站纹章、星盘扉页。见 `tools/mark.py`、`tools/frontispiece.py` 和 `tools/emblem.gd` |
| `art/fonts/NorthLine.ttf` | 为片名、地名、电报、机构及结局逐字绘制的 51 枚中文标题字。原创轮廓与造字工具见 `tools/letterpress.py`。分叉衬线与腰刺的设计参考 [Hamilton Wood Type & Printing Museum 的十九世纪木活字资料](https://woodtype.org/blogs/news/91-antique-tuscans-in-america) |
| `audio/` | 实录剪辑与分层、立体声混音、三段原创结局配乐。制作工具为 `tools/sound.py`，素材来源见下节 |

## 现场录音与室内乐

2026-12-17 使用 31 份 Freesound 录音与空间脉冲响应、19 份乐器单音。均按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。[录音清单](licenses/FieldRecordings.txt) 列出每一位作者、标题与对应的公开页面。源文件摘要和直达录音的链接保留在源码包的 `tools/recordings.json` 和 `tools/instruments.json`。发布应用内只使用剪辑和混音后的 34 个片段。

- 调速开关取自 SoundsofTheMachine 的[老式黄铜开关](https://freesound.org/people/SoundsofTheMachine/sounds/797930/)，纸张取自 [TRP](https://freesound.org/people/TRP/sounds/577292/)、[jephwallace](https://freesound.org/people/jephwallace/sounds/318615/) 等作者。签发声包含 I.fekry 的[橡皮印章](https://freesound.org/people/I.fekry/sounds/470710/)。
- 新电报使用 yottasounds 的[三个独立打字机按键录音](https://freesound.org/people/yottasounds/sounds/380136/)，按五次机械动作重新编排。预警来自 Kinoton 的[座钟](https://freesound.org/people/Kinoton/sounds/347139/)，到货来自 CHallSmith 的[远处蒸汽汽笛](https://freesound.org/people/CHallSmith/sounds/870877/)。
- 矿场与灯港使用 pnwheeler 录制的[维多利亚时期梁式蒸汽机](https://freesound.org/people/pnwheeler/sounds/832099/)和[泄压阀](https://freesound.org/people/pnwheeler/sounds/832100/)。谷地使用 pcwvdmark 录制的[荷兰传统风车](https://freesound.org/people/pcwvdmark/sounds/345846/)。
- 近处拟音使用 Nox_Sound 的[房间脉冲响应](https://freesound.org/people/Nox_Sound/sounds/585743/)。座钟和乐句加入 djericmark 的[楼梯间混响](https://freesound.org/people/djericmark/sounds/731459/)。脉冲响应仅用于离线卷积。
- 配乐由三个结局各自的钢琴、中提琴与大提琴声部组成。采样来自 [Versilian Studios 的 VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/)，其中立式钢琴由 Ivy Audio 的 Simon Dalzell 录制。[固定采样版本](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)。

## 其他中文与数字字体

下列上游文件均在 2026-12-16 取得。用 `tools/fonts.py` 进行字符子集化、需要时固定字重并重新命名，实际包含于 `art/fonts/`。随包保留版权信息和 [SIL Open Font License 1.1](https://openfontlicense.org/) 原文。许可与字体的源文件元数据均予保留。

| 文件 | 上游与作者 | 原文 |
| --- | --- | --- |
| NorthHeading.ttf | [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc)，Adobe、Google 及 Noto 项目贡献者，标题使用 610 字重 | `licenses/NotoSerifSC-OFL.txt` |
| NorthPost.ttf | [朱雀仿宋 0.212](https://github.com/TrionesType/zhuque/releases/tag/v0.212)，TrionesType、JadeFoci | `licenses/Zhuque-LICENSE.txt` |
| NorthSerif.ttf | [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc)，Adobe、Google 及 Noto 项目贡献者 | `licenses/NotoSerifSC-OFL.txt` |
| NorthText.ttf | [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc)，Adobe、Google 及 Noto 项目贡献者 | `licenses/NotoSansSC-OFL.txt` |
| NorthDial.ttf | [Cinzel](https://github.com/google/fonts/tree/main/ofl/cinzel)，Natanael Gama 及 Cinzel 项目贡献者 | `licenses/Cinzel-OFL.txt` |

## 材质来源

下列各层均为 2026-12-16 获取的 [Poly Haven CC0 资产](https://polyhaven.com/license)。许可原文见 `art/licenses/CC0-1.0.txt`。保留作者与资产链接以便追溯。每套取 1K 的漫反射、OpenGL 法线与 ARM 三张 JPG，由 `tools/materials.py` 获取并核对上游摘要。使用 `tools/bake_surfaces.gd` 采样到 768 像素，生成多级过滤，按下表层号写入 `art/surfaces/colors.res` 和 `art/surfaces/detail.res`，分别为颜色及法线 XY、环境遮蔽、粗糙度。运行时叠加顶点色、积雪、季节与氧化效果。

| 层 | 具体资产 | 作者 |
| --- | --- | --- |
| 0 | [Brick Wall 001](https://polyhaven.com/a/brick_wall_001) | Rob Tuytel, Dimitrios Savva |
| 1 | [Cobblestone Floor 08](https://polyhaven.com/a/cobblestone_floor_08) | Rob Tuytel |
| 2 | [Green Metal Rust](https://polyhaven.com/a/green_metal_rust) | Rob Tuytel |
| 3 | [Roof Slates 02](https://polyhaven.com/a/roof_slates_02) | Rob Tuytel |
| 4 | [Wood Planks Grey](https://polyhaven.com/a/wood_planks_grey) | Rob Tuytel |
| 5 | [Rustic Stone Wall](https://polyhaven.com/a/rustic_stone_wall) | Dimitrios Savva |
| 6 | [Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) | Rob Tuytel |
| 7 | [Rock Face 03](https://polyhaven.com/a/rock_face_03) | Dario Barresi, Rico Cilliers |
| 8 | [Gravel Ground 01](https://polyhaven.com/a/gravel_ground_01) | Rob Tuytel |
| 9 | [Snow 02](https://polyhaven.com/a/snow_02) | Rob Tuytel |
| 10 | [Rusty Metal 04](https://polyhaven.com/a/rusty_metal_04) | Amal Kumar |
| 11 | [Brown Mud Leaves 01](https://polyhaven.com/a/brown_mud_leaves_01) | Rob Tuytel |
| 12 | [Pine Bark](https://polyhaven.com/a/pine_bark) | Dimitrios Savva |
| 13 | [Plastered Wall 02](https://polyhaven.com/a/plastered_wall_02) | Charlotte Baglioni |

## 引擎与包内许可

使用 [Godot 4.8 标准版及对应导出模板](https://godotengine.org/download/archive/4.8-stable/)。引擎的 MIT 授权、版权和随附库见 [Godot 许可说明](https://godotengine.org/license/)、`art/licenses/Godot-LICENSE.txt` 与 `art/licenses/Godot-COPYRIGHT.txt`。各上游文件的授权仅适用于相应资产。发布包包含本清单及许可文本。

## 界面研究

参考了 [Anno Union 的界面设计说明](https://www.anno-union.com/devblog-user-interface-2/)、[《维多利亚 3》的图形设计日志](https://www.paradoxinteractive.com/games/victoria-3/news/dev-diary-49-graphic-overview)及 [《纪元 1800》界面区域分析与截图](https://www.buechner-verlag.de/wp/wp-content/uploads/2022/11/9783963178818_oa.pdf#page=249)。在《天幕》中分开常驻资源、临时事件与选中对象详情，按使用频率安排入口。未引入参考游戏的图片、模型、音乐、界面文件或地图数据。
