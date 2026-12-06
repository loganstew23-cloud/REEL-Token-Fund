// Detailed toon ant (L9). Body length ≈ 1 unit before scaling (g.scale). Head points +x, up +y.
//   const a = makeAnt(T, { color, dark }); scene.add(a.g); a.pose(t, { walk, rear, splay, sag, mand, look, antTap, tilt })
//   walk: gait speed (0 = still); rear: 0..1 rears up on the hind legs; splay: 0..1 legs buckle outward (collapse);
//   mand: mandible open 0..1; look: [yaw, pitch] of the head; antTap: swings the right antenna down.
//   a.ground(): lowest contact (feet / belly) relative to g.position.y — set g.position.y = floor - a.ground().
//   a.tipL: right antenna tip (Object3D). a.mats: all materials (for x-ray fades).
// Detail: chitin micro-texture, faceted compound eyes, ocelli, clypeus, pronotum/propodeum plates with spines,
// two-node waist, overlapping gaster tergites with sheen, smooth 11-segment clubbed antennae, toothed mandibles + palps,
// tibial spurs, 5 tarsi + twin claws, setae all over.
import { toon, outline } from './toon.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const R = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
function chitinTex(T, col, dark, stripes = 0) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d');
  x.fillStyle = col; x.fillRect(0, 0, 512, 256);
  const vg = x.createLinearGradient(0, 0, 0, 256); vg.addColorStop(0, 'rgba(255,190,150,0.10)'); vg.addColorStop(0.5, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.22)'); x.fillStyle = vg; x.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 260; i++) { const r = 6 + R(i, 5) * 22; const gg = x.createRadialGradient(R(i, 3) * 512, R(i, 4) * 256, 0, R(i, 3) * 512, R(i, 4) * 256, r); gg.addColorStop(0, `rgba(${R(i, 1) > 0.5 ? '255,190,150' : '25,8,3'},${0.05 + R(i, 2) * 0.05})`); gg.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gg; x.fillRect(R(i, 3) * 512 - r, R(i, 4) * 256 - r, r * 2, r * 2); }
  for (let i = 0; i < 1600; i++) { x.fillStyle = `rgba(20,6,2,${0.18 + R(i, 9) * 0.2})`; x.beginPath(); x.arc(R(i, 7) * 512, R(i, 8) * 256, 0.8 + R(i, 10) * 0.9, 0, 7); x.fill(); }
  if (stripes) for (let i = 0; i < stripes; i++) { const y = 40 + i * (176 / stripes); x.fillStyle = dark; x.fillRect(0, y, 512, 9); x.fillStyle = 'rgba(255,225,190,0.28)'; x.fillRect(0, y + 10, 512, 4); x.fillStyle = 'rgba(0,0,0,0.18)'; x.fillRect(0, y - 8, 512, 8); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
}
function eyeTex(T) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#120c0a'; x.fillRect(0, 0, 512, 256);
  const r = 7; for (let row = 0; row < 256 / (r * 1.5) + 1; row++) for (let col = 0; col < 512 / (r * 1.74) + 1; col++) {
    const cx = col * r * 1.74 + (row % 2) * r * 0.87, cy = row * r * 1.5; x.beginPath(); for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3 + Math.PI / 6; x.lineTo(cx + Math.cos(a) * r * 0.92, cy + Math.sin(a) * r * 0.92); } x.closePath();
    const g = x.createRadialGradient(cx - 2, cy - 2, 0, cx, cy, r); g.addColorStop(0, '#5a4a3e'); g.addColorStop(1, '#1d1410'); x.fillStyle = g; x.fill(); x.strokeStyle = '#07040a'; x.lineWidth = 1.2; x.stroke(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
}
const seg = (T, len, r0, r1, mat, rs = 12) => { const g = new T.CylinderGeometry(r1, r0, len, rs, 3); g.rotateZ(-Math.PI / 2); g.translate(len / 2, 0, 0); const m = new T.Mesh(g, mat); m.castShadow = true; return m; };
const lerp = (a, b, k) => a + (b - a) * k;

