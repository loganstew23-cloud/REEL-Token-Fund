# Pigeon 02 status
2026-12-25: v1 SENT to the user (64.4 s, 29 shots, subtitles, no music). Waiting for the OK; then merge to main and archive the 8 render helpers (tag pigeon-02-render).
Redo a shot: change `blender/shotNN.py`, move its frames away, render, `blender/assemble.py` (re-encodes only that clip), `STYLE=slight CRF=20 scripts/subtitles.py`.
Machine setup: `bash scripts/pigeon_setup.sh snowy_park_01 meadow kloofendal_48d_partly_cloudy_puresky` + `python3 scripts/ph_raw.py --res 1k model:grass_medium_01 model:dandelion_01 model:tree_stump_01 model:Ukulele_01 tex:bark_willow_02`
