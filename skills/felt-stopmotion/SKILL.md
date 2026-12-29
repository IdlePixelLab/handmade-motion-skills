---
name: felt-stopmotion
description: >-
  Create tactile needle-felt dioramas, puppets, stitched illustrations and stop-motion animation in Blender. Animate loose fibre gathering, needle compression, soft recovery and a puppet reacting to a prop.
  用于羊毛毡、戳戳绣、毛绒微缩布景、手缝布偶、绒毛角色与定格短片。支持从无到有的聚毛成形、针刺回弹、布偶表演、交互戳毡、静帧、定格动画与可编辑的 Blender 工程。
  适合把新的题材重构成手制玩偶与实体布景。实体手工教学和普通视频降帧不属于这个工作流。
license: MIT
metadata:
  version: "1.2.0"
---

# 小小毡剧场 · Felt Stop Motion 1.2

把题材做成一个可以从侧面拍摄的小舞台。玩偶有填充量，针脚跨过布面，背光可以照见几缕毛尖。静帧和动画使用同一套三维模型。以用户的主题、参考、画幅和交付物为准。

**先决定最后一针会唤醒什么。** 选一处有辨识度的绒毛变化和一个迟到的小动作。让观众跟着针尖看长绒变短、耳尖舒展、帽子弹回。若有情节，安排一个能引起注意的信物，让玩偶看见它，再亲手回应。静帧可以选动作刚刚落下、绒面还留着受力痕迹的一格。

## 从一张镜头卡开始

先确定主轮廓、手部或视线要落到的道具、两种主要布料、一个高光材质、主光方向和清晰区域。动画再写一句动作因果，如“汽笛响起，邮差先抬头，再挥手，耳尖最后落下”。做新题材时，换掉例图的角色、配色、镜头和场景结构，只保留工艺。默认使用原创角色。

为新主题挑选一个大色块、一种陪衬色和一个跳色。把跳色留给动作的落点，如野餐篮上的锁扣或帆船上的信号旗。按景别分配成本，远景优先形状与配色，近景优先边缘、纤维方向和针脚。如果用户给了参考，先从参考里提取比例、材质和色彩关系。

## 六个制作决定

1. **造型。** 从能一眼读懂的填充体开始。把身体、衣领、耳朵、尾巴分件，接缝藏在叠压处。重力让鞋底压进地面一点。先看小图能否辨别动作。
2. **绒毛。** 用有明暗变化的纤维底色和微小凹凸托住高频细节，再把真实毛丝分布在表面。脸部减毛，手和衣服用短绒，尾巴和棉絮才用长毛。布料参数及修正见 [手感与布光](references/look.md)。
3. **针脚。** 找真实的连接处，如袋盖、滚边、耳内衬。按三维弧长排线，让短线段的两端回到布内。在帽徽或领口重复一次主题图案就够了。
4. **视线。** 让珠眼、鼻尖、缝线有不同的反射。眼前留出清楚的轮廓。手势伸出躯干剪影，信物和表情应能同时读懂。
5. **摄影。** 软侧光塑形，背光勾毛，少量冷色补光保住暗面。焦点压在眼睛或动作上。夜景里，先让灯照到相邻物体，再决定灯罩有多亮。
6. **定格。** 用固定造型、固定纤维根和明确支点换姿势。默认 24 fps 时间线，每个姿势保持两帧，快速碰撞可选择一拍一。关闭运动模糊。动画和验收见 [定格与检查](references/motion.md)。

## 从无到有

遇到聚毛、成形、转场、拆解或互动制作的请求，先看 [九格分镜](references/gallery/formation.jpg) 和 [成形动作](references/felting.md)。从空台面起，让散毛沿可追踪的路径聚拢。压下时，针尖附近凹进去。拔针后，凹陷恢复，毛尖只松回一部分。每针都留下更清楚的轮廓。等到轮廓成立，再加上最能认出它的一个动作。

用 [felting.py](assets/lib/felting.py) 将蓬松量和瞬时压痕分开，毛根与布面共用一套形变。可让观众每点一次完成一针，用 [workshop.py](scripts/workshop.py) 生成单文件交互页，支持逐格、倒放、退针和四分之一速特写。镜头和针数由题材决定。

## 让玩偶看见一件事

表演和多针成形先读 [动作与切镜](references/acting.md)。在镜头卡写下观众先看哪里、什么要一直留在画里、哪一格可以移开、下一镜从哪里接入。第一次睁眼、最后一次回弹、真正碰到道具，这三处优先试小图。落针后别急着切全景，先等最晚一个部件落稳。需互动时另留操作机位，实际试一次按住和松开。

