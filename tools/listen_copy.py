#!/usr/bin/env python3
"""Join a script's recorded lines into one listening copy, with one voice treatment: trim, pauses capped, speed, -16 LUFS.
The line's pace tag sets both: FAST 1.2x and short pauses, SLOW and STILL at the natural speed with their pauses kept. No tag = 1.15x.
  python3 tools/listen_copy.py NAME PREFIX     -> public/vo/PREFIX_<id>.wav and out/PREFIX_voice.mp3 (0.7 s between lines, 1.4 s between scenes)"""
import re, subprocess, sys, wave
import oskit   # Mac and Windows
from pathlib import Path
R = Path(__file__).resolve().parent.parent; name, pre = sys.argv[1:3]
AF = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,silenceremove=stop_periods=-1:stop_duration=0.28:stop_threshold=-42dB:stop_silence=0.28,atempo=1.15,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000'
PACE = dict(FAST=(1.2, .18), MID=(1.1, .35), SLOW=(1.0, .8), STILL=(1.0, .8))
def take(i):   # a recording may be any audio format
    f = sorted(x for x in (R/"vo/raw").glob(f"{pre}_{i}.*") if x.suffix.lower() in (".mp3", ".wav", ".m4a", ".aac", ".flac"))
    return f[0] if f else sys.exit(f"MISSING recording: vo/raw/{pre}_{i}.(mp3, wav or m4a)")
def treat(l):
    m = re.search(r"\{[^}]*\b(FAST|MID|SLOW|STILL)\b", l)
    if not m: return AF
    v, p = PACE[m[1]]; return AF.replace("atempo=1.15", f"atempo={v}").replace("stop_duration=0.28", f"stop_duration={p}").replace("stop_silence=0.28", f"stop_silence={p}")
o = None; t = 0; (R/"public/vo").mkdir(parents=True, exist_ok=True); tmp = R/f"out/{pre}_voice.wav"; scene = False
for l in (R/f"scripts/{name}.txt").read_text().splitlines():
    if l.startswith("=="): scene = True; continue
    if l.startswith("#") or " | " not in l: continue
    i = l.split(" | ")[0]; w = R/f"public/vo/{pre}_{i}.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(take(i)), "-af", treat(l), "-ac", "1", str(w)], check=True)
    a = wave.open(str(w)); n = a.getnframes()
    if o is None: o = wave.open(str(tmp), "wb"); o.setparams(a.getparams())
    else: g = 1.4 if scene else 0.7; o.writeframes(b"\0" * 2 * int(48000*g)); t += g
    print(f"{int(t//60)}:{t%60:04.1f} {i} {n/48000:.2f}s"); o.writeframes(a.readframes(n)); t += n/48000; scene = False
o.close(); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(tmp), "-b:a", "160k", str(R/f"out/{pre}_voice.mp3")], check=True); tmp.unlink()
