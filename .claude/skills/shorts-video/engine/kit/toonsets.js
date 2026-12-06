// Toon set pieces (Stick Man preset, L5), first built for "What If You Fell Through the Earth?".
// Each builder fills a THREE.Group you position first (G.position.x = ...) and returns handles for per-frame updates.
//  buildEarthCutaway: procedural planet with a 90° wedge cut toward +z, layered cut faces (crust/mantle/outer/inner
//    core), axis tunnel, pins, layer tag sprites, stars, halo, moon. Returns {spaceBg, earthClouds, labels}.
//  buildTunnel: rocky flat-shaded shaft (strata crust above o.boundaryY, glowing-vein mantle below), embedded rocks,
//    crystals, fossil, headlamp + lava light, speed lines, embers, suit-up puffs. Drive with updateTunnel/updatePuffs.
//  buildBeach: dunes with a hole, lipped shaft, animated toon sea + foam, palm, striped umbrella, chair, cooler,
//    beach ball, sandcastle with flag, towel, starfish, shells, sailboat, seagulls (o.u = sway uniforms). updateBeach.
//  buildCoreChamber: glowing swirl dome, floating outlined rocks, magma blobs, sign. updateCoreChamber.
import { toon, outline, sway, holeDiscard, tagSprite } from './toon.js';
import { fbm } from './terrain.js';
const RED = '#ff2e3f';
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };

