# 定格与检查

## 多针成形时，何时离开主角

1. 圈出最值得贴近的一针。用同一画面里的毛团、针尖和压短的绒面交代手势，把上一处已完成的景物交还给浅景深。若要表现的恰好是后方针脚，先把焦点移过去，再判断是否需要加线。
2. 分别检查耳尖最高点、帽沿偏移最大处和脚掌落地。给每个部件标记最终回稳姿势。最后一个落稳后可先试留三至五个姿势。镜头要后退也等到这里再动。道具仍在回弹时离开，观众会把整个动作读成一下弹出。
3. 一件小事就能让玩偶有意图。先让一个显眼的小物动起来，再让视线、头、手依次回应，衣角或耳尖迟一点落下。只在确实接触时压低软道具。原速、静音、缩至手机宽，能指出针压在哪里、哪个部件最晚停、玩偶在回应什么，再检查原尺寸皮毛和声音。

拍摄前写一行分镜。例子见 [信封与邮包](acting.md)。换成小熊，可从脚掌压地拍到眼睛睁开，最后等背带扣弹回。扣子落定后再让小熊握住背带，必要时切全身。

## 先写动作

给镜头一个动词。用八至十二张小图排动作，先做预备、发力、停住、回落。手腕可以比肩晚一个姿势，围巾和耳尖再迟一两个姿势。静物保持静止，灯光和相机只在叙事需要时动。每个变化都要能从上一张图解释出来。

- 布偶围绕关节转动。脚掌承重时固定在地上，头动时让眼睛、耳朵和毛丝跟随同一个父对象。
- 把眨眼的眼珠和高光放进同一组。一拍合上，两拍张开。将开合量下限设为接近零的正数。
- 行进按路径弧长计。车轮转角取路程除以半径，车体方向由前后接触点的连线确定。示例见 [mailrail.py](../assets/scenes/mailrail.py)。
- 软物可以分节，例如把长围巾分成两段，让末端晚一点追上。避免对整幅画面变形。循环镜头要让每个可见动作的速度和位置都能接回开头。

- 从散毛过渡到成品时，参照 [成形动作](felting.md) 分开计算永久收紧和瞬时压痕。单向成形片通常停在成品，检查原片时省略 `--loop`。

## 把姿势写进工程

`build(s)` 在全片只运行一次。用 `s.track(obj, "rotation_euler")` 登记会变的属性。也可以是 `"location"`、`"scale"`，省略属性时三者都会登记。子对象随父对象一起动时，只需登记有独立动作的部件。

返回的 `pose(t)` 接收 `t = i / POSES`，从 0 开始，不采样 1。直接写出绝对值，不用 `+=`。每帧重新摇随机数或重新生成毛丝会让角色表面闪动。若要让角色停住，就让一段相邻姿势取相同的值。

```python
from math import sin, tau

# 放在 build(s) 内。shoulder 和 wrist 已按顺序建立父子关系。
s.track(shoulder, "rotation_euler")
s.track(wrist, "rotation_euler")

def pose(t):
    phase = tau * t
    shoulder.rotation_euler.y = .42 + .32 * sin(phase)
    wrist.rotation_euler.y = .17 * sin(phase - tau / s.motions)

return pose
```

每个姿势占 `--hold` 个时间线帧，整段使用常量插值，默认 `--hold 2`。用同一个值渲染和编码。第 i 个零起始姿势在 Blender 第 `1 + i × hold` 帧。时长为 `POSES × hold ÷ 24` 秒。输出每秒 24 帧，不补中间姿势，不开运动模糊。普通动作每秒 12 姿势，8 秒对应 96 个姿势和 192 个时间线帧。快速动作整段可用 `--hold 1`，要混用节奏时在一拍一时间线上显式重复停留的姿势。

## 渲染步骤

只执行可信的场景脚本。Blender 入口在独立后台进程里建立空场景。`--disable-autoexec` 不会阻止指定的 Python 文件执行。把 KIT 设为解压后的 Skill 目录，项目文件另存。以下命令在包含 `felt-stopmotion/` 的目录执行，适用于 Bash 或 Zsh。

```bash
KIT="$PWD/felt-stopmotion"
BLENDER=blender
# macOS 应用安装时可以用下面这行
# BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
SCENE="$KIT/assets/scenes/starpost.py"
render_felt_scene() {
  "$BLENDER" --background --factory-startup --disable-autoexec --python-exit-code 1 -P "$KIT/scripts/render.py" -- "$SCENE" "$@"
}

# 快看剪影和关键时刻。抽帧单独放一个目录
render_felt_scene --out work/layout --preset proof --frames 0,4,22,36,60,80,95
# 原尺寸检查主角和道具。城堡全景定帧
render_felt_scene --out work/cover --preset print --width 3840 --frames 4 --density 1.25 --samples 40
# 循环动画与可编辑工程
render_felt_scene --out work/poses --preset film --frames all --hold 2 --density .96 --save work/StarPost.blend --report work/build.json
# 换成竖构图的雪夜定帧
SCENE="$KIT/assets/scenes/winter.py"
render_felt_scene --out work/winter --preset print --width 2400 --density 1.17 --save work/Juniper.blend
```

