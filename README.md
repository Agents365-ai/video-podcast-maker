# video-podcast-maker

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Agents365-ai/video-podcast-maker?style=flat&logo=github)](https://github.com/Agents365-ai/video-podcast-maker/stargazers)

[中文](README_CN.md)

An agent skill that turns a topic into a narrated explainer video: **script → Azure TTS (SSML) → Remotion → 1080p/4K MP4**. It ships the pipeline skill `video-podcast-maker-lite` and an optional visual stage, `video-director`, which replaces lite's one-slide-per-section composition with a cue-anchored shot list.

**Works with:** [Claude Code](https://claude.ai/code) · [Codex](https://openai.com/index/introducing-codex/) · [Pi](https://github.com/earendil-works/pi-coding-agent) — any coding agent that supports SKILL.md

## ✨ What it does

<p align="center">
  <img src="images/pipeline.png" width="560" alt="video-podcast-maker-lite pipeline: topic, project discovery, script with a user review gate, pronunciation pre-flight, Azure TTS producing wav, srt, timing.json and cues.json, visual composition, still audit, Studio review gate, render, delivery">
</p>

1. **Script**: a sectioned `podcast.txt` (`[SECTION:name]` markers) written to spoken-Chinese style rules, then a mandatory review gate before any audio is made.
2. **TTS**: `scripts/tts.py` synthesizes each section with Azure, concatenates them, and writes `podcast_audio.wav`, a punctuation-anchored `podcast_audio.srt`, `timing.json` and `cues.json`. A pronunciation layer turns digits, versions and acronyms into spoken Chinese while subtitles keep the display text.
3. **Visuals**: one Remotion component per video, timed from `timing.json` (audio is the master clock) with entrances anchored to `cues.json`.
4. **Still audit and preview**: one still per section, then a Studio review gate before rendering.
5. **Render** to MP4; optional background music and delivery extras (covers, publish info).

A Remotion project can override any default (voice, visual style, render flags, its own TTS or audit scripts) in its `AGENTS.md`; the skill reads that file first.

## 🚀 Install

Point your agent's skills directory at `skills/video-podcast-maker-lite`, for example:

```bash
git clone https://github.com/Agents365-ai/video-podcast-maker.git ~/skills-src/video-podcast-maker
ln -s ~/skills-src/video-podcast-maker/skills/video-podcast-maker-lite ~/.claude/skills/video-podcast-maker-lite
```

The skill sets `disable-model-invocation: true`, so invoke it explicitly (`/video-podcast-maker-lite <topic>` or read its `SKILL.md`).

## 📋 Requirements

- Python 3.10+ with `pip3 install azure-cognitiveservices-speech`
- `AZURE_SPEECH_KEY` and `AZURE_SPEECH_REGION` in the environment
- ffmpeg, Node 18+, and one Remotion project

## 📁 Layout

```text
skills/video-podcast-maker-lite/
├── SKILL.md                 # workflow, composition contract, rules
├── references/
│   ├── natural-narration.md # canonical script-style rules (pre-write)
│   ├── script-polish.md     # canonical script-style rules (post-draft)
│   ├── pronunciation.md     # polyphones, aliases, spoken layer
│   ├── subtitles.md         # SRT packing contract, cues.json
│   ├── packaging.md         # angle, hook, title, cover, review loop
│   └── bgm.md               # optional background music
└── scripts/tts.py           # Azure SSML TTS
skills/video-director/       # optional: replaces lite Step 3 with a shot list
├── SKILL.md                 # shot grammar, D1-D6 workflow, layout rules
├── references/
│   ├── styles.md            # per-episode style brief (examples, not a menu)
│   └── shot-types.md        # 11 shot types and how to make each
├── scripts/shots.py         # shot-list checks, cue phrase -> frames
└── templates/               # director.tsx (ShotTrack, Camera, MediaShot), shot_stills.mjs
images/                      # pipeline diagram (.drawio source + PNG with embedded XML)
tests/                       # pytest for tts.py and the skill docs
```

## 🧪 Tests

```bash
pytest -q
```

## 🕰️ History

Until 2026-12-06 this repository also shipped the full `video-podcast-maker` skill (multi-backend TTS, shorts, platform matrix, design learning) and the tool-agnostic `video-podcast-maker-nano`. Both were removed in favour of the lite pipeline; their last state is in git history before that date. See [CHANGELOG.md](CHANGELOG.md).

## 💖 Support

If this project helps you, consider supporting the author:

<table>
  <tr>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/qrcode/wechat-pay.png" width="180" alt="WeChat Pay">
      <br>
      <b>WeChat Pay</b>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/qrcode/alipay.png" width="180" alt="Alipay">
      <br>
      <b>Alipay</b>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/qrcode/buymeacoffee.png" width="180" alt="Buy Me a Coffee">
      <br>
      <b>Buy Me a Coffee</b>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/Agents365-ai/images_payment/main/awarding/award.gif" width="180" alt="Tip Author">
      <br>
      <b>Tip Author</b>
    </td>
  </tr>
</table>

## 👤 Author

**Agents365-ai**

- GitHub: <https://github.com/Agents365-ai>
- Bilibili: <https://space.bilibili.com/441831884>

## 📄 License

[MIT](LICENSE)
