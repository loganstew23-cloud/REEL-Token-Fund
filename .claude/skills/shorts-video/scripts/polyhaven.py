#!/usr/bin/env python3
"""Free CC0 models from Poly Haven -> assets/models/<id>.glb (+ thumbs/<id>.png), converted with headless Blender.
usage: python3 scripts/polyhaven.py <id> [<id> ...] [--res 1k|2k] [--max 1024] [--tris 60000]   (auto-squeezed: Draco + colour-only textures)
       python3 scripts/polyhaven.py --search barrel ship palm
Needs: bash scripts/setup_blender.sh once per session (Blender + bpy 5.3 + Draco bridge); hosts api.polyhaven.com + dl.polyhaven.org allowed.
Use in a scene: import { loadModel } from '/engine/kit/models.js'; const crate = await loadModel(THREE, 'wooden_crate_01', { size: 1.2 });"""
import json, os, sys, shutil, subprocess, tempfile, urllib.request
op = urllib.request.build_opener(); op.addheaders = [('User-Agent', 'shorts-asset-fetch/1.0')]; urllib.request.install_opener(op)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'assets', 'models'); os.makedirs(os.path.join(OUT, 'thumbs'), exist_ok=True)
a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
res, mx, tris = opt('--res', '1k'), opt('--max', '1024'), opt('--tris', '60000'); skip = {res, mx, tris}
if '--search' in a:
    kw = [k.lower() for k in a[a.index('--search') + 1:]]; d = json.load(urllib.request.urlopen('https://api.polyhaven.com/assets?t=models'))
    for k, v in d.items():
        t = ' '.join([k.lower(), v['name'].lower()] + v.get('tags', []) + v.get('categories', []))
        if any(w in t for w in kw): print(f"{k:32s} {v['name']}  [{', '.join(v.get('categories', []))}]")
    sys.exit()
for i in [x for x in a if not x.startswith('--') and x not in skip]:
    dst = os.path.join(OUT, f'{i}.glb')
    if os.path.exists(dst): print('have', i); continue
    g = json.load(urllib.request.urlopen(f'https://api.polyhaven.com/files/{i}'))['gltf'][res]['gltf']; tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, os.path.basename(g['url'])); urllib.request.urlretrieve(g['url'], src)
    for p, v in g.get('include', {}).items():
        os.makedirs(os.path.join(tmp, os.path.dirname(p)), exist_ok=True); urllib.request.urlretrieve(v['url'], os.path.join(tmp, p))
    r = subprocess.run(['blender', '-b', '-noaudio', '--python', os.path.join(ROOT, 'scripts', 'blender_glb.py'), '--', src, dst, os.path.join(OUT, 'thumbs', f'{i}.png')], capture_output=True, text=True)
    if os.path.exists(dst) and os.path.exists('/opt/bpy/bin/python'):  # Draco + colour-only textures + triangle budget
        subprocess.run(['/opt/bpy/bin/python', os.path.join(ROOT, 'scripts', 'blender_squeeze.py'), '--', dst, dst, mx, tris], capture_output=True)
    shutil.rmtree(tmp); print('ok' if os.path.exists(dst) else 'FAILED', i, f'{os.path.getsize(dst) / 1e6:.1f} MB' if os.path.exists(dst) else r.stdout[-400:])
