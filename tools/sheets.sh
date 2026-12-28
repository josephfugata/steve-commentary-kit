#!/usr/bin/env bash
# Contact sheets of a rendered video, 2 pictures a second with their time: bash tools/sheets.sh out/d61r_picture.mp4 out/sheets [pictures per second, 2]
. tools/env.sh; F=${1:?which video}; O=${2:?which folder}; R=${3:-2}; mkdir -p "$O"
MSYS2_ARG_CONV_EXCL='*' ffmpeg -nostdin -v error -y -i "$F" -vf "fps=$R,scale=480:-2,drawtext=fontfile='$FONT':text='%{pts\:hms}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.7,tile=4x6:padding=3" -q:v 4 "$O/sheet_%03d.jpg" && ls "$O"/sheet_*.jpg | wc -l
