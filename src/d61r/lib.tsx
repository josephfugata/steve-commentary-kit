// The kit: footage, Steve with planted feet and named gestures, stamps, captions. Sets and props: Kit.tsx.
// Timing comes from plan.json (made by tools/plan.py): at(line, word) and M.<mark>. Side m = mirrored scene (Steve left).
import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {type Joints, plant, POSE0, type Pose, reach, solve, standY, track} from '../stickman/kit/rig';
import {FACE, type Face, type Hand, Stick} from '../stickman/kit/Stick';
import {blinkAt, C, clamp01, EASE, HAND, MARKER, mix} from '../stickman/kit/theme';
import {Sticker} from '../Sticker';
import plan from './plan.json';
import words from './words.json';
import mouth from './mouth.json';
import source from './source.json';
export {C, clamp01, EASE, FACE, HAND, MARKER, mix};
export const YELLOW = '#ffcf3d';
export const FPS = 30, G = 905;
type Wd = [number, number, string];
const W = words as unknown as Record<string, Wd[]>, VO = plan.vo as Record<string, number>, LEN = plan.len as Record<string, number>;
export const M = plan.marks as Record<string, number>;
const nz = (s: string) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
export const at = (id: string, w: string, n = 0) => {
  const h = W[id].filter((x) => nz(x[2]).startsWith(w))[n];
  if (!h) throw new Error(`no word ${w} #${n} in ${id}`);
  return VO[id] + h[0];
};
export const v0 = (id: string) => VO[id], v1 = (id: string) => VO[id] + LEN[id];
export const u01 = (t: number, a: number, b: number, e: (x: number) => number = EASE.inOut) => e(clamp01((t - a) / Math.max(1e-3, b - a)));
export const pop = (t: number, a: number) => (t < a ? 0 : EASE.out(clamp01((t - a) / 0.22)));
export const win = (t: number, a: number, b: number, k = 0.2) => u01(t, a, a + k, EASE.out) * (1 - u01(t, b - k, b, EASE.in));

// ---------------------------------------------------------------- footage
type Seg = {a: number; b: number; d: number; s: number; r: number};
const SEGS = plan.segs as Seg[];
export const foot = (t: number) => {
  if (!SEGS.length) return {d: 0, n: 0};
  const g = SEGS.find((x) => t >= x.a - 1e-4 && t < x.b - 1e-4) ?? SEGS[t < SEGS[0].a ? 0 : SEGS.length - 1];
  return {d: g.d, n: Math.round((g.s + Math.min(Math.max(0, t - g.a), g.b - g.a - 1 / 30) * g.r) * 30)};
};
export const src = (d: number, n: number, k: 'f' | 'b' = 'f') => staticFile(`frames/${source.file.replace('{d}', String(d)).replace(/\.\w+$/, '')}/${k}${String(n).padStart(6, '0')}.jpg`);
export type Shot = {t: number; cam: string; still?: boolean};
export const SHOTS = plan.shots as Shot[];
export type Box = {x: number; y: number; w: number; rot?: number};
export const BOXES: Record<string, Box> = {W: {x: 50, y: 56, w: 1560}, T: {x: 50, y: 140, w: 1180}, S: {x: 50, y: 330, w: 1130}};
export const Panel: React.FC<{b: Box; d: number; n: number; view?: [number, number, number]; filter?: string; children?: React.ReactNode}> = ({b, d, n, view = [1, 0.5, 0.5], filter, children}) => {
  const h = (b.w * 9) / 16, [z, cx, cy] = view;
  const ox = Math.min(b.w * (z - 1), Math.max(0, cx * b.w * z - b.w / 2)), oy = Math.min(h * (z - 1), Math.max(0, cy * h * z - h / 2));
  return (
    <div style={{position: 'absolute', left: b.x, top: b.y, width: b.w, height: h, overflow: 'hidden', borderRadius: 22, transform: `rotate(${b.rot ?? 0}deg)`, boxShadow: '0 18px 60px rgba(0,0,0,.6), 0 0 0 7px #FCFBF8'}}>
      <Img src={src(d, n)} style={{position: 'absolute', width: b.w * z, height: h * z, left: -ox, top: -oy, filter}} />
      {children}
    </div>
  );
};
export const Blur: React.FC<{d: number; n: number}> = ({d, n}) => <Img src={src(d, n, 'b')} style={{position: 'absolute', width: 2080, height: 1170, left: -80, top: -45}} />;
export const Svg: React.FC<{children: React.ReactNode}> = ({children}) => <svg width={1920} height={1080} style={{position: 'absolute', overflow: 'visible'}}>{children}</svg>;

