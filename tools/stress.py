#!/usr/bin/env python3
"""tools/stress.py FILE START END : loudness and pitch every 40 ms, to see which syllable of a word is stressed (a transcript can't tell KA-ya from ka-YA)."""
import subprocess, sys, numpy as np
import oskit   # Mac and Windows
f, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
x = np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-ac','1','-ar','16000','-f','f32le','-'], capture_output=True, check=True).stdout, np.float32)
for i in range(0, len(x) - 640, 640):
    w = x[i:i+640] * np.hanning(640); r = np.correlate(w, w, 'full')[639:]; k = 50 + r[50:228].argmax(); db = 20*np.log10(np.sqrt((w**2).mean()) + 1e-6)
    print(f"{a+i/16000:.2f} {db:4.0f} dB {16000/k if r[k] > .4*r[0] else 0:4.0f} Hz {'#'*max(0,int(db+50))}")
