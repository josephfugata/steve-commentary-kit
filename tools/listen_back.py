#!/usr/bin/env python3
"""Hear the mix the way a viewer does: .venv/bin/python tools/listen_back.py EP [sound file, out/mix.wav] -> out/EP_heard.txt
Transcribes 25 seconds at a time (a long run can silently skip a stretch) and lists every line of Steve and the housemates whose words were not heard. Needs the large speech model."""
import difflib, json, re, subprocess, sys, unicodedata
import numpy as np, oskit
if len(sys.argv) < 2: sys.exit(__doc__)
ep = sys.argv[1]; f = sys.argv[2] if len(sys.argv) > 2 else 'out/mix.wav'; P = json.load(open(f'src/{ep}/plan.json')); W = json.load(open(f'src/{ep}/words.json'))
if subprocess.run([oskit.BASH, 'tools/preflight.sh', 'listen back', '--wait', '9']).returncode: sys.exit(1)
from faster_whisper import WhisperModel
try: m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
except Exception: sys.exit('the large speech model is not here: bash tools/setup.sh --whisper large (about 3 GB, ask first)')
x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
heard, out = [], open(f'out/{ep}_heard.txt', 'w')
for a in range(0, int(len(x) / 16000) + 1, 25):   # parts overlap by 2 s, so no word is cut in half
    seg, _ = m.transcribe(x[a * 16000:(a + 27) * 16000], language='tl', beam_size=1, condition_on_previous_text=False)
    for s in seg: l = f'[{int(a + s.start) // 60}:{(a + s.start) % 60:04.1f}] {s.text.strip()}'; print(l, flush=True); out.write(l + '\n'); heard.append((a + s.start, a + s.end, s.text))
nz = lambda s: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()))
lines = [(P['vo'][i], P['vo'][i] + P['len'][i], i, ' '.join(w[2] for w in W[i])) for i in P['vo']] + [(c['a'], c['b'], c['who'] or 'clip', c['s']) for c in P['caps'] if c['s'].strip()]
lines = [l for l in lines if l[1] <= len(x) / 16000 + .5]   # a shorter test file: only the lines it holds
print('\nCHECK BY EAR, the words were not clearly heard:')
for a, b, i, s in sorted(lines):
    got = nz(' '.join(t for x0, x1, t in heard if x1 > a - 1.5 and x0 < b + 1.5)); w = nz(s).split(); hit = sum(any(difflib.SequenceMatcher(None, q, g).ratio() > .7 for g in got.split()) for q in w)
    if hit < .6 * len(w): print(f'  {int(a) // 60}:{a % 60:04.1f} {i}: "{s}" ({hit} of {len(w)} words)')
