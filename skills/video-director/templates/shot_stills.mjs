// Render audit stills per shot (video-director episodes), from shots.frames.json.
// Copy into the project's scripts/ once; it resolves the repo root as scripts/..
// and needs a trimmed entry src/remotion/*-entry.tsx that registers <CompId>.
//
// Usage: node scripts/shot_stills.mjs <video_dir> <CompId> [ats|-] [ids]
//   ats  comma list of fractions of each shot's length; "-" or omitted means the
//        default set: the middle, the frame each camera move lands, and the last
//        frame before the cut (where a late pull-back or a missing element shows)
//   ids  comma list of shot ids to render (default: all)
// Stills go to <video_dir>/stills/shot-<id>-<frame>.png. Prints STILLS_DONE.
// Same bundling as section_stills.mjs: the trimmed entry registering <CompId>,
// publicDir set on bundle() so staticFile() resolves inside <video_dir>.
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const [videoArg, compId, atsArg, idsArg] = process.argv.slice(2);
if (!videoArg || !compId) {
  console.error("usage: node scripts/shot_stills.mjs <video_dir> <CompId> [ats|-] [ids]");
  process.exit(2);
}
const PUBLIC = path.resolve(ROOT, videoArg);
const OUT = path.join(PUBLIC, "stills");
const ats = atsArg && atsArg !== "-" ? atsArg.split(",").map(Number) : null;
const DEFAULT_EASE = 24; // same default as Camera in director.tsx and shots.py

// Shot-local frames to audit for one shot.
const framesFor = (s) => {
  const last = s.durationInFrames - 1;
  const local = ats
    ? ats.map((a) => Math.floor(s.durationInFrames * a))
    : [Math.floor(s.durationInFrames / 2), ...(s.moves ?? []).map((m) => m.frame + (m.ease ?? DEFAULT_EASE)), last];
  return [...new Set(local.map((f) => Math.min(Math.max(f, 0), last)))].sort((a, b) => a - b);
};
const ids = idsArg ? new Set(idsArg.split(",")) : null;

const srcDir = path.join(ROOT, "src/remotion");
const entry = fs.readdirSync(srcDir)
  .filter((f) => f.endsWith("-entry.tsx"))
  .map((f) => path.join(srcDir, f))
  .find((f) => fs.readFileSync(f, "utf8").includes(`id="${compId}"`));
if (!entry) {
  console.error(`no src/remotion/*-entry.tsx registers id="${compId}"`);
  process.exit(1);
}

const plan = JSON.parse(fs.readFileSync(path.join(PUBLIC, "shots.frames.json"), "utf8"));
fs.mkdirSync(OUT, { recursive: true });
const serveUrl = await bundle({ entryPoint: entry, publicDir: PUBLIC, onProgress: () => {} });
const composition = await selectComposition({ serveUrl, id: compId, inputProps: {}, timeoutInMilliseconds: 300000 });

for (const s of plan.shots) {
  if (ids && !ids.has(s.id)) continue;
  for (const local of framesFor(s)) {
    const frame = s.from + local;
    const output = path.join(OUT, `shot-${s.id}-${frame}.png`);
    await renderStill({ composition, serveUrl, frame, output, inputProps: {}, publicDir: PUBLIC, scale: 0.5, timeoutInMilliseconds: 300000 });
    console.log(`STILL ${s.id} ${frame} ${path.relative(ROOT, output)}`);
  }
}
console.log("STILLS_DONE");
