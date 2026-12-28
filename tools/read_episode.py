#!/usr/bin/env python3
"""Read a whole episode: facts, timed transcript, contact sheets. Stop it any time; the same command carries on.
  python3 tools/read_episode.py drop-here/FILE [--name NAME] [--model turbo|large] [--lang tl] [--every 5] [--part 300] [--wait MINUTES]
  python3 tools/read_episode.py drop-here/FILE --compare 12:30   -> 2 minutes from there with both models, side by side
Makes episodes/NAME/: info.json, transcript.txt, transcript.json, and media/sheets/*.png (media/ never goes to git).
Exit: 0 done, 1 the Mac is busy (preflight BLOCK) or a step failed, 2 the file is missing, broken or a different episode."""
import argparse, array, fcntl, json, math, os, re, subprocess, sys, time, wave
from pathlib import Path
R = Path(__file__).resolve().parent.parent
PY = Path(os.environ.get("KIT_PY", R/".venv"))/"bin/python"   # the Python that has faster-whisper (tools/setup.sh makes it)
MODELS = {"turbo": "deepdml/faster-whisper-large-v3-turbo-ct2", "large": "large-v3"}
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
COLS, ROWS = 4, 6

def sh(*a): return subprocess.run([str(x) for x in a], capture_output=True, text=True)
def ff(*a): return sh("nice", "-n", "10", "ffmpeg", "-nostdin", "-hide_banner", "-threads", "2", *a)
def die(msg, code=1): print("STOP: " + msg, flush=True); sys.exit(code)
def hms(t): t = int(t); return f"{t//3600}:{t//60%60:02d}:{t%60:02d}"
def save(p, text):   # never leaves a half-written file behind
    t = p.with_name(p.name + ".tmp"); t.write_text(text); os.replace(t, p)
def dump(p, o): save(p, json.dumps(o, ensure_ascii=False, indent=1))

def preflight(job, wait=0):
    a = ["bash", str(R/"tools/preflight.sh"), job] + (["--wait", str(wait)] if wait else [])
    if subprocess.run(a).returncode: die("the Mac is busy, see BLOCK above. Finished parts are saved; run the same command later.")