// ---------- B: Earth cut-away ----------
export function buildEarthCutaway(T, G, o = {}) {
  const core = {};
  const c = document.createElement('canvas'); c.width = 4; c.height = 512; const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#05061a'); gr.addColorStop(0.6, '#141a4a'); gr.addColorStop(1, '#2b2266'); g.fillStyle = gr; g.fillRect(0, 0, 4, 512);
  core.spaceBg = new T.CanvasTexture(c); core.spaceBg.colorSpace = T.SRGBColorSpace;
  G.add(new T.HemisphereLight('#bcd4ff', '#2a2050', 1.1));
  const key = new T.DirectionalLight('#fff4e0', 2.6); key.position.set(-14, 10, 16); G.add(key); G.add(key.target);
  // stars + twinkle
  const sp = new Float32Array(2400 * 3); for (let i = 0; i < 2400; i++) { const u = H(i, 1) * 2 - 1, a = H(i, 2) * 6.283, r = 90 + H(i, 3) * 40; sp.set([Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r, -Math.abs(Math.sqrt(1 - u * u) * Math.sin(a) * r)], i * 3); }
  const stars = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(sp, 3)), new T.PointsMaterial({ color: '#ffffff', size: 0.55, sizeAttenuation: true, fog: false })); G.add(stars);
  // glow halo
  const hc = document.createElement('canvas'); hc.width = hc.height = 256; const hg = hc.getContext('2d'); const rg = hg.createRadialGradient(128, 128, 60, 128, 128, 128); rg.addColorStop(0, 'rgba(120,190,255,0.9)'); rg.addColorStop(0.55, 'rgba(90,150,255,0.35)'); rg.addColorStop(1, 'rgba(60,100,255,0)'); hg.fillStyle = rg; hg.fillRect(0, 0, 256, 256);
  const halo = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(hc), depthWrite: false, fog: false })); halo.scale.set(23, 23, 1); halo.position.z = -3; G.add(halo);
  // moon
  const moon = new T.Mesh(new T.SphereGeometry(1.4, 32, 24), toon(T, '#cfd3dc')); moon.position.set(13, 9, -14); outline(T, moon, 0.06); G.add(moon);
  for (let k = 0; k < 5; k++) { const cr = new T.Mesh(new T.SphereGeometry(0.22 + H(k, 4) * 0.2, 12, 8), toon(T, '#a9adb8')); const a = H(k, 5) * 6, b = H(k, 6) * 1.2 - 0.6; cr.position.set(Math.cos(a) * 1.25, Math.sin(b) * 1.1, Math.sin(a) * 0.6 + 0.9); cr.scale.z = 0.3; cr.lookAt(0, 0, 0); moon.add(cr); }

  const earth = new T.Group(); earth.rotation.y = 3 * Math.PI / 4; G.add(earth);
  // planet surface texture: oceans, continents with coastline, ice caps
  const W2 = 1024, H2 = 512, tc = document.createElement('canvas'); tc.width = W2; tc.height = H2; const tg = tc.getContext('2d'); const img = tg.createImageData(W2, H2);
  for (let y = 0; y < H2; y++) for (let x = 0; x < W2; x++) {
    const lon = x / W2 * Math.PI * 2, lat = (y / H2 - 0.5) * Math.PI; const px = Math.cos(lat) * Math.cos(lon), py = Math.sin(lat), pz = Math.cos(lat) * Math.sin(lon);
    const n = fbm(px * 1.6 + 5 + pz * 0.7, py * 1.6 + pz * 1.3 + 3, 5); let col;
    if (Math.abs(py) > 0.9) col = [245, 250, 255];
    else if (n > 0.53) { const m = fbm(px * 6, py * 6 + pz * 3, 3); col = n > 0.6 ? (m > 0.55 ? [196, 165, 110] : [92, 178, 74]) : [120, 196, 84]; if (n < 0.545) col = [40, 40, 40]; }
    else col = n > 0.5 ? [90, 200, 235] : [34, 138, 214];
    img.data.set([...col, 255], (y * W2 + x) * 4);
  }
  tg.putImageData(img, 0, 0); const etex = new T.CanvasTexture(tc); etex.colorSpace = T.SRGBColorSpace;
  const R = 8, rC = 7.5, rM = 4.37, rO = 1.53;
  const shell = new T.Mesh(new T.SphereGeometry(R, 128, 96, 0, Math.PI * 1.5), toon(T, '#ffffff', { map: etex })); outline(T, shell, 0.08); earth.add(shell);
  // cloud wisps
  const cc = document.createElement('canvas'); cc.width = 1024; cc.height = 512; const cg = cc.getContext('2d'); const ci = cg.createImageData(1024, 512);
  for (let y = 0; y < 512; y++) for (let x = 0; x < 1024; x++) { const lon = x / 1024 * 6.283, lat = (y / 512 - 0.5) * Math.PI; const n = fbm(Math.cos(lat) * Math.cos(lon) * 3 + 9, Math.sin(lat) * 3 + Math.cos(lat) * Math.sin(lon) * 2, 4); ci.data.set([255, 255, 255, n > 0.6 ? 235 : 0], (y * 1024 + x) * 4); }
  cg.putImageData(ci, 0, 0); const ctex = new T.CanvasTexture(cc); ctex.colorSpace = T.SRGBColorSpace;
  const clouds = new T.Mesh(new T.SphereGeometry(R * 1.015, 96, 64, 0, Math.PI * 1.5), toon(T, '#ffffff', { map: ctex, transparent: true, alphaTest: 0.5 })); earth.add(clouds); core.earthClouds = clouds;
  // cut faces: per layer annulus on both wedge planes, with painted detail
  const paint = (base, draw) => { const p = document.createElement('canvas'); p.width = p.height = 1024; const x = p.getContext('2d'); x.fillStyle = base; x.fillRect(0, 0, 1024, 1024); draw(x); const t = new T.CanvasTexture(p); t.colorSpace = T.SRGBColorSpace; return t; };
  const swirl = (x, cols, n, w) => { for (let i = 0; i < n; i++) { x.strokeStyle = cols[i % cols.length]; x.lineWidth = w * (0.5 + H(i, 9)); x.lineCap = 'round'; x.beginPath(); const cx = H(i, 1) * 1024, cy = H(i, 2) * 1024, r = 20 + H(i, 3) * 90; x.arc(cx, cy, r, H(i, 4) * 6, H(i, 4) * 6 + 2 + H(i, 5) * 3); x.stroke(); } };
  const mats = {
    crust: toon(T, '#ffffff', { map: paint('#9b6b43', (x) => { for (let i = 0; i < 60; i++) { x.fillStyle = ['#7b5233', '#b88757', '#8d8d8d'][i % 3]; x.beginPath(); x.arc(H(i, 1) * 1024, H(i, 2) * 1024, 6 + H(i, 3) * 14, 0, 7); x.fill(); } }), side: T.DoubleSide }),
    mantle: new T.MeshBasicMaterial({ map: paint('#e8552a', (x) => { const g2 = x.createRadialGradient(512, 512, 200, 512, 512, 512); g2.addColorStop(0, '#ff8a3a'); g2.addColorStop(1, '#c23b1e'); x.fillStyle = g2; x.fillRect(0, 0, 1024, 1024); swirl(x, ['#ff9a4a', '#d8481f', '#ff8a3a'], 45, 14); }), side: T.DoubleSide }),
    outer: new T.MeshBasicMaterial({ map: paint('#ffa31a', (x) => swirl(x, ['#ffc04a', '#ff8f1a', '#ffd46a'], 40, 12)), side: T.DoubleSide }),
    inner: new T.MeshBasicMaterial({ map: paint('#fff3b0', (x) => { const g2 = x.createRadialGradient(512, 512, 0, 512, 512, 512); g2.addColorStop(0, '#ffffff'); g2.addColorStop(1, '#ffd34d'); x.fillStyle = g2; x.fillRect(0, 0, 1024, 1024); }), side: T.DoubleSide }),
  };
  const ink = new T.MeshBasicMaterial({ color: '#111', side: T.DoubleSide });
  const faces = (r0, r1, mat, off = 0) => {
    const a = new T.RingGeometry(r0, r1, 96, 1, -Math.PI / 2, Math.PI); a.translate(0, 0, off); a.rotateY(Math.PI);
    const b = new T.RingGeometry(r0, r1, 96, 1, Math.PI / 2, Math.PI); b.translate(0, 0, off); b.rotateY(-Math.PI / 2);
    earth.add(new T.Mesh(a, mat), new T.Mesh(b, mat));
  };
  faces(rC, R, mats.crust); faces(rM, rC, mats.mantle); faces(rO, rM, mats.outer); faces(0.001, rO, mats.inner);
  for (const r of [R, rC, rM, rO]) faces(r - 0.05, r + 0.05, ink, 0.012);
  // tunnel along the axis (in the wedge corner)
  const tube = new T.Mesh(new T.CylinderGeometry(0.22, 0.22, 2 * R + 0.6, 24, 1, true), toon(T, '#efe6d6', { side: T.DoubleSide })); outline(T, tube, 0.04); earth.add(tube);
  // pins: start (top) and other side (bottom)
  for (const s of [1, -1]) { const pin = new T.Group(); const stick = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 1.0, 8), toon(T, '#eeeeee')); stick.position.y = 0.5; const ball = new T.Mesh(new T.SphereGeometry(0.22, 16, 12), toon(T, s > 0 ? RED : '#ffd23f')); ball.position.y = 1.05; outline(T, ball, 0.05); outline(T, stick, 0.04); pin.add(stick, ball); pin.position.set(0.35, s * R, 0.35); if (s < 0) pin.rotation.z = Math.PI; G.add(pin); }
  // layer labels on the right cut face
  const lab = (txt, d, y, h = 0.62) => { const s = tagSprite(T, txt, { h }); s.position.set(d / Math.SQRT2 + 0.9, y, d / Math.SQRT2 + 0.6); s.center.set(0, 0.5); G.add(s); return s; };
  core.labels = [lab('CRUST', 5.3, 5.6), lab('MANTLE', 3.6, 3.6), lab('OUTER CORE', 2.2, 1.7), lab('INNER CORE', 0.6, -0.3)];
  core.labels.push((() => { const s = tagSprite(T, 'YOU', { color: RED, h: 0.7 }); s.position.set(0.9, R + 1.4, 0.6); s.center.set(0, 0.5); G.add(s); return s; })());
  core.labels.push((() => { const s = tagSprite(T, 'OTHER SIDE', { color: '#d48800', h: 0.7 }); s.position.set(0.9, -R - 1.4, 0.6); s.center.set(0, 0.5); G.add(s); return s; })());
  return core;
}

