# Shot types

One `type` per shot in `shots.json`. **Live** types carry their own motion, so `shots.py` exempts them from the 6 s dwell rule; cut their idle stretches anyway. Every media file is pre-cut so that it starts at the frame the shot needs and is at least as long as the shot: the editor plays it from 0.

Record or render every source at 3840x2160 and set `"world": [3840, 2160]` on the shot. The camera zooms into captures, and a 1080p source looks soft at 2x in a 4K render.

| type | live | source | good for |
|---|---|---|---|
| `capture-term` | yes | `vhs` tape | CLI and agent tools: the real command, the real output |
| `capture-web` | yes | Playwright | web apps, docs pages, dashboards |
| `footage` | yes | official video, own recording | product demos, events, hardware |
| `ai-clip` | yes | image-to-video model | mood, metaphor, the hook |
| `3d` | yes | Blender | hardware, molecules, spatial structure |
| `mechanism` | yes | Manim | algorithms, math, data flow over time |
| `still-motion` | no | generated image, screenshot, photo | concept illustration, a page or paper under the camera |
| `canvas` | no | React world under `Camera` | explanations that build on the previous step |
| `diagram` | no | React (episode kit) | one comparison or structure, at most 40% of runtime |
| `type` | no | React | the hook, a key number, a one-line claim |
| `chapter` | no | React | a 1-2 s card at a section start (replaces the chapter bar) |

## capture-term

Write the tape to `videos/<name>/capture/<id>.tape` so the recording can be re-made, render it with `vhs`, and cut the result with ffmpeg. Install once: `brew install vhs` (pulls ttyd; needs the user's OK).

```text
Output media/shots/b1.mp4
Set Width 3840
Set Height 2160
Set FontSize 56
Set Theme "GitHub Light"
Type "pi --help"  Sleep 300ms  Enter
Sleep 2s
```

Zoom with `moves`: `{"at": "<phrase>", "to": [x, y, w, h]}` in capture pixels, e.g. the line that matters. Hide setup with `Hide` / `Show`. Run commands against a scratch directory, never a real project or account.

## capture-web

Sharp beats moving: for most pages take device-scale-2 screenshots per step and show them as `still-motion` with `moves`. Record video only when the motion itself is the point (an animation, a streaming response).

```python
# videos/<name>/capture/<id>.py
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=2,
                        record_video_dir="media/raw", record_video_size={"width": 1920, "height": 1080})
    page = ctx.new_page(); page.goto("https://example.org")
    page.screenshot(path="media/shots/w1.png")      # 3840x2160 still
    ctx.close(); b.close()                           # the .webm is written on close
```

Convert `.webm` to H.264 mp4 with ffmpeg before use. Log in with the user's own session only when the user asks, and never record pages that show their private data.

## footage

Official material only with a license that allows reuse; record source URL and license in `assets/manifest.json` and the publish_info credits. Cut with `ffmpeg -ss <t> -t <len> -an`.

## ai-clip

Paid. Ask the user before each generation batch, naming the model, the clip count and the cost. Start from a still in the episode's style (gpt-image-1, per the project's prompt rules: no text in the image), animate it image-to-video, 5 s or less per clip. Record model, prompt, date and license in the manifest. Never depict a real person.

## 3d

Use the `blender-*` skills (`blender-core` for bpy, `blender-rendering` for output). Render EEVEE to mp4 at 3840x2160, 30 fps, the shot's length plus 1 s. Long renders go to the job runner.

## mechanism

Manim CE is installed (`~/.local/bin/manim`). `manim -qk --fps 30 scene.py Name` renders 4K; set the scene background to the style's background color so the cut is seamless. Keep Chinese labels out of Manim; overlay them in React.

## still-motion

`MediaShot` wraps the image in `Camera` with a default 6% drift. Give it `moves` for a guided read (top of the page, then the figure, then the number). For a paper or web page: crop nothing, let the camera travel.

Resolution sets the zoom limit. A source rect narrower than about 900 px fills a 1080p frame at 2x and a 4K frame at 4x, and text goes soft: keep rects at least that wide on a small screenshot (the 1152 px Weibo capture in the pilot), and take new screenshots at device scale 2. Put the image on a world larger than itself (a margin of paper around it) so a rect that runs past its edge shows background, not a hard cut-off.

## canvas

The antidote to slide flips: one large world (e.g. 5760x3240) that holds the whole explanation; earlier parts stay on it, and the camera travels to each new part. Build it as a local component wrapped in `Camera`; nodes enter with `useRise(beat(shot, ...))` as the narration reaches them. Split one canvas across several shots only to interleave another type (a capture, a number); re-use the same world so the viewer returns to a known place.

A pull-back that reveals scale (true-length bars, a crowd behind three faces) needs 40-50 frames of `ease` to read as a reveal rather than a jump; start it on a phrase early enough that it lands with 12 frames to spare (`shots.py` checks). Labels sized for the close view become unreadable in the wide one: let the wide view carry shape and one large number, and keep the small labels for the close view.

## diagram

The current kit style (`KIT`, `E`, `Row`, `Chip`, `Stat`). Allowed, capped: at most 40% of the runtime, never two in a row, and at least one beat every 6 s. Add a slow camera drift by wrapping it in `Camera` with the default `drift`.

## type

Kinetic typography for the moment that must land: at most 8 characters per screen, 120 px or more, one accent color. Reveal per word on the cue, count numbers up, or wipe a strike through the old value. The hook's first shot is usually `type`, `ai-clip` or a capture of the result.

## chapter

A 1-2 s card where a new section starts: section number and the 2-6 character label, in the style's display face. It replaces the chapter pill bar. Not every section needs one; skip it where a hard cut to a capture is stronger.
