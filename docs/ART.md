# 素材再制作

试玩与导出只需 Godot 和工程中的成品。以下工具供修改素材时使用，运行后会覆盖对应的生成文件。建议在单独解压的源码副本中试做。来源与许可见 [素材清单](../art/SOURCES.md)。

## 场景

工程采用 Y 向上、车头朝局部 +X 的约定。区域镜头为 38° 正交俯视，大陆视角为 56°。各地使用独立网格，铁路、建筑定位、烟源、灯位和活动范围存放在同名 JSON 中。一次只挂载当前地区。树、轨枕、行人、窗光和烟雾按用途批量绘制。

在项目根目录运行以下命令。独立的 Python 环境需要 NumPy、SciPy、Pillow、Shapely 和 fontTools。

```sh
python3 tools/model/build.py lib A B C D E W
python3 tools/model/survey_maps.py
python3 tools/model/lines.py
python3 tools/model/engravings.py
```

- `lib` 生成 `works.glb` 及列车轮组的着色器片段。建筑细节主要在 `heritage.py`，蒸汽机车和轨道在 `railway.py`，船坞与船只在 `harbour.py`，人物在 `crowd.py`。
- A 到 E 分别对应灯港、穗谷、铁松岭、镜山口和北汀，W 是大陆图。调整单个地区时可只传对应字母。改变共享构件时一并重建 `lib`。
- 地形和线路的辅助纹理由 `survey_maps.py` 与 `lines.py` 烘焙。修改地图时同步重建 W 和两套纹理，并运行 `tests/survey.gd`，确认水陆判定、地名选点和轨道套印。
- 面板的铜版插图由建筑几何投影、遮挡计算和排线生成。大陆图地名由引擎投影，随视口避让。未勘明的地区由材质混合纸纹、斜线和地貌，收到回电才逐步显影。

运行 `python3 tools/materials.py` 可联网重新取得 [14 组材质](../art/SOURCES.md)。上游文件放在 `.work/materials/`。用 `"$GODOT" --path . --script res://tools/bake_surfaces.gd` 在有 GPU 的窗口环境重建纹理数组。制作树叶和气象场的入口分别是 `tools/grow.gd` 和 `tools/weather.gd`。成品纹理已随源码提供。

## 界面、字体和声音

```sh
python3 tools/letterpress.py --proof
python3 tools/mark.py
python3 tools/frontispiece.py
"$GODOT" --headless --path . --script res://tools/emblem.gd
python3 tools/insignia.py
python3 tools/crests.py
python3 tools/gauges.py
python3 tools/stationery.py
"$GODOT" --headless --path . --import
```

- NorthLine 的 51 个汉字在 100 × 112 网格上逐字绘制。校样位于 `.work/shots/type.png` 与 `.work/shots/final-sorts.png`。片名、五区地名、地图题头、重要电报、声音与试听、时光与镜头、存档室、调度台、北汀铁路局、工程局和三个结局使用同一套字。新标题缺少任一字形时整行切到备用标题字体。
- 其他字库已附运行子集。若要重新生成，在单独目录备好 `NotoSerifSC.ttf`、`NotoSansSC.ttf`、`Cinzel.ttf` 的上游变体文件以及 `Zhuque.ttf`，运行 `python3 tools/fonts.py 上游字库目录`。不要省略随包许可。
- 机械调度台的表壳、铜框、按键和调速杆按部件在 Blender 中建模和渲染，详见[建模工具](../tools/instruments/API.md)。指针、刻度、文字、手柄位置与热区由游戏实时控制。

## 重建声音

`audio/` 已含 34 个 44.1 kHz、16 位立体声 WAV。运行、导入和导出均可离线完成。下面的步骤仅用于从头制作声音，前两条命令联网下载原料到 `.work/foley/`。需要 Python 3、NumPy、SciPy、FFmpeg 与 curl。校验或联网失败时，可继续使用源码包中已混好的声音。

```sh
python3 tools/fieldrecordings.py
python3 tools/instruments.py
python3 tools/sound.py
"$GODOT" --headless --path . --import
```

- `tools/recordings.json` 固定 31 份 Freesound 公开 HQ 音频的作者、许可页、文件地址与 SHA-256。`tools/instruments.json` 固定 [VSCO 社区版](https://versilian-studios.com/vsco-community/) 的提交和 19 个琴键或弦乐单音。两种下载程序都检查摘要。完整署名见[录音清单](../art/licenses/FieldRecordings.txt)。
- `tools/sound.py` 的 `operations` 和 `notifications` 从原始动作里剪出近场声音。去除低频碰麦和过强高频，在真实房间脉冲响应中卷积，保留干声的起音。单次操作使用最强 65 毫秒窗口定标，短音及三种提示保留 PCM。月历翻页仍沿用文件名 `date_bell.wav`。
- `endings` 记录三份原创钢琴、中提琴和大提琴声部的音高、时值、力度与声像。`loops` 对十条环境声做跨接点交叉淡化。环境与结局乐曲在引擎导入时压缩为 QOA。
- `audio/soundscape.gd` 独立控制操作、提示、场景与音乐。轻触、翻页、调速和印章有轮换片段。操作声不能抢占提示声，密集输入会合并。场景按当前相机与建筑、车头的投影计算声像。读档恢复事件记录，保留玩家当前的混音偏好。
- `tests/acoustics.gd` 采集游戏内部测试总线，`tests/sound_ui.gd` 用视口输入测试推子。两者均在带图形的窗口运行并传递 `-- --listen`。测试输出在游戏进程内部衰减或静音，不采集麦克风，不改变系统音量。

### 录制分章试听

```sh
mkdir -p .work/foley
"$GODOT" --path . --resolution 1440x900 --script res://tests/listening.gd --quit-after 4300 -- --listen
ffmpeg -i .work/foley/listen.wav -f ffmetadata -i tools/listening.txt -map 0:a -map_metadata 1 -map_chapters 1 -c:a aac -b:a 224k -af "volume=8dB,afade=t=in:d=0.22,afade=t=out:st=51.23:d=1.07" -movflags +faststart .work/listen.m4a
```

前 29 秒依次为灯港拆信、翻页与点选、变速、展开地图、派出工兵、五月回电、重读、进站、码头和矿场。后半段在「声音与试听」中点播预警、到货与一段结局音乐。分章时间按这次录音标记，重新录制可能相差几帧。

## 重录实机剪辑

`tests/film.gd` 使用 T3 的指令顺序，跳过等待月份，控制游戏镜头、照明和界面显隐。预览视频包含结局。使用独立录制目录避免改变实际游戏的默认窗口。下列命令只记录 Godot 的画面与音频。

```sh
python3 tools/reel.py
"$GODOT" --path .work/camera --headless --import
"$GODOT" --path .work/camera --script res://tests/film.gd --write-movie "$PWD/.work/north.avi" --fixed-fps 30 --disable-vsync --quit-after 2800 -- --listen
ffmpeg -i .work/north.avi -map 0:v:0 -map 0:a:0 -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 5 -crf 16 -preset medium -g 60 -c:a aac -b:a 192k -af "volume=8dB,afade=t=in:d=0.4,afade=t=out:st=75.34:d=1.04" -movflags +faststart .work/north.mp4
```
