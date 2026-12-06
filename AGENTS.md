# Repository Guidelines

## Project Structure & Module Organization
This repository ships one skill, `skills/video-podcast-maker-lite/`: a personal narrated-explainer pipeline (script → Azure TTS → Remotion → MP4).

- `SKILL.md`: the workflow, the composition contract, and the iteration rules.
- `references/`: loaded on demand from SKILL.md. `natural-narration.md` and `script-polish.md` are the canonical script-style rules (SKILL.md carries a distilled copy; edit the references first, then mirror). `pronunciation.md`, `subtitles.md` and `bgm.md` cover TTS readings, SRT packing, and optional background music.
- `scripts/tts.py`: the single Azure SSML TTS script (audio, SRT, `timing.json`, `cues.json`).

Tests live in `tests/` at the repo root. The full `video-podcast-maker` and `video-podcast-maker-nano` skills were removed on 2026-12-06; their last state is in git history before that date.

## Build, Test, and Development Commands
Use Python 3.10+.

- `pytest -q` (repo root): run the tests.
- `python3 skills/video-podcast-maker-lite/scripts/tts.py <podcast.txt> <out_dir> --check`: lint a script for pronunciation gaps without synthesis.

## Coding Style & Naming Conventions
Use 4-space indentation in Python, snake_case names, and keep `tts.py` a single CLI-friendly file with stdlib plus the Azure SDK only. Keep doc steps explicit and command examples copy-pastable.

## Testing Guidelines
Tests use `pytest`; name them `tests/test_*.py`. `tts.py` is loaded by file path in the tests (its module name would clash otherwise). Pure functions only: no network, no Azure calls.

## zh-CN Script & Pronunciation Conventions
Hard-won rules for narration scripts (`videos/{name}/podcast.txt`) and on-screen text; the full rationale lives in `skills/video-podcast-maker-lite/SKILL.md` ("Script style"):

- Numbers are always Arabic digits (`86.1`, `1.5G`, `1200 万`), in scripts AND in Remotion component text, never spelled-out Chinese numerals. TTS spoken forms are derived by `tts.py`'s pronunciation layer (`pronounce()` + `PRONUNCIATION_ALIASES`); never write the spoken form into the script to fix a misreading.
- Brand/term readings that can't be derived mechanically (e.g. `Qwen`→千问, `MoE`→M-O-E, `FP8`→F-P-八) go into `aliases.json` (per-video or `~/.video-podcast-maker/`), not into the script.
- Do not use SSML `<sub alias>` for pronunciation overrides: Azure's word-boundary events for `<sub>` span raw markup and corrupt subtitles (tried, abandoned).
- Model-name runs use digits + 顿号 (`9B Dense、35B MoE、397B MoE`) so TTS breaks cleanly.
- When changing the pronunciation layer in `tts.py`, extend `tests/test_lite_pronounce.py` and run `pytest -q`.

## Commit & Pull Request Guidelines
Use Conventional Commit style with optional scopes, e.g. `feat(tts): ...`, `fix(lite): ...`, `docs: ...`. PRs include a short summary, the affected workflow step, and test evidence (`pytest -q`, a `--check` run, or a render).

## Security & Configuration Tips
Do not commit real API keys or generated media. Keep secrets in shell env vars such as `AZURE_SPEECH_KEY`. Treat files under `videos/` as local state.
