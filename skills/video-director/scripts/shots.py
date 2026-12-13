#!/usr/bin/env python3
"""Check a video's shot list against the anti-slide rules and resolve its cue
phrases to frames for the Remotion editor.

Usage:
  python3 shots.py videos/<name> --plan   # shot-list review: rules only, no media check
  python3 shots.py videos/<name>          # rules + media files, then write shots.frames.json

Reads shots.json, timing.json and cues.json from the video dir. Prints the shot
table, lists every violation, and exits 1 if there is any. --plan also prints the
style briefs of the most recent sibling episodes, which the new brief must differ from.
"""
import argparse
import json
import sys
from pathlib import Path

MAX_DWELL = 180        # frames (6 s at 30 fps) one composition may hold with no change
MIN_SHOT = 30          # frames; shorter shots read as flicker
MIN_SECTION_SHOTS = 3  # non-chapter shots per content section
MIN_TYPES = 3          # distinct non-chapter shot types per video
MAX_DIAGRAM_SHARE = 0.4
DEFAULT_EASE = 24      # frames a camera move takes; same default as Camera in director.tsx
SETTLE = 12            # frames the camera must rest on a move's target before the cut

LIVE = {"capture-term", "capture-web", "footage", "ai-clip", "3d", "mechanism"}
TYPES = LIVE | {"canvas", "diagram", "type", "still-motion", "chapter"}
NEEDS_SRC = LIVE | {"still-motion"}
BOOKENDS = {"hero", "outro"}
STYLE_KEYS = ("name", "palette", "type", "motion", "signature", "differs_from_last")


def squash(text):
    return "".join(text.split())


def make_resolver(timing, cues):
    """Return resolve(section, phrase) -> global frame where phrase starts.

    Inside a cue the frame is interpolated by character position (cues run about
    4 s, too coarse for a cut); a cue without time/end falls back to its start.
    """
    sections = {s["name"] for s in timing["sections"]}
    by_section = {}
    for cue in cues:
        by_section.setdefault(cue["section"], []).append(cue)

    def resolve(section, phrase):
        if section not in sections:
            raise ValueError(f"unknown section '{section}'")
        entries = by_section.get(section, [])
        target = "".join(squash(c["text"]) for c in entries).find(squash(phrase))
        if target < 0:
            raise ValueError(f"phrase not in {section} cues: '{phrase}'")
        offset = 0
        for cue in entries:
            n = len(squash(cue["text"]))
            if offset + n > target:
                if "time" in cue and "end" in cue:
                    span = (cue["end"] - cue["time"]) * timing["fps"]
                    return cue["frame"] + round(span * (target - offset) / n)
                return cue["frame"]
            offset += n
        raise ValueError(f"phrase not in {section} cues: '{phrase}'")

    return resolve


