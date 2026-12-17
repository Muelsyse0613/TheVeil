# 南岸复兴 · 测绘留影

`art/survey/` 收录 12 幅地区照和 6 幅叙事近景，均为 960 × 480 的 RGB PNG。画面取自游戏的三维城区，脚本隐藏车站文字，直接保存 Godot 相机画面。原图没有叠加界面、题签、滤纸或画框。宽幅取全图，窄栏可从横坐标 240 开始取中央 480 × 480，等比缩放。

## 初勘档案

地区照记录首次勘明时的设施。灯港、穗谷保留原城，铁松岭保留原矿，三地可见既有铁路。镜山口保留勘测现场和底片遗址，观测台尚未修复。其余八区保留本地旧迹。各地在不同月份取景，界面展示的实时气象和工程进度仍以存档为准。

| 文件 | 地区 | 取景 |
| --- | --- | --- |
| A.png | 灯港 | 九月，列车从钢桥驶向中央车站，烟囱与港池分列两侧 |
| B.png | 穗谷 | 八月，山坡风磨、梯田、谷底水轮和街巷 |
| C.png | 铁松岭 | 七月，山上井架、绞车房和山脚煤车 |
| D.png | 镜山口 | 十一月，沿石阶望向断裂的穹顶和旧望远镜 |
| F.png | 白榆湾 | 五月，旧渡口、木桩和对岸小灯塔 |
| G.png | 长桥坪 | 九月，四座桥塔之间的折断钢桁架 |
| H.png | 芦泽 | 六月，夕阳下的水闸、堤路与芦丛边的木船 |
| I.png | 松风隘 | 二月，雪中封门的山驿、拱墙和风向袋 |
| J.png | 黑杉谷 | 五月，山湖边的浑仪和木吊桥 |
| K.png | 赤岩台 | 十月，废窑上方裸露的煤层和封闭矿硐 |
| L.png | 西岬 | 五月，临海白塔、崖桥和雾号 |
| M.png | 东岬 | 十月，潮水边的石砌码头、信号杆和旧海关 |

## 叙事近景

| 文件 | 场景 | 拍摄状态 |
| --- | --- | --- |
| damaged.png | 长桥坪 | 六月，雾中断桥。用作汛灾示意，不标识具体受灾线路 |
| ice.png | 白榆湾 | 二月，渡口和城镇建成，明轮船停在封冻的河面上 |
| petition.png | 赤岩台 | 九月，矿镇钟楼前的街屋，后方可见矿硐、工场和货栈 |
| market.png | 穗谷 | 十月，风磨下的谷仓、温室、扩建货站与商街 |
| journey.png | 松风隘 | 八月，山驿复开，双马驿车停在装卸廊下 |
| observatory.png | 镜山口 | 十一月，修复后的观测台与记录室入夜点灯 |

## 隔离复拍

在项目根目录执行以下命令。隔离副本只复制城区和摄影所用资源，首次导入可用无窗口模式，拍摄需要图形设备。临时目录会保留拍摄结果，不覆盖已交付图片。

```sh
mkdir -p .work/south/annex
lab=$(mktemp -d "$PWD/.work/south/annex/survey.XXXXXX")
mkdir -p "$lab/art/fonts" "$lab/scenes" "$lab/tools"
cp -R art/models art/shaders art/surfaces "$lab/art/"
cp art/fonts/NorthSerif.ttf* "$lab/art/fonts/"
cp -R scenes/regions "$lab/scenes/"
cp -R tools/.gdignore tools/survey "$lab/tools/"
awk '!/^(config\/(icon|custom_user_dir_name|use_custom_user_dir)=|boot_splash\/|run\/main_scene=)/' project.godot > "$lab/project.godot"
.work/godot --headless --path "$lab" --import
.work/godot --audio-driver Dummy --fixed-fps 60 --disable-render-loop \
  --resolution 760x380 --path "$lab" --script res://tools/survey/capture.gd
```

默认输出到 `$lab/art/survey/`。单拍时在最后一条命令末尾追加 `-- A,H,ice "$lab/review"`。参数依次为逗号分隔的文件名（去掉扩展名，大小写敏感）和输出目录。把第一个参数换成 `all` 可将整套输出到指定目录。

`tools/survey/capture.gd` 的 `SHOTS` 保存地区、正交相机目标、垂直视幅、方位角、俯角、月份、月内相位、列车进度、动画秒数和遮蔽等级。每幅独立新建城区，按 `INITIAL` 和 `BUILT` 选择原有建筑组，调用城区交通与大气逻辑，使用高质量水面倒影、4 倍 MSAA 和两倍三维渲染比例。脚本连续绘制三帧，检查中央方形区域有足够明暗变化，再保存原尺寸画面。

本次使用 Godot 4.8、Apple M4、Metal Forward Mobile，逐幅检查了宽幅构图和中心主体。按正序、倒序和全新导入副本各拍一套，18 幅逐文件比较均一致。其他显卡、驱动或引擎版本的阴影和水面可能有细微差异。
