#!/usr/bin/env python3
"""Word times and mouth shapes for Steve's treated takes: .venv/bin/python tools/voice_words.py <script name> <EP> [out folder, src/EP]
Captions keep the script's own spelling; large Whisper only gives the times. -> <out>/words.json, mouth.json, len.json"""
import difflib, json, re, subprocess, sys, unicodedata
import numpy as np, oskit
if len(sys.argv) < 3: sys.exit(__doc__)
name, pre = sys.argv[1:3]; out = sys.argv[3] if len(sys.argv) > 3 else f'src/{pre}'
norm = lambda w: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()))
lines = {}
for l in open(f'scripts/{name}.txt', encoding='utf8'):
    p = [x.strip() for x in l.split('|')]
    if len(p) >= 3 and re.fullmatch(r'[a-z]\d+', p[0]): lines[p[0]] = re.sub(r'\[[^\]]*\]', '', p[1]).split()
from faster_whisper import WhisperModel
try: m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
except Exception: sys.exit('the large Whisper model is not on this computer. Ask for a yes to download it (about 3 GB), then: bash tools/setup.sh --whisper large')
# all lines in one file with gaps: one pass costs far less than 26
pcm, offs, t = [], {}, 0.0
for i in lines:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f'public/vo/{pre}_{i}.wav', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
    offs[i] = (t, len(x) / 16000, x); pcm += [x, np.zeros(8000, np.float32)]; t += len(x) / 16000 + .5
al = np.concatenate(pcm); heard = []
# only the model's word timing is needed, so each line is timed inside its own window
for i, (o, d, x) in offs.items():
    seg, _ = m.transcribe(np.concatenate([x, np.zeros(6000, np.float32)]), language='tl', beam_size=1, word_timestamps=True, condition_on_previous_text=False, initial_prompt=' '.join(lines[i]))
    hw = [(w.start, min(w.end, d), w.word.strip()) for s in seg for w in s.words]; sw = lines[i]
    got = [None] * len(sw); a, b = [norm(w) for w in sw], [norm(w[2]) for w in hw]
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and a1 - a0 == b1 - b0):
            for k in range(a1 - a0): got[a0 + k] = hw[b0 + k][:2]
        elif op == 'replace':  # different word counts: share the stretch by length
            s, e = hw[b0][0], hw[b1 - 1][1]; n = [len(w) + 1 for w in sw[a0:a1]]; c = np.cumsum([0] + n) / sum(n)
            for k in range(a1 - a0): got[a0 + k] = (s + (e - s) * c[k], s + (e - s) * c[k + 1])
    miss = sum(g is None for g in got)
    for k in range(len(got)):
        if got[k] is None:
            s = got[k - 1][1] if k else 0; n = next((g[0] for g in got[k + 1:] if g), d); got[k] = (s, max(s + .08, min(n, s + .4)))
    heard.append((i, [[round(float(g[0]), 2), round(float(g[1]), 2), w] for g, w in zip(got, sw)], d))
    print(i, 'guessed' if miss else 'ok', miss, ' '.join(w[2] for w in hw), flush=True)
json.dump({i: w for i, w, _ in heard}, open(f'{out}/words.json', 'w'), ensure_ascii=False)
json.dump({i: round(d, 3) for i, _, d in heard}, open(f'{out}/len.json', 'w'))
mo = {}
for i, (o, d, x) in offs.items():
    h = 16000 // 30; e = np.array([np.sqrt((x[k:k + h] ** 2).mean()) for k in range(0, len(x), h)]); mo[i] = [round(float(v), 2) for v in np.clip(e / np.percentile(e, 95), 0, 1)]
json.dump(mo, open(f'{out}/mouth.json', 'w'))
