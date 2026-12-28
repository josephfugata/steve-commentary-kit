#!/usr/bin/env bash
# tools/ep_final.sh EP NAME  -> out/<name>.mp4: joined picture + mastered sound (AAC, plays everywhere), then the project's own check
. tools/env.sh; python3 tools/critic_gate.py "$(cat src/$1/episode.txt)" video $1 || exit 1   # no final file without the critic's pass
ffmpeg -nostdin -v error -y -i out/$1_picture.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest out/$2.mp4
ls -la out/$2.mp4 | awk '{print $5/1e6 " MB"}'; python3 tools/check_video.py out/$2.mp4
