#!/usr/bin/env python3
"""Where things stand and what comes next: python3 tools/next.py [NAME]. Reads only, changes nothing. Runs by itself when Claude Code opens this folder."""
import json, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; run = lambda *a: subprocess.run(a, cwd=R, capture_output=True, text=True)
s = run("bash", "tools/setup.sh", "--check"); miss = [l[9:] for l in s.stdout.splitlines() if l.startswith("MISSING")]
print("STEVE COMMENTARY KIT. Guide: CLAUDE.md\n\nSOFTWARE:", "ready" if not miss else "missing\n  - " + "\n  - ".join(miss)); ask = []
if miss: ask.append("May I install what is missing? (bash tools/setup.sh, about 1 GB in this folder, plus Homebrew programs)")
if "later    speech" in s.stdout: ask.append("May I download the speech model? (bash tools/setup.sh --whisper large, about 3 GB)"); print("SPEECH MODEL: not here yet")
try: v = json.loads((R/"my.json").read_text()).get("voice", {})
except (OSError, ValueError): v = {}
envf = R/".env"; key = envf.exists() and re.search(r"(?m)^ELEVENLABS_API_KEY=\S", envf.read_text())
voice = v.get("engine") == "files" or (v.get("engine") == "elevenlabs" and v.get("voice_id") and key)
print("VOICE:", f"ready ({v['engine']})" if voice else "not set")
if not voice: ask.append("Whose voice will Steve have: your own recordings, or an ElevenLabs voice (your own clone or a stock one)? For ElevenLabs: the voice ID, and you type the key into .env yourself" if not v.get("engine") else "my.json names ElevenLabs but the voice ID or the key in .env is missing")
def stage(n):
    ep = next((f.parent.name for f in (R/"src").glob("*/episode.txt") if f.read_text().strip() == n), None); g = lambda *a: run(sys.executable, "tools/critic_gate.py", n, *a).returncode == 0
    if not (R/f"scripts/{n}.txt").exists():
        b = R/f"episodes/{n}/brief.md"; return "study the episode and fill episodes/%s/brief.md (template: docs/pbb/BRIEF.md)" % n if not b.exists() else "brief started: get a yes to its angle, then write scripts/%s.txt" % n
    if run(sys.executable, "tools/script_check.py", n).returncode: return f"fix what `python3 tools/script_check.py {n}` reports"
    if not g("script"): return f"the steve-critic agent judges the script (python3 tools/critic_gate.py {n} script), then the person reads it and says yes"
    if not ep: return f"python3 tools/new_video.py {n} EP"
    ids = [l.split(" | ")[0] for l in (R/f"docs/scripts/{n}.voice.txt").read_text().splitlines()]; raw = [i for i in ids if list((R/"vo/raw").glob(f"{ep}_{i}.*"))]
    eng = (R/f"vo/raw/{ep}_engine.txt"); kind = eng.read_text().strip() if eng.exists() else ""; F = json.loads((R/f"src/{ep}/source.json").read_text())["file"]
    lost = [d for d in json.loads((R/f"src/{ep}/frames.json").read_text()) if not (R/"public/frames"/Path(F.replace("{d}", d)).stem).exists()]
    out = [f"src/{ep}"]
    if lost: out.append(f"episode frames missing for day {', '.join(lost)}: bash tools/setup.sh --media {ep}")
    if len(raw) < len(ids): out.append(f"{len(raw)} of {len(ids)} lines recorded: python3 tools/record.py {n} {ep}")
    elif kind == "draft": out.append("draft voice only: record the real one before the final render")
    elif not (w := R/f"public/vo/{ep}_{ids[-1]}.wav").exists() or w.stat().st_mtime < max(f.stat().st_mtime for f in (R/"vo/raw").glob(f"{ep}_*.*") if f.suffix != ".txt"): out.append(f"voice recorded: python3 tools/listen_copy.py {n} {ep}, then voice_words.py and plan.py")
    p = json.loads((R/f"src/{ep}/plan.json").read_text())["shots"]; sc = (R/f"src/{ep}/Scenes.tsx").read_text(); sc = sc[sc.index("export const SH"):]
    left = {x["cam"] for x in p if not re.search(rf"(?m)(^\s*|[{{,;}}]\s*){re.escape(x['cam'])}\s*:", sc)}
    out.append(f"{len(left)} of {len(p)} shots still to draw (docs/EDITING.md)" if left else "all shots drawn. Then: sound (mix_ep.py), draft render, critic, final: steps 8 to 10 in CLAUDE.md")
    out.append("video critic: " + ("PASS for this version" if g("video", ep) else f"not passed (python3 tools/critic_gate.py {n} video {ep})"))
    out.append("finished file: " + ("out/" + n + ".mp4" if (R/f"out/{n}.mp4").exists() else "none yet")); return "\n      ".join(out)
names = sys.argv[1:2] or sorted({p.stem for p in (R/"scripts").glob("*.txt")} | {p.parent.name for p in (R/"episodes").glob("*/brief.md")})
print("VIDEOS:"); [print(f"  {n}{' (the finished example that came with the kit)' if n == 'collab-3-0-day-61' else ''}\n      {stage(n)}") for n in names]
if names == ["collab-3-0-day-61"]: ask.insert(0, "Which episode? Newest is the default: python3 tools/get_episode.py --list. Or do you want to rebuild the Day 61 example first?")
print("\nASK THE PERSON (once, together, in their language):\n  - " + "\n  - ".join(ask) if ask else "\nNothing to ask before the next step.")
