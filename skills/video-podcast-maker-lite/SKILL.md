---
disable-model-invocation: true
name: video-podcast-maker-lite
description: Minimal personal narrated-video pipeline — a topic becomes a talking-head-free explainer MP4 (1080p or 4K) via script → Azure TTS (SSML) → Remotion. Use when the user wants a narrated explainer video from a topic, or wants to iterate on one this pipeline produced. Out of scope: vertical shorts, multi-platform publishing matrices, and non-narrative video editing.
argument-hint: "[topic]"
license: MIT
author: Agents365-ai
category: Content Creation
version: 1.4.0
---

# Video Podcast Maker Lite

A single-purpose pipeline: **topic → narration script → Azure TTS (SSML) → Remotion → 1080p/4K MP4**. The Remotion composition is generated once against the [contract below](#composition-contract), then each later video copies the previous one.

`${SKILL_DIR}` below means the directory that contains this SKILL.md. Resolve it to an absolute path before running a command; not every agent sets the variable.

## Prerequisites

```bash
pip3 install azure-cognitiveservices-speech   # the only Python dependency
export AZURE_SPEECH_KEY="..."      # Azure Speech resource key
export AZURE_SPEECH_REGION="..."   # e.g. eastasia
# ffmpeg + node 18+ required; one Remotion project with npm install done
```

## Project discovery (run before Step 1)

1. **Locate the Remotion project**: the directory containing both `src/remotion/index.ts` and `node_modules/remotion/`. Check the current working directory first; if it is not there, ask the user for the path. Do NOT scan the filesystem, and do NOT create a new project if one exists elsewhere.
2. **Read the project's own rules first**: `AGENTS.md` / `CLAUDE.md` at the project root. **Where they disagree with this skill, the project wins**: voice and rate, script templates, visual style, resolution, render flags, BGM policy, and how long commands are run. If the project ships its own tools (a TTS script, a cue generator, a still-audit script, a shared component library), use them instead of the ones described here.
3. **Avoid duplicate topics**: if the project keeps a video index (e.g. `VIDEO_INDEX.md`), grep it for the topic before writing. If earlier videos have a `## 数据复盘` section in `publish_info.md`, read the latest few: they say which angles, titles and covers worked for this channel.
4. **Inventory existing videos**: `ls videos/` and `ls -t src/remotion/*Video.tsx | head`. The most recent `*Video.tsx` is the component to copy in Step 3.
5. **Existing `videos/{name}/`?** Then this is an iteration, not a new video: reuse the directory and re-run only what changed (see [Iterating](#iterating)).
6. **No project anywhere** (first run only): scaffold once in the working directory with `npm init -y && npm i remotion @remotion/cli @remotion/transitions react react-dom`, create `src/remotion/`, and warn the user about the one-time ~2 GB install.

## Workflow (7 steps)

Run all commands from the project root. All artifacts for one video live in `videos/{name}/`; `{name}` is lowercase English, hyphen-separated.

**Long-running commands** (TTS, Studio, render) run detached when the agent's environment offers a job runner or background mode; collect the log on a later turn instead of blocking the session.

### Step 1 — Write the script: `videos/{name}/podcast.txt`

**Angle and hook first** ([`references/packaging.md`](references/packaging.md) §1–3): before drafting, put a `# angle: <audience> · <one claim or result> · <take | mechanism | hands-on>` comment on the first line. A release by itself is not an angle; prefer one result the viewer cannot get from the press release (a local run, a measurement, a demo). The hero section's first sentence is the hook (the result, surprise or question, with its number), the second says what the viewer will know by the end; greetings come after or not at all. If the project's opening template starts with a greeting, follow it and point out the conflict once. Each content section opens with the question it answers.

**Showable content**: under each section marker, add a `# show:` comment naming what the screen can show while that section is spoken: a command and its output, a page or a document passage, a number with its source, a before/after, a product in use. A section with nothing to show is told, not shown: shorten it, merge it into a neighbour, or rewrite it around something concrete. Comment lines are not spoken, and the visual step (slides or a shot list) starts from them.

One `[SECTION:xxx]` marker per video segment; section names are lowercase English (`hero`, `content-1`, `outro`). An optional display title goes after a `|`, e.g. `[SECTION:outro|thanks]`; it labels the progress-bar pill (without it the label derives from the first sentence, which can be awkward). Lines starting with `#` are ignored. Spoken text only, no markdown. Example (if the project defines opening and closing templates, use those verbatim instead):

```text
# angle: Claude Code users · one hook stops unformatted commits for good · hands-on
[SECTION:hero|开场]
# show: a file saved in the editor, the formatter fixing it on its own
改完文件忘了跑格式化？Claude Code 现在能在每次改文件之后自动替你跑。这期用 hooks 配一条规则，三分钟装好。

[SECTION:content-1|配置]
# show: settings.json with one hook rule; the terminal running it after an edit
规则写在哪？hooks 写在 settings.json 里。每条规则指定一个事件和一条命令，比如每次改完文件就跑一遍格式化。

[SECTION:outro|结尾]
感谢观看，我们下期再见。
```

### Script style (anti-AI-flavor, zh-CN)

Apply while writing, then self-check before the review gate. Goal: everyday spoken Chinese, not written prose with commas. (Distilled from [`references/natural-narration.md`](references/natural-narration.md) (pre-write checklist) and [`references/script-polish.md`](references/script-polish.md) (post-draft editing patterns with before/after examples), which are the canonical sources; edit rules there first, then mirror here.)

**Connector swap** (written → spoken): 此外→还有 · 然而→但是 · 因此→所以 · 与此同时→这时候 · 总的来说/综上所述→删掉 · 首先/其次/最后→直接讲下一件事。

**Kill list** (rewrite or delete): 赋能、打造、深入探讨、值得一提/值得注意的是、众所周知、至关重要、革命性、颠覆、天花板、无缝、闭环、抓手、里程碑、标志着、未来可期、让我们拭目以待。

**Empty bracing phrases** (delete, start with the fact): 先看…、光说没用、一句话总结、先记住一个细节、我们把 XX 全部翻了一遍。

**Structural tells**: the fix patterns:

| Pattern | Fix |
| ------ | ------ |
| Verb-noun shells: 进行优化/实现增长/做出选择 | concrete action + result: "把审批从三步改成一步" |
| Negation contrast: 不是 X,而是 Y | state Y directly |
| Three-part parallelism: 既是…又是…更是… | keep the most informative item; two beat three |
| Empty intensifiers: 显著/大幅/非常 | a number or a perceivable consequence |
| Vague attribution: 业内普遍认为/有专家指出 | named source + date, else delete the sentence |
| Slogan endings: 未来可期/注入新的活力 | land on a concrete fact: number, date, next action |

**Write for the ear**: one idea per sentence, subject first, vary sentence length, no nested clauses, no — or · as connectives (they are not spoken and clutter subtitles). A light first person is fine ("我实测下来").

**Subtitles are the script, verbatim**, so write numbers the way they should LOOK on screen: Arabic digits (`3.8`, `63K`, `98.8%`, `128G`, `10 倍`), never Chinese numerals (`六十五点一`). The same rule applies to on-screen text in the components. Do NOT write the spoken form into the script to fix pronunciation; it leaks into subtitles. `tts.py` derives the spoken layer itself (see [`references/pronunciation.md`](references/pronunciation.md)).

**Numbers must be traceable**: a precise number without a source is fabricated; drop it or attribute it.

**Self-check**: no kill-list words? no "不是…而是…"? no slogan ending? Read each section aloud; if you stumble, split the sentence. If the project names a rewrite tool for removing AI flavor, run it section by section and hand the user the change list with the script.

**STOP — script review gate (mandatory)**: when `podcast.txt` is written, halt and hand the script to the user. Do NOT run TTS until the user explicitly approves it. Audio, timings and visual entrances all derive from the script, so a late script change costs a full re-run.

### Step 2 — TTS

```bash
python3 "${SKILL_DIR}/scripts/tts.py" videos/{name}/podcast.txt videos/{name}/ --check   # lint only, free
python3 "${SKILL_DIR}/scripts/tts.py" videos/{name}/podcast.txt videos/{name}/
```

Every run starts with a pronunciation pre-flight (polyphones in their minority reading that no dict entry covers, and model ids, identifiers and camelCase acronyms with no alias). `--check` stops there without synthesizing and exits 1 if it found a gap: fix `phonemes.json` / `aliases.json` and re-run until it exits 0. Details in [`references/pronunciation.md`](references/pronunciation.md); read it before the first TTS run of a new topic.

Produces `podcast_audio.wav`, `podcast_audio.srt`, `timing.json`, and `cues.json` (per-cue text, global frame, and `section_frame`, for aligning visual entrances). Each section is synthesized separately (one retry on failure) and concatenated, and each section's duration is read from the WAV on disk with ffprobe, so section timings are exact. Re-running prints each section's duration change; a `⚠` section moved more than 0.3 s and needs its entrances re-aligned. Subtitle breaks are punctuation-anchored; the packing rules and the SRT check are in [`references/subtitles.md`](references/subtitles.md).

Knobs: `--voice` (default `zh-CN-XiaoxiaoNeural`), `--style` (`gentle` / `cheerful`; others can sound strained), `--rate` (e.g. `+5%`), `--phonemes` (whole-word pinyin dict; `~/.video-podcast-maker/phonemes.json` merged with `phonemes.json` next to the input, per-video wins), `--aliases` (display → spoken, same merge order with `aliases.json`). Env fallbacks: `TTS_VOICE` / `TTS_STYLE` / `TTS_RATE`; set them once in the shell profile for a consistent channel voice.

**Drift check (every run)**: `timing.json`'s `total_duration` must match the WAV within 0.05 s:

```bash
cd videos/{name} && python3 -c "import json,subprocess as s; w=float(s.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1','podcast_audio.wav'])); print('drift', w-json.load(open('timing.json'))['total_duration'])"
```

A larger drift means the durations came from the TTS service's report instead of the file; the render will cut the last words and subtitles will run early.

**Pace check**: Chinese characters per minute = CJK chars in `podcast.txt` / (`total_duration` / 60). High-view Chinese tech videos run 250–300; below about 230, raise `--rate` or cut words, then listen to the hero before deciding ([`references/packaging.md`](references/packaging.md) §3).

### Step 3 — Compose visuals

**Director mode**: when the user asks for shot-based visuals, or the project's rules make it the default, follow the `video-director` skill (`skills/video-director/SKILL.md` in this repository) instead of this step: 2-6 s shots anchored to cue phrases replace the one-screen-per-section layout below. Its D6 audit replaces Step 4; come back at Step 5. The composition contract's items 3 and 7 do not apply there.

- **First video ever**: generate `index.ts` + `Root.tsx` + `Video.tsx` under `src/remotion/` against the [composition contract](#composition-contract).
- **Every later video**: copy the previous video's component and edit; never start from the contract again.

**Reuse before writing**: if the project has a shared component library (e.g. `src/remotion/components/`), check its exports first and import diagram primitives, section layouts and animation hooks from there. Write a new local component only for a shape the library lacks, and if it will recur, move it into the library.

One Remotion project hosts all videos; a new video adds one component file and one `<Composition>` registration:

```text
project-root/
├── src/remotion/
│   ├── index.ts                 # registerRoot — shared, never changes
│   ├── Root.tsx                 # one <Composition id="…"> per video
│   ├── components/              # shared library, if the project has one
│   └── NextTopicVideo.tsx       # per-video component
└── videos/{name}/               # podcast.txt, wav, srt, timing.json, cues.json, mp4
```

Per video: pick a unique PascalCase component/composition id, set title and colors, and give each section a layout (a `switch (section.name)` works well).

**Visual baseline** (the project's style rules override this): every section carries at least one visual anchor (a diagram, an illustration, or official material), and text only labels it. Each card, node, pill and stat tile carries one leading emoji, or an `@lobehub/icons` brand component for a real product; one concept = one emoji across the video, and never an emoji inside a monospace value line. Credit any third-party asset with its source and license in publish_info.

**Entrance timing**: align every `useEntrance`/delay to the `section_frame` of the cue that narrates the element (from `cues.json`). A delay must be smaller than the section's `duration_frames` minus the entrance length (about 20 frames), or the element never appears.

### Step 4 — Still audit (before asking for review)

Render one still per section at about 90% of its duration and look at every frame: this catches overflow, overlap, and elements that never appear.

```bash
npx remotion still src/remotion/index.ts <CompositionId> videos/{name}/stills/<section>.png \
  --frame=<start_frame + 0.9 × duration_frames> --public-dir videos/{name}/
```

Use the project's still-audit script if it has one. Fix and re-render the affected sections before Step 5.

In director mode this step is video-director's D6: stills per shot, not per section.

### Step 5 — Preview (mandatory human gate)

```bash
npx remotion studio src/remotion/index.ts --public-dir videos/{name}/
```

Launch Studio and wait for the user to review in person. NEVER render until the user explicitly confirms ("渲染" / "render"). An adjustment request is not confirmation: apply the change, let Studio hot-reload, and ask again. Every round of visual changes needs its own fresh confirmation.

### Step 6 — Render

```bash
npx remotion render src/remotion/index.ts <CompositionId> videos/{name}/output.mp4 --public-dir videos/{name}/
```

Add the project's bitrate flag if it defines one. Then `ffprobe` both `output.mp4` and `podcast_audio.wav`: durations must match within ±0.5 s.

**BGM: off by default.** Add it only when the user asks; the fetch, mix and loudness recipe is in [`references/bgm.md`](references/bgm.md).

Stop the Studio server once the render is confirmed: a leftover Studio holds its port and keeps watching files.

### Step 7 — Delivery extras (when the project's pipeline includes them)

In this order:

- **Cover stills**: 16x9 + 4x3 Thumbnail stills via `npx remotion still`; delete the old PNG first, because stills skip existing files. One large subject (usually the logo) plus at most 8 large Chinese characters in a color that contrasts with the background, no tables or small print; check it downscaled to 320 px next to the last three covers ([`references/packaging.md`](references/packaging.md) §5).
- **`publish_info.md`**: title / description / tags / chapter timestamps (chapters derive from `timing.json`). Offer three title candidates of different types (result, question, practical) that match the hook sentence, and let the user pick (§4).
- **`assets/manifest.json`**: asset provenance.
- **Repo-level bookkeeping**: index and theme generators (e.g. a `VIDEO_INDEX.md` builder) typically key off `publish_info.md` titles, and classification scripts may refuse to run until the new video dir is added to their assignment map; run them after the publishing artifacts are in place.

## After publishing

At 48 hours and 7 days, ask the user for the platform numbers (views, CTR, average view duration, retention at 30 s, likes / coins / favorites) and append them to `publish_info.md` under `## 数据复盘`. Every 5 videos, compare which angle, title and cover types beat the channel median and propose moving what held up into the project's `AGENTS.md` ([`references/packaging.md`](references/packaging.md) §6).

## Composition contract

The composition consumes three files from `--public-dir videos/{name}/` via `staticFile()`: `podcast_audio.wav`, `podcast_audio.srt`, and `timing.json`:

```json
{
  "total_duration": 32.1,
  "fps": 30,
  "total_frames": 964,
  "sections": [{ "name": "hero", "label": "…", "start_time": 0, "duration": 11.8, "start_frame": 0, "duration_frames": 355 }]
}
```

Non-negotiables when generating a composition (each one is a real failure mode if missed):

1. **Audio is the master clock**: `calculateMetadata` returns `durationInFrames = timing.total_frames`. Never hardcode a duration. Resolution per project convention: 1920×1080 @ 30fps, or 4K (3840×2160) via a wrapper that scales a 1920×1080 design ×2 (keep the inner design at 1080p coordinates).
2. **Async assets gate rendering**: load `timing.json`/SRT with `fetch(staticFile(...))` wrapped in `delayRender`/`continueRender`, or the first frames render without data or subtitles. Bundling `timing.json` via a direct `import` is equally valid (inlined at bundle time); follow the copied component.
3. **Compensate TransitionSeries overlap**: rendered length is `sum(sections) − (N−1)×transitionFrames`. Scale every section proportionally so the total lands exactly on `total_frames` (absorb rounding on the last section); do not pad the first section.
4. **Subtitles**: parse the SRT, show the cue active at the current frame, bottom-center above the progress bar (bottom ≈ 70px). Body text ≥ 32px, titles ≥ 64px.
5. **Fail loud**: `cancelRender` with the real error if `timing.json` fails to load; a silent hang costs a render timeout to diagnose.
6. **Props type must be a `type` alias, not an `interface`**: Remotion constrains props to `Record<string, unknown>`, which interfaces fail (no implicit index signature).
7. **Chapter progress bar**: pinned to the very bottom (~55px at 1080p): one pill per section with `flex` proportional to `duration_frames` and the section `label` as text (~24px); the active pill is filled with `primaryColor` with a translucent white overlay showing intra-chapter progress, past pills gray, future pills outlined; plus a ~3px global progress line along the bottom edge. Section layouts keep the bottom ~200px clear (bar + subtitle zone).

## Iterating

- Script changed → re-run Step 2 (timestamps all shift; never hand-edit `timing.json`), re-align entrances from the new `cues.json`, then Steps 4–6. In director mode, re-run `shots.py` instead of re-aligning by hand: it re-times every shot and names the phrases that no longer exist.
- Audio re-synthesized (same script, different voice or rate) → re-run Step 2; visuals may stay if no section moved more than 0.3 s; re-enter the Step 5 gate before rendering.
- Visuals only → edit the component, re-run Step 4, and re-enter the Step 5 gate.
- Reuse the same `videos/{name}/` directory; never start a new project per video.

## Rules

1. **Project rules win** over this skill wherever they disagree (see Project discovery, item 2).
2. **Studio before render.** Never render without a fresh, explicit confirmation in the current review round (Step 5).
3. **Always `--public-dir videos/{name}/`** on every Remotion command; it is how the composition finds `timing.json`, the WAV, and the SRT.
4. One Remotion project for all videos; only `videos/{name}/` and the per-video component change.

## Troubleshooting

- `Azure Speech SDK is not installed` → `pip3 install azure-cognitiveservices-speech`.
- `Set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION first` → export both env vars.
- TTS network/auth failure → the script retries once per section; persistent `CancellationReason.Error` usually means a bad key/region or an unsupported voice/style combo.
- `ffmpeg: command not found` → `brew install ffmpeg`.
- Video/audio duration mismatch > 0.5 s → run the Step 2 drift check; if it passes, the composition violates contract item 1 or 3.
- `timing.json` not found in Studio/render → missing `--public-dir videos/{name}/`.
- An element never appears → its entrance delay exceeds the section length (Step 3, entrance timing).
