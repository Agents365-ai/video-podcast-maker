# video-podcast-maker

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Agents365-ai/video-podcast-maker?style=flat&logo=github)](https://github.com/Agents365-ai/video-podcast-maker/stargazers)

[English](README.md)

一个把选题做成解说视频的 agent skill：**脚本 → Azure TTS（SSML）→ Remotion → 1080p/4K MP4**。仓库包含主流程 skill `video-podcast-maker-lite`，以及可选的画面环节 `video-director`：用按字幕锚定的镜头表，替代 lite 的“每节一张幻灯片”。

**适用于：** [Claude Code](https://claude.ai/code) · [Codex](https://openai.com/index/introducing-codex/) · [Pi](https://github.com/earendil-works/pi-coding-agent)，以及任何支持 SKILL.md 的编程 agent

## ✨ 流程

<p align="center">
  <img src="images/pipeline-cn.png" width="560" alt="video-podcast-maker-lite 流程图：选题、项目发现、写稿与用户审稿关、读音预检、Azure TTS 产出 wav/srt/timing.json/cues.json、画面合成、静帧检查、Studio 审阅关、渲染、交付">
</p>

1. **脚本**：按 `[SECTION:name]` 分节写 `podcast.txt`，遵循口语化写稿规则；写完必须先过审稿关，才能合成语音。
2. **TTS**：`scripts/tts.py` 逐节调用 Azure 合成再拼接，输出 `podcast_audio.wav`、按标点断句的 `podcast_audio.srt`、`timing.json` 和 `cues.json`。读音层把数字、版本号、缩写转成中文读法，字幕仍显示原文。
3. **画面**：每期一个 Remotion 组件，时间轴以音频为准（读 `timing.json`），元素入场对齐 `cues.json` 里的字幕。
4. **静帧检查和预览**：每节出一张静帧，再在 Studio 里人工确认，确认后才渲染。
5. **渲染**出 MP4；背景音乐和交付物（封面、发布信息）按需添加。

Remotion 项目可以在自己的 `AGENTS.md` 里覆盖任何默认值（音色、视觉风格、渲染参数、自带的 TTS 或检查脚本）；skill 会先读这个文件。

## 🚀 安装

把 agent 的 skills 目录指向 `skills/video-podcast-maker-lite`，例如：

```bash
git clone https://github.com/Agents365-ai/video-podcast-maker.git ~/skills-src/video-podcast-maker
ln -s ~/skills-src/video-podcast-maker/skills/video-podcast-maker-lite ~/.claude/skills/video-podcast-maker-lite
```

skill 设置了 `disable-model-invocation: true`，需要显式调用（`/video-podcast-maker-lite <选题>`，或直接读它的 `SKILL.md`）。

## 📋 依赖

- Python 3.10+，`pip3 install azure-cognitiveservices-speech`
- 环境变量 `AZURE_SPEECH_KEY` 和 `AZURE_SPEECH_REGION`
- ffmpeg、Node 18+，以及一个 Remotion 项目

## 📁 目录

```text
skills/video-podcast-maker-lite/
├── SKILL.md                 # 流程、合成约定、规则
├── references/
│   ├── natural-narration.md # 写稿规则源头（写之前）
│   ├── script-polish.md     # 写稿规则源头（初稿之后）
│   ├── pronunciation.md     # 多音字、别名、读音层
│   ├── subtitles.md         # 字幕断句约定、cues.json
│   ├── packaging.md         # 选题角度、开场钩子、标题、封面、数据复盘
│   └── bgm.md               # 可选背景音乐
└── scripts/tts.py           # Azure SSML TTS
skills/video-director/       # 可选：用镜头表替代 lite 的 Step 3
├── SKILL.md                 # 镜头语法、D1-D6 流程、排版规则
├── references/
│   ├── styles.md            # 每期的风格简报（示例，不是菜单）
│   └── shot-types.md        # 11 种镜头类型及做法
├── scripts/shots.py         # 镜头表检查，字幕短语 -> 帧
└── templates/               # director.tsx（ShotTrack、Camera、MediaShot）、shot_stills.mjs
images/                      # 流程图（.drawio 源文件 + 内嵌 XML 的 PNG）
tests/                       # tts.py 与文档的 pytest
```

## 🧪 测试

```bash
pytest -q
```

## 🕰️ 历史

2026-12-06 之前，本仓库还包含完整版 `video-podcast-maker`（多 TTS 后端、竖屏短视频、多平台发布、设计学习）和不绑定工具的 `video-podcast-maker-nano`。两者已删除，只保留 lite；它们的最后状态在该日期之前的 git 历史里。详见 [CHANGELOG.md](CHANGELOG.md)。

## 💖 支持

如果这个项目对你有帮助，欢迎打赏支持作者：

<table>
  <tr>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/qrcode/wechat-pay.png" width="180" alt="微信支付">
      <br>
      <b>微信支付</b>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/qrcode/alipay.png" width="180" alt="支付宝">
      <br>
      <b>支付宝</b>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/qrcode/buymeacoffee.png" width="180" alt="Buy Me a Coffee">
      <br>
      <b>Buy Me a Coffee</b>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/awarding/award.gif" width="180" alt="打赏作者">
      <br>
      <b>打赏作者</b>
    </td>
  </tr>
</table>

## 👤 作者

**Agents365-ai**

- GitHub: <https://github.com/Agents365-ai>
- Bilibili: <https://space.bilibili.com/441831884>

## 📄 许可证

[MIT](LICENSE)
