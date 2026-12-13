// video-director editor primitives. Copy into the project's shared component
// library once (e.g. src/remotion/components/director.tsx) and import from there.
// Remotion is the editor here: the shot plan (shots.frames.json from shots.py)
// places every shot on the timeline at its cue frame; each shot type renders inside.
import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";

/** x, y, width, height in world pixels. */
export type Rect = [number, number, number, number];
export type Beat = { phrase: string; frame: number };
/** `ease`: frames the move takes; set it in shots.json so shots.py can check the move lands before the cut. */
export type Move = { at: string; frame: number; to: Rect; ease?: number };
export type Shot = {
  id: string; type: string; section: string; what?: string; src?: string;
  from: number; durationInFrames: number;
  beats: Beat[]; moves: Move[];
  start?: Rect; world?: [number, number]; drift?: number;
};
export type ShotPlan = { style: string; fps: number; total_frames: number; shots: Shot[] };

/** Place every shot at its frame. Hard cuts; `render` draws one shot (frames inside are shot-local). */
export const ShotTrack: React.FC<{ plan: ShotPlan; render: (shot: Shot) => React.ReactNode }> = ({ plan, render }) => (
  <>
    {plan.shots.map((shot) => (
      <Sequence key={shot.id} from={shot.from} durationInFrames={shot.durationInFrames} name={`${shot.id} ${shot.type}`}>
        {render(shot)}
      </Sequence>
    ))}
  </>
);

/** Shot-local frame of a beat; throws so stills and renders fail loudly on a typo. */
export const beat = (shot: Shot, phrase: string): number => {
  const b = shot.beats.find((x) => x.phrase === phrase);
  if (!b) throw new Error(`Shot ${shot.id} has no beat '${phrase}'`);
  return b.frame;
};

// Pan linearly, zoom geometrically: a linear width tween makes zoom-ins feel like they brake.
const lerpRect = (a: Rect, b: Rect, t: number): Rect => {
  const geo = (p: number, q: number) => Math.exp(Math.log(p) + (Math.log(q) - Math.log(p)) * t);
  const w = geo(a[2], b[2]);
  const h = geo(a[3], b[3]);
  const cx = a[0] + a[2] / 2 + (b[0] + b[2] / 2 - a[0] - a[2] / 2) * t;
  const cy = a[1] + a[3] / 2 + (b[1] + b[3] / 2 - a[1] - a[3] / 2) * t;
  return [cx - w / 2, cy - h / 2, w, h];
};

const EASE = Easing.inOut(Easing.cubic);

/** World rect in view at `frame`: starts at `start`, then eases to each move's rect over its `ease` frames (else the default). */
export const rectAt = (frame: number, start: Rect, moves: Move[], ease = 24): Rect => {
  let cur = start;
  for (const m of moves) {
    if (frame < m.frame) break;
    const t = EASE(Math.min(1, (frame - m.frame) / (m.ease ?? ease)));
    cur = lerpRect(cur, m.to, t);
    if (t < 1) break;
  }
  return cur;
};

/**
 * A virtual camera over a world of `world` pixels (a large canvas, a 1920x1080
 * capture, an image). Shows the rect from rectAt() full frame, plus a slow
 * `drift` push-in (0.04 = 4% over the shot) so no shot is ever dead still.
 * `ease` is the default move length in frames; prefer a per-move `ease` in shots.json,
 * which shots.py checks (a prop here is invisible to it).
 */
export const Camera: React.FC<{
  world: [number, number]; start?: Rect; moves?: Move[]; drift?: number; ease?: number; duration: number; children: React.ReactNode;
}> = ({ world, start, moves = [], drift = 0.04, ease = 24, duration, children }) => {
  const frame = useCurrentFrame();
  const [x, y, w, h] = rectAt(frame, start ?? [0, 0, world[0], world[1]], moves, ease);
  const s = Math.min(1920 / w, 1080 / h) * interpolate(frame, [0, duration], [1, 1 + drift], { extrapolateRight: "clamp" });
  const tx = 960 - (x + w / 2) * s;
  const ty = 540 - (y + h / 2) * s;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div style={{ position: "absolute", width: world[0], height: world[1], transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${s})` }}>
        {children}
      </div>
    </AbsoluteFill>
  );
};

/** capture-*, footage, ai-clip, 3d, mechanism, still-motion: the media file under the camera. */
export const MediaShot: React.FC<{ shot: Shot }> = ({ shot }) => {
  if (!shot.src) throw new Error(`Shot ${shot.id} has no src`);
  const world = shot.world ?? [1920, 1080];
  const fill: React.CSSProperties = { width: world[0], height: world[1], objectFit: "cover" };
  const isVideo = /\.(mp4|mov|webm)$/i.test(shot.src);
  return (
    <Camera world={world} start={shot.start} moves={shot.moves} drift={shot.drift ?? (isVideo ? 0 : 0.06)} duration={shot.durationInFrames}>
      {isVideo ? <OffthreadVideo src={staticFile(shot.src)} muted style={fill} /> : <Img src={staticFile(shot.src)} style={fill} />}
    </Camera>
  );
};
