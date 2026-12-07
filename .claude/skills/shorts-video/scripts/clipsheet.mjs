// Vet a rigged model before using it: node scripts/clipsheet.mjs <model> <outDir> [--size 2] [--flipx] [--every 0.25] [--clip name]
// Renders the model side-on next to a 1.95 m stick man (real-scale check) for every clip, sampled every N seconds,
// toon-shaded with ink exactly as the videos load it → <outDir>/sheet_<clip>.jpg. Use it to find loop windows, bad rigs,
// upside-down exports, saddles/props to strip, and the yaw needed (the model should face screen-right).
import { execFileSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const args = process.argv.slice(2); const [model, out] = args; const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const size = +opt('--size', 2), every = +opt('--every', 0.25), flip = args.includes('--flipx'), only = opt('--clip', null);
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
  A = await loadAnimated(THREE, '${model}', { size: ${size}, toonify: true, fitClip: ${c.i < 0 ? 0 : c.i}, edge: 0.01 }); const W = new THREE.Group(); W.add(A.g); scene.add(W);
  if (${flip}) { W.rotation.x = Math.PI; } A.g.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(W, true); W.position.x -= (b.min.x + b.max.x) / 2; W.position.z -= (b.min.z + b.max.z) / 2; W.position.y -= b.min.y;
  const S = makeStickMan(THREE, { detail: true }); S.pose({ x: ${size * 0.42}, y: 0.9, z: ${-size * 0.6}, f: -1, wind: [0, 0, 0], flutter: 0 }, 0); scene.add(S.g); }
export function update(t) { if (${c.i} >= 0) A.play(${c.i}, t); }
`);
    const dir = path.join(out, c.name.replace(/[^\w.-]+/g, '_'));
    execFileSync('node', [path.join(ROOT, 'scripts/snap.mjs'), proj, dir, ...ts.map(String)], { stdio: ['ignore', 'ignore', 'inherit'] });
    if (fs.existsSync(path.join(dir, 'sheet.jpg'))) fs.renameSync(path.join(dir, 'sheet.jpg'), path.join(out, `sheet_${path.basename(dir)}.jpg`));
    console.log(`${c.name}  ${c.dur.toFixed(2)}s  → ${path.join(out, `sheet_${path.basename(dir)}.jpg`)}`);
  }
} finally { fs.rmSync(proj, { recursive: true, force: true }); }
