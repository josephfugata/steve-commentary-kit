#!/usr/bin/env bash
# tools/ep_render.sh COMPOSITION EP [from-to ...]   (example: Day61r d61r)  picture in 750-frame parts (out/<ep>_seg), then join. With ranges: only the parts those frames touch.
. tools/env.sh; C=$1; E=$2; shift 2
# a full render needs the critic's pass. Parts are allowed, as drafts for the critic
FULL=$([ $# -eq 0 ] && echo 1 || echo 0)
if [ $FULL = 1 ]; then python3 tools/critic_gate.py "$(cat src/$E/episode.txt)" video $E || exit 1; fi
 N=$(python3 -c "import json;p=json.load(open('src/$E/plan.json'));print(round(p['dur']*p['fps']))"); mkdir -p out/${E}_seg
P=$(python3 - "$N" "$@" <<'P'
import sys
n=int(sys.argv[1]); r=[tuple(map(int,a.split('-'))) for a in sys.argv[2:]]
print(' '.join(f'{a}-{min(a+749,n-1)}' for a in range(0,n,750) if not r or any(x<=a+749 and y>=a for x,y in r)))
P
)
# parts of an older, longer version must not be joined; a full render starts clean
if [ $FULL = 1 ]; then rm -f out/${E}_seg/*.mp4; fi; for f in out/${E}_seg/*.mp4; do [ -e "$f" ] && [ "$((10#$(basename "$f" .mp4)))" -ge "$N" ] && rm -f "$f"; done
GL=angle CRF=18 COMP=$C OUT=out/${E}_seg $NICE node tools/segments.mjs $P || exit 1
for f in out/${E}_seg/*.mp4; do echo "file '$(basename $f)'"; done > out/${E}_seg/list.txt
ffmpeg -nostdin -v error -y -f concat -i out/${E}_seg/list.txt -c copy out/${E}_picture.mp4 && ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height,r_frame_rate -of csv=p=0 out/${E}_picture.mp4; echo "planned frames $N"