| 预设 | 默认宽度 | 采样上限 | 密度倍率 | 几何细分倍率 | 用途 |
|---|---:|---:|---:|---:|---|
| `proof` | 800 | 5 | .045 | .63 | 看走位、构图和穿插，毛少 |
| `preview` | 1152 | 12 | .48 | .84 | 看色彩和材质分区 |
| `film` | 1920 | 20 | .79 | 1 | 动画 |
| `print` | 3200 | 48 | 1.18 | 1.1 | 高分辨率静帧 |

- 默认取姿势 0。`--frames 3:12` 取第 3 至 11 号，`--frames all` 才输出全片。每次使用独立文件夹，文件名为 `pose-000.png` 等。
- `--width` 按场景宽高比计算高度。指定 `--height` 时要重新检查构图。`--samples`、`--detail`、`--density` 覆盖预设。`--density 0` 可单独检查底材。对比时每次只改一个参数。
- `--device AUTO` 自动寻找 Cycles GPU 后端，找不到时用 CPU。GPU 内存紧张时先降低远景毛量，或改用 `--device CPU`。`--no-dof` 关闭景深，`--no-denoise` 关闭去噪。
- 用同一机位逐项检查美术效果。对比底材时分别跑 `--density 0 --plain-felt` 和 `--density 0`，然后恢复正常密度看轮廓。用 `--no-stitches` 隐去 `s.stitch` 排出的线段，普通绳线仍在。雪夜场景另有 `--shot no-spill`，只关闭提灯周围三盏局部点光，保留灯罩发光。每次试拍单独存放。
- `--no-render --save work/scene.blend` 只保存工程，仍要传 `--out`。保存的文件含相机、灯、几何、材质及登记的动作曲线，打开后用 F12 渲染。只有场景脚本自己引入外部资源时才需要另行打包它们。
- 中断后，仅在内容、种子、尺寸和设置一致时复用姿势目录并加 `--resume`。更换主题或修改构图要从新目录开始，以免混入旧帧。不要把抽帧文件夹当成完整序列。

如果 macOS 上 Blender 在写出 `FELT` 构建报告之前就崩溃，先用最小场景检查启动环境和脚本报错。后台运行可加 `-noaudio`。宿主沙盒拒绝启动时，按照宿主权限流程处理。显卡后端有问题可用 `--device CPU` 排查。

## 检查和编码

以下命令用普通 Python 3.10 或更高版本。图片检查另需 Pillow 10+ 和 NumPy。编码器用 Python 标准库调用提供 libx264 的 FFmpeg，可用 `--ffmpeg /path/to/ffmpeg` 指定可执行文件。默认输出无声。需要加入已获授权的音效或用户提供的音轨时，可以用 `--audio track.wav`，音频会补齐或截至画面长度。

```bash
python3 "$KIT/scripts/assess.py" work/cover/pose-004.png
python3 "$KIT/scripts/assess.py" work/poses --loop --count 96 --json work/quality.json
python3 "$KIT/scripts/encode.py" work/poses work/StarPost.mp4 --hold 2 --count 96 --crf 16
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_frames,duration -of default=nw=1 work/StarPost.mp4
```

乐园样片的声音来自 [starpost_foley.py](../scripts/starpost_foley.py)。这段程序用 NumPy 按弯道距离、车速和烟团时刻合成木轮撞击、蒸汽、汽笛与远处鸟鸣，长度固定为 8 秒。它对应 `starpost.py` 的镜头和运动节奏。换主题时从动作和空间重新设计音效。渲染入口默认保存的工程只含画面和动作。需要时可以在 Blender 的视频序列编辑器中从第 1 帧导入 WAV 并打包到工程。用下列命令可从头重建带声影片。

```bash
python3 "$KIT/scripts/starpost_foley.py" work/StarPost-fx.wav
python3 "$KIT/scripts/encode.py" work/poses work/StarPost-with-fx.mp4 --count 96 --hold 2 --crf 14 --audio work/StarPost-fx.wav
```

1. 序列应从 0 连续编号、同尺寸、等于预期姿势数。编码时奇数边长向右侧或底部补齐到偶数。`--replace` 只用于明确要覆盖的 MP4。
2. 检查报告在缩略图上估计亮度范围、极亮和极暗面积、相邻帧亮度变化和重复姿势。`--region X Y W H` 可只检查静止背景或眼睛区域。`--strict` 遇到警告就返回非零退出码。主动留白或故意停顿可能触发警告。
3. 循环片看 `lastToFirst` 是否接近 `stepMedian` 至 `stepP95` 的常见变化量。首尾无需完全相同。再看最后三个和最初三个姿势，连播两圈，判断有没有顿挫、穿模、跳光或被裁掉的动作。
4. 对照实际编码文件的帧率、时长、清晰度和音频。把关键输出及可复用的场景代码交给用户。