// ---------- C: tunnel interior ----------
export function buildTunnel(T, G, o = {}) {
  const tun = {}; const L = o.length ?? 150, top = o.top ?? 12, yb = o.boundaryY ?? -20; // crust above yb, glowing mantle below
  const geo = new T.CylinderGeometry(3, 3, L, 56, L * 3, true); geo.translate(0, top - L / 2, 0);
  const p = geo.attributes.position, col = new Float32Array(p.count * 3), cl = new T.Color();
  const crustCols = ['#b98a5a', '#9a6b43', '#c9a576', '#8c8a86', '#a8794d'].map((h) => new T.Color(h));
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x);
    const n = fbm(Math.cos(a) * 2 + 7, y * 0.35 + Math.sin(a) * 2, 4), k = 1 + (n - 0.5) * 0.28 + (fbm(a * 4, y * 1.3, 2) - 0.5) * 0.08;
    p.setX(i, x * k); p.setZ(i, z * k);
    const band = Math.floor(y * 0.9 + n * 3);
    if (y > yb + fbm(a, y, 2) * 3) cl.copy(crustCols[((band % 5) + 5) % 5]);
    else { const v = fbm(Math.cos(a) * 3, y * 0.5 + Math.sin(a) * 3, 4); cl.set('#7a2c1a').lerp(new T.Color('#a8401f'), n); if (v > 0.62) cl.set('#ffb03a'); else if (v > 0.58) cl.set('#ff6a1f'); }
    col.set([cl.r, cl.g, cl.b], i * 3);
  }
  geo.setAttribute('color', new T.BufferAttribute(col, 3)); geo.computeVertexNormals();
  tun.shaft = new T.Group(); G.add(tun.shaft);
  const wall = new T.Mesh(geo, toon(T, '#ffffff', { vertexColors: true, side: T.BackSide, flatShading: true })); tun.shaft.add(wall); tun.wallMat = wall.material;
  // embedded rocks, crystals and a fossil
  const rk = new T.InstancedMesh(new T.DodecahedronGeometry(0.25, 0), toon(T, '#ffffff', { flatShading: true }), 260); const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), s3 = new T.Vector3();
  for (let i = 0; i < 260; i++) { const a = H(i, 1) * 6.283, y = top - H(i, 2) * L, r = 2.75; const sc = 0.5 + H(i, 3) * 1.4; rk.setMatrixAt(i, m4.compose(v.set(Math.cos(a) * r, y, Math.sin(a) * r), q.setFromEuler(e.set(H(i, 4) * 3, H(i, 5) * 3, 0)), s3.set(sc, sc * 0.7, sc))); rk.setColorAt(i, cl.set(y > yb ? ['#d8d2c8', '#9c968c', '#c2a37a'][i % 3] : ['#4a2a22', '#5e3428', '#ff9a3a'][i % 3])); }
  tun.shaft.add(rk);
  const cr = new T.InstancedMesh(new T.OctahedronGeometry(0.16, 0), toon(T, '#7ff0ff', { flatShading: true }), 40);
  for (let i = 0; i < 40; i++) { const a = H(i, 11) * 6.283, y = top - H(i, 12) * 30, r = 2.7; cr.setMatrixAt(i, m4.compose(v.set(Math.cos(a) * r, y, Math.sin(a) * r), q.setFromEuler(e.set(0, 0, (H(i, 13) - 0.5) * 1.5)), s3.set(1, 1.8, 1))); cr.setColorAt(i, cl.set(['#7ff0ff', '#c69bff', '#8dffb0'][i % 3])); }
  tun.shaft.add(cr);
  const fossil = new T.Group(); for (let i = 0; i < 7; i++) { const rib = new T.Mesh(new T.TorusGeometry(0.22 - i * 0.02, 0.03, 6, 16, Math.PI), toon(T, '#f3ead6')); rib.position.x = i * 0.12; rib.rotation.y = Math.PI / 2; fossil.add(rib); } const sk = new T.Mesh(new T.SphereGeometry(0.16, 12, 8), toon(T, '#f3ead6')); sk.position.x = -0.18; fossil.add(sk);
  fossil.position.set(-1.6, -6, -2.2); fossil.lookAt(0, -6, 0); tun.shaft.add(fossil);
  // lights
  G.add(new T.HemisphereLight('#ffe9cf', '#3a2418', 1.4));
  tun.head = new T.PointLight('#fff1d8', 14, 9, 1.4); tun.head.position.set(0.4, 1.2, 1.4); G.add(tun.head);
  tun.lava = new T.PointLight('#ff6a1f', 0, 14, 1.2); tun.lava.position.set(0, -3.5, 0); G.add(tun.lava);
  // speed lines + embers
  const NL = 170, lp = new Float32Array(NL * 6); tun.lines = { geo: new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(lp, 3)), seed: [...Array(NL)].map((_, i) => ({ a: H(i, 21) * 6.283, r: 0.9 + H(i, 22) * 1.6, y: H(i, 23) * 9 })) };
  tun.lineMesh = new T.LineSegments(tun.lines.geo, new T.LineBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.7, fog: false })); tun.lineMesh.frustumCulled = false; G.add(tun.lineMesh);
  const NE = 120, ep = new Float32Array(NE * 3); tun.embers = { geo: new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(ep, 3)), seed: [...Array(NE)].map((_, i) => ({ a: H(i, 31) * 6.283, r: 0.5 + H(i, 32) * 2.2, y: H(i, 33) * 9, ph: H(i, 34) * 6 })) };
  tun.emberMat = new T.PointsMaterial({ color: '#ffb02e', size: 0.09, transparent: true, opacity: 0, fog: false }); const em = new T.Points(tun.embers.geo, tun.emberMat); em.frustumCulled = false; G.add(em);
  // suit-up poof
  tun.puffs = [...Array(10)].map((_, i) => { const m = new T.Mesh(new T.IcosahedronGeometry(1, 2), toon(T, '#ffffff')); outline(T, m, 0.08); m.userData.a = i / 10 * 6.283; G.add(m); return m; });
  return tun;
}

