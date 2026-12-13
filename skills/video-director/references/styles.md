# Style brief

Design the look for each episode from its topic. Do not pick from a menu and do not copy the previous episode: with no constraint, every episode drifts back to the same safe look, which is how the channel ended up with one slide style for 100+ videos.

Write the brief as the `style` object at the top of `shots.json`:

```json
"style": {
  "name": "newsroom-pullquote",
  "why": "a public figure's post read closely: the source text is the evidence",
  "palette": { "bg": "#faf8f4", "ink": "#1a1a1a", "accent": "#c8102e", "muted": "#8a8378" },
  "type": { "display": "Songti SC 900", "body": "PingFang SC", "mono": "SF Mono" },
  "motion": "hard cuts; the camera reads the screenshot line by line; 18-frame eases, no bounce",
  "signature": "a red marker sweep under the line being quoted",
  "differs_from_last": "last episode: dark serif, circular diagrams; this one: light, source-text close reading"
}
```

| field | the question it answers |
|---|---|
| `why` | what about this topic the look expresses; one line |
| `palette` | background, ink, one accent, one muted; every screen uses only these |
| `type` | the display face that carries titles and numbers, the body face, the mono face |
| `motion` | cut style, camera behavior, ease length: the rhythm of the episode |
| `signature` | one visual device that recurs and is recognizable (a marker sweep, a stamp, a paper fold, a scan line) |
| `differs_from_last` | the previous episode's look in one clause, and what changes |

## Constraints

- **Differ from the previous episode on at least two of**: background lightness, display face, motion character, dominant shot type. Read the previous `videos/*/shots.json` `style`; an episode made before video-director counts as "white background, PingFang, entrances, diagram".
- **Hold one look inside the episode.** Every shot, chapter card and the subtitle box use the brief's palette and faces.
- **Project rules still bind.** Where the project fixes a background color or subtitle size, the brief follows it unless the user agreed otherwise for this episode.
- **Fonts must exist on this machine** (Chrome renders with system fonts): PingFang SC, Songti SC, Kaiti SC, Heiti SC, Hiragino Sans GB, SF Mono, Menlo. Anything else needs an install with the user's OK.

## Examples, not a menu

Starting points that worked as directions; mix, bend or ignore them.

| example | look | fits |
|---|---|---|
| terminal-native | dark terminal, mono, snap zooms onto the line that matters | CLI and agent tutorials |
| paper-sketch | warm paper, Kaiti labels, wobbly ink (`feTurbulence` + `feDisplacementMap`), slow travel over one sketch | concepts, opinion, history |
| editorial | off-white, heavy Songti headlines, one red accent, hard cuts, text wipes | news, commentary, quotes |
| blueprint | light grid, mono labels, connectors drawn on with `@remotion/paths` `evolvePath` | architecture, model internals |
| documentary | full-bleed media, lower-third labels, slow push-ins | hardware, science, stories |
