#!/bin/bash
# r.sh NN times [pct spp]
cd "$(dirname "$0")"; RTHREADS=${RT:-1} /opt/bpy/bin/python shot$1.py -- still ${3:-35} ${4:-8} $2 2>&1 | grep -E "Error|error:|line [0-9]" | grep -v CUEW
cd ../renders/tmp/still; a=(); for x in ${2//,/ }; do a+=(-i shot$1_$(printf %.2f $x).png); done; n=${#a[@]}; n=$((n/2)); ffmpeg -v error -y "${a[@]}" -filter_complex "hstack=inputs=$n,scale='min(1600,iw)':-2" -q:v 3 /tmp/claude-0/s/895972689158/scratchpad/r1/j$1.jpg; cp /tmp/claude-0/s/895972689158/scratchpad/r1/j$1.jpg /tmp/claude-0/s/895972689158/scratchpad/r1/j$1_${5:-x}.jpg
