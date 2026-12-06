// Realistic environment kit: physical sky (+ matching env lighting), layered noise clouds,
// slope-aware terrain with detail texture, rocky perch, grass, 3D near pines + billboard forest,
// rippling lake, wind sway, and a storm system (low clouds, slanted rain, branching lightning).
import { Sky } from 'three/addons/objects/Sky.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

function hash(x, y) { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export function fbm(x, y, o = 5) { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5; } return s; }
const ridge = (x, y) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < 6; i++) { s += a * (1 - Math.abs(vnoise(x * f, y * f) * 2 - 1)) ** 2; f *= 2.1; a *= 0.5; } return s; };
export function heightAt(x, z) {
  const d = Math.hypot(x, z + 10), mount = Math.min(1, Math.max(0, (d - 26) / 90));
  const wx = x + (fbm(x * 0.008, z * 0.008, 3) - 0.5) * 60, wz = z + (fbm(x * 0.008 + 7, z * 0.008, 3) - 0.5) * 60; // domain warp
  let r = 0, a = 0.5, f = 0.011; for (let i = 0; i < 6; i++) { r += a * (1 - Math.abs(vnoise(wx * f, wz * f) * 2 - 1)) ** 2.2; f *= 2.05; a *= 0.42; }
  return -7 + Math.pow(r, 1.5) * 105 * Math.pow(mount, 1.4) + fbm(x * 0.06, z * 0.06, 4) * 2.4 + fbm(x * 0.4, z * 0.4, 3) * 0.35;
}
const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
const texOf = (T, c, srgb = true, rep = 1) => { const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; return t; };
function noiseCanvas(size, scale, oct, fn) {
  return canvas(size, size, (g) => {
    const img = g.createImageData(size, size);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const u = x / size, v = y / size, f = (a, b) => fbm(a * scale, b * scale, oct); // tileable 4-corner blend
      const n = f(u, v) * (1 - u) * (1 - v) + f(u + 1, v) * u * (1 - v) + f(u, v + 1) * (1 - u) * v + f(u + 1, v + 1) * u * v;
      img.data.set(fn(n, u, v), (y * size + x) * 4);
    }
    g.putImageData(img, 0, 0);
  });
}
// shader hook: wind sway proportional to local height
function addSway(mat, uniforms, k = 1) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = uniforms.uTime; sh.uniforms.uWind = uniforms.uWind;
    sh.vertexShader = 'uniform float uTime; uniform float uWind;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      float hh = max(position.y, 0.0);
      #ifdef USE_INSTANCING
        vec3 ip = instanceMatrix[3].xyz;
      #else
        vec3 ip = vec3(0.0);
      #endif
      float ph = ip.x * 0.37 + ip.z * 0.21;
      float sw = (sin(uTime * 1.7 + ph) * 0.6 + sin(uTime * 3.9 + ph * 1.7) * 0.4) * uWind * ${k.toFixed(3)};
      transformed.x += sw * hh * hh; transformed.z += sw * 0.4 * hh * hh;`);
  };
}

export function buildWorld(T, scene, renderer) {
  const W = { world: new T.Group(), u: { uTime: { value: 0 }, uWind: { value: 0.02 } } };
  scene.add(W.world);
  const pm = new T.PMREMGenerator(renderer);

  // ---- physical sky presets (+ environment maps baked from each)
  W.sky = new Sky(); W.sky.scale.setScalar(4000); scene.add(W.sky);
  const preset = (elev, az, turb, ray, mie) => {
    const sun = new T.Vector3().setFromSphericalCoords(1, T.MathUtils.degToRad(90 - elev), T.MathUtils.degToRad(az));
    const sc = new T.Scene(), sk = new Sky(); sk.scale.setScalar(4000); const u = sk.material.uniforms;
    u.turbidity.value = turb; u.rayleigh.value = ray; u.mieCoefficient.value = mie; u.mieDirectionalG.value = 0.8; u.sunPosition.value.copy(sun); sc.add(sk);
    return { turb, ray, mie, sun, env: pm.fromScene(sc, 0, 1, 5000).texture };
  };
  W.presets = { sunrise: preset(14, 215, 2.2, 2.4, 0.005), day: preset(40, 200, 1.8, 1.6, 0.003) };
  const grad = (stops) => texOf(T, canvas(4, 1024, (g) => { const gr = g.createLinearGradient(0, 0, 0, 1024); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, 4, 1024); }));
  W.bg = { sunrise: grad([[0, '#1f5fbf'], [0.35, '#4f8fe0'], [0.52, '#9cc3f0'], [0.6, '#ffd6a8'], [0.66, '#ffb98a'], [1, '#ffb98a']]), day: grad([[0, '#1a62d6'], [0.4, '#4f97ee'], [0.6, '#bfe0ff'], [1, '#e6f3ff']]) };
  W.stormBg = texOf(T, canvas(4, 512, (g) => { const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#16171f'); gr.addColorStop(0.55, '#2c2f3a'); gr.addColorStop(1, '#4a4f5c'); g.fillStyle = gr; g.fillRect(0, 0, 4, 512); }));
  W.stormEnv = pm.fromScene((() => { const s = new T.Scene(); s.background = new T.Color('#3a3e4a'); return s; })(), 0).texture;

  // ---- detail textures
  const detail = texOf(T, noiseCanvas(256, 8, 4, (n) => { const v = 150 + n * 105; return [v, v, v, 255]; }), true, 90);
  const bump = texOf(T, noiseCanvas(256, 16, 3, (n) => { const v = n * 255; return [v, v, v, 255]; }), false, 90);

  // ---- terrain with slope-aware colouring
  const geo = new T.PlaneGeometry(420, 420, 320, 320).rotateX(-Math.PI / 2);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) pos.setY(i, heightAt(pos.getX(i), pos.getZ(i)));
  geo.computeVertexNormals();
  const nrm = geo.attributes.normal, col = new Float32Array(pos.count * 3), cc = new T.Color(), C = (h) => new T.Color(h);
  const tmpRock = new T.Color(), grassA = C('#4d6b2a'), grassB = C('#6f8a3a'), dirt = C('#6b5a44'), rockA = C('#6e665e'), rockB = C('#4f4a45'), snow = C('#f3f6fa'), forest = C('#2e4a24');
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), up = nrm.getY(i), n = fbm(x * 0.15, z * 0.15, 4), n2 = fbm(x * 0.6 + 9, z * 0.6, 3);
    const ss = (a, b, v) => { const k = Math.min(1, Math.max(0, (v - a) / (b - a))); return k * k * (3 - 2 * k); };
    cc.copy(grassA).lerp(grassB, n);
    if (y > -5 && y < 10) cc.lerp(forest, ss(0.42, 0.55, n2) * 0.65);
    cc.lerp(dirt, ss(0.86, 0.74, up) * 0.8);                                  // soft slope blend
    cc.lerp(tmpRock.copy(rockA).lerp(rockB, n), ss(0.78, 0.6, up));           // cliffs to rock
    cc.lerp(tmpRock.copy(rockA).lerp(rockB, n2), ss(12, 22, y) * 0.85);       // above treeline
    cc.lerp(snow, ss(28 + n * 10, 36 + n * 10, y) * ss(0.45, 0.7, up));      // snow settles on flatter high ground
    if (y < -6.4) cc.lerp(dirt, 0.5);
    col.set([cc.r, cc.g, cc.b], i * 3);
  }
  geo.setAttribute('color', new T.BufferAttribute(col, 3));
  W.land = new T.Mesh(geo, new T.MeshStandardMaterial({ vertexColors: true, map: detail, bumpMap: bump, bumpScale: 1.5, roughness: 0.95 }));
  W.land.receiveShadow = true; W.world.add(W.land);

  // ---- lake with animated ripple normals
  const wn = texOf(T, noiseCanvas(256, 10, 4, (n, u, v) => { const a = fbm(u * 10 + 0.01, v * 10, 4) - fbm(u * 10, v * 10, 4), b = fbm(u * 10, v * 10 + 0.01, 4) - fbm(u * 10, v * 10, 4); return [128 + a * 3000, 128 + b * 3000, 255, 255]; }), false, 30);
  W.waterNormal = wn;
  W.water = new T.Mesh(new T.CircleGeometry(70, 96).rotateX(-Math.PI / 2), new T.MeshPhysicalMaterial({ color: '#1d4f5e', roughness: 0.06, metalness: 0.1, normalMap: wn, normalScale: new T.Vector2(0.35, 0.35), clearcoat: 1, clearcoatRoughness: 0.05 }));
  W.water.position.set(-6, -3, -8); W.world.add(W.water);

  // ---- rocky perch
  const cg = new T.CylinderGeometry(4.6, 6.8, 12, 96, 60, false);
  const cp = cg.attributes.position, ccol = new Float32Array(cp.count * 3);
  const strataA = C('#8a7563'), strataB = C('#5d4e42'), moss = C('#4f6b2c');
  for (let i = 0; i < cp.count; i++) {
    const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i), a = Math.atan2(z, x), top = y > 5.9;
    const k = top ? 1 : 1 + (fbm(a * 3 + 10, y * 0.35, 6) - 0.5) * 0.4 + (ridge(a * 2.5, y * 0.2) - 0.3) * 0.18 + Math.floor(y * 1.3 + fbm(a * 4, y, 2) * 2) * 0.004;
    cp.setX(i, x * k); cp.setZ(i, z * k * 0.7);
    const n = fbm(a * 8, y * 1.2, 4), st = Math.sin(y * 4 + n * 4) * 0.5 + 0.5;
    cc.copy(strataA).lerp(strataB, st * 0.7 + n * 0.3);
    if (y > 5.2 - n * 0.8) cc.lerp(moss, 0.8);
    ccol.set([cc.r, cc.g, cc.b], i * 3);
  }
  cg.setAttribute('color', new T.BufferAttribute(ccol, 3)); cg.computeVertexNormals();
  const rockBump = texOf(T, noiseCanvas(256, 12, 5, (n) => { const v = n * 255; return [v, v, v, 255]; }), false, 6);
  const cliffMap = detail.clone(); cliffMap.repeat.set(8, 8);
  W.cliff = new T.Mesh(cg, new T.MeshStandardMaterial({ vertexColors: true, map: cliffMap, bumpMap: rockBump, bumpScale: 4, roughness: 0.92 }));
  W.cliff.position.y = -6; W.cliff.castShadow = W.cliff.receiveShadow = true; W.world.add(W.cliff);
  const topTex = texOf(T, noiseCanvas(256, 6, 4, (n) => { const g = 90 + n * 80; return [g * 0.62, g, g * 0.38, 255]; }), true, 7);
  const top = new T.Mesh(new T.CircleGeometry(4.6, 96).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map: topTex, bumpMap: bump, bumpScale: 1, roughness: 1 }));
  top.scale.z = 0.7; top.position.y = 0.01; top.receiveShadow = true; W.world.add(top);

  // ---- grass (instanced, wind sway)
  const blade = new T.PlaneGeometry(0.03, 0.22, 1, 4); { const p = blade.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) + 0.11; p.setY(i, y); p.setX(i, p.getX(i) * (1 - y / 0.22)); p.setZ(i, y * y * 0.8); } blade.computeVertexNormals(); }
  const grassM = new T.MeshStandardMaterial({ color: '#ffffff', roughness: 0.85, side: T.DoubleSide }); addSway(grassM, W.u, 3);
  const NG = 14000, grass = new T.InstancedMesh(blade, grassM, NG);
  const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), sc = new T.Vector3();
  let ng = 0;
  for (let i = 0; i < NG; i++) {
    const r = Math.sqrt(hash(i, 7)) * 4.5, a = hash(i, 8) * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r * 0.7;
    if (Math.abs(z) < 0.45 && Math.abs(x) < 4.3 && hash(i, 4) < 0.75) continue; // keep feet visible on the eagle line
    e.set((hash(i, 9) - 0.5) * 0.4, hash(i, 10) * 6.28, (hash(i, 11) - 0.5) * 0.4); q.setFromEuler(e);
    const s = 0.6 + hash(i, 12) * 1.0; sc.set(s, s * (0.6 + hash(i, 13) * 0.9), s);
    grass.setMatrixAt(ng, m4.compose(v.set(x, 0, z), q, sc));
    grass.setColorAt(ng++, cc.set('#4f7d25').lerp(C('#a8b860'), hash(i, 14) * 0.7).multiplyScalar(0.8 + hash(i, 15) * 0.3));
  }
  grass.count = ng; grass.receiveShadow = true; W.world.add(grass);

  // ---- wildflowers (colour accents)
  const petals = mergeGeometries([0, 1, 2, 3, 4].map((k) => { const g = new T.SphereGeometry(0.03, 6, 3); g.scale(1, 0.18, 0.55); g.translate(0.032, 0, 0); g.rotateY(k * Math.PI * 2 / 5); g.rotateX(-0.25); return g; }));
  petals.translate(0, 0.24, 0);
  const center = new T.SphereGeometry(0.016, 6, 4); center.scale(1, 0.6, 1); center.translate(0, 0.245, 0);
  const stem = new T.CylinderGeometry(0.004, 0.005, 0.24, 5); stem.translate(0, 0.12, 0);
  const NFL = 600, flowers = new T.InstancedMesh(petals, new T.MeshStandardMaterial({ color: '#ffffff', roughness: 0.55, side: T.DoubleSide }), NFL);
  const centers = new T.InstancedMesh(center, new T.MeshStandardMaterial({ color: '#ffc61a', roughness: 0.7 }), NFL);
  const stems = new T.InstancedMesh(stem, new T.MeshStandardMaterial({ color: '#3f7a24', roughness: 0.8 }), NFL);
  const fcols = ['#ffd23f', '#b06cff', '#ffffff', '#ff6b9a', '#ff8c2a', '#5aa9ff']; let nfl = 0;
  for (let i = 0; i < 3000 && nfl < NFL; i++) {
    const r = 1.2 + Math.sqrt(hash(i, 51)) * 3.2, a = hash(i, 52) * 6.28, x = Math.cos(a) * r, z = Math.sin(a) * r * 0.7;
    if (Math.abs(z) < 0.6 && Math.abs(x) < 4.3) continue; if (fbm(x * 0.8, z * 0.8, 2) < 0.48) continue;
    const s2 = 0.8 + hash(i, 53) * 0.7; m4.compose(v.set(x, 0, z), q.setFromEuler(e.set((hash(i, 56) - 0.5) * 0.3, hash(i, 54) * 6, (hash(i, 57) - 0.5) * 0.3)), sc.set(s2, s2 * (0.75 + hash(i, 55) * 0.5), s2));
    flowers.setMatrixAt(nfl, m4); centers.setMatrixAt(nfl, m4); stems.setMatrixAt(nfl, m4);
    flowers.setColorAt(nfl++, cc.set(fcols[Math.floor(hash(Math.floor(x * 1.3), Math.floor(z * 1.3)) * fcols.length)])); // colour patches
  }
  [flowers, centers, stems].forEach((f) => { f.count = nfl; f.castShadow = false; W.world.add(f); });

  // ---- perch rocks
  const rockGeo = new T.IcosahedronGeometry(0.25, 3);
  { const p = rockGeo.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 0.75 + fbm(v.x * 5 + 3, v.y * 5 + v.z * 4, 4) * 0.5; v.multiplyScalar(k); v.y *= 0.65; p.setXYZ(i, v.x, v.y, v.z); } rockGeo.computeVertexNormals(); }
  const rockMap = detail.clone(); rockMap.repeat.set(1, 1);
  const rocks = new T.InstancedMesh(rockGeo, new T.MeshStandardMaterial({ color: '#ffffff', map: rockMap, bumpMap: rockBump, bumpScale: 3, roughness: 0.9 }), 30);
  for (let i = 0; i < 30; i++) { const a = (i / 30) * 6.28 + hash(i, 2), r = 3.8 + hash(i, 3) * 0.7, s = 0.6 + hash(i, 4) * 1.6; rocks.setMatrixAt(i, m4.compose(v.set(Math.cos(a) * r, 0.04, Math.sin(a) * r * 0.7), q.setFromEuler(e.set(0, hash(i, 5) * 6, 0)), sc.set(s, s, s))); rocks.setColorAt(i, cc.set('#8d857c').multiplyScalar(0.7 + hash(i, 6) * 0.5)); }
  rocks.castShadow = rocks.receiveShadow = true; W.world.add(rocks);

  // ---- pines: needle texture for near 3D trees, painted billboards for the far forest
  const needles = texOf(T, canvas(256, 256, (g) => { g.fillStyle = '#2d4a26'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 2500; i++) { const x = hash(i, 1) * 256, y = hash(i, 2) * 256; g.strokeStyle = ['#1c3318', '#3e6232', '#27421f', '#527a3c'][i % 4]; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 6, y + 10); g.stroke(); } }), true, 3);
  const trunkMap = detail.clone(); trunkMap.repeat.set(1, 4);
  const trunkM = new T.MeshStandardMaterial({ color: '#5a4030', roughness: 0.95, map: trunkMap });
  const nearM = new T.MeshStandardMaterial({ color: '#ffffff', map: needles, roughness: 0.9, side: T.DoubleSide }); addSway(nearM, W.u, 0.15);
  const tier = (k) => { const g = new T.ConeGeometry(0.8 - k * 0.052, 0.5, 22, 4, true); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), r = Math.hypot(x, z), jag = 1 + 0.45 * Math.abs(Math.sin(a * 11 + k * 2.3)) * (0.5 - y / 0.5) + (hash(i, k) - 0.5) * 0.12; p.setXYZ(i, x * jag, y - 0.22 * r * r, z * jag); } g.computeVertexNormals(); g.translate(0, 0.6 + k * 0.19, 0); return g; };
  const tiers = [...Array(14)].map((_, k) => tier(k)), trunkG = new T.CylinderGeometry(0.05, 0.1, 1, 8); trunkG.translate(0, 0.5, 0);
  [[-4.3, -1.3, 1.3], [4.0, -1.6, 1.15], [-2.7, -2.7, 1.5], [2.5, -2.8, 1.4], [0.7, -3.1, 1.7], [-1.1, -3.2, 1.25]].forEach(([x, z, s], j) => {
    const t = new T.Group(); t.position.set(x, 0, z); t.scale.setScalar(s); t.rotation.y = j;
    t.add(new T.Mesh(trunkG, trunkM));
    for (const g of tiers) { const m = new T.Mesh(g, nearM); m.castShadow = true; m.receiveShadow = true; t.add(m); }
    W.world.add(t);
  });
  const bb = texOf(T, canvas(256, 512, (g) => {
    g.fillStyle = '#3b2a1c'; g.fillRect(122, 380, 12, 132);
    for (let k = 0; k < 14; k++) { const y = 40 + k * 26, w = 18 + k * 8; for (let i = 0; i < 70; i++) { const s = hash(k * 100 + i, 3), x = 128 + (s - 0.5) * 2 * w, yy = y + hash(k * 100 + i, 4) * 34 * (1 - Math.abs(s - 0.5)); g.strokeStyle = ['#1a3317', '#2b4a24', '#3d6331', '#22401d'][i % 4]; g.lineWidth = 2 + hash(i, k) * 2; g.beginPath(); g.moveTo(128, y); g.lineTo(x, yy + 8); g.stroke(); } }
  }), true, 1);
  bb.wrapS = bb.wrapT = T.ClampToEdgeWrapping;
  const cross = new T.PlaneGeometry(1, 2); cross.translate(0, 1, 0); const cross2 = cross.clone().rotateY(Math.PI / 2);
  const crossGeo = new T.BufferGeometry(); { const a = cross.toNonIndexed(), b = cross2.toNonIndexed(); for (const k of ['position', 'normal', 'uv']) { const A = a.attributes[k], B = b.attributes[k], out = new Float32Array(A.array.length + B.array.length); out.set(A.array); out.set(B.array, A.array.length); crossGeo.setAttribute(k, new T.BufferAttribute(out, A.itemSize)); } }
  const billM = new T.MeshStandardMaterial({ map: bb, alphaTest: 0.5, side: T.DoubleSide, roughness: 0.95 }); addSway(billM, W.u, 0.05);
  const NF = 2200, forestM = new T.InstancedMesh(crossGeo, billM, NF); let nf = 0;
  for (let i = 0; nf < NF && i < 40000; i++) {
    const x = (hash(i, 21) - 0.5) * 260, z = 20 - hash(i, 22) * 200, y = heightAt(x, z);
    if (Math.hypot(x, z * 1.4) < 32 || y > 12 + hash(i, 5) * 5 || y < -6.6 || fbm(x * 0.05, z * 0.05, 3) < 0.42) continue;
    const s = 2.2 + hash(i, 23) * 2.6; forestM.setMatrixAt(nf, m4.compose(v.set(x, y - 0.2, z), q.setFromEuler(e.set(0, hash(i, 24) * 3, 0)), sc.set(s * 0.8, s, s * 0.8)));
    forestM.setColorAt(nf++, cc.set('#ffffff').multiplyScalar(0.65 + hash(i, 25) * 0.4));
  }
  forestM.count = nf; W.world.add(forestM);

  // ---- clouds: fbm cumulus sprites (fair weather high, storm low and dark)
  const cloudTex = [0, 1, 2].map((k) => {
    const t = texOf(T, noiseCanvas(256, 4 + k, 5, (n, u, vv) => {
      const dx = (u - 0.5) * 2, dy = (vv - 0.55) * 2.6, fall = Math.max(0, 1 - Math.hypot(dx, dy)), a = Math.max(0, (n - 0.38) * 2.2) * fall * fall;
      const shade = 255 - Math.max(0, vv - 0.45) * 160; return [shade, shade, Math.min(255, shade + 6), Math.min(255, a * 300)];
    }), true); t.wrapS = t.wrapT = T.ClampToEdgeWrapping; return t;
  });
  W.clouds = []; W.storm = [];
  for (let i = 0; i < 46; i++) {
    const sp = new T.Sprite(new T.SpriteMaterial({ map: cloudTex[i % 3], transparent: true, depthWrite: false, fog: false }));
    sp.position.set((hash(i, 5) - 0.5) * 500, 40 + hash(i, 6) * 60, -120 - hash(i, 7) * 220); const s = 60 + hash(i, 8) * 90; sp.scale.set(s, s * 0.5, 1);
    sp.userData.x0 = sp.position.x; scene.add(sp); W.clouds.push(sp);
  }
  for (let i = 0; i < 70; i++) {
    const sp = new T.Sprite(new T.SpriteMaterial({ map: cloudTex[i % 3], transparent: true, depthWrite: false, color: '#3a3d48', opacity: 0.95, fog: false }));
    sp.position.set((hash(i, 31) - 0.5) * 120, 14 + hash(i, 32) * 14, -10 - hash(i, 33) * 90); const s = 22 + hash(i, 34) * 30; sp.scale.set(s, s * 0.55, 1);
    sp.userData.x0 = sp.position.x; sp.visible = false; scene.add(sp); W.storm.push(sp);
  }

  // ---- rain (camera-relative, wind-slanted) + lightning
  const NR = 3000, rp = new Float32Array(NR * 6); W.rainSeed = new Float32Array(NR * 3);
  for (let i = 0; i < NR; i++) W.rainSeed.set([(hash(i, 41) - 0.5) * 24, hash(i, 42) * 18, -hash(i, 43) * 22 + 3], i * 3);
  W.rain = new T.LineSegments(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(rp, 3)), new T.LineBasicMaterial({ color: '#b9c4d6', transparent: true, opacity: 0.38 }));
  W.rain.frustumCulled = false; W.rain.visible = false; scene.add(W.rain);
  const boltM = new T.MeshBasicMaterial({ color: '#e8eeff', fog: false }), glowM = new T.MeshBasicMaterial({ color: '#9fb4ff', transparent: true, opacity: 0.35, depthWrite: false, fog: false });
  W.bolts = [0, 1, 2].map((k) => {
    const g = new T.Group();
    const seg = (start, n, len, w) => { const pts = [start.clone()]; let c = start.clone(); for (let i = 0; i < n; i++) { c = c.clone().add(new T.Vector3((hash(k * 50 + i, n) - 0.5) * len * 1.4, -len, (hash(i, k + 7) - 0.5) * len * 0.4)); pts.push(c); }
      const curve = new T.CatmullRomCurve3(pts, false, 'catmullrom', 0.1); g.add(new T.Mesh(new T.TubeGeometry(curve, n * 4, w, 4), boltM)); g.add(new T.Mesh(new T.TubeGeometry(curve, n * 4, w * 5, 6), glowM)); return pts; };
    const main = seg(new T.Vector3((hash(k, 1) - 0.5) * 60, 34, -40 - hash(k, 2) * 40), 14, 3, 0.12); [4, 8].forEach((j) => seg(main[j], 5, 2, 0.06));
    g.visible = false; scene.add(g); return g;
  });
  W.flashLight = new T.AmbientLight('#cdd6ff', 0); scene.add(W.flashLight);
  return W;
}

// per-frame environment update. mode: 'sunrise' | 'day' | 'storm'
export function updateWorld(W, T, scene, t, cam, mode) {
  const storm = mode === 'storm';
  W.u.uTime.value = t; W.u.uWind.value = storm ? 0.18 : 0.025;
  W.waterNormal.offset.set(t * 0.01, t * 0.006);
  W.sky.visible = false; W.rain.visible = storm; W.storm.forEach((c) => (c.visible = storm));
  W.clouds.forEach((c, i) => { c.visible = !storm; c.position.x = c.userData.x0 + t * (0.6 + (i % 5) * 0.2); });
  if (storm) {
    scene.background = W.stormBg; scene.environment = W.stormEnv;
    W.storm.forEach((c, i) => { c.position.x = c.userData.x0 + t * 4.5 + Math.sin(i) * 3; c.material.rotation = Math.sin(t * 0.2 + i) * 0.1; });
    const pa = W.rain.geometry.attributes.position.array, s = W.rainSeed;
    for (let i = 0; i < s.length / 3; i++) { const y = ((s[i * 3 + 1] - t * 22) % 18 + 18) % 18 - 9, x = s[i * 3] + (y + 9) * 0.25, z = s[i * 3 + 2]; pa.set([x, y, z, x - 0.18, y - 0.75, z], i * 6); }
    W.rain.geometry.attributes.position.needsUpdate = true; W.rain.position.copy(cam.position); W.rain.quaternion.copy(cam.quaternion);
    const strikes = [0.35, 2.1, 3.6, 5.2, 7.4, 9.1]; let fl = 0, which = -1;
    strikes.forEach((st, j) => { const d = (t % 10.5) - st; if (d >= 0 && d < 0.32) { fl = d < 0.06 ? 1 : d < 0.12 ? 0.25 : d < 0.18 ? 0.8 : Math.max(0, 1 - (d - 0.18) / 0.14) * 0.4; which = j % 3; } });
    W.bolts.forEach((b, j) => (b.visible = j === which && fl > 0.2));
    W.flashLight.intensity = fl * 4.5; W.flash = fl;
  } else {
    const p = W.presets[mode], u = W.sky.material.uniforms;
    u.turbidity.value = p.turb; u.rayleigh.value = p.ray; u.mieCoefficient.value = p.mie; u.sunPosition.value.copy(p.sun);
    scene.background = W.bg[mode]; scene.environment = p.env; W.bolts.forEach((b) => (b.visible = false)); W.flashLight.intensity = 0; W.flash = 0;
  }
}