export function makeAnt(T, o = {}) {
  const g = new T.Group(); const root = new T.Group(); g.add(root);
  const body = new T.Group(); root.add(body);
  const col = o.color ?? '#6a2a12', dark = o.dark ?? '#2a1008';
  const shell = toon(T, '#ffffff', { map: chitinTex(T, col, dark) }), shellD = toon(T, dark), legM = toon(T, '#ffffff', { map: chitinTex(T, '#4a1d0c', dark) });
  const gm = toon(T, '#ffffff', { map: chitinTex(T, col, dark, 4) }), eyeM = toon(T, '#ffffff', { map: eyeTex(T) }), plateM = toon(T, '#4a1a0a');
  const hairM = new T.MeshBasicMaterial({ color: '#2a140a' }), glossM = new T.MeshBasicMaterial({ color: '#fff1e0', transparent: true, opacity: 0.42, depthWrite: false });
  const ell = (mat, rx, ry, rz, px, py, pz, par = body, ow = 0.006, sg = [48, 32]) => { const m = new T.Mesh(new T.SphereGeometry(1, ...sg), mat); m.scale.set(rx, ry, rz); m.position.set(px, py, pz); m.castShadow = true; if (ow) outline(T, m, ow / Math.max(rx, ry, rz)); par.add(m); return m; };
  const gloss = (rx, ry, rz, px, py, pz, rot = 0, par = body) => { const m = new T.Mesh(new T.SphereGeometry(1, 16, 10), glossM); m.scale.set(rx, ry, rz); m.position.set(px, py, pz); m.rotation.z = rot; par.add(m); return m; };
  const hairs = (n, fn, par = body) => { for (let i = 0; i < n; i++) { const [p, d, len] = fn(i); const h = seg(T, len, 0.0022, 0.0006, hairM, 4); h.position.copy(p); h.quaternion.setFromUnitVectors(new T.Vector3(1, 0, 0), d.normalize()); par.add(h); } };
  // ---- gaster: main shell + overlapping tergite rims + sheen + acidopore
  const gaster = ell(gm, 0.165, 0.215, 0.165, -0.37, 0.2, 0); gaster.rotation.z = Math.PI / 2 + 0.25;
  for (let i = 0; i < 4; i++) { const k = i / 3; const off = 0.13 - k * 0.26; const rr = 0.165 * Math.sqrt(Math.max(0.05, 1 - (off / 0.215) ** 2)) + 0.003;
    const rim = new T.Mesh(new T.TorusGeometry(rr, 0.006, 8, 48), shellD); rim.position.set(-0.37 + Math.cos(0.25) * off, 0.2 + Math.sin(0.25) * off, 0); rim.rotation.set(0, Math.PI / 2, 0); rim.rotateX(-0.25); body.add(rim); }
  gloss(0.08, 0.022, 0.05, -0.34, 0.35, 0.06, 0.2); gloss(0.03, 0.012, 0.02, -0.22, 0.31, 0.09, 0.4);
  ell(shellD, 0.018, 0.018, 0.018, -0.57, 0.14, 0, body, 0.002, [12, 8]);
  hairs(40, (i) => { const a = R(i, 3) * Math.PI * 2, b = (R(i, 4) - 0.5) * 2.2; const n = new T.Vector3(Math.cos(b) * Math.cos(a) * 0.5, Math.sin(b) * 0.6 + 0.3, Math.cos(b) * Math.sin(a)); const p = new T.Vector3(-0.37 + n.x * 0.2, 0.2 + n.y * 0.15, n.z * 0.16); return [p, n.clone().add(new T.Vector3(-0.6, 0, 0)), 0.03 + R(i, 5) * 0.025]; });
  // ---- waist: petiole + postpetiole nodes
  ell(shell, 0.036, 0.055, 0.04, -0.16, 0.235, 0); ell(shell, 0.035, 0.045, 0.045, -0.085, 0.22, 0);
  ell(shellD, 0.06, 0.018, 0.018, -0.12, 0.2, 0, body, 0, [12, 8]);
  // ---- mesosoma: pronotum, mesonotum, propodeum + spines, side sclerites, suture lines
  const pro = ell(shell, 0.085, 0.07, 0.072, 0.13, 0.27, 0); pro.rotation.z = -0.15;
  const meso = ell(shell, 0.11, 0.06, 0.06, 0.03, 0.24, 0); meso.rotation.z = 0.12;
  const prop = ell(shell, 0.06, 0.055, 0.055, -0.04, 0.235, 0); prop.rotation.z = 0.3;
  for (const s of [1, -1]) { const sp = new T.Mesh(new T.ConeGeometry(0.009, 0.05, 8), shellD); sp.position.set(-0.07, 0.285, s * 0.025); sp.rotation.set(s * 0.25, 0, 0.9); body.add(sp);
    const pl = ell(plateM, 0.06, 0.035, 0.008, 0.06, 0.22, s * 0.058, body, 0, [16, 10]); pl.rotation.z = 0.1; }
  const sut = new T.Mesh(new T.TorusGeometry(0.068, 0.004, 6, 32, Math.PI), shellD); sut.position.set(0.07, 0.25, 0); sut.rotation.y = Math.PI / 2; body.add(sut);
  gloss(0.06, 0.014, 0.03, 0.12, 0.335, 0.03, -0.2); gloss(0.06, 0.012, 0.025, 0.02, 0.297, 0.025, 0.1);
  hairs(22, (i) => { const x = -0.05 + R(i, 11) * 0.24, z = (R(i, 12) - 0.5) * 0.08; return [new T.Vector3(x, 0.3 + Math.sin((x + 0.05) * 12) * 0.02, z), new T.Vector3(-0.3, 1, z * 4), 0.025 + R(i, 13) * 0.02]; });
  // ---- head
  const head = new T.Group(); head.position.set(0.22, 0.3, 0); body.add(head);
  ell(shellD, 0.035, 0.03, 0.03, 0.0, -0.005, 0, head, 0.003, [16, 12]);
  const skull = ell(shell, 0.105, 0.095, 0.11, 0.1, 0.0, 0, head); skull.rotation.z = -0.25;
  ell(shell, 0.055, 0.055, 0.055, 0.05, 0.045, 0.05, head, 0); ell(shell, 0.055, 0.055, 0.055, 0.05, 0.045, -0.05, head, 0);
  const cly = ell(shell, 0.04, 0.03, 0.06, 0.18, -0.035, 0, head, 0.003, [24, 16]); cly.rotation.z = -0.4;
  for (const s of [1, -1]) {
    const e = ell(eyeM, 0.04, 0.034, 0.024, 0.105, 0.03, s * 0.092, head, 0.004, [32, 20]); e.rotation.y = s * 0.15;
    const gl = new T.Mesh(new T.SphereGeometry(0.009, 10, 8), new T.MeshBasicMaterial({ color: '#ffffff' })); gl.position.set(0.12, 0.05, s * 0.112); head.add(gl);
    const gl2 = gl.clone(); gl2.scale.setScalar(0.45); gl2.position.set(0.095, 0.018, s * 0.114); head.add(gl2);
    const brow = new T.Mesh(new T.TorusGeometry(0.045, 0.004, 6, 20, Math.PI * 0.8), shellD); brow.position.set(0.105, 0.035, s * 0.09); brow.rotation.set(0, s > 0 ? 0 : Math.PI, 0.25); head.add(brow); }
  for (const [dx, dz] of [[0.06, 0], [0.04, 0.018], [0.04, -0.018]]) { const oc = new T.Mesh(new T.SphereGeometry(0.007, 10, 8), toon(T, '#ffd88a', { emissive: '#3a2000' })); oc.position.set(dx, 0.093, dz); head.add(oc); }
  gloss(0.05, 0.016, 0.04, 0.09, 0.085, 0.02, -0.3, head);
  hairs(18, (i) => { const a = (R(i, 21) - 0.5) * 2.4; return [new T.Vector3(0.12 + R(i, 22) * 0.06, -0.02 + Math.cos(a) * 0.06, Math.sin(a) * 0.08), new T.Vector3(1, 0.3 + Math.cos(a), Math.sin(a)), 0.025 + R(i, 23) * 0.02]; }, head);
  const mands = [];
  for (const s of [1, -1]) { const mg = new T.Group(); mg.position.set(0.17, -0.045, s * 0.042); head.add(mg);
    const cv = new T.CatmullRomCurve3([new T.Vector3(0, 0, 0), new T.Vector3(0.05, -0.01, s * 0.012), new T.Vector3(0.09, -0.015, -s * 0.012), new T.Vector3(0.105, -0.014, -s * 0.048)]);
    const m = new T.Mesh(new T.TubeGeometry(cv, 24, 0.014, 10), legM); m.castShadow = true; outline(T, m, 0.004); mg.add(m);
    for (let k = 0; k < 5; k++) { const tooth = new T.Mesh(new T.ConeGeometry(0.006, 0.022, 6), shellD); const p = cv.getPoint(0.4 + k * 0.13); tooth.position.copy(p); tooth.position.z -= s * 0.011; tooth.rotation.x = s * Math.PI / 2; mg.add(tooth); }
    const palp = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([new T.Vector3(0.0, -0.01, -s * 0.02), new T.Vector3(0.03, -0.05, -s * 0.025), new T.Vector3(0.05, -0.07, -s * 0.03)]), 10, 0.004, 6), shellD); mg.add(palp);
    mands.push({ mg, s }); }
  const ants = [];
  for (const s of [1, -1]) { const base = new T.Group(); base.position.set(0.155, 0.055, s * 0.04); head.add(base);
    ell(shellD, 0.016, 0.016, 0.016, 0, 0, 0, base, 0, [12, 8]);
    const scape = seg(T, 0.25, 0.012, 0.016, legM); outline(T, scape, 0.004); base.add(scape); const elbow = new T.Group(); elbow.position.x = 0.25; base.add(elbow);
    ell(shellD, 0.017, 0.017, 0.017, 0, 0, 0, elbow, 0.003, [12, 8]);
    let par = elbow; const fun = [];
    for (let k = 0; k < 11; k++) { const sg = new T.Group(); sg.position.x = k ? 0.026 : 0; par.add(sg); const r = k > 7 ? 0.011 + (k - 7) * 0.0028 : 0.009; const len = k > 7 ? 0.03 : 0.024;
      const m = new T.Mesh(new T.CapsuleGeometry(r, Math.max(0.002, len - r), 4, 10), legM); m.rotation.z = Math.PI / 2; m.position.x = 0.013; m.castShadow = true; outline(T, m, 0.003); sg.add(m); fun.push(sg); par = sg; }
    ants.push({ base, elbow, fun, s }); }
  const legs = [], contacts = []; const spec = [[0.13, 0.55, 0.21, 0.22, 0.15], [0.04, 0.0, 0.23, 0.25, 0.16], [-0.03, -0.6, 0.27, 0.3, 0.18]];
  for (const [i, [ax, yaw, lf, lt, lta]] of spec.entries()) for (const s of [1, -1]) {
    const hip = new T.Group(); hip.position.set(ax, 0.2, s * 0.045); body.add(hip);
    const coxa = seg(T, 0.06, 0.026, 0.018, legM); coxa.rotation.z = -1.0; outline(T, coxa, 0.003); hip.add(coxa);
    const fg = new T.Group(); fg.position.set(0.032, -0.048, 0); hip.add(fg);
    ell(shellD, 0.018, 0.018, 0.018, 0, 0, 0, fg, 0, [12, 8]);
    const fem = new T.Mesh(new T.SphereGeometry(1, 20, 12), legM); fem.scale.set(lf / 2, 0.019, 0.017); fem.position.x = lf / 2; fem.castShadow = true; outline(T, fem, 0.004 / 0.019); fg.add(fem);
    const kg = new T.Group(); kg.position.x = lf; fg.add(kg); const tib = seg(T, lt, 0.013, 0.009, legM); outline(T, tib, 0.003); kg.add(tib);
    ell(shellD, 0.016, 0.016, 0.016, 0, 0, 0, kg, 0.002, [12, 8]);
    for (const sp of [1, -1]) { const spur = new T.Mesh(new T.ConeGeometry(0.004, 0.03, 6), shellD); spur.position.set(lt - 0.005, -0.006, sp * 0.006); spur.rotation.z = -Math.PI / 2 - 0.5; kg.add(spur); }
    for (let k = 0; k < 4; k++) { const sh = seg(T, 0.02, 0.002, 0.0005, hairM, 4); sh.position.set(lt * (0.2 + k * 0.2), -0.008, 0); sh.rotation.z = -0.9; kg.add(sh); }
    const ag = new T.Group(); ag.position.x = lt; kg.add(ag); let tp = ag; const tl = [0.32, 0.18, 0.16, 0.14, 0.2];
    for (let k = 0; k < 5; k++) { const tg = new T.Group(); tg.position.x = k ? lta * tl[k - 1] : 0; tp.add(tg); tg.add(seg(T, lta * tl[k], 0.0075 - k * 0.0006, 0.0062 - k * 0.0006, shellD, 8));
      tg.add(new T.Mesh(new T.SphereGeometry(0.0072 - k * 0.0006, 8, 6), shellD)); tg.rotation.z = -0.07; tp = tg; }
    for (const cs of [1, -1]) { const claw = new T.Mesh(new T.ConeGeometry(0.004, 0.022, 6), shellD); claw.position.set(lta * tl[4], 0, cs * 0.004); claw.rotation.z = -2.3; tp.add(claw); }
    const tip = new T.Object3D(); tip.position.x = lta * tl[4]; tp.add(tip); contacts.push(tip);
    legs.push({ hip, fg, kg, ag, s, i, yaw, phase: (i % 2 === 0) === (s > 0) ? 0 : Math.PI });
  }
  for (const [cx, cy] of [[-0.37, 0.0], [-0.5, 0.07], [-0.25, 0.04], [0.05, 0.18], [0.3, 0.22]]) { const o2 = new T.Object3D(); o2.position.set(cx, cy, 0); body.add(o2); contacts.push(o2); }
  const tipL = new T.Object3D(); tipL.position.x = 0.03; ants[0].fun[10].add(tipL);
  const mats = new Set(); g.traverse((m) => { if (m.isMesh) { m.castShadow = true; mats.add(m.material); } });
  const _v = new T.Vector3(), _m = new T.Matrix4();
  return { g, root, body, head, legs, ants, mands, contacts, tipL, mats: [...mats],
    ground() { g.updateMatrixWorld(true); _m.copy(g.matrixWorld).invert(); let mn = 1e9; for (const c of contacts) { c.getWorldPosition(_v).applyMatrix4(_m); mn = Math.min(mn, _v.y); } return mn * g.scale.y; },
    pose(t, p = {}) {
      const walk = p.walk ?? 0, rear = p.rear ?? 0, splay = p.splay ?? 0, sag = p.sag ?? 0, mand = p.mand ?? 0.2, wk = Math.min(1, walk);
      root.position.set(-0.4, 0, 0); body.position.set(0.43, -sag + Math.sin(t * walk * 18) * 0.004 * wk, 0); root.rotation.z = rear * 1.05 + (p.tilt ?? 0);
      body.rotation.x = Math.sin(t * walk * 9) * 0.025 * wk; body.rotation.y = Math.sin(t * walk * 9) * 0.02 * wk;
      for (const L of legs) { const ph = t * walk * 9 + L.phase; const sw = Math.sin(ph) * 0.38 * wk, lift = Math.max(0, Math.cos(ph)) * 0.4 * wk;
        const front = L.i === 0, mid = L.i === 1;
        let yaw = L.yaw + sw; let fz = 0.7 + lift, kz = -1.8 - lift * 0.4, az = 0.5;
        if (rear > 0 && front) { fz = lerp(fz, 1.5 + Math.sin(t * 5 + L.s) * 0.25, rear); kz = lerp(kz, -0.9 + Math.sin(t * 4 + L.s) * 0.3, rear); yaw = lerp(yaw, 0.9, rear); }
        if (rear > 0 && mid) { fz = lerp(fz, 0.9, rear); kz = lerp(kz, -1.3, rear); }
        if (rear > 0 && L.i === 2) { kz = lerp(kz, -1.4, rear); fz = lerp(fz, 0.4, rear); }
        if (splay > 0) { const tw = Math.sin(t * 30 + L.i * 2 + L.s) * 0.06 * splay * (1 - splay); fz = lerp(fz, -0.12 + Math.sin(L.i * 3 + L.s) * 0.1, splay) + tw; kz = lerp(kz, -0.3, splay); az = lerp(az, 0.1, splay); yaw += (L.i - 1) * 0.25 * splay; }
        L.hip.rotation.set(0, L.s > 0 ? -Math.PI / 2 + yaw : Math.PI / 2 - yaw, 0); L.fg.rotation.z = fz; L.kg.rotation.z = kz; L.ag.rotation.z = az; }
      for (const A of ants) { const sw = Math.sin(t * 2.3 + A.s * 1.3) * 0.25 + (p.antTap ?? 0) * (A.s > 0 ? 1 : 0.3);
        A.base.rotation.set(A.s * 0.35, A.s * -0.3, 0.8 + sw * 0.4); A.elbow.rotation.z = -1.55 + Math.sin(t * 3 + A.s) * 0.15; A.fun.forEach((f, k) => { if (k) f.rotation.z = -0.045 + Math.sin(t * 4 + k * 0.6 + A.s) * 0.035; }); }
      for (const M of mands) M.mg.rotation.y = M.s * (mand * 0.6 - 0.1);
      const lk = p.look ?? [0, 0]; head.rotation.set(0, lk[0], -0.12 + lk[1] - rear * 0.5);
    } };
}

