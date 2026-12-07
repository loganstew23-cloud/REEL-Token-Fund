#!/usr/bin/env python3
"""Sketchfab models (downloadable, free licences) -> assets/models/<name>.glb, auto-squeezed like polyhaven.py.
usage: python3 scripts/sketchfab.py --search "pirate ship" [--max 10]
       python3 scripts/sketchfab.py <model-uid> <name> [--max 1024] [--tris 60000]
Auth: environment Network secret for api.sketchfab.com (Authorization: Token <api token>); the proxy adds it.
Check each model's licence (printed) and credit the author in the video description when it is CC-BY."""
import io, json, os, shutil, subprocess, sys, tempfile, urllib.request, zipfile
op = urllib.request.build_opener(); op.addheaders = [('User-Agent', 'shorts-asset-fetch/1.0')]; urllib.request.install_opener(op)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'assets', 'models'); os.makedirs(os.path.join(OUT, 'thumbs'), exist_ok=True)
API = 'https://api.sketchfab.com/v3'; a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
get = lambda u: json.load(urllib.request.urlopen(u))
if '--search' in a:
    q = urllib.request.quote(opt('--search', '')); n = int(opt('--max', '10'))
    for m in get(f'{API}/search?type=models&downloadable=true&q={q}&count={n}')['results'][:n]:
        print(f"{m['uid']}  {m['name'][:40]:40s}  {m.get('license', {}).get('label', '?'):20s}  by {m['user']['username']}  faces={m.get('faceCount')}")
    sys.exit()
uid, name = a[0], a[1]; mx, tris = opt('--max', '1024'), opt('--tris', '60000')
info = get(f'{API}/models/{uid}'); print('licence:', info.get('license', {}).get('label'), '| author:', info['user']['username'], '|', info['viewerUrl'])
dl = get(f'{API}/models/{uid}/download'); g = dl.get('glb') or dl.get('gltf'); tmp = tempfile.mkdtemp()
data = urllib.request.urlopen(g['url']).read()
if 'glb' in dl: src = os.path.join(tmp, 'm.glb'); open(src, 'wb').write(data)
else: zipfile.ZipFile(io.BytesIO(data)).extractall(tmp); src = next(os.path.join(r, f) for r, _, fs in os.walk(tmp) for f in fs if f.endswith('.gltf'))
dst = os.path.join(OUT, f'{name}.glb')
subprocess.run(['blender', '-b', '-noaudio', '--python', os.path.join(ROOT, 'scripts', 'blender_glb.py'), '--', src, dst, os.path.join(OUT, 'thumbs', f'{name}.png')], capture_output=True)
if os.path.exists(dst) and os.path.exists('/opt/bpy/bin/python'):
    subprocess.run(['/opt/bpy/bin/python', os.path.join(ROOT, 'scripts', 'blender_squeeze.py'), '--', dst, dst, mx, tris], capture_output=True)
shutil.rmtree(tmp); print('ok' if os.path.exists(dst) else 'FAILED', name, f'{os.path.getsize(dst) / 1e6:.1f} MB' if os.path.exists(dst) else '')
