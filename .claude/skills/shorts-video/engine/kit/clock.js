// Clock kit (from "The Day Keeps Restarting"): ornate clock faces with real hands, brass gears, and a detailed
// town clock tower (stone shaft, pilasters, ledges, 4 faces, open belfry with a swinging bell, copper spire) plus
// its interior (shaft with ladders, landings, wall gears, pendulum, light beams).
//   const f = makeClockFace(T, { r: 4 }); f.set(15, 7);       // 3:07 -> hands
//   const g = makeGear(T, { r: 2, teeth: 28 }); g.rotation.z = t * 0.4;
//   const tw = makeClockTower(T, { w: 10, h: 58 }); tw.faces[0].set(h, m); tw.bell.rotation.z = swing;
//   const sh = makeTowerShaft(T, { w: 8, h: 34 }); sh.update(t);
import { toon, outline } from './toon.js';

const rng = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
function tex(T, w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...rep); } return t; }

// ---------- face ----------
export function faceTexture(T, { ivory = '#f6eedb', ink = '#1d1a17', gold = '#c99a3c' } = {}) {
  return tex(T, 1024, 1024, (x, w) => { const c = w / 2; x.translate(c, c);
    const g = x.createRadialGradient(0, 0, 60, 0, 0, c); g.addColorStop(0, '#fffaf0'); g.addColorStop(0.75, ivory); g.addColorStop(1, '#dccfae'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, c, 0, 7); x.fill();
    x.lineWidth = 34; x.strokeStyle = ink; x.beginPath(); x.arc(0, 0, c - 17, 0, 7); x.stroke(); x.lineWidth = 8; x.strokeStyle = gold; x.beginPath(); x.arc(0, 0, c - 40, 0, 7); x.stroke();
    x.lineWidth = 4; x.strokeStyle = ink; x.beginPath(); x.arc(0, 0, c - 70, 0, 7); x.stroke(); x.beginPath(); x.arc(0, 0, c - 120, 0, 7); x.stroke();
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, big = i % 5 === 0; x.save(); x.rotate(a); x.fillStyle = ink; x.fillRect(-(big ? 7 : 3), -(c - 70), big ? 14 : 6, big ? 48 : 26); x.restore(); }
    const R = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']; x.fillStyle = ink; x.font = '700 86px Georgia, "Times New Roman", serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    R.forEach((s, i) => { const a = i / 12 * Math.PI * 2; x.save(); x.rotate(a); x.translate(0, -(c - 190)); x.fillText(s, 0, 0); x.restore(); });
    x.strokeStyle = gold; x.lineWidth = 6; for (let k = 0; k < 8; k++) { x.save(); x.rotate(k / 8 * Math.PI * 2); x.beginPath(); x.moveTo(0, -60); x.bezierCurveTo(40, -110, 70, -150, 0, -230); x.bezierCurveTo(-70, -150, -40, -110, 0, -60); x.stroke(); x.restore(); }
    x.fillStyle = gold; x.beginPath(); x.arc(0, 0, 44, 0, 7); x.fill(); });
}
function handShape(T, len, wid, kind) { const s = new T.Shape(); const tail = -len * 0.2;
  s.moveTo(-wid * 0.35, tail); s.lineTo(-wid * 0.5, 0); s.lineTo(-wid * 0.32, len * 0.62);
  if (kind === 'spade') { s.bezierCurveTo(-wid * 1.6, len * 0.7, -wid * 1.2, len * 0.9, 0, len); s.bezierCurveTo(wid * 1.2, len * 0.9, wid * 1.6, len * 0.7, wid * 0.32, len * 0.62); }
  else { s.lineTo(-wid * 1.3, len * 0.82); s.lineTo(0, len); s.lineTo(wid * 1.3, len * 0.82); s.lineTo(wid * 0.32, len * 0.62); }
  s.lineTo(wid * 0.5, 0); s.lineTo(wid * 0.35, tail); s.lineTo(-wid * 0.35, tail); return s; }
