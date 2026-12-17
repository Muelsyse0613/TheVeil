# 《天幕》0.2 · 国务器物

界面的九件器物均由本项目的 Blender 脚本建模，再用 Cycles 正交渲染。模型只在离线制作时使用。游戏读取 `art/cabinet/` 下的透明 PNG。没有导入外部模型、照片、纹理、字形或生成式图片。

## 图形与用途

画面长边以非零透明度的像素包围盒测量。九个文件均为 512 × 512，RGBA 8 位，保持手柄、麦芒、书签等细节完整。列出的尺寸是物体实际占用的宽和高。

| PNG | 像素 | 用途 | 辨识特征 |
| --- | --- | --- | --- |
| [treasury](../../art/cabinet/treasury.png) | 406 × 478 | 国库 | 收口红革钱袋、齿边金币、铸造罗盘纹 |
| [food](../../art/cabinet/food.png) | 472 × 483 | 粮食 | 靛青双条纹麻袋、露出的谷粒和成束麦穗 |
| [coal](../../art/cabinet/coal.png) | 484 × 440 | 煤炭 | 铆接倾卸车、冷光轮缘、带层状断面的无烟煤 |
| [morale](../../art/cabinet/morale.png) | 298 × 486 | 民心 | 绿色搪瓷风灯、玻璃罩、交叉护丝与灯芯火焰 |
| [build](../../art/cabinet/build.png) | 482 × 442 | 营建 | 黄铜量角直尺、钢尖分规与微调螺杆 |
| [teams](../../art/cabinet/teams.png) | 481 × 472 | 队伍 | 皮带束紧的羊毛毯、帆布背囊、图筒与袖珍罗盘 |
| [research](../../art/cabinet/research.png) | 466 × 484 | 科研 | 铜制折射望远镜、寻星镜、伸缩三脚架 |
| [ledger](../../art/cabinet/ledger.png) | 483 × 356 | 账簿 | 绿皮包角账册、双栏格线、红色书签和金属蘸水笔 |
| [agenda](../../art/cabinet/agenda.png) | 482 × 374 | 待决 | 折叠公函、丝带与朱红火漆，印纹和金币相同 |

## 重建

从项目根目录运行。已在 macOS 上使用 Blender 5.2.1 LTS 的内置 Python、Cycles CPU、5 线程、72 采样和 OpenImageDenoise 验证。下列命令会重写九个 PNG。

```sh
/Applications/Blender.app/Contents/MacOS/Blender \
  --background --factory-startup --disable-autoexec --threads 5 \
  --python-exit-code 1 --python tools/cabinet/cabinet.py
```

校样时可另给输出目录、边长、采样数和一个或多个器物名。省略器物名会按上表顺序依次重建。

```sh
/Applications/Blender.app/Contents/MacOS/Blender \
  --background --factory-startup --disable-autoexec --threads 5 \
  --python-exit-code 1 --python tools/cabinet/cabinet.py -- \
  --output .work/cabinet-proof --size 512 --samples 24 coal morale
```

## 制作与核对

- [studio.py](../../tools/cabinet/studio.py) 负责几何工具、程序化材质、灯光和相机。以所有实例和曲线的实际顶点确定正交构图。每个场景将造型随机种子重置为 1931，将 Cycles 采样种子重置为 1901。
- [reserves.py](../../tools/cabinet/reserves.py) 和 [foundry.py](../../tools/cabinet/foundry.py) 制作上栏四件。煤块先求凸包再细分断面。风灯在透明灯罩内安放了火焰网格与局部光源。
- [survey.py](../../tools/cabinet/survey.py) 和 [papers.py](../../tools/cabinet/papers.py) 制作下栏五件。望远镜的镜筒与目镜共轴，账簿的格线跟随书页弧度，信封的折缝、丝带和火漆分层建模。
- 检查了图像尺寸、透明边界、非零透明度包围盒和内容唯一性。上栏按 38 像素、下栏按 55 像素，另将全套按 46 像素合成到深色底上检查轮廓与对比度。缩小校样不包含引擎滤镜与屏幕缩放效果。
- 在同一本机环境将九件器物连续重建到独立目录，逐件比较解码后的 RGBA 数据，9 张与交付图逐像素一致。原始 PNG 总计 2,960,485 字节，物体包围盒长边占画幅 93.36% 至 94.92%。不同版本的渲染器、降噪器或色彩管理可能产生像素差异。
