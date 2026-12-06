"""End-to-end tests for the lite tts.py main(): a fake Azure synthesizer
returns word boundaries for the SPOKEN text (as the real service does) and
writes real silent WAVs, so the ffmpeg concat, SRT packing, timing.json and
cues.json paths all run. Needs ffmpeg/ffprobe on PATH.
"""
import html
import importlib.util
import json
import os
import re
import shutil
import sys
import wave

import pytest

LITE_TTS = os.path.join(
    os.path.dirname(__file__), os.pardir,
    "skills", "video-podcast-maker-lite", "scripts", "tts.py",
)
spec = importlib.util.spec_from_file_location("lite_tts_pipeline", LITE_TTS)
lite_tts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lite_tts)

needs_ffmpeg = pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe")),
    reason="ffmpeg/ffprobe not installed",
)

TOKEN_SEC = 0.2
PUNCT = "，。！？、：；“”‘’…—,.!?:;/ "


def _fake_synth(ssml, voice, part_file):
    """Stand-in for _synth_azure_once: one boundary per spoken token."""
    spoken = html.unescape(re.sub(r"<[^>]+>", "", ssml))
    tokens = re.findall(r"[A-Za-z]+|[0-9]+|[^\sA-Za-z0-9]", spoken)
    raw = []
    for i, tok in enumerate(tokens):
        raw.append({"text": tok, "offset": int(i * TOKEN_SEC * 1e7),
                    "duration": int(TOKEN_SEC * 0.9 * 1e7)})
    duration = len(tokens) * TOKEN_SEC
    with wave.open(part_file, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00" * int(16000 * duration))
    return duration, raw


def _squash(text):
    return "".join(ch for ch in text if ch not in PUNCT)


SCRIPT = """\
[SECTION:hero|开场]
推理速度提升了 10 倍，成本降到 1/3。

[SECTION:models|型号]
Qwen3.5 有 9B 和 35B 两个尺寸，都是 MoE 架构。上下文 1M token。
"""


@pytest.fixture
def run_main(tmp_path, monkeypatch):
    def _run(script=SCRIPT):
        src = tmp_path / "podcast.txt"
        src.write_text(script, encoding="utf-8")
        out = tmp_path / "out"
        monkeypatch.setattr(lite_tts, "_synth_azure_once", _fake_synth)
        monkeypatch.setenv("HOME", str(tmp_path))  # no global dicts
        monkeypatch.setattr(sys, "argv", ["tts.py", str(src), str(out)])
        assert lite_tts.main() == 0
        srt = (out / "podcast_audio.srt").read_text(encoding="utf-8")
        timing = json.loads((out / "timing.json").read_text(encoding="utf-8"))
        cues = json.loads((out / "cues.json").read_text(encoding="utf-8"))
        return srt, timing, cues
    return _run


@needs_ffmpeg
def test_subtitles_keep_display_text_once_per_section(run_main):
    """Numbers and aliases must appear exactly once, in display form.

    Regression: merge_boundaries was fed the display text while Azure's
    boundaries follow the spoken text, so every section with a number
    dumped its display text as fake punctuation and then repeated it.
    """
    _, timing, cues = run_main()
    for sec in timing["sections"]:
        got = "".join(c["text"] for c in cues["cues"] if c["section"] == sec["name"])
        assert _squash(got) == _squash(sec["text"]), sec["name"]
    joined = "".join(c["text"] for c in cues["cues"])
    for spoken_form in ("十倍", "千问", "九B", "M O E", "一兆"):
        assert spoken_form not in joined


@needs_ffmpeg
def test_cues_are_ordered_and_inside_their_section(run_main):
    _, timing, cues = run_main()
    starts = {s["name"]: s["start_time"] for s in timing["sections"]}
    ends = {s["name"]: s["end_time"] for s in timing["sections"]}
    prev_end = -1.0
    for c in cues["cues"]:
        assert c["start"] < c["end"]
        assert c["start"] >= prev_end - 1e-6
        assert starts[c["section"]] - 1e-6 <= c["start"] < ends[c["section"]]
        assert c["section_frame"] == round((c["start"] - starts[c["section"]]) * 30)
        prev_end = c["end"]


@needs_ffmpeg
def test_srt_matches_cues_json(run_main):
    srt, _, cues = run_main()
    blocks = [b for b in srt.strip().split("\n\n") if b.strip()]
    assert len(blocks) == len(cues["cues"])
    for block, cue in zip(blocks, cues["cues"], strict=True):
        assert block.splitlines()[2] == cue["text"]


@needs_ffmpeg
def test_timing_matches_synthesized_audio(run_main):
    _, timing, _ = run_main()
    total = sum(s["duration"] for s in timing["sections"])
    assert timing["total_duration"] == pytest.approx(total)
    assert timing["total_frames"] >= round(total * 30)


@needs_ffmpeg
def test_probe_duration_fails_loudly_on_unreadable_audio(tmp_path):
    bogus = tmp_path / "part_0.wav"
    bogus.write_text("not audio", encoding="utf-8")
    with pytest.raises(RuntimeError, match="ffprobe"):
        lite_tts.probe_duration(str(bogus))