def build(doc, timing, cues, video_dir=None):
    """Return (resolved shots, errors). video_dir=None skips the media-file check."""
    errors = []
    style = doc.get("style")
    missing_keys = [k for k in STYLE_KEYS if not (isinstance(style, dict) and style.get(k))]
    if missing_keys:
        errors.append(f"shots.json: the style brief lacks {missing_keys} (see references/styles.md)")
    shots = doc.get("shots") or []
    if not shots:
        return [], errors + ["shots.json: no shots"]

    resolve = make_resolver(timing, cues)
    order = [s["name"] for s in timing["sections"]]
    start_of = {s["name"]: s["start_frame"] for s in timing["sections"]}
    total = timing["total_frames"]

    resolved, seen_sections = [], []
    for i, shot in enumerate(shots):
        sid = shot.get("id", f"#{i}")
        kind, section = shot.get("type"), shot.get("section")
        if kind not in TYPES:
            errors.append(f"{sid}: unknown type '{kind}'")
        if section not in start_of:
            errors.append(f"{sid}: unknown section '{section}'")
            continue
        first_in_section = section not in seen_sections
        if first_in_section:
            seen_sections.append(section)
            if shot.get("at"):
                errors.append(f"{sid}: first shot of '{section}' starts at the section start; drop 'at'")
        elif not shot.get("at"):
            errors.append(f"{sid}: needs 'at', the cue phrase where it cuts in")
        try:
            start = start_of[section] if first_in_section else resolve(section, shot["at"])
            beats = [resolve(section, p) for p in shot.get("beats", [])]
            moves = [resolve(section, m["at"]) for m in shot.get("moves", [])]
            eases = [m.get("ease", DEFAULT_EASE) for m in shot.get("moves", [])]
        except (KeyError, ValueError) as exc:
            errors.append(f"{sid}: {exc}")
            continue
        if kind in NEEDS_SRC and not shot.get("src"):
            errors.append(f"{sid}: type '{kind}' needs 'src'")
        if video_dir is not None and shot.get("src") and not (video_dir / shot["src"]).exists():
            errors.append(f"{sid}: missing media {shot['src']}")
        bad = [e for e in eases if not (isinstance(e, int) and e > 0)]
        if bad:
            errors.append(f"{sid}: move ease must be a positive frame count, got {bad}")
            continue
        resolved.append({**shot, "id": sid, "from": start, "_beats": beats, "_moves": moves, "_eases": eases})

    if seen_sections != [s for s in order if s in seen_sections]:
        errors.append(f"shots are out of section order: {seen_sections}")
    missing = [s for s in order if s not in seen_sections]
    if missing:
        errors.append(f"sections with no shot: {missing}")
    if errors:
        return [], errors

    for i, shot in enumerate(resolved):
        end = resolved[i + 1]["from"] if i + 1 < len(resolved) else total
        shot["durationInFrames"] = end - shot["from"]
        sid, kind = shot["id"], shot["type"]
        if shot["durationInFrames"] < MIN_SHOT:
            errors.append(f"{sid}: {shot['durationInFrames']} frames; a shot needs at least {MIN_SHOT}")
        marks = sorted(shot["_beats"] + shot["_moves"])
        outside = [m for m in marks if not shot["from"] < m < end]
        if outside:
            errors.append(f"{sid}: beat or move outside the shot (frames {outside})")
        moves = sorted(zip(shot["_moves"], shot.pop("_eases")))
        for (a, ea), (b, _) in zip(moves, moves[1:]):
            if b < a + ea:
                errors.append(f"{sid}: a move starts {(a + ea - b) / timing['fps']:.1f} s before the one "
                              f"before it lands (the camera would jump); space the phrases or shorten 'ease'")
        if moves and moves[-1][0] + moves[-1][1] + SETTLE > end:
            late = moves[-1][0] + moves[-1][1] + SETTLE - end
            errors.append(f"{sid}: the last camera move lands {late / timing['fps']:.1f} s too late "
                          f"(needs {SETTLE} frames of rest before the cut); start it on an earlier phrase "
                          f"or shorten its 'ease'")
        if kind not in LIVE:
            points = [shot["from"]] + [m for m in marks if shot["from"] < m < end] + [end]
            dwell = max(b - a for a, b in zip(points, points[1:]))
            if dwell > MAX_DWELL:
                errors.append(f"{sid}: holds {dwell / timing['fps']:.1f} s with no change; "
                              f"add beats or moves, or split the shot")
        if i and kind == resolved[i - 1]["type"] and kind not in LIVE:
            errors.append(f"{sid}: same type '{kind}' as the shot before it (a slide flip)")
        shot["beats"] = [{"phrase": p, "frame": f - shot["from"]}
                         for p, f in zip(shot.get("beats", []), shot.pop("_beats"))]
        shot["moves"] = [{**m, "frame": f - shot["from"]}
                         for m, f in zip(shot.get("moves", []), shot.pop("_moves"))]

    for section in order:
        if section in BOOKENDS:
            continue
        n = sum(1 for s in resolved if s["section"] == section and s["type"] != "chapter")
        if n < MIN_SECTION_SHOTS:
            errors.append(f"section '{section}': {n} shots; needs at least {MIN_SECTION_SHOTS}")
    kinds = {s["type"] for s in resolved} - {"chapter"}
    if len(kinds) < MIN_TYPES:
        errors.append(f"video uses {len(kinds)} shot types {sorted(kinds)}; needs at least {MIN_TYPES}")
    diagram = sum(s["durationInFrames"] for s in resolved if s["type"] == "diagram")
    if diagram > MAX_DIAGRAM_SHARE * total:
        errors.append(f"diagram shots fill {diagram / total:.0%} of the runtime; max {MAX_DIAGRAM_SHARE:.0%}")
    if resolved[0]["type"] in {"chapter", "diagram"}:
        errors.append(f"{resolved[0]['id']}: the opening shot is the hook; use motion, not '{resolved[0]['type']}'")
    return resolved, errors


