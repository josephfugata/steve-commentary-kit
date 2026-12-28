#!/usr/bin/env python3
"""Get a script's lines spoken -> vo/raw/EP_<line>.mp3. Only the normalized voice text is ever read aloud.
  python3 tools/record.py NAME EP                 -> says what is missing and what it would cost. Records nothing
  python3 tools/record.py NAME EP --spend 2450    -> ElevenLabs: records the missing lines. The number must be the cost it just printed, after the person said yes to it
  python3 tools/record.py NAME EP --draft         -> free computer voice, to build and time the edit before the real voice. Never for the final video
  add --only a1,b2 for some lines
The voice comes from my.json (copy my.example.json). engine "elevenlabs": key in .env, typed there by the person. engine "files": the person records each line themself
and drops the files in vo/raw as EP_a1.m4a (mp3, wav, m4a). A recorded line is never made twice; a failed line stops the run and is never retried by itself."""
import fcntl, json, os, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parent.parent; RAW = R/"vo/raw"; av = sys.argv[1:]
def opt(k):
    if k not in av: return None
    i = av.index(k); v = av[i+1] if i+1 < len(av) else sys.exit(f"{k} needs a value"); del av[i:i+2]; return v
only, spend = opt("--only"), opt("--spend"); draft = "--draft" in av; av = [x for x in av if x != "--draft"]
if len(av) != 2 or av[0].startswith("-"): sys.exit(__doc__)
name, ep = av
def ok(*a): return subprocess.run([sys.executable, *a], cwd=R, capture_output=True, text=True)
c = ok("tools/script_check.py", name)   # also refreshes the voice text
if c.returncode: sys.exit(c.stdout[-900:] + c.stderr[-300:] + "\nthe script check fails: fix it first")
if not draft and ok("tools/critic_gate.py", name, "script").returncode: sys.exit(f"no real voice before the critic's pass: python3 tools/critic_gate.py {name} script")
RAW.mkdir(parents=True, exist_ok=True); lock = open(RAW/".recording.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("another recording is running: one at a time")
mark = RAW/f"{ep}_engine.txt"; was = mark.read_text().strip() if mark.exists() else ""
takes = lambda i: [f for f in RAW.glob(f"{ep}_{i}.*") if f.suffix.lower() in (".mp3", ".wav", ".m4a", ".aac", ".flac")]
rows = [l.split(" | ", 1) for l in (R/f"docs/scripts/{name}.voice.txt").read_text().splitlines()]
if only: rows = [r for r in rows if r[0] in only.split(",")]
if was == "draft" and not draft:   # a real voice replaces every draft line
    todo = rows if not only else sys.exit("the takes here are drafts: record all lines, not some")
else: todo = [r for r in rows if not takes(r[0])]
v = json.loads((R/"my.json").read_text()).get("voice", {}) if (R/"my.json").exists() else {}
cost = sum(len(t) for _, t in todo); print(f"{len(rows)} lines, {len(todo)} to record, {cost} characters")
if draft:
    if was not in ("", "draft") or (not was and any(takes(i) for i, _ in rows)): sys.exit("real takes are already here: a draft would mix with them")
    have = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout; who = "Damayanti" if "Damayanti" in have else None   # the Indonesian voice reads Tagalog vowels best
    mark.write_text("draft")
    for i, t in todo:
        a = RAW/f"{ep}_{i}.aiff"; subprocess.run(["say", *(["-v", who] if who else []), "-o", str(a), re.sub(r"\[.*?\]", "", t).strip()], check=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(a), "-b:a", "128k", str(RAW/f"{ep}_{i}.mp3")], check=True); a.unlink()
    print("draft voice ready: timing only, the final render refuses it"); sys.exit()
if not v: sys.exit("no voice chosen yet: copy my.example.json to my.json. Ask the person which voice Steve should have (see CLAUDE.md)")
if v.get("engine") == "files":
    if was == "draft": sys.exit(f"own recordings: delete the draft takes vo/raw/{ep}_*.mp3 and vo/raw/{ep}_engine.txt, then drop the recordings in")
    print("\n".join(f"  to record: vo/raw/{ep}_{i}.m4a   {t}" for i, t in todo) or "every line is recorded"); sys.exit(bool(todo))
if v.get("engine") != "elevenlabs" or not v.get("voice_id"): sys.exit('my.json: "engine" is elevenlabs or files, and elevenlabs needs a "voice_id"')
if not todo: sys.exit(0)
if spend is None: sys.exit(f"about {cost} ElevenLabs credits on {v.get('model')}. Show the script and this number, get a yes, then add: --spend {cost}")
if spend != str(cost): sys.exit(f"--spend {spend} is not the cost ({cost}). Ask again with the right number")
env = dict(l.strip().split("=", 1) for l in (R/".env").read_text().splitlines() if "=" in l and l[0] != "#") if (R/".env").exists() else {}
key = (os.environ.get("ELEVENLABS_API_KEY") or env.get("ELEVENLABS_API_KEY", "")).strip().strip("\"'")
if not key: sys.exit("no key: the person adds ELEVENLABS_API_KEY=... to the file .env themself. Never ask for it in the chat")
if was == "draft":
    for i, _ in rows: [f.unlink() for f in takes(i)]
mark.write_text("elevenlabs"); used = 0
for i, t in todo:
    q = urllib.request.Request(f"{os.environ.get('ELEVENLABS_URL', 'https://api.elevenlabs.io')}/v1/text-to-speech/{v['voice_id']}?output_format=mp3_44100_128", method="POST",
        data=json.dumps(dict(text=t, model_id=v.get("model", "eleven_v4"), language_code=v.get("language", "fil"))).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=180) as r: b, n = r.read(), r.headers.get("character-cost")
    except urllib.error.HTTPError as e: sys.exit(f"STOPPED at {i}, nothing after it was sent: {e.code} {e.read()[:400].decode('utf8', 'replace')}")
    except OSError as e: sys.exit(f"STOPPED at {i}: {e}. Check the ElevenLabs history before running again, this line may have been charged")
    if len(b) < 1000: sys.exit(f"STOPPED at {i}: the answer holds no sound")
    tmp = RAW/f"{ep}_{i}.part"; tmp.write_bytes(b); tmp.replace(RAW/f"{ep}_{i}.mp3"); used += int(n or 0); print(i, "recorded,", n or "?", "credits", flush=True)
print("total credits:", used)
