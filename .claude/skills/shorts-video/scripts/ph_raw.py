#!/usr/bin/env python3
"""Full-quality Poly Haven (CC0) files for realistic Blender scenes, side by side, into ~/.cache/ph (not in git; every machine runs it once).
  ph_raw.py [--res 1k] model:<id> ... tex:<id> ... hdri:<id> ...
models -> <id>/<id>.gltf + textures · tex -> tex/<id>_{diff,nor,rough}.jpg · hdri -> hdri/<id>.hdr. Load with bpy.ops.import_scene.gltf (no Blender conversion step needed)."""
import json, os, sys, urllib.request, concurrent.futures as cf
OUT = os.path.expanduser('~/.cache/ph'); a = sys.argv[1:]; res = a[a.index('--res') + 1] if '--res' in a else '1k'
def get(u, dst=None):
    if dst and os.path.exists(dst): return
    d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'shorts-asset-fetch/1.0'}), timeout=120).read()
    if not dst: return json.loads(d)
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst + '.part', 'wb').write(d); os.replace(dst + '.part', dst)
def jobs(spec):
    kind, i = spec.split(':'); f = get('https://api.polyhaven.com/files/' + i)
    if kind == 'model':
        g = f['gltf'][res]['gltf']; d = os.path.join(OUT, i)
        return [(g['url'], f'{d}/{i}.gltf')] + [(v['url'], f'{d}/{p}') for p, v in g.get('include', {}).items() if '..' not in p]
    if kind == 'tex':
        r = '2k'; return [(f[k][r]['jpg']['url'], f'{OUT}/tex/{i}_{n}.jpg') for k, n in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')) if k in f]
    return [(f['hdri']['2k']['hdr']['url'], f'{OUT}/hdri/{i}.hdr')]
with cf.ThreadPoolExecutor(12) as ex:
    J = [j for l in ex.map(jobs, [x for x in a if ':' in x]) for j in l]; list(ex.map(lambda j: get(*j), J)); print(len(J), 'files in', OUT)
