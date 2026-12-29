# 从一针到一个回应

[六格动作图](gallery/delivery.jpg) · [第六针和来信的连续片段](gallery/delivery.mp4)

## 先让观众跟上一件事

把画面缩到 360 像素宽，先不开声音。观众能否看出这团毛醒来了，注意到一件事，做出了回应？若只看见头在转，把第一镜留给引起注意的物件，第二镜让手和视线指向一个明确的位置。最后再拍环境。没有角色的题材也可这样安排，例如种子绒散开，一只松动的伞翼先偏向窗外，随后飘走。

《星星邮车 · 第一封信》用一颗星串起绣绷、塔尖、车里的信和邮包。将第六针留给邮差。以下是本片的选点，换角色后重新排练。表中编号从 0 开始，每秒 12 个姿势。在每个姿势停两帧的 Blender 工程中，第 j 个姿势从第 2j+1 帧开始。

| 姿势 | 看哪里 | 离开这一镜的条件 |
|---|---|---|
| 0–69 | 草地、河湾与城墙，先听两下紧接的落针 | 远处塔座已能接住下一团蓝毛 |
| 70–90 | 蓝绒压短，绣星跟着塔尖抬高 | 星星露全，观众认出它 |
| 91–116 | 两边花树和铁轨 | 树冠不再抢走下一针的视线 |
| 117–149 | 奶白毛团被戳下。耳朵、眼睛和帽檐依次归位 | 帽子落下后还会回弹，约 146 落稳，150 才切远 |
| 150–168 | 邮车驶近，小兔转头 | 车厢进到能接特写的位置 |
| 169–181 | 171 附近信封跳起，星形封印露出 | 信回到车厢里 |
| 182–201 | 小兔转向邮包。手套先抬起，193–195 轻拍袋盖 | 布料鼓回来，视线抬起 |
| 202–215 | 回到全景，另一只手向邮车挥动 | 给停靠和挥手留一个结尾 |

## 换成一只小熊

[背带扣松了](gallery/button.mp4) 只用 [一个脚本](../assets/scenes/button_bear.py)。右边的扣子先翘起来，小熊低头看，等耳朵停下再抬爪。用弧线从衣扣的侧面接近，否则手套会在瞄准时擦过衣扣。第 23–25 格接触，手放开后抬眼。下面的命令从技能根目录运行。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- assets/scenes/button_bear.py --out ../bear/poses --preset preview --frames 0,5,11,19,23,25,35 --save ../bear/prop.blend
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../bear/prop.blend -P scripts/check_stage.py -- --range 17 32 --part "Round ear" --part "Paw.001" --contact "Paw.001" "Turned disc.001" --expect-contact 23 25 --max-depth .025 --min-margin .025 --report ../bear/reach.json
```

## 一条时间表，三种用途

[star_cues.py](../assets/scenes/star_cues.py) 用 [CueMap](../assets/lib/beats.py) 将输出姿势映射到原有动作。动画按正向映射求姿势，拟音和标记用反向映射定位事件。输出六次触点为 14、30、53、76、98、123。先保证落针和拔针都可读，再调整针与针之间的空拍。改完时间表要更新 [交互分段](../assets/workshop/six.json)，再运行构建计划检查触点和回应的起始格。整片时长变化时也要调整拟音尾端。

```python
from beats import CueMap, clear_after, hold

