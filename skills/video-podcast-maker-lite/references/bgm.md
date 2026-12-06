# Background music — video-podcast-maker-lite

Loaded from SKILL.md Step 6 only when the user asked for BGM. The default is no
BGM.

## Source

One random track from Pixabay Music. Pixabay License: royalty-free, commercial
use OK, no attribution required. Still log the title and author in the
publish_info asset-sources section.

## Fetch with a browser session (verified 2026-08-25)

Pixabay's search and list pages are client-rendered and Cloudflare-gated for
non-browser clients, but a single-track page opened in a real browser embeds
the full-track download URL in its JSON-LD, and that `cdn.pixabay.com` URL then
downloads with plain curl.

1. With the session's browser (Playwright MCP), open a search page:
   `https://pixabay.com/music/search/cinematic/` (or `relaxing` / `ambient` for
   a calmer bed).
2. Collect result links matching `/music/<slug>-<id>/`. Exclude
   `/music/search/` and locale-prefixed ones like `/de/music/...`. Pick one at
   random and open it.
3. Read the track's JSON-LD (`script[type="application/ld+json"]`, the
   `AudioObject`): `contentUrl` (full track MP3), `name`, `creator.name`,
   `duration`. Prefer about 1.5 to 8 min; if out of range, open another link. If
   the JSON-LD has no `contentUrl` (layout changed), stop retrying and ask the
   user to pick a track and provide the download URL.
4. Download with a browser UA and the Pixabay referer:

   ```bash
   curl -sL -A "<browser UA>" -H "Referer: https://pixabay.com/" "<contentUrl>" -o videos/{name}/bgm.mp3
   ```

## Fetch without a browser (verified 2026-09-10)

Route pages through r.jina.ai.

- Search page: `curl -sL "https://r.jina.ai/https://pixabay.com/music/search/cinematic/"`.
  The default markdown output already contains the `/music/<slug>-<id>/` result
  links; pick one at random.
- Track page: add `-H "X-Return-Format: html"`. The default markdown strips the
  JSON-LD `<script>` block; the full HTML (about 250 KB) carries the
  `AudioObject`. Extract with `grep -o '"contentUrl"[^,]*'`, then download as in
  step 4 above. If there is no `contentUrl`, stop and ask the user for a URL.

## Mix

The `loudnorm` stage is required: without it the mix lands near -32 dB mean,
about 10 dB too quiet.

```bash
ffmpeg -y -i videos/{name}/output.mp4 -i videos/{name}/bgm.mp3 \
  -filter_complex "[1:a]volume=0.08[bg];[0:a][bg]amix=inputs=2:duration=first[a];[a]loudnorm=I=-16:TP=-1.5:LRA=11[out]" \
  -map 0:v -map "[out]" -c:v copy -shortest videos/{name}/final_video.mp4
```

## Loudness check

```bash
ffmpeg -i videos/{name}/final_video.mp4 -af volumedetect -f null -
```

Expect mean volume about -19 to -22 dB and max about -1.5 dB.
