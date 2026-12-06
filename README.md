# video-podcast-maker

[中文](README_CN.md)

An agent skill that turns a topic into a narrated explainer video: **script → Azure TTS (SSML) → Remotion → 1080p/4K MP4**. It ships as one skill, `video-podcast-maker-lite`.

## What it does

1. **Script**: a sectioned `podcast.txt` (`[SECTION:name]` markers) written to spoken-Chinese style rules, then a mandatory review gate before any audio is made.
2. **TTS**: `scripts/tts.py` synthesizes each section with Azure, concatenates them, and writes `podcast_audio.wav`, a punctuation-anchored `podcast_audio.srt`, `timing.json` and `cues.json`. A pronunciation layer turns digits, versions and acronyms into spoken Chinese while subtitles keep the display text.
3. **Visuals**: one Remotion component per video, timed from `timing.json` (audio is the master clock) with entrances anchored to `cues.json`.
4. **Still audit and preview**: one still per section, then a Studio review gate before rendering.
5. **Render** to MP4; optional background music and delivery extras (covers, publish info).

## Install

Point your agent's skills directory at `skills/video-podcast-maker-lite`, for example:

```bash
git clone <this repo> ~/skills-src/video-podcast-maker
ln -s ~/skills-src/video-podcast-maker/skills/video-podcast-maker-lite ~/.claude/skills/video-podcast-maker-lite
```

The skill sets `disable-model-invocation: true`, so invoke it explicitly (`/video-podcast-maker-lite <topic>` or read its `SKILL.md`).

## Requirements

- Python 3.10+ with `pip3 install azure-cognitiveservices-speech`
- `AZURE_SPEECH_KEY` and `AZURE_SPEECH_REGION` in the environment
- ffmpeg, Node 18+, and one Remotion project

## Layout

```text
skills/video-podcast-maker-lite/
├── SKILL.md                 # workflow, composition contract, rules
├── references/
│   ├── natural-narration.md # canonical script-style rules (pre-write)
│   ├── script-polish.md     # canonical script-style rules (post-draft)
│   ├── pronunciation.md     # polyphones, aliases, spoken layer
│   ├── subtitles.md         # SRT packing contract, cues.json
│   └── bgm.md               # optional background music
└── scripts/tts.py           # Azure SSML TTS
tests/                       # pytest for tts.py and the skill docs
```

## Tests

```bash
pytest -q
```

## History

Until 2026-12-06 this repository also shipped the full `video-podcast-maker` skill (multi-backend TTS, shorts, platform matrix, design learning) and the tool-agnostic `video-podcast-maker-nano`. Both were removed in favour of the lite pipeline; their last state is in git history before that date.

## License

MIT
