# 天幕 · 北线回电

单人、离线、实时可暂停的城市与铁路策略游戏。试玩版 0.1.0 从复兴历 17 年 4 月开始。你负责灯港的粮仓、锅炉房和铁路，需要守住 18 个月。可以先修本地设施，也可以派曙光工兵团穿越镜山口，寻找能与灯港互通有无的城市。

![灯港，复兴历十七年四月](docs/screenshots/harbour.png)

## 在 Mac 上玩

在交付目录中双击 `builds/天幕.app`，或解压 `builds/天幕-macOS.zip` 后打开里面的应用。无需安装开发环境，也无需联网。发行包与源码包单独提供。如果打开的是源码包，请参阅下面的开发运行步骤。

应用包含 Apple Silicon 和 Intel 可执行文件，使用本地临时签名，尚未经过 Apple 公证。实机验证使用 Apple M4、16 GB、macOS 27 和 Metal。未在 Intel Mac、Windows、Linux 上验证。默认按屏幕可用空间居中，支持调整窗口大小。

### 一分钟上手

1. 游戏从暂停的灯港开始。点右上角带火漆的「一封缺字的电报」，选「在大陆图上找到镜山口」。
2. 点「勘查镜山旧驿」。派人前看看本月煤运上限，再确认派遣。点顶栏「燃料」可查铁松岭的库存、线路运力和卡住的煤。
3. 点右下角「推进至月末」。五月收到回电时，观察地图上的北汀、通电的细线和两段损毁的铁路。需要谈判和修路，回程粮车才有机会开进灯港。
4. 有两支队伍可同时工作。民用队负责供热、温室、货站和矿镇，工兵负责勘查、观测底片与两段铁路。点天幕读数查看未来的光照区间。入冬前留意供暖需求、预警和燃料保留量。

只有未满足的需求算断供。连续两个月断供或民心降到零会失守。撑过全程，完成至少三次北汀交换可得到「北线回电」，独立过冬可得到「灯火未熄」。结局页可查看每个月的账目、追溯短缺原因，也可以用相同的天幕重试。

### 操作

| 目的 | 鼠标、触控板与按键 |
| --- | --- |
| 查看建筑 | 点建筑、车站、天文台或列车。城内没有悬挂牌，详情在右侧展开 |
| 选择地区 | 在大陆图点地名或区域，再选进入。浅色留白、斜线和印刷轮廓表示未勘明的地带 |
| 移动镜头 | 左键拖动平移，滚轮、双指滚动或捏合缩放，Q / E 旋转。也可从「时光与镜头」调整或复位 |
| 暂停与推进 | 空格切换暂停，点底栏选 0.5、1、2、3、5 倍。机械版可拖动调速杆。「推进至月末」结算一次并暂停 |
| 大陆与地区 | Tab 或左下方罗盘 |
| 切换界面 | F3，或进入右上角菜单，在「测绘桌」和「机械调度台」间切换。初次使用默认测绘桌 |
| 查看原景 | F2 隐藏或恢复界面。菜单「时光与镜头」可锁定清晨、白天、黄昏、夜间 |
| 系统 | Esc 依次关闭当前页、取消选中、打开调度台。F5 打开存档室，M 切换静音。部分 Mac 键盘需配合 Fn 键 |
| 声音 | 菜单 → 「声音与试听」可点按或拖动四条音量刻度，分别调节界面操作、事件提示、场景环境和结局音乐。下方八个按钮可试听，再点一次停止 |
| 辅助 | 「偏好设置」可调 90%–130% 字号、引导、首发事件自动暂停、地名与旗标、倒影与接触阴影 |

选择「暂存，先经营本地」只收起信封，仍能从底栏「电报」重读。选择「本局跳过引导」后，可在设置中恢复引导。偏好设置里的「开局与建议提示」开关对之后的新局也有效。

正常速度下 1 天约 3 秒，1 个月 30 天。可随时暂停处理决策。月末按钮适合快速比较不同方案。画面昼夜、镜头和列车动画不参与经济结算。暂停并切到其他应用后，窗口最多每秒刷新 12 次。回到游戏会恢复原来的帧率上限。切到后台前没有暂停的游戏会继续计时。

### 听辨事件

重读电报只会听到拆信声。五下机械键响表示收到新的北汀回电，老座钟表示首次预计断供，蒸汽汽笛表示首班交货。静音时仍有文字提示。应用单独记住四项音量和静音状态，读取旧档不会改变当前的声音设置。[声音面板](docs/screenshots/sound.png)

