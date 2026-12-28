// Plays one episode video: one shot at a time from plan.shots, each drawn by an entry of SH in that episode's Scenes.tsx. Captions sit on top, outside the camera.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {useFontsReady} from './stickman/kit/theme';
type Kit = {Captions: React.FC<{t: number; x: number; y: number}>; hop: (t: number) => number; M: Record<string, number>; SHOTS: {t: number; cam: string; still?: boolean}[]; useT: () => number};
type Shot = React.FC<{t: number; a: number; b: number; q: number; u: number}>;
/** black = the mark where the picture goes black at the end. capY = where captions sit at a time (move them off a face). */
export const episode = ({Captions, hop, M, SHOTS, useT}: Kit, SH: Record<string, Shot>, dur: number, o: {black?: string; capY?: (t: number) => number; draft?: (id: string) => Shot} = {}): React.FC => () => {
  const t = useT(), ok = useFontsReady(); if (!ok) return null;
  if (o.black && t >= M[o.black]) return <AbsoluteFill style={{background: '#000'}} />;
  let i = 0; while (i < SHOTS.length - 1 && t >= SHOTS[i + 1].t - 1e-3) i++;
  const a = SHOTS[i].t, b = SHOTS[i + 1]?.t ?? dur, S = SH[SHOTS[i].cam] ?? o.draft?.(SHOTS[i].cam); if (!S) throw new Error('no drawing for shot ' + SHOTS[i].cam);
  const z = SHOTS[i].still ? 1 : 1 + hop(t) * .012;
  return <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}><AbsoluteFill style={{transform: `scale(${z})`}}><S t={t} a={a} b={b} q={t - a} u={(t - a) / (b - a)} /></AbsoluteFill><Captions t={t} x={960} y={o.capY?.(t) ?? 1040} /></AbsoluteFill>;
};
