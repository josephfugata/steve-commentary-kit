#!/usr/bin/env python3
"""Contact sheets with each picture's own time. PY tools/sheet.py VIDEO OUT [--vf FILTER] [--start 0] [--span SECONDS] [--tile 4x6]
OUT like out/s/sheet_%03d.jpg makes as many sheets as needed, a plain name makes one. The labels are drawn here and not by ffmpeg: Homebrew's ffmpeg can't write text."""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path
import oskit
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--vf", default="fps=2,scale=480:-2"); ap.add_argument("--start", type=float, default=0); ap.add_argument("--span", type=float); ap.add_argument("--tile", default="4x6")
a = ap.parse_args(); cols, rows = map(int, a.tile.split("x")); many = "%" in a.out; n = 0
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-threads", "2", "-ss", str(a.start), *(["-t", str(a.span)] if a.span else []), "-i", a.video, "-map", "0:v:0", "-vf", a.vf + ",showinfo", "-fps_mode", "passthrough", "-q:v", "3", d + "/%06d.jpg"], capture_output=True, text=True)
    t = [a.start + float(x) for x in re.findall(r"showinfo.*?pts_time:\s*(-?[\d.]+)", r.stderr)]; f = sorted(Path(d).glob("*.jpg"))
    if r.returncode or not f or len(f) > len(t): sys.exit("no pictures: " + r.stderr[-300:])
    w, h = Image.open(f[0]).size; font = ImageFont.truetype(oskit.FONT, max(18, w // 20)); g = 3
    for i in range(0, len(f), cols * rows):
        s = Image.new("RGB", (cols * (w + g) - g, rows * (h + g) - g)); n += 1
        for k, (p, x) in enumerate(zip(f[i:i + cols * rows], t[i:])):
            im = Image.open(p).convert("RGB"); D = ImageDraw.Draw(im); lab = f"{int(x // 3600)}:{int(x // 60 % 60):02d}:{x % 60:04.1f}"; b = D.textbbox((6, 5), lab, font=font)
            D.rectangle((b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4), fill="black"); D.text((6, 5), lab, font=font, fill="white"); s.paste(im, (k % cols * (w + g), k // cols * (h + g)))
        s.save(a.out % n if many else a.out, quality=88)
        if not many: break
print(n, "sheets")
