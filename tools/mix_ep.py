#!/usr/bin/env python3
"""Mix an episode video: .venv/bin/python tools/mix_ep.py EP -> out/raw_mix.wav + report. Needs src/<ep>/plan.json, words.json and sfx.py.
Voice first. The housemates' own sound at one steady level. Sounds on their action, music under everything, both dipping under words.
Checks: each of Steve's words 10 dB clear; no 0.6 s below -45 dB unless listed in QUIET; sounds per 10 s outside protected clips."""
import glob, importlib.util, json, subprocess, sys, wave
import numpy as np, oskit
ep = sys.argv[1] if len(sys.argv) == 2 else sys.exit(__doc__); SR = 48000; P = json.load(open(f'src/{ep}/plan.json')); W = json.load(open(f'src/{ep}/words.json')); N = int(P['dur'] * SR); M = P['marks']; F = json.load(open(f'src/{ep}/source.json'))['file']
def at(i, q, n=0): return P['vo'][i] + [w for w in W[i] if ''.join(c for c in w[2].lower() if c.isalnum()).startswith(q)][n][0]
def load(f, *pre, a='anull'):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *pre, '-i', f, '-af', a, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)
def smooth(g, n=5760):  # moving average, the fast way
    c = np.cumsum(np.concatenate([np.zeros(1), np.pad(g, (n // 2, n - n // 2 - 1), 'edge')])); return (c[n:] - c[:-n]) / n
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) if len(x) else -120
def loud(x): k = SR // 10; return max(rms(x[i:i + k]) for i in range(0, max(1, len(x) - k), k // 2))
def talk_level(x): k = SR // 5; v = sorted(rms(x[i:i + k]) for i in range(0, max(1, len(x) - k), k)); return np.mean(v[int(len(v) * .6):])
sp = importlib.util.spec_from_file_location('sfx', f'src/{ep}/sfx.py'); X = importlib.util.module_from_spec(sp); X.at, X.M, X.P = at, M, P; sp.loader.exec_module(X)
vo = np.zeros((N, 2)); spoken = np.zeros(N, bool)
for i, s in P['vo'].items():
    x = load(f'public/vo/{ep}_{i}.wav'); x = x * 10 ** (X.VO_GAIN.get(i, 0) / 20); a = int(s * SR); x = x[:N - a]; vo[a:a + len(x)] += x
    for w in W[i]: spoken[int((s + w[0]) * SR):int((s + w[1]) * SR)] = True
clip = np.zeros((N, 2)); inclip = np.zeros(N, bool)
for s in P['snd']:
    x = load(f'drop-here/{F.replace("{d}", str(s["d"]))}', '-ss', f'{s["s"]:.3f}', '-t', f'{s["n"]:.3f}')
    g = X.CLIP.get(s['name'], -19.5) - talk_level(x); x = x * 10 ** (np.clip(g, -14, 16) / 20); x = .8 * np.tanh(x / .8)
    fi, fo = [int(v * SR) for v in X.FADE.get(s['name'], (.04, .08))]; x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    a = int(s['t'] * SR); x = x[:N - a]; clip[a:a + len(x)] += x; inclip[a:a + len(x)] = True
lift = np.zeros(N)  # a quiet housemate line that has a caption comes up to the level of the others
for c in P['caps']:
    a, b = int(c['a'] * SR), int(c['b'] * SR); lift[a:b] = np.clip(-25 - rms(clip[a:b]), 0, 9)
clip *= 10 ** (smooth(lift, 4800) / 20)[:, None]; clip = .8 * np.tanh(clip / .8)
fx = np.zeros((N, 2)); placed = []
for e in X.F:
    t, name, lv = e[:3]; cap = e[3] if len(e) > 3 else None; off = e[4] if len(e) > 4 else 0
    x = load((glob.glob(f'public/sfx/{name}.*') or sys.exit(name))[0], a='silenceremove=start_periods=1:start_threshold=-45dB')[int(off * SR):]
    if cap: 
        while len(x) < cap * SR and cap > 4: x = np.concatenate([x, x])
        x = x[:int(cap * SR)].copy(); f = min(len(x) // 3, int((.18 if cap < 3 else .5) * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
        if cap > 4: x[:f] *= np.linspace(0, 1, f)[:, None]
    a = int(max(0, t) * SR); x = x[:N - a]; x = x * 10 ** ((lv - loud(x)) / 20); x = .7 * np.tanh(x / .7); fx[a:a + len(x)] += x
    if not (cap and cap > 4): placed.append(t)
T = np.arange(N) / SR; music = np.zeros((N, 2)); k = int(.12 * SR); sm = smooth
for f, a, b, lv, off in X.MUSIC:
    m = load(f'public/music/{f}.mp3')[int(off * SR):]
    while len(m) < (b - a) * SR: m = np.concatenate([m, m])
    m = m[:int((b - a) * SR)]; m = m * 10 ** ((lv - rms(m)) / 20); r = min(len(m) // 3, int(.35 * SR)); e = np.ones(len(m)); e[:r] = np.linspace(0, 1, r); e[-r:] = np.linspace(1, 0, r); i = int(a * SR); m = (m * e[:, None])[:N - i]; music[i:i + len(m)] += m
music *= sm(np.where(spoken, .45, np.where(inclip, .3, 1.0)))[:, None]
bed = music + fx + clip; H = SR // 100; need = np.ones(N // H + 1)
for i, s in P['vo'].items():
    for w in W[i]:
        a, b = int((s + w[0]) * SR), int((s + w[1]) * SR); d = rms(vo[a:b]) - rms(bed[a:b])
        if d < 12: need[a // H:b // H + 1] = np.minimum(need[a // H:b // H + 1], 10 ** ((d - 12) / 20))
need = np.convolve(np.minimum.reduce([np.roll(need, q) for q in range(-4, 5)]), np.ones(5) / 5, 'same'); bed *= np.interp(np.arange(N) / H, np.arange(len(need)), need)[:, None]
mix = vo + bed; mix *= np.clip((P['dur'] - T) / .05, 0, 1)[:, None]
w = wave.open('out/raw_mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); y = (np.clip(mix * .5, -1, 1) * 8388607).astype('<i4'); w.writeframes(y.view('u1').reshape(-1, 4)[:, :3].tobytes()); w.close()
worst = sorted((rms(vo[a:b]) - rms(bed[a:b]), i, q[2]) for i, s in P['vo'].items() for q in W[i] for a, b in [(int((s + q[0]) * SR), int((s + q[1]) * SR))])
print('voice over the rest, worst words (dB):', [(round(d, 1), i, q) for d, i, q in worst[:5]])
q = [rms(mix[i:i + SR // 20]) for i in range(0, N - SR // 20, SR // 20)]; run = 0; quiet = []
for i, v in enumerate(q + [0]):
    if v < -45: run += 1
    else:
        if run * .05 >= .6: quiet.append((round((i - run) * .05, 2), round(run * .05, 2)))
        run = 0
print('quiet stretches of 0.6 s or more:', quiet)
prot = [(M[a], M[b]) for a, b in X.PROTECT]; dens = [(t0, sum(t0 <= p < t0 + 10 for p in placed)) for t0 in range(0, int(P['dur']) - 9, 10)]
print('sounds', len(placed), 'per 10 s:', [f'{t0}:{n}' + ('*' if any(a < t0 + 10 and b > t0 for a, b in prot) else '') for t0, n in dens], '(* = protected clip inside)')
