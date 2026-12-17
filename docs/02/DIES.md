# 南岸研究院 · 科技勋章与器物

这组图由 Blender 的三维网格、程序材质、正交相机和五盏面光源生成。每次从空场景开始，所有细节均由脚本构造，包括卡尺的刻线、房屋的砖缝和叶片的卷边。渲染过程不加载图片、纹理文件、外部模型或环境贴图。

每项技术有两份独立的透明底 PNG，文件名对应 [技术数据](../../data/academy.json) 的键。「研究次序」各行使用 `art/dies/<id>.png`，研究院左侧的大图使用 `art/dies/<id>_object.png`。树上的小图记单独用 [矢量路径](../../tools/orrery.py) 刻制。前者为深色珐琅、黑铁滚边和黄铜浮雕。后者单独调整朝向、厚度和构图，省去勋章底盘、边框及附加星饰。

| 技术键 | 图案 | 造型线索 |
| --- | --- | --- |
| `ephemeris` | 尘带星历 | 天球仪、刻度环、日轮与两颗珐琅行星 |
| `joint` | 多站联测 | 同指一颗星的两座观测穹顶、铜肋与镜筒 |
| `clock` | 电报校时 | 校时表、上弦把头、触钮、独立小秒盘 |
| `block` | 闭塞行车 | 铁路臂板、双色灯片、连杆和检修梯 |
| `gauge` | 标准量具 | 内外量爪、游标和滚花锁紧螺钉 |
| `lathe` | 精密机床 | 阶梯带轮、卡盘、工件、刀架和走刀丝杠 |
| `vent` | 粮仓通风 | 五片弯扭叶、卷边与螺接轮毂，器物版取出叶轮 |
| `insulate` | 隔热库房 | 砖石山墙、双扇仓门、银色雪花脊饰 |

## 重建

在仓库根目录运行以下命令。本次使用 Blender 5.2.1 LTS，Cycles 的 CPU 渲染器，固定采样种子。默认输出为 768 × 768、48 采样、8 位 RGBA，离线运行即可。

```sh
blender=/Applications/Blender.app/Contents/MacOS/Blender
"$blender" --background --factory-startup --threads 5 --python-exit-code 1 \
  --python tools/dies/strike.py -- --out art/dies
```

下面的命令可在独立目录检查某两枚勋章的小尺寸外观，不改正式文件。

```sh
"$blender" --background --factory-startup --threads 5 --python-exit-code 1 \
  --python tools/dies/strike.py -- ephemeris lathe --size 102 --samples 25 \
  --format badge --out .work/dies-preview
```

`--format` 可取 `badge`、`object` 或默认的 `both`。几何和纹理工具在 [metalwork.py](../../tools/dies/metalwork.py)，器物与底座在 [badges.py](../../tools/dies/badges.py)，灯光、镜头与输出参数在 [strike.py](../../tools/dies/strike.py)。器物版由顶点范围确定镜头中心和视幅，精修器物时可在 `TILTS` 中单独改角度。正式导入交由主工程整合者执行。

## 交接检查

8 个键均与技术数据一致。16 张 768 像素成图的外边缘完全透明。以不透明度达到一半的像素测量，每张图的主体均为一个连通区域，勋章直径占边长约 97.14%，独立器物长边占 87.63% 至 88.02%。另以 102 像素直接渲染并查看 8 枚勋章，单独重做天球仪与车床的小样，解码后的 RGBA 像素逐点相同。这些检查覆盖离线成图，界面缩放和玩家操作由主工程验收。
