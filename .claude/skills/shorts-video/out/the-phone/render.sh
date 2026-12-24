#!/bin/bash
# Final frames of The Phone: bash render.sh "NN lo hi" ["NN lo hi" ...]   (24 fps frames from 1; resumable; does its own setup). Then prints DONE or MISSING per slice.
V=$(cd "$(dirname "$0")" && pwd); S=$(cd "$V/../.." && pwd); export PCT=${PCT:-100} SPP=${SPP:-20}
[ -x /opt/bpy/bin/python ] && /opt/bpy/bin/python -c 'import bpy, PIL' 2>/dev/null || { python3 -m venv /opt/bpy && /opt/bpy/bin/pip install -q bpy==5.3.0 pillow; }
cd "$S"; [ -d ~/.cache/ph/throw_pillows_01 ] || { python3 scripts/ph_raw.py --res 2k model:sofa_02; python3 scripts/ph_raw.py $(for m in television_02 modern_coffee_table_01 hanging_industrial_lamp modern_ceiling_lamp_01 wooden_stool_01 metal_toolbox trashbag cardboard_box_01 can_rusted modified_thermos classic_laptop potted_plant_04 alarm_clock_01 throw_pillows_01; do echo model:$m; done) $(for t in beige_wall_002 grey_plaster_03 concrete_wall_006 dark_wood laminate_floor_02 american_walnut_veneer angli_veneer; do echo tex:$t; done); } | tail -1
cd "$V/blender"
for q in "$@"; do set -- $q; N=$1; LO=$2; HI=$3; D=$V/renders/tmp/shot$N; mkdir -p "$D"
  for pass in 1 2 3 4; do
    find "$D" -name 'f_*.jpg' -size 0 -delete; rm -f "$D"/*.tmp.jpg; have=0; for i in $(seq $LO $HI); do [ -s "$D/f_$(printf %04d $i).jpg" ] && have=$((have+1)); done
    [ $have -ge $((HI-LO+1)) ] && break
    for w in 1 2; do FRANGE=$LO-$HI RTHREADS=2 /opt/bpy/bin/python shot$N.py -- anim $PCT $SPP > "$V/renders/tmp/r_${N}_$w.log" 2>&1 & sleep 8; done; wait
  done
  have=0; for i in $(seq $LO $HI); do [ -s "$D/f_$(printf %04d $i).jpg" ] && have=$((have+1)); done; [ $have -ge $((HI-LO+1)) ] && echo "DONE shot$N $LO-$HI" || echo "MISSING shot$N $LO-$HI $have"
done