export function makeClockFace(T, { r = 1, depth, mat, handCol = '#141416', frame = true, glow = 0, handDepth } = {}) {
  const g = new T.Group(); const d = depth ?? r * 0.05;
  const face = new T.Mesh(new T.CircleGeometry(r, 72), mat ?? toon(T, '#ffffff', { map: faceTexture(T), emissive: '#fff3d8', emissiveIntensity: glow })); g.add(face);
  if (frame) { const ring = new T.Mesh(new T.TorusGeometry(r * 1.02, r * 0.055, 12, 96), toon(T, '#2a2622')); ring.position.z = d * 0.4; outline(T, ring, r * 0.012); g.add(ring);
    const ring2 = new T.Mesh(new T.TorusGeometry(r * 1.1, r * 0.03, 10, 96), toon(T, '#c99a3c')); ring2.position.z = d * 0.2; g.add(ring2); }
  const hm = toon(T, handCol); const hd = handDepth ?? d * 0.6; const mk = (len, wid, kind, z) => { const geo = new T.ExtrudeGeometry(handShape(T, len, wid, kind), { depth: hd, bevelEnabled: false }); const p = new T.Group(); const m = new T.Mesh(geo, hm); m.castShadow = true; outline(T, m, r * 0.008, '#000'); p.add(m); p.position.z = z; g.add(p); return p; };
  const mz = handDepth ? d * 0.5 + hd + 0.03 : d * 1.3; const hour = mk(r * 0.52, r * 0.07, 'spade', d * 0.5), minute = mk(r * 0.82, r * 0.045, 'arrow', mz);
  const boss = new T.Mesh(new T.CylinderGeometry(r * 0.07, r * 0.07, mz + hd + d * 0.4, 24).rotateX(Math.PI / 2), toon(T, '#c99a3c')); boss.position.z = (mz + hd + d * 0.4) / 2; outline(T, boss, r * 0.008); g.add(boss);
  const st = { g, face, hour, minute, handDepth: hd, minuteZ: mz, minuteLen: r * 0.82, minuteWid: r * 0.045,
    // point on the minute hand's upper edge at fraction f of its length (face-local), for things perching on it
    perch(f = 0.6) { const a = minute.rotation.z, ux = -Math.sin(a), uy = Math.cos(a); let nx = -uy, ny = ux; if (ny < 0) { nx = -nx; ny = -ny; } const L = r * 0.82 * f, hw = r * 0.045 * 0.36; return [ux * L + nx * hw, uy * L + ny * hw, mz + hd / 2]; },
    // h in 0..24 (or minutes since midnight when m omitted), m minutes (fractions ok)
    set(h, m) { if (m == null) { m = h % 60; h = Math.floor(h / 60); } const mm = m / 60; minute.rotation.z = -mm * Math.PI * 2; hour.rotation.z = -((h % 12) + mm) / 12 * Math.PI * 2; } };
  st.set(3, 7); return st;
}

// ---------- gear ----------
export function makeGear(T, { r = 1, teeth = 24, thick, hole = 0.16, spokes = 5, col = '#c9973a', edge } = {}) {
  const th = thick ?? r * 0.16, s = new T.Shape(); const ro = r, ri = r * (1 - 1.6 / teeth * 2.2); const n = teeth * 4;
  for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, q = i % 4, rr = q === 1 || q === 2 ? ro : ri; const p = [Math.cos(a) * rr, Math.sin(a) * rr]; i ? s.lineTo(...p) : s.moveTo(...p); }
  const rim = ri * 0.78, hub = r * 0.22; // cut-outs between spokes
  for (let k = 0; k < spokes; k++) { const a0 = k / spokes * Math.PI * 2 + 0.22, a1 = (k + 1) / spokes * Math.PI * 2 - 0.22; const h = new T.Path(); h.absarc(0, 0, rim, a0, a1, false); h.absarc(0, 0, hub * 1.6, a1 - 0.08, a0 + 0.08, true); s.holes.push(h); }
  const hp = new T.Path(); hp.absarc(0, 0, r * hole * 0.6, 0, Math.PI * 2, true); s.holes.push(hp);
  const geo = new T.ExtrudeGeometry(s, { depth: th, bevelEnabled: true, bevelSize: th * 0.12, bevelThickness: th * 0.12, bevelSegments: 1, curveSegments: 6 }); geo.translate(0, 0, -th / 2);
  const m = new T.Mesh(geo, toon(T, col)); m.castShadow = true; m.receiveShadow = true; outline(T, m, edge ?? r * 0.012);
  const axle = new T.Mesh(new T.CylinderGeometry(r * hole * 0.55, r * hole * 0.55, th * 3, 16).rotateX(Math.PI / 2), toon(T, '#4a4c52')); outline(T, axle, r * 0.008); m.add(axle);
  return m;
}

