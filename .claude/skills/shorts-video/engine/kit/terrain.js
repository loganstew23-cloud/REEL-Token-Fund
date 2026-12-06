// Detailed landscape: noise terrain with snow/rock/grass vertex colours, rocky cliff perch,
// instanced grass, rocks and pines, lake, soft sprite clouds, gradient skies.
function hash(x, y) { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export function fbm(x, y, o = 5) { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5; } return s; }
const ridge = (x, y) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < 5; i++) { s += a * (1 - Math.abs(vnoise(x * f, y * f) * 2 - 1)) ** 2; f *= 2.1; a *= 0.5; } return s; };

export function skyTex(T, stops) {
  const c = document.createElement('canvas'); c.width = 4; c.height = 512;
  const g = c.getContext('2d'), grd = g.createLinearGradient(0, 0, 0, 512);
  stops.forEach(([p, col]) => grd.addColorStop(p, col)); g.fillStyle = grd; g.fillRect(0, 0, 4, 512);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
}

function groundTex(T, base, spots, n = 900) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < n; i++) { g.fillStyle = spots[i % spots.length]; g.globalAlpha = 0.35; const r = 1 + hash(i, 3) * 4; g.beginPath(); g.arc(hash(i, 1) * 512, hash(i, 2) * 512, r, 0, 7); g.fill(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; return t;
}

export function heightAt(x, z) {
  const d = Math.hypot(x, z + 10), mount = Math.min(1, Math.max(0, (d - 18) / 60)); // valley near the cliff, peaks far away
  return -7 + ridge(x * 0.025 + 3, z * 0.025) * 38 * mount + fbm(x * 0.1, z * 0.1) * 2.5;
}
export function buildWorld(T, scene) {
  const W = {};
  // far mountain terrain
  const geo = new T.PlaneGeometry(260, 260, 220, 220).rotateX(-Math.PI / 2);
  const pos = geo.attributes.position, col = new Float32Array(pos.count * 3), cc = new T.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), h = heightAt(x, z);
    pos.setY(i, h);
    const n = fbm(x * 0.3, z * 0.3, 3);
    if (h > 14 + n * 4) cc.set('#f4f7fb'); else if (h > 3 + n * 5) cc.set('#7d7066').lerp(new T.Color('#5c5048'), n);
    else if (h > -4) cc.set('#4f7a32').lerp(new T.Color('#3a5f25'), n); else cc.set('#6a8f3c').lerp(new T.Color('#557a2e'), n);
    col.set([cc.r, cc.g, cc.b], i * 3);
  }
  geo.setAttribute('color', new T.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const land = new T.Mesh(geo, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: false }));
  land.receiveShadow = true; scene.add(land); W.land = land;

  // lake
  W.water = new T.Mesh(new T.CircleGeometry(40, 64).rotateX(-Math.PI / 2), new T.MeshPhysicalMaterial({ color: '#2d7fa8', roughness: 0.08, metalness: 0.2, clearcoat: 1 }));
  W.water.position.set(-8, -3, -6); scene.add(W.water);

  // cliff perch: displaced rock column with flat grassy top
  const cg = new T.CylinderGeometry(4.6, 6.5, 12, 64, 40, false);
  const cp = cg.attributes.position, ccol = new Float32Array(cp.count * 3);
  for (let i = 0; i < cp.count; i++) {
    const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i), a = Math.atan2(z, x);
    const top = y > 5.9; const r = Math.hypot(x, z);
    const k = top ? 1 : 1 + (fbm(a * 3 + 10, y * 0.4, 5) - 0.5) * 0.35 + (ridge(a * 2, y * 0.15) - 0.3) * 0.15;
    cp.setX(i, x * k); cp.setZ(i, z * k * 0.7);
    if (top) cp.setY(i, y + (fbm(x * 0.6, z * 0.6) - 0.5) * 0.15);
    const n = fbm(a * 6, y * 0.8, 3), strata = Math.sin(y * 3 + n * 3) * 0.5 + 0.5;
    cc.set('#8b6b52').lerp(new T.Color('#5e4636'), strata * 0.6 + n * 0.3);
    if (top || y > 5.4 - n * 0.6) cc.set('#5a8a32');
    ccol.set([cc.r, cc.g, cc.b], i * 3);
  }
  cg.setAttribute('color', new T.BufferAttribute(ccol, 3)); cg.computeVertexNormals();
  W.cliff = new T.Mesh(cg, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 }));
  W.cliff.position.y = -6; W.cliff.castShadow = W.cliff.receiveShadow = true; scene.add(W.cliff);
  const topTex = groundTex(T, '#5d8f33', ['#76a83f', '#4a7428', '#8cbf4a', '#3f6622']); topTex.repeat.set(6, 6);
  const top = new T.Mesh(new T.CircleGeometry(4.6, 64).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map: topTex, roughness: 1 }));
  top.scale.z = 0.7; top.position.y = 0.01; top.receiveShadow = true; scene.add(top);

  // instanced grass blades on the perch
  const blade = new T.ConeGeometry(0.018, 0.16, 3); blade.translate(0, 0.08, 0);
  const grass = new T.InstancedMesh(blade, new T.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9 }), 5000);
  const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), sc = new T.Vector3();
  for (let i = 0; i < 5000; i++) {
    const r = Math.sqrt(hash(i, 7)) * 4.4, a = hash(i, 8) * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r * 0.7;
    if (Math.abs(x) < 4.2 && Math.abs(z) < 0.55 && hash(i, 4) < 0.6) continue; // keep the eagle line readable
    e.set((hash(i, 9) - 0.5) * 0.5, hash(i, 10) * 6, (hash(i, 11) - 0.5) * 0.5); q.setFromEuler(e);
    const s = 0.6 + hash(i, 12) * 0.9; sc.set(s, s * (0.7 + hash(i, 13)), s);
    grass.setMatrixAt(i, m4.compose(v.set(x, 0, z), q, sc));
    grass.setColorAt(i, cc.set('#5f9a2e').lerp(new T.Color('#a6cc55'), hash(i, 14)));
  }
  grass.receiveShadow = true; scene.add(grass); W.grass = grass;

  // rocks on perch edge
  const rockGeo = new T.DodecahedronGeometry(0.25, 1);
  { const p = rockGeo.attributes.position; for (let i = 0; i < p.count; i++) { const k = 0.8 + fbm(p.getX(i) * 6, p.getY(i) * 6 + p.getZ(i) * 3) * 0.4; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * 0.7, p.getZ(i) * k); } rockGeo.computeVertexNormals(); }
  const rocks = new T.InstancedMesh(rockGeo, new T.MeshStandardMaterial({ color: '#8a8178', roughness: 0.9, flatShading: true }), 26);
  for (let i = 0; i < 26; i++) {
    const a = (i / 26) * Math.PI * 2 + hash(i, 2), r = 3.9 + hash(i, 3) * 0.6, s = 0.6 + hash(i, 4) * 1.4;
    rocks.setMatrixAt(i, m4.compose(v.set(Math.cos(a) * r, 0.05, Math.sin(a) * r * 0.7), q.setFromEuler(e.set(0, hash(i, 5) * 6, 0)), sc.set(s, s, s)));
  }
  rocks.castShadow = rocks.receiveShadow = true; scene.add(rocks);

  // pines: on perch rim and across the valley
  const trunk = new T.CylinderGeometry(0.06, 0.09, 0.6, 6); trunk.translate(0, 0.3, 0);
  const crown = [0, 1, 2, 3, 4, 5].map((k) => {
    const g = new T.ConeGeometry(0.66 - k * 0.1, 0.62, 14, 3); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), r = Math.hypot(x, z);
      const jag = 1 + 0.22 * Math.sin(a * 7 + k) * (0.5 - y / 0.62 + 0.5), droop = y < -0.2 ? -0.08 * (r / 0.66) : 0;
      p.setXYZ(i, x * jag, y + droop, z * jag); }
    g.computeVertexNormals(); g.translate(0, 0.7 + k * 0.33, 0); return g; });
  const N = 420, trunks = new T.InstancedMesh(trunk, new T.MeshStandardMaterial({ color: '#5b3d26' }), N);
  const crowns = crown.map(() => new T.InstancedMesh(crown[0], new T.MeshStandardMaterial({ color: '#ffffff', roughness: 0.85 }), N));
  crowns.forEach((c, k) => (c.geometry = crown[k]));
  let n = 0;
  const place = (x, y, z, s) => {
    m4.compose(v.set(x, y, z), q.setFromEuler(e.set(0, hash(n, 1) * 6, 0)), sc.set(s, s * (0.9 + hash(n, 2) * 0.4), s));
    trunks.setMatrixAt(n, m4); crowns.forEach((c) => { c.setMatrixAt(n, m4); c.setColorAt(n, cc.set('#1d4423').lerp(new T.Color('#33682f'), hash(n, 3))); }); n++;
  };
  [[-4.2, -1.2], [3.9, -1.5], [-2.6, -2.6], [2.4, -2.7], [0.6, -3.0], [-1.0, -3.1]].forEach(([x, z], i) => place(x, 0, z, 0.9 + hash(i, 9) * 0.5));
  for (let i = 0; n < N && i < 5000; i++) {
    const x = (hash(i, 21) - 0.5) * 160, z = -15 - hash(i, 22) * 90, y = heightAt(x, z);
    if (y > 6 || y < -6.5) continue;
    place(x, y, z, 1.4 + hash(i, 23) * 1.6);
  }
  trunks.count = n; crowns.forEach((c) => (c.count = n));
  trunks.castShadow = true; crowns.forEach((c) => { c.castShadow = true; scene.add(c); }); scene.add(trunks);

  // soft clouds (sprites)
  const cc2 = document.createElement('canvas'); cc2.width = cc2.height = 256; const g2 = cc2.getContext('2d');
  for (let i = 0; i < 14; i++) { const x = 60 + hash(i, 1) * 136, y = 100 + hash(i, 2) * 70, r = 30 + hash(i, 3) * 50; const gr = g2.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g2.fillStyle = gr; g2.fillRect(0, 0, 256, 256); }
  const ct = new T.CanvasTexture(cc2); ct.colorSpace = T.SRGBColorSpace;
  W.clouds = [];
  for (let i = 0; i < 12; i++) {
    const sp = new T.Sprite(new T.SpriteMaterial({ map: ct, transparent: true, depthWrite: false, fog: true }));
    sp.position.set(-70 + i * 13 + hash(i, 5) * 6, 16 + hash(i, 6) * 14, -50 - hash(i, 7) * 40); const s = 18 + hash(i, 8) * 16; sp.scale.set(s, s * 0.55, 1);
    scene.add(sp); W.clouds.push(sp);
  }
  W.skies = {
    sunrise: skyTex(T, [[0, '#3a6fd1'], [0.45, '#8fb6f0'], [0.7, '#ffc79a'], [1, '#ffe1b8']]),
    day: skyTex(T, [[0, '#2f7fe0'], [0.6, '#8cc6ff'], [1, '#d8efff']]),
    storm: skyTex(T, [[0, '#1b1a2e'], [0.6, '#3a3a52'], [1, '#55566b']]),
  };
  return W;
}