export function makeSwarmGeo(T) { // low-poly ant for crowds: gaster, waist node, thorax, head + mandibles, bent legs, elbowed antennae
  const parts = [];
  const e = (rx, ry, rz, x, y, ws = 8, hs = 5) => { const g = new T.SphereGeometry(1, ws, hs); g.scale(rx, ry, rz); g.translate(x, y, 0); parts.push(g); };
  const bar = (a, b, r) => { const d = new T.Vector3().subVectors(b, a); const g = new T.CylinderGeometry(r * 0.8, r, d.length(), 4); g.translate(0, d.length() / 2, 0); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize())); g.translate(a.x, a.y, a.z); parts.push(g); };
  e(0.2, 0.15, 0.15, -0.37, 0.2); e(0.04, 0.055, 0.04, -0.15, 0.22, 6, 4); e(0.15, 0.065, 0.065, 0.05, 0.23); e(0.1, 0.09, 0.1, 0.31, 0.28);
  const V = (x, y, z) => new T.Vector3(x, y, z);
  for (const [x, sp] of [[0.12, 0.35], [0.04, 0], [-0.03, -0.4]]) for (const s of [1, -1]) { const hip = V(x, 0.2, s * 0.05), knee = V(x + sp * 0.12, 0.3, s * 0.22), foot = V(x + sp * 0.25, 0.0, s * 0.34); bar(hip, knee, 0.018); bar(knee, foot, 0.013); }
  for (const s of [1, -1]) { const b = V(0.37, 0.33, s * 0.04), el = V(0.42, 0.5, s * 0.09), tip = V(0.6, 0.48, s * 0.16); bar(b, el, 0.012); bar(el, tip, 0.01); bar(V(0.38, 0.22, s * 0.03), V(0.46, 0.2, -s * 0.01), 0.014); }
  return mergeGeometries(parts.map((p) => p.toNonIndexed()));
}