// ---------------------------------------------------------------- Steve
type Up = Partial<Pick<Pose, 'lean' | 'tilt' | 'bow' | 'aS' | 'aE' | 'bS' | 'bE'>> & {dip?: number};
export const GE: Record<string, Up> = {
  idle: {aS: 8, aE: 14, bS: -8, bE: 14}, hip: {aS: 14, aE: 62, bS: -16, bE: 84}, point: {lean: 6, aS: 96, aE: 4, bS: -30, bE: 60}, up: {lean: -3, aS: 150, aE: 8, bS: -16, bE: 80},
  shrug: {lean: -4, aS: 62, aE: 62, bS: -58, bE: -58, tilt: -8}, grab: {lean: -8, aS: 120, aE: 100, bS: -120, bE: -100}, think: {lean: 4, tilt: 6, aS: 24, aE: 122, bS: 30, bE: 66},
  both: {lean: 10, aS: 84, aE: 10, bS: 72, bE: 14}, wide: {lean: -4, aS: 100, aE: 20, bS: -100, bE: -20}, fly: {lean: -12, aS: 160, aE: 12, bS: -160, bE: -12}, low: {lean: 14, tilt: 10, aS: 10, aE: 8, bS: 2, bE: 8},
  crouch: {lean: 24, tilt: -14, dip: 130, aS: 66, aE: 40, bS: 40, bE: 60}, hold: {lean: 0, aS: 48, aE: 70, bS: 40, bE: 76}, cross: {aS: 30, aE: 92, bS: 26, bE: 98}, hush: {lean: 12, aS: 58, aE: 104, bS: -30, bE: 80},
};
/** [time, x, gesture or own angles, ease] */
export type SK = [number, number, string | Up, ((x: number) => number)?];
const up = (g: string | Up): Up => (typeof g === 'string' ? GE[g] : g);
const CAPS = Object.keys(VO).flatMap((id) => W[id].filter((w) => /[A-Z]{3,}/.test(w[2].replace(/[^A-Za-z]/g, '')) ).map((w) => VO[id] + w[0]));
export const hop = (t: number) => CAPS.reduce((a, c) => Math.max(a, t >= c && t < c + 0.32 ? Math.sin((Math.PI * (t - c)) / 0.32) : 0), 0);
export const steveAt = (t: number, ks: SK[], s: number, f: 1 | -1, ground = G, sit = false): Pose => {
  const p = track(t * FPS, ks.map(([k, x, g, e]) => { const {dip = 0, ...u} = up(g); return {t: k * FPS, p: {...POSE0, ...GE.idle, ...u, x, y: dip}, e}; }));
  const w = Math.sin(t * 1.7) * 1.6 * s, dx = (p0: number) => p0;
  if (sit) return {...p, x: p.x, y: ground + p.y, aH: 84 + Math.sin(t * 3) * 3, aK: 76 + Math.sin(t * 3) * 14, bH: 78, bK: 74 - Math.sin(t * 3) * 14, lean: p.lean + w * 0.6};
  const p2 = track(t * FPS + 1, ks.map(([k, x, g, e]) => ({t: k * FPS, p: {...POSE0, x, y: 0}, e}))), v = Math.abs(p2.x - p.x) * FPS, run = clamp01((v - 60) / 200), ph = p.x / (26 * s), sp = 17 * s;
  const j = hop(t) * 26 * s, gy = ground - j;
  const q = {...p, x: dx(p.x) + w, y: standY(ground, s, sp) + p.y - j, lean: p.lean + (hop(t) * -4)};
  const a: [number, number] = [p.x - sp + run * 22 * s * Math.sin(ph), gy - run * 26 * s * Math.max(0, Math.cos(ph))], b: [number, number] = [p.x + sp - run * 22 * s * Math.sin(ph), gy - run * 26 * s * Math.max(0, -Math.cos(ph))];
  const pl = plant(q, f === 1 ? a : b, f === 1 ? b : a, f, s);
  return p.y > 30 ? pl : {...pl, aF: pl.aF, bF: pl.bF};
};
const talk = (t: number, f: Face): Face => {
  for (const id of Object.keys(VO)) {
    const s = t - VO[id];
    if (s >= 0 && s < LEN[id]) { const e = (mouth as Record<string, number[]>)[id][Math.floor(s * 30)] ?? 0; return e > 0.42 ? {...f, mouth: 'open'} : e > 0.13 ? {...f, mouth: 'o'} : f; }
  }
  return f;
};
export type SF = [number, Face, number?];
export const faceAt = (t: number, fs: SF[]): [Face, number] => { let r = fs[0]; for (const f of fs) if (t >= f[0]) r = f; return [r[1], r[2] ?? 0.5]; };
type SP = {t: number; k: SK[]; f?: 1 | -1; s?: number; faces: SF[]; hands?: [Hand, Hand]; id: string; ground?: number; sit?: boolean; cover?: number; mute?: boolean; front?: (j: Joints) => React.ReactNode; behind?: (j: Joints) => React.ReactNode; mod?: (p: Pose) => Pose; hand?: {which: 'a' | 'b'; to: [number, number]; k: number}[]};
export const Steve: React.FC<SP> = ({t, k, f = -1, s = 1.8, faces, hands = ['open', 'open'], id, ground, sit, cover = 0, mute, front, behind, mod, hand}) => {
  let p = steveAt(t, k, s, f, ground, sit); if (mod) p = mod(p);
  if (cover > 0) { const j = solve(p, f, s), a = reach(p, 'a', [j.head[0] + f * 10 * s, j.head[1] + 13 * s], f, s), b = reach(p, 'b', [j.head[0] + f * 2 * s, j.head[1] + 15 * s], f, s); p = {...p, aS: mix(p.aS, a.aS, cover), aE: mix(p.aE, a.aE, cover), bS: mix(p.bS, b.bS, cover), bE: mix(p.bE, b.bE, cover)}; }
  for (const h of hand ?? []) { const r = reach(p, h.which, h.to, f, s); p = h.which === 'a' ? {...p, aS: mix(p.aS, r.aS, h.k), aE: mix(p.aE, r.aE, h.k)} : {...p, bS: mix(p.bS, r.bS, h.k), bE: mix(p.bE, r.bE, h.k)}; }
  const [face, look] = faceAt(t, faces);
  return <Sticker id={id} edge={8}><Stick pose={p} f={f} s={s} face={mute ? face : talk(t, face)} look={look} blink={blinkAt(t * FPS, 3, 110)} hands={hands} front={front} behind={behind} /></Sticker>;
};

