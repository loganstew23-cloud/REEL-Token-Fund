#!/usr/bin/env python3
"""Extra CC0 Poly Haven textures for this video, into the shared skill/blender/assets (run the skill's fetch_assets.py too)."""
import json, os, urllib.request
op = urllib.request.build_opener(); op.addheaders = [('User-Agent', 'shorts-asset-fetch/1.0')]
OUT = os.environ.get('SHORTS_ASSETS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender', 'assets'))
TEX = ['aerial_grass_rock', 'rocky_terrain_02', 'brown_mud_02', 'plastered_wall_04', 'roof_tiles_14', 'wood_planks_grey', 'snow_field_aerial', 'wooden_planks']
for t in TEX:
    files = json.load(op.open(f'https://api.polyhaven.com/files/{t}'))
    for m, key in [('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')]:
        dst = os.path.join(OUT, f'{t}_{key}.jpg')
        if m in files and not os.path.exists(dst):
            with op.open(files[m]['1k']['jpg']['url']) as r, open(dst, 'wb') as f: f.write(r.read())
    print('tex', t)
