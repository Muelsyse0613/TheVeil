# 白榆湾 · 从旧渡到市街

F 区的地形和房屋按同一条河岸布置。低地留给渡口和货运，第二级台地以旧井和市政厅为中心，第三级台地种田、开工场。旧渡旁的断砖门洞、残栈桥和对岸水尺塔引导玩家找到渡口。室外保留实物线索，名称和用途由点选面板显示。

## 生成与布局

在项目根目录运行 `python3 -B tools/model/elm.py`。脚本只依赖 Python 标准库和仓内建模模块，固定种子写在各生成函数内。一起更新 `art/models/region_F.glb` 和 `art/models/region_F.json`。场景复用 `works.glb` 的人物、树木和零件，独有网格装在地区文件中。调整某块地时，从 `tools/model/elm_base.py` 的 `PLOTS` 改中心、高程、旋角、占地和点选高度，再检查道路、坡面和临水设施。

| 源文件 | 维护范围 |
| --- | --- |
| `elm_land.py` | 三层台地、河岸、远山、常驻森林与分地块草木 |
| `elm_street.py` | 旧驿道、井、石阶、上街及 14 处工地 |
| `elm_quay.py` | 营地和测绘所、废墟、渡口、候船廊、水尺塔 |
| `elm_ship.py` | 双向客货轮、船员、明轮、航道采样和河冰网格 |
| `elm_town.py` | 市政厅、钟楼、拱廊、喷泉和临街商铺 |
| `elm_blocks.py` | 先住户和 6 块街区的住宅、商栈、普通仓库共 18 种落成组合 |
| `elm_industry.py` | 农田和风泵、国家粮库、煤场和装船机、货站及工场 |

## 状态约定

`district.refresh(public)` 先切换 `lot_*`、`work_*`、`done_*`，再调用 `elm_river.gd` 的 `apply_traffic(frozen, active, idle)`，最后刷新灯光。工场与航道分别读停产和封冻状态。轮船动画、行人、蒸汽和灯光只读公开状态，船到站不结算货运。

- `camp`、`ferry`、`farm`、`town`、`granary`、`bunker`、`mill`、`depot` 各有单独位置。建城后 `bay_canvas` 收起，`bay_survey` 接替营地。工场运转时显示 `bay_engine`，停产时保留厂房和静止飞轮 `bay_idle`。
- `block0` 至 `block5` 接受 `house`、`market`、`store`。示例为 `work_block2` 和 `done_block2_store`。临河的 `block2` 在粮库旁，可预留作配套粮栈。国家粮库仍有独立地块。
- 初建镇时，0、1、3 号地上有 `bay_pioneers*` 住户。地块开工后撤掉临时房屋。建镇后若农田、工场、3 或 4 号街区开工或落成，`bay_upper_lane` 铺上石路。
- `props.view` 提供默认视角。地块点和 `props.boxes` 共同定义主点选体。`props.annexes` 把突出岸线的码头转回相应工程，将先住户转到街区议题。地标 `bay_light`、`bay_belfry`、`bay_packet` 分别对应水尺塔、钟楼和移动中的轮船。
- `props.group_lights`、`group_steam`、`group_walks`、`group_rotors` 跟随可见组。船只左右两舷的桨叶按有向航程驱动。封冻时船回泊位，收起船员和尾流，停炉，显示带裂纹与积雪的冰层。

## 隔离检查

在根目录执行以下命令。第二行的引擎路径可换为本机 Godot 4.8 标准版。

```sh
copy=$(python3 tools/team.py prepare elm | tail -n 1)
.work/godot --path "$copy" --headless --import
.work/godot --path "$copy" --headless --script res://tests/elm.gd
```

本次在隔离副本中，Godot 4.8 无窗口和 Apple M4 Metal 两次均输出 `ELM district checks=563 errors=0`。脚本检查资源引用、显隐互斥、重新载入、上下行航程、封冻、停产及 1440 × 900 和 1280 × 800 两种视口的默认与旋转近景点选。另用 Metal 抽看旧渡、建设、住宅街、商栈、仓储、夏季通航、冬季停航及日夜画面。两次本地生成的 GLB 和 JSON 的 SHA-256 一致。以上限于地区和脚本点选，没有覆盖真人触控板及 Intel Mac。
