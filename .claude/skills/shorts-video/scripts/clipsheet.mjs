// Vet a rigged model before using it: node scripts/clipsheet.mjs <model> <outDir> [--size 2] [--yaw 1.571] [--flipx] [--rotx deg] [--rotz deg] [--every 0.25] [--clip name] [--loop]
// --yaw turns the model (default π/2: a +z-facing model faces screen-right, side-on); the yaw that makes it face right = its YAW entry minus π/2.
// Renders the model side-on next to a 1.95 m stick man (real-scale check) for every clip, sampled every N seconds,
// toon-shaded with ink exactly as the videos load it → <outDir>/sheet_<clip>.jpg. Use it to find loop windows, bad rigs,
// upside-down/tipped exports (try --rotx/--rotz, then bake with scripts/fixmodel.py), saddles/props to strip, and the yaw needed (the model should face screen-right).
import { execFileSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const args = process.argv.slice(2); const [model, out] = args; const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const rx = +opt('--rotx', 0) * Math.PI / 180, rz = +opt('--rotz', 0) * Math.PI / 180, yaw = +opt('--yaw', Math.PI / 2), size = +opt('--size', 2), every = +opt('--every', 0.25), flip = args.includes('--flipx'), only = opt('--clip', null);
const glb = fs.readFileSync(path.join(ROOT, 'assets/models', `${model}.glb`)); const j = JSON.parse(glb.slice(20, 20 + glb.readUInt32LE(12)).toString());
const clips = (j.animations || []).map((a, i) => ({ i, name: a.name || `clip${i}`, dur: Math.max(...a.samplers.map((s) => j.accessors[s.input].max?.[0] ?? 0)) })).filter((c) => !only || c.name === only);
const proj = fs.mkdtempSync(path.join(ROOT, 'out', '_clipsheet-')); fs.mkdirSync(out, { recursive: true });
try {
  for (const c of clips.length ? clips : [{ i: -1, name: 'static', dur: 1 }]) {
    const dur = Math.max(every, c.dur), ts = []; for (let t = 0; t < dur - 1e-6 && ts.length < 48; t += every) ts.push(+t.toFixed(3));
    fs.writeFileSync(path.join(proj, 'scenes.js'), `import * as THREE from 'three';
import { loadAnimated } from '/engine/kit/models.js'; import { toonRamp } from '/engine/kit/toon.js'; import { makeStickMan } from '/engine/kit/stickman.js';
export const duration = ${dur + 1}; export const vo = [];
export const shots = [{ start: 0, end: ${dur + 1}, move: 'static', fov: 30, from: { pos: [0, ${size * 0.45}, ${size * 3.7}], look: [0, ${size * 0.33}, 0] } }];
let A;
export async function setup({ scene, renderer }) { toonRamp(THREE, [0.34, 0.56, 0.8, 1.0]); renderer.toneMapping = THREE.NoToneMapping; scene.background = new THREE.Color('#9fc4e8');
  scene.add(new THREE.HemisphereLight('#ffffff', '#667', 1.4)); const d = new THREE.DirectionalLight('#fff2dd', 2.2); d.position.set(4, 8, 6); scene.add(d); scene.add(new THREE.GridHelper(20, 40));
  A = await loadAnimated(THREE, '${model}', { size: ${size}, toonify: true, fitClip: ${c.i < 0 ? 0 : c.i}, edge: 0.01 }); const W = new THREE.Group(), In = new THREE.Group(); In.add(A.g); In.rotation.set(${rx}, 0, ${rz}); W.add(In); scene.add(W);
  W.rotation.order = 'YXZ'; W.rotation.y = ${yaw}; if (${flip}) { W.rotation.x = Math.PI; } A.g.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(W, true); W.position.x -= (b.min.x + b.max.x) / 2; W.position.z -= (b.min.z + b.max.z) / 2; W.position.y -= b.min.y;
  const S = makeStickMan(THREE, { detail: true }); S.pose({ x: ${size * 0.42}, y: 0.9, z: ${-size * 0.6}, f: -1, wind: [0, 0, 0], flutter: 0 }, 0); scene.add(S.g); }
export function update(t) { if (${c.i} >= 0) A.play(${c.i}, t); }
`);
    const dir = path.join(out, c.name.replace(/[^\w.-]+/g, '_'));
    execFileSync('node', [path.join(ROOT, 'scripts/snap.mjs'), proj, dir, ...ts.map(String)], { stdio: ['ignore', 'ignore', 'inherit'] });
    if (args.includes('--loop')) { // best loop windows: pairs of sampled frames that look alike (min mean abs diff), at least 0.4 s apart
      try { console.log(execFileSync('python3', ['-c', `from PIL import Image\nimport numpy as np, glob, os\nfs=sorted(glob.glob('${dir}/f_*.jpg'),key=lambda f:float(os.path.basename(f)[2:-4]))\nA=[np.asarray(Image.open(f).convert('L').resize((270,480)),dtype=float) for f in fs];T=[float(os.path.basename(f)[2:-4]) for f in fs]\nb=sorted((np.abs(A[i]-A[j]).mean(),T[i],T[j]) for i in range(len(A)) for j in range(i+1,len(A)) if T[j]-T[i]>=0.4)[:5]\nprint('  loop candidates (diff, from, to):', ', '.join('%.3f %.2f→%.2f'%x for x in b))`]).toString().trim()); } catch (e) { console.log('  (loop check needs python3 + PIL + numpy)'); } }
    if (fs.existsSync(path.join(dir, 'sheet.jpg'))) fs.renameSync(path.join(dir, 'sheet.jpg'), path.join(out, `sheet_${path.basename(dir)}.jpg`));
    console.log(`${c.name}  ${c.dur.toFixed(2)}s  → ${path.join(out, `sheet_${path.basename(dir)}.jpg`)}`);
  }
} finally { fs.rmSync(proj, { recursive: true, force: true }); }
