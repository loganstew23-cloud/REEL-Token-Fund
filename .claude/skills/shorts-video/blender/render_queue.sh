#!/bin/bash
# Resumable anim render queue for a Short: bash render_queue.sh out/<slug> [shots...]   env: PCT=60 SPP=12 WORKERS=4 FPS=24 (12 = old on-twos)
# 4 single-thread Blender processes share each shot (placeholders split the frames); loops a shot until every frame is a
# real file (a killed worker leaves an empty placeholder). Re-run after any restart: finished frames are skipped.
V=$(cd "$1" && pwd); shift; B=$V/blender; LOG=$V/renders/tmp/queue.log; mkdir -p $V/renders/tmp
SHOTS=${@:-$(ls $B | sed -n 's/^shot\([0-9][0-9]\)\.py$/\1/p')}
cd $B
for n in $SHOTS; do
  NF=$(python3 -c "import json;print(round(json.load(open('$V/shots.json'))[int('$n')-1]['len']*12)*(2 if int('${FPS:-24}')==24 else 1)+(1 if int('${FPS:-24}')==24 else 0))")
  for pass in 1 2 3; do
    d=$V/renders/tmp/shot$n; mkdir -p $d; find $d -name 'f_*.jpg' -size 0 -delete
    have=$(find $d -name 'f_*.jpg' -size +0 | wc -l); [ "$have" -ge "$NF" ] && break
    echo "$(date -u +%H:%M) shot$n pass $pass ($have/$NF)" >> $LOG
    for w in $(seq ${WORKERS:-4}); do FPS=${FPS:-24} RTHREADS=1 /opt/bpy/bin/python shot$n.py -- anim ${PCT:-60} ${SPP:-12} > $V/renders/tmp/r_${n}_$w.log 2>&1 & sleep 20; done
    wait
  done
  echo "$(date -u +%H:%M) done shot$n $(find $V/renders/tmp/shot$n -name 'f_*.jpg' -size +0 | wc -l)/$NF" >> $LOG
done
echo "$(date -u +%H:%M) ALL DONE" >> $LOG
