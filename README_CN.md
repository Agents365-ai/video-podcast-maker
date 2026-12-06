# video-podcast-maker

[English](README.md)

一个把选题做成解说视频的 agent skill：**脚本 → Azure TTS（SSML）→ Remotion → 1080p/4K MP4**。仓库只包含一个 skill：`video-podcast-maker-lite`。

## 流程

1. **脚本**：按 `[SECTION:name]` 分节写 `podcast.txt`，遵循口语化写稿规则；写完必须先过审稿关，才能合成语音。
2. **TTS**：`scripts/tts.py` 逐节调用 Azure 合成再拼接，输出 `podcast_audio.wav`、按标点断句的 `podcast_audio.srt`、`timing.json` 和 `cues.json`。读音层把数字、版本号、缩写转成中文读法，字幕仍显示原文。
3. **画面**：每期一个 Remotion 组件，时间轴以音频为准（读 `timing.json`），元素入场对齐 `cues.json` 里的字幕。
4. **静帧检查和预览**：每节出一张静帧，再在 Studio 里人工确认，确认后才渲染。
5. **渲染**出 MP4；背景音乐和交付物（封面、发布信息）按需添加。

## 安装

把 agent 的 skills 目录指向 `skills/video-podcast-maker-lite`，例如：

```bash
git clone <本仓库> ~/skills-src/video-podcast-maker
ln -s ~/skills-src/video-podcast-maker/skills/video-podcast-maker-lite ~/.claude/skills/video-podcast-maker-lite
```

skill 设置了 `disable-model-invocation: true`，需要显式调用（`/video-podcast-maker-lite <选题>`，或直接读它的 `SKILL.md`）。

## 依赖

- Python 3.10+，`pip3 install azure-cognitiveservices-speech`
- 环境变量 `AZURE_SPEECH_KEY` 和 `AZURE_SPEECH_REGION`
- ffmpeg、Node 18+，以及一个 Remotion 项目

## 目录

```text
skills/video-podcast-maker-lite/
├── SKILL.md                 # 流程、合成约定、规则
├── references/
│   ├── natural-narration.md # 写稿规则源头（写之前）
│   ├── script-polish.md     # 写稿规则源头（初稿之后）
│   ├── pronunciation.md     # 多音字、别名、读音层
│   ├── subtitles.md         # 字幕断句约定、cues.json
│   └── bgm.md               # 可选背景音乐
└── scripts/tts.py           # Azure SSML TTS
tests/                       # tts.py 与文档的 pytest
```

## 测试

```bash
pytest -q
```

## 历史

2026-12-06 之前，本仓库还包含完整版 `video-podcast-maker`（多 TTS 后端、竖屏短视频、多平台发布、设计学习）和不绑定工具的 `video-podcast-maker-nano`。两者已删除，只保留 lite；它们的最后状态在该日期之前的 git 历史里。

## 许可

MIT
