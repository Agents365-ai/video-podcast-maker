"""Tests for video-director's shots.py: the anti-slide shot-list rules and
cue-phrase resolution. Pure functions, no media."""
import importlib.util
import json
import os

SHOTS = os.path.join(
    os.path.dirname(__file__), os.pardir,
    "skills", "video-director", "scripts", "shots.py",
)
spec = importlib.util.spec_from_file_location("director_shots", SHOTS)
shots_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shots_mod)

# hero 0-300, body 300-900, outro 900-1000 (30 fps)
TIMING = {"fps": 30, "total_frames": 1000, "sections": [
    {"name": "hero", "start_frame": 0, "duration_frames": 300},
    {"name": "body", "start_frame": 300, "duration_frames": 600},
    {"name": "outro", "start_frame": 900, "duration_frames": 100},
]}
CUES = [
    {"text": "一个 5.9GB 的文件", "frame": 0, "section": "hero"},
    {"text": "大家好，欢迎来到我的频道。", "frame": 150, "section": "hero"},
    {"text": "第一步装好它", "frame": 300, "section": "body"},
    {"text": "第二步跑一遍", "frame": 450, "section": "body"},
    {"text": "第三步看结果", "frame": 600, "section": "body"},
    {"text": "结果在这里", "frame": 750, "section": "body"},
    {"text": "感谢您的观看", "frame": 900, "section": "outro"},
]


STYLE = {"name": "t", "palette": {"bg": "#fff"}, "type": {"display": "Songti SC"},
         "motion": "hard cuts", "signature": "marker", "differs_from_last": "light vs dark"}


def plan(**overrides):
    shots = [
        {"id": "h1", "section": "hero", "type": "type", "beats": ["大家好"]},
        {"id": "b1", "section": "body", "type": "capture-term", "src": "media/b1.mp4"},
        {"id": "b2", "section": "body", "at": "第二步", "type": "canvas", "moves": [{"at": "第三步", "to": [0, 0, 960, 540]}]},
        {"id": "b3", "section": "body", "at": "结果在", "type": "diagram"},
        {"id": "o1", "section": "outro", "type": "type"},
    ]
    doc = {"style": STYLE, "shots": shots}
    doc.update(overrides)
    return doc


def test_valid_plan_resolves_frames():
    resolved, errors = shots_mod.build(plan(), TIMING, CUES)
    assert errors == []
    assert [(s["id"], s["from"], s["durationInFrames"]) for s in resolved] == [
        ("h1", 0, 300), ("b1", 300, 150), ("b2", 450, 300), ("b3", 750, 150), ("o1", 900, 100)]
    assert resolved[0]["beats"] == [{"phrase": "大家好", "frame": 150}]
    assert resolved[2]["moves"][0]["frame"] == 150


def test_phrase_spanning_whitespace_and_cues():
    resolve = shots_mod.make_resolver(TIMING, CUES)
    assert resolve("hero", "5.9GB的文件") == 0
    assert resolve("body", "跑一遍第三步") == 450


def test_long_static_shot_is_rejected():
    doc = plan()
    doc["shots"][0]["beats"] = []  # hero holds 10 s with no change
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("h1: holds 10.0 s" in e for e in errors)


def test_adjacent_same_type_is_a_slide_flip():
    doc = plan()
    doc["shots"][2]["type"] = "diagram"
    doc["shots"][2].pop("moves")
    doc["shots"][2]["beats"] = ["第三步"]
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("b3: same type 'diagram'" in e for e in errors)


def test_section_needs_three_shots_and_first_shot_has_no_at():
    doc = plan()
    del doc["shots"][3]
    doc["shots"][1]["at"] = "第一步"
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("b1: first shot of 'body'" in e for e in errors)
    doc["shots"][1].pop("at")
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("section 'body': 2 shots" in e for e in errors)


