---
disable-model-invocation: true
name: video-director
description: >-
  The visual stage of a narrated explainer video, replacing "one section = one slide" with a
  shot list: 2-6 s shots anchored to subtitle cues, each drawn by the right source (terminal and
  web captures, footage, generated clips, Blender, Manim, a camera over a large canvas, kinetic
  type), and Remotion used as the editor that cuts them together. Use when the user asks for
  director mode, a less slide-like video, or shot-based visuals for a video-podcast-maker-lite
  episode. Runs after TTS (needs timing.json and cues.json); hands back to lite's still audit,
  Studio gate and render.
argument-hint: "[videos/<name>]"
license: MIT
category: Content Creation
version: 0.2.0
---

# Video Director

`video-podcast-maker-lite` makes one composed screen per section: a centered title, boxes and arrows, entrances one by one, then a flip to the next section. That is a slide deck with a voice-over. This skill replaces only lite's **Step 3 (Compose visuals)**. Script, TTS, still audit, Studio gate, render and delivery stay in lite.

```text
lite Step 1-2 (script, TTS)  ->  timing.json + cues.json
            |
            v
D1 style brief -> D2 shots.json -> D3 shots.py --plan + STOP (shot-list review)
            -> D4 media per shot -> D5 compose (Remotion as editor) -> D6 audit
            |
            v
lite Step 5-7 (Studio gate, render, delivery)
```

`${SKILL_DIR}` is the directory that contains this SKILL.md; resolve it to an absolute path before running a command.

## Before starting

1. The script is approved and TTS has run: `videos/<name>/timing.json` and `cues.json` exist and the drift check passed.
2. Read the project's `AGENTS.md` / `CLAUDE.md`. Some project rules assume one screen per section: a per-section layout style, a chapter pill bar, a fixed background color. **Quote each such rule to the user once per episode and ask whether director mode overrides it here.** Do not decide silently. Rules about scripts, TTS, subtitles size, numbers, emoji, covers and publishing still apply unchanged.
3. If the project has never used this skill, install the two templates once; later episodes reuse them:
   - `${SKILL_DIR}/templates/director.tsx` into the shared component library (e.g. `src/remotion/components/director.tsx`), exported from its barrel.
   - `${SKILL_DIR}/templates/shot_stills.mjs` into the project's `scripts/` (it resolves the repo root as `scripts/..` and imports the project's `@remotion/bundler`, so it cannot run from the skill directory).

## The grammar (what makes it not a slide deck)

`shots.py` enforces the first seven rules and exits 1 on a violation.

1. **The shot is the unit, not the section.** A shot starts on a cue phrase and lasts until the next shot. Every content section has at least 3 shots.
2. **Nothing holds still for more than 6 s.** A non-live shot needs a `beat` (something enters or changes) or a `move` (the camera goes somewhere) at least every 6 s. Live types (captures, footage, clips, 3D, Manim) carry their own motion.
3. **No slide flips.** Two adjacent shots never share a non-live type.
4. **Variety.** At least 3 shot types per video; `diagram` fills at most 40% of the runtime.
5. **The opening shot is the hook.** It is not a chapter card or a diagram: show the result, the number or the surprise in motion.
6. **Every phrase resolves.** Shots, beats and moves name cue phrases, not frame numbers, so a re-run TTS re-times them automatically.
7. **Every camera move lands.** A move takes its `ease` frames (default 24); the next move starts only after it lands, and the last one lands at least 12 frames before the cut. A pull-back cut off mid-move is the most common camera bug, and stills at 0.5 and 0.9 of a shot do not catch it.
8. **No persistent chrome.** No title header on every frame, no chapter pill bar. Section changes are shown by `chapter` cards or by the cut itself; a progress line of 4 px or less at the bottom edge is allowed.
9. **Hard cuts by default.** Cut on the cue. Dissolves only where the style brief's `motion` calls for them.
10. **Text budget stays.** On-screen text labels the picture; the narration carries the argument. A screen with more than one line of reading has failed.

## D1: Style brief

Design the episode's look from its topic, following [`references/styles.md`](references/styles.md): palette, faces, motion, one signature device, and how it differs from the previous episode (on at least two axes). Write it as the `style` object at the top of `shots.json`. The examples there are starting points, not a menu. `shots.py --plan` prints the briefs of the three most recent sibling episodes (their `shots.json`) to design against, and rejects a brief that reuses one's name or palette.

## D2: Shot list

