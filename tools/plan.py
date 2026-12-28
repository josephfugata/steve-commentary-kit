#!/usr/bin/env python3
"""Timeline: python3 tools/plan.py EP -> src/EP/plan.json (every time in the video) and frames.json (which episode frames to cut).
Reads src/EP/timeline.py (the order of the video) and len.json + words.json (the voice). Run it again after every new take."""
import json, re, sys
import oskit   # Mac and Windows
E = f'src/{sys.argv[1]}' if len(sys.argv) == 2 else sys.exit(__doc__)
L = json.load(open(f'{E}/len.json')); W = json.load(open(f'{E}/words.json'))
t = 0.0; segs, snd, caps, vo, marks, shots = [], [], [], {}, {}, []; fr = lambda x: round(x * 30) / 30
nz = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def word(i, q):
    q, n = q if isinstance(q, tuple) else (q, 0); hit = [w for w in W[i] if nz(w[2]).startswith(q)]
    if n >= len(hit): sys.exit(f'timeline: line {i} has {len(hit)} word(s) starting with "{q}", but the shot asks for number {n} (counted from 0)')
    return hit[n][0]
def add(a, sh, vid=None):
    for s, i in sh:
        x = a if s is None else fr(a + s) if isinstance(s, (int, float)) else fr(a + word(vid, s) - .05)
        shots.append(dict(t=round(x, 3), cam=i.rstrip('!'), **({'still': True} if i[-1] == '!' else {})))
def under(n, foot):
    if foot: segs.append(dict(a=round(t, 4), b=round(t + n, 4), d=foot[0], s=foot[1], r=foot[2]))
def C(name, d, s, e, who, sh):
    global t
    n = fr(e - s); marks[name] = round(t, 3)
    for a, b, w, x in who: caps.append(dict(a=round(t + a - s, 2), b=round(t + b - s, 2), who=w, s=x))
    snd.append(dict(t=round(t, 4), d=d, s=s, n=n, name=name)); segs.append(dict(a=round(t, 4), b=round(t + n, 4), d=d, s=s, r=1)); add(t, sh); t += n; marks[name + '_e'] = round(t, 3)
def V(i, *sh, foot=None):
    global t
    if i not in L: sys.exit(f'timeline: no recording of line {i} in {E}/len.json')
    vo[i] = fr(t); n = fr(L[i] + .08); add(vo[i], sh, i); under(n, foot); t += n
def G(name, n, *sh, foot=None):
    global t
    marks[name] = round(t, 3); add(t, sh); under(fr(n), foot); t += fr(n); marks[name + '_e'] = round(t, 3)
X = dict(C=C, V=V, G=G); exec(compile(open(f'{E}/timeline.py').read(), f'{E}/timeline.py', 'exec'), X)
if left := [i for i in L if i not in vo]: print('WARNING, recorded but not in the video:', *left)
if any(b['t'] <= a['t'] for a, b in zip(shots, shots[1:])): print('WARNING, shots out of order or at the same moment:', [(a['cam'], b['cam']) for a, b in zip(shots, shots[1:]) if b['t'] <= a['t']])
json.dump(dict(fps=30, dur=round(t, 3), vo=vo, len=L, marks=marks, segs=segs, snd=snd, caps=caps, shots=shots), open(f'{E}/plan.json', 'w'), ensure_ascii=False, indent=0)
need = {int(d): set(n) for d, n in X.get('EXTRA', {}).items()}
for s in segs:
    for k in range(int(round((s['b'] - s['a']) * 30)) + 1): need.setdefault(s['d'], set()).add(round((s['s'] + k / 30 * s['r']) * 30))
json.dump({d: sorted(n) for d, n in need.items()}, open(f'{E}/frames.json', 'w'))
x = sorted((round(b['t'] - a['t'], 2), a['cam']) for a, b in zip(shots, shots[1:]) if not a.get('still')); c = sum(s['n'] for s in snd)
print(f'{t:.1f} s = {int(t // 60)}:{t % 60:04.1f}; clips {c:.0f} s = {c / t:.0%}; {len(shots)} shots; longest moving', x[-6:], 'shortest', x[:4])
