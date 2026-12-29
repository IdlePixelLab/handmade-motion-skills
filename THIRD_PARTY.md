# 外部工具 · External tools

仓库包含原创场景、Python 工具、浏览器播放器、图像和短片示例，使用 [MIT 许可](LICENSE)。两个技能及离线包各自携带许可，生成的网页模板末尾也保留许可声明。

The original scenes, tools, browser players and example media are distributed with the [MIT License](LICENSE). Each skill includes the notice, as do the offline packages and HTML player templates.

## 运行依赖 · Runtime dependencies

这些依赖由用户另行安装，各自保留其许可。下表记录制作样例时使用的版本。试玩网页只需支持 JavaScript、Canvas、WebP 和 Web Audio 的现代浏览器。

These tools are installed separately under their own terms. The versions below describe the example build environment. The offline demos need only a browser with JavaScript, Canvas, WebP and Web Audio support.

| Tool | Tested | 用途 · Purpose |
| --- | --- | --- |
| [Python](https://www.python.org/) | 3.12 | 安装、打包与本地检查 · Installation, packaging and checks |
| [Blender](https://www.blender.org/) | 5.2.1 | Python API、内置 NumPy、Cycles 与可编辑时间线 · Modelling, rendering and animation |
| [NumPy](https://numpy.org/) | 2.3.5 | 数值分析与程序拟音 · Analysis and procedural Foley |
| [Pillow](https://python-pillow.org/) | 13.0.0 | 导出 WebP 和抽帧检查 · WebP encoding and image checks |
| [FFmpeg](https://ffmpeg.org/) | 7.1 | H.264 编码和音视频封装 · MP4 export with libx264 |
| [skills](https://github.com/vercel-labs/skills) | 1.12.2 | 可选的安装方式 · Optional CLI for skill discovery and installation |

## 媒体来源 · Media

示例中的角色、道具和场景由随附的建模脚本生成。拟音脚本按动作合成声音。网页使用本机字体。包内没有第三方字体文件、商业模型、采样音源、外部音乐或以上工具的安装程序。

The included scene scripts build the characters, props and sets. The Foley scripts synthesize sound from animation cues. Pages use local system fonts. The downloads contain no third-party fonts, commercial models, sampled audio, external music or tool binaries.

加入自己的模型、图像、字体、声音或品牌素材时，请核对其授权并附上必要的署名。Check the terms for any additional assets and include the appropriate credits.
