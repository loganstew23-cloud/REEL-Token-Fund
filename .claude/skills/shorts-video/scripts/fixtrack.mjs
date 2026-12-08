// Fix clips whose root/hip bone is keyed in a different frame than the others (e.g. a cow whose idle clips stand it on its
// tail while its attack clip is upright): rotates that bone's rotation + translation keys in place inside the GLB.
//   node scripts/fixtrack.mjs <model> <boneName> <clipRegex> --rotx 90 [--roty 0] [--rotz 0] [--rotonly]
// --rotonly: leave translation keys alone (when the bone's translation already matches across clips).
// Find the bone/angle first: compare the bone's first keys across clips (rotation quats, translation) and vet with clipsheet.mjs.
import fs from 'fs'; import path from 'path';
const [model, bone, rx] = process.argv.slice(2), a = process.argv.slice(2); const opt = (k) => (a.includes(k) ? +a[a.indexOf(k) + 1] * Math.PI / 180 : 0);
const file = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'assets/models', `${model}.glb`); const b = fs.readFileSync(file);
const n = b.readUInt32LE(12); const j = JSON.parse(b.slice(20, 20 + n)); const bin = b.slice(20 + n + 8); const re = new RegExp(rx);
const qmul = (p, q) => [p[3] * q[0] + p[0] * q[3] + p[1] * q[2] - p[2] * q[1], p[3] * q[1] - p[0] * q[2] + p[1] * q[3] + p[2] * q[0], p[3] * q[2] + p[0] * q[1] - p[1] * q[0] + p[2] * q[3], p[3] * q[3] - p[0] * q[0] - p[1] * q[1] - p[2] * q[2]];
const ex = opt('--rotx'), ey = opt('--roty'), ez = opt('--rotz'); const Q = qmul(qmul([0, 0, Math.sin(ez / 2), Math.cos(ez / 2)], [0, Math.sin(ey / 2), 0, Math.cos(ey / 2)]), [Math.sin(ex / 2), 0, 0, Math.cos(ex / 2)]);
const rotv = (v) => { const r = qmul(qmul(Q, [v[0], v[1], v[2], 0]), [-Q[0], -Q[1], -Q[2], Q[3]]); return r.slice(0, 3); };
const view = (i) => { const ac = j.accessors[i], bv = j.bufferViews[ac.bufferView]; const k = { VEC3: 3, VEC4: 4 }[ac.type]; if (ac.componentType !== 5126) throw new Error('quantized track: not supported'); return new Float32Array(bin.buffer, bin.byteOffset + (bv.byteOffset || 0) + (ac.byteOffset || 0), ac.count * k); };
const done = new Set(); let nC = 0;
for (const an of j.animations.filter((x) => re.test(x.name))) { nC++; for (const c of an.channels) { if (j.nodes[c.target.node].name !== bone) continue; const acc = an.samplers[c.sampler].output; if (done.has(acc)) continue; done.add(acc); const v = view(acc);
  if (c.target.path === 'rotation') for (let i = 0; i < v.length; i += 4) v.set(qmul(Q, [v[i], v[i + 1], v[i + 2], v[i + 3]]), i);
  if (c.target.path === 'translation' && !a.includes('--rotonly')) for (let i = 0; i < v.length; i += 3) v.set(rotv([v[i], v[i + 1], v[i + 2]]), i); } }
fs.writeFileSync(file, b); console.log(`fixed ${bone} in ${nC} clips (${done.size} tracks)`);