// ---------- D: beach on the other side ----------
export function buildBeach(T, G, o = {}) {
  const sea = {}; const hx = G.position.x;
  const sun = new T.DirectionalLight('#fff1d6', 2.4); sun.position.set(6, 10, 7); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -0.0005; Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 40 }); G.add(sun, sun.target);
  const rim = new T.DirectionalLight('#cfe6ff', 1.4); rim.position.set(-4, 5, -8); G.add(rim); G.add(new T.HemisphereLight('#d6ecff', '#e8c98a', 1.3));
  const sandY = (x, z) => (z > -3 ? fbm(x * 0.3 + 3, z * 0.3, 3) * 0.25 - 0.08 : -0.08 - (-3 - z) * 0.09) + fbm(x * 2, z * 2, 2) * 0.03;
  const g = new T.PlaneGeometry(120, 120, 220, 220).rotateX(-Math.PI / 2); const p = g.attributes.position, col = new Float32Array(p.count * 3), c = new T.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, sandY(x, z)); const n = fbm(x * 0.4, z * 0.4, 3); c.set('#f7dc9c').lerp(new T.Color('#eac57d'), n); if (z < -2.6) c.lerp(new T.Color('#c9a56a'), Math.min(1, (-2.6 - z) / 1.4)); col.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute('color', new T.BufferAttribute(col, 3)); g.computeVertexNormals();
  const sand = new T.Mesh(g, holeDiscard(toon(T, '#ffffff', { vertexColors: true }), hx, 0, 0.55)); sand.receiveShadow = true; G.add(sand);
  // hole
  const shaft = new T.Mesh(new T.CylinderGeometry(0.55, 0.55, 6, 40, 1, true), toon(T, '#9c7442', { side: T.BackSide })); shaft.position.y = -3; G.add(shaft);
  const bot = new T.Mesh(new T.CircleGeometry(0.55, 40).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#120b06' })); bot.position.y = -1.3; G.add(bot);
  for (let k = 0; k < 4; k++) { const ring = new T.Mesh(new T.CylinderGeometry(0.548, 0.548, 0.05, 40, 1, true), toon(T, k % 2 ? '#b88a4c' : '#7a5530', { side: T.BackSide })); ring.position.y = -0.3 - k * 0.24; G.add(ring); }
  const lip = new T.Mesh(new T.TorusGeometry(0.67, 0.12, 14, 56).rotateX(Math.PI / 2), toon(T, '#f0cf88')); lip.scale.y = 0.5; lip.position.y = 0.02; lip.castShadow = true; outline(T, lip, 0.02); G.add(lip);
  // ocean with moving waves + foam line
  const og = new T.PlaneGeometry(240, 110, 120, 55).rotateX(-Math.PI / 2); og.translate(0, -0.2, -58); sea.geo = og; sea.base = Float32Array.from(og.attributes.position.array);
  const ocean = new T.Mesh(og, toon(T, '#22b2ea', { flatShading: true })); G.add(ocean);
  sea.foam = [0, 1, 2].map((k) => { const f = new T.Mesh(new T.PlaneGeometry(120, 0.22, 120, 1).rotateX(-Math.PI / 2), toon(T, '#ffffff')); f.position.set(0, -0.12, -3.4 - k * 1.6); G.add(f); return f; });
  // caps on the water
  const cap = new T.InstancedMesh(new T.ConeGeometry(0.15, 0.06, 6), toon(T, '#ffffff'), 80); const m4 = new T.Matrix4(), v = new T.Vector3(), q = new T.Quaternion(), s3 = new T.Vector3(1, 1, 1);
  for (let i = 0; i < 80; i++) cap.setMatrixAt(i, m4.compose(v.set((H(i, 1) - 0.5) * 60, -0.15, -7 - H(i, 2) * 40), q, s3.set(1 + H(i, 3) * 2, 1, 1))); G.add(cap); sea.caps = cap;
  const shadowed = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
  // palm tree
  const palm = new T.Group(); palm.position.set(-1.9, sandY(-1.9, -1.4), -1.4); G.add(palm);
  let tp = new T.Vector3(0, 0, 0);
  for (let k = 0; k < 13; k++) { const seg = shadowed(new T.Mesh(new T.CylinderGeometry(0.11 - k * 0.003, 0.14 - k * 0.003, 0.28, 10), toon(T, k % 2 ? '#b98a54' : '#a57843'))); const nx = Math.sin(k * 0.13) * 0.5; seg.position.set(nx, k * 0.25 + 0.14, 0); seg.rotation.z = -0.14; outline(T, seg, 0.02); palm.add(seg); tp.set(nx, k * 0.25 + 0.3, 0); }
  const frondG = (() => { const fg = new T.PlaneGeometry(1.9, 0.5, 18, 2); const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) { const x = fp.getX(i) + 0.95, y = fp.getY(i); fp.setXYZ(i, x, -0.28 * x * x + Math.abs(y) * 0.35, y * (1 - x / 2.2)); } fg.computeVertexNormals(); return fg; })();
  const frondM = sway(toon(T, '#2fb34a', { side: T.DoubleSide }), o.u, 0.25);
  for (let k = 0; k < 9; k++) { const f = shadowed(new T.Mesh(frondG, k % 2 ? frondM : sway(toon(T, '#25993d', { side: T.DoubleSide }), o.u, 0.25))); f.position.copy(tp); f.rotation.set(0, k / 9 * 6.283, 0.25 + H(k, 3) * 0.3); palm.add(f); }
  for (let k = 0; k < 3; k++) { const cn = shadowed(new T.Mesh(new T.SphereGeometry(0.11, 12, 10), toon(T, '#6b4423'))); cn.position.set(tp.x + Math.cos(k * 2.1) * 0.13, tp.y - 0.12, Math.sin(k * 2.1) * 0.13); outline(T, cn, 0.02); palm.add(cn); }
  // umbrella
  const stripes = (() => { const s = document.createElement('canvas'); s.width = 512; s.height = 64; const x = s.getContext('2d'); for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#ffffff' : RED; x.fillRect(i * 64, 0, 64, 64); } const t = new T.CanvasTexture(s); t.colorSpace = T.SRGBColorSpace; return t; })();
  const umb = new T.Group(); umb.position.set(1.85, 0, -0.75); umb.rotation.z = 0.12; G.add(umb);
  const pole = shadowed(new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 2.1, 8), toon(T, '#eeeeee'))); pole.position.y = 1.0; outline(T, pole, 0.015);
  const canopy = shadowed(new T.Mesh(new T.ConeGeometry(1.25, 0.5, 16, 1, true), toon(T, '#ffffff', { map: stripes, side: T.DoubleSide }))); canopy.position.y = 2.0; outline(T, canopy, 0.025);
  const knob = new T.Mesh(new T.SphereGeometry(0.06, 10, 8), toon(T, RED)); knob.position.y = 2.27; umb.add(pole, canopy, knob);
  // beach chair (beach guy sits here facing -x)
  const chair = new T.Group(); chair.position.set(1.35, 0, -0.25); G.add(chair);
  const tubeM = toon(T, '#d9dde3'); const fab = toon(T, '#ffffff', { map: stripes, side: T.DoubleSide });
  const bar = (a, b) => { const va = new T.Vector3(...a), vb = new T.Vector3(...b), L = va.distanceTo(vb); const m = shadowed(new T.Mesh(new T.CylinderGeometry(0.022, 0.022, L, 8), tubeM)); m.position.copy(va).add(vb).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), vb.clone().sub(va).normalize()); outline(T, m, 0.012); chair.add(m); };
  for (const z of [-0.25, 0.25]) { bar([-0.3, 0, z], [0.15, 0.4, z]); bar([0.2, 0, z], [-0.2, 0.4, z]); bar([-0.25, 0.4, z], [0.15, 0.4, z]); bar([0.15, 0.4, z], [0.5, 0.95, z]); }
  const seat = shadowed(new T.Mesh(new T.PlaneGeometry(0.42, 0.5), fab)); seat.rotation.x = -Math.PI / 2; seat.position.set(-0.05, 0.41, 0); chair.add(seat);
  const back = shadowed(new T.Mesh(new T.PlaneGeometry(0.62, 0.5), fab)); back.position.set(0.33, 0.68, 0); back.rotation.set(0, Math.PI / 2, 0); back.rotateX(-1.0); chair.add(back);
  // cooler, ball, castle, towel, shells, starfish
  const cooler = new T.Group(); const cb = shadowed(new T.Mesh(new T.BoxGeometry(0.5, 0.32, 0.34), toon(T, '#2f7de1'))); cb.position.y = 0.16; outline(T, cb, 0.02); const lid = shadowed(new T.Mesh(new T.BoxGeometry(0.54, 0.08, 0.38), toon(T, '#ffffff'))); lid.position.y = 0.35; outline(T, lid, 0.02); cooler.add(cb, lid); cooler.position.set(2.35, 0.05, 0.35); cooler.rotation.y = -0.4; G.add(cooler);
  const ballTex = (() => { const s = document.createElement('canvas'); s.width = 256; s.height = 64; const x = s.getContext('2d'); ['#ff2e3f', '#ffffff', '#2f7de1', '#ffffff', '#ffd23f', '#ffffff'].forEach((cc, i) => { x.fillStyle = cc; x.fillRect(i * 43, 0, 43, 64); }); const t = new T.CanvasTexture(s); t.colorSpace = T.SRGBColorSpace; return t; })();
  const ball = shadowed(new T.Mesh(new T.SphereGeometry(0.2, 24, 16), toon(T, '#ffffff', { map: ballTex }))); ball.position.set(-0.95, 0.2, 1.1); outline(T, ball, 0.02); G.add(ball); sea.ball = ball;
  const castle = new T.Group(); castle.position.set(-1.0, 0, 0.45); G.add(castle); const sandM = toon(T, '#eccb84');
  [[0, 0, 0.22, 0.36], [-0.3, 0.1, 0.13, 0.26], [0.3, 0.08, 0.13, 0.26], [0, -0.25, 0.12, 0.22]].forEach(([x, z, r, h]) => { const tw = shadowed(new T.Mesh(new T.CylinderGeometry(r, r * 1.1, h, 12), sandM)); tw.position.set(x, h / 2, z); outline(T, tw, 0.015); const rf = shadowed(new T.Mesh(new T.ConeGeometry(r * 1.05, h * 0.6, 12), toon(T, '#e2b86a'))); rf.position.set(x, h + h * 0.3, z); outline(T, rf, 0.015); castle.add(tw, rf); });
  const flag = new T.Mesh(new T.PlaneGeometry(0.16, 0.1), toon(T, RED, { side: T.DoubleSide })); flag.position.set(0.08, 0.72, 0); const fp = new T.Mesh(new T.CylinderGeometry(0.008, 0.008, 0.3, 4), toon(T, '#ffffff')); fp.position.set(0, 0.62, 0); castle.add(flag, fp); sea.flag = flag;
  const towel = new T.Mesh(new T.PlaneGeometry(0.8, 1.5), toon(T, '#ffffff', { map: stripes })); towel.rotation.set(-Math.PI / 2, 0, 0.3); towel.position.set(0.9, 0.03, 1.2); towel.receiveShadow = true; G.add(towel);
  const star = new T.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.05 : 0.13, a = i / 10 * 6.283 + Math.PI / 2; i ? star.lineTo(Math.cos(a) * r, Math.sin(a) * r) : star.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  for (const [x, z, cc] of [[-0.3, 1.6, '#ff8a3a'], [2.6, 1.3, '#ff5fa2']]) { const s = new T.Mesh(new T.ExtrudeGeometry(star, { depth: 0.03, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2 }), toon(T, cc)); s.rotation.x = -Math.PI / 2; s.position.set(x, 0.04, z); outline(T, s, 0.01); G.add(s); }
  for (let i = 0; i < 14; i++) { const sh = new T.Mesh(new T.SphereGeometry(0.05, 10, 6, 0, 6.283, 0, 1.4), toon(T, ['#ffe4d6', '#ffffff', '#f6c7b6'][i % 3])); const x = (H(i, 41) - 0.5) * 6, z = H(i, 42) * 3 - 1.5; if (Math.hypot(x, z) < 1) continue; sh.position.set(x, 0.02, z); sh.scale.y = 0.5; G.add(sh); }
  // sailboat + seagulls
  const boat = new T.Group(); const hull = new T.Mesh(new T.BoxGeometry(1.4, 0.3, 0.4), toon(T, '#ffffff')); outline(T, hull, 0.04); const mast = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 1.6, 6), toon(T, '#8a5a32')); mast.position.y = 0.9;
  const sailS = new T.Shape(); sailS.moveTo(0, 0); sailS.lineTo(0.8, 0); sailS.lineTo(0, 1.3); const sail = new T.Mesh(new T.ShapeGeometry(sailS), toon(T, '#fff6e0', { side: T.DoubleSide })); sail.position.set(0.04, 0.3, 0); outline(T, sail, 0.02);
  boat.add(hull, mast, sail); boat.position.set(5, 0, -22); G.add(boat); sea.boat = boat;
  sea.gulls = [0, 1].map((k) => { const gg = new T.Group(); const wg = new T.PlaneGeometry(0.35, 0.08); wg.translate(0.17, 0, 0); const wm = toon(T, '#ffffff', { side: T.DoubleSide }); const l = new T.Mesh(wg, wm), r = new T.Mesh(wg, wm); r.rotation.y = Math.PI; const bd = new T.Mesh(new T.CapsuleGeometry(0.035, 0.12, 4, 8), toon(T, '#ffffff')); bd.rotation.z = Math.PI / 2; gg.add(l, r, bd); gg.userData = { l, r, k }; G.add(gg); return gg; });
  return sea;
}

