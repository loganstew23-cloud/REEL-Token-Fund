#!/usr/bin/env python3
"""Hyper3D Rodin text-to-3D -> assets/models/<name>.glb (auto-squeezed). Uses paid credits: one call per model.
usage: python3 scripts/rodin.py "<prompt>" <name> [--tier Regular|Sketch] [--max 1024] [--tris 60000]
Auth: environment Network secret for hyperhuman.deemos.com (Authorization: Bearer <api key>); the proxy adds it."""
import json, os, subprocess, sys, time, urllib.request, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'assets', 'models'); os.makedirs(os.path.join(OUT, 'thumbs'), exist_ok=True)
API = 'https://hyperhuman.deemos.com/api/v2'; a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
prompt, name = a[0], a[1]; tier, mx, tris = opt('--tier', 'Regular'), opt('--max', '1024'), opt('--tris', '60000')
H = {'User-Agent': 'shorts-asset-fetch/1.0'}
def post(path, fields=None, js=None):
    if js is not None: req = urllib.request.Request(API + path, json.dumps(js).encode(), {**H, 'Content-Type': 'application/json'})
    else:
        b = uuid.uuid4().hex; body = ''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields.items()) + f'--{b}--\r\n'
        req = urllib.request.Request(API + path, body.encode(), {**H, 'Content-Type': f'multipart/form-data; boundary={b}'})
    return json.load(urllib.request.urlopen(req))
job = post('/rodin', {'prompt': prompt, 'tier': tier, 'geometry_file_format': 'glb', 'material': 'PBR'}); task, sub = job['uuid'], job['jobs']['subscription_key']
print('task', task)
while True:
    st = [j['status'] for j in post('/status', js={'subscription_key': sub})['jobs']]; print('status', st)
    if all(s == 'Done' for s in st): break
    if any(s == 'Failed' for s in st): sys.exit('Rodin job failed')
    time.sleep(8)
items = post('/download', js={'task_uuid': task})['list']; glb = next(i for i in items if i['name'].endswith('.glb'))
dst = os.path.join(OUT, f'{name}.glb'); urllib.request.urlretrieve(glb['url'], dst)
if os.path.exists('/opt/bpy/bin/python'):
    subprocess.run(['/opt/bpy/bin/python', os.path.join(ROOT, 'scripts', 'blender_squeeze.py'), '--', dst, dst, mx, tris], capture_output=True)
print('ok', name, f'{os.path.getsize(dst) / 1e6:.1f} MB')
