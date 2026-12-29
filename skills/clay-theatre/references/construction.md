# 造型与时间

## 用 18 个姿势捏一个尖顶

把以下内容保存为工作目录里的 `bud.py`。使用 [生成与验收](run.md) 中的后台入口，分别看姿势 0、5、11、17。替换截面、受力顺序和小装饰即可得到新的主题。

```python
from press import cone
from knead import sculpt, peg

POSES = 18

def build(s):
    s.block("Desk", (0,0,-.2), (16,16,.2), "#F2DBC0", kind="stage")
    s.area("Window", (-3,-3,5), (0,0,.7), 580, 4, "#FFE6C7")
    s.area("Bounce", (3,-1,3), (0,0,.6), 205, 3, "#DCEFFF")
    s.area("Rim", (0,3,4), (0,0,1), 310, 2.4, "#FFF0D4")
    s.camera((.8,-6.4,3.1), (0,0,.91), lens=62, fstop=.7)
    root = s.group("Bud")
    sculpt(s, "Bell", (0,0,0), cone(.78,1.65), "#497CBD",
           root, 1, 13, lean=.085, sides=72, stretch=.55)
    tip = s.ball("Pearl", (.085,0,1.64), .105, "#FFBA3C", root)
    peg(s, tip, 12, 16, from_offset=(0,0,.37), vertical=True)
    s.mark(5, "压出肩部")
    s.mark(13, "收尖")
    return lambda t: s.pose(round(t * s.motions))
```

固定镜头只需 `build(s)`，可以省略 `POSES` 和返回值。多镜头的文件可实现 `count(shot)`，用 `s.shot` 选择相机或转台。先由渲染器加载脚本目录和 `assets/lib`。在项目文件里使用 `from clay import ...`、`from press import ...` 和 `from knead import ...`。

## 尺度、坐标和表面

+Z 向上，正面朝 −Y，转角为弧度。父件下的坐标均为局部坐标。把需要旋转、拉起或被按下的组合件放在同一 `s.group(name, loc, parent, rot)` 中，组原点放在实际的支点或接缝上。用 `with s.layer("01 · 主角"):` 分层，便于在 Blender 里单独检查。颜色可用六位十六进制字符串。色值、材质类型相同的物件默认共用材质。

| 常用入口 | 尺寸与用途 |
|---|---|
| `s.ball(name, loc, r, c, parent=None, rot=None)` | r 是半径或 XYZ 半轴。调 shape、taper、wobble、bend 得到圆片、水滴、玩偶。 |
| `s.block(name, loc, half, c, ..., bevel=.08)` | half 是半尺寸。给桌台和工具留圆边。 |
| `s.lathe(name, loc, profile, c, ..., ell=1, lean=0)` | 从底到顶的 (半径, 高度) 列表。自动封口，ell 改变 Y 向比例，lean 控制顶端 X 偏移。 |
| `s.tablet(name, loc, r, h, color, ..., edge=.09)` | loc 在底部，h 为完整厚度。用于托盘和圆章。薄片相贴时让厚度差明显大于两片起伏的总量。 |
| `s.sweep(name, spine, radii, c, ...)` | 每个中心线控制点配一个半径。适合果梗、马腿、软管。flatten 缩放截面的第二根轴。 |
| `s.cord(name, points, r, c, ..., tapers=...)` | 半径乘以每个点的 taper。适合盘绕水面、字母、轮胎。多条同色细线用 s.cords。 |
| `s.patch(name, loc, border, depth, c, ...)` | XZ 平面的封闭轮廓，中心位于轮廓内部，朝外鼓起。轮廓需能从中心向外展开。复杂轮廓用 press.solid。 |
| `s.loop(name, loc, r, radius, color, ..., axis="z")` | r 是圆环中心线半径，radius 是泥条半径。用在窗沿、车轮与壶口。 |

`press.py` 里的 `loaf` 和 `cone` 返回截面。用 `seal` 做小星章，`flour` 做花，`twist` 做卷纹。各组件的位置随父件一起运动。