// ---------- E: core chamber ----------
export function buildCoreChamber(T, G, o = {}) {
  const core = {};
  const p = document.createElement('canvas'); p.width = 1024; p.height = 512; const x = p.getContext('2d'); const gr = x.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#ff7a1a'); gr.addColorStop(0.5, '#ffe07a'); gr.addColorStop(1, '#ff7a1a'); x.fillStyle = gr; x.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 260; i++) { x.strokeStyle = ['#fff6c8', '#ffb23a', '#ff5a1a'][i % 3]; x.lineWidth = 3 + H(i, 1) * 8; x.lineCap = 'round'; x.beginPath(); x.arc(H(i, 2) * 1024, H(i, 3) * 512, 18 + H(i, 4) * 60, H(i, 5) * 6, H(i, 5) * 6 + 1.5 + H(i, 6) * 2.5); x.stroke(); }
  const t = new T.CanvasTexture(p); t.colorSpace = T.SRGBColorSpace;
  G.add(new T.Mesh(new T.SphereGeometry(8, 64, 48), new T.MeshBasicMaterial({ map: t, side: T.BackSide, fog: false })));
  G.add(new T.HemisphereLight('#fff2c8', '#ff6a1f', 1.6)); const pl = new T.PointLight('#ffd27a', 25, 20, 1.2); pl.position.set(1.5, 2, 3); G.add(pl);
  core.rocks = [...Array(12)].map((_, i) => { const g = new T.DodecahedronGeometry(0.15 + H(i, 7) * 0.2, 0); const m = new T.Mesh(g, toon(T, i % 3 ? '#5b3a2a' : '#7a4a30', { flatShading: true })); outline(T, m, 0.02); let a = H(i, 8) * 6.283, r = 1.4 + H(i, 9) * 2.4; m.userData = { x: Math.cos(a) * r, y: (H(i, 10) - 0.5) * 3.5, z: Math.sin(a) * r * 0.5 - 0.8, ph: H(i, 11) * 6, sp: 0.3 + H(i, 12) * 0.4 }; G.add(m); return m; });
  core.blobs = [...Array(16)].map((_, i) => { const m = new T.Mesh(new T.SphereGeometry(0.06 + H(i, 13) * 0.1, 14, 10), new T.MeshBasicMaterial({ color: ['#fff3a0', '#ffb43a', '#ffffff'][i % 3] })); m.userData = { x: (H(i, 14) - 0.5) * 5, y: (H(i, 15) - 0.5) * 5, z: -1 - H(i, 16) * 2, ph: H(i, 17) * 6 }; G.add(m); return m; });
  const sign = tagSprite(T, 'CENTER OF THE EARTH', { h: 0.32 }); sign.position.set(0, -1.75, -0.2); G.add(sign);
  return core;
}

