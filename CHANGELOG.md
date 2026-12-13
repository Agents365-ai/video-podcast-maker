# Changelog

## Unreleased (video-director 0.2.0)

New optional skill `skills/video-director`. It replaces only lite's Step 3 (compose visuals): one composed screen per section becomes a list of 2-6 s shots anchored to subtitle cues, cut together in Remotion. Script, TTS, Studio gate and render stay in lite. Piloted on one full 3m52s episode (36 shots).

### Added

- `SKILL.md`: the shot grammar (ten rules), workflow D1 style brief, D2 `shots.json`, D3 shot-list review gate, D4 media, D5 compose, D6 audit, and layout rules from the pilot (subtitle band, no wraps, glyph coverage, no half-empty frame past 3 s, world sizing, call-backs).
- `scripts/shots.py`: checks the rules (shots per section, dwell time, slide flips, type variety, diagram share, hook shot, camera moves that land before the cut) and resolves cue phrases to frames, interpolating inside a cue; writes `shots.frames.json`. `--plan` skips the media check, `--sections` cuts a pilot.
- `templates/director.tsx`: `ShotTrack`, `beat()`, a virtual `Camera` (linear pan, geometric zoom, per-move `ease`) and `MediaShot`.
- `templates/shot_stills.mjs`: per-shot audit stills from `shots.frames.json`, filtered by fraction and shot id.
- `references/styles.md`: a per-episode style brief that must differ from the previous episode on two axes; the examples are not presets.
- `references/shot-types.md`: recipes for terminal (vhs), web (Playwright), footage, generated clips, Blender, Manim, still-motion, canvas, diagram, type and chapter shots.
- `shots.py --plan` lists the style briefs of the three most recent sibling episodes and rejects a brief that reuses one's name or palette.
- `shot_stills.mjs` audits by default the middle of each shot, the frame each camera move lands and the last frame before the cut.
- Cover: built from the episode's style brief.
- `tests/test_director_shots.py`: 14 tests for `shots.py`.

## Unreleased (lite 1.4.0)

### Added

- `references/packaging.md`: angle, hook, pacing, title, cover and post-publish review rules. Based on 200 YouTube search results on the same topics, the opening transcripts of 9 high-view videos (five hook moves), their speech rate (250–300 Chinese chars/min vs 214 here) and a side-by-side of their covers with this pipeline's last 12.
- Removed by user decision (2026-12-13): the After publishing review loop (platform numbers at 48 hours and 7 days under `## 数据复盘`, the 5-video comparison) and `packaging.md` §6. The channel's own review of each video is the criterion.
- SKILL.md: a `# show:` line per section in Step 1 (what the screen can show; a section with nothing to show is shortened or rewritten), and a director mode: Step 3 hands off to `video-director`, whose per-shot audit replaces Step 4.
- SKILL.md: an `# angle:` line and a hook-first hero in Step 1, three title candidates and a phone-size cover check in Step 7, and an After publishing review loop (`## 数据复盘` in `publish_info.md`).

## Unreleased (lite 1.3.0)

`tts.py` now does what SKILL.md and the references said it did.

### Added

- **Pronunciation pre-flight on every run.** Flags polyphones in their
  minority reading that no whole-word phoneme entry covers (number + 行,
  命令行, 重跑, 长上下文, ...) and Latin tokens that need an alias (`file_id`,
  `Qwen4-35B-A3B`, `DeepSWE`, `vLLM`). `--check` stops after it, writes
  nothing, and exits 1 on any gap (it used to only count sections).
- **One retry per section** on a synthesis failure.
- **Duration diff on re-runs** against the previous `timing.json`; sections
  that moved more than 0.3 s are marked.

### Changed

