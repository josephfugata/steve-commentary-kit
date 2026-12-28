#!/usr/bin/env bash
# tools/ep_stills.sh COMPOSITION out/FOLDER <sec> <sec> ...  the check runs before node starts, or it would see its own job as heavy
bash tools/preflight.sh "$1 stills" --wait 2 || exit 1
nice -n 10 node tools/ep_stills.mjs "$@"