交付目录中的 `builds/天幕-声音试听.m4a` 是一段约 52 秒的游戏内混音，分为八章。前 15 秒包含拆信、翻页、调速、盖章和回电。约 77 秒的 `builds/天幕-实机演示.mp4` 记录了从灯港到北汀的游戏过程，**包含结局**。这两个演示文件都将游戏混音整体提高了 8 dB，播放前可先调低音量。

### 存档

在「调度台 → 存档与读档」保存手动档。每次进入新月份会写月初自动档，结局保留最后一个月初。启动后先进入暂停的新局，已有存档需手动读取。读档后暂停。损坏的存档会提示原因并保留原文件。

本机目录为 `~/Library/Application Support/Tianmu/NorthLine/`，其中 `manual.json`、`auto.json` 和 `preferences.json` 分别保存手动进度、自动进度和偏好。每类进度各有一个槽位。重新开局后下一次月结会替换自动档。

## 两套界面与实机画面

| [测绘桌](docs/screenshots/harbour.png) | [机械调度台](docs/screenshots/cabin.png) |
| --- | --- |
| ![半透明栏与罗盘](docs/screenshots/harbour.png) | ![黄铜仪表与调速杆](docs/screenshots/cabin.png) |
| [勘查之前](docs/screenshots/atlas.png) | [接通电报](docs/screenshots/reply.png) |
| ![未勘明的北岸](docs/screenshots/atlas.png) | ![北汀回电](docs/screenshots/reply.png) |

[蒸汽机车](docs/screenshots/steam.png) · [灯港车站](docs/screenshots/station.png) · [穗谷水车](docs/screenshots/watermill.png) · [温室与货站](docs/screenshots/greenhouse.png) · [镜山口断桥](docs/screenshots/viaduct.png)

[浓幕下的谷底矿镇](docs/screenshots/colliery.png) · [北线通车全图](docs/screenshots/north.png) · [列车越过山口](docs/screenshots/freight.png) · [北汀港区](docs/screenshots/port.png) · [灯港夜景](docs/screenshots/night.png) · [观测站](docs/screenshots/observatory.png)

## 从源码运行

使用 Godot 4.8 stable 标准版。项目已含可运行的模型、材质、字体、图标和音频。直接导入 `project.godot` 并按 F5，或在项目根目录运行下列命令。如果 Godot 在其他位置，只需要修改第一行。

```sh
GODOT="/Applications/Godot.app/Contents/MacOS/Godot"
"$GODOT" --version
"$GODOT" --headless --path . --import
"$GODOT" --headless --path . --script res://tests/run.gd
"$GODOT" --headless --path . --script res://tests/boundaries.gd
"$GODOT" --headless --path . --script res://tests/survey.gd
"$GODOT" --path .
```

可以用 `"$GODOT" --path . -- --seed=48` 选择另一组天幕。需要固定窗口时可用 `"$GODOT" --path . --resolution 1280x800 -- --keep-window`。用脚本测试时会隔离存档，正常运行的存档不会被测试覆盖。

### 导出 Mac 包

安装与 4.8 stable 匹配的导出模板。项目已包含 `macOS` 预设，包标识为 `org.tianmu.northline.demo`。在一个新的输出目录执行以下命令。分发前还需准备自己的开发者签名和公证。

```sh
OUTPUT="$(mktemp -d)/NorthLine"
mkdir -p "$OUTPUT"
"$GODOT" --headless --path . --export-release macOS "$OUTPUT/天幕.app"
python3 -m zipfile -c "$OUTPUT/天幕-macOS.zip" "$OUTPUT/天幕.app"
ditto -x -k "$OUTPUT/天幕-macOS.zip" "$OUTPUT/check"
codesign --verify --deep --strict "$OUTPUT/check/天幕.app"
echo "$OUTPUT"
```

### 工程索引

- [分阶段复现与完整通关路线](docs/PROGRESS.md) 有剧透。[实测记录和验证命令](docs/QA.md) 说明验证范围和性能条件。
- [开发文档](docs/Tianmu_Demo.md) 和[验收数据](tests/fixtures/Tianmu_TestCases.json) 保留原始版本。后续美术与操作调整以当前游戏为准。
- [剧本配置](data/north_line.json) 存放地块、工程、线路、日历和经济参数。`sim/` 管理唯一的世界状态，`scenes/` 负责地图和镜头，`ui/` 绘制仪表、地名、提示和交互面板。
- [美术、声音与许可](art/SOURCES.md) 列有自建模型、手绘题字、表盘与第三方素材来源。生成工具在 `tools/`，见[素材再制作](docs/ART.md)。

试玩版限定一张大陆图、五个地区和 18 个月。建设使用指定地块，北汀由协议驱动，期末可复盘、读档或重开。没有自由铺轨、战斗、随机大陆、联机和期末无限续玩。仍需不同玩家独立试玩和实体触控板的手感反馈。