- **Subtitle packing follows the documented contract** (ported from the
  channel repo's `generate_tts.py`): sentence ends break from 18 chars, clause
  ends from 20, `、` never breaks, a cue past 30 chars defers to the next
  punctuation within 14, ASCII tokens such as `glm-5.3-flash:cloud` are never
  split, and ASCII punctuation counts. It used to break at 10/20/40 and split
  on `、`.

### Removed

- Dead code: `_PUNCT_RE`, `_PUNCTS`, the unused `first_text` field and the
  always-false `is_silent` field in `timing.json`.

## 6.0.0 (2026-12-06)

5.3.0 was never published as a GitHub release; its changes ship as part of this
release, and the full skill they describe is removed here.

### Removed

- **The full `video-podcast-maker` skill and `video-podcast-maker-nano`.** The
  repository now ships only `video-podcast-maker-lite`, the pipeline actually in
  use. Their templates, scripts, assets, tests, CI jobs (template typecheck,
  smoke render), design references and security-scan reports went with them.
  The last state of both is in git history before this release.

### Changed

- **Script-style rules moved into lite.** `natural-narration.md` and
  `script-polish.md` now live in `skills/video-podcast-maker-lite/references/`
  and are the canonical source; lite's SKILL.md links them directly.
- **lite 1.2.0.** Reads the project's `AGENTS.md`/`CLAUDE.md` first and lets it
  override defaults and tools; BGM is off by default; adds a still-audit step,
  a post-TTS drift check and cue-anchored entrance timing; moves the SRT packing
  contract to `references/subtitles.md` and the BGM recipe to
  `references/bgm.md`; `tts.py` rounds `total_frames` up instead of truncating.
- **Tests.** `test_docs_consistency.py` (full-skill checks) is replaced by
  `tests/test_lite_docs.py` (lite links resolve, canonical sources named, no
  pointers to removed variants).

### Fixed

- **Duplicated, mistimed subtitles for any section with a number or alias.**
  `tts.py` aligned Azure's word boundaries (which follow the spoken text,
  e.g. `十倍`, `千问`) against the display text (`10 倍`, `Qwen`). The walk
  never matched, dumped the remaining display text as zero-length fake
  punctuation, then appended the real tokens, so the cue appeared twice and
  the first copy popped in whole. Boundaries are now merged against the
  spoken text and mapped back to the display text.
- **Unreadable part WAVs no longer become 0 s sections.** Durations go through
  `probe_duration()`, which raises when ffprobe cannot read a duration instead
  of silently returning 0.0 and shifting every later section.

### Added

- `tests/test_lite_pipeline.py`: runs `main()` end to end with a fake Azure
  synthesizer (spoken-text boundaries, real silent WAVs) and checks that
  subtitles keep each section's display text exactly once, cues stay ordered
  inside their sections, the SRT matches `cues.json`, and timing matches the
  audio. CI installs ffmpeg again so these tests run there.

## 5.3.0

### Removed

- **video-podcast-maker-factory skill.** The guide-only "fork lite into a
  personal variant" skill is dropped; README/README_CN/AGENTS.md no longer
  list it as a variant (its purpose was a hand-written guide with no runtime
  code, superseded by the lite/nano split).
