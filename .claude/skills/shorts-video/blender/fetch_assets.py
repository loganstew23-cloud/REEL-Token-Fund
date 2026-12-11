#!/usr/bin/env python3
"""Fetch the CC0 Poly Haven textures + HDRI the toolkit uses into blender/assets/ (not committed)."""
import json, os, urllib.request
op = urllib.request.build_opener(); op.addheaders = [('User-Agent', 'shorts-asset-fetch/1.0')]
OUT = os.environ.get('SHORTS_ASSETS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')); os.makedirs(OUT, exist_ok=True)
TEX = ['snow_02', 'rock_face_03', 'aerial_rocks_02', 'castle_wall_slates', 'grey_roof_tiles', 'cobblestone_floor_01',
       'clay_roof_tiles', 'plastered_wall_02', 'old_stone_wall', 'brushed_concrete', 'metal_plate', 'coated_pine']
HDRI = ['snowy_hillside_02', 'winter_sky']
def get(url, dst):
    if not os.path.exists(dst):
        with op.open(url) as r, open(dst, 'wb') as f: f.write(r.read())
for t in TEX:
    try: files = json.load(op.open(f'https://api.polyhaven.com/files/{t}'))
    except Exception as e: print('missing', t, e); continue
    for m, key in [('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')]:
        if m in files: get(files[m]['1k']['jpg']['url'], os.path.join(OUT, f'{t}_{key}.jpg'))
    print('tex', t)
for h in HDRI:
    files = json.load(op.open(f'https://api.polyhaven.com/files/{h}'))
    get(files['hdri']['2k']['hdr']['url'], os.path.join(OUT, f'{h}.hdr')); print('hdri', h)
