#!/usr/bin/env bash
# Preflight before ANY resource-intensive job (render, whisper, ffmpeg batch, stills batch). One heavy job at a time.
# The limits were tuned on an 8 GB Apple M1 and are safe on anything bigger. On Windows tools/preflight.ps1 does the measuring.
#
#   bash tools/preflight.sh "<what is about to run>" || exit 1     -> prints the device state; exit 1 = do not start
#   NEVER pipe it (`preflight | tail` hides the exit code: that let a job run past a BLOCK).
#
# Refuses when another heavy job is already running (renders, whisper, ffmpeg, HyperFrames, npm installs, yt-dlp …,
# from any session), any program uses over 200 % CPU, CPU load is over 6, available memory is under 2.5 GB, swap use is over 4 GB,
# free disk is under 10 GB, or the Mac is on battery under 30 %.
#   bash tools/preflight.sh "<job>" --wait 15 || exit 1   -> keeps checking for up to 15 minutes, then gives up
set -u
JOB="${1:-unnamed job}"
if [ "${2:-}" = --wait ]; then
  end=$(( $(date +%s) + ${3:-15} * 60 ))
  while [ "$(date +%s)" -lt "$end" ]; do
    out=$(bash "$0" "$JOB") && { printf '%s\n' "$out"; exit 0; }
    sleep 15
  done
  echo "preflight: gave up after ${3:-15} minutes"
fi
case "$(uname)" in MINGW*|MSYS*|CYGWIN*) powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$(dirname "$0")/preflight.ps1")" "$JOB"; exit $?;; esac
ok=1
say() { printf '%s\n' "$*"; }

chip=$(sysctl -n machdep.cpu.brand_string)
ram_gb=$(( $(sysctl -n hw.memsize) / 1073741824 ))
pcores=$(sysctl -n hw.perflevel0.physicalcpu 2>/dev/null || echo ?)
ecores=$(sysctl -n hw.perflevel1.physicalcpu 2>/dev/null || echo ?)
page=$(vm_stat | awk '/page size of/ {print $8}')
# available = macOS's own "free percentage" (free + purgeable + reclaimable file cache) x RAM; free+inactive pages
# alone undercounted by ~2 GB and blocked light jobs
free_pct=$(memory_pressure 2>/dev/null | awk -F': ' '/free percentage/ {gsub(/%/,"",$2); print $2}')
ram_bytes=$(sysctl -n hw.memsize)
avail_gb=$(awk -v p="${free_pct:-0}" -v r="$ram_bytes" 'BEGIN {printf "%.1f", p/100*r/1073741824}')
swap_mb=$(sysctl -n vm.swapusage | awk '{gsub(/M/,"",$6); print int($6)}')
disk_gb=$(df -g / | awk 'NR==2 {print $4}')
batt=$(pmset -g batt | grep -Eo '[0-9]+%' | head -1 | tr -d %)
power=$(pmset -g batt | head -1 | grep -o "'.*'" | tr -d "'")
load=$(sysctl -n vm.loadavg | awk '{print $2}')
heavy=$(ps -Ao pid,etime,args | grep -v -e 'Claude.app' -e grep -e preflight -e '/bin/zsh -c' -e 'bash -c' \
  | grep -E 'remotion(\.js)? (render|still)|@remotion/compositor|stills\.mjs|faster_whisper|whisper-cli|(^|/| )ffmpeg |hyperframes (render|snapshot)|chrome-headless-shell|npm (ci|install)|yt-dlp|ollama (run|serve)|read_episode\.py --worker|voice_words\.py' | cut -c1-160)
# any other process (any app, any session) that is busy right now: >120 % CPU or >1.5 GB memory
busy=$(ps -Ao pcpu=,rss=,pid=,comm= | awk '($1>120 || $2>1572864) && $4 !~ /kernel_task|WindowServer|preflight/ {printf "%5.0f%% CPU %5.1f GB  %s %s\n", $1, $2/1048576, $3, $4}' | head -5)

say "preflight: $JOB"
say "  device : $chip, ${ram_gb} GB RAM, ${pcores}P+${ecores}E cores"
say "  memory : ${avail_gb} GB available (macOS free ${free_pct}%), swap used ${swap_mb} MB, load ${load}"
say "  disk   : ${disk_gb} GB free · power: ${power} ${batt}%"
if [ -n "$busy" ]; then say "  busy   : other processes using a lot right now:"; say "$busy" | sed 's/^/           /'; fi
awk -v l="$load" 'BEGIN {exit !(l > 6)}' && { say "  BLOCK  : CPU load ${load} over 6 (8 cores; other work is running)"; ok=0; }
if [ -n "$heavy" ]; then say "  BLOCK  : another heavy job is running (one video at a time):"; say "$heavy" | sed 's/^/           /'; ok=0; fi
hog=$(ps -Ao pcpu=,pid=,comm= | awk '$1>200 && $3 !~ /kernel_task|WindowServer|preflight/ {printf "%.0f%% CPU  %s %s\n", $1, $2, $3}' | head -3)
[ -z "$heavy" ] && [ -n "$hog" ] && { say "  BLOCK  : a program is using more than 2 cores (not on the list of heavy tools):"; say "$hog" | sed 's/^/           /'; ok=0; }
awk -v a="$avail_gb" 'BEGIN {exit !(a < 2.5)}' && { say "  BLOCK  : under 2.5 GB memory available"; ok=0; }
[ "${swap_mb:-0}" -gt 4096 ] && { say "  BLOCK  : swap over 4 GB (the Mac is already under memory pressure)"; ok=0; }
[ "${disk_gb:-0}" -lt 10 ] && { say "  BLOCK  : under 10 GB free disk"; ok=0; }
[ "$power" = "Battery Power" ] && [ "${batt:-100}" -lt 30 ] && { say "  BLOCK  : on battery under 30%"; ok=0; }
say "  limits : one job; Remotion --concurrency=4; whisper cpu_threads=4, one model, files in sequence; nice -n 10"
if [ $ok = 1 ]; then say "  OK to start"; exit 0; else say "  DO NOT START"; exit 1; fi
