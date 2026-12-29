# 乐园场记 · 一捏就开园

《一捏就开园》的故事发生在虚构的星花乐园。用粉红城堡、错落的蓝金尖顶、拱门、钟楼、木马、轨道小火车、气球和烟花建立地点感。画面是为这部短片设计的微缩布局，两名游客是原创的小玩偶。

## 从城堡到夜场

| 构图阶段 | 看什么 |
|---|---|
| [先立城堡](gallery/castle.jpg) | 无配景时，塔群从外向内递高。一眼看清对称主门与偏心小塔。 |
| [补上花园](gallery/garden.jpg) | 钟楼、木马和铁轨把三处不同的高度连起来，沿中轴留出桥面。 |
| [晴昼](gallery/sunshine.jpg) | 热气球与彩虹平衡上半幅的留白。车头和游客分处桥两侧。 |
| [晚霞](gallery/dusk.jpg) | 天空先转紫，地面仍暖。热气球换了位置，火车驶到最前面。 |
| [星夜](gallery/bonsoir.jpg) | 蓝黑环境光保住屋顶的暗面，窗光染亮墙面，烟花错开最高的塔尖。 |

还要看 [铁路侧](gallery/railway.jpg) 与 [木马侧](gallery/roundabout.jpg)。转动时近景位移更大。天空道具沿同向补偿一部分角度，保留远景的深度差。两侧的天空依然要留出一圈空白。

## 把 264 个姿势分成八次施力

| 操作 | 起止姿势 | 声音触点 | 可直接阅读的模块 |
|---|---:|---:|---|
| 擀平 | 0–30 | 12 | workshop.py 把分层泥球压成底座，沿截面分配色带，让擀面杖贴着表面滚动。 |
| 盘绕 | 30–58 | 46 | moat.py 管住挤出端与水面。落下的小岛给观众看清挤压的方向。 |
| 拉高 | 58–88 | 69 | citadel.py 先拱门，再拔起两边和后排的粉色塔身。 |
| 捏尖 | 88–111 | 98 | 先看塔口的支撑面。91–110 贴近主塔，蓝球落到底座后摊扁，再向上收尖。正面的弧形指纹跟随泥面拉长。 |
| 盖章 | 111–133 | 123 | stamp.py 用同一网格把泥从印面下挤到外圈。123 压到最深，127 外沿已部分回缩，移开木章露出另贴的十瓣浮雕。 |
| 上弦 | 133–170 | 149 | clocktower.py、roundabout.py、rail.py、gardens.py。把表针、木马曲柄、车轮和前后错开的绿植接到同一时间上。 |
| 放飞 | 170–196 | 181 | visitors.py 给游客安排表情和动作。sky.py 用手搓细条给热气球写字。 |
| 点亮 | 196–263 | 239 | lightbox.py 和 firework.py 控制反光、地面亮度、花窗和几束烟花。 |

| 先看哪里 | 保持可见 | 何时移开 | 下一镜怎么接 |
|---|---|---|---|
| 蓝泥撞上塔口 | 底边和正面弧纹 | 收尖后能看见弧纹延长 | 从纵向拉高切到花章横向挤压 |
| 木章贴住红泥 | 木章边缘外的泥 | 章移开后，仍有厚边和短阴影 | 先看清花窗，再退回钟楼和木马 |
| 桥边小火车 | 车头和近处的轨枕 | 车头经过游客 | 全景接回暮色 |

连起来看 [拉尖与盖章](gallery/pressure.mp4)。三处材料特写可分别看 [盘起的泥条](gallery/coil.jpg)、[压下的花章](gallery/stamp.jpg) 和 [揭开的花窗](gallery/rosette.jpg)。

主体泥坯在局部网格上保持体积。护城河由泥条与压低的水面配合完成，花窗彩色浮雕用另制零件贴合。定格片中的这两处采用了替换和遮挡。整部片使用定格姿势和预设镜位，手势改变所处姿势，不计算任意位置的自由塑形。

## 摄影、声音与交互

`assets/scenes/paris.py` 控制对象分组、相机与章节。主片在 91–110 看蓝泥捏尖，111–133 看木章压边，171–188 切近两名游客，189 回到全景。200–222 把焦点放到沿轨道行驶的车头，223 回到暮色。切点的亮度变化应结合构图看。`--shot wide` 保持大景别，`--shot workshop` 给操作画面使用。首屏选用姿势 196，晚霞用 223，烟花夜景用 255。24 fps 的工程中分别是第 393、447、511 帧。

`travel.py` 按椭圆轨道的弧长给出位置和切线，车厢依次沿同一轨迹前进。拟音脚本也用这个路程安排小火车的节奏。全片声音由摩擦、短促共鸣、气流和碰撞合成，48 kHz 双声道，无配乐。脚本固定为本片 22 秒。换主题时重排发声时刻，或者直接生成无声版本。

网页中的转台组分别用 `--shot turn-day`、`--shot turn-dusk`、`--shot turn-night`。每组 49 张覆盖正负 28 度，中心是第 24 号视图。以 `--shot details` 渲染 13 个特写。`assets/web/paris.json` 中每个热点有五组坐标，对应 −28°、−14°、0°、14°、28°。火车和热气球随时间移动，三个时刻分别定位。修改相机、构图或片中时刻后，请用相同角度重新标点。

打开网页先点「播放定格」，再试「亲手捏」。想单独看盖章，进入「亲手捏」后点第五段彩条并按住山墙。红泥在木章周围鼓起后，继续按住可停在最深一格，松手才揭开花窗。选择任一时刻后拖动画面转动，点小火车、钟楼、气球等看特写，点「退出」回原处。空格控制放映，R 倒放，左右方向键逐格，Shift 配合方向键转动，M 控制声音，F 全屏，Esc 返回。页面右上角的问号也有操作提示。

## 单独出图和工程

从技能根目录运行。单独的静帧不需要先渲染完整影片。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- assets/scenes/paris.py --out ../prints --preset print --detail 1.12 --grain 1.085 --frames 196,255
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- assets/scenes/paris.py --out ../work --preset film --grain 1.085 --save ../silent.blend --no-render
python3 scripts/foley.py ../park.wav
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../silent.blend -P scripts/pack_audio.py -- ../park.wav ../park.blend --open-frame 393
blender --background --factory-startup --disable-autoexec --python-exit-code 1 ../park.blend -P scripts/check_stage.py -- --poses 264 --audio ../park.wav --rim "Disc for the stamp" 119 123 127
```

打开有声工程默认停在晴昼。回到第 1 帧，从泥球开始播放。视口纯色模式用于检查形体，材质、景深、灯光和烟花的最终效果在 Cycles 渲染中查看。需要视频时使用 [生成与验收](run.md) 中的完整示例命令，单独的音轨打包在工程里，最终 MP4 由脚本将画面与 WAV 合成。
