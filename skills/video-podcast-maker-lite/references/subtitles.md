# Subtitle packing and cue output — video-podcast-maker-lite

Loaded from SKILL.md Step 2 when a subtitle breaks badly or when porting the
packing rules. The agent does not need this to run the pipeline.

## Packing contract

Subtitle cues are punctuation-anchored: one screen never ends mid-clause or
with a dangling connective like 和 / agent / 先.

- Strong sentence ends (`。！？.!?`) break from 18 visible chars up.
- Weak clause ends (`，；：` full-width plus ASCII `,:`) break from 20 chars up.
  `、` is deliberately excluded, so parallel lists like
  `TypeScript、Python、Go` stay together. The ASCII variants make the packing
  work for zh-CN and en scripts alike.
- A cue that overflows 30 chars without punctuation is extended forward
  (<= 14 chars) to the next punctuation instead of being hard-cut mid-clause.
  Only if none is in reach does a hard break fall back to a word boundary.
- Mid-token protection suppresses every break type inside ASCII identifier runs
  (`pi-lens`), flag strings, and decimal dots (`22.19`), so code tokens and
  version numbers are never split.

The same contract is implemented in the channel repo's `generate_tts.py` (SRT
packing block). A change to either implementation must be mirrored in the other
and in this file.

## Checking a fresh SRT

After any change to the packing code, read the new `podcast_audio.srt` for
dangling tails:

```bash
grep -nE '(和|的|先|与|及|agent)\s*$' videos/{name}/podcast_audio.srt
```

A hit is not always wrong (a cue may legitimately end on 的 before a long
noun phrase), but each one deserves a look.

## cues.json

`tts.py` writes `cues.json` next to the SRT: one entry per cue with the cue
text, its global frame, and `section_frame` (the frame offset inside its
section). Align `useEntrance(delay)` values to `section_frame` of the cue that
narrates the element, instead of hand-parsing the SRT.

## Re-runs

Re-running over an existing `timing.json` prints a per-section duration diff.
A section that moved by more than 0.3 s means the component's entrance delays
need re-aligning from the new `cues.json`.
