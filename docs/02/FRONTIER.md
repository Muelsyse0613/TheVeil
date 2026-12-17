# 南岸外围七区

七区各有一段可从地貌读出的旧路。走到长桥坪先见断桁架，到赤岩台可顺岩壁的黑色斜带找到封闭矿口。勘明后，建筑和遗址的名称由点选面板显示。所有工程使用本地模型与地块，消费 [地区公开状态](INTEGRATION.md)，不参与运量、库存或人口结算。

## 开场构图

每区 `props.view` 写入焦点 XYZ、正交视幅和以弧度计的方位角。相机俯角 38°。表中的工程之外，每区另有独立的常驻营地 `camp`、国家粮库 `granary` 和国家煤库 `bunker`。

| 地区 | 焦点 XYZ | 视幅 | 方位角 | 地貌、工程和观察位置 |
| --- | --- | ---: | ---: | --- |
| G 长桥坪 | 0.160, 1.874, −0.738 | 34.900 | −0.397 | 峡口红铁桁桥 `bridge` 与下游木便桥 `temp` 共用两岸旧路。旧征费所、巡守房遗址分列两头。 |
| H 芦泽 | 2.167, 0.694, −1.257 | 34.937 | −0.298 | 水尺、旧圩闸与引水渠划开芦苇滩。建成 `farm` 后风泵运转，`ferry` 修复系链渡埠。 |
| I 松风隘 | 0, 1.996, −1.387 | 38.110 | 0.289 | 山路沿七拱挡雪墙折返，穿过落雪廊道到达高处的 `station`。风向标与路况灯守住上坡。 |
| J 黑杉谷 | 0.317, 1.781, −2.336 | 33.480 | 0.358 | 吊桥通向湖心旧浑仪。`observatory` 的开缝铜顶露出镜筒，旁屋安置子午仪。 |
| K 赤岩台 | −0.512, 2.517, −3.121 | 41.270 | 0.248 | 双孔驿桥通向焙烧窑。`mine` 居高台，`mill` 与 `depot` 分列东西，`town` 将钟楼、住屋和六块街区接上主街。 |
| L 西岬 | −0.093, 1.106, −1.374 | 34.310 | 0.268 | 白崖下散落船骸，潮门石拱连接雾笛与守灯人石塔。复开 `station` 后塔灯亮起。 |
| M 东岬 | −1.411, 1.194, −0.947 | 35.410 | 0.493 | 海堤上可见旧海关拱门、残栈桥和潮汐信号楼。岸路在带钟面的 `station` 前转向内陆。 |

## 状态与点选

- `site` 是地表。裸地草木和施工需清走的遗存归入 `lot_项目`。施工时保留的旧结构用 `old_项目`，脚手架和完工建筑分别用 `work_项目`、`done_项目`。模型与同名实例组一起切换。空组名下的物件常驻。
- G 的断跨归 `old_bridge`。军队抢修启用 `done_temp`，重建时可与 `work_bridge` 同时存在。永久桥竣工后，公开状态撤掉 `temp` 并给出 `bridge`。H 的 `floes_H` 仅随 `frozen` 显示，冰面材质独立。芦泽渡船停泊在岸，航行中的客货轮见 [白榆湾](ELM.md)。两岬保留陆路补给用途。
- K 设镇时，东坡首批住屋随市政厅竣工。两栋楼由 `Landmarks` 根据实际网格单独点选。后续六块地从 `block0` 到 `block5` 各有施工组和三种落成组。以第 4 块为例，`work_block3` 结束后按用途显示 `done_block3_house`、`done_block3_market` 或 `done_block3_store`。
- `props.boxes` 以 X、Y、Z 三轴尺寸定义主点选范围，`points` 锚点距底面为框高的 82%。钟楼按表盘和主体挑檐、粮仓按筒仓主体取高，给后排街区和煤库留出点选空间。`props.landmarks` 提供 16 个固定地标的名称。
- `props.group_lights`、`group_steam`、`group_walks`、`group_rotors` 的键随可见组切换。工场停产时，`traffic.gd` 停住 `done_mill` 的传动，`atmosphere.gd` 收起该组的烟柱。复工后飞轮从上次停下的角度继续转动。矿井、住宅、煤库的烟囱独立，索道绞盘和芦泽风泵继续运转。

## 生成与回归

从仓库根目录使用 Python 3.10 以上版本。工具只用标准库和仓内建模模块，各构图、植被和碎石生成函数固定随机种子。`works.glb` 提供既有构件，`frontier.glb` 存放七区共用的营地、仓库、工地、红页岩与双马邮车。地区文件位于 `art/models/region_G` 至 `region_M`，每区一份 GLB 与同名 JSON。

| 文件，均在 `tools/model/` | 用途 |
| --- | --- |
| `frontier.py` | 生成入口、GLB 与实例引用校验 |
| `frontier_land.py` | 地貌采样、坡面法线、道路、地基和实际三角面贴地 |
| `frontier_civil.py`、`frontier_yard.py`、`frontier_post.py` | 岩层、拱券、护栏、后勤设施、驿站与马车 |
| `frontier_bridge.py`、`frontier_marsh.py` | 长桥坪和芦泽 |
| `frontier_pass.py`、`frontier_coast.py` | 松风隘、黑杉谷、西岬和东岬 |
| `frontier_iron.py`、`frontier_ward.py` | 赤岩地貌、工业设施、市政厅与街区 |

执行 `python3 -B tools/model/frontier.py --check` 只读检查当前产物。省略 `--check` 重建全套资源。已生成共用库时可指定地区，例如 `python3 -B tools/model/frontier.py G K`。并行工作时可按以下命令将生成、导入和回归限制在隔离副本。

```sh
copy=$(python3 tools/team.py prepare frontier | tail -n 1)
python3 -B tools/model/frontier.py --out "$copy/art/models"
.work/godot --path "$copy" --headless --import
.work/godot --path "$copy" --headless --script res://tests/frontier.gd --quit-after 500
```

本机两轮生成的 15 个文件逐字节相同。Godot 4.8 无窗口与 Apple M4 Metal 均输出 `FRONTIER districts=7 checks=2036 errors=0`。脚本检验了 38 个工程的施工与落成、便桥替换、河冰、灯光、停复产和状态回退。点选将锚点投影到 1280 × 800 和 1920 × 1080 视口，覆盖开场与旋转近景。另用 Metal 查看 1440 × 900 的开局、施工、落成、夜间、封冻和工场停复产画面。验证范围限于地区渲染和脚本操作，未测真人触控板手感或 Intel Mac。
