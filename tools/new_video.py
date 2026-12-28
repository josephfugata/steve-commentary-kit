#!/usr/bin/env python3
"""Start the edit of a new video from its script: python3 tools/new_video.py NAME EP     (example: collab-3-0-day-70 d70)
Makes src/EP/: the kit (lib.tsx, Kit.tsx, Shots.tsx), timeline.py with every line and clip of the script in order, an empty Scenes.tsx, sfx.py, and estimated word times,
so stills can be drawn before any voice exists. Every shot shows a draft card until it has its own drawing. Adds the video to Remotion. Never overwrites."""
import json, re, shutil, subprocess, sys
import oskit   # Mac and Windows
from pathlib import Path
if len(sys.argv) != 3 or not re.fullmatch(r"[a-z]\w*", sys.argv[2]): sys.exit(__doc__)
name, ep = sys.argv[1:]; R = Path(__file__).resolve().parent.parent; D = R/"src"/ep; comp = ep[0].upper() + ep[1:]
if D.exists() or (R/f"src/{comp}.tsx").exists(): sys.exit(f"src/{ep} is already there")
txt = (R/f"scripts/{name}.txt").read_text(); root = (R/"src/Root.tsx").read_text(); D.mkdir()
for f in ("lib.tsx", "Kit.tsx", "Shots.tsx"): shutil.copy(R/"src/d61r"/f, D/f)
season = re.sub(r"-day-\d+$", "", name); (D/"source.json").write_text(json.dumps({"file": f"{season}-day-{{d}}.mp4"})); (D/"episode.txt").write_text(name + "\n")
W, L, MO, T, EX = {}, {}, {}, [], 0
for l in txt.splitlines():
    if l.startswith("=="):
        T.append("\n# " + l[2:].strip())
        for s, d, m, sec, q in re.findall(r'CLIP\((\d+)s[^)]*\) D(\d+) (\d+):(\d\d(?:\.\d+)?)[^"|;]*(?:"([^"]*)")?', l):
            EX += 1; a = int(m)*60 + float(sec); T.append(f"C('clip{EX}', {d}, {a:g}, {a+int(s):g}, [({a:g}, {a+int(s):g}, '', {q!r})], [(None, 'clip{EX}')])   # check both ends by ear and frame by frame")
        if "CLIP(" in l and not T[-1].startswith("C("): T.append("# TODO a clip here: write it as CLIP(5s) D59 24:17 \"words\", or add C(...) by hand")
    elif l.strip() and l[0] != "#":
        i, say, act = [x.strip() for x in l.split("|")]; ws = re.sub(r"\[.*?\]", "", say).split(); k = {"FAST": .29, "MID": .36, "SLOW": .5, "STILL": .5}.get((re.search(r"\b(FAST|MID|SLOW|STILL)\b", act) or [0, ""])[1], .36)
        W[i] = [[round(n*k, 2), round((n+.85)*k, 2), w] for n, w in enumerate(ws)]; L[i] = round(len(ws)*k + .1, 3); MO[i] = [round(.15 + .6*((n//3) % 2), 2) for n in range(int(L[i]*30)+1)]
        T.append(f"V({i!r}, (None, {i!r}))   # {act}")
for f, o in (("words.json", W), ("len.json", L), ("mouth.json", MO)): (D/f).write_text(json.dumps(o, ensure_ascii=False))
(D/"timeline.py").write_text(f'# Timeline of {name}. Run: python3 tools/plan.py {ep}. How C, V and G work, with a full example: src/d61r/timeline.py\n# Split long lines into more shots: V("a1", (None, "eye"), ("buong", "pov")). At least one new shot every 3.5 s, about every 2 s on average.\n' + "\n".join(T) + "\nG('end', .6, (None, 'end'))\nEXTRA = {}\n")
(D/"sfx.py").write_text('''# Sounds: (time, file, loudest level dB, max seconds, start offset). S[shot id] = when a shot starts, at(line, word) = when a word is said, M[mark] = a mark of the timeline.
# Files: docs/SOUNDS.md. A full example: src/d61r/sfx.py. Aim: 7 to 13 sounds per 10 s, tools/mix_ep.py counts them.
PROTECT = []   # [(mark, mark_e)] stretches that stay almost bare on purpose
VO_GAIN = {}; CLIP = {}; FADE = {}
S = {s['cam']: s['t'] for s in P['shots']}
def cut(c, f='whoosh', lv=-23, d=0): return (max(0, S[c] + d - .06), f, lv)
F = [cut(s['cam']) for s in P['shots']]   # a start: replace with sounds chosen for each action
MUSIC = [('curious-pitfall', 0, P['dur'], -26, 2)]   # (file, from, to, level dB, start offset)
''')
kit = lambda f: ", ".join(sorted(set(re.findall(r"(?m)^export const (\w+)", (D/f).read_text())), key=str.lower))   # one exported name per line
(D/"Scenes.tsx").write_text(f"""// One drawing per shot id of the timeline. t = video time, q = seconds since this cut, u = 0..1 through the shot. How: docs/EDITING.md. Full example: src/d61r/Scenes.tsx
import React from 'react';
import {{Img}} from 'remotion';
import {{at, Blur, Card, C, clamp01, EASE, FACE, foot, G, M, mix, pop, src, Stamp, Svg, Txt, u01, v0, v1, win}} from './lib';
import {{{kit('Kit.tsx')}}} from './Kit';
import {{a0, Back, Clip, cry, focus, Foot, Full, Gate, io, joy, Lantern, lo, Name, neutral, out, PAPER, Room, Script, shock, sm, smug, sn, Sofa, TV, Wall, worry, YOU, type SP}} from './Shots';

export const SH: Record<string, React.FC<SP>> = {{
}};
""")
(R/f"src/{comp}.tsx").write_text(f"""// {name}. Timeline: {ep}/timeline.py. Drawings: {ep}/Scenes.tsx. Sounds: {ep}/sfx.py.
import {{episode}} from './Episode';
import * as lib from './{ep}/lib';
import {{SH}} from './{ep}/Scenes';
import {{Draft}} from './{ep}/Shots';
import plan from './{ep}/plan.json';
export const {comp} = episode(lib, SH, plan.dur, {{draft: Draft}});
""")
root = root.replace("// new imports go above this line", f"import {{{comp}}} from './{comp}';\nimport plan_{ep} from './{ep}/plan.json';\n// new imports go above this line")
root = root.replace("    {/* new videos go above this line", f"    <Composition id=\"{comp}\" component={{{comp}}} durationInFrames={{len(plan_{ep})}} {{...at}} />\n    {{/* new videos go above this line"); (R/"src/Root.tsx").write_text(root)
p = subprocess.run([sys.executable, "tools/plan.py", ep], cwd=R, capture_output=True, text=True); print(p.stdout + p.stderr)
print(f"src/{ep} is ready with estimated timing, composition {comp}. Next: frames (python3 tools/frames.py {ep}), then stills (bash tools/ep_stills.sh {comp} out/{ep}s 1 5 10)")
sys.exit(p.returncode)
