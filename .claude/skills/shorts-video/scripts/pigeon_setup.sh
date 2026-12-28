#!/bin/bash
# PIGEON series, new machine: python parts, scans, 8k photo worlds. pigeon_setup.sh [hdri ...]   (default: the two of pigeon-01)
cd "$(dirname "$0")/.."; [ -x /opt/bpy/bin/python ] || bash scripts/setup_blender.sh
/opt/bpy/bin/python -m pip install -q shapely scipy scikit-image 2>&1 | grep -v notice
python3 scripts/ph_raw.py --res 1k model:street_lamp_01 model:utility_box_01 model:small_wooden_table_01 | tail -1
mkdir -p ~/.cache/ph/hdri
for h in ${@:-piazza_bologni stone_alley_02}; do f=~/.cache/ph/hdri/${h}_8k.hdr; [ -s $f ] || curl -sS --retry 4 -o $f https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/${h}_8k.hdr & done; wait; ls -la ~/.cache/ph ~/.cache/ph/hdri
