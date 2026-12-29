# 聚毛成形

折纸有折痕，羊毛毡可以用一次次落针留下的紧实度表现时间。从无到有时，先让观众看见材料的来路，再让观众认出形状，最后给成品一个回应。针刺被压缩成几个可辨认的动作。这里模拟的是定格动画的手感，未逐根求解纤维摩擦或倒钩缠结。

## 一针有两种变化

1. **压痕会恢复。** 针尖抵住毛团，局部被压低，附近有一圈宽而柔和的过渡。手离开后，凹痕消退。用 `strike` 生成这段短脉冲。
2. **收紧会保留。** 蓬松的长毛卷回表面，轮廓收拢。每次拔针都比上一次更紧。用 `ratchet` 累加这些小步骤。可以让中间几针承担更多变化。
3. **成形有先后。** 大形先站稳，耳尖、叶片或旗帜晚几格再展开。用 `settle` 让轻软部件越过终点一点，再停住。揭示身份的部件留到后半段，动作会有悬念。

对照三格即可检查一针。取第一针前的第 19 号姿势、最深的第 22 号、拔出后的第 25 号。后两张应能看到同一根针作用在同一处，首尾两张的毛量分布应该不同。

## 用小样试手感

[四格小样](../assets/scenes/press_test.py) 可以独立渲染，展示松毛、半毡化、压入、收紧四个状态。想连续演示一针，可将下段保存为单独的场景脚本交给 [render.py](../scripts/render.py)。它只拍材料，方便把针尖遮挡与底面的形变分开检查。

```python
from felting import Batting, ratchet, strike

POSES = 18
ASPECT = 16 / 9

def build(s):
    core = s.puff("Tuft", (0, 0, .75), (.94, .78, .75), "#FFEAD0",
                  sides=56, fuzz="soft", density=2.8)
    wool = Batting(s, "Tuft", radius=.73)
    wool.bind(core, span=.34, rumple=.067)
    s.block("Pad", (0, 0, -.18), (4, 4, .18), "#337D72", fuzz="fleck")
    s.studio_light(.58, (0, 0, .8), 1.0, bounce=.25)
    s.camera((0, -7.87, 4.74), (0, 0, .86), lens=56, focus=(0, -.36, .98), fstop=2.2)

    def pose(t):
        i = t * POSES
        packed = ratchet(i, [7], [.78], attack=2, settle=3)
        depth = .42 * strike(i, 7, down=2, up=3)
        wool.pose(packed, press_position=(.16, -.38, .67), depth=depth)
    return pose
```

[Batting](../assets/lib/felting.py) 在建模时把原有毛丝按同一根部扩展成两态曲线，保存每个点相对于短绒的偏移。每个姿势按照蓬松度缩放偏移，再按与针尖的距离推开表面与曲线。底面和毛丝共享同一个几何节点组，参数由渲染器写成常量关键帧。打开工程后无需重新运行脚本。

- 每个独立毛团用一个 `Batting` 实例。先给新网格生成普通四点绒毛，再调用一次 `bind`，最后才加其他装饰。缝线和眼珠另设父级与落点。不要给同一层毛重复绑定。
- `radius` 是局部作用半径，`axis` 默认向下。建议用单位向量。位置、半径、`span`、`rumple` 和 `depth` 都用局部建模单位。`span` 决定长毛伸展量，`rumple` 决定松散时底层的起伏。`steps` 控制稠密曲线的点数，默认 9。先在轮廓上调量，再提高密度。
- 每个姿势从绝对时间求解。显式的针和 `press_position` 应共用一个接触点。父级有缩放或旋转时，把局部点转换到针所在的坐标系。不要凭屏幕的二维坐标猜深度。
- 让 `ratchet` 的非负权重之和接近 1，结果在 0 和 1 之间截断。各次短脉冲最好留出间隔，拔针后至少保留一格。可以单独计算身体站起来的进度，稍晚于毛尖收紧。
- 毛根固定、毛流连续，始终保留一两根飞毛作参照。遮住关节的地方利用体积叠压，耳朵绕耳根转出来。避免同时抬起全部部件或让成品整块淡入。

## 《一团毛醒了》的节拍

看 [九格分镜](gallery/formation.jpg) 和 [场景代码](../assets/scenes/first_breath.py)。这个片子每秒 12 个姿势，按 24 帧放映，每个姿势停两帧。左、右按观众视角说明。表格按零起点编号，Blender 帧号为 `1 + 2 × 姿势号`。

| 姿势 | 动作 | 判断标准 |
|---|---|---|
| 0–18 | 空垫、零星飞毛、两束长毛抱成团 | 先看见材料，再看见体积，黑珠一直留在垫边 |
| 19–47 | 五个接触点落在 22、28、34、40、46 | 每针都有持久变化，第三针露脚，第四针站稳 |
| 48–57 | 针收走，两只耳朵相隔约四格立起 | 轮廓已经像兔子，即使还没有眼珠 |
| 58–76 | 两颗珠子分别落位，绣出笑脸，一撮红毛滚近胸口 | 道具的路线能从垫子或线轴追到终点 |
| 77–107 | 红毛收成心形，绣边扣上，心跳、眨眼、挥手 | 第一声心跳在 82，首次眨眼在 84，第二声心跳约在 86，挥手在 94 |

