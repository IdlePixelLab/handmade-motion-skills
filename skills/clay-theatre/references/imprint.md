# 压出一圈自由边

[六格受力图](gallery/pressure.jpg) · [从捏尖到盖章](gallery/pressure.mp4) · [亲手按出小碟](gallery/saucer.html) · [小碟脚本](../assets/scenes/saucer.py)

## 先看轮廓

从一块闭合的泥坯出发。侧光照向刚好不被工具遮住的一圈边缘。接触前是一团圆泥，最深处中心被压薄，印面外的泥翻起短边，撤力后外沿收回一部分。把三格转成灰度，检查是否还能从厚度和投影认出这件事。装饰最后再贴。

若要做瓶颈、条纹或不规则挤压，先读 [局部体积与形态键](construction.md)，再用 `mould` 创建自定义截面。下面的 [pressed_puck](../assets/lib/imprint.py) 只处理沿局部 +Z 一侧压入的圆章。旋转共同的父节点，就能改成贴在墙面的压印。

## 在 build(s) 里接入

```python
from clay import smooth
from imprint import pressed_puck

# work 是工作面，原点放在承托泥坯的位置。
work = s.group("Bench")
clay, height = pressed_puck(s, "Ink", work, "#279A92", .76, (7,14,20),
                            spread=.214, recovery=.36, uneven=.235, petals=7)
die = s.track(s.group("Stamp", (0,0,0), work), "location")
s.tablet("Maple", (0,0,0), .755, .24, "#BE7334", die,
         kind="wood", edge=.025, sides=96, wobble=.001)

@s.cue
def contact(i):
    gap = 1.81*(1-smooth(0,7,i)) + 2.35*smooth(14,23,i)
    die.location.z = height() + gap
```

先让函数登记形变，再登记工具回调。场景的 `pose(t)` 中调用一次 `s.pose(round(t * POSES))`。工具与泥坯共用父级，工具不要挂在随体积补偿缩放的坯体上。工具原点应在印面。若最下层有凸纹，按其厚度校正高度。悬空时加间隙，落下后由 `height()` 读出本格印面之下的最高点。外圈是自由边，不能用整块泥的最高点推工具，否则章会悬空。

| 参数 | 调整什么 |
|---|---|
| radius、times | 工具半径和接触、最深、松手后回稳三个时间。可用小数，严格递增 |
| spread | 外圈向侧面铺开的量，相对工具半径。允许 0 到 0.55 之间的正数，不含两端 |
| recovery | 轮廓收回的比例参数。0 到 0.85 之间，含 0。希望看见回缩时用正值 |
| face_depth | 回稳后的名义凹面厚度与半径之比，介于 0.08 与 0.32 之间 |
| uneven、petals | 外圈起伏幅度和其中一组波纹的重复次数。幅度为 0 到 0.32。petals 不会增加浮雕 |
| sides | 环向取样，默认 96。特写先看轮廓折线，再增加分段 |

## 两种拍法

**小碟练习**　[小碟](gallery/saucer.mp4) 只用三十个姿势。桌面承托不动，印面向下，压实后抬走。末段刻意留白，让人看清碟底、自由边和两者间的阴影。先在这个独立例子里改轮廓，确定后再带回大型场景。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- assets/scenes/saucer.py --out ../saucer/poses --frames all --preset preview --save ../saucer/press.blend
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../saucer/press.blend -P scripts/check_stage.py -- --poses 30 --rim "Sea glass" 7 14 20 --report ../saucer/check.json
python3 scripts/encode.py ../saucer/poses ../saucer/demo.mp4 --count 30
python3 scripts/player.py ../saucer/poses ../saucer/demo.html --config assets/web/saucer.json
```

**乐园花章**　[stamp.py](../assets/scenes/stamp.py) 把工作面转到立面，木章从画面左侧进入。主片 119、123、127 三格测到局部外半径约为 0.359、0.778、0.741，中心区域最高点为 0.613、0.076、0.097。木章退开时中心回升，外沿缩小，仍明显宽于最初的泥球。花瓣和金线在这一过程中另做贴件。看压痕请盯着最外圈红泥。

## 怎样检查

`check_stage.py --rim` 读取三格变形后的网格，计入物件自身缩放。它比较局部 XY 最大半径、距中心 36% 外半径以内的最高点与整片最高点，用于检查圆形实心泥坯形成厚边并部分回弹。处理贯穿孔、非圆印面、边缘刻意无回缩、或不以局部原点为圆心时，另选合适的测量。局部体积由闭合网格的带符号体积计算，不包含父级缩放和后加的零件。形态键用于艺术指导下的定格动作，无法预测实际泥料的流动。检查工具侧面是否穿插时，还要回看接触前后逐格画面。