可先看 [邮差的回应](references/gallery/delivery.mp4) 和 [六格动作图](references/gallery/delivery.jpg)。用 [beats.py](assets/lib/beats.py) 排节奏、[puppet.py](assets/lib/puppet.py) 找手势与焦点。修改角色后用 [投影与接触检查](scripts/check_stage.py) 核对边界和动作接触，再按原速静音复看。

## 实作

工具包用 Blender 5.2.1、Cycles 和 Blender 自带的 Python / NumPy 验证。每次在独立的后台进程里搭建。代码入口是 [scripts/render.py](scripts/render.py)，常用函数与最小例子在 [Studio 接口](references/studio.md)。创作新作品时，把场景脚本和导出文件放在当前任务目录中，保持这里的库可复用。

命令里的 `KIT` 指本文件所在目录，`BLENDER` 指 Blender 可执行文件。下面是 macOS / Linux 的例子。在包含 `felt-stopmotion/` 的目录运行，或把前两行改为实际路径。运行第二条渲染命令前，先将 [最小示例](references/studio.md) 保存为 `work/my_scene.py`。

```bash
KIT="$PWD/felt-stopmotion"
BLENDER=blender  # macOS 常用 /Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" --background --factory-startup --disable-autoexec --python-exit-code 1 -P "$KIT/scripts/render.py" -- "$KIT/assets/scenes/sampler.py" --out work/swatch --width 1000 --density 1
"$BLENDER" --background --factory-startup --disable-autoexec --python-exit-code 1 -P "$KIT/scripts/render.py" -- work/my_scene.py --out work/proof --preset preview --frames 0
```

- **静帧**　确定构图后用 `--preset print --width 3200` 或按指定尺寸渲染。即使用户只要一张图，也要打开最终文件检查。
- **动画**　先抽关键姿势，再用 `--preset film --frames all` 渲染到独立目录。用 [scripts/encode.py](scripts/encode.py) 将姿势序列编码成 MP4。需要工程时加 `--save work/film.blend`。音效应随动作和距离变化，《星星邮车》的 [程序拟音](scripts/starpost_foley.py) 可作为参考。
- **验证**　可以用 [scripts/assess.py](scripts/assess.py) 看亮度、运动突跳和循环接缝。检测数字不能判断绒毛是否挡眼、针脚是否浮空，原尺寸和缩略图都要看。

## 按任务选一个起点

- [星星邮车 · 第一封信](assets/scenes/premiere.py) 是六针成形与角色表演的 18 秒样片。用 [一键入口](scripts/make.py) 重建主片、拟音、工程和离线互动页。先运行 `python3 "$KIT/scripts/make.py" work/post-study --study` 看关键姿势。细节与完整命令见 [动作与切镜](references/acting.md)。
- [背带扣松了](assets/scenes/button_bear.py) 是 36 个姿势的表演练习。[看小熊怎样按住衣扣](references/gallery/button.mp4)，再按自己的道具重排视线和手的弧线。
- [一团毛醒了](assets/scenes/first_breath.py) 是 9 秒单向成形短片。查 [工作台布景](assets/scenes/worktable.py)、[四格压痕小样](assets/scenes/press_test.py) 和 [五次落针的交互节拍](assets/workshop/first_breath.json)。新版附 [打包拟音](scripts/pack_audio.py) 工具，可将同长度的 WAV 写进独立工程副本。
- 用 [企鹅挥翅](assets/scenes/penguin.py) 练习单个角色的表演和曲面贴布。[1 秒预览](references/gallery/sprig.mp4) 有 12 个姿势。相机、贴片弯曲、刺绣和三个动作支点都在这一个脚本里。
- [星星邮车](assets/scenes/starpost.py) 是横版 8 秒循环。查 [车轮和弯道](assets/scenes/mailrail.py)、[挥手与眨眼](assets/scenes/postman.py)、[塔楼和玫瑰窗](assets/scenes/palace.py) 或 [拼缝气球](assets/scenes/meadow.py)。[全景封面](references/gallery/starpost.jpg) 用 `--frames 4`，姿势从 0 编号。
- [雪夜守灯](assets/scenes/winter.py) 是 4∶5 竖版夜景。查耳朵叠片、曲线尾巴、反光眼睛、提灯和 [悬挂月亮](assets/scenes/pines.py)。[近景定帧](references/gallery/winter.jpg) 适合看软硬材质怎样相互衬托。
- [三种毛毡小样](assets/scenes/sampler.py) 只需基础库，适合先试颜色、密度和景深。对照 [压实毡、普通毡与长绒](references/gallery/sampler.png)。