材质从 `kind="clay"` 开始。用 `paste` 表现较软的泥，`glaze` 表现抛光，`enamel` 表现光洁眼珠，`wood` 表现枫木，`foil` 点少量金，`stage` 只给摄影台。发光的 `light` 和 `spark` 会把插口登记在 `s.practical` 里。改变发光强度时也要给附近实体补光。程序生成的 1536² 指纹高度图随工程打包。`--grain` 控制起伏强度，0 便于比较纯形体。

## 主坯的局部体积

先建最终的闭合表面。保持各阶段的顶点编号、绕序和三角形连接相同。把原点放在支撑面。先尝试 `sculpt(s, name, loc, profile, color, parent, a, b)`，它返回一个带形态键的物件。

- `ratio` 控制初始泥球的高宽比例，`stretch` 控制掌压后的比例，`spread` 控制初始 Y 向的相对宽度。默认 `style="pull"` 会加一段收尖，`style="press"` 只保留主要压制阶段。截面取至少 12 圈。
- `stops` 可给出多个相对时刻，每项为 `(0到1间的时刻, 名字, 高宽比, 偏斜, Y向比例, 轮廓指数)`。最后的成品自动加在 b。做分层的长时间擀压时读 `workshop.py` 的 `surface`。用 `touch(P,u)` 原位改动每一个中间网格的 N×3 顶点数组。该函数在构建时执行。
- 手工雕出凹坑时，先用 `pts, mass = profile_volume(o)` 取得坐标和体积函数。把成品顶点写回原网格，然后用 `mould(s, o, [(姿势, 名字, 绝对坐标数组), ...], mass)`。每一站都从同一组顶点出发，时刻严格递增。最后一站须等于物件本身。看 `berry.py` 如何选中表面点、估计法线并在同一处布置籽。
- `mould` 保存终态坐标到 `Press map` 点属性，配合 `kind="fixed"` 让指纹随网格变形。大幅摊薄会拉长纹路，`sculpt(..., keep_marks=False)` 可改在物件空间取样。
- 在相邻两站之间线性混合顶点。对无自交且定向一致的封闭网格，带符号体积关于混合系数至多为三次。库在四个位置取样，求出该段的体积倍率，再按倍率的负三分之一次方等比修正局部尺度。变形时点的运动节奏可以单独缓入缓出。
- 该约束只检查单个泥坯相对自身终态的体积。它不负责碰撞、混色、切断后的质量分配或父件的缩放。保持泥坯物件初始 scale 为 1，另建父组控制整件落下。避免翻面和中途压成零厚度，逐格检查轮廓。

## 让圆章下的泥有去处

圆形印面可用 [pressed_puck](../assets/lib/imprint.py) 在一个闭合网格上同时做底面、凹面和外翻的自由边。先注册泥坯回调，再读取工具高度。见 [调用和三格检查](imprint.md)。压边后另贴彩色装饰时，分别判断底坯体积、装饰体积和接触，避免把新增的花瓣算进同一团泥。

## 添加零件和时间

| 函数 | 动作 |
|---|---|
| `grow(s,o,a,b,press=.159,foot=0,twist=0)` | 从组的根部长起，适合植物、栏杆或支架。 |
| `peg(s,o,a,b,from_offset=(0,0,0),vertical=False)` | 小零件贴上去，沿接触方向挤压。平放时传 vertical=True。 |
| `throw(s,o,a,b,offset=(0,0,.4),height=.35)` | 沿抛物线落下，接触时横向舒展。 |
| `flow(s,o,a,b)` | 挤出一段开放的单根曲线。想要圆润的游动末端，把另一颗小球放在相同的路径参数上。 |

自定义运动用 `s.track(obj,"location","rotation_euler")` 登记会变化的通道，在 `@s.cue` 标记的函数里根据姿势编号 i 直接计算绝对值。读上一帧再累加会破坏跳帧、倒放与断点续渲。灯和相机的数值需要登记到相应的数据块，材质插口登记 `default_value`。

渲染入口将第 i 个姿势作为 `i / s.motions` 传给返回的函数，最后一格为 `(N-1)/N`。常规动画用 `round(t * s.motions)` 还原 i，循环动画避免首尾重复。按每姿势占两帧计算，姿势 0、1、2 对应 Blender 时间线 1、3、5。动画曲线使用常量插值并关闭运动模糊。
