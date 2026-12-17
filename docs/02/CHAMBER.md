# 南岸研究院 · 圆顶观测室

[观测室](../../art/chamber/room.png) 是一幅 2240 × 1400 的横向实景背景，比例 16∶10。房间、望远镜、桌上器具、城市剪影、天空和悬尘都在本地 Blender 空场景中生成。光源、材质和烟尘由脚本配置。渲染前会检查外部图片和链接库的数量，两项均为零才会出图。

## 构图

相机放在观测室南侧，镜头离地 1.39 米。目镜在左下，物镜指向右上方的天窗。细粗调杆、寻星镜、分度轮与赤道仪的交会处是画面焦点。前景压着铜栏杆、观测记录及乳白灯罩，后面依次为主镜、储存底片的抽屉柜、拱窗、城市屋脊及电报线。室外天光穿过圆顶导轨间的开缝，只有工作台和观察栏附近有较强的琥珀色灯光。

| 位置 | 距左边 | 距上边 |
| --- | ---: | ---: |
| 目镜 | 26.5% | 80.5% |
| 赤道仪交点 | 64.6% | 56.1% |
| 镜筒中心 | 66.8% | 46.6% |
| 物镜罩中心 | 86.7% | 29.8% |

左侧四分之一和上方穹顶压低亮度，给界面文字留出空间。建议保持原图比例。16∶9 屏幕等比铺满时，上下各裁去原高度的 5% 仍能保留整支望远镜。右上天光和左下灯罩较亮，覆盖文字时可分别控制局部遮光。

## 重建

使用 Blender 5.2.1 LTS 和内置 Python，在项目根目录运行。正式图用 Cycles CPU、四个线程、48 采样上限、固定种子与 AgX 色彩变换。景深基于实际镜头焦距和焦平面，柔光由 Blender 合成器计算。

```sh
blender=/Applications/Blender.app/Contents/MacOS/Blender
"$blender" --background --factory-startup --threads 4 --python-exit-code 1 \
  --python tools/chamber/light.py -- --width 2240 --samples 48 --output art/chamber/room.png
```

改灯光或镜头时，先在独立目录输出小样。

```sh
"$blender" --background --factory-startup --threads 4 --python-exit-code 1 \
  --python tools/chamber/light.py -- --width 960 --samples 12 \
  --output .work/south/observatory/preview.png
```

[主脚本](../../tools/chamber/light.py) 里可调 `--eye`、`--aim`、`--lens`、`--aperture`、`--density` 和 `--ev`。注意旋转穹顶会改变直射光经过的区域。重做精修图时先检查轨道遮挡和镜筒高光。

## 几何与验证

- [forge.py](../../tools/chamber/forge.py) 构造回转件、曲管、板件、螺栓和型钢，按材料及倒角尺寸合批。
- [enclosure.py](../../tools/chamber/enclosure.py) 和 [gallery.py](../../tools/chamber/gallery.py) 构造 18 开间的环墙、拱窗、半径 8.16 米的穹顶、旋转轨道、检修平台、弯梯和传动链。
- [telescope.py](../../tools/chamber/telescope.py) 围绕镜筒轴、极轴和赤纬轴安排镜组、转动件、刻度、配重和立柱内的齿轮组。物镜直径约 0.94 米。
- [study.py](../../tools/chamber/study.py)、[surface.py](../../tools/chamber/surface.py) 和 [distance.py](../../tools/chamber/distance.py) 分别处理桌案与灯具、材质、窗外远景及被光束照亮的尘埃。

[clearance.py](../../tools/chamber/clearance.py) 从遮光罩前方发出平行于主光轴的测试线，检查墙、穹顶、楼梯和室内陈设。旧开度下光轴能穿过，物镜一侧的边缘光线却被轨道挡住。调整一边导轨 3.75° 后，中心、覆盖物镜的 12 圈和外侧的余量圈共 1665 条测试线全部通过。检查针对网格遮挡，不模拟玻璃折射或成像精度。

这次出图包含 248,977 个场景网格面，另有一个六面体限定体积散射区域，均为倒角修饰器计算前的统计。在同一台 Mac 上以 592 × 370、6 采样、单线程分别重建两次，解码后逐像素比较 RGB，差异为零。此项只验证几何、材质、灯光与取景的可重建性，游戏中的压暗、虚焦和文字交互由研究院界面另行处理。