// ---------- tower ----------
function stoneTex(T, base = '#d9c9a8', rep = [1, 1]) {
  return tex(T, 512, 512, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h); const bh = 32; for (let r = 0; r < h / bh; r++) { const off = r % 2 ? 0 : 48; for (let c = -1; c < w / 96 + 1; c++) {
      const v = (rng(r, c) - 0.5) * 26; x.fillStyle = `rgb(${217 + v},${201 + v},${168 + v * 0.8})`; x.fillRect(c * 96 + off + 2, r * bh + 2, 92, bh - 4);
      x.fillStyle = 'rgba(120,96,70,0.10)'; x.fillRect(c * 96 + off + 2, r * bh + bh - 8, 92, 6); } }
    x.fillStyle = 'rgba(90,70,50,0.35)'; for (let r = 0; r <= h / bh; r++) x.fillRect(0, r * bh - 1, w, 3); }, rep);
}
export function makeClockTower(T, { w = 10, h = 58, faceR, stone = '#ffffff', roof = '#5fa08a' } = {}) {
  const g = new T.Group(); const fr = faceR ?? w * 0.38; const st = toon(T, stone, { map: stoneTex(T, '#d9c9a8', [w / 4, h / 4]) }); const trimM = toon(T, '#efe3c8'), darkM = toon(T, '#3a3230'), roofM = toon(T, roof), goldM = toon(T, '#d4a646', { emissive: '#5a3a00', emissiveIntensity: 0.2 });
  const box = (bw, bh, bd, y, m = st, ink = 0.04) => { const b = new T.Mesh(new T.BoxGeometry(bw, bh, bd), m); b.position.y = y + bh / 2; b.castShadow = true; b.receiveShadow = true; if (ink) outline(T, b, ink); g.add(b); return b; };
  // base podium with arched door, shaft, corner pilasters, string courses
  box(w * 1.35, 4, w * 1.35, 0); box(w * 1.45, 0.5, w * 1.45, 4, trimM);
  const door = new T.Mesh(new T.CylinderGeometry(1.3, 1.3, 0.3, 24, 1, false, 0, Math.PI).rotateX(Math.PI / 2).rotateZ(Math.PI / 2), darkM); door.position.set(0, 2.6, w * 0.675 + 0.05); g.add(door); const db = box(2.6, 2.6, 0.3, 0, darkM, 0.02); db.position.z = w * 0.675 + 0.05;
  const clockY = h * 0.78; box(w, clockY - 4.5, w, 4.5);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const p = box(w * 0.14, clockY - 4.5, w * 0.14, 4.5, trimM, 0.03); p.position.x = sx * w * 0.5; p.position.z = sz * w * 0.5; }
  for (let y = 12; y < clockY - 2; y += 11) box(w * 1.06, 0.45, w * 1.06, y, trimM);
  // tall slit windows up the shaft
  const winM = toon(T, '#2a3448', { emissive: '#1a2234', emissiveIntensity: 0.3 }); for (let y = 8; y < clockY - 6; y += 11) for (let s = 0; s < 4; s++) { const wn = new T.Mesh(new T.BoxGeometry(0.9, 3.2, 0.2), winM); const a = s * Math.PI / 2; wn.position.set(Math.sin(a) * (w / 2 + 0.02), y + 1.8, Math.cos(a) * (w / 2 + 0.02)); wn.rotation.y = a; g.add(wn); }
  // clock stage: wider block with a face on each side, ornate frame, ledge (walkable) + hatch on the front
  const cs = box(w * 1.12, w * 1.1, w * 1.12, clockY); box(w * 1.2, 0.6, w * 1.2, clockY - 0.3, trimM); box(w * 1.22, 0.7, w * 1.22, clockY + w * 1.1, trimM);
  const faceY = clockY + w * 0.55; const faces = [];
  for (let s = 0; s < 4; s++) { const a = s * Math.PI / 2; const f = makeClockFace(T, { r: fr, glow: 0.12, handDepth: 0.34 }); f.g.position.set(Math.sin(a) * (w * 0.56 + 0.06), faceY, Math.cos(a) * (w * 0.56 + 0.06)); f.g.rotation.y = a; g.add(f.g); faces.push(f);
    const fr2 = new T.Mesh(new T.TorusGeometry(fr * 1.2, fr * 0.08, 8, 64), trimM); fr2.position.copy(f.g.position).multiplyScalar(1).addScaledVector(new T.Vector3(Math.sin(a), 0, Math.cos(a)), -0.02); fr2.rotation.y = a; outline(T, fr2, 0.04); g.add(fr2); }
  const ledgeY = clockY - 0.3, ledge = new T.Mesh(new T.BoxGeometry(w * 1.3, 0.35, 2.2), trimM); ledge.position.set(0, ledgeY + 0.6, w * 0.56 + 1.0); ledge.castShadow = ledge.receiveShadow = true; outline(T, ledge, 0.04); g.add(ledge);
  const rail = []; for (let i = 0; i <= 16; i++) { const b = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 0.9, 8), darkM); b.position.set(-w * 0.64 + i * w * 0.08, ledgeY + 1.2, w * 0.56 + 2.0); g.add(b); rail.push(b); }
  const top = new T.Mesh(new T.BoxGeometry(w * 1.3, 0.1, 0.1), darkM); top.position.set(0, ledgeY + 1.65, w * 0.56 + 2.0); g.add(top);
  const hatch = new T.Group(); hatch.position.set(-w * 0.42, ledgeY + 0.78, w * 0.56 + 0.02); g.add(hatch); const hd = new T.Mesh(new T.BoxGeometry(1.3, 2.0, 0.12).translate(0.65, 1.0, 0), toon(T, '#6a4a32')); outline(T, hd, 0.03); hatch.add(hd);
  // belfry: 4 corner piers, open arches, bell, cornice
  const by = clockY + w * 1.1 + 0.7, bh = w * 0.75; for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const p = box(w * 0.2, bh, w * 0.2, by, st, 0.03); p.position.set(sx * w * 0.42, p.position.y, sz * w * 0.42); }
  box(w * 1.02, 0.6, w * 1.02, by + bh, trimM); const bell = new T.Group(); bell.position.set(0, by + bh - 0.3, 0); g.add(bell);
  const bellGeo = new T.LatheGeometry([[0, -2.2], [1.5, -2.25], [1.45, -2.0], [1.1, -1.2], [0.95, -0.4], [0.7, -0.05], [0, 0]].map(([a, b]) => new T.Vector2(a * w / 10, b * w / 10)), 32);
  const bm = new T.Mesh(bellGeo, goldM); bm.castShadow = true; outline(T, bm, 0.04); bell.add(bm);
  const floor = box(w * 0.9, 0.3, w * 0.9, by, darkM, 0);
  // spire: copper pyramid + small dormers + gold finial
  const sp = new T.Mesh(new T.ConeGeometry(w * 0.78, h * 0.32, 4, 1).rotateY(Math.PI / 4), roofM); sp.position.y = by + bh + 0.6 + h * 0.16; sp.castShadow = true; outline(T, sp, 0.06); g.add(sp);
  const fin = new T.Mesh(new T.CylinderGeometry(0.06, 0.12, 3, 8), goldM); fin.position.y = by + bh + 0.6 + h * 0.32 + 1.4; g.add(fin); const ball = new T.Mesh(new T.SphereGeometry(0.35, 16, 12), goldM); ball.position.y = fin.position.y - 0.4; outline(T, ball, 0.03); g.add(ball);
  return { g, faces, front: faces[0], bell, hatch, faceY, faceZ: w * 0.56 + 0.06, faceR: fr, ledgeY: ledgeY + 0.78, ledgeZ: w * 0.56 + 1.0, top: fin.position.y };
}

