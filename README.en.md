# Handmade Motion

[中文](README.md) · [Offline studies · 4.7 MB](https://raw.githubusercontent.com/IdlePixelLab/handmade-motion-skills/main/docs/handmade-motion-demos.zip) · [Interactive double bill](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/handmade-motion-films.zip) · [Source ZIP](https://github.com/IdlePixelLab/handmade-motion-skills/archive/refs/heads/main.zip) · [MIT](LICENSE)

**Prick a tuft of wool into a rabbit who delivers letters. Press a ball of clay into a park that lights up at dusk.**

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/stage.jpg">
  <img alt="The same blue spire forms twice. A needle packs down wool on the left. Fingerprints stretch up the clay on the right. A rabbit wakes up and a stamp lifts off a rosette." src="docs/stage.webp" width="100%">
</picture>

Handmade Motion is a collection of two independently installable art skills for Codex. Each comes with Blender models built in Python, material-specific animation tools and an offline player. Follow the fibres on the left and the fingerprints on the right to see how the same silhouette emerges from different gestures.

## Try it first

Unzip the entire download and open `START.html` in a browser. Both programmes work offline without Blender. The menus are bilingual and the controls are in Chinese. Use the browser's Back button to change films.

| Programme | Felt Stop Motion | Clay Theatre |
| --- | --- | --- |
| [Studies · 4.7 MB](https://raw.githubusercontent.com/IdlePixelLab/handmade-motion-skills/main/docs/handmade-motion-demos.zip) | **First Breath** · 9 s. Choose 亲手戳毡 and tap the stage five times. Watch the ears pop up. | **Strawberry** · 3 s. Choose 亲手捏. Pinch the tip, press in the seeds and pull up the leaves. |
| [Interactive films · 91 MB](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/handmade-motion-films.zip) | **Star Post** · 18 s. Choose 亲手戳毡, then the last white tuft. Hold, release and watch the postman's cap settle. | **Clay Park** · 22 s. Choose 亲手捏 and step five. Release the stamp and watch the rim spring back. Turn the finished park at night. |

<p>
  <img src="docs/rabbit.jpg" width="49%" alt="A felt rabbit wearing a stitched red heart">
  <img src="skills/clay-theatre/references/gallery/berry.jpg" width="49%" alt="Fingerprints and pressed seeds on a clay strawberry">
</p>

## Install in a Codex project

Run this from the project root. Keep either name after `--skill` to install just one. Back up any local edits before upgrading.

```sh
npx skills add IdlePixelLab/handmade-motion-skills --skill felt-stopmotion clay-theatre --agent codex
```

Alternatively, download [Felt 1.2.0](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/felt-stopmotion-1.2.0.zip) or [Clay 1.1.0](https://github.com/IdlePixelLab/handmade-motion-skills/releases/download/v1.0.0/clay-theatre-1.1.0.zip). Put each extracted folder directly under `.agents/skills/`. Check for `.agents/skills/felt-stopmotion/SKILL.md` or `.agents/skills/clay-theatre/SKILL.md`. Reopen the project and type `$` to select a skill.

<details>
<summary>Install using Git and Python</summary>

Run these from the target project. The installer uses only the Python standard library and stops if a selected directory already exists. Append `felt-stopmotion` or `clay-theatre` to the last line for a single skill.

```sh
git clone --depth 1 https://github.com/IdlePixelLab/handmade-motion-skills.git
python3 handmade-motion-skills/scripts/install.py
```

</details>

### One bakery, two materials

```text
$felt-stopmotion Make a bakery on a rainy night. The last needle stroke reveals
a sleepy badger. When the bell rings, let one ear twitch before the badger
looks up and hands a loaf through the window. Show three key poses first,
then deliver an eight-second film and the editable scene.
```

```text
$clay-theatre Make a bakery on a rainy night. Roll a ball into a storefront.
Let me press an arched stamp into the clay and release it. Wait for the rim
to settle before switching on the light behind the window. Deliver a single
offline HTML file and the editable scene.
```

The detailed craft notes are in Chinese, with English descriptions and command-line help. Start with [needle compression](skills/felt-stopmotion/references/felting.md), [puppet acting](skills/felt-stopmotion/references/acting.md) or [the raised rim after a stamp](skills/clay-theatre/references/imprint.md).

## Rebuild the examples

From the cloned repository, use Python 3.10+ and Blender 5. These scenes were tested with Blender 5.2.1. Each example writes to a new directory next to the clone.

```sh
python3 scripts/check_skills.py
python3 skills/felt-stopmotion/scripts/make.py ../post-study --study
python3 skills/clay-theatre/scripts/make.py ../park-study --example paris --study
```

The first command needs only standard Python. The others render 14 and 13 key poses and save complete silent `.blend` timelines. Add `--blender "/path/to/blender"` to set a custom path or `--dry-run` to inspect commands without rendering.

Full builds require NumPy and a WebP-enabled Pillow. MP4 export also needs FFmpeg with libx264. Use a virtual environment and try the three-second strawberry before rendering either film.

```sh
python3 -m pip install numpy Pillow
python3 skills/clay-theatre/scripts/make.py ../berry --movie
python3 skills/felt-stopmotion/scripts/make.py ../post --final --movie
python3 skills/clay-theatre/scripts/make.py ../park --example paris --final --movie
```

Both films use 12 poses per second, held for two frames each, and original procedural Foley. The HTML players scrub pre-rendered poses. The park turns up to 28° either way. Change the Python scenes and render again for different geometry or new views. Review scene scripts before running them.

| Skill | Make a scene | Explore the film |
| --- | --- | --- |
| [Felt Stop Motion](skills/felt-stopmotion/SKILL.md) | [Minimal moving set](skills/felt-stopmotion/references/studio.md) | [Six strokes and a letter](skills/felt-stopmotion/assets/scenes/premiere.py) |
| [Clay Theatre](skills/clay-theatre/SKILL.md) | [Construction](skills/clay-theatre/references/construction.md) · [Rendering](skills/clay-theatre/references/run.md) | [Eight gestures at Clay Park](skills/clay-theatre/references/park.md) |

## Contribute

A small, reproducible shot is a great way to introduce a new material. Show what it does under pressure and what remains when the tool lifts. See [Contributing](CONTRIBUTING.md) and the [changelog](CHANGELOG.md).

Original code, documentation and examples are available under the [MIT License](LICENSE). [External tools](THIRD_PARTY.md) are installed separately. For interactive 3D product pages see [ProductPage3D](https://github.com/IdlePixelLab/product-page-3d).