def test_missing_phrase_and_missing_media(tmp_path):
    doc = plan()
    doc["shots"][3]["at"] = "不存在的话"
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("phrase not in body cues" in e for e in errors)
    _, errors = shots_mod.build(plan(), TIMING, CUES, video_dir=tmp_path)
    assert errors == ["b1: missing media media/b1.mp4"]


def test_main_writes_frames_file(tmp_path):
    for name, data in [("shots.json", plan()), ("timing.json", TIMING), ("cues.json", CUES)]:
        (tmp_path / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "media").mkdir()
    (tmp_path / "media" / "b1.mp4").write_bytes(b"")
    assert shots_mod.main([str(tmp_path)]) == 0
    out = json.loads((tmp_path / "shots.frames.json").read_text(encoding="utf-8"))
    assert out["fps"] == 30 and len(out["shots"]) == 5
    assert all("_beats" not in s for s in out["shots"])


def test_resolver_interpolates_inside_a_cue():
    cues = [{"text": "abcdefghij", "frame": 100, "time": 3.0, "end": 4.0, "section": "hero"}]
    resolve = shots_mod.make_resolver(TIMING, cues)
    assert resolve("hero", "a") == 100
    assert resolve("hero", "fgh") == 115   # 5/10 of a 30-frame cue


def test_style_brief_is_required():
    _, errors = shots_mod.build(plan(style="editorial"), TIMING, CUES)
    assert any("style brief lacks" in e for e in errors)


def test_only_sections_cuts_total():
    cut = shots_mod.only_sections(TIMING, ["hero", "body"])
    assert cut["total_frames"] == 900 and len(cut["sections"]) == 2


def test_last_move_must_land_before_the_cut():
    doc = plan()
    # b2 runs 450-750; a move at 第三步 (600) with ease 150 lands at 750, no rest
    doc["shots"][2]["moves"][0]["ease"] = 150
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("b2: the last camera move lands" in e for e in errors)
    doc["shots"][2]["moves"][0]["ease"] = 100
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert errors == []


def test_overlapping_moves_are_rejected():
    cues = [dict(c) for c in CUES]
    cues[3].update(time=15.0, end=20.0)   # 第二步跑一遍: 450-600, so 跑一遍 resolves to 525
    doc = plan()
    doc["shots"][2]["moves"] = [
        {"at": "跑一遍", "to": [0, 0, 960, 540], "ease": 100},   # 525 -> lands 625
        {"at": "第三步", "to": [960, 0, 960, 540]},              # starts 600
    ]
    _, errors = shots_mod.build(doc, TIMING, cues)
    assert len(errors) == 1 and errors[0].startswith("b2: a move starts 0.8 s before")


def test_move_ease_is_kept_and_validated():
    doc = plan()
    doc["shots"][2]["moves"][0]["ease"] = 40
    resolved, errors = shots_mod.build(doc, TIMING, CUES)
    assert errors == [] and resolved[2]["moves"][0]["ease"] == 40
    doc["shots"][2]["moves"][0]["ease"] = 0
    _, errors = shots_mod.build(doc, TIMING, CUES)
    assert any("ease must be a positive frame count" in e for e in errors)


def test_recent_styles_and_clashes(tmp_path):
    for i, name in enumerate(["ep-a", "ep-b"]):
        d = tmp_path / name
        d.mkdir()
        (d / "shots.json").write_text(json.dumps({"style": {**STYLE, "name": name}}), encoding="utf-8")
        os.utime(d / "shots.json", (1000 + i, 1000 + i))
    here = tmp_path / "new"
    here.mkdir()
    recent = shots_mod.recent_styles(here)
    assert [n for n, _ in recent] == ["ep-b", "ep-a"]
    clashes = shots_mod.style_clashes({**STYLE, "name": "ep-a"}, recent)
    assert any("same name 'ep-a'" in e for e in clashes)
    assert sum("same palette" in e for e in clashes) == 2
    fresh = {**STYLE, "name": "new", "palette": {"bg": "#111"}}
    assert shots_mod.style_clashes(fresh, recent) == []
    assert "ep-b: ep-b" in shots_mod.style_lines(recent)