clock = CueMap([(0, 0), (14, 16), (30, 36), (53, 58), (215, 220)])
hit = round(clock.frame(128))             # 第六针在输出姿势 123
wide = clear_after({"ears": 139, "eyes": 138, "hat": 146}, read=4)
press = hold(193, 190.7, 193, 193.2, 196.6)
```

`hold(j, on, land, leave, out)` 在接近、停留、离开时从 0 升到 1 再回到 0。保持 `on < land <= leave < out`。前移或后移其中一个动作可产生重量感。每一格都以角色初始值或本格的基础动作为起点，避免倒放、跳帧时积累误差。

## 目光、手套和接触

- [delivery.py](../assets/scenes/delivery.py) 中 `actions` 找到有星封的信、邮包、手套和关节。车厢减速时，车轴跟着减速，蒸汽仍按自己的时间散开。让信先跳一下，再把动作从脖子传到躯干、手和耳朵，接触后压低袋盖。若看不清关系，先检查道具上是否有相同的视觉线索。
- [puppet.py](../assets/lib/puppet.py) 的 `aim_sleeve(shoulder, paw_offset, target, weight, home, stretch=.085)` 适合沿局部 −Z 的短袖，手心偏移位于局部 YZ 平面。target 是肩膀父节点坐标，home 是静止时的 XYZ 欧拉角。weight 取 0 到 1，伸缩有限。够不到时先改肩位或道具，再调伸缩。肩膀需登记 rotation_euler 和 scale。
- `frame_action(cam, target, focus, distance, yaw, pitch, fstop, lens)` 分开构图中心与对焦点。镜头和对焦距离、光圈、焦距都需要登记到 `s.track`。试着对焦在眼睛表面，手落下时再移到袋盖。背景虚化只要足够分层，别让离眼睛最近的耳缘变成一团白色。
- 自己的场景若只需一两针，可继续用 [workshop.py](../scripts/workshop.py)。有独立尾声、角色反应和手作镜头时看 [post.py](../scripts/post.py)。手作补帧保留原编号。第六针收好后恢复电影机位，让两种模式都能看清来信。replay 指定末章的重播起点。用手作视角重新标注 focus，形如 [横向占比, 纵向占比, 放大倍数]，左上角为原点。点按、按住、撤销和循环都要复测。

## 复现与检查

在技能根目录使用独立的 Python 3.10+，配 NumPy 和带 WebP 的 Pillow，另备 Blender 5.2.1。导出 MP4 需有 libx264 的 FFmpeg。可传 `--blender` 与 `--ffmpeg` 指向可执行文件。以下各行可独立执行。

```sh
python3 scripts/make.py ../post-plan --final --movie --dry-run
python3 scripts/make.py ../post-study --study
python3 scripts/make.py ../post-proof
python3 scripts/make.py ../post-full --final --movie
```

`--study` 仅需本机 Python 标准库与 Blender，渲染 14 个关键姿势并烘焙完整无声时间线。默认完整试片宽 800，毛量较低，适合对动作。正式模式生成 1920×1080 主片、1440 宽手作补帧、18 秒双声道拟音、可编辑工程与离线网页。可选 `--reserve-gib` 在每次渲染前查剩余空间。指定新的目标目录，中间帧和检查报告在 media 中。工程默认打开第 391 帧，回到第 1 帧可从头播放。

用下列命令复核已经打包的示例，或将第二条改成自己角色的部件名称和姿势区间。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../post-full/post.blend -P scripts/check_stage.py -- --post --poses 216 --audio ../post-full/media/foley.wav --report ../act.json
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../post-full/post.blend -P scripts/check_stage.py -- --range 182 201 --part "Long ear" --part "Sole" --contact "Paw.001" "Ochre flap" --report ../reach.json
```

`--range` 两端都包含。检查器用变形后的实体网格查看画面边距和 360 像素等效宽度。接触量取手套顶点到袋盖最近表面的有符号距离，要求袋盖封闭且法线朝外。正值表示分离，略小于零可能表现柔软挤压。它不能排除所有交叉，也不包含游离毛尖。示例专用的 `--post` 会检查 182–201 的指定部件和接触时段。可用 `--expect-contact 起 止` 检查指定区间内是否恰好接触这几格，`--max-depth` 限制压入量，`--min-margin` 要求指定部件留出画幅比例。检测不通过时仍会写出指定的报告。新角色请直接使用 `--part` 和 `--contact`，用自己的布料尺度决定容许值。最后实际回放挥手、看信、拍包三个动作，检查脚是否仍贴地。