def probe(f):
    if not f.is_file(): die(f"no such file: {f}", 2)
    p = sh("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", f)
    j = json.loads(p.stdout or "{}"); st = j.get("streams", [])
    v = next((s for s in st if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if not v: die(f"broken, or not a video: {f.name}. {p.stderr.strip()[:200]}", 2)
    if not any(s["codec_type"] == "audio" for s in st): die(f"{f.name} has no sound, so there is nothing to transcribe", 2)
    dur = float(j["format"].get("duration") or 0)
    if dur < 1: die(f"{f.name} has no readable length", 2)
    for t in (0, dur/2, max(0, dur-3)):   # a cut-off download still claims its full length
        n = sh("ffmpeg", "-nostdin", "-v", "error", "-ss", t, "-i", f, "-map", "0:v:0", "-frames:v", "1", "-f", "framemd5", "-").stdout
        if not [l for l in n.splitlines() if l and l[0] != "#"]: die(f"{f.name} can't be read at {hms(t)} of {hms(dur)}: it looks cut off or damaged", 2)
    n, d = map(int, v["avg_frame_rate"].split("/"))
    return dict(file=f.name, bytes=f.stat().st_size, seconds=round(dur, 2), length=hms(dur), width=v["width"], height=v["height"],
                fps_label=round(n/d, 3) if d else 0, video=v["codec_name"], fields=v.get("field_order", "unknown"))

def real_fps(f, dur, label):
    """Many '60 fps' files are 30 with every frame repeated: drop repeats in five 6 s samples, keep the busiest one."""
    best, span = 0, min(6, dur)
    for k in (.1, .3, .5, .7, .9):
        e = ff("-ss", max(0, dur*k - span/2), "-t", span, "-i", f, "-map", "0:v:0", "-vf", "mpdecimate", "-fps_mode", "passthrough", "-f", "null", "-").stderr
        n = re.findall(r"frame=\s*(\d+)", e)
        if n: best = max(best, int(n[-1])/span)
    return round(min(best, label or best), 1)

def cuts(wav, part):
    """Part limits, each moved to the quietest third of a second within 15 s, so no word is chopped."""
    w = wave.open(str(wav)); sr = w.getframerate(); dur = w.getnframes()/sr; out = [0.0]
    while dur - out[-1] > part*1.25:
        lo = out[-1] + part - min(15, part/4); hi = out[-1] + part + min(15, part/4)
        w.setpos(int(lo*sr)); s = array.array("h", w.readframes(int((hi-lo)*sr))); k = sr//10
        e = [sum(map(abs, s[i:i+k])) for i in range(0, len(s)-k+1, k)]
        i = min(range(1, len(e)-1), key=lambda i: e[i-1]+e[i]+e[i+1]); out.append(round(lo + (i+.5)/10, 2))
    return out + [round(dur, 2)]

def worker(wav, start, end, model, lang, out, names=""):   # runs in PY, one part per process, so the memory is freed after each part
    import numpy as np
    from faster_whisper import WhisperModel
    w = wave.open(wav); w.setpos(int(start*16000)); s = np.frombuffer(w.readframes(int((end-start)*16000)), dtype=np.int16).astype(np.float32)/32768
    m = WhisperModel(MODELS[model], device="cpu", compute_type="int8", cpu_threads=4)
    prompt = "Hala, grabe naman 'yung task ni Kuya! Seryoso ba 'to? Okay lang ako, guys, promise." if lang == "tl" else None
    segs, info = m.transcribe(s, language=None if lang == "auto" else lang, initial_prompt=prompt, hotwords=names or None, word_timestamps=True,
                              condition_on_previous_text=False, vad_filter=True, vad_parameters=dict(threshold=.35))
    rows = [dict(start=round(g.start+start, 2), end=round(g.end+start, 2), text=g.text.strip(), sure=round(math.exp(g.avg_logprob), 2),
                 words=[[round(x.start+start, 2), round(x.end+start, 2), x.word.strip(), round(x.probability, 2)] for x in g.words or []]) for g in segs]
    dump(Path(out), dict(lang=info.language, segments=rows))

def transcribe(wav, a, b, model, lang, out, names=""):
    hub = Path(os.environ.get("HF_HOME", Path.home()/".cache/huggingface"))/"hub"; repo = MODELS[model] if "/" in MODELS[model] else "Systran/faster-whisper-"+MODELS[model]
    if not (hub/("models--"+repo.replace("/", "--"))).exists(): die(f"the Whisper model {repo} is not on this Mac. Ask for a yes to download it (large is about 3 GB), then: bash tools/setup.sh --whisper {model}")
    env = dict(os.environ, HF_HUB_OFFLINE="1")   # only models already on this Mac; never download
    p = subprocess.run(["nice", "-n", "10", str(PY), __file__, "--worker", str(wav), str(a), str(b), model, lang, str(out), names], env=env, capture_output=True, text=True)
    if p.returncode or not out.exists(): die(f"transcribing {hms(a)} failed: {p.stderr.strip()[-400:]}")

def lines(segs): return "\n".join(f"[{hms(s['start'])}] {s['text']}{'  (?)' if s['sure'] < .5 else ''}" for s in segs) + "\n"

def sheets(f, dur, every, out):
    span = every*COLS*ROWS; n = max(1, math.ceil((dur-.5)/span)); made = 0
    for i in range(n):
        s = i*span; p = out/f"{i+1:03d}_{hms(s).replace(':', '-')}.png"
        if p.exists(): continue
        t = out/"part.tmp.png"
        # the label is the frame's own time, so it stays right even when the spacing drifts by a frame
        vf = (f"select='isnan(prev_t)+gt(floor(t/{every}+.001),floor(prev_t/{every}+.001))',scale=384:216:force_original_aspect_ratio=decrease,"
              f"pad=384:216:-1:-1,drawtext=fontfile={FONT}:text='%{{pts\\:hms\\:{s}}}':x=6:y=6:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4,"
              f"tile={COLS}x{ROWS}:padding=2")
        r = ff("-v", "error", "-ss", s, "-t", min(span, dur-s), "-i", f, "-map", "0:v:0", "-vf", vf, "-fps_mode", "passthrough", "-frames:v", "1", "-update", "1", "-y", t)
        if r.returncode or not t.exists(): die(f"contact sheet {i+1} failed: {r.stderr.strip()[-300:]}")
        os.replace(t, p); made += 1
        if made % 5 == 0: print(f"  sheet {i+1} of {n}", flush=True)
    return n, made

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path); ap.add_argument("--name"); ap.add_argument("--model", choices=MODELS, default="large")   # large hears Taglish better: turbo repeats and invents lines
    ap.add_argument("--lang", default="tl"); ap.add_argument("--every", type=int, default=5); ap.add_argument("--part", type=int, default=300)
    ap.add_argument("--compare", metavar="TIME"); ap.add_argument("--wait", type=int, default=0, help="minutes to wait for a busy Mac"); a = ap.parse_args()
    if a.every < 1 or a.part < 20: die("--every must be at least 1 and --part at least 20", 2)
    info = probe(a.file)
    name = re.sub(r"[^a-z0-9]+", "-", (a.name or a.file.stem).lower()).strip("-") or "episode"
    D = R/"episodes"/name; M = D/"media"
    old = json.loads((D/"info.json").read_text()) if (D/"info.json").exists() else {}
    if old and (old["file"], old["bytes"]) != (info["file"], info["bytes"]): die(f"episodes/{name} belongs to another file ({old['file']}). Give this one its own --name", 2)
    preflight(f"read episode {name}", a.wait)
    (M/"sheets").mkdir(parents=True, exist_ok=True)
    lock = open(M/"lock", "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: die("this episode is already being read in another window")
    subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])   # the Mac stays awake until this ends
    t0 = time.time(); dur = info["seconds"]
    info["fps_real"] = old.get("fps_real") or real_fps(a.file, dur, info["fps_label"])
    dump(D/"info.json", info)
    print(f"{info['file']}: {info['length']}, {info['width']}x{info['height']}, labelled {info['fps_label']} fps, really moves at about {info['fps_real']}", flush=True)
    cast = next((x for x in (R/"docs/pbb").glob("names-*.txt") if name.startswith(x.stem[6:])), None)   # the season's names, so Jeo is not heard as Jeyo
    names = cast.read_text().strip() if cast else ""; key = f"{a.model}-{a.lang}-{a.part}" + ("-names" if names else "")
    if a.lang == "tl" and not cast: print("  no docs/pbb/names-SEASON.txt for this episode: names may be misheard", flush=True)
    wav = M/"audio.wav"
    if not wav.exists():
        t = M/"audio.tmp.wav"
        r = ff("-v", "error", "-i", a.file, "-map", "0:a:0", "-af", "aresample=16000:async=1:first_pts=0", "-ac", "1", "-c:a", "pcm_s16le", "-y", t)
        if r.returncode: die("taking the sound out failed: " + r.stderr.strip()[-300:])
        os.replace(t, wav)
    if a.compare:
        s = 0
        for x in a.compare.split(":"): s = s*60 + float(x)
        if s >= dur - 5: die(f"--compare must start before the end ({hms(dur)})", 2)
        md = [f"# Whisper comparison from {hms(s)}, language {a.lang}\n"]
        for i, k in enumerate(MODELS):
            if i: preflight(f"second model for {name}", 15)
            o = M/f"compare_{k}.json"; o.unlink(missing_ok=True); t1 = time.time()
            transcribe(wav, s, min(s+120, dur), k, a.lang, o, names); g = json.loads(o.read_text())["segments"]
            md.append(f"## {k}: {time.time()-t1:.0f} s\n```\n{lines(g)}```\n")
        save(D/"compare.md", "\n".join(md)); return print(f"Done: episodes/{name}/compare.md")
    c = cuts(wav, a.part); P = M/"parts"/key; P.mkdir(parents=True, exist_ok=True)
    parts = [P/f"{i:03d}.json" for i in range(len(c)-1)]; did = 0
    for i, p in enumerate(parts):
        if p.exists(): print(f"  part {i+1} of {len(parts)}: already done", flush=True); continue
        if did: preflight(f"part {i+1} of {name}", 15)
        t1 = time.time(); transcribe(wav, c[i], c[i+1], a.model, a.lang, p, names); did += 1
        print(f"  part {i+1} of {len(parts)}: {hms(c[i])} to {hms(c[i+1])} in {time.time()-t1:.0f} s", flush=True)
    segs = [s for p in parts for s in json.loads(p.read_text())["segments"]]
    dump(D/"transcript.json", dict(model=a.model, lang=a.lang, segments=segs)); save(D/"transcript.txt", lines(segs))
    if did: preflight(f"contact sheets for {name}", 15)
    S = M/"sheets"/f"every{a.every}s"; S.mkdir(exist_ok=True); n, made = sheets(a.file, dur, a.every, S)
    print(f"Done in {time.time()-t0:.0f} s: episodes/{name}/ has {len(segs)} transcript lines and {n} contact sheets ({made} new), one picture every {a.every} s")

if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]: w, s, e, m, l, o, h = sys.argv[2:]; worker(w, float(s), float(e), m, l, o, h)
    else: main()