- **365-skills marketplace distribution.** The `sync-365-skills` workflow is
  gone and this repository is the only source and install channel: `README` /
  `README_CN` / `AGENTS.md` drop the marketplace install path, the Claude Code
  Plugin badge, and the `(synced to the 365-skills marketplace ...)` note.
  Install with `npx skills add Agents365-ai/video-podcast-maker/skills/video-podcast-maker -g`
  (append nothing to install all three variants) or clone the repo. The mirror
  had been stale since 2026-09-05 (5.2.1 against this repo's 5.3.0).

### Changed

- **Variant skills point at the canonical source.** `lite` and `nano` each add a
  provenance note naming the full skill's `natural-narration.md` +
  `script-polish.md` as the source-of-truth for script-style rules (they stay
  standalone, so this is a route-for-edits pointer, not a hard import). New
  `tests/test_docs_consistency.py::test_variant_skills_point_at_canonical_script_style_source`
  guards it against future drift.

- **Lucide icons are tree-shaken.** `templates/components/iconMap.ts` replaced
  the dynamic `import * as LucideIcons` + runtime index lookup (which shipped
  every ~1600 icon, ~0.7 MB in the render bundle) with a curated static
  whitelist covering the design-guide.md semantic-mapping table + template
  defaults. Bundled icon payload drops to ~40 KB; unused icons are now dropped
  by the bundler. Icons outside the whitelist fall back to emoji / `[name]`.
- **Lottie is optional.** `@remotion/lottie` + `lottie-web` moved from
  `dependencies` to `optionalDependencies` in package.json (the default template
  path never imports `LottieAnimation`). The component documents a per-project
  install for videos that use it.
- **One-time install cost is documented.** Both READMEs now call out the
  ~2.2 GB npm + ~90 MB Chrome headless shell cost of a fresh Remotion project
  and recommend reusing an existing one. `remotion-best-practices` is reworded
  from "REQUIRED" to "Recommended" (the skill carries minimum fallback rules).

### Removed

- **ttscn component skill dependency.** All TTS now synthesizes locally
  (`scripts/tts/backends/native.py`) for the two self-contained backends:
  **edge** (default, free, no key, via edge-tts) and **azure** (Speech SDK,
  needs `AZURE_SPEECH_KEY` + `AZURE_SPEECH_REGION`). The 9-backend matrix that
  ttscn provided (cosyvoice, doubao, tencent, baidu, minimax, xunfei,
  elevenlabs, openai, google) is no longer a requirement; users who want them
  install ttsCN separately. `SKILL.md` `dependencies`, the `tts/backends`
  routing table, `components.py`, `check_prereqs.py`, `.env.example`, and the
  READMEs all updated.
- The `BACKENDS` registry is now `edge | azure`; `prefs_schema.json` and
  `.env.example` narrowed accordingly.

### Changed

- **Pronunciation layer moved in-house.** The display → spoken → display-back
  number/alias conversion and phoneme application (ported from the lite
  skill's `tts.py`) now live in `scripts/tts/backends/native.py`. Both local
  backends report native word boundaries; the section matcher and SRT consume
  the same display-text contract.
- `tests/ttscn_bridge.py` / `tests/ttscn_boundaries.py` replaced by
  `tests/native_backend.py` (routing + pronunciation + boundary-mapping).

## 5.2.1

### Security

- **learn_design reference-id generation:** `--name` and filename-derived
  ids are slugified before any directory is created — a crafted
  `images-../../escape` could previously write outside `--output-dir`, and
  space-containing ids were created but undeletable. `--show`/`--delete`
  containment now resolves symlinks (`realpath`).
- **Zero-frame extraction** is treated as failure; a run where every input
  fails exits `processing_failed` instead of success with an empty result.

### Fixed

- **Silent sections no longer steal narrated frames:** trailing silents
  (outro cards) append AFTER the narration timeline — the composition is
  registered `total_frames + trailing * 150` frames — so the outro appears
  when the audio actually ends. The 5.2.0 fix compressed the narrated
  sections to make room inside `total_frames`, desyncing visuals from audio.
- **Shorts gate matches real output:** `generate_shorts.py` renders to
  `shorts/<section>/<CompId>.mp4`; verification now finds nested files and
  probes each short against the vertical render contract (2160×3840,
  h264 + aac, ~30fps). Xiaohongshu no longer requires `output.mp4`
  (horizontal long-form is optional per the platform matrix).
- **audit_beat_sync text check:** the documented `lines: ['a', 'b']`
  syntax now feeds the narration comparison (the 5.2.0 check only read
  `t:` object entries); every displayed fragment must match, and a beat
  showing text while nothing is spoken fails.
- **Non-object manifest roots** are rejected at the single `load_manifest`
  boundary — `assets add`/`list` previously crashed with an internal error.
- **`--no-fix` preview** no longer creates `~/.video-podcast-maker/`
  (`get_state_dir(create=False)`).
- **ffprobe fallbacks:** `check_resume` survives a missing ffprobe, and
  synthesis fails loudly when neither the probe nor the envelope yields a
  duration instead of shifting every later boundary by 0s.
- All-silent single-section scripts are pinned zero-width; drift threshold
  is inclusive (`>0.5s` fails); fps probing prefers `avg_frame_rate`.

### Docs

- Remaining mutable-state paths (troubleshooting reset, zh-polyphones,
  migrate_prefs help, design-learning) corrected to `~/.video-podcast-maker/`;
  the `_structural_migrate` pointer now names its actual home in
  `scripts/learn_design.py`.
- `design_references/` moved to `~/.video-podcast-maker/design_references/`
  (the skill install dir is wiped on updates, which silently orphaned the
  reference index).

### Fixed (validation round 3)

- **Silent-section scaling:** the silent budget no longer enters the
  narration scaling numerator — every section's render start now matches
  its audio start (round-2 stretched narration by the silent budget and
  crushed the last chapter by up to 4.5s). Non-trailing silent sections
  (zero-width pauses) are dropped from the render entirely instead of
  rendering 15-frame sequences flanked by 15-frame transitions.
- **Verify sync gate:** the final-video/audio sync check now expects the
  trailing-silent append (`wav + trailing*150/fps`) — round-2's template
  change made every silent-outro video fail its own acceptance gate.
- **audit_beat_sync:** beats are parsed with balanced braces (the kinetic
  preset's nested `lines: [{ t: ... }]` was unparseable) and text
  extraction is scoped to the `lines:` array — `variant`/`c` style enums
  are no longer required narration fragments, so the preset passes.
- **Shorts gate:** shorts must be strictly vertical (2160×3840); a
  horizontal file no longer passes the douyin/weixin gate.
- **Manifest boundary:** `load_manifest` also rejects a non-list `assets`
  key (round-2 only covered non-object roots; `cmd_add`/`cmd_list` still
  crashed one level deeper).
- **Envelope codes:** `processing_failed` and `render_failed` are now
  registered in `cli_envelope.ERROR_CODES`.
- **fps probe:** `avg_frame_rate` values like `0/0` (undetermined rate)
  fall back to the nominal `r_frame_rate`.
- New contract tests: a Python mirror of the Video.tsx frame math asserts
  the rendered total and per-section alignment invariants, and an audit
  fixture shaped like the shipped kinetic preset locks in the parser
  behavior.
- Consistency tests: references/ may not point state files at
  `${SKILL_DIR}`; the step-reference regex catches `and`/`through`/`/`
  separators.

## 5.2.0


### Security

- **learn_design --delete / --show:** reference ids are now slug-validated and
  containment-checked at both the CLI boundary and the rmtree site — a crafted
  id like `../../target` could previously delete outside the reference library.
- **assets add --file:** asset ids must match a slug grammar — a crafted id could
  copy files outside the video directory. Non-object manifest roots now produce
  a clean validation error instead of an AttributeError traceback.

### Fixed

- **ShortVideo.tsx transition math:** each fade now compensates exactly one
  transition per sequence — previously every short's CTA card was truncated by
  10 frames and narration started 10 frames before the content visuals.
- **Silent sections:** `is_silent` is now honored by the Remotion templates —
  trailing outros get the documented 150-frame floor, are excluded from the
  proportional scale, and rounding lands on the last non-silent section. A
  middle silent section no longer squeezes the preceding section to ~0s.
- **verify_output.py acceptance gate:** required files and thumbnails are now
  platform-derived. The mandatory pre-publish gate was unpassable for
  xiaohongshu (3:4 thumbnail) and douyin/weixin-channels (shorts-only, no
  long-form render). The h264 + aac @ ~30fps render contract is now enforced,
  and WAV/timing drift beyond 0.5s is a hard error instead of a publishable
  warning. `--no-fix` preview no longer seeds `~/.video-podcast-maker/`.
- **ttscn chunk durations:** each part is measured with ffprobe instead of
  trusting the envelope's `duration_seconds` (e.g. Azure SSML under-reporting)
  — subtitles and section boundaries no longer drift after short-reported
  chunks.
- **Prefs migration:** learn_design's in-memory migration now applies the same
  structural transforms as migrate_prefs.py (single shared implementation) —
  it no longer deep-merges-and-stamps, which stranded old keys.
- **learn_design frame extraction:** a failed extraction (missing/oversized
  file, bad duration, ffmpeg missing/crash) is no longer indexed as a usable
  zero-frame reference.
- **audit_beat_sync:** unmapped/unparseable sections fail the gate (previously
  passed silently); beat text is compared against the narration overlapping
  its range; unexpected exceptions emit an envelope instead of a traceback.
- **phonemes merge path:** the template now resolves to the skill root, so
  existing global dictionaries actually receive newly bundled entries.
- **generate_shorts --render:** partial render failures now exit with an error
  envelope instead of success-as-long-as-one-short-rendered.
- **Read-as annotations:** the quote class matches curly quotes; section
  anchors are re-normalized with the same pinyin/read-as transforms as the
  narration text.
- **Rules of Hooks:** useEntrance/useBarFill/useCounter are no longer called
  inside `.map()` in CodeBlock, FeatureGrid, DataBar, StatCounter, and
  Timeline.
- **Template defaults:** schema minima and defaults raised to the design-guide
  floors (hero title ≥84px, body ≥32px).

### Docs

- All step-number drift fixed (retired steps 13/15, "Step 11" BGM mix →
  9.5, template copy step 9 → 8, "10 steps" → 11).
- Mutable state (`user_prefs.json`, `phonemes.json`) documented at
  `~/.video-podcast-maker/` everywhere; prefs version literals updated to 1.7.
- Added a doc-consistency regression test that validates every `Step N`
  mention across references/templates/scripts/READMEs against the canonical
  workflow step set.

## 5.1.0


### Added

- **Envelope schema assertion in the ttscn bridge.** The bridge now validates
  `meta.schema_version` on every ttscn JSON envelope (success and error)
  against the supported schema major (`1`). An incompatible major fails fast
  with an actionable message instead of silently misreading the envelope;
  an absent `schema_version` (pre-contract ttscn) is accepted. The contract
  is documented in ttscn's SKILL.md and the bridge module docstring.

## 5.0.0

### Breaking Changes

- **Removed the legacy `ttscn` backend alias and the `TTSCN_PLATFORM` env var.**
  Migration: set `TTS_BACKEND` to the platform id directly (e.g. `edge`,
  `azure`) — each backend id has routed 1:1 to the ttscn platform of the same
  name since v4.0.
- **Removed the six legacy per-backend voice env vars** (`AZURE_TTS_VOICE`,
  `EDGE_TTS_VOICE`, `VOLCENGINE_VOICE_TYPE`, `ELEVENLABS_VOICE_ID`,
  `OPENAI_TTS_VOICE`, `GOOGLE_TTS_VOICE`) **and `TTSCN_VOICE`.**
  Migration: use the generic `TTS_VOICE` env var, or persist per-backend
  voices in `user_prefs.json` under `global.tts.voices.<backend>`.
  Voice resolution precedence is now: `TTS_VOICE` > `user_prefs.json` >
  ttscn's per-platform default.
- **Renamed the four component skills to lowercase** for Pi compatibility
  (Pi requires lowercase skill names): `ttsCN` → `ttscn`, `imagenCN` →
  `imagencn`, `videogenCN` → `videogencn`, `assetSeeker` → `assetseeker`.
  Install/discovery dirs change accordingly (e.g. `~/.claude/skills/ttscn`);
  discovery matches directory names case-insensitively, so an existing
  `ttsCN`/`assetSeeker` install dir keeps working on case-sensitive
  filesystems too. The `*_HOME` env vars (`TTSCN_HOME`, `IMAGENCN_HOME`,
  `VIDEOGENCN_HOME`, `ASSETSEEKER_HOME`) are unchanged.

### Changed

- docs(tts): the bridge's consecutive-identical-token merge in
  `_merge_native_boundaries` is now framed as a generic normalization step —
  any platform may split one source token into per-syllable boundary entries;
  MiniMax is just the known example. No behavior change.