Write `videos/<name>/shots.json`. Start from the script's `# show:` lines (lite Step 1), which name what each section can show; read `podcast.txt` and `cues.json` side by side and give each idea the source that shows it best (see [`references/shot-types.md`](references/shot-types.md)): a command is a terminal capture, not a drawing of a terminal; a product is its footage or its page, not a box with its name; a mechanism is an animation or a canvas the camera walks through.

```json
{
  "style": { "name": "…", "why": "…", "palette": {…}, "type": {…}, "motion": "…", "signature": "…", "differs_from_last": "…" },
  "shots": [
    { "id": "h1", "section": "hero", "type": "capture-term", "src": "media/shots/h1.mp4", "world": [3840, 2160],
      "what": "the 5.9GB file loads and answers",
      "moves": [{ "at": "分数只掉了", "to": [1800, 1200, 1600, 900] }] },
    { "id": "h2", "section": "hero", "at": "大家好", "type": "type", "what": "27B -> 5.9GB",
      "beats": ["这期讲"] },
    { "id": "c1", "section": "content-1", "type": "chapter", "what": "01 三值权重" },
    { "id": "c2", "section": "content-1", "at": "每个权重", "type": "canvas", "what": "one weight -> -1/0/+1",
      "beats": ["只能取"], "moves": [{ "at": "打包", "to": [1920, 0, 1920, 1080] }] }
  ]
}
```

| field | meaning |
|---|---|
| `id` | short and unique; media files are named after it |
| `section` | section name from `timing.json` |
| `at` | cue phrase where the shot cuts in; omit on a section's first shot (it starts at the section start) |
| `type` | one of the types in `references/shot-types.md` |
| `what` | one line for the review table: what the viewer sees |
| `src` | media path relative to `videos/<name>/`, for media types |
| `beats` | cue phrases where something on screen changes |
| `moves` | camera moves: `at` (cue phrase), `to` ([x, y, w, h] in world pixels), optional `ease` (frames, default 24; a slow pull-back over a large world wants 40-50) |
| `world`, `start`, `drift` | optional camera setup: world size, the first rect in view, the push-in amount |

## D3: Shot-list review (STOP)

```bash
python3 "${SKILL_DIR}/scripts/shots.py" videos/<name> --plan
```

Fix every `ERROR` line and re-run until it exits 0. For a partial cut (a pilot, or one section re-done), add `--sections hero,weibo` (consecutive sections); `total_frames` then ends at the last one. Then show the user the printed table (id, section, type, start, length, what) with the style brief, and **stop**. Do not record, generate or render media until the user approves the shot list: a changed shot is cheap here and expensive after D4. Paid media (`ai-clip`) needs its own explicit OK with model, count and cost.

## D4: Media

Produce each media shot by its recipe in [`references/shot-types.md`](references/shot-types.md). Rules for all of them:

- Files go to `videos/<name>/media/shots/<id>.<ext>`; the sources that made them (`.tape`, Playwright `.py`, Blender `.py`, Manim `.py`, image prompts) go to `videos/<name>/capture/`, so every shot can be re-made.
- Record and render at 3840x2160 so the camera can zoom without blur.
- Pre-cut every clip with ffmpeg to start at the needed frame, at least as long as the shot, audio stripped.
- Record source, license and (for generated media) model, prompt and date in `videos/<name>/assets/manifest.json`.
- Recordings, renders and generations are long-running: run them through the project's job runner or background mode.

## D5: Compose

One component per episode, built on the editor primitives (`ShotTrack`, `Camera`, `MediaShot`, `beat`):

```tsx
import plan from "../../videos/<name>/shots.frames.json";   // or fetch(staticFile(...)) with delayRender
<AbsoluteFill style={{ background: STYLE.bg }}>
  <ShotTrack plan={plan as ShotPlan} render={(shot) => {
    switch (shot.type) {
      case "canvas": return <ExplainCanvas shot={shot} />;   // local: a world under <Camera>
      case "type": return <Kinetic shot={shot} />;           // local: per the style brief
      case "chapter": return <ChapterCard shot={shot} />;    // local: per the style brief
      case "diagram": return <Camera world={[1920, 1080]} duration={shot.durationInFrames}><Diagram shot={shot} /></Camera>;
      default: return <MediaShot shot={shot} />;             // captures, footage, clips, 3d, mechanism, still-motion
    }
  }} />
  <Subtitles ... />   {/* project's component, colors per the style brief; an OPAQUE box, since shots put text and media under it */}
  <Audio src={staticFile("podcast_audio.wav")} />
</AbsoluteFill>
```

