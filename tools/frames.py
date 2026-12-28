#!/usr/bin/env python3
"""Cut only the episode frames a video uses: python3 tools/frames.py EP. Reads src/EP/frames.json and source.json.
-> public/frames/<episode file name>/f000123.jpg (1600x900) and b000123.jpg (small and blurred, for backgrounds). Skips what is there."""
import json, os, subprocess, sys, time
import oskit   # Mac and Windows
E = f'src/{sys.argv[1]}' if len(sys.argv) == 2 else sys.exit(__doc__)
need = json.load(open(f'{E}/frames.json')); J = json.load(open(f'{E}/source.json')); F = J['file']; T = time.time()
for d, fs in need.items():
    f = F.replace('{d}', d); o = f'public/frames/{os.path.splitext(f)[0]}'; os.makedirs(o, exist_ok=True)
    miss = [n for n in fs if not (os.path.exists(f'{o}/f{n:06d}.jpg') and os.path.exists(f'{o}/b{n:06d}.jpg'))]; runs = []
    if miss and not os.path.exists(f'drop-here/{f}'): sys.exit(f'MISSING episode: drop-here/{f} (python3 tools/get_episode.py --day {d})')
    for n in miss:
        if runs and n - runs[-1][1] <= 15: runs[-1][1] = n
        else: runs.append([n, n])
    for a, b in runs:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{a / 30:.4f}', '-i', f'drop-here/{f}', '-filter_complex', '[0:v]fps=30,split[a][b];[a]scale=1600:900:flags=lanczos,setsar=1[f];[b]scale=480:270,gblur=sigma=11,eq=brightness=-0.2:saturation=1.2[g]', '-map', '[f]', '-frames:v', str(b - a + 1), '-start_number', str(a), '-q:v', '3', f'{o}/f%06d.jpg', '-map', '[g]', '-frames:v', str(b - a + 1), '-start_number', str(a), '-q:v', '4', f'{o}/b%06d.jpg'], check=True)
    print(f, len(fs), 'frames,', len(miss), 'new,', len(runs), 'runs', f'{time.time() - T:.0f}s', flush=True)
for name, (d, sec) in J.get('stills', {}).items():   # single full-size pictures, such as the thumbnail's photo
    if not os.path.exists(f'public/frames/{name}'): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(sec), '-i', 'drop-here/' + F.replace('{d}', str(d)), '-frames:v', '1', '-q:v', '1', f'public/frames/{name}'], check=True)
