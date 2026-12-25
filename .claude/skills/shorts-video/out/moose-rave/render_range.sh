#!/bin/bash
# render_range.sh <lo> <hi> [lo hi ...]: final frames (75 %, 16 spp), 2 workers, resumable; ends with the count and any missing frame
cd "$(dirname "$0")/blender"; D=../renders/tmp/shot01; mkdir -p $D; rm -f $D/*.lock $D/*.png $D/*.jpg.*.jpg
while [ -n "$1" ]; do lo=$1; hi=$2; shift 2
  for pass in 1 2 3; do
    m=0; for i in $(seq $lo $hi); do [ -s $D/f_$(printf %04d $i).jpg ] || m=$((m+1)); done; [ $m = 0 ] && break
    for w in 1 2; do RTHREADS=$(( ($(nproc)+1)/2 )) /opt/bpy/bin/python show.py -- anim $lo-$hi 75 16 > /tmp/rr_$w.log 2>&1 & sleep 5; done; wait; rm -f $D/*.lock
  done
  for i in $(seq $lo $hi); do [ -s $D/f_$(printf %04d $i).jpg ] || echo "MISSING $i"; done; echo "range $lo-$hi finished"
done
ls $D/f_*.jpg | wc -l
