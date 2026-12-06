# Subtitle packing and cue output — video-podcast-maker-lite

Loaded from SKILL.md Step 2 when a subtitle breaks badly or when porting the
packing rules. The agent does not need this to run the pipeline.

## Packing contract

Subtitle cues are punctuation-anchored: one screen never ends mid-clause or
with a dangling connective like 和 / agent / 先.

- Strong sentence ends (`。！？.!?`) break from 18 visible chars up.
- Weak clause ends (`，；：` full-width plus ASCII `,;:`) break from 20 chars up.
  `、` is deliberately excluded, so parallel lists like
  `TypeScript、Python、Go` stay together. The ASCII variants make the packing
  work for zh-CN and en scripts alike.
- A cue that overflows 30 chars without punctuation is extended forward
  (<= 14 chars) to the next punctuation instead of being hard-cut mid-clause.
  Only if none is in reach does it hard-break where it is.
- Mid-token protection suppresses every break inside one ASCII token:
  identifiers (`pi-lens`), commands (`glm-5.3-flash:cloud`), dotted names
  (`models.dev`), so code tokens and version numbers are never split.

The thresholds are the constants `STRONG_MIN`, `WEAK_MIN`, `OVERFLOW` and
`LOOKAHEAD` in `tts.py` (`build_cues`), covered by the `test_build_cues_*`
tests. The channel repo's `generate_tts.py` implements the same contract; a
change to either should be mirrored in the other and in this file.

## Checking a fresh SRT

After any change to the packing code, read the new `podcast_audio.srt` for
dangling tails:

```bash
grep -nE '(和|的|先|与|及|agent)\s*$' videos/{name}/podcast_audio.srt
```

A hit is not always wrong (a cue may legitimately end on 的 before a long
noun phrase), but each one deserves a look.

## cues.json

`tts.py` writes `cues.json` next to the SRT as
`{"fps": 30, "cues": [{"text", "start", "end", "frame", "section", "section_frame"}]}`:
`start`/`end` in seconds, `frame` global, `section_frame` the offset inside the
cue's section. Cues never span two sections. Align `useEntrance(delay)` values to `section_frame` of the cue that
narrates the element, instead of hand-parsing the SRT.

## Re-runs

Re-running over an existing `timing.json` prints a per-section duration diff
(new and removed sections included). A section marked `⚠` moved by more than
0.3 s, which means the component's entrance delays
need re-aligning from the new `cues.json`.
