#!/usr/bin/env bash
# Is the kit in order? bash tools/selftest.sh        quick, changes nothing you made
# With the example's episodes here (tools/setup.sh --media d61r) it also draws three stills.
set -uo pipefail; cd "$(dirname "$0")/.."; . tools/env.sh; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; bad=0; export PYTHONDONTWRITEBYTECODE=1
t() { local n=$1; shift; if "$@" >"$T/log" 2>&1; then echo "ok    $n"; else echo "FAIL  $n"; tail -8 "$T/log"; bad=1; fi; }
t "software is installed" bash tools/setup.sh --check
t "the code compiles" npx --no-install tsc --noEmit
t "numbers become words" python3 tools/voice_text.py --test
t "the example's script passes the checks" python3 tools/script_check.py collab-3-0-day-61
t "the example's script has the critic's pass" python3 tools/critic_gate.py collab-3-0-day-61 script
t "the timeline builds" bash -c '. tools/env.sh; mkdir -p "$0/src" && cp -R src/d61r "$0/src/" && R=$PWD && cd "$0" && python3 "$R/tools/plan.py" d61r' "$T"
t "every sound named in the example is here" python3 - <<'P'
import glob, os, re, sys
s = open('src/d61r/sfx.py').read(); have = {os.path.splitext(os.path.basename(f))[0] for d in ('sfx', 'music') for f in glob.glob(f'public/{d}/*.*')}; doc = set(re.findall(r'^\| `([^`]+)`', open('docs/SOUNDS.md').read(), re.M))
used = set(re.findall(r"cut\([^()]*?'[\w]+', '([\w-]+)'", s)) | set(re.findall(r"\), '([\w-]+)', -", s)) | set(re.findall(r"\], '([\w-]+)', -", s)) | set(re.findall(r"\('([\w-]+)', S\[", s))
sys.exit(f'missing: {used - have}, not in SOUNDS.md: {have ^ doc}' if used - have or have ^ doc else 0)
P
t "contact sheets show the time" bash -c '. tools/env.sh; ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:d=4 "$0/a.mp4" && bash tools/sheets.sh "$0/a.mp4" "$0/s" 2 && test -s "$0/s/sheet_001.jpg"' "$T"
if ls public/frames/collab-3-0-day-61/*.jpg >/dev/null 2>&1; then t "Remotion draws stills" bash -c 'bash tools/ep_stills.sh Day61r out/selftest 21 60 163.2 && test -s out/selftest/sheet_0.jpg'; else echo "skip  stills: the example's episodes are not here"; fi
[ $bad = 0 ] && echo "SELF TEST: PASS" || { echo "SELF TEST: FAIL"; exit 1; }