五次拔针后，头部的紧实度依次为 0.165、0.387、0.600、0.831、1.000。这个量是动画控制值，不能当作真实材料密度。每次按下时另有最大 0.382 的局部形变。换道具时，先换接触点、针数和节奏。不要把样片的数值直接套到不同尺寸的物体上。

**换成一座乐园。** 让绿色散毛沿道路铺过去，落针处压出草坪和水岸。沿城堡地基把墙体从散毛中压出，塔楼由近到远分次立起。用提前出现在路边的几粒黄珠做亮窗，最后只让一面小旗动一下。每个区域有自己的局部起点和压痕。观众能沿着材料移动的方向看完整座城。

## 六针怎样排成一场戏

[六针样片](../assets/scenes/premiere.py) 的前两次重音只隔 16 个姿势。先把草地和溪水连起来，第三针起城墙。第四针切到蓝毛，看绣星从散毛里重新出现。第五针让两树开花。第六针把同一个奶白色毛团压扁，让布偶的头从那里抬起。毛根收束、眼睛睁开、两耳竖起、帽檐弹回各用自己的节拍。

| 先看哪里 | 保持可见 | 何时移开 | 下一镜怎么接 |
|---|---|---|---|
| 戳针压入奶白绒团 | 先看受压的短绒，再看脚底、耳尖和帽檐 | 帽沿第二次落稳，留四个姿势 | 全景中让邮车从左方驶入 |
| 信封在车上轻跳 | 露出星形封印，切到同样的邮包扣 | 手套触到袋盖、袋盖回弹 | 抬头看向邮车，再挥手 |

[角色成形](../assets/scenes/cast.py) 和 [来信表演](../assets/scenes/delivery.py) 使用不同的时钟。对照 [排练与检查](acting.md) 调整。五针短篇沿用下方流程。

## 从头复现

普通 Python 需 NumPy 和带 WebP 支持的 Pillow 10+。MP4 用含 libx264 的 FFmpeg。若只保存三维工程，可跳过影片、交互页和声音。按实际路径设置 `KIT`、`BLENDER`，以下命令适用于 Bash 或 Zsh。首次运行使用新的输出目录。

```bash
KIT="$PWD/felt-stopmotion"
BLENDER=blender
# macOS 可用 BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
render_felt_formation() {
  "$BLENDER" --background --factory-startup --disable-autoexec --python-exit-code 1 -P "$KIT/scripts/render.py" -- "$KIT/assets/scenes/first_breath.py" "$@"
}
render_felt_formation --out work/check --preset preview --frames 0,12,19,22,25,34,43,49,56,61,72,84,94
render_felt_formation --out work/sequence --preset film --width 1920 --samples 19 --density 1.06 --detail 1.04 --hold 2 --frames all --save work/FirstBreath.blend --report work/shot.json

python3 "$KIT/scripts/assess.py" work/sequence --count 108 --json work/quality.json
python3 "$KIT/scripts/first_breath_foley.py" work/Foley.wav
python3 "$KIT/scripts/encode.py" work/sequence work/FirstBreath.mp4 --hold 2 --count 108 --crf 14 --audio work/Foley.wav
python3 "$KIT/scripts/workshop.py" work/sequence work/FirstBreath.html --width 1920 --quality 88 --audio work/Foley.wav
"$BLENDER" --background --factory-startup --disable-autoexec --python-exit-code 1 work/FirstBreath.blend -P "$KIT/scripts/pack_audio.py" -- work/Foley.wav work/WithSound.blend
```

[程序拟音](../scripts/first_breath_foley.py) 只对应这个镜头的 9 秒动作，包含擦毛、五次落针、玻璃珠碰撞、心跳和窗外环境。换节拍后同步调整音效，或者去掉 `--audio` 并省略打包音效的命令。[工程打包](../scripts/pack_audio.py) 适合本工具新生成、没有其他序列条的工程。它保留原工程，另生成带内嵌音效的副本。

## 让观众亲手试

[交互页生成器](../scripts/workshop.py) 从连续编号的 PNG 制作单个离线 HTML。可选音频限于等长、16 位、单声道或双声道 PCM WAV。打开时静音。按系统偏好减少动态效果时从首格暂停。点击「亲手戳毡」进入第一次落针前的停顿，点画面完成一针，向左退针，落针后可四分之一速回看特写。最后一针后完整展示结尾。手势控制预渲染的定格表演，倒放只供观察。

换题材时复制 [节拍文件](../assets/workshop/first_breath.json)，用 `--config work/story.json` 指定。优先 16∶9 构图，标题和提示尽量短。以桌面与手机实际检查。

| 字段 | 含义 |
|---|---|
| `title`、`alt`、`pose_rate` | 标题、画面描述、每秒独立姿势数 |
| `chapters` | 3–5 个阶段。每行依次是起点、点击定位姿势、两字简称和短句。第一阶段从 0 开始，第二阶段用于落针 |
| `impacts`、`rest` | 1–6 个落针点与多一个的静止点。每个落针点在对应两个静止点之间。最后一个静止点用于末针慢放 |
| `guides`、`notes` | 与静止点等长的操作提示与说明。最后一条提示用于揭晓 |
| `focus` | 可选。每针一组特写中心和倍率。横纵坐标从左上角起，范围 0–1，倍率 1–4。特写从原画裁取 |
| `listen`、`finish` | 声音开启时结尾的提示与完成后的短句 |

制作新镜头时，依次测试完整播放、逐格、倒放、第一次落针、快速连点、慢看中途退出、末针退回和关声。把文件移到空文件夹，断网打开再试一次。
