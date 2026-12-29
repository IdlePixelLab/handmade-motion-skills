# 用 Studio 搭景

- [最小可动场景](#最小可动场景)
- [空间与组织](#空间与组织)
- [填充体与贴布](#填充体与贴布)
- [针脚和配件](#针脚和配件)
- [相机和光](#相机和光)

## 最小可动场景

把下面的代码保存到任务目录 `work/my_scene.py`。用 [渲染入口](../scripts/render.py) 在独立 Blender 进程运行，入口会加载 [wool.py](../assets/lib/wool.py) 和场景所在目录。这个例子能拍一张小猫头鹰，也能让它左右摆动两秒。先渲染 `--frames 0,6,18`，看清摆动两端的剪影。

```python
from math import tau, sin
import numpy as np
from wool import ring

ASPECT = 4 / 3
SEED = 71
POSES = 24

def build(s):
    s.block("Cloth", (0, 0, -.22), (6, 6, .22), "#B3D1BA", fuzz="fleck")
    doll = s.track(s.group("Little owl"), "rotation_euler")
    s.puff("Coat", (0, 0, .68), (.68, .51, .70), "#345F76", doll,
           shape=.82, fuzz="soft", length=.85,
           selector=lambda p, n: np.where(p[:, 1] < -.35, .12, 1.0))
    for d in (-1, 1):
        s.puff("Ear", (.41*d, 0, 1.21), (.19, .19, .26), "#345F76",
               doll, (0, .45*d, 0), taper=.19)
        s.puff("Disc", (.217*d, -.445, .86), (.249, .105, .25),
               "#F6EDCF", doll, fuzz="pressed")
        s.puff("Eye", (.186*d, -.536, .856), .073, "#241D2C",
               doll, kind="eye", fuzz=None)
    s.puff("Beak", (0, -.55, .724), (.074, .091, .112), "#E8A13F",
           doll, taper=-.42, fuzz="pressed", length=.44)
    badge = s.puff("Badge", (0, -.485, .398), (.292, .071, .176),
                   "#E79962", doll, fuzz="pressed", wobble=0)
    s.stitch("Running stitch", ring((0, -.042, 0), (.232, .139), axis="y"),
             "#FFEAC2", badge, closed=True, step=.073, r=.009)
    s.studio_light(.46, at=(0, 0, .7))
    s.camera((1, -4.3, 1.72), (0, 0, .71), lens=56,
             focus=(0, -.47, .85), fstop=1.7)

    def pose(t):
        doll.rotation_euler.y = .085 * sin(tau * t)
    return pose
```

`ASPECT` 是宽 ÷ 高，`SEED` 固定细节，`POSES` 为不同姿势的总数。只做静帧时省略 `POSES`、`track` 和最后的 `pose` 函数及返回语句。保留 `doll = s.group("Little owl")`。渲染器调用一次 `build(s)`。若返回姿势函数，渲染器会在建模完成后录制动作。参见 [定格与检查](motion.md)。

## 空间与组织

- 右手坐标，Z 朝上，正脸看向 −Y。相机在 −Y 时，+X 指向画面右方。一般把主角头半径放在 0.5–1.1 个场景单位内。纤维长度、线宽和相机景深都有实际尺寸，放大 10 倍需要重新打样。
- 下文 `s` 由入口提供。位置与旋转相对 `parent`，无父对象时就是世界坐标。旋转为 XYZ 欧拉角，弧度制。颜色用十六进制 sRGB 字符串，传数值元组时按线性 RGB 处理。
- `with s.layer("02 • Puppet"):` 创建 Blender 集合。集合用于整理。要让部件一起转动，使用 `joint = s.group(name, loc=(0,0,0), parent=None, rot=None)`，把组原点放在铰接处。用 `s.track(joint, "rotation_euler")` 记录运动通道。
- 名称和种子影响毛根、纤维及针脚的随机分布。对照试拍时保持部件名称、建立次序和种子稳定。复用同一配色和材质会复用材质节点，单件修改前用 `.copy()` 复制材质。
- `s.scene` 是 Blender 场景，`s.shot` 读取命令行的 `--shot`。可在自己的脚本里用它选择机位。一个进程只渲染一台活动相机。

## 填充体与贴布

下表列出主要参数。颜色 `c` 后可传 `parent`。除 `sweep` 外均支持 `rot=(x,y,z)`。这些方法都返回可挂子件的 Blender 对象。共享参数含 `kind`、`fuzz`、`density`、`length`、`selector` 和 `smooth`，用法见 [手感与布光](look.md)。

| 方法 | 形状与用法 |
|---|---|
| `s.puff(name, loc, r, c)` | `r` 是半径或 XYZ 三个半轴。`shape=1` 近椭球，0.75 接近软方块。正 `taper` 收上端，`bend` 让顶部沿 X 偏移。`wobble=0` 可制作规整珠眼。 |
| `s.block(name, loc, half, c, bevel=.08)` | 圆角方块。传三个半尺寸，适合包裹、车身和地台。 |
| `s.patch(name, loc, border, depth, c)` | `border` 是 XZ 轮廓点，面朝 −Y，给出厚度，不用重复首点。局部原点应能看到全部轮廓边，以便中心扇形剖分。`soften` 圆角次数，`dome` 控制向前鼓起，`bevel` 控制边缘收缩。月牙这类深凹曲面请看 [pines.py](../assets/scenes/pines.py)。 |
| `s.lathe(name, loc, profile, c)` | 自下而上的 `[(半径, 局部高度), ...]`。适合塔屋顶、帽檐、提灯罩。`ell` 缩放 Y 向，`lean` 控制顶端沿 X 偏移。 |
| `s.sweep(name, spine, radii, c)` | 每个三维中心线控制点给一个半径。曲线横截面连续，适合尾巴、弯耳、布管。`flatten` 压扁横截面，`steps` 决定每段采样。转动时挂到铰接组。 |
| `s.mesh(name, vs, fs, loc, c)` | 自定义顶点与面索引。保证外侧法线一致，避免毛根向内。 |

## 针脚和配件

`s.cord(name, points, r, c, parent, precision=0)` 是连续绳线。默认折线，正的 `precision` 使多控制点线变为 NURBS。用 `cyclic=True` 闭合。多条同材质线用 `s.cords(name, paths, r, c, parent)` 合成一个曲线对象。半径始终是 `r`。

`s.stitch(name, points, c, parent, step=.114, r=.014, normal=(0,-1,0), closed=False, cover=.68, loop=0, jitter=.058)` 会按路径弧长重新取样。路径放在布面高度，`normal` 指向布外。可传入接收局部位置的函数，生成弯曲面法线。调整 `cover` 改变每针的占空比，`loop` 增加侧向锁边。首尾闭合用 `closed=True`。

```python
from wool import ring
from sundries import button, stitch_star

# 圆领口。坐标与法线相对于 torso，椭圆法线按两个半轴分别处理。
collar = ring((0, 0, .55), (.42, .32), axis="z")
s.stitch("Hem", collar, "#F4C672", torso, step=.08, r=.011, closed=True,
         normal=lambda p: (p.x / .42**2, p.y / .32**2, 0))
button(s, torso, (0, -.32, .40), .09)
stitch_star(s, torso, (.17, -.315, .52), .12)
```

`ring(c, r, n=48, axis="z", a0=0, span=2*pi)` 返回 n+1 个三维点，轴垂直于圆所在平面。星形贴片可用 `star2(r, inner=.53, count=5)`。更多配件见 [sundries.py](../assets/lib/sundries.py)，包括 `envelope`、`blanket` 和 `wool_cloud`。

## 相机和光

- `s.camera(loc, target, lens=55, focus=None, fstop=1.7, ortho=None)` 使用 36 mm 横向传感器。`target` 确定方向，`focus` 是物体或三维坐标，默认对焦目标点。`fstop=0` 关闭景深，`ortho` 传入正交宽度。
- `s.studio_light(scale=1, at=(0,0,1.7), power=1, bg="#d8e6ff", bounce=.32)` 返回主、补、轮廓三盏面积灯。灯距、灯面边长随 `scale` 变化，能量随其平方变化。`bg` 是世界颜色，`bounce` 是世界强度。
- `s.area(name, loc, target, energy, size, hexcolor, rect=None)` 给单盏灯设定位置、目标、功率与尺寸。传 `rect` 作为第二边长可改成矩形。移动灯后可以用 `from wool import look` 和 `look(light, target)` 重新瞄准。
