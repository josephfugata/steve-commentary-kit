#!/usr/bin/env bash
# Contact sheets of a rendered video, 2 pictures a second with their time: bash tools/sheets.sh out/d61r_picture.mp4 out/sheets [pictures per second, 2]
. tools/env.sh; F=${1:?which video}; O=${2:?which folder}; R=${3:-2}; mkdir -p "$O"
"$PYX" tools/sheet.py "$F" "$O/sheet_%03d.jpg" --vf "fps=$R,scale=480:-2"