// ---------------------------------------------------------------- marks and props
export const Txt: React.FC<{x: number; y: number; size: number; font?: string; color?: string; children: React.ReactNode; rot?: number}> = ({x, y, size, font = MARKER, color = C.ink, children, rot = 0}) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={font} fontSize={size} fill={color} transform={rot ? `rotate(${rot} ${x} ${y})` : undefined}>{children}</text>
);
export const Card: React.FC<{t: number; a: number; out?: number; x: number; y: number; w: number; h: number; rot?: number; fill?: string; children: React.ReactNode}> = ({t, a, out = 1e9, x, y, w, h, rot = 0, fill = C.paper, children}) => {
  const k = pop(t, a) * (1 - u01(t, out, out + 0.15));
  return k <= 0 ? null : <g transform={`translate(${x} ${y}) rotate(${rot + (1 - k) * 14}) scale(${0.4 + 0.6 * k})`} opacity={Math.min(1, k * 2)} style={{filter: 'drop-shadow(0 8px 10px rgba(0,0,0,.4))'}}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={14} fill={fill} stroke={C.ink} strokeWidth={8} />{children}</g>;
};
export const Stamp: React.FC<{t: number; a: number; out?: number; x: number; y: number; word: string; size?: number; rot?: number; color?: string}> = ({t, a, out = 1e9, x, y, word, size = 110, rot = -7, color = C.red}) => {
  if (t < a - 0.1 || t > out) return null;
  const k = clamp01((t - a + 0.1) / 0.13), w = word.length * size * 0.66 + 70, h = size * 1.45;
  return <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${mix(2.6, 1, EASE.in(k))})`} opacity={k}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={16} fill="#FCFBF8" stroke={color} strokeWidth={13} /><Txt x={0} y={size * 0.35} size={size} color={color}>{word}</Txt></g>;
};
const I = {stroke: C.ink, strokeWidth: 9, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
// ---------------------------------------------------------------- captions: outside the camera, never on a face
const CH = Object.keys(VO).flatMap((id) => {
  const o: {a: number; b: number; s: string}[] = [], parts: Wd[][] = [[]];
  W[id].forEach((w, i) => { const c = parts[parts.length - 1]; c.push(w); if (i < W[id].length - 1 && (/[.?!,]"?$/.test(w[2]))) parts.push([]); });
  for (let i = 0; i + 1 < parts.length; i++) if (parts[i].length + parts[i + 1].length <= 4 && !/[.?!]$/.test(parts[i][parts[i].length - 1][2])) { parts[i].push(...parts[i + 1]); parts.splice(i + 1, 1); i--; }
  for (const p of parts) { const n = Math.ceil(p.length / 5), k = Math.ceil(p.length / n); for (let i = 0; i < p.length; i += k) { const c = p.slice(i, i + k); o.push({a: VO[id] + c[0][0], b: VO[id] + c[c.length - 1][1], s: c.map((w) => w[2]).join(' ')}); } }
  return o.map((c, i) => ({...c, b: i + 1 < o.length ? Math.min(o[i + 1].a - 0.03, c.b + 0.5) : c.b + 0.35}));
});
const CL = plan.caps as {a: number; b: number; who: string; s: string}[];
export const Captions: React.FC<{t: number; x: number; y: number}> = ({t, x, y}) => {
  const st = {textAnchor: 'middle' as const, fontFamily: HAND, stroke: '#141414', strokeWidth: 13, paintOrder: 'stroke', strokeLinejoin: 'round' as const};
  const c = CH.find((k) => t >= k.a - 0.03 && t < k.b), q = CL.find((k) => t >= k.a && t < k.b);
  return <Svg>{c && <text x={x} y={y} fontSize={58} fill="#fff" {...st}>{c.s}</text>}{!c && q && <text x={x} y={y} fontSize={54} fill="#ffe27a" {...st}>{q.who && <tspan fill="#fff">{q.who}: </tspan>}{q.s}</text>}</Svg>;
};
export const useT = () => useCurrentFrame() / FPS;
