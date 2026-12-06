// Sea kit (toon preset, 80% cartoon / 20% 3D): underwater world, ocean surface, stomach interior,
// parametric whales (sperm / blue / humpback presets), giant squid, snorkel mask + props for the stick man.
import { toon, outline, skyGradient, sway } from './toon.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeSkyDome, makeRidges } from './nature.js';

export const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
function vnoise(x, y) { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy; const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy); const a = H(ix, iy), b = H(ix + 1, iy), c = H(ix, iy + 1), d = H(ix + 1, iy + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
export const fbm = (x, y, o = 4) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * vnoise(x * f, y * f); a *= 0.5; f *= 2; } return s; };
export const canvasTex = (T, w, h, draw, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
const shadowed = (m, cast = true, rec = true) => { m.castShadow = cast; m.receiveShadow = rec; return m; };
// outline for InstancedMesh (shares the instance matrices)
export function outlineInst(T, im, w, color = '#111111') {
  const m = new T.MeshBasicMaterial({ color, side: T.BackSide });
  m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n transformed += normalize(normal) * ${w.toFixed(4)};`); };
  m.customProgramCacheKey = () => 'inkI' + w;
  const o = new T.InstancedMesh(im.geometry, m, im.count); o.instanceMatrix = im.instanceMatrix; o.frustumCulled = false; im.frustumCulled = false; im.add(o); return o;
}
// Voronoi-edge caustic texture (tileable)
export function causticTex(T, n = 256, cells = 18) {
  const pts = []; for (let i = 0; i < cells; i++) pts.push([H(i, 7) * n, H(i, 9) * n]);
  return canvasTex(T, n, n, (g) => {
    const img = g.createImageData(n, n);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      let d1 = 1e9, d2 = 1e9;
      for (const [px, py] of pts) for (let ox = -1; ox <= 1; ox++) for (let oy = -1; oy <= 1; oy++) { const d = Math.hypot(x - px - ox * n, y - py - oy * n); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
      const e = Math.max(0, 1 - (d2 - d1) / 7); const v = Math.round(255 * e ** 1.6); const i = (y * n + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255;
    }
    g.putImageData(img, 0, 0);
  }, false);
}

// ---------------- dynamic water gradient (shallow → deep) ----------------
export function waterGradient(T) {
  const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d');
  const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace;
  const A = ['#9af3ff', '#2fb0f0', '#0c4d93'].map((x) => new T.Color(x)), D = ['#0b3563', '#041a3d', '#01060f'].map((x) => new T.Color(x));
  let last = -1; const mid = new T.Color();
  const set = (d) => { mid.copy(A[1]).lerp(D[1], d); if (Math.abs(d - last) < 0.003) return mid; last = d;
    const cs = A.map((a, i) => '#' + a.clone().lerp(D[i], d).getHexString()); const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, cs[0]); gr.addColorStop(0.5, cs[1]); gr.addColorStop(1, cs[2]); g.fillStyle = gr; g.fillRect(0, 0, 4, 256); tex.needsUpdate = true; return mid; };
  set(0); return { tex, set, mid };
}

// ---------------- underwater world ----------------
export const floorY = (x, z) => -14 + fbm(x * 0.03 + 5, z * 0.03, 4) * 4 - 2 + Math.sin(x * 1.1 + fbm(x * 0.2, z * 0.2, 2) * 6) * 0.08;
export function buildUnderwater(T, G, o = {}) {
  const W = { u: { uTime: { value: 0 } } };
  const sun = new T.DirectionalLight('#fffbe8', 2.3); sun.position.set(10, 40, 14); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 4; sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 }); G.add(sun, sun.target); W.sun = sun;
  G.add(new T.HemisphereLight('#c4f6ff', '#0b3b6e', 1.6)); const rim = new T.DirectionalLight('#7fe8ff', 1.1); rim.position.set(-12, 6, -16); G.add(rim);
  // sea floor with caustics
  const caus = causticTex(T); caus.wrapS = caus.wrapT = T.RepeatWrapping; caus.repeat.set(26, 26); W.caus = caus;
  const fg = new T.PlaneGeometry(320, 320, 200, 200).rotateX(-Math.PI / 2); const p = fg.attributes.position, col = new Float32Array(p.count * 3), c = new T.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, floorY(x, z)); const n = fbm(x * 0.12, z * 0.12, 3); c.set('#f3dba0').lerp(new T.Color('#d2b072'), n); if (fbm(x * 0.05 + 9, z * 0.05, 3) > 0.62) c.lerp(new T.Color('#9fbf8a'), 0.45); col.set([c.r, c.g, c.b], i * 3); }
  fg.setAttribute('color', new T.BufferAttribute(col, 3)); fg.computeVertexNormals();
  const floor = new T.Mesh(fg, toon(T, '#ffffff', { vertexColors: true, emissive: '#c8fbff', emissiveMap: caus, emissiveIntensity: 0.55 })); floor.receiveShadow = true; G.add(floor);
  // decor clusters around the shot locations
  const spots = o.spots ?? [[0, 0]]; const R = o.radius ?? 26; const rnd = (i, k) => H(i * 1.7 + k, k * 3.1 + 0.5);
  const place = (n, salt, f) => { let made = 0; for (let i = 0; made < n && i < n * 4; i++) { const s = spots[i % spots.length]; const a = rnd(i, salt) * 6.283, r = 4 + Math.sqrt(rnd(i, salt + 1)) * R; const x = s[0] + Math.cos(a) * r, z = s[1] + Math.sin(a) * r; if (f(x, z, i)) made++; } };
  const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), s3 = new T.Vector3();
  const inst = (geo, mat, list, ink = 0.03) => { const im = new T.InstancedMesh(geo, mat, list.length); list.forEach((L, i) => { im.setMatrixAt(i, m4.compose(v.set(L[0], L[1], L[2]), q.setFromEuler(e.set(L[3] ?? 0, L[4] ?? 0, L[5] ?? 0)), s3.set(L[6] ?? 1, L[7] ?? L[6] ?? 1, L[8] ?? L[6] ?? 1))); if (L[9]) im.setColorAt(i, c.set(L[9])); }); shadowed(im); if (ink) outlineInst(T, im, ink); G.add(im); return im; };
  // rocks
  const rockG = (() => { const g = new T.DodecahedronGeometry(1, 1); const a = g.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); v.multiplyScalar(0.8 + fbm(v.x * 2 + 3, v.y * 2 + v.z, 2) * 0.5); a.setXYZ(i, v.x, v.y * 0.7, v.z); } g.computeVertexNormals(); return g; })();
  const rocks = []; place(150, 11, (x, z, i) => { const s = 0.5 + rnd(i, 3) ** 2 * 2.6; rocks.push([x, floorY(x, z) + s * 0.2, z, 0, rnd(i, 4) * 6, 0, s, s * (0.7 + rnd(i, 6) * 0.5), s, ['#7d7f9e', '#6a6c8a', '#8e8aa6', '#5f6f86'][i % 4]]); return true; });
  inst(rockG, toon(T, '#ffffff'), rocks, 0.035);
  // branch coral (merged), brain coral, tube sponges, anemones
  const branch = (() => { const parts = []; const grow = (base, dir, len, r, d) => { const end = base.clone().addScaledVector(dir, len); const cy = new T.CylinderGeometry(r * 0.75, r, len, 7); cy.translate(0, len / 2, 0); cy.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), dir)); cy.translate(base.x, base.y, base.z); parts.push(cy); const tip = new T.SphereGeometry(r * 0.8, 8, 6); tip.translate(end.x, end.y, end.z); parts.push(tip);
    if (d < 3) for (let k = 0; k < 3; k++) { const nd = dir.clone().add(new T.Vector3(Math.cos(k * 2.1 + d) * 0.7, 0.4, Math.sin(k * 2.1 + d) * 0.7)).normalize(); grow(end, nd, len * 0.72, r * 0.72, d + 1); } };
    grow(new T.Vector3(), new T.Vector3(0, 1, 0), 0.8, 0.12, 0); return mergeGeometries(parts.map((g) => g.toNonIndexed())); })();
  const corals = []; place(110, 21, (x, z, i) => { const s = 0.7 + rnd(i, 5) * 1.2; corals.push([x, floorY(x, z) - 0.05, z, 0, rnd(i, 7) * 6, 0, s, s, s, ['#ff6fa3', '#ff8a3d', '#b26bff', '#ff4f6d', '#ffb347'][i % 5]]); return true; });
  inst(branch, toon(T, '#ffffff'), corals, 0.02);
  const brainTex = canvasTex(T, 256, 128, (g, w, h) => { g.fillStyle = '#ffb86b'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d9822f'; g.lineWidth = 5; for (let k = 0; k < 14; k++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, k * 10 + Math.sin(x * 0.08 + k) * 5); g.stroke(); } });
  const brains = []; place(60, 31, (x, z, i) => { const s = 0.6 + rnd(i, 8) * 1.1; brains.push([x, floorY(x, z), z, 0, rnd(i, 2) * 6, 0, s, s * 0.6, s]); return true; });
  inst(new T.SphereGeometry(1, 24, 14, 0, 6.283, 0, Math.PI / 2), toon(T, '#ffffff', { map: brainTex }), brains, 0.03);
  const tube = mergeGeometries([[0, 0, 0.18, 1.1], [0.32, 0.1, 0.14, 0.8], [-0.25, 0.22, 0.13, 0.65], [0.05, -0.3, 0.12, 0.55]].map(([x, z, r, h]) => new T.CylinderGeometry(r, r * 0.8, h, 12, 1, true).translate(x, h / 2, z).toNonIndexed()));
  const tubes = []; place(70, 41, (x, z, i) => { const s = 0.8 + rnd(i, 9) * 1.2; tubes.push([x, floorY(x, z) - 0.05, z, 0, rnd(i, 3) * 6, 0, s, s, s, ['#ffd23f', '#ff7a3d', '#7a6bff'][i % 3]]); return true; });
  inst(tube, toon(T, '#ffffff', { side: T.DoubleSide }), tubes, 0.015);
  // kelp + sea grass (sway)
  const kelpG = (() => { const g = new T.PlaneGeometry(0.7, 12, 1, 24); g.translate(0, 6, 0); const a = g.attributes.position; for (let i = 0; i < a.count; i++) { const y = a.getY(i); a.setX(i, a.getX(i) * (0.7 + 0.5 * Math.sin(y * 2.2) ** 2) + Math.sin(y * 0.7) * 0.25); a.setZ(i, Math.sin(y * 1.3) * 0.12); } g.computeVertexNormals(); return g; })();
  const kelp = []; place(170, 51, (x, z, i) => { if (o.kelpClear && o.kelpClear(x, z)) return false; const s = 0.8 + rnd(i, 4) * 1.0; kelp.push([x, floorY(x, z) - 0.2, z, 0, rnd(i, 6) * 6, 0, s, s * (0.7 + rnd(i, 8) * 0.8), s, ['#5fae3a', '#4a9a2e', '#78c043', '#3e8a36'][i % 4]]); return true; });
  inst(kelpG, sway(toon(T, '#ffffff', { side: T.DoubleSide }), W.u, 0.0035), kelp, 0);
  const blade = new T.ConeGeometry(0.05, 1, 3).translate(0, 0.5, 0);
  const grass = []; place(2600, 61, (x, z, i) => { const s = 0.5 + rnd(i, 2) * 0.9; grass.push([x, floorY(x, z) - 0.05, z, (rnd(i, 3) - 0.5) * 0.5, rnd(i, 1) * 6, (rnd(i, 5) - 0.5) * 0.5, s, s, s, ['#3fae5a', '#5cc46a', '#2e9a4e'][i % 3]]); return true; });
  inst(blade, sway(toon(T, '#ffffff'), W.u, 0.25), grass, 0);
  // starfish + shells
  const starS = new T.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.14 : 0.36, a = i / 10 * 6.283; i ? starS.lineTo(Math.cos(a) * r, Math.sin(a) * r) : starS.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const starG = new T.ExtrudeGeometry(starS, { depth: 0.05, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.05, bevelSegments: 2 }).rotateX(-Math.PI / 2);
  const stars = []; place(50, 71, (x, z, i) => { stars.push([x, floorY(x, z) + 0.04, z, 0, rnd(i, 2) * 6, 0, 1, 1, 1, ['#ff8a3a', '#ff5fa2', '#ffd23f'][i % 3]]); return true; });
  inst(starG, toon(T, '#ffffff'), stars, 0.02);
  // god rays
  const rayTex = canvasTex(T, 64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); const gx = g.createLinearGradient(0, 0, w, 0); gx.addColorStop(0, 'rgba(0,0,0,1)'); gx.addColorStop(0.5, 'rgba(0,0,0,0)'); gx.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = gx; g.fillRect(0, 0, w, h); });
  const rayM = new T.MeshBasicMaterial({ map: rayTex, transparent: true, opacity: 0.16, blending: T.AdditiveBlending, depthWrite: false, fog: false, side: T.DoubleSide, color: '#e9fdff' });
  W.rays = []; for (const s of spots) for (let k = 0; k < 7; k++) { const r = new T.Mesh(new T.PlaneGeometry(2 + H(k, 3) * 4, 60), rayM); r.position.set(s[0] + (H(k, 1) - 0.5) * 40, 8, s[1] + (H(k, 2) - 0.5) * 30 - 6); r.rotation.set(0, H(k, 4) * 3, 0.25); r.userData.ph = k; G.add(r); W.rays.push(r); }
  // surface seen from below
  const sg = new T.PlaneGeometry(400, 400, 90, 90).rotateX(Math.PI / 2); W.surf = sg; W.surfBase = Float32Array.from(sg.attributes.position.array);
  const caus2 = caus.clone(); caus2.repeat.set(18, 18); W.caus2 = caus2;
  const surf = new T.Mesh(sg, new T.MeshBasicMaterial({ color: '#f4feff', alphaMap: caus2, transparent: true, opacity: 0.55, depthWrite: false, side: T.DoubleSide })); surf.position.y = 22; G.add(surf);
  // marine snow (wraps around the camera) + bubbles + fish school
  const SN = 1400, sp = new Float32Array(SN * 3); W.snowBase = []; for (let i = 0; i < SN; i++) W.snowBase.push([H(i, 1) * 50, H(i, 2) * 40, H(i, 3) * 50]);
  const snowG = new T.BufferGeometry(); snowG.setAttribute('position', new T.BufferAttribute(sp, 3));
  W.snow = new T.Points(snowG, new T.PointsMaterial({ color: '#e8fbff', size: 0.07, transparent: true, opacity: 0.75 })); W.snow.frustumCulled = false; G.add(W.snow);
  W.bub = new T.InstancedMesh(new T.SphereGeometry(1, 12, 8), new T.MeshBasicMaterial({ color: '#e8fdff', transparent: true, opacity: 0.55 }), 160); W.bub.frustumCulled = false; G.add(W.bub);
  const fishG = mergeGeometries([new T.SphereGeometry(1, 10, 8).scale(0.22, 0.11, 0.06).toNonIndexed(), new T.ConeGeometry(0.09, 0.16, 4).rotateZ(Math.PI / 2).translate(-0.27, 0, 0).toNonIndexed()]);
  W.fish = new T.InstancedMesh(fishG, toon(T, '#ffffff'), 140); for (let i = 0; i < 140; i++) W.fish.setColorAt(i, c.set(['#ffd23f', '#ff9f1c', '#ffe066'][i % 3])); W.fish.frustumCulled = false; G.add(W.fish);
  W.school = o.school ?? [0, 4, -8];
  W.update = (t, cam) => {
    W.u.uTime.value = t; caus.offset.set(t * 0.02, t * 0.013); caus2.offset.set(-t * 0.015, t * 0.02);
    const a = sg.attributes.position; for (let i = 0; i < a.count; i++) { const x = W.surfBase[i * 3], z = W.surfBase[i * 3 + 2]; a.setY(i, Math.sin(x * 0.15 + t * 1.2) * 0.4 + Math.sin(z * 0.2 - t) * 0.3); } a.needsUpdate = true;
    W.rays.forEach((r) => { r.material.opacity = 0.16; r.rotation.z = 0.25 + Math.sin(t * 0.4 + r.userData.ph) * 0.04; });
    if (cam) { const ca = snowG.attributes.position; const lp = G.worldToLocal(cam.position.clone()); for (let i = 0; i < SN; i++) { const b = W.snowBase[i]; const wrap = (val, c0, size) => c0 - size / 2 + ((((val - c0 + size / 2) % size) + size) % size);
      ca.setXYZ(i, wrap(b[0] + Math.sin(t * 0.3 + i) * 0.3, lp.x, 50), wrap(b[1] - t * 0.15, lp.y, 40), wrap(b[2], lp.z, 50)); } ca.needsUpdate = true; }
    for (let i = 0; i < 160; i++) { const s = W.bubSrc?.[i % (W.bubSrc.length || 1)] ?? [0, -10, 0]; const ph = (t * (0.25 + H(i, 3) * 0.2) + H(i, 4)) % 1; const r = 0.05 + H(i, 5) * 0.14;
      W.bub.setMatrixAt(i, m4.compose(v.set(s[0] + Math.sin(t * 3 + i) * 0.2 + (H(i, 6) - 0.5) * 3, s[1] + ph * 24, s[2] + (H(i, 7) - 0.5) * 3), q.identity(), s3.setScalar(r * (1 - ph * 0.3)))); }
    W.bub.instanceMatrix.needsUpdate = true;
    const [cx, cy, cz] = W.school; for (let i = 0; i < 140; i++) { const ang = t * 0.35 + i * 0.045 + H(i, 1) * 0.5, rr = 5 + H(i, 2) * 2.5, y = cy + (H(i, 3) - 0.5) * 3 + Math.sin(t + i) * 0.2;
      v.set(cx + Math.cos(ang) * rr, y, cz + Math.sin(ang) * rr * 0.6); q.setFromEuler(e.set(0, -ang - Math.PI / 2 + Math.sin(t * 6 + i) * 0.15, 0)); W.fish.setMatrixAt(i, m4.compose(v, q, s3.setScalar(0.9 + H(i, 4) * 0.5))); }
    W.fish.instanceMatrix.needsUpdate = true;
  };
  return W;
}

// ---------------- parametric whale ----------------
// spec: L, table [[u, ry, rz, n, cy]...] (u 0 = nose, 1 = tail), nose, colors {top, belly}, paint(g,w,h), hump(u)->dy,
// eye {u, y}, fins [{u, y, len, w, color, knobs}], dorsal {u, h, len}, fluke {span, chord, under}, jaw {type:'sperm'|'scoop', u0, u1}
export function makeWhale(T, s) {
  const g = new T.Group(), L = s.L, NU = 150, NV = 52;
  const prof = (u) => { const tb = s.table; let i = 0; while (i < tb.length - 2 && u > tb[i + 1][0]) i++; const a = tb[i], b = tb[i + 1]; const k = sm(0, 1, (u - a[0]) / (b[0] - a[0]));
    const r = a.map((x, j) => x + (b[j] - x) * k); let e = 1; if (u < s.nose) e = Math.sqrt(Math.max(0, 1 - (1 - u / s.nose) ** 2)); if (u > 0.975) e *= Math.sqrt(Math.max(0, 1 - ((u - 0.975) / 0.025) ** 2)); return { ry: r[1] * e, rz: r[2] * e, n: r[3], cy: r[4] }; };
  const pos = new Float32Array((NU + 1) * (NV + 1) * 3), uv = new Float32Array((NU + 1) * (NV + 1) * 2), us = new Float32Array((NU + 1) * (NV + 1)), cys = new Float32Array((NU + 1) * (NV + 1)); const idx = [];
  const sp = (v, n) => Math.sign(v) * Math.abs(v) ** (2 / n);
  for (let i = 0; i <= NU; i++) { const u = i / NU, P = prof(u); const hump = s.hump ? s.hump(u) : 0;
    for (let j = 0; j <= NV; j++) { const th = j / NV * Math.PI * 2, sn = Math.sin(th), cs = Math.cos(th); const k = i * (NV + 1) + j;
      pos.set([L * (0.5 - u), P.cy + P.ry * sp(sn, P.n) + hump * Math.max(0, sn) ** 3, P.rz * sp(cs, P.n)], k * 3); uv.set([u, 1 - j / NV], k * 2); us[k] = u; cys[k] = P.cy;
      if (i < NU && j < NV) { const a = k, b = k + NV + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); } } }
  const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('uv', new T.BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const base = Float32Array.from(pos);
  const skin = canvasTex(T, 1024, 512, (c, w, h) => s.paint(c, w, h));
  const body = shadowed(new T.Mesh(geo, toon(T, '#ffffff', { map: skin }))); g.add(body); outline(T, body, 0.035 * L / 16);
  const W = { g, body, L, prof, spec: s };
  const xOf = (u) => L * (0.5 - u);
  // eyes
  const P0 = prof(s.eye.u); W.eyes = [-1, 1].map((sd) => { const e = new T.Group(); const zz = P0.rz * 0.93; e.position.set(xOf(s.eye.u), P0.cy + s.eye.y * P0.ry, sd * zz); e.rotation.y = sd > 0 ? 0.35 : Math.PI - 0.35; g.add(e);
    const r = s.eye.r ?? 0.2; const ball = new T.Mesh(new T.SphereGeometry(r, 24, 16), new T.MeshBasicMaterial({ color: '#ffffff' })); ball.scale.z = 0.6; e.add(ball); outline(T, ball, 0.02);
    const pu = new T.Mesh(new T.SphereGeometry(r * 0.5, 16, 12), new T.MeshBasicMaterial({ color: '#0b0b0b' })); pu.position.z = r * 0.45; pu.scale.z = 0.5; e.add(pu);
    const gl = new T.Mesh(new T.SphereGeometry(r * 0.14, 8, 6), new T.MeshBasicMaterial({ color: '#ffffff' })); gl.position.set(r * 0.15, r * 0.2, r * 0.72); e.add(gl);
    const lid = new T.Mesh(new T.SphereGeometry(r * 1.08, 24, 12, 0, 6.283, 0, Math.PI / 2), toon(T, s.colors.top)); lid.scale.z = 0.66; e.add(lid);
    const brow = new T.Mesh(new T.CapsuleGeometry(r * 0.12, r * 1.2, 4, 8), toon(T, s.colors.top)); brow.rotation.z = Math.PI / 2; brow.position.set(0, r * 1.25, r * 0.2); e.add(brow); outline(T, brow, 0.015);
    return { e, pu, gl, lid, brow, r, sd }; });
  // pectoral fins
  W.fins = (s.fins ?? []).map((f) => { const P = prof(f.u); const piv = new T.Group(); piv.position.set(xOf(f.u), P.cy + f.y * P.ry, 0); g.add(piv);
    return [-1, 1].map((sd) => { const arm = new T.Group(); arm.position.z = sd * P.rz * 0.85; piv.add(arm);
      const fg = new T.SphereGeometry(1, 24, 12); fg.scale(f.w / 2, 0.09 * f.w, f.len / 2); fg.translate(0, 0, f.len / 2 * sd);
      if (f.knobs) { const a = fg.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = Math.abs(a.getZ(i)); if (x > f.w * 0.2) a.setX(i, x + Math.max(0, Math.sin(z / f.len * 40)) * f.w * 0.07); } fg.computeVertexNormals(); }
      const m = shadowed(new T.Mesh(fg, toon(T, f.color))); outline(T, m, 0.03); arm.add(m); arm.rotation.set(sd * 0.5, sd * -0.35, 0); arm.userData = { sd, base: arm.rotation.clone() }; return arm; }); }).flat();
  // dorsal fin
  if (s.dorsal) { const d = s.dorsal, P = prof(d.u); const sh = new T.Shape(); sh.moveTo(d.len * 0.5, 0); sh.quadraticCurveTo(-d.len * 0.05, d.h * 0.4, -d.len * 0.4, d.h); sh.quadraticCurveTo(-d.len * 0.35, d.h * 0.4, -d.len * 0.6, 0); sh.lineTo(d.len * 0.5, 0);
    const dm = shadowed(new T.Mesh(new T.ExtrudeGeometry(sh, { depth: 0.12, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 2 }).translate(0, 0, -0.06), toon(T, s.colors.top))); dm.position.set(xOf(d.u), P.cy + P.ry - 0.12, 0); outline(T, dm, 0.03); g.add(dm); W.dorsal = dm; W.dorsalU = d.u; }
  // flukes
  { const f = s.fluke; const sh = new T.Shape(); sh.moveTo(0.2, 0); sh.bezierCurveTo(-f.chord * 0.2, f.span * 0.5, -f.chord * 0.6, f.span * 0.95, -f.chord, f.span); sh.bezierCurveTo(-f.chord * 0.8, f.span * 0.6, -f.chord * 0.75, f.span * 0.2, -f.chord * 0.62, 0);
    sh.bezierCurveTo(-f.chord * 0.75, -f.span * 0.2, -f.chord * 0.8, -f.span * 0.6, -f.chord, -f.span); sh.bezierCurveTo(-f.chord * 0.6, -f.span * 0.95, -f.chord * 0.2, -f.span * 0.5, 0.2, 0);
    const fgeo = new T.ExtrudeGeometry(sh, { depth: 0.1, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 2, curveSegments: 18 }).translate(0, 0, -0.05).rotateX(Math.PI / 2);
    const fl = new T.Group(); g.add(fl); const top = shadowed(new T.Mesh(fgeo, toon(T, s.colors.top))); outline(T, top, 0.03); fl.add(top);
    if (f.under) { const un = new T.Mesh(fgeo, toon(T, f.under)); un.scale.set(0.92, 0.5, 0.92); un.position.set(-0.05, -0.04, 0); fl.add(un); }
    W.fluke = fl; }
  // jaws
  const J = s.jaw; if (J) { const P = prof((J.u0 + J.u1) / 2), lj = L * (J.u1 - J.u0); const piv = new T.Group(); g.add(piv); W.jaw = piv;
    if (J.type === 'sperm') { // narrow rod jaw under the box head, with teeth
      piv.position.set(xOf(J.u1), P.cy - P.ry * 0.93, 0);
      const jg = new T.BoxGeometry(lj, 0.32, 0.6, 24, 2, 4); const a = jg.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i) + lj / 2, k = x / lj; a.setX(i, x); a.setZ(i, a.getZ(i) * (1 - 0.45 * k)); a.setY(i, a.getY(i) - 0.16 + (a.getY(i) < 0 ? -0.08 * Math.sin(k * Math.PI) : 0)); } jg.computeVertexNormals();
      const jm = shadowed(new T.Mesh(jg, toon(T, '#d9dee6'))); outline(T, jm, 0.03); piv.add(jm);
      const gum = new T.Mesh(new T.BoxGeometry(lj * 0.96, 0.03, 0.42), toon(T, '#f2a7b5')); gum.position.set(lj * 0.48, 0.005, 0); piv.add(gum);
      const tooth = new T.ConeGeometry(0.055, 0.2, 8); const tm = toon(T, '#fffbea');
      for (let k = 0; k < 14; k++) for (const sd of [-1, 1]) { const x = lj * (0.12 + k * 0.06), w = 0.3 * (1 - 0.45 * x / lj) - 0.08; const t = new T.Mesh(tooth, tm); t.position.set(x, 0.1, sd * w); piv.add(t); }
      const roof = new T.Mesh(new T.BoxGeometry(lj, 0.04, 0.7), toon(T, '#e7a3ae')); roof.position.set(xOf((J.u0 + J.u1) / 2), P.cy - P.ry * 0.97, 0); g.add(roof);
    } else { // scoop jaw: half-shell lower jaw (outer = belly/pleats, inner = pink)
      piv.position.set(xOf(J.u1), P.cy - 0.12 * P.ry, 0); const sy = P.ry * 1.0, sz = P.rz * 1.05, NA = 40, NB = 24;
      const jp = new Float32Array((NA + 1) * (NB + 1) * 3), ju = new Float32Array((NA + 1) * (NB + 1) * 2), ji = [];
      for (let i = 0; i <= NA; i++) { const a = i / NA, Pu = prof(J.u1 - a * (J.u1 - J.u0) * 0.98); const r = a < 0.55 ? 1 : Math.sqrt(Math.max(0, 1 - ((a - 0.55) / 0.45) ** 2)); const ry = Math.max(Pu.ry, 0.2) * 1.02 + 0.06, rz = Math.max(Pu.rz, 0.2) * 1.05 + 0.06;
        for (let j = 0; j <= NB; j++) { const ph = Math.PI + j / NB * Math.PI, k = i * (NB + 1) + j; jp.set([a * lj, Math.sin(ph) * ry * Math.min(1, r * 1.4) * 0.95, Math.cos(ph) * rz * Math.min(1, r * 1.15)], k * 3); ju.set([a, j / NB], k * 2); if (i < NA && j < NB) { const p0 = k, p1 = k + NB + 1; ji.push(p0, p1, p0 + 1, p1, p1 + 1, p0 + 1); } } }
      const jg = new T.BufferGeometry(); jg.setAttribute('position', new T.BufferAttribute(jp, 3)); jg.setAttribute('uv', new T.BufferAttribute(ju, 2)); jg.setIndex(ji); jg.computeVertexNormals();
      const pleat = canvasTex(T, 256, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, s.colors.top); gr.addColorStop(0.25, s.colors.belly); gr.addColorStop(0.75, s.colors.belly); gr.addColorStop(1, s.colors.top); c.fillStyle = gr; c.fillRect(0, 0, w, h); c.strokeStyle = s.colors.pleat ?? 'rgba(0,0,0,0.25)'; c.lineWidth = 3; for (let y = h * 0.22; y < h * 0.8; y += 9) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } });
      const outer = shadowed(new T.Mesh(jg, toon(T, '#ffffff', { map: pleat, side: T.FrontSide }))); outline(T, outer, 0.03 * L / 16); piv.add(outer);
      const inner = new T.Mesh(jg, toon(T, '#e98a9c', { side: T.BackSide })); inner.scale.set(0.995, 0.97, 0.97); piv.add(inner);
      const tongue = new T.Mesh(new T.SphereGeometry(1, 24, 14), toon(T, '#ff7d97')); tongue.scale.set(lj * 0.45, P.ry * 0.35, P.rz * 0.6); tongue.position.set(lj * 0.42, -P.ry * 0.55, 0); piv.add(tongue); W.tongueIn = tongue;
      const roof = new T.Mesh(new T.PlaneGeometry(lj * 0.95, P.rz * 1.5).rotateX(Math.PI / 2), toon(T, '#5a4a44', { side: T.DoubleSide })); roof.position.set(xOf((J.u0 + J.u1) / 2) + lj * 0.02, P.cy - 0.13 * P.ry, 0); g.add(roof); W.roof = roof;
    }
    // tongue poking out (gross-out face)
    const tg = new T.Mesh(new T.CapsuleGeometry(0.32 * L / 16, 0.9 * L / 16, 6, 12), toon(T, '#ff6f8e')); tg.rotation.z = Math.PI / 2; outline(T, tg, 0.02); tg.visible = false; g.add(tg); W.tongue = tg;
  }
  // swim update
  W.update = (t, o = {}) => {
    const A = o.amp ?? 0.22 * L / 16, w = o.freq ?? 2.0, ph = o.phase ?? 0; const dy = (u) => A * Math.sin(w * t + ph - u * 4.2) * sm(0.28, 1, u) ** 1.4;
    const a = geo.attributes.position, B = o.bulge; for (let k = 0; k < a.count; k++) { const sc = B ? 1 + B.k * Math.exp(-(((us[k] - B.u) / 0.05) ** 2)) : 1; a.setY(k, cys[k] + (base[k * 3 + 1] - cys[k]) * sc + dy(us[k])); a.setZ(k, base[k * 3 + 2] * sc); } a.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
    const Pt = prof(0.985); W.fluke.position.set(xOf(0.985), Pt.cy + dy(0.985), 0); W.fluke.rotation.z = -Math.atan2(dy(1) - dy(0.94), L * 0.06) * 1.6;
    if (W.dorsal) W.dorsal.position.y = prof(W.dorsalU).cy + prof(W.dorsalU).ry - 0.12 + dy(W.dorsalU);
    W.fins.forEach((f) => { f.rotation.x = f.userData.base.x + Math.sin(w * t + ph) * 0.12 * f.userData.sd; f.rotation.z = Math.sin(w * t * 0.5 + ph) * 0.1; });
    if (W.jaw) W.jaw.rotation.z = -(o.jaw ?? 0);
    const lk = o.look ?? [0, 0]; W.eyes.forEach((E) => { E.pu.position.set(lk[0] * E.r * 0.35 * E.sd, lk[1] * E.r * 0.35, E.r * 0.45); const lid = o.lid ?? 0.15; E.lid.rotation.x = -Math.PI / 2 - 0.2 + lid * 1.6; E.brow.rotation.z = Math.PI / 2 + (o.brow ?? 0) * E.sd; });
    if (W.tongue) { const tk = o.tongue ?? 0; W.tongue.visible = tk > 0.01; if (tk > 0.01) { const P = prof(0.05); W.tongue.position.set(xOf(0.04) + 0.3 * tk * L / 16, P.cy - P.ry * 0.35, P.rz * 0.25); W.tongue.scale.setScalar(0.3 + 0.7 * tk); W.tongue.rotation.set(0, -0.4, Math.PI / 2 - 0.5); } }
  };
  return W;
}

const paintBase = (c, w, h, top, belly, edge = 0.1) => { for (let r = 0; r < h; r++) { const sn = -Math.sin(r / h * Math.PI * 2); const k = sm(-edge, 0.45, sn); c.fillStyle = mixHex(top, belly, k); c.fillRect(0, r, w, 1); } };
function mixHex(a, b, k) { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const ch = (s) => Math.round(((pa >> s) & 255) * (1 - k) + ((pb >> s) & 255) * k); return `rgb(${ch(16)},${ch(8)},${ch(0)})`; }

export const SPERM = {
  L: 16, nose: 0.035, colors: { top: '#7389a8', belly: '#b4c3d6' },
  table: [[0, 1.55, 1.12, 3.6, 0], [0.27, 1.6, 1.22, 3.3, 0], [0.36, 1.42, 1.26, 2.4, -0.12], [0.5, 1.45, 1.3, 2.1, -0.12], [0.68, 0.95, 0.8, 2.0, 0], [0.85, 0.38, 0.28, 2.0, 0.1], [1, 0.14, 0.08, 2.0, 0.15]],
  hump: (u) => 0.32 * Math.exp(-(((u - 0.62) / 0.03) ** 2)) + [0.69, 0.74, 0.79, 0.84].reduce((s, k) => s + 0.1 * Math.exp(-(((u - k) / 0.012) ** 2)), 0),
  eye: { u: 0.335, y: -0.45, r: 0.2 }, fins: [{ u: 0.4, y: -0.62, len: 1.4, w: 0.7, color: '#7389a8' }], fluke: { span: 2.4, chord: 1.4, under: '#9aabc2' }, jaw: { type: 'sperm', u0: 0.04, u1: 0.3 },
  paint(c, w, h) { paintBase(c, w, h, '#7389a8', '#b4c3d6');
    c.globalAlpha = 0.55; c.strokeStyle = '#dfe5ee'; c.lineWidth = 3; for (let k = 0; k < 70; k++) { const x = H(k, 1) * w * 0.3, y = H(k, 2) * h; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 18, y + (H(k, 3) - 0.5) * 30, x + 30 + H(k, 4) * 40, y + (H(k, 5) - 0.5) * 50); c.stroke(); }
    c.globalAlpha = 0.12; c.strokeStyle = '#3a4a62'; c.lineWidth = 2; for (let x = w * 0.36; x < w; x += 11) { c.beginPath(); for (let y = 0; y <= h; y += 16) c.lineTo(x + Math.sin(y * 0.05 + x) * 3, y); c.stroke(); }
    c.globalAlpha = 1; c.fillStyle = '#c9d0db'; for (let r = 0; r < h; r++) { const sn = -Math.sin(r / h * Math.PI * 2); if (sn > 0.78) c.fillRect(w * 0.03, r, w * 0.28, 1); } },
};
export const BLUE = {
  L: 30, nose: 0.05, colors: { top: '#5a82a8', belly: '#a9c3d8', pleat: 'rgba(40,70,100,0.35)' },
  table: [[0, 1.25, 1.9, 2.1, 0], [0.22, 1.8, 2.25, 2.0, 0], [0.4, 2.05, 2.15, 2.0, 0], [0.62, 1.5, 1.45, 2, 0.1], [0.82, 0.6, 0.45, 2, 0.25], [1, 0.18, 0.1, 2, 0.3]],
  eye: { u: 0.245, y: -0.18, r: 0.28 }, fins: [{ u: 0.3, y: -0.55, len: 3.2, w: 0.9, color: '#5a82a8' }], dorsal: { u: 0.77, h: 0.6, len: 1.2 }, fluke: { span: 3.6, chord: 2.0, under: '#87a6c2' }, jaw: { type: 'scoop', u0: 0.0, u1: 0.235 },
  paint(c, w, h) { paintBase(c, w, h, '#5a82a8', '#a9c3d8'); c.globalAlpha = 0.35; for (let k = 0; k < 900; k++) { c.fillStyle = H(k, 9) > 0.5 ? '#8fb0cc' : '#3f6488'; c.beginPath(); c.ellipse(H(k, 1) * w, H(k, 2) * h, 3 + H(k, 3) * 7, 2 + H(k, 4) * 4, 0, 0, 7); c.fill(); } c.globalAlpha = 1;
    c.strokeStyle = '#33506e'; c.lineWidth = 3; for (const yy of [0.18, 0.32]) { c.beginPath(); c.moveTo(0, h * yy); c.lineTo(w * 0.235, h * yy); c.stroke(); } },
};
export const HUMPBACK = {
  L: 15, nose: 0.05, colors: { top: '#2f3542', belly: '#e9edf2', pleat: 'rgba(40,45,60,0.55)' },
  table: [[0, 1.05, 1.35, 2.1, 0], [0.2, 1.5, 1.65, 2.0, 0], [0.4, 1.8, 1.75, 2.0, 0], [0.6, 1.3, 1.2, 2, 0.1], [0.82, 0.5, 0.4, 2, 0.22], [1, 0.15, 0.08, 2, 0.27]],
  hump: (u) => 0.35 * Math.exp(-(((u - 0.69) / 0.025) ** 2)),
  eye: { u: 0.275, y: -0.12, r: 0.22 }, fins: [{ u: 0.34, y: -0.5, len: 4.6, w: 0.85, color: '#dfe4ea', knobs: true }], fluke: { span: 2.7, chord: 1.6, under: '#e9edf2' }, jaw: { type: 'scoop', u0: 0.0, u1: 0.27 },
  paint(c, w, h) { paintBase(c, w, h, '#2f3542', '#e9edf2', -0.15); c.fillStyle = '#9aa3b0'; for (let k = 0; k < 60; k++) { c.beginPath(); c.arc(H(k, 1) * w * 0.25, h * (0.1 + H(k, 2) * 0.3) + (H(k, 5) > 0.5 ? h * 0.5 : 0), 3 + H(k, 3) * 4, 0, 7); c.fill(); }
    c.globalAlpha = 0.5; c.fillStyle = '#cfd5de'; for (let k = 0; k < 40; k++) { c.beginPath(); c.ellipse(w * (0.35 + H(k, 7) * 0.5), h * (0.62 + H(k, 8) * 0.25), 8 + H(k, 9) * 14, 4, 0, 0, 7); c.fill(); } c.globalAlpha = 1; },
};

// ---------------- giant squid ----------------
export function makeSquid(T, o = {}) {
  const g = new T.Group(); const red = o.color ?? '#e8553a';
  const spots = canvasTex(T, 256, 256, (c, w, h) => { c.fillStyle = red; c.fillRect(0, 0, w, h); c.fillStyle = '#b9322a'; for (let k = 0; k < 140; k++) { c.beginPath(); c.arc(H(k, 1) * w, H(k, 2) * h, 2 + H(k, 3) * 5, 0, 7); c.fill(); } });
  const mat = toon(T, '#ffffff', { map: spots });
  const prof = []; for (let i = 0; i <= 20; i++) { const k = i / 20; prof.push(new T.Vector2(0.42 * Math.sin(Math.PI * Math.min(1, k * 1.25)) ** 0.7 * (1 - 0.6 * k) + 0.001, -k * 2.6)); }
  prof.reverse(); const mantle = shadowed(new T.Mesh(new T.LatheGeometry(prof, 24).rotateZ(-Math.PI / 2), mat)); outline(T, mantle, 0.03); g.add(mantle);
  const finG = new T.SphereGeometry(1, 16, 8); finG.scale(0.5, 0.03, 0.42); for (const sd of [-1, 1]) { const f = new T.Mesh(finG, mat); f.position.set(-2.25, 0, sd * 0.3); outline(T, f, 0.02); g.add(f); }
  const head = shadowed(new T.Mesh(new T.SphereGeometry(0.33, 20, 16), mat)); head.scale.set(1.2, 0.9, 1); head.position.x = 0.25; outline(T, head, 0.03); g.add(head);
  for (const sd of [-1, 1]) { const e = new T.Mesh(new T.SphereGeometry(0.14, 16, 12), new T.MeshBasicMaterial({ color: '#ffffff' })); e.position.set(0.3, 0.06, sd * 0.27); outline(T, e, 0.02); g.add(e); const p = new T.Mesh(new T.SphereGeometry(0.075, 12, 8), new T.MeshBasicMaterial({ color: '#111' })); p.position.set(0.35, 0.06, sd * 0.37); g.add(p); }
  const arms = []; for (let k = 0; k < 10; k++) { const long = k >= 8, len = long ? 3.2 : 1.6, ag = new T.CylinderGeometry(0.02, long ? 0.07 : 0.09, len, 8, 16, false).translate(0, len / 2, 0).rotateZ(-Math.PI / 2);
    const m = shadowed(new T.Mesh(ag, mat)); outline(T, m, 0.02); const a = k / 8 * Math.PI * 2; m.position.set(0.5, Math.sin(a) * 0.13, Math.cos(a) * 0.13); g.add(m); m.userData = { base: Float32Array.from(ag.attributes.position.array), a: long ? (k - 8.5) * 0.7 : a, len, long }; arms.push(m); }
  return { g, arms, update(t, o2 = {}) { const curl = o2.curl ?? 0.5;
    for (const m of arms) { const { base, a, len, long } = m.userData; const p = m.geometry.attributes.position;
      for (let i = 0; i < p.count; i++) { const x = base[i * 3], k = x / len, sway = Math.sin(t * 3 + a * 2 - k * 4) * 0.35 * k * k * len * (long ? 0.5 : 1);
        const st = o2.stretch ?? 0, spread = Math.max(0.05, 1 + curl - st * 1.3); p.setXYZ(i, x * (1 - 0.1 * curl * k + st * 0.9), base[i * 3 + 1] + Math.sin(a) * k * len * 0.35 * spread + sway * (1 - st * 0.7), base[i * 3 + 2] + Math.cos(a) * k * len * 0.35 * spread + Math.cos(t * 2.4 + a) * 0.2 * k * k * len * (1 - st * 0.7)); }
      p.needsUpdate = true; m.geometry.computeVertexNormals(); }
    mantle.scale.set(1, 1 + Math.sin(t * 4) * 0.04, 1 + Math.sin(t * 4) * 0.04); } };
}

// ---------------- stomach interior ----------------
export function buildStomach(T, G, o = {}) {
  const S = {}; G.add(new T.HemisphereLight('#ff6f8f', '#3a0012', 0.35));
  const flesh = (R, sx, sy, sz, seed) => { const g = new T.SphereGeometry(R, 96, 64); const p = g.attributes.position, col = new Float32Array(p.count * 3), c = new T.Color(), v = new T.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const lat = Math.asin(v.y), lon = Math.atan2(v.z, v.x); const fold = Math.sin(lon * 9 + Math.sin(lat * 5 + seed) * 2.2) * 0.5 + 0.5; const n = fbm(v.x * 3 + seed, v.y * 3 + v.z * 2, 3);
      const r = R * (1 + 0.1 * (n - 0.5) + 0.06 * fold); p.setXYZ(i, v.x * r * sx, v.y * r * sy, v.z * r * sz); c.set('#ff8fa8').lerp(new T.Color('#d23c63'), fold * 0.6 + n * 0.3); if (v.y < -0.75) c.lerp(new T.Color('#b8284e'), 0.4); col.set([c.r, c.g, c.b], i * 3); }
    g.setAttribute('color', new T.BufferAttribute(col, 3)); g.computeVertexNormals(); const m = new T.Mesh(g, toon(T, '#ffffff', { vertexColors: true, side: T.BackSide })); m.receiveShadow = true; return m; };
  const surfOf = (R, sx, sy, sz, seed) => (d) => { const lat = Math.asin(Math.max(-1, Math.min(1, d.y))), lon = Math.atan2(d.z, d.x); const fold = Math.sin(lon * 9 + Math.sin(lat * 5 + seed) * 2.2) * 0.5 + 0.5; const n = fbm(d.x * 3 + seed, d.y * 3 + d.z * 2, 3); const r = R * (1 + 0.1 * (n - 0.5) + 0.06 * fold); return new T.Vector3(d.x * r * sx, d.y * r * sy, d.z * r * sz); };
  // wall detail: veins, thick folds, sphincter opening, ceiling drips, puddles, floating specks
  const decorate = (surf, seed, o3 = {}) => { const D = new T.Group(); D.userData.drips = [];
    const walk = (d0, steps, turn, scale = 0.985, kseed = 0) => { const pts = [], d = d0.clone().normalize(), hd = new T.Vector3(H(kseed, 1) - 0.5, H(kseed, 2) - 0.5, H(kseed, 3) - 0.5).cross(d).normalize();
      for (let i = 0; i < steps; i++) { pts.push(surf(d).multiplyScalar(scale)); hd.add(new T.Vector3(H(i, kseed + 4) - 0.5, H(i, kseed + 5) - 0.5, H(i, kseed + 6) - 0.5).multiplyScalar(turn)); hd.addScaledVector(d, -hd.dot(d)).normalize(); d.addScaledVector(hd, 0.09).normalize(); } return pts; };
    const rdir = (k, yMin = -0.55, yMax = 1) => { const y = yMin + H(k, seed + 11) * (yMax - yMin), a = H(k, seed + 12) * 6.283, r = Math.sqrt(1 - y * y); return new T.Vector3(Math.cos(a) * r, y, Math.sin(a) * r); };
    const veinM = toon(T, '#8a1d43'), veinM2 = toon(T, '#6b1aa0'), foldM = toon(T, '#f2809c');
    for (let k = 0; k < 16; k++) { const pts = walk(rdir(k), 18, 0.9, 0.99, k * 7 + seed); const tb = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 60, 0.045 - (k % 3) * 0.008, 6), k % 4 ? veinM : veinM2); outline(T, tb, 0.012); D.add(tb);
      for (let b = 0; b < 2; b++) { const st = pts[6 + b * 5]; const d = st.clone().normalize(); const bp = walk(d, 9, 1.4, 0.99, k * 13 + b + seed); const bt = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(bp), 30, 0.025, 5), veinM); D.add(bt); } }
    for (let k = 0; k < 11; k++) { const pts = walk(rdir(k + 40, -0.3, 0.95), 26, 0.25, 1.0, k * 5 + 90 + seed); const tb = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 90, 0.17 + H(k, 3) * 0.08, 10), foldM); outline(T, tb, 0.02); tb.receiveShadow = true; D.add(tb); }
    // sphincter (puckered ring) into the next chamber
    const sphD = (o3.sphDir ?? new T.Vector3(-1, 0.1, -0.4)).normalize(); const sp = surf(sphD).multiplyScalar(0.97);
    const tg = new T.TorusGeometry(0.95, 0.38, 18, 48); { const a = tg.attributes.position, vv = new T.Vector3(); for (let i = 0; i < a.count; i++) { vv.fromBufferAttribute(a, i); const ang = Math.atan2(vv.y, vv.x); const k = 1 + 0.07 * Math.sin(ang * 14); a.setXYZ(i, vv.x * k, vv.y * k, vv.z * (1 + 0.4 * Math.sin(ang * 14))); } tg.computeVertexNormals(); }
    const sph = new T.Mesh(tg, toon(T, '#d84f74')); outline(T, sph, 0.02); const hole = new T.Mesh(new T.CircleGeometry(0.85, 40), new T.MeshBasicMaterial({ map: canvasTex(T, 128, 128, (c) => { const g = c.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, '#000000'); g.addColorStop(0.7, '#2a0010'); g.addColorStop(1, '#6a0f2c'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }) })); hole.position.z = -0.05;
    const sg = new T.Group(); sg.add(sph, hole); sg.position.copy(sp); sg.lookAt(0, sp.y, 0); D.add(sg); D.userData.sph = sg;
    // drips from the ceiling
    const dc = o3.drip ?? '#ffd3df'; const drips = new T.InstancedMesh(new T.SphereGeometry(1, 10, 8), toon(T, dc), 26); outlineInst(T, drips, 0.25); drips.frustumCulled = false; D.add(drips);
    const src = []; for (let k = 0; k < 26; k++) { const d = rdir(k + 70, 0.5, 0.95); src.push(surf(d).multiplyScalar(0.96)); } D.userData.dripSrc = src; D.userData.dripM = drips; D.userData.floorY = o3.floorY ?? -3.3;
    // puddles + specks
    const pm = toon(T, o3.puddle ?? '#ffc79e', { emissive: o3.puddle ?? '#ffc79e', emissiveIntensity: 0.25 }); for (let k = 0; k < 7; k++) { const pd = new T.Mesh(new T.CircleGeometry(0.4 + H(k, seed) * 0.6, 24).rotateX(-Math.PI / 2), pm); const fp = surf(new T.Vector3((H(k, seed + 2) - 0.5) * 1.1, -1, (H(k, seed + 3) - 0.5) * 0.9).normalize()); pd.position.set(fp.x, fp.y + 0.04, fp.z); pd.scale.z = 0.6; if (!o3.noPuddles) (o3.floorParent ?? D).add(pd); }
    const SPN = 260, spg = new T.BufferGeometry(), spp = new Float32Array(SPN * 3); for (let k = 0; k < SPN; k++) spp.set([(H(k, seed + 20) - 0.5) * 10, (H(k, seed + 21) - 0.5) * 6, (H(k, seed + 22) - 0.5) * 8], k * 3); spg.setAttribute('position', new T.BufferAttribute(spp, 3));
    const specks = new T.Points(spg, new T.PointsMaterial({ color: o3.speck ?? '#ffd6e2', size: 0.05, transparent: true, opacity: 0.8 })); D.add(specks); D.userData.specks = specks;
    D.userData.update = (t) => { const m4b = new T.Matrix4(), qq = new T.Quaternion(), vv = new T.Vector3(), ss = new T.Vector3(); src.forEach((p0, k) => { const per = 1.4 + H(k, 5) * 1.2, ph = ((t + H(k, 6) * per) % per) / per; const hang = 0.45; let y = p0.y, sc = 0.04 + 0.05 * Math.min(1, ph / hang);
        if (ph > hang) { const f = (ph - hang) * per; y = p0.y - 4.9 * f * f; } if (y < D.userData.floorY) sc = 0.0001; drips.setMatrixAt(k, m4b.compose(vv.set(p0.x, y - sc, p0.z), qq.identity(), ss.set(sc * 0.8, sc * (ph > hang ? 1.6 : 1.2), sc * 0.8))); });
      drips.instanceMatrix.needsUpdate = true; specks.rotation.y = t * 0.03; specks.position.y = Math.sin(t * 0.4) * 0.15; sg.scale.setScalar(1 + 0.06 * Math.sin(t * 2.3)); };
    return D; };
  // chamber 1 (squeeze) at local origin, floor near y=-3.2
  S.c1 = flesh(5, 1.3, 0.75, 1.1, 1); G.add(S.c1); S.c1Base = Float32Array.from(S.c1.geometry.attributes.position.array);
  const glint = new T.InstancedMesh(new T.SphereGeometry(1, 8, 6), new T.MeshBasicMaterial({ color: '#ffc9d6' }), 90); const m4 = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), s3 = new T.Vector3();
  { const cp = S.c1.geometry.attributes.position, cn = S.c1.geometry.attributes.normal, nv = new T.Vector3(); for (let i = 0; i < 90; i++) { const vi = Math.floor(H(i, 1) * cp.count); v.fromBufferAttribute(cp, vi).multiplyScalar(0.985); nv.fromBufferAttribute(cn, vi); q.setFromUnitVectors(new T.Vector3(0, 0, 1), nv); glint.setMatrixAt(i, m4.compose(v, q, s3.set(0.05 + H(i, 3) * 0.06, 0.02 + H(i, 4) * 0.02, 0.01))); } }
  G.add(glint);
  S.dec1 = decorate(surfOf(5, 1.3, 0.75, 1.1, 1), 1, { sphDir: new T.Vector3(-1, -0.15, -0.6), floorY: -3.35, floorParent: G }); G.add(S.dec1);
  // half-digested squid on the floor
  S.oldSquid = makeSquid(T, { color: '#f0a48c' }); S.oldSquid.g.scale.setScalar(0.62); S.oldSquid.g.position.set(2.3, -3.05, -0.9); S.oldSquid.g.rotation.set(0, -0.6, 0.12); S.oldSquid.update(0, { curl: -0.6 }); G.add(S.oldSquid.g);
  // slime strands
  const strandM = toon(T, '#ffc4d3'); for (let k = 0; k < 9; k++) { const x = (H(k, 1) - 0.5) * 8, z = (H(k, 2) - 0.5) * 6; const cv = new T.CatmullRomCurve3([new T.Vector3(x, 3.4, z), new T.Vector3(x + 0.2, 1.8 - H(k, 3), z + 0.1), new T.Vector3(x + 0.6, 3.1, z + 0.4)]); const tb = new T.Mesh(new T.TubeGeometry(cv, 20, 0.03 + H(k, 4) * 0.03, 6), strandM); outline(T, tb, 0.012); G.add(tb); }
  // squid beaks + fish bones scattered
  const bone = toon(T, '#f3ead7'); const beak = toon(T, '#3a2418');
  const fishBones = (x, z, r) => { const f = new T.Group(); const sp = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 1.1, 6), bone); sp.rotation.z = Math.PI / 2; f.add(sp); for (let k = 0; k < 6; k++) { const rb = new T.Mesh(new T.TorusGeometry(0.16 - k * 0.015, 0.018, 6, 12, Math.PI), bone); rb.position.x = -0.35 + k * 0.13; rb.rotation.y = Math.PI / 2; f.add(rb); } const sk = new T.Mesh(new T.SphereGeometry(0.15, 12, 8), bone); sk.position.x = 0.62; sk.scale.set(1.3, 0.9, 0.7); f.add(sk); outline(T, sk, 0.015); f.position.set(x, -3.15, z); f.rotation.y = r; G.add(f); return f; };
  fishBones(-2.6, -1.2, 0.4); fishBones(2.9, 1.4, 2.2); fishBones(-0.8, 2.0, 1.3); fishBones(4.2, -1.6, 0.9);
  for (let k = 0; k < 18; k++) { const b = new T.Mesh(new T.ConeGeometry(0.12, 0.35, 8), beak); b.position.set((H(k, 5) - 0.5) * 7, -3.2, (H(k, 6) - 0.5) * 5); b.rotation.set(1.2, H(k, 7) * 6, 0.4); outline(T, b, 0.015); G.add(b); }
  // throat tunnel (for the slide), centred at local (-40, 0, 0), along x, sloping down
  const tg = new T.CylinderGeometry(1.6, 1.6, 40, 40, 80, true); { const p = tg.attributes.position, col = new Float32Array(p.count * 3), c = new T.Color(); for (let i = 0; i < p.count; i++) { const y = p.getY(i), x = p.getX(i), z = p.getZ(i); const rg = 0.5 + 0.5 * Math.sin(y * 4.5); const k = 1 + 0.08 * rg + 0.05 * (fbm(x * 2, y * 0.5 + z, 2) - 0.5); p.setXYZ(i, x * k, y, z * k); c.set('#ff9fb4').lerp(new T.Color('#c9365d'), rg * 0.7); col.set([c.r, c.g, c.b], i * 3); } tg.setAttribute('color', new T.BufferAttribute(col, 3)); tg.computeVertexNormals(); }
  S.tunnel = new T.Mesh(tg, toon(T, '#ffffff', { vertexColors: true, side: T.BackSide })); S.tunnel.rotation.z = Math.PI / 2 + 0.35; S.tunnel.position.set(-40, 0, 0); G.add(S.tunnel);
  // chamber 2 (acid) at local (+30, 0, 0)
  S.c2 = flesh(5, 1.25, 0.8, 1.1, 7); S.c2.position.set(30, 0, 0); G.add(S.c2);
  S.dec2 = decorate(surfOf(5, 1.25, 0.8, 1.1, 7), 7, { sphDir: new T.Vector3(0.9, 0.2, -0.5), drip: '#b8ff6a', floorY: -2.3, noPuddles: true, speck: '#e6ffc8' }); S.dec2.position.set(30, 0, 0); G.add(S.dec2);
  S.acidSquid = makeSquid(T, { color: '#d9a07a' }); S.acidSquid.g.scale.setScalar(0.55); S.acidSquid.g.position.set(31.6, -2.45, -0.6); S.acidSquid.g.rotation.set(0.25, 2.2, -0.2); G.add(S.acidSquid.g);
  const pg = new T.CircleGeometry(4.8, 80, 0, Math.PI * 2); pg.rotateX(-Math.PI / 2); S.poolBase = Float32Array.from(pg.attributes.position.array); S.poolGeo = pg;
  S.pool = new T.Mesh(pg, toon(T, '#8cff3f', { emissive: '#3c9a12', emissiveIntensity: 0.6, flatShading: true })); S.pool.position.set(30, -2.3, 0); G.add(S.pool);
  const poolL = new T.PointLight('#8dff4a', 40, 0, 1.4); poolL.position.set(30, -1.2, 0); G.add(poolL); S.poolL = poolL;
  S.ledge = new T.Mesh(new T.SphereGeometry(1.5, 32, 16), toon(T, '#e5607f')); S.ledge.scale.set(1.5, 0.45, 1.2); S.ledge.position.set(27.2, -2.35, 1.2); outline(T, S.ledge, 0.03); G.add(S.ledge);
  S.bubbles = new T.InstancedMesh(new T.SphereGeometry(1, 12, 8), toon(T, '#b6ff6a'), 50); outlineInst(T, S.bubbles, 0.08); G.add(S.bubbles);
  S.steam = new T.InstancedMesh(new T.SphereGeometry(1, 12, 8), new T.MeshBasicMaterial({ color: '#eaffd8', transparent: true, opacity: 0.22, depthWrite: false }), 30); G.add(S.steam);
  S.junk = []; [[31.5, 0.6, 'beak'], [29, -1.8, 'boot'], [32.3, -1.6, 'bones']].forEach(([x, z, k], i) => { let m; if (k === 'boot') { m = new T.Group(); const a = new T.Mesh(new T.BoxGeometry(0.4, 0.55, 0.3), toon(T, '#6b4423')); a.position.y = 0.2; const b = new T.Mesh(new T.BoxGeometry(0.7, 0.2, 0.32), toon(T, '#6b4423')); b.position.set(0.15, -0.05, 0); outline(T, a, 0.015); outline(T, b, 0.015); m.add(a, b); }
    else if (k === 'beak') { m = new T.Mesh(new T.ConeGeometry(0.18, 0.5, 8), beak); outline(T, m, 0.015); } else m = fishBones(0, 0, 0); m.position.set(x, -2.25, z); m.userData = { x, z, i }; G.add(m); S.junk.push(m); });
  S.update = (t, o2 = {}) => {
    const sq = o2.squeeze ?? 0; const p = S.c1.geometry.attributes.position; if (sq > 0.001 || S.lastSq > 0.001) { for (let i = 0; i < p.count; i++) { const x = S.c1Base[i * 3], y = S.c1Base[i * 3 + 1], z = S.c1Base[i * 3 + 2]; const k = 1 - sq * (0.42 + 0.08 * Math.sin(t * 9 + y * 2)) * (1 - Math.abs(y) / 4.5 * 0.5); p.setXYZ(i, x * k, y * (1 - sq * 0.15), z * k); } p.needsUpdate = true; S.c1.geometry.computeVertexNormals(); }
    S.lastSq = sq; glint.scale.set(1 - sq * 0.42, 1 - sq * 0.15, 1 - sq * 0.42); S.dec1.userData.update(t); S.dec2.userData.update(t); S.acidSquid.update(t * 0.4, { curl: -0.4 }); S.acidSquid.g.position.y = -2.45 + Math.sin(t * 1.3) * 0.04;
    const a = S.poolGeo.attributes.position; for (let i = 0; i < a.count; i++) { const x = S.poolBase[i * 3], z = S.poolBase[i * 3 + 2]; const r = Math.hypot(x, z); a.setY(i, Math.sin(r * 3 - t * 3) * 0.05 * (1 - r / 5) + Math.sin(x * 2 + t * 2) * 0.03); } a.needsUpdate = true; S.poolGeo.computeVertexNormals();
    for (let i = 0; i < 50; i++) { const ph = (t * (0.6 + H(i, 1) * 0.8) + H(i, 2)) % 1; const r = H(i, 3) * 4, an = H(i, 4) * 6.283; const sc = ph < 0.85 ? 0.06 + ph * 0.2 : 0.001; S.bubbles.setMatrixAt(i, m4.compose(v.set(30 + Math.cos(an) * r, -2.25 + sc * 0.4, Math.sin(an) * r * 0.9), q.identity(), s3.set(sc, sc * 0.8, sc))); }
    S.bubbles.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < 30; i++) { const ph = (t * 0.35 + H(i, 5)) % 1; const r = H(i, 6) * 4, an = H(i, 7) * 6.283; S.steam.setMatrixAt(i, m4.compose(v.set(30 + Math.cos(an) * r, -2.1 + ph * 3.2, Math.sin(an) * r * 0.8), q.identity(), s3.setScalar(0.08 + ph * 0.22))); } S.steam.instanceMatrix.needsUpdate = true;
    S.junk.forEach((m) => { m.position.y = -2.25 + Math.sin(t * 1.5 + m.userData.i) * 0.05; m.rotation.y = t * 0.2 + m.userData.i; });
    poolL.intensity = 40 + Math.sin(t * 7) * 6;
  };
  return S;
}

// ---------------- ocean surface (above water) ----------------
export function buildSurface(T, G, scene, o = {}) {
  const O = {}; O.sky = new T.Color('#cfe6ff');
  O.dome = makeSkyDome(T, { sun: o.sun ?? [0.16, 0.2, -1], zenith: '#2f74e0', horizon: '#cfe6ff', cover: 0.42 }); G.add(O.dome);
  const ridge = makeRidges(T, { r0: 330, r1: 720, h: 95, seed: 7, arc: [Math.PI * 1.08, Math.PI * 1.92], haze: '#c6dcf0', grass: '#4f7f3c' }); ridge.position.y = -1.5; G.add(ridge);
  const far = new T.Mesh(new T.CircleGeometry(1300, 64).rotateX(-Math.PI / 2), toon(T, '#1b9be0')); far.position.y = -0.25; G.add(far);
  const sun = new T.DirectionalLight('#fff3dc', 2.4); sun.position.set(8, 14, 10); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 4; Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 60 }); G.add(sun, sun.target);
  G.add(new T.HemisphereLight('#d9f1ff', '#1f6fa8', 1.3)); const rim = new T.DirectionalLight('#cfe6ff', 1.2); rim.position.set(-6, 5, -9); G.add(rim);
  const fill = new T.DirectionalLight('#ffe9cf', 0.5); fill.position.set(-10, 3, 8); G.add(fill);
  const og = new T.PlaneGeometry(260, 260, 120, 120).rotateX(-Math.PI / 2); O.geo = og; O.base = Float32Array.from(og.attributes.position.array);
  O.ocean = new T.Mesh(og, toon(T, '#1fa6e8', { flatShading: true })); O.ocean.receiveShadow = true; G.add(O.ocean);
  const foam = new T.InstancedMesh(new T.CircleGeometry(1, 10).rotateX(-Math.PI / 2), toon(T, '#ffffff'), 220); const m4 = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), s3 = new T.Vector3(); O.foamP = []; for (let i = 0; i < 220; i++) O.foamP.push([(H(i, 1) - 0.5) * 70, (H(i, 2) - 0.6) * 70, 0.2 + H(i, 3) * 0.5]); G.add(foam); O.foam = foam;
  O.waveY = (x, z, t) => Math.sin(x * 0.35 + t * 1.3) * 0.18 + Math.sin(z * 0.27 - t * 1.1) * 0.15 + Math.sin((x + z) * 0.8 + t * 2.1) * 0.05;
  // lobster boat
  const boat = new T.Group(); const hs = new T.Shape(); hs.moveTo(-2.2, 0.9); hs.lineTo(2.4, 0.9); hs.quadraticCurveTo(2.7, 0.2, 1.6, -0.4); hs.lineTo(-2.2, -0.4); hs.lineTo(-2.2, 0.9);
  const hull = shadowed(new T.Mesh(new T.ExtrudeGeometry(hs, { depth: 1.8, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08 }).translate(0, 0, -0.9), toon(T, '#ffffff'))); outline(T, hull, 0.04); boat.add(hull);
  const stripe = new T.Mesh(new T.BoxGeometry(4.6, 0.18, 2.0), toon(T, '#e23b3b')); stripe.position.set(0.1, 0.55, 0); boat.add(stripe);
  const cab = shadowed(new T.Mesh(new T.BoxGeometry(1.4, 1.1, 1.5), toon(T, '#f7f4ea'))); cab.position.set(-0.6, 1.5, 0); outline(T, cab, 0.03); boat.add(cab);
  const roof = new T.Mesh(new T.BoxGeometry(1.7, 0.12, 1.8), toon(T, '#2b6cb0')); roof.position.set(-0.6, 2.1, 0); outline(T, roof, 0.02); boat.add(roof);
  for (const z of [-0.76, 0.76]) { const w = new T.Mesh(new T.PlaneGeometry(0.9, 0.45), new T.MeshBasicMaterial({ color: '#1b2a3a', side: T.DoubleSide })); w.position.set(-0.6, 1.65, z); boat.add(w); }
  const ant = new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 1.2, 6), toon(T, '#333')); ant.position.set(-0.9, 2.7, 0.3); boat.add(ant);
  const trap = new T.Mesh(new T.BoxGeometry(0.7, 0.45, 0.5), toon(T, '#f2c14e', { wireframe: false })); trap.position.set(1.3, 1.15, 0.3); outline(T, trap, 0.02); boat.add(trap);
  boat.position.set(-9, 0, -16); boat.rotation.y = 0.5; G.add(boat); O.boat = boat;
  O.buoys = [0, 1, 2, 3, 4].map((k) => { const b = new T.Group(); const c1 = new T.Mesh(new T.CapsuleGeometry(0.18, 0.4, 4, 10), toon(T, ['#ff3b3b', '#ffd23f', '#3b82ff', '#ff8a1c', '#22c55e'][k])); const c2 = new T.Mesh(new T.CylinderGeometry(0.19, 0.19, 0.12, 12), toon(T, '#ffffff')); c2.position.y = 0.05; outline(T, c1, 0.02); b.add(c1, c2); b.position.set(-6 + k * 3.2, 0, -8 - H(k, 2) * 8); b.userData.k = k; G.add(b); return b; });
  // puffy clouds
  const cm = toon(T, '#ffffff'); for (let k = 0; k < 12; k++) { const c = new T.Group(); for (let j = 0; j < 6; j++) { const s = new T.Mesh(new T.SphereGeometry(1, 16, 12), cm); s.position.set((j - 2.5) * 1.3, Math.sin(j * 1.7) * 0.5 + (j % 2) * 0.6, H(j, k) * 0.8); s.scale.setScalar(1.1 + H(j, k + 3) * 0.9); outline(T, s, 0.06); c.add(s); } c.position.set((H(k, 1) - 0.5) * 200, 22 + H(k, 2) * 16, -110 - H(k, 3) * 50); c.scale.setScalar(1.2 + H(k, 4)); G.add(c); }
  // splash particles (call splash(t,t0,x,z,n))
  O.drops = new T.InstancedMesh(new T.SphereGeometry(1, 10, 8), toon(T, '#c9f3ff'), 260); outlineInst(T, O.drops, 0.15); O.drops.frustumCulled = false; G.add(O.drops); O.bursts = o.bursts ?? [];
  O.ring = new T.Mesh(new T.TorusGeometry(1, 0.07, 8, 48).rotateX(Math.PI / 2), toon(T, '#ffffff')); G.add(O.ring);
  const gm = toon(T, '#ffffff'), gw = new T.BoxGeometry(0.9, 0.04, 0.22).translate(0.45, 0, 0); O.gulls = [0, 1, 2, 3, 4, 5].map((k) => { const b = new T.Group(); const bd = new T.Mesh(new T.CapsuleGeometry(0.09, 0.35, 4, 8).rotateZ(Math.PI / 2), gm); outline(T, bd, 0.02); b.add(bd);
    const w = [-1, 1].map((sd) => { const m = new T.Mesh(gw, gm); outline(T, m, 0.015); m.rotation.y = sd > 0 ? -Math.PI / 2 : Math.PI / 2; const p = new T.Group(); p.add(m); b.add(p); return p; }); b.userData = { k, w }; G.add(b); return b; });
  O.update = (t) => { O.dome.update(t);
    O.gulls.forEach((b) => { const k = b.userData.k, a = t * 0.25 + k * 1.05; b.position.set(Math.cos(a) * (9 + k * 2) - 3, 9 + k * 1.3 + Math.sin(t + k) * 0.4, -14 + Math.sin(a) * (6 + k)); b.rotation.y = -a; const f = Math.sin(t * 7 + k * 2) * 0.55; b.userData.w[0].rotation.x = f; b.userData.w[1].rotation.x = -f; });
    const a = og.attributes.position; for (let i = 0; i < a.count; i++) a.setY(i, O.waveY(O.base[i * 3], O.base[i * 3 + 2], t)); a.needsUpdate = true; og.computeVertexNormals();
    for (let i = 0; i < 220; i++) { const [x, z, s] = O.foamP[i]; const xx = x + Math.sin(t * 0.3 + i) * 0.5; foam.setMatrixAt(i, m4.compose(v.set(xx, O.waveY(xx, z, t) + 0.03, z), q.identity(), s3.set(s, 1, s * 0.6))); } foam.instanceMatrix.needsUpdate = true;
    O.boat.position.y = O.waveY(-9, -16, t) - 0.25; O.boat.rotation.z = Math.sin(t * 1.2) * 0.05; O.buoys.forEach((b) => { b.position.y = O.waveY(b.position.x, b.position.z, t) + 0.1; b.rotation.z = Math.sin(t * 2 + b.userData.k) * 0.2; });
    let n = 0; O.ring.visible = false;
    for (const B of O.bursts) { const d = t - B.t0; if (d < 0 || d > 2.2) continue; if (B.ring && d < 1.2) { O.ring.visible = true; O.ring.position.set(B.x, 0.05, B.z); const rr = 1.2 + d * 2.2; O.ring.scale.set(rr, 1 - d * 0.7, rr); }
      for (let i = 0; i < B.n && n < 260; i++, n++) { const an = H(i, B.seed) * 6.283, sp = B.speed * (0.4 + H(i, B.seed + 1) * 0.8), up = B.up * (0.5 + H(i, B.seed + 2)); const x = B.x + Math.cos(an) * sp * d, z = B.z + Math.sin(an) * sp * d, y = (B.y ?? 0) + up * d - 4.9 * d * d; const s = Math.max(0, (0.05 + H(i, B.seed + 3) * 0.09) * (1 - d / 2.2)); O.drops.setMatrixAt(n, m4.compose(v.set(x, Math.max(-0.3, y), z), q.identity(), s3.setScalar(y < -0.2 ? 0.0001 : s))); } }
    for (; n < 260; n++) O.drops.setMatrixAt(n, m4.compose(v.set(0, -50, 0), q.identity(), s3.setScalar(0.0001))); O.drops.instanceMatrix.needsUpdate = true;
  };
  return O;
}

// ---------------- stick man props ----------------
export function addMask(T, man, o = {}) {
  const m = new T.Group(); man.head.add(m);
  const glass = new T.Mesh(new T.SphereGeometry(1, 24, 16), new T.MeshBasicMaterial({ color: '#bdf3ff', transparent: true, opacity: 0.32, depthWrite: false })); glass.scale.set(0.2, 0.13, 0.07); glass.position.set(0, 0.05, 0.215); m.add(glass);
  const fr = new T.Mesh(new T.TorusGeometry(1, 0.16, 10, 40), toon(T, o.frame ?? '#ffd23f')); fr.scale.set(0.205, 0.14, 0.25); fr.position.set(0, 0.05, 0.215); outline(T, fr, 0.06); m.add(fr);
  const strap = new T.Mesh(new T.TorusGeometry(0.236, 0.018, 8, 40), toon(T, '#1d1d24')); strap.rotation.x = Math.PI / 2 + 0.1; strap.position.y = 0.06; m.add(strap);
  if (o.snorkel !== false) { const cv = new T.CatmullRomCurve3([new T.Vector3(0.02, -0.1, 0.235), new T.Vector3(0.16, -0.14, 0.21), new T.Vector3(0.26, -0.02, 0.1), new T.Vector3(0.27, 0.25, 0.02), new T.Vector3(0.25, 0.42, 0.0)]);
    const tube = new T.Mesh(new T.TubeGeometry(cv, 24, 0.028, 8), toon(T, o.snorkel ?? '#ff7a1a')); outline(T, tube, 0.01); m.add(tube); }
  return m;
}
export function makeLobster(T) {
  const g = new T.Group(); const r = toon(T, '#e0322d');
  const b = new T.Mesh(new T.CapsuleGeometry(0.06, 0.14, 4, 10), r); b.rotation.z = Math.PI / 2; outline(T, b, 0.01); g.add(b);
  for (let k = 0; k < 3; k++) { const s = new T.Mesh(new T.SphereGeometry(0.05 - k * 0.008, 10, 8), r); s.position.set(-0.13 - k * 0.06, 0, 0); s.scale.y = 0.7; g.add(s); }
  for (const sd of [-1, 1]) { const c = new T.Mesh(new T.SphereGeometry(0.05, 10, 8), r); c.scale.set(1.6, 0.8, 1); c.position.set(0.2, 0, sd * 0.08); outline(T, c, 0.01); g.add(c); const an = new T.Mesh(new T.CylinderGeometry(0.004, 0.004, 0.25, 4), r); an.position.set(0.2, 0.08, sd * 0.03); an.rotation.z = -0.9; g.add(an); }
  return g;
}

// ---------------- inside a baleen whale's mouth (long axis x, throat at -x end) ----------------
export function buildMouth(T, G) {
  const M = {}; G.add(new T.HemisphereLight('#ffd6e0', '#5a1028', 1.0)); const key = new T.DirectionalLight('#c8f2ff', 1.8); key.position.set(6, 4, 8); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0005; key.shadow.radius = 3; Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 30 }); G.add(key, key.target); const pl = new T.PointLight('#ff9fb4', 12, 0, 1.5); pl.position.set(-4, 1, 1.5); G.add(pl);
  const cg = new T.SphereGeometry(1, 96, 48); { const p = cg.attributes.position, col = new Float32Array(p.count * 3), c = new T.Color(), v = new T.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = fbm(v.x * 4 + 3, v.y * 4 + v.z * 3, 3), rg = 0.5 + 0.5 * Math.sin(v.x * 26 + n * 3); const k = 1 + 0.05 * (n - 0.5) + 0.02 * rg; p.setXYZ(i, v.x * 7.5 * k, v.y * 2.7 * k + 0.6, v.z * 4.4 * k); c.set('#ff9db2').lerp(new T.Color('#d9456b'), rg * 0.45 + n * 0.3); col.set([c.r, c.g, c.b], i * 3); } cg.setAttribute('color', new T.BufferAttribute(col, 3)); cg.computeVertexNormals(); }
  { const cav = new T.Mesh(cg, toon(T, '#ffffff', { vertexColors: true, side: T.BackSide })); cav.receiveShadow = true; G.add(cav); }
  const tt = canvasTex(T, 256, 256, (c, w, h) => { c.fillStyle = '#ee7591'; c.fillRect(0, 0, w, h); for (let k = 0; k < 500; k++) { c.fillStyle = H(k, 2) > 0.5 ? '#f68aa3' : '#d9587a'; c.beginPath(); c.arc(H(k, 3) * w, H(k, 4) * h, 2 + H(k, 5) * 4, 0, 7); c.fill(); } c.strokeStyle = '#c44468'; c.lineWidth = 4; c.beginPath(); c.moveTo(0, h / 2); c.lineTo(w, h / 2); c.stroke(); });
  const tongue = new T.Mesh(new T.SphereGeometry(1, 64, 32), toon(T, '#ffffff', { map: tt })); tongue.scale.set(6.0, 1.3, 3.3); tongue.position.set(0.6, -2.05, 0); outline(T, tongue, 0.012); tongue.receiveShadow = true; G.add(tongue); M.tongue = tongue;
  // baleen plates hanging from the roof edges + hairy fringe
  const N = 130, plate = new T.BoxGeometry(0.05, 2.3, 0.42).translate(0, -1.15, 0), fr = new T.ConeGeometry(0.1, 0.5, 5).translate(0, -0.25, 0);
  const bp = new T.InstancedMesh(plate, toon(T, '#ffffff'), N * 2), bf = new T.InstancedMesh(fr, toon(T, '#d9c9a4'), N * 2); const m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), s3 = new T.Vector3(), c = new T.Color();
  let i = 0; for (const sd of [-1, 1]) for (let k = 0; k < N; k++, i++) { const x = -6.4 + k * 0.1, ex = Math.sqrt(Math.max(0, 1 - (x / 7.5) ** 2)); const z = sd * 3.3 * ex, top = 0.6 + 2.2 * ex; const len = (0.6 + 0.4 * ex) * (0.9 + H(k, sd + 3) * 0.2);
    q.setFromEuler(e.set(sd * 0.22, 0, 0)); bp.setMatrixAt(i, m4.compose(v.set(x, top, z), q, s3.set(1, len, 1))); bp.setColorAt(i, c.set(k % 3 ? '#3b3634' : '#4d4542')); bf.setMatrixAt(i, m4.compose(v.set(x, top - 2.3 * len * Math.cos(0.22), z - sd * 2.3 * len * Math.sin(0.22)), q, s3.set(1, 1 + H(k, 9), 1))); }
  outlineInst(T, bp, 0.012); bp.castShadow = true; bf.castShadow = true; G.add(bp, bf);
  // throat: small puckered opening at the back
  const tg = new T.TorusGeometry(0.38, 0.16, 16, 40); { const a = tg.attributes.position, vv = new T.Vector3(); for (let j = 0; j < a.count; j++) { vv.fromBufferAttribute(a, j); const ang = Math.atan2(vv.y, vv.x), k = 1 + 0.08 * Math.sin(ang * 12); a.setXYZ(j, vv.x * k, vv.y * k, vv.z * (1 + 0.5 * Math.sin(ang * 12))); } tg.computeVertexNormals(); }
  const th = new T.Group(); const ringM = new T.Mesh(tg, toon(T, '#d04a70')); outline(T, ringM, 0.012); const hole = new T.Mesh(new T.CircleGeometry(0.36, 32), new T.MeshBasicMaterial({ color: '#12000a' })); hole.position.z = -0.03; th.add(ringM, hole);
  th.position.set(-6.85, -0.45, 0); th.rotation.y = Math.PI / 2; G.add(th); M.throat = th;
  // krill drifting
  const kr = new T.InstancedMesh(new T.CapsuleGeometry(0.03, 0.09, 3, 6), toon(T, '#ff8a5c'), 160); kr.frustumCulled = false; G.add(kr); M.krill = kr;
  M.update = (t) => { for (let j = 0; j < 160; j++) { const x = -6 + H(j, 1) * 12 + Math.sin(t * 0.5 + j) * 0.3, y = -0.6 + H(j, 2) * 2.6 + Math.sin(t * 0.8 + j * 2) * 0.15, z = (H(j, 3) - 0.5) * 5; kr.setMatrixAt(j, m4.compose(v.set(x, y, z), q.setFromEuler(e.set(t + j, j, Math.sin(t * 3 + j))), s3.setScalar(1))); } kr.instanceMatrix.needsUpdate = true; th.scale.setScalar(1 + 0.05 * Math.sin(t * 3)); };
  return M;
}