// ---- per-frame helpers
export function updateEarth(core, t) { core.earthClouds.material.map.offset.x = t * 0.004; }
// scroll: wall travel (units), heat 0..1, v: speed 0..1, rising: moving up the shaft
export function updateTunnel(T, tun, t, { scroll, heat, v, rising = false }) {
  tun.shaft.position.y = scroll;
  tun.wallMat.color.set('#ffffff').lerp(new T.Color('#ffb08a'), heat * 0.6);
  tun.lava.intensity = heat * 40; tun.head.intensity = 14 - heat * 4;
  const lp = tun.lines.geo.attributes.position.array, len = 0.15 + 2.6 * v;
  tun.lines.seed.forEach((s, i) => { const y = (((s.y + scroll * 1.6) % 9) + 9) % 9 - 4.5; const x = Math.cos(s.a) * s.r, z = Math.sin(s.a) * s.r - 0.4; lp.set([x, y, z, x, y + len * (rising ? -1 : 1), z], i * 6); });
  tun.lines.geo.attributes.position.needsUpdate = true; tun.lineMesh.material.opacity = 0.25 + 0.55 * Math.min(1, v * 1.5);
  const ep = tun.embers.geo.attributes.position.array; tun.embers.seed.forEach((s, i) => { const y = (((s.y + scroll * 1.2 + t * 0.4) % 9) + 9) % 9 - 4.5; ep.set([Math.cos(s.a) * s.r + Math.sin(t * 2 + s.ph) * 0.06, y, Math.sin(s.a) * s.r - 0.4], i * 3); });
  tun.embers.geo.attributes.position.needsUpdate = true; tun.emberMat.opacity = heat;
}
// white puff burst (costume change / impact) starting at t0, lasting ~0.95 s
export function updatePuffs(tun, t, t0, at = [0, 0.3, -0.2]) {
  const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
  tun.puffs.forEach((m, i) => { const k = sm(t0, t0 + 0.65, t); m.visible = t > t0 && t < t0 + 0.95; const r = 0.3 + k * 0.45, a = m.userData.a + k * 0.6; m.position.set(at[0] + Math.cos(a) * r, at[1] + Math.sin(a) * r, at[2] + Math.sin(a * 2) * 0.2); m.scale.setScalar(Math.max(1e-3, (0.09 + 0.03 * Math.sin(i * 2.1)) * (1 - sm(t0 + 0.5, t0 + 0.95, t)) * sm(t0, t0 + 0.15, t))); });
}
export function updateBeach(sea, t) {
  const a = sea.geo.attributes.position, b = sea.base; for (let i = 0; i < a.count; i++) { const x = b[i * 3], z = b[i * 3 + 2]; a.setY(i, b[i * 3 + 1] + Math.sin(x * 0.5 + t * 1.6) * 0.05 + Math.sin(z * 0.7 - t * 2.1) * 0.06); } a.needsUpdate = true; sea.geo.computeVertexNormals();
  sea.foam.forEach((f, k) => { f.position.z = -3.4 - k * 1.6 + Math.sin(t * 1.2 + k) * 0.25; f.scale.z = 1 + Math.sin(t * 2 + k) * 0.3; });
  sea.boat.position.y = Math.sin(t * 1.3) * 0.05; sea.boat.rotation.z = Math.sin(t * 1.1) * 0.05; sea.flag.rotation.y = Math.sin(t * 6) * 0.4;
  sea.gulls.forEach((gg) => { const k = gg.userData.k, tt = t + k * 3; gg.position.set(Math.sin(tt * 0.35) * 3 + k, 3.2 + k * 0.6 + Math.sin(tt) * 0.2, -3 - k * 2); gg.rotation.y = Math.cos(tt * 0.35) > 0 ? 0 : Math.PI; const f = Math.sin(tt * 9) * 0.6; gg.userData.l.rotation.x = f; gg.userData.r.rotation.x = -f; });
}
export function updateCoreChamber(core, t) {
  core.rocks.forEach((r) => { const u = r.userData; r.position.set(u.x + Math.sin(t * u.sp + u.ph) * 0.15, u.y + Math.cos(t * u.sp * 1.3 + u.ph) * 0.15, u.z); r.rotation.set(t * u.sp, t * u.sp * 0.7 + u.ph, 0); });
  core.blobs.forEach((b) => { const u = b.userData; b.position.set(u.x + Math.sin(t * 0.8 + u.ph) * 0.3, u.y + Math.sin(t * 0.6 + u.ph) * 0.4, u.z); });
}