// ---------- interior shaft: climbable ladders, landings, wall gears, pendulum, beams, dust ----------
export function makeTowerShaft(T, { w = 8, h = 34 } = {}) {
  const g = new T.Group(); const wallM = toon(T, '#ffffff', { map: stoneTex(T, '#b9a888', [w / 4, h / 4]), side: T.BackSide });
  const shell = new T.Mesh(new T.BoxGeometry(w, h, w), wallM); shell.position.y = h / 2; shell.receiveShadow = true; g.add(shell);
  const wood = toon(T, '#8a5a36'), iron = toon(T, '#4a4c52');
  // zig-zag ladders between landings on alternating walls
  const lands = []; for (let i = 1; i * 6 < h; i++) { const y = i * 6, side = i % 2 ? 1 : -1; const l = new T.Mesh(new T.BoxGeometry(w * 0.45, 0.2, w * 0.4), wood); l.position.set(side * w * 0.27, y, -w * 0.3); l.castShadow = l.receiveShadow = true; outline(T, l, 0.03); g.add(l); lands.push(l); }
  const ladders = []; for (let i = 0; i * 6 < h - 6; i++) { const side = i % 2 ? 1 : -1, y0 = i * 6, x = -side * w * 0.2; const lg = new T.Group(); lg.position.set(x, y0, -w * 0.42); g.add(lg);
    for (const s of [-0.32, 0.32]) { const r = new T.Mesh(new T.BoxGeometry(0.09, 6.4, 0.09), wood); r.position.set(s, 3.2, 0); outline(T, r, 0.015); lg.add(r); }
    for (let k = 0; k < 16; k++) { const ru = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.64, 6).rotateZ(Math.PI / 2), wood); ru.position.set(0, 0.3 + k * 0.38, 0); lg.add(ru); } ladders.push(lg); }
  // big gears on the walls + a gear train high up
  const gears = []; const add = (r, teeth, p, rotY, speed, col) => { const m = makeGear(T, { r, teeth, col }); m.position.set(...p); m.rotation.y = rotY; g.add(m); gears.push({ m, speed }); return m; };
  add(2.4, 36, [w / 2 - 0.25, 9, 0.8], Math.PI / 2, 0.35); add(1.3, 20, [w / 2 - 0.25, 11.9, -1.4], Math.PI / 2, -0.646, '#b8863a');
  add(2.8, 40, [-w / 2 + 0.25, 17, 0.5], Math.PI / 2, -0.25); add(1.5, 22, [-w / 2 + 0.25, 20.7, -1.6], Math.PI / 2, 0.455, '#d6a85a');
  add(3.2, 48, [0.5, h - 5, -w / 2 + 0.25], 0, 0.2); add(1.6, 24, [-3.4, h - 3.0, -w / 2 + 0.25], 0, -0.4, '#b8863a'); add(1.1, 16, [2.6, 24, w / 2 - 0.4], 0, 0.6, '#d6a85a');
  // central drive rod + pendulum
  const rod = new T.Mesh(new T.CylinderGeometry(0.08, 0.08, h - 2, 10), iron); rod.position.set(0.9, h / 2 + 1, 0.9); g.add(rod);
  const pend = new T.Group(); pend.position.set(-0.6, h - 4, 1.2); g.add(pend); const pr = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 12, 8).translate(0, -6, 0), iron); pend.add(pr);
  const bob = new T.Mesh(new T.CylinderGeometry(0.9, 0.9, 0.25, 32).rotateX(Math.PI / 2), toon(T, '#d4a646')); bob.position.y = -12; outline(T, bob, 0.03); pend.add(bob);
  // light beams through slits + dust motes
  const beamM = new T.MeshBasicMaterial({ color: '#ffe8b0', transparent: true, opacity: 0.12, depthWrite: false, blending: T.AdditiveBlending });
  for (let i = 0; i < 4; i++) { const b = new T.Mesh(new T.CylinderGeometry(0.35, 1.4, w * 1.3, 12, 1, true), beamM); b.position.set((rng(i, 1) - 0.5) * 2, 7 + i * 7, 0); b.rotation.set(0.25, 0, Math.PI / 2 - 0.45); g.add(b); }
  const dn = 500, dp = new Float32Array(dn * 3); for (let i = 0; i < dn; i++) dp.set([(rng(i, 2) - 0.5) * w * 0.9, rng(i, 3) * h, (rng(i, 4) - 0.5) * w * 0.9], i * 3);
  const dg = new T.BufferGeometry(); dg.setAttribute('position', new T.BufferAttribute(dp, 3)); const dust = new T.Points(dg, new T.PointsMaterial({ color: '#fff2cf', size: 0.05, transparent: true, opacity: 0.7, depthWrite: false })); g.add(dust);
  const lamp = new T.PointLight('#ffd9a0', 30, 18, 1.6); lamp.position.set(0, 14, 1); g.add(lamp); const lamp2 = new T.PointLight('#ffd9a0', 30, 18, 1.6); lamp2.position.set(0, 27, 1); g.add(lamp2);
  return { g, gears, pend, ladders, lands, dust, h, w,
    update(t) { gears.forEach(({ m, speed }) => (m.rotation.z = t * speed)); pend.rotation.z = Math.sin(t * 2.2) * 0.22; dust.rotation.y = t * 0.03; dust.position.y = Math.sin(t * 0.2) * 0.3; } };
}
