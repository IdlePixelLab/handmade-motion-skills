# Handmade Motion · 手作定格剧场

[English](README.en.md) · [离线试玩 4.7 MB](https://raw.githubusercontent.com/IdlePixelLab/handmade-motion-skills/main/docs/handmade-motion-demos.zip) · [完整互动双片](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/handmade-motion-films.zip) · [下载源码](https://github.com/IdlePixelLab/handmade-motion-skills/archive/refs/heads/main.zip) · [MIT](LICENSE)

**把一团毛戳成会收信的小兔，把一团泥捏成会亮灯的乐园。**

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/stage.jpg">
  <img alt="同一座蓝色塔尖，左侧羊毛被细针压实，右侧蓝泥被拉长。小兔邮差醒来，木章离开花窗。" src="docs/stage.webp" width="100%">
</picture>

Handmade Motion 是一组可以独立安装的 Codex 美术技能。每种材料都有自己的造型、动作和镜头。左边看绒毛如何被针压短，右边看指纹如何跟着塔尖拉长。两套工具都能从同一份 Blender 场景制作静帧、定格短片和离线互动网页。

## 先动手玩

下载后完整解压，用浏览器打开 `START.html`。试玩无需安装 Blender，也无需联网。点「亲手戳毡」或「亲手捏」开始，用浏览器返回键换片。

| 选一个放映包 | 小小毡剧场 | 指尖黏土 |
| --- | --- | --- |
| [小练习 · 4.7 MB](https://raw.githubusercontent.com/IdlePixelLab/handmade-motion-skills/main/docs/handmade-motion-demos.zip) | **一团毛醒了** · 9 秒。点五次，看耳朵什么时候立起来。 | **捏一颗草莓** · 3 秒。捏尖、压籽、提起绿叶。 |
| [完整双片 · 91 MB](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/handmade-motion-films.zip) | **星星邮车** · 18 秒。按住第六针再松手，等帽子落稳，看看小兔发现了什么。 | **一捏就开园** · 22 秒。按住第五步的木章，松手看泥边回缩。再转动星夜里的乐园。 |

<p>
  <img src="docs/rabbit.jpg" width="49%" alt="羊毛毡小兔胸前缝着一颗红心">
  <img src="skills/clay-theatre/references/gallery/berry.jpg" width="49%" alt="手捏草莓的表面留着指纹和小籽">
</p>

## 在 Codex 里用

在目标项目的根目录运行。只想安装一个时，保留 `--skill` 后对应的名字即可。已有同名技能时，请先备份自己的改动。

```sh
npx skills add IdlePixelLab/handmade-motion-skills --skill felt-stopmotion clay-theatre --agent codex
```

也可以下载 [毛毡 1.2.0](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/felt-stopmotion-1.2.0.zip) 或 [黏土 1.1.0](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/clay-theatre-1.1.0.zip)。把解压出来的同名文件夹直接放进项目的 `.agents/skills/`。确认路径为 `.agents/skills/felt-stopmotion/SKILL.md` 或 `.agents/skills/clay-theatre/SKILL.md`。重新打开项目后，在 Codex 输入 `$` 选择技能。

<details>
<summary>用 Git 和 Python 安装</summary>

在项目根目录依次运行。安装器只用 Python 标准库，遇到同名目录会停止。可以在最后一行末尾加 `felt-stopmotion` 或 `clay-theatre` 单独安装。

```sh
git clone --depth 1 https://github.com/IdlePixelLab/handmade-motion-skills.git
python3 handmade-motion-skills/scripts/install.py
```

</details>

### 从同一个故事试出两种手感

```text
$felt-stopmotion 做一间雨夜面包店。最后一针戳出睡着的小獾，
门铃响了，先让一只耳朵动起来，再让它抬头把面包递到窗边。
先给我看三个关键姿势，再做 8 秒短片和可编辑工程。
```

```text
$clay-theatre 做一间雨夜面包店。把圆泥团擀成店面，用木章压出拱窗。
让我按住、松开，看窗边的泥慢慢回缩，再从窗后亮起一盏灯。
交付能离线玩的单文件网页和可编辑工程。
```

两套 Skill 都包含动作设计、场景脚本、相机、网页模板和检查工具。新题材从受力位置和动作重新设计。想先看做法，可以从 [毛毡的针刺与回弹](skills/felt-stopmotion/references/felting.md)、[玩偶如何看见来信](skills/felt-stopmotion/references/acting.md) 或 [黏土压印留下的厚边](skills/clay-theatre/references/imprint.md) 开始。

## 用 Blender 复现样片

在克隆的仓库根目录运行下列命令。准备 Python 3.10+ 和 Blender 5，实测版本为 Blender 5.2.1。使用新的输出目录，生成文件会放在仓库旁边。

```sh
python3 scripts/check_skills.py
python3 skills/felt-stopmotion/scripts/make.py ../post-study --study
python3 skills/clay-theatre/scripts/make.py ../park-study --example paris --study
```

第一行只用 Python 标准库。接下来两行分别渲染 14 和 13 个关键姿势，并保存完整的无声 `.blend` 时间线。可追加 `--blender "/path/to/blender"`。用 `--dry-run` 只查看命令。

完整制作需要 NumPy、支持 WebP 的 Pillow。导出 MP4 另需带 libx264 的 FFmpeg。建议在虚拟环境里安装依赖。先用三秒草莓测试，确认输出后再启动完整渲染。

```sh
python3 -m pip install numpy Pillow
python3 skills/clay-theatre/scripts/make.py ../berry --movie
python3 skills/felt-stopmotion/scripts/make.py ../post --final --movie
python3 skills/clay-theatre/scripts/make.py ../park --example paris --final --movie
```

完整双片用每秒 12 个姿势、每个姿势停两帧的方式制作，包含程序拟音。网页按手势播放预渲染姿势，黏土转台覆盖正面左右各 28°。换模型、调整自由机位或改变动作，请编辑场景脚本并重新渲染。运行场景脚本前请检查来源。

| 技能 | 自己搭景 | 看样片源码 |
| --- | --- | --- |
| [小小毡剧场](skills/felt-stopmotion/SKILL.md) | [最小可动场景](skills/felt-stopmotion/references/studio.md) | [六针与第一封信](skills/felt-stopmotion/assets/scenes/premiere.py) |
| [指尖黏土](skills/clay-theatre/SKILL.md) | [造型与时间](skills/clay-theatre/references/construction.md) · [生成与验收](skills/clay-theatre/references/run.md) | [星花乐园的八个动作](skills/clay-theatre/references/park.md) |

## 参与项目

欢迎带来新材料。先用一小段动作让人看出材料独有的变化，再附上能复现它的源文件。可参考 [贡献指南](CONTRIBUTING.md) 和 [版本记录](CHANGELOG.md)。

原创代码、说明与示例采用 [MIT 许可](LICENSE)。[外部工具](THIRD_PARTY.md) 由使用者自行安装。更多交互式三维作品可看同系列的 [ProductPage3D](https://github.com/IdlePixelLab/product-page-3d)。
