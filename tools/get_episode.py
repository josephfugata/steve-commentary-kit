#!/usr/bin/env python3
"""Get a full episode from the official PBB channel (youtube.com/@PBBabscbn) into drop-here/.
  python3 tools/get_episode.py --list          -> the latest full episodes with length, views and what is already here
  python3 tools/get_episode.py [--day 54]      -> download the newest one, or that day (--wait MINUTES waits for a busy computer)
  python3 tools/get_episode.py --day 60 --captions   -> only YouTube's own Filipino captions with times, no video: for studying the story so far
Also saves episodes/NAME/source.json (title, link, date, views, for credit) and media/comments.txt (top comments, no names).
Stopped halfway, the same command carries on. Then: python3 tools/read_episode.py drop-here/NAME.mp4"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_episode import R, die, dump, hms, preflight, probe, save
CHANNEL = "https://www.youtube.com/channel/UCsumo4lY8cd4v8Xt5zG3eSg/videos"
FORMAT = "bv*[height<=1080][vcodec^=avc1]+ba[ext=m4a]/bv*[height<=1080]+ba/b[height<=1080]"
# three title styles in Collab 3.0 alone: "... | Pinoy Big Brother Collab 3.0 | Day 61 | Dec 23, 2026", "Pinoy Big Brother Collab Edition 3.0 | Day 38 | ...", "... | PBB Collab 3.0 | Day 33 | ..."
FULL = re.compile(r"(?:Pinoy Big Brother|PBB)\s+([^|]*?)\s*\|\s*Day\s*(\d+)\s*\|\s*(\w+ \d+, \d{4})")   # clips say "Day 61: ..." instead

def yt(*a, **k): return subprocess.run(["yt-dlp", "--no-warnings", "--encoding", "utf-8", *map(str, a)], text=True, **k)

def episodes(n):
    r = yt("--flat-playlist", "-I", f"1:{n}", "--print", "%(id)s\t%(duration)s\t%(view_count)s\t%(title)s", CHANNEL, capture_output=True)
    out = []
    for l in r.stdout.splitlines():
        i, d, v, t = l.split("\t", 3); m = FULL.search(t); d = float(d) if d != "NA" else 0
        if m and (d > 1200 or not d): out.append(dict(id=i, seconds=d, views=int(v) if v.isdigit() else 0, title=t, season=re.sub(r"\s*Edition", "", m[1]), day=int(m[2]), aired=m[3],
                              name=re.sub(r"[^a-z0-9]+", "-", (re.sub(r"\s*Edition", "", m[1]) + f" day {m[2]}").lower()).strip("-")))
    if not out: die("no full episodes found on the channel page. YouTube may not show them in this country: check the channel in a browser. Any episode file the person has can go into drop-here/ instead. " + r.stderr.strip()[-300:])
    return out

def captions(url, out):
    """YouTube's automatic captions as timed lines; >> is a new speaker. Good for the story, but check any quote on the clip."""
    with tempfile.TemporaryDirectory() as d:
        yt("--skip-download", "--write-auto-subs", "--sub-langs", "fil-orig,tl-orig,en-orig", "--sub-format", "json3", "-o", d+"/c", url, capture_output=True)
        f = next((x for k in ("fil", "tl", "en") for x in Path(d).glob(f"*.{k}-orig.json3")), None)
        if not f: return 0, False
        w = [((e["tStartMs"]+s.get("tOffsetMs", 0))/1000, s["utf8"].strip()) for e in json.loads(f.read_text())["events"] for s in e.get("segs", []) if s["utf8"].strip()]
    rows = []
    for i, (t, x) in enumerate(w):
        if not rows or t-w[i-1][0] > 1.6 or x.startswith(">>") or t-rows[-1][0][0] > 11: rows.append([])
        rows[-1].append((t, x))
    save(out, "".join(f"[{hms(r[0][0])}] {' '.join(x for _, x in r)}\n" for r in rows)); return len(rows), ".en-" in f.name

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true"); ap.add_argument("--day", type=int); ap.add_argument("--captions", action="store_true"); ap.add_argument("--wait", type=int, default=0); a = ap.parse_args()
    eps = episodes(100 if a.list else 40)
    if a.day and a.day < eps[-1]["day"]: eps = episodes((eps[0]["day"] - a.day)*8 + 60)   # about 6 or 7 uploads a day
    if a.list:
        for e in eps: print(f"Day {e['day']:>3} | {e['aired']:<12} | {hms(e['seconds'])} | {e['views']/1e6:4.1f}M | {'here ' if (R/'drop-here'/(e['name']+'.mp4')).exists() else '     '}| {e['title'].split('|')[0].strip()}")
        return
    e = next((e for e in eps if a.day in (None, e["day"])), None)
    if not e: die(f"Day {a.day} is not among the channel's latest {len(eps)} full episodes", 2)
    url = "https://www.youtube.com/watch?v=" + e["id"]; f = R/"drop-here"/(e["name"]+".mp4"); D = R/"episodes"/e["name"]
    print(f"Day {e['day']}, {e['aired']}, {hms(e['seconds'])}, {e['views']/1e6:.1f}M views: {e['title']}\n{url}", flush=True)
    (D/"media").mkdir(parents=True, exist_ok=True); n, eng = captions(url, D/"media/captions.txt")
    print(f"  {n} caption lines: episodes/{e['name']}/media/captions.txt" if n else "  got no captions from YouTube", flush=True)
    if eng: print("  WARNING: YouTube took this episode for English, so the words are wrong. Use them only to find a scene, then read_episode.py", flush=True)
    if a.captions: return
    if not f.exists():
        preflight(f"download {e['name']}", a.wait)
        r = yt("-f", FORMAT, "--merge-output-format", "mp4", "--no-playlist", "--no-progress", "-o", R/"drop-here"/(e["name"]+".%(ext)s"), url)
        if r.returncode or not f.exists(): die("the download failed, see above. Run the same command to carry on.")
    info = probe(f)   # also catches a cut-off file
    if e["seconds"] and abs(info["seconds"] - e["seconds"]) > 5: die(f"{f.name} is {info['length']} but YouTube says {hms(e['seconds'])}")
    dump(D/"source.json", dict(e, url=url, channel="Pinoy Big Brother (@PBBabscbn)"))
    c = yt("--skip-download", "--write-comments", "--extractor-args", "youtube:comment_sort=top;max_comments=60,60,0,0", "--dump-single-json", url, capture_output=True)
    rows = sorted((json.loads(c.stdout).get("comments") or []) if c.returncode == 0 else [], key=lambda x: -(x.get("like_count") or 0))
    if rows: save(D/"media/comments.txt", "\n".join(f"{x.get('like_count') or 0} likes | {' '.join(x['text'].split())}" for x in rows) + "\n")
    print(f"Done: drop-here/{f.name}, {info['width']}x{info['height']}, {info['bytes']/1e6:.0f} MB, {len(rows)} top comments")

if __name__ == "__main__": main()