def recent_styles(video_dir, n=3):
    """Style briefs of the n most recently changed sibling episodes: [(dir name, style)]."""
    here = video_dir.resolve()
    found = []
    for path in here.parent.glob("*/shots.json"):
        if path.parent.resolve() == here:   # also skips a symlink to this episode
            continue
        try:
            style = json.loads(path.read_text(encoding="utf-8")).get("style")
        except (OSError, ValueError):
            continue
        if isinstance(style, dict):
            found.append((path.stat().st_mtime, path.parent.name, style))
    return [(name, style) for _, name, style in sorted(found, reverse=True)[:n]]


def style_clashes(style, recent):
    """A brief that copies a recent one by name or by palette is not a new design."""
    errors = []
    if not isinstance(style, dict):
        return errors
    for name, other in recent:
        if style.get("name") and style.get("name") == other.get("name"):
            errors.append(f"style: same name '{style['name']}' as {name}; design a new brief")
        if style.get("palette") and style.get("palette") == other.get("palette"):
            errors.append(f"style: same palette as {name}; differ on at least two axes")
    return errors


def style_lines(recent):
    rows = ["recent style briefs (the new one must differ on at least two axes):"]
    for name, st in recent:
        rows.append(f"  {name}: {st.get('name', '?')}")
        for key in ("palette", "type", "motion", "signature"):
            if st.get(key):
                val = st[key] if isinstance(st[key], str) else json.dumps(st[key], ensure_ascii=False)
                rows.append(f"    {key}: {val}")
    return "\n".join(rows)


def only_sections(timing, names):
    """Cut timing to consecutive sections; total_frames becomes the end of the last one."""
    idx = [i for i, s in enumerate(timing["sections"]) if s["name"] in names]
    if len(idx) != len(names) or idx != list(range(idx[0], idx[0] + len(idx))):
        raise SystemExit(f"--sections must name consecutive sections of timing.json: {names}")
    sel = [timing["sections"][i] for i in idx]
    return {**timing, "sections": sel, "total_frames": sel[-1]["start_frame"] + sel[-1]["duration_frames"]}


def table(shots, fps):
    rows = [f"{'id':<8}{'section':<14}{'type':<14}{'start':>7}{'len':>6}  what"]
    for s in shots:
        rows.append(f"{s['id']:<8}{s['section']:<14}{s['type']:<14}"
                    f"{s['from'] / fps:>6.1f}s{s['durationInFrames'] / fps:>5.1f}s  {s.get('what', '')}")
    return "\n".join(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video_dir", type=Path)
    ap.add_argument("--plan", action="store_true", help="check the rules only: no media check, no output file")
    ap.add_argument("--sections", help="comma list of consecutive sections, for a partial cut (a pilot)")
    args = ap.parse_args(argv)
    d = args.video_dir
    load = lambda name: json.loads((d / name).read_text(encoding="utf-8"))
    doc, timing, cues = load("shots.json"), load("timing.json"), load("cues.json")
    if args.sections:
        timing = only_sections(timing, args.sections.split(","))
    shots, errors = build(doc, timing, cues, None if args.plan else d)
    if args.plan:   # the brief is designed and reviewed here; D6 re-checks keep it
        recent = recent_styles(d)
        errors += style_clashes(doc.get("style"), recent)
        if recent:
            print(style_lines(recent))
    if shots:
        print(table(shots, timing["fps"]))
    for e in errors:
        print("ERROR", e, file=sys.stderr)
    if errors:
        return 1
    if not args.plan:
        out = {"style": doc["style"], "fps": timing["fps"], "total_frames": timing["total_frames"], "shots": shots}
        (d / "shots.frames.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {d / 'shots.frames.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
