#!/bin/bash
# Render one slice of a shot at final quality, resumable: render_slice.sh out/<slug> <NN> <lo> <hi>   env PCT=75 SPP=16 (24 fps frame numbers, first is 2)
V=$(cd "$1" && pwd); N=$2; LO=$3; HI=$4; D=$V/renders/tmp/shot$N; mkdir -p "$D"; cd "$V/blender"
for pass in 1 2 3; do
  find "$D" -name 'f_*.jpg' -size 0 -delete; have=0; for i in $(seq $LO $HI); do [ -s "$D/f_$(printf %04d $i).jpg" ] && have=$((have+1)); done
  echo "shot$N $LO-$HI: $have/$((HI-LO+1))"; [ $have -ge $((HI-LO+1)) ] && exit 0
  for w in 1 2; do FRANGE=$LO-$HI FPS=24 RTHREADS=2 /opt/bpy/bin/python shot$N.py -- anim ${PCT:-75} ${SPP:-16} > "$V/renders/tmp/s_${N}_$w.log" 2>&1 & sleep 15; done; wait
done