Inside a shot, frames are shot-local: time entrances with `useRise(beat(shot, "<phrase>"))`. `beat()` throws on a phrase the shot does not declare, so a typo fails the still audit instead of hiding an element.

In practice most non-media shots are bespoke: switch on `shot.id` (one small local component per shot) rather than `shot.type`, and keep a few episode primitives (a sheet with the style's background, the signature device, a chapter card). Pass camera moves through from the shot (`moves={shot.moves}`) and set their length in `shots.json`, not as a `Camera` `ease` prop, so `shots.py` checks what renders.

Layout rules learned on the first full episode (1080p design coordinates):

- **Keep the subtitle band clear.** Labels, notes and arrows stay above y ≈ 860; the opaque subtitle box covers roughly 880-1020. A screenshot under the band gets a short fade to the background so text does not run into the box.
- **One line means one line.** Give labels a width and `whiteSpace: "nowrap"`; a label that wraps reads as a paragraph.
- **Check glyphs in the display face.** Serif CJK faces miss symbols (Songti SC has no `÷`): write `1/10`, or set the symbol in a face that has it.
- **No half-empty frame for more than 3 s.** When one side waits for a beat, put something there from the start (the label, a muted placeholder, the source tag).
- **Size the world to the content.** A world much larger than 1920x1080 shrinks everything placed in it: design at 1920x1080 and zoom in to read details, as in a close-read of three cards, rather than pulling back over a cramped wide layout. Use a large world only when its scale is the point (true-scale bars, a crowd).
- **Call back.** Re-show an earlier source in a later section with new marks on it (the same screenshot, now annotated): the viewer recognizes it at once, and it ties the argument together.

Lite's composition contract still holds, with two changes: item 3 (TransitionSeries overlap) does not apply, because shots sit at absolute frames from `shots.frames.json` and cannot drift; item 7 (chapter pill bar) is replaced by grammar rule 8.

## D6: Audit

1. `python3 "${SKILL_DIR}/scripts/shots.py" videos/<name>`: the full check, media files included; it writes `shots.frames.json`, which the component reads. Re-run it after every TTS or shot-list change.
2. **Stills per shot**, not per section: `node scripts/shot_stills.mjs videos/<name> <CompId>` renders, at half scale to `videos/<name>/stills/shot-<id>-<frame>.png`, the middle of every shot, the frame each camera move lands, and the last frame before the cut. The last frame is where a late pull-back or an element that never appears shows. To redo a few shots, pass fractions (or `-` for the default set) and ids: `... - r2,c3`. Look at every one: soft zooms, crops that cut the subject, text over busy media, elements that never appear, and the layout rules in D5 (subtitle band, wraps, missing glyphs, empty halves).
3. **Rhythm sheet**: render a quarter-scale preview in the background (`npx remotion render ... --scale=0.25 videos/<name>/preview.mp4 --public-dir videos/<name>/`, through the project's entry if it has one), then `ffmpeg -i preview.mp4 -vf "fps=0.5,scale=480:-1,tile=6x5" videos/<name>/stills/sheet_%02d.png`. One tile every 2 s, one sheet per minute. Three near-identical tiles in a row is a dead stretch: add a beat, a move or a cut.

Then hand back to lite **Step 5** (Studio gate). The Studio gate and the render confirmation are unchanged.

**Cover** (lite Step 7): build it from the style brief, with the episode's palette, display face and signature device, so the cover promises the video the viewer gets. The project's cover rules (one large subject, at most 8 characters, contrast, the 320 px check) still apply; a cover in the channel's old template over a shot-based episode promises a different video.

## Iterating

- Script changed: lite Step 1-2, then `shots.py`; it re-times every shot from the new cues and names the phrases that no longer exist. Fix those shots, re-run D6.
- One shot looks wrong: edit or re-make only that shot (its source is in `capture/`), re-run its stills.
- A section feels slow in Studio: split its longest non-live shot, or turn a diagram into a canvas move or a capture.

## Rules

1. Project rules win, except the per-section layout rules the user agreed to override in "Before starting".
2. Two gates before render: the shot-list review (D3) and lite's Studio gate. Paid media needs its own OK.
3. `shots.py` exits 0 before any still, preview or render.
4. Every shot can be re-made from `videos/<name>/capture/`; no hand-edited media without its source.
5. No real person's likeness in generated media; no private pages or accounts in captures.
