#!/usr/bin/env bash
# raw mix -> -14 LUFS, true peak under -1 dBTP: gain, then a 4x-oversampled limiter
. tools/env.sh
I=$(ffmpeg -nostdin -hide_banner -i out/raw_mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
G=$(python3 -c "print(round(-13.7-($I),2))")
ffmpeg -nostdin -v error -y -i out/raw_mix.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.77:attack=2:release=60:level=false,aresample=48000" -c:a pcm_s24le out/mix.wav
echo "raw $I LUFS, gain $G dB"; ffmpeg -nostdin -hide_banner -i out/mix.wav -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:|LRA:"
