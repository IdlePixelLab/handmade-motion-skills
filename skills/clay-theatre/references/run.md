# 生成与验收

## 先打开一个可用样例

[三秒捏草莓](gallery/berry.html) 是单独一个 HTML 文件。保存到本地后直接在支持 WebP、Canvas 与 JavaScript 的现代浏览器里打开。点「亲手捏」之后，两指合拢或向上提，按住小红果，最后提起绿叶。每一步都能轻点演示。它也能用来对照下方命令的输出。

## 运行环境

从本技能根目录运行示例命令。把生成目录改为自己的工作路径，给每次新工程取单独的名字。命令中出现的 `python3` 和 `blender` 可换为本机可执行文件的完整路径，含空格时用引号包围。

- 三维建模与渲染用 Blender 5 系列自带的 Python、NumPy、bpy 和 Cycles。本项目以 Blender 5.2.1 LTS 验证。AUTO 模式按可用设备选择 GPU 或 CPU。后台运行时带 `--factory-startup`，脚本会清空该独立进程的初始场景。
- 另用 Python 3.10+ 和 NumPy、带 WebP 支持的 Pillow 执行网页、统计和声音工具。环境缺库时可在工作区创建虚拟环境，运行 `python3 -m pip install numpy Pillow`。生成 MP4 需要带 libx264 的 FFmpeg。只渲染单图或 Blender 工程不依赖这些外部包。
- 所有素材由本地代码生成。请只把自己信任的 Python 场景脚本交给 Blender。示例包不含 Blender、FFmpeg 或第三方模型。

## 一条命令生成示例

以下各行是独立选项。默认生成 896×504 试片。完整乐园包括 264 个主镜头姿势、66 个操作机位补帧、三组各 49 个转台角度、13 个特写和两张 4K 图，耗时由硬件决定。先看计划或试一个姿势。

```sh
python3 scripts/make.py ../berry-test
python3 scripts/make.py ../berry-final --final --movie
python3 scripts/make.py ../park-study --example paris --study
python3 scripts/make.py ../park-plan --example paris --final --movie --dry-run
python3 scripts/make.py ../park-final --example paris --final --movie
```

`--study` 仅需本机 Python 标准库与 Blender，生成关键姿势和无声工程，不能与 `--movie` 同用。`--dry-run` 只列命令。可传 `--blender "/path/to/blender"` 和 `--ffmpeg "/path/to/ffmpeg"`。默认自动查找 PATH 里的程序和 macOS 的标准 Blender 路径。可选 `--reserve-gib 5` 在每张 PNG 前检查目标盘的剩余空间，给系统预留指定的 GiB 数。这个检查覆盖渲染帧，另留出网页、工程、封装和视频所需空间。

`make.py` 只在新目录工作。顶层包含 HTML 和可编辑的 .blend，指定 `--movie` 后还有 MP4。乐园完整版另有 `prints` 子目录。中间 PNG、检查报告和可选的声音文件留在 `media`。只分享顶层成品即可。控制台里的单项命令可用于单独复查。

## 为自己的题材分步生成

