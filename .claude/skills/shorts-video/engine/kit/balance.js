// Ornate brass balance scale (toon look): stepped marble plinth with gold trim, lathe-turned column, pivot crown,
// tapered beam with scroll ends, dial + pointer, link chains, dished pans. Brass reads as metal via a banded
// "reflection" map on turned parts. Returns { g, beam, needle, pans: [{ hang, load }] }; beam rotates about z,
// each hang should counter-rotate (hang.rotation.z = -beam.rotation.z) so pans stay level.
import { toon, outline } from './toon.js';

function bandTex(T, base, light, dark) {
  const c = document.createElement('canvas'); c.width = 8; c.height = 256; const x = c.getContext('2d'); const g = x.createLinearGradient(0, 0, 0, 256);
  [[0, dark], [0.12, base], [0.22, light], [0.3, base], [0.5, dark], [0.62, base], [0.7, light], [0.76, base], [1, dark]].forEach(([s, col]) => g.addColorStop(s, col));
  x.fillStyle = g; x.fillRect(0, 0, 8, 256); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; return t;
}
const lathe = (T, pts, seg = 48) => new T.LatheGeometry(pts.map(([r, y]) => new T.Vector2(r, y)), seg);

export function makeBalance(T, { arm = 5.2, pivotY = 7.1, panY = -3.7, panR = 2.3, ink = 0.03 } = {}) {
  const g = new T.Group();
  const brassT = bandTex(T, '#d9a441', '#fff0b0', '#7a5418'); brassT.repeat.set(1, 3);
  const brass = toon(T, '#ffffff', { map: brassT }), brassFlat = toon(T, '#d9a441'), gold = toon(T, '#ffd877', { emissive: '#3a2600' });
  const marble = toon(T, '#24304a'), marble2 = toon(T, '#33415f'), red = toon(T, '#ff3d4d', { emissive: '#3a0008' }), dialM = toon(T, '#f4ecd8');
  const add = (geo, m, parent = g, o = ink) => { const x = new T.Mesh(geo, m); x.castShadow = true; x.receiveShadow = true; if (o) outline(T, x, o); parent.add(x); return x; };
  // plinth: three marble tiers with gold bands
  [[2.7, 0, 0.32, marble], [2.25, 0.32, 0.3, marble2], [1.7, 0.62, 0.28, marble]].forEach(([r, y, h, m]) => { add(new T.CylinderGeometry(r, r + 0.12, h, 64).translate(0, y + h / 2, 0), m); add(new T.TorusGeometry(r + 0.02, 0.045, 8, 64).rotateX(Math.PI / 2).translate(0, y + h, 0), gold, g, 0); });
  // lathe-turned column: base bell, rings, swelling shaft, collar
  add(lathe(T, [[0, 0.9], [1.05, 0.9], [1.0, 1.05], [0.62, 1.3], [0.5, 1.5], [0.56, 1.62], [0.36, 1.78], [0.3, 2.4], [0.34, 3.6], [0.3, 4.8], [0.25, 5.6], [0.4, 5.75], [0.4, 5.9], [0.24, 6.05], [0.3, 6.3], [0.0, 6.4]]), brass);
  [1.62, 3.6, 5.82].forEach((y) => add(new T.TorusGeometry(y === 3.6 ? 0.37 : 0.45, 0.05, 8, 40).rotateX(Math.PI / 2).translate(0, y, 0), gold, g, 0));
  // crown fork holding the pivot, finial on top
  for (const s of [-1, 1]) add(new T.BoxGeometry(0.16, 1.2, 0.5).translate(0, 6.9, s * 0.36), brassFlat, g, 0.02);
  add(new T.CylinderGeometry(0.1, 0.1, 0.95, 16).rotateX(Math.PI / 2).translate(0, pivotY, 0), gold, g, 0);
  add(lathe(T, [[0, 7.45], [0.18, 7.5], [0.3, 7.7], [0.18, 7.9], [0.07, 8.05], [0.05, 8.5], [0, 8.75]], 24), brass);
  // dial (half-moon plate with ticks) behind the pointer
  const dial = add(new T.CircleGeometry(1.0, 48, Math.PI * 1.15, Math.PI * 0.7).translate(0, pivotY, -0.32), dialM, g, 0.015);
  dial.material.side = T.DoubleSide;
  for (let i = -6; i <= 6; i++) { const a = -Math.PI / 2 + i * 0.1; const tk = add(new T.BoxGeometry(0.025, i % 3 ? 0.12 : 0.22, 0.01), toon(T, i ? '#3a2a1a' : '#ff3d4d'), g, 0); tk.position.set(Math.cos(a) * 0.86, pivotY + Math.sin(a) * 0.86, -0.3); tk.rotation.z = a + Math.PI / 2; }
  // beam: tapered, with a central boss, scroll ends and hanging hooks
  const beam = new T.Group(); beam.position.y = pivotY; g.add(beam);
  const sh = new T.Shape(); sh.moveTo(-arm - 0.2, -0.06); sh.quadraticCurveTo(-1.2, -0.2, 0, -0.32); sh.quadraticCurveTo(1.2, -0.2, arm + 0.2, -0.06); sh.lineTo(arm + 0.2, 0.08); sh.quadraticCurveTo(1.2, 0.22, 0, 0.3); sh.quadraticCurveTo(-1.2, 0.22, -arm - 0.2, 0.08); sh.closePath();
  add(new T.ExtrudeGeometry(sh, { depth: 0.26, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2, curveSegments: 16 }).translate(0, 0, -0.13), brassFlat, beam);
  add(new T.CylinderGeometry(0.42, 0.42, 0.42, 32).rotateX(Math.PI / 2), brass, beam); add(new T.TorusGeometry(0.42, 0.05, 8, 32), gold, beam, 0);
  for (const s of [-1, 1]) { add(new T.SphereGeometry(0.2, 20, 14).translate(s * (arm + 0.3), 0.02, 0), gold, beam, 0.02);
    const sc = add(new T.TorusGeometry(0.22, 0.05, 8, 24, Math.PI * 1.5).translate(s * (arm - 0.55), 0.32, 0), brassFlat, beam, 0.015); sc.rotation.z = s > 0 ? 0 : Math.PI; }
  const needle = add(new T.ConeGeometry(0.07, 0.95, 10).rotateZ(Math.PI).translate(0, -0.62, -0.22), red, beam, 0.012);
  // pans: hook, 3 link chains, dished bowl with rolled rim
  const linkG = new T.TorusGeometry(0.075, 0.019, 6, 12);
  const pans = [-arm, arm].map((x) => { const hang = new T.Group(); hang.position.x = x; beam.add(hang);
    add(new T.TorusGeometry(0.14, 0.035, 8, 20, Math.PI * 1.4).rotateZ(-Math.PI * 0.2).translate(0, -0.2, 0), gold, hang, 0);
    const top = new T.Vector3(0, -0.34, 0), ends = [0, 2.094, 4.189].map((a) => new T.Vector3(Math.cos(a) * (panR - 0.3), panY + 0.16, Math.sin(a) * (panR - 0.3)));
    const n = Math.ceil(top.distanceTo(ends[0]) / 0.12), im = new T.InstancedMesh(linkG, gold, n * 3); im.castShadow = true; const M = new T.Matrix4(), Q = new T.Quaternion(), Q2 = new T.Quaternion(), P = new T.Vector3(), up = new T.Vector3(0, 1, 0), S = new T.Vector3(1, 1.5, 1);
    ends.forEach((e, ci) => { const d = e.clone().sub(top).normalize(); Q.setFromUnitVectors(up, d); for (let k = 0; k < n; k++) { P.lerpVectors(top, e, (k + 0.5) / n); Q2.setFromAxisAngle(d, k % 2 ? Math.PI / 2 : 0).multiply(Q); M.compose(P, Q2, S); im.setMatrixAt(ci * n + k, M); } });
    hang.add(im);
    const bowl = add(lathe(T, [[0, panY - 0.28], [panR * 0.55, panY - 0.24], [panR * 0.92, panY - 0.06], [panR, panY + 0.12], [panR + 0.06, panY + 0.16], [panR - 0.05, panY + 0.18], [panR * 0.9, panY + 0.02], [panR * 0.5, panY - 0.1], [0, panY - 0.13]], 64), brass, hang);
    add(new T.TorusGeometry(panR + 0.02, 0.06, 8, 64).rotateX(Math.PI / 2).translate(0, panY + 0.17, 0), gold, hang, 0);
    const load = new T.Group(); load.position.y = panY + 0.15 - 0.0; hang.add(load); return { hang, load, bowl }; });
  return { g, beam, needle, pans };
}
