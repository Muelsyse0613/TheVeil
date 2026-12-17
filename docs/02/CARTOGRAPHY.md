# 南岸测绘局 · 大陆舆图

## 图上读法

南岸是本轮可以到达的十二个地区。红褐国界随纳管范围移动，界内另有一层浅色水洗。已勘明地区恢复套色，纸色底纹与斜排线表示还没有当地测绘记录。山谷与河曲始终可辨，已勘明而未接管的土地不画红边。金色细线表示选区。

地图采用 1200 × 760 的原图坐标。城市锚点、共边及航线都取自[坐标参考](../../data/Tianmu_Atlas_02.json)。大陆、47 片离岸陆块、4 个湖盆、22 条山系、19 条河道与附加支流构成轮廓。山岳、海域的题字及浅海小数字为世界观装饰，不预示特定资源、通行条件或实际水深。

## 制作与协作

[区域控制](../../scenes/world/plate.gd)使用 `Control`，自身和底色矩形均忽略鼠标。地点文字、城市缩绘、队伍和交通线由上层绘制。生产数据留在模拟中。

- `pose(center, scale_px, anchor)` 将图上点 p 投影为 `(p - center) * scale_px + anchor`。
- `ink(known, owned, selected, hot)` 接受已勘明、已纳管的两个编号数组及选择、悬停的单个编号。现场新测的区域从锚点向外浮现套色，国界只取决于纳管状态。
- `river(index)` 返回对应原河道顺序的高密度折线，保留所有原控制点，超界返回空数组。修改曲线时需同时调整 `tools/cartography/geodesy.py` 和 `scenes/world/plate.gd`，保证航线与水文一致。

两套印版共用一幅 4800 × 3040 浮雕。先按山系和补充支脊抬升地形，在河谷与海岸切坡，然后做确定性水力侵蚀，叠加西北光的自遮挡、顺坡刻线与陡坡交叉排线。两层地图使用相同的树林采样和田畴划分。全幅图版分辨率为 4800 × 3040，南岸版为 4680 × 3960。运行时按物理像素密度切换，内图在接缝处羽化。近景层能保持原图定位精度，镜头变化不重算地形。

- `art/atlas02/world.webp` 和 `coast.webp` 是印刷底色，需保留多级纹理。航海风玫瑰、星盘、月桂、叶饰、海岸水深线、陆地植物与网格均由制图工具绘制。
- `littoral.png` 控制图外陆地褪色，`tooth.png` 提供可平铺纸纹。纹理跟随图面移动。
- `parishes.png` 是南岸区界索引。红通道区号，绿通道对应最近的邻区，蓝通道为区界距离。以原图 (424,312) 为原点，每图幅单位 8 个像素。保留无损导入和最近邻过滤。
- 图题「大陆舆图」沿用原作[字模工具](../../tools/letterpress.py)的笔法，另刻「大」「陆」「舆」，「图」复用既有字模。山海注字使用 NorthHeading，海图数字与罗盘方位使用 NorthDial。字体出处见[美术来源](../../art/SOURCES.md)。

## 重制与验证

游戏直接使用已提交的图版。重制才需 Python、C++17 编译器、NumPy、Pillow、SciPy、Shapely 和 fontTools。在工程根目录运行下列命令。浮雕与校样位于 `.work/south/chart/`。如需对照，追加 `--output .work/south/chart/repeat` 将新图写到单独目录。

```sh
python3 tools/cartography/press.py --rebuild --proof
"$GODOT" --headless --path . --import
"$GODOT" --headless --path . --script res://tests/plate.gd
"$GODOT" --path . --audio-driver Dummy --resolution 1440x900 --disable-render-loop --script res://tests/plate.gd --quit-after 170 -- shots
```

2026 年 12 月 17 日，在 Apple M4、macOS 27、Godot 4.8 stable 的独立工程中检验。几何检查共 862 项。Metal 画面测试在 1280 × 800、1440 × 900、1920 × 1080 和 2560 × 1600 各核查 20 帧、1,787 项。使用 `shots` 的 1440 × 900 测试另核查 20 次 PNG 写入。各次错误数均为零。

测试包括原水文控制点、12 区套色、17 对相邻地区的共边、白榆湾勘明和纳管前后像素变化、12 区高倍锚点以及切回第一幅图时图像一致性。以上为图版本身的渲染测试。导航、版面和经济验收由主工程独立覆盖。