先用 [18 格的入门场景](construction.md) 或复制一个内置示例到工作目录。新场景与它的导入模块放在一起，避免给模块取名 clay、knead、press。以下用草莓演示命令，换成 `../bud.py` 时把试片姿势号改为 0,5,11,17，完整帧数改为 18，网页需要另写配置。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- assets/scenes/berry.py --out ../test --preset proof --frames 0,5,13,18,23,35
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- assets/scenes/berry.py --out ../frames --preset preview --width 1024 --grain 0.87 --samples 10 --frames all --save ../berry.blend --report ../build.json
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../berry.blend -P scripts/check_stage.py -- --poses 36 --report ../stage.json
python3 scripts/assess.py ../frames --count 36 --json ../pictures.json
python3 scripts/encode.py ../frames ../berry.mp4 --count 36 --hold 2
python3 scripts/player.py ../frames ../berry.html --config assets/web/berry.json
```

| 预设 | 默认宽度 | 采样上限 | 网格细节系数 |
|---|---:|---:|---:|
| proof | 896 | 6 | 0.57 |
| preview | 1280 | 12 | 0.81 |
| film | 1920 | 22 | 1.00 |
| print | 3840 | 48 | 1.16 |

- `--frames` 支持单个索引、逗号列表、不含右端的 `0:12` 和 `all`。从 0 开始。 `--width`、`--height`、`--detail`、`--samples`、`--grain` 能覆盖预设。`--no-dof` 方便查穿模，`--no-denoise` 方便对照小压痕。可用 `--device CPU` 排查 GPU 问题。
- `--save` 会烘焙时间线，指定新文件名以免覆盖。配合 `--no-render` 可只保存工程。`--resume` 跳过相同尺寸且文件头尾完整的 PNG。它不比较相机、脚本、采样和材质，改过这些内容时换目录。
- `encode.py` 与 `player.py` 只认连续、同分辨率的 `pose-000.png`、`pose-001.png` 等。试片和成品请放在不同目录。`--hold 2` 表示二十四帧时间线每个姿势保持两帧，网页里的 rate 应为 12。想改变速度，工程、视频、网页和声音要一起调整。
- 视频使用 H.264、YUV 4:2:0 与 BT.709。编码器默认拒绝覆盖已有视频。传入 `--audio` 时会把音轨截断或补齐到影片长度，网页和工程的 WAV 要提前对齐。

## 网页配置

从 `assets/web/berry.json` 复制最简单的配置。HTML、CSS 和 JS 模板放在同目录下。生成器把 WebP 画面、缩略图和可选 WAV 打包进单文件。播放器在当前画面附近解码少量帧，拖动控制已制作好的三维姿势。需要自由改变模型时打开 .blend。

- 顶层需要 title、subtitle、alt、rate、views 和 stages，可加完工提示 finish。全部画面采用 16∶9。每个 view 写 name、icon 和 pose。提供一到三个视图。icon 可取 sun、sunset、moon，第一项对应首屏。可选 from 把该时刻的背景主题延伸到之后的姿势，按时间排序。
- stages 是一至九个依次衔接的动作。每步给 name、tip、action、end、hit、xy、color。end 是这一段结束姿势，下一步从同一格开始。hit 是接触声位置，满足上一步末格 < hit ≤ end。末步 end 等于姿势总数减一。xy 是提示图在画面上的归一化坐标，左上角为原点。color 是六位十六进制色值。
- 各动作的输入如下。手势可做一半松开再继续。大部分动作越过约三分之二后松手会自动收尾，盖章等到 hit 后松手才起章。「退一步」先撤回当前进度，再退到上一步。点彩条可跳步。

| action | 手势 |
|---|---|
| roll | 向下擀压 |
| coil、wind | 围绕 xy 转动 |
| lift、float | 向上提 |
| pinch | 双指靠拢，或单指向上、向侧面拉 |
| stamp | 按住直到 hit，松手再抬章。可用 release 指定压到底时的提示 |
| spark | 点按，放映余下动作 |

- `--hand` 接受一组稀疏的操作机位 PNG，按原姿势号命名，沿用主片的画幅。乐园只补拍 `--shot workshop --frames 91:134,200:223` 两段。互动页的手作模式优先使用这些视角，其余索引沿用主片。放映模式依然有跟拍。另换镜头时重新校对 xy。
- 转台用 `--day-turn` 指定第一组，`--night-turn` 指定最后一组，三时刻时可用 `--dusk-turn` 指定中间组。每组帧数为大于等于 3 的奇数。中间角度与对应 pose 共用构图。arc 是从正面到一侧的角度。转台组内尺寸固定，不同组之间可不同。
- 有特写时传 `--details`。details 为按编号排列的 `[标题, 图注]` 列表。defaultDetail 可在顶层或某个 view 中指定。各 view 的 targets 元素形如 `[特写编号, 横半径, 纵半径, [最左x,y], [正面x,y], [最右x,y]]`。位置样本按相机角度均匀采集，至少一个，半径和坐标都要归一化。播放器在角度间插值，重叠时选距离最近的目标。cuts 是递增的 `[起始姿势, 特写编号]` 对，用于放映过程中「看特写」的选图。
- `--audio` 接受时长与画面匹配的 16 位 PCM WAV，单声道或双声道。浏览器等待用户操作后才播放。无声音、特写或转台时可以直接省略对应参数和未使用的配置项。

## 检查成品

1. `assess.py` 会报告亮暗极值、相邻姿势重复、较大的亮度变化和跳动。用 `--region X Y WIDTH HEIGHT` 看局部，循环动画可加 `--loop`。检查每一个警告对应的切点。刻意的特写切换也会触发提示。
2. 重新加载保存的工程运行 `check_stage.py`。它核对打包图片、时间线、恒定插值和带 Press map 形态键的局部泥坯。用 `--audio 文件.wav` 可逐字节核验包内音轨。可传 `--rim "Disc for the stamp" 119 123 127` 检查圆泥片的凹面和自由边，具体假设见 [压边小样](imprint.md)。它针对本库烘焙的工程，假设没有额外的手工曲线。
3. 下载或拷贝单文件到另一个目录，离线打开。先看首屏，再实际完成一次全部步骤，验证播放、倒放、退出、全屏、画面宽度变化和触屏输入。角度两端点同一件物体，退出特写后保留角度。检查移动端字幕不会盖住操作按钮。
4. 看 MP4 的首尾和三个触点。确认音效落在接触附近，停格没有被补帧。短片、网页和 .blend 的时长应相同。
