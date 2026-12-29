# 贡献指南 · Contributing

欢迎提交一个能看清变化的小样。改造型时给出原始、受力最深和松开后三个姿势。改交互时说明从哪一步开始、怎样操作、松手后应该看到什么。

A short, reproducible scene is useful. For a material change, show the rest pose, peak pressure and release. For a control change, describe the starting state, gesture and visible result.

## 保持独立安装 · Standalone installs

每个技能的运行代码、示例、素材、许可和说明放在自己的 `skills/<name>/` 下。请勿依赖另一个技能或仓库根目录。新增材料时，在 `scripts/install.py` 登记名称，补充独立安装、样片与时序检查。保持现有调用名稳定。

Keep runtime files, examples, assets, license and guides inside the relevant skill. Register new names in `scripts/install.py` and cover the new installs, examples and timing. Preserve existing invocation names.

## 本地测试 · Local tests

在仓库根目录执行。第一条只用 Python 标准库，检查独立安装、覆盖保护、归档、转换节奏和链接。后两条需要 Blender 并使用新目录。

Run from the repository root. The first check runs offline with standard Python. The next two use Blender and require fresh destinations.

```sh
python3 scripts/check_skills.py
python3 skills/felt-stopmotion/scripts/make.py ../check-post --study
python3 skills/clay-theatre/scripts/make.py ../check-park --example paris --study
```

改播放器时，断网实测鼠标、键盘、触屏、重播和返回。说明实际环境，区分模拟视口与真机。检查画面里的接触、阴影与轮廓。工具生成的数字只能覆盖部分行为。

For player changes, test offline navigation, mouse, keyboard, touch and replay. Report actual environments and distinguish emulation from hardware. View the contact, shadows and silhouette in the rendered images.

## 生成发布包 · Build archives

```sh
python3 scripts/package.py ../handmade-motion-release
```

新目录包含两个带版本号的独立 ZIP 和 SHA-256 校验文件。要重做放映包，使用配套的两个 HTML。小样来自 [一团毛醒了](skills/felt-stopmotion/references/felting.md) 和 [捏一颗草莓](skills/clay-theatre/references/gallery/berry.html)。完整双片由两个 `make.py` 构建。

The new directory contains one versioned ZIP per skill and their checksums. Use matching HTML players to build a programme. The small set uses First Breath and Strawberry. The longer pair comes from the two `make.py` builds.

```sh
python3 scripts/build_demos.py ../rabbit.html skills/clay-theatre/references/gallery/berry.html ../studies.zip
python3 scripts/build_demos.py ../post/post.html ../park/paris.html ../films.zip --full
```

请勿提交渲染缓存、本机路径、账号资料或无权分发的素材。Share only redistributable assets and source. Keep caches, personal paths and credentials out of the repository.
