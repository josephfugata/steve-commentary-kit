#!/usr/bin/env bash
# Make this kit work on a Mac or on Windows (in Git Bash). Installs only what is missing, so it is safe to run again.
#   bash tools/setup.sh --check          -> only say what is missing, change nothing
#   bash tools/setup.sh                  -> node, ffmpeg, yt-dlp, uv, with Homebrew (Mac) or winget (Windows). In this folder: Remotion (node_modules) and Python (.venv), about 1 GB
#   bash tools/setup.sh --whisper large  -> download the speech model, about 3 GB, shared in ~/.cache/huggingface (turbo: 1.6 GB, only for quick looks)
#   bash tools/setup.sh --media d61r     -> download the episodes that video uses (about 1.4 GB for d61r) and cut its frames
set -uo pipefail; cd "$(dirname "$0")/.."
CHECK=; MEDIA=; WHISPER=; while [ $# -gt 0 ]; do case $1 in --check) CHECK=1;; --media) MEDIA=${2:?which video, e.g. d61r}; shift;; --whisper) WHISPER=${2:?large or turbo}; shift;; *) sed -n 2,6p "$0"; exit 2;; esac; shift; done
. tools/env.sh; [ -n "$WIN" ] || [ "$(uname)" = Darwin ] || { echo "MISSING  a Mac or Windows: the load check and the draft voice use their tools"; exit 1; }
mkdir -p out drop-here public/frames public/vo vo/raw
if [ -z "$WIN" ] && ! command -v brew >/dev/null; then for b in /opt/homebrew/bin /usr/local/bin; do [ -x "$b/brew" ] && { PATH="$b:$PATH"; echo "note     Homebrew is here but this window can't see it yet: quit the Claude app (or Terminal) and open it again when setup is done"; break; }; done; fi
bad=0; ok() { echo "ok       $*"; }; miss() { echo "MISSING  $*"; bad=1; }
need() { # command, Homebrew package, winget package
  command -v "$1" >/dev/null && { ok "$1"; return; }
  if [ -n "$WIN" ]; then
    [ -z "$CHECK" ] && winget install -e --id "$3" --source winget --silent --disable-interactivity --accept-source-agreements --accept-package-agreements; winpath; hash -r
    command -v "$1" >/dev/null && ok "$1 (installed)" || miss "$1: winget install $3"; return; fi
  if [ -z "$CHECK" ] && command -v brew >/dev/null; then brew install "$2" && { ok "$1 (installed)"; return; }; fi; miss "$1: brew install $2 (Homebrew: https://brew.sh)"; }
need node node OpenJS.NodeJS.LTS; need ffmpeg ffmpeg Gyan.FFmpeg; need ffprobe ffmpeg Gyan.FFmpeg; need yt-dlp yt-dlp yt-dlp.yt-dlp; need uv uv astral-sh.uv
if command -v node >/dev/null; then
  v() { node -p "try{require('./node_modules/remotion/package.json').version}catch{''}"; }; want=$(node -p "require('./package.json').dependencies.remotion")
  if [ "$(v)" = "$want" ]; then ok "Remotion $want"
  elif [ -n "$CHECK" ]; then miss "Remotion $want: run bash tools/setup.sh"
  elif [ -L node_modules ]; then miss "Remotion $want: node_modules is a link to another folder with version '$(v)'. Remove the link first (rm node_modules, no slash)"
  else npm ci --no-audit --no-fund && ok "Remotion $want (installed)" || miss "Remotion: npm ci failed"; fi; fi
PY=${KIT_PY:-$PWD/.venv}
if "$PYX" -c 'import faster_whisper, numpy' 2>/dev/null; then ok "Python for sound and speech"
elif [ -n "$CHECK" ] || ! command -v uv >/dev/null; then miss "Python for sound and speech: run bash tools/setup.sh"
else { [ -x "$PYX" ] || uv venv -q -p 3.12 "$PY"; } && uv pip install -q -p "$PYX" -r requirements.txt && ok "Python for sound and speech (installed)" || miss "Python for sound and speech"; fi
H=${HF_HOME:-$HOME/.cache/huggingface}/hub
if [ -n "$WHISPER" ] && [ -z "$CHECK" ] && [ $bad = 0 ]; then case $WHISPER in large) M=large-v3;; turbo) M=deepdml/faster-whisper-large-v3-turbo-ct2;; *) echo "large or turbo"; exit 2;; esac
  "$PYX" -c "from faster_whisper import download_model; download_model('$M')" && ok "speech model $WHISPER" || miss "speech model $WHISPER"
elif [ -d "$H/models--Systran--faster-whisper-large-v3" ]; then ok "speech model large"
else echo "later    speech model large, about 3 GB, needed for quotes and word times: bash tools/setup.sh --whisper large"; fi
if [ -n "$MEDIA" ] && [ -z "$CHECK" ] && [ $bad = 0 ]; then
  F=$(python3 -c "import json;print(json.load(open('src/$MEDIA/source.json'))['file'])")
  for d in $(python3 -c "import json;print(*json.load(open('src/$MEDIA/frames.json')))"); do
    [ -f "drop-here/${F/\{d\}/$d}" ] || python3 tools/get_episode.py --day "$d" || miss "episode, day $d"; done
  [ $bad = 0 ] && { python3 tools/frames.py "$MEDIA" || miss "frames of $MEDIA"; }
fi
[ $bad = 0 ] && echo "READY" || { echo "NOT READY"; exit 1; }
