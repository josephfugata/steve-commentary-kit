#!/usr/bin/env python3
"""Check a finished video: python3 tools/check_video.py out/NAME.mp4 -> size, frame rate, sound, loudness, peak, silences. Exit 1 on a fault."""
import json, re, subprocess, sys
import oskit   # Mac and Windows
if len(sys.argv) != 2: sys.exit(__doc__)
f = sys.argv[1]; run = lambda *a: subprocess.run(a, capture_output=True, text=True); bad = []
info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", f).stdout or "{}").get("streams", [])
v = next((s for s in info if s["codec_type"] == "video"), None) or sys.exit("FAIL: no picture, or the file can't be read")
n, d = map(int, v["r_frame_rate"].split("/")); print(f"{v['width']}x{v['height']}, {n/d:g} fps, {float(v.get('duration', 0)):.1f} s")
if (v["width"], v["height"]) != (1920, 1080): bad.append("size is not 1920x1080")
if n/d != 30: bad.append("frame rate is not 30")
if not any(s["codec_type"] == "audio" for s in info): bad.append("no sound")
else:
    e = run("ffmpeg", "-nostdin", "-hide_banner", "-threads", "2", "-i", f, "-vn", "-af", "silencedetect=noise=-45dB:d=0.6,ebur128=peak=true", "-f", "null", "-").stderr; s = e[e.rindex("Summary:"):]
    lufs, peak = float(re.search(r"I:\s+(-?[\d.]+)", s)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", s)[1]); quiet = re.findall(r"silence_start: (-?[\d.]+)", e)
    print(f"{lufs} LUFS, true peak {peak} dB, silences of 0.6 s or more: {len(quiet)}")
    if not -15 <= lufs <= -13: bad.append("loudness is outside -14 +/- 1 LUFS")
    if peak > -0.95: bad.append("peak is over -1 dB")
    if quiet: bad.append("silent at " + ", ".join(quiet) + " s")
print("\n".join("FAIL: " + b for b in bad) or "PASS (the jokes, words and picture still need their own checks)"); sys.exit(bool(bad))
