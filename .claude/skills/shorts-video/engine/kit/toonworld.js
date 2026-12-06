// Detailed cartoon meadow (80% animated / 20% 3D): rolling vertex-coloured hills with patches + dirt path,
// thousands of grass tufts and flowers (wind sway), bushes, broadleaf + pine trees, rock clusters,
// wooden fence, layered snowy mountains, puffy outlined clouds, butterflies, optional dug hole with
// crumbly rim, dirt pile, shovel and sign. All toon-shaded with inverted-hull outlines and soft fog.
import { toon, outline, skyGradient, sway } from './toon.js';
import { fbm } from './terrain.js';

const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export function meadowHeight(x, z) {
  const d = Math.hypot(x, z);
  const flat = Math.min(1, Math.max(0, (d - 5) / 9));
  const hills = (fbm(x * 0.06 + 4, z * 0.06, 4) - 0.35) * 7 * flat * flat;
  const back = z < -25 ? (-z - 25) * 0.12 : 0;
  return Math.max(-0.3, hills + back) + fbm(x * 0.6, z * 0.6, 2) * 0.06 * Math.min(1, d / 2);
}
const pathX = (z) => 2.6 + Math.sin(z * 0.18) * 1.6; // winding dirt path behind the plateau

export function buildMeadow(T, scene, o = {}) {
  const W = { group: new T.Group(), u: { uTime: { value: 0 } }, flutter: [], trees: [], bushes: [], mounts: [] };
  const G = W.group; scene.add(G);
  const hole = o.hole ?? 0;
  scene.background = skyGradient(T, '#2f8fff', '#8fd2ff', '#fff3d6');
  scene.fog = new T.Fog('#bfe6ff', 28, 120);
  // lights: warm key with soft shadow, cool sky fill, back rim for cartoon edge highlights
  const sun = new T.DirectionalLight('#fff1d6', 2.4); sun.position.set(6, 10, 7); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -0.0005;
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 }); G.add(sun); G.add(sun.target);
  const rim = new T.DirectionalLight('#cfe6ff', 1.6); rim.position.set(-4, 5, -8); G.add(rim);
  G.add(new T.HemisphereLight('#d6ecff', '#6f9b3c', 1.25));
  W.sun = sun;

  // ---- ground
  const geo = new T.PlaneGeometry(240, 240, 260, 260).rotateX(-Math.PI / 2); const p = geo.attributes.position;
  const col = new Float32Array(p.count * 3), c = new T.Color(), C = (h) => new T.Color(h);
  const gA = C('#79c943'), gB = C('#5aad35'), gC = C('#9bd65a'), dirt = C('#c89a5f'), dirtD = C('#a77a45'), flowerG = C('#a6dc62');
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), y = meadowHeight(x, z); p.setY(i, y);
    const n = fbm(x * 0.18, z * 0.18, 3), n2 = fbm(x * 0.9 + 7, z * 0.9, 2);
    c.copy(gA).lerp(gB, Math.min(1, Math.max(0, (n - 0.4) * 2.5))); if (n2 > 0.62) c.lerp(gC, 0.5);
    if (fbm(x * 0.07 + 2, z * 0.07 + 9, 2) > 0.58) c.lerp(flowerG, 0.35);
    const pd = Math.abs(x - pathX(z)); if (z < -1 && pd < 0.75) c.copy(dirt).lerp(dirtD, n2 * 0.6); else if (z < -1 && pd < 0.95) c.lerp(dirt, 0.4);
    if (y > 6) c.lerp(C('#8fb3a8'), Math.min(1, (y - 6) / 10));
    col.set([c.r, c.g, c.b], i * 3);
  }
  geo.setAttribute('color', new T.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const gm = toon(T, '#ffffff', { vertexColors: true });
  if (hole) { // cut a round hole in the ground in the fragment shader (shaft shows through)
    gm.onBeforeCompile = (sh) => {
      sh.vertexShader = 'varying vec3 vWp;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWp = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = 'varying vec3 vWp;\n' + sh.fragmentShader.replace('void main() {', `void main() {\n if (length(vWp.xz - vec2(${(o.holeAt?.[0] ?? 0).toFixed(3)}, ${(o.holeAt?.[1] ?? 0).toFixed(3)})) < ${hole.toFixed(3)}) discard;`);
    };
    gm.customProgramCacheKey = () => 'hole' + hole;
  }
  W.ground = new T.Mesh(geo, gm); W.ground.receiveShadow = true; G.add(W.ground);

  // ---- distant mountains (two layers, snow caps, bluish with fog)
  const mount = (x, z, h, r, colr) => { const g = new T.Group(); const m = new T.Mesh(new T.ConeGeometry(r, h, 7, 3), toon(T, colr, { flatShading: true }));
    const mp = m.geometry.attributes.position; for (let i = 0; i < mp.count; i++) { const yy = mp.getY(i); if (yy < h / 2 - 0.01 && yy > -h / 2 + 0.01) { mp.setX(i, mp.getX(i) * (0.9 + H(i, x) * 0.25)); mp.setZ(i, mp.getZ(i) * (0.9 + H(i, z) * 0.25)); } } m.geometry.computeVertexNormals();
    const cap = new T.Mesh(new T.ConeGeometry(r * 0.32, h * 0.32, 7, 1), toon(T, '#ffffff', { flatShading: true })); cap.position.y = h * 0.34 + 0.01;
    outline(T, m, 0.25); g.add(m, cap); g.position.set(x, h / 2 - 1, z); G.add(g); W.mounts.push(g); };
  [[-40, -85, 26, 16, '#7d9bb5'], [-12, -95, 34, 20, '#6f8fae'], [18, -88, 28, 17, '#7d9bb5'], [45, -92, 31, 19, '#6f8fae'], [-65, -70, 22, 15, '#86a5bd'], [62, -66, 20, 14, '#86a5bd'],
   [-25, -60, 15, 11, '#6fa078'], [8, -58, 13, 10, '#76a77c'], [32, -55, 16, 12, '#6fa078']].forEach((a) => mount(...a));

  // ---- grass tufts (instanced 4-blade clumps) and flowers, both swaying
  const blade = (ang, h, lean) => { const g = new T.ConeGeometry(0.03, h, 4, 3); g.translate(0, h / 2, 0); const gp = g.attributes.position; for (let i = 0; i < gp.count; i++) { const yy = gp.getY(i); gp.setX(i, gp.getX(i) + (yy / h) ** 2 * lean); } g.rotateY(ang); return g; };
  const merge = (gs) => { const out = new T.BufferGeometry(); const parts = gs.map((g) => g.toNonIndexed()); for (const k of ['position', 'normal']) { const n = parts.reduce((s, g) => s + g.attributes[k].array.length, 0), arr = new Float32Array(n); let off = 0; for (const g of parts) { arr.set(g.attributes[k].array, off); off += g.attributes[k].array.length; } out.setAttribute(k, new T.BufferAttribute(arr, 3)); } return out; };
  const tuft = merge([blade(0, 0.24, 0.06), blade(1.6, 0.2, 0.08), blade(3.1, 0.26, 0.05), blade(4.4, 0.18, 0.07)]); tuft.computeVertexNormals();
  const tm = sway(toon(T, '#ffffff'), W.u, 1.2);
  const NT = 9000, tufts = new T.InstancedMesh(tuft, tm, NT); const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), sc = new T.Vector3();
  let nt = 0;
  for (let i = 0; i < NT * 3 && nt < NT; i++) {
    const r = Math.sqrt(H(i, 1)) * 22, a = H(i, 2) * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r - 3;
    if (hole && Math.hypot(x, z) < hole + 0.45) continue; if (z < -1 && Math.abs(x - pathX(z)) < 0.85) continue; if (o.clear?.some(([cx, cz, cr]) => Math.hypot(x - cx, z - cz) < cr)) continue;
    const s = 0.7 + H(i, 3) * 0.9; tufts.setMatrixAt(nt, m4.compose(v.set(x, meadowHeight(x, z) - 0.02, z), q.setFromEuler(e.set(0, H(i, 4) * 6.28, 0)), sc.set(s, s * (0.7 + H(i, 5) * 0.7), s)));
    tufts.setColorAt(nt++, c.set('#4fa82b').lerp(C('#9fdc4f'), H(i, 6)));
  }
  tufts.count = nt; tufts.castShadow = false; tufts.receiveShadow = true; G.add(tufts);
  const petal = new T.CircleGeometry(0.05, 5); petal.rotateX(-Math.PI / 2); const stem = new T.CylinderGeometry(0.006, 0.008, 0.2, 4); stem.translate(0, 0.1, 0); petal.translate(0, 0.2, 0);
  const flowers = new T.InstancedMesh(petal, sway(toon(T, '#ffffff', { side: T.DoubleSide }), W.u, 1.5), 900), stems = new T.InstancedMesh(stem, sway(toon(T, '#3f8f2a'), W.u, 1.5), 900);
  const centres = new T.InstancedMesh(new T.SphereGeometry(0.018, 6, 4).translate(0, 0.205, 0), sway(toon(T, '#ffcc2e'), W.u, 1.5), 900);
  const fc = ['#ffffff', '#ffe14a', '#ff7eb6', '#ff5a5a', '#b48cff'];
  let nf = 0; for (let i = 0; i < 6000 && nf < 900; i++) { const x = (H(i, 31) - 0.5) * 34, z = (H(i, 32) - 0.5) * 30 - 4; if (fbm(x * 0.07 + 2, z * 0.07 + 9, 2) < 0.52 && H(i, 33) > 0.15) continue; if (hole && Math.hypot(x, z) < hole + 0.6) continue; if (z < -1 && Math.abs(x - pathX(z)) < 0.9) continue; if (o.clear?.some(([cx, cz, cr]) => Math.hypot(x - cx, z - cz) < cr)) continue;
    const s = 0.8 + H(i, 34) * 0.6; m4.compose(v.set(x, meadowHeight(x, z), z), q.setFromEuler(e.set(0, H(i, 35) * 6, 0)), sc.set(s, s, s)); flowers.setMatrixAt(nf, m4); stems.setMatrixAt(nf, m4); centres.setMatrixAt(nf, m4); flowers.setColorAt(nf, c.set(fc[Math.floor(H(i, 36) * fc.length)])); nf++; }
  [flowers, stems, centres].forEach((m) => { m.count = nf; G.add(m); });

  // ---- props
  const shadowed = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
  const blobTree = (x, z, s, hue = '#3fae4a') => { const t = new T.Group(); const tr = shadowed(new T.Mesh(new T.CylinderGeometry(0.09, 0.15, 1.1, 10), toon(T, '#8a5a32'))); tr.position.y = 0.55; outline(T, tr, 0.025); t.add(tr);
    for (let k = 0; k < 2; k++) { const br = shadowed(new T.Mesh(new T.CylinderGeometry(0.03, 0.05, 0.5, 6), toon(T, '#8a5a32'))); br.position.set((k ? 1 : -1) * 0.18, 1.0, 0); br.rotation.z = (k ? -1 : 1) * 0.8; t.add(br); }
    const blobs = [[0, 1.55, 0, 0.62], [-0.45, 1.3, 0.1, 0.45], [0.45, 1.35, -0.05, 0.48], [0.1, 1.95, -0.1, 0.42], [-0.2, 1.4, -0.35, 0.4]];
    blobs.forEach(([bx, by, bz, r], k) => { const b = shadowed(new T.Mesh(new T.IcosahedronGeometry(r, 2), toon(T, new T.Color(hue).offsetHSL(0, 0, (H(k, x) - 0.5) * 0.08)))); b.position.set(bx, by, bz); outline(T, b, 0.03); t.add(b); });
    for (let k = 0; k < 4 && H(x, k) > 0.3; k++) { const ap = new T.Mesh(new T.SphereGeometry(0.06, 10, 8), toon(T, '#ff4b4b')); const a = H(k, z) * 6; ap.position.set(Math.cos(a) * 0.55, 1.2 + H(k, x) * 0.6, Math.sin(a) * 0.4 + 0.25); t.add(ap); }
    t.position.set(x, meadowHeight(x, z), z); t.scale.setScalar(s); G.add(t); W.trees.push({ g: t, x, z, s, kind: 'oak' }); return t; };
  const pine = (x, z, s) => { const t = new T.Group(); const tr = shadowed(new T.Mesh(new T.CylinderGeometry(0.07, 0.12, 0.6, 8), toon(T, '#7a4c2a'))); tr.position.y = 0.3; t.add(tr);
    for (let k = 0; k < 4; k++) { const cn = shadowed(new T.Mesh(new T.ConeGeometry(0.75 - k * 0.15, 0.85, 9), toon(T, k % 2 ? '#2f8a4a' : '#277940', { flatShading: true }))); cn.position.y = 0.75 + k * 0.42; outline(T, cn, 0.03); t.add(cn); }
    t.position.set(x, meadowHeight(x, z), z); t.scale.setScalar(s); G.add(t); W.trees.push({ g: t, x, z, s, kind: 'pine' }); return t; };
  const bush = (x, z, s) => { const t = new T.Group(); for (let k = 0; k < 4; k++) { const b = shadowed(new T.Mesh(new T.IcosahedronGeometry(0.28 + H(k, x) * 0.12, 1), toon(T, k % 2 ? '#4caf3a' : '#3d9a30'))); b.position.set((k - 1.5) * 0.25, 0.22 + H(k, z) * 0.08, (H(k, 9) - 0.5) * 0.2); outline(T, b, 0.025); t.add(b); }
    if (H(x, z) > 0.4) for (let k = 0; k < 5; k++) { const be = new T.Mesh(new T.SphereGeometry(0.035, 8, 6), toon(T, '#ff3b6b')); be.position.set((H(k, 3) - 0.5) * 0.8, 0.25 + H(k, 4) * 0.2, 0.22); t.add(be); }
    t.position.set(x, meadowHeight(x, z), z); t.scale.setScalar(s); G.add(t); W.bushes.push({ g: t, x, z, s }); };
  const rocks = (x, z, s) => { const t = new T.Group(); for (let k = 0; k < 3; k++) { const g = new T.DodecahedronGeometry(0.22 - k * 0.05, 0); const r = shadowed(new T.Mesh(g, toon(T, k ? '#b7b0a5' : '#a39c91', { flatShading: true }))); r.position.set(k * 0.22 - 0.2, 0.1 - k * 0.03, (H(k, x) - 0.5) * 0.25); r.rotation.set(H(k, 1) * 3, H(k, 2) * 3, 0); r.scale.y = 0.75; outline(T, r, 0.02); t.add(r);
    if (!k) { const moss = new T.Mesh(new T.SphereGeometry(0.13, 10, 6, 0, Math.PI * 2, 0, 1.2), toon(T, '#6fbf3f')); moss.position.set(-0.2, 0.2, 0); moss.scale.y = 0.4; t.add(moss); } }
    t.position.set(x, meadowHeight(x, z), z); t.scale.setScalar(s); G.add(t); };
  // layout: trees & bushes frame the plateau, more toward the back
  [[-4.6, -3.6, 1.2], [3.9, -3.6, 1.35], [-6.5, -6, 1.6], [6.8, -7.5, 1.7], [-6.2, -10, 1.5], [10, -12, 2], [-10, -11, 2.1]].forEach(([x, z, s], i) => (i % 3 === 2 ? pine(x, z, s * 1.2) : blobTree(x, z, s, i % 2 ? '#45b34d' : '#35a144')));
  for (let i = 0; i < 40; i++) { const a = H(i, 51) * Math.PI * 2, r = 14 + H(i, 52) * 30, x = Math.cos(a) * r, z = -Math.abs(Math.sin(a)) * r - 6; if (Math.abs(x - pathX(z)) < 2) continue; (H(i, 53) > 0.5 ? pine : blobTree)(x, z, 1.4 + H(i, 54) * 1.3); }
  [[-3.3, -2.4, 1], [2.6, -2.4, 0.9], [-4.6, 0.2, 1.1], [4.4, -0.6, 1], [-5.8, -4.6, 1.2], [5.6, -4.5, 1.1]].forEach((a) => bush(...a));
  [[1.6, 0.9, 1], [-2.9, 1.2, 0.8], [3.3, -1.0, 1.2], [-5.4, -2.8, 1.4]].forEach((a) => rocks(...a));
  // fence along the path
  const wood = toon(T, '#b07a45');
  for (let k = 0; k < 9; k++) { const z = -2 - k * 1.1, x = pathX(z) + 1.05; const post = shadowed(new T.Mesh(new T.BoxGeometry(0.09, 0.7, 0.09), wood)); post.position.set(x, meadowHeight(x, z) + 0.32, z); outline(T, post, 0.02); G.add(post);
    if (k < 8) { const z2 = z - 1.1, x2 = pathX(z2) + 1.05; for (const hy of [0.22, 0.5]) { const len = Math.hypot(x2 - x, z2 - z); const rail = shadowed(new T.Mesh(new T.BoxGeometry(0.05, 0.07, len), wood)); rail.position.set((x + x2) / 2, (meadowHeight(x, z) + meadowHeight(x2, z2)) / 2 + hy, (z + z2) / 2); rail.rotation.y = Math.atan2(x2 - x, z2 - z); outline(T, rail, 0.015); G.add(rail); } } }
  // clouds: clusters of outlined white spheres
  W.clouds = [];
  for (let i = 0; i < 9; i++) { const cg = new T.Group(); const n = 5 + Math.floor(H(i, 61) * 3); for (let k = 0; k < n; k++) { const s = new T.Mesh(new T.SphereGeometry(1, 20, 14), toon(T, '#ffffff', { fog: false })); const r = 1.3 + H(k, i) * 1.2; s.scale.set(r, r * 0.8, r); s.position.set((k - n / 2) * 1.5, H(k, i + 3) * 0.8, H(k, i + 5) * 0.8); outline(T, s, 0.04); cg.add(s); }
    cg.position.set((H(i, 62) - 0.5) * 90, 14 + H(i, 63) * 10, -45 - H(i, 64) * 30); cg.userData.x0 = cg.position.x; G.add(cg); W.clouds.push(cg); }
  // butterflies
  for (let i = 0; i < 4; i++) { const b = new T.Group(); const wm = toon(T, ['#ffb000', '#5ec8ff', '#ff6fb1', '#ffffff'][i], { side: T.DoubleSide });
    const wingG = new T.CircleGeometry(0.07, 10); wingG.translate(0.06, 0, 0); const wL = new T.Mesh(wingG, wm), wR = new T.Mesh(wingG, wm); wR.rotation.y = Math.PI; const bd = new T.Mesh(new T.CapsuleGeometry(0.012, 0.06, 4, 6), toon(T, '#222')); bd.rotation.x = Math.PI / 2;
    b.add(wL, wR, bd); b.userData = { wL, wR, ph: i * 1.7, cx: (H(i, 71) - 0.5) * 6, cz: -1 - H(i, 72) * 3 }; G.add(b); W.flutter.push(b); }

  // ---- hole: shaft, crumbly rim, clods, dirt pile, shovel, sign
  if (hole) {
    const shaft = new T.Mesh(new T.CylinderGeometry(hole, hole, 6, 40, 12, true), toon(T, '#5a3a22', { side: T.BackSide })); shaft.position.y = -3; shaft.receiveShadow = true; G.add(shaft);
    const bottom = new T.Mesh(new T.CircleGeometry(hole, 40).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#0d0705' })); bottom.position.y = -1.2; G.add(bottom);
    for (let k = 0; k < 5; k++) { const ring = new T.Mesh(new T.CylinderGeometry(hole * 0.995, hole * 0.995, 0.05, 40, 1, true), toon(T, k % 2 ? '#7a5232' : '#4a2f1b', { side: T.BackSide })); ring.position.y = -0.25 - k * 0.22; G.add(ring); }
    const lip = shadowed(new T.Mesh(new T.TorusGeometry(hole + 0.12, 0.13, 14, 56).rotateX(Math.PI / 2), toon(T, '#b8834e'))); lip.scale.y = 0.55; lip.position.y = 0.02; outline(T, lip, 0.02); G.add(lip);
    const apron = new T.Mesh(new T.RingGeometry(hole + 0.15, hole + 0.75, 48).rotateX(-Math.PI / 2), toon(T, '#c99659', { polygonOffset: true, polygonOffsetFactor: -2 })); apron.position.y = 0.02; apron.receiveShadow = true; G.add(apron);
    const clod = new T.DodecahedronGeometry(0.06, 0); const clods = new T.InstancedMesh(clod, toon(T, '#9b6a3c', { flatShading: true }), 70);
    for (let k = 0; k < 70; k++) { const a = H(k, 81) * 6.28, r = hole + 0.2 + H(k, 82) * 0.9, s = 0.5 + H(k, 83) * 1.3; clods.setMatrixAt(k, m4.compose(v.set(Math.cos(a) * r, 0.03, Math.sin(a) * r), q.setFromEuler(e.set(H(k, 84) * 3, H(k, 85) * 3, 0)), sc.set(s, s * 0.7, s))); }
    clods.castShadow = true; G.add(clods);
    const pile = shadowed(new T.Mesh(new T.SphereGeometry(0.9, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), toon(T, '#b07a45'))); const pp = pile.geometry.attributes.position; for (let i = 0; i < pp.count; i++) { const x = pp.getX(i), y = pp.getY(i), z = pp.getZ(i); const k = 1 + (fbm(x * 3 + 5, z * 3, 2) - 0.5) * 0.35; pp.setXYZ(i, x * k, y * 0.55 * k, z * k); } pile.geometry.computeVertexNormals();
    pile.position.set(-2.3, 0, -1.3); outline(T, pile, 0.03); G.add(pile);
    const shovel = new T.Group(); const handle = shadowed(new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 1.2, 8), toon(T, '#c98b4a'))); handle.position.y = 0.6; outline(T, handle, 0.015);
    const grip = shadowed(new T.Mesh(new T.TorusGeometry(0.08, 0.025, 8, 16), toon(T, '#333'))); grip.position.y = 1.24;
    const blade = shadowed(new T.Mesh(new T.SphereGeometry(0.2, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2.2), toon(T, '#c5ced8', { side: T.DoubleSide }))); blade.scale.set(1, 1.4, 0.35); blade.rotation.x = Math.PI; blade.position.y = 0.02; outline(T, blade, 0.02);
    shovel.add(handle, grip, blade); shovel.position.set(-1.85, 0.55, -1.15); shovel.rotation.set(0.15, 0.4, -0.35); G.add(shovel);
    // sign with painted text
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 320; const g2 = cv.getContext('2d'); g2.fillStyle = '#f6d7a2'; g2.fillRect(0, 0, 512, 320);
    for (let i = 0; i < 12; i++) { g2.strokeStyle = 'rgba(150,100,50,0.25)'; g2.lineWidth = 3; g2.beginPath(); g2.moveTo(0, 20 + i * 26 + Math.sin(i) * 4); g2.bezierCurveTo(170, 10 + i * 26, 340, 34 + i * 26, 512, 22 + i * 26); g2.stroke(); }
    g2.fillStyle = '#2a1a10'; g2.textAlign = 'center'; g2.font = '900 74px Montserrat, Arial Black, sans-serif'; g2.fillText('HOLE TO', 256, 110); g2.fillText('OTHER SIDE', 256, 196); g2.fillStyle = '#e63946'; g2.font = '900 90px Montserrat, Arial Black, sans-serif'; g2.fillText('↓', 256, 290);
    const stx = new T.CanvasTexture(cv); stx.colorSpace = T.SRGBColorSpace;
    const sign = new T.Group(); const post = shadowed(new T.Mesh(new T.BoxGeometry(0.09, 1.3, 0.09), wood)); post.position.y = 0.65; outline(T, post, 0.02);
    const board = shadowed(new T.Mesh(new T.BoxGeometry(1.0, 0.62, 0.06), [wood, wood, wood, wood, toon(T, '#ffffff', { map: stx }), wood])); board.position.y = 1.15; outline(T, board, 0.025);
    sign.add(post, board); sign.position.set(1.55, 0, -0.55); sign.rotation.y = -0.35; sign.rotation.z = 0.05; G.add(sign);
  }
  W.update = (t) => {
    W.u.uTime.value = t;
    W.clouds.forEach((cg, i) => (cg.position.x = cg.userData.x0 + t * (0.25 + (i % 3) * 0.1)));
    W.flutter.forEach((b) => { const u = b.userData, tt = t + u.ph; b.position.set(u.cx + Math.sin(tt * 0.7) * 1.4, 0.6 + Math.sin(tt * 1.9) * 0.25, u.cz + Math.cos(tt * 0.5) * 0.8); b.rotation.y = Math.atan2(Math.cos(tt * 0.7), -Math.sin(tt * 0.5)); const f = Math.sin(tt * 26) * 1.1; u.wL.rotation.y = f; u.wR.rotation.y = Math.PI - f; });
  };
  return W;
}
