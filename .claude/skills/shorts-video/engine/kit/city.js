// City street kit (from the hunting short): human-scale street at sunset (1 unit ~ 0.85 m, stick man ~2 units). Street runs along z. buildCity(G, fx, { pad, cctv })
// Hero rooftops A/B on the east side (x 8..22) split by an alley at z -2..2; rocket plaza at the north end (z ~ 92).
import * as THREE from 'three';
import { toon, outline } from '/engine/kit/toon.js';
import { makeSkyDome, makeRidges, forest } from '/engine/kit/nature.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { loadModel } from '/engine/kit/models.js';
import { H, canvasTex, glowTex, puffTex, boxGeo, bx, C3, fbm2 } from './util.js';

export const RH = 16;                       // hero rooftop height
export const ROOF_A = [8, 22, -26, -2], ROOF_B = [8, 22, 2, 26]; // [x0, x1, z0, z1]
export const SW = 0.18;                     // sidewalk height
export const PAD = [0, 96];                 // rocket pad centre (x, z)
export const SUNDIR = new THREE.Vector3(-0.42, 0.13, -0.9).normalize();
export const gnd = (x, z) => (z > 64 ? 0.02 : Math.abs(x) > 5 ? SW : 0);

// ---------- textures ----------
// facade tile = 8 x 8 units (2 floors x 4 bays); kinds: 0 brick sash, 1 glass curtain, 2 stucco balconies, 3 storefront (podium)
function facadeTex(kind, seed = 0) { // map + tex.userData.glow (lit windows only, for emissiveMap night lighting)
  let g2 = null; const glow = canvasTex(512, 512, (x) => { g2 = x; x.fillStyle = '#000'; x.fillRect(0, 0, 512, 512); });
  const tex = canvasTex(512, 512, (x) => {
    x.fillStyle = '#ffffff'; x.fillRect(0, 0, 512, 512);
    const win = (gx, gy, w, h, lit, s) => { const g = x.createLinearGradient(gx, gy, gx + w * 0.7, gy + h);
      if (lit) { g.addColorStop(0, '#fff3c4'); g.addColorStop(0.5, '#ffd27a'); g.addColorStop(1, '#e99a46'); } else { g.addColorStop(0, '#c6dcf2'); g.addColorStop(0.5, '#6f8fb8'); g.addColorStop(1, '#2e4468'); }
      x.fillStyle = g; x.fillRect(gx, gy, w, h); if (lit && g2) { g2.fillStyle = '#ffd48a'; g2.fillRect(gx, gy, w, h); }
      if (!lit) { x.fillStyle = 'rgba(255,255,255,0.28)'; x.beginPath(); x.moveTo(gx + w * 0.1, gy + h); x.lineTo(gx + w * 0.45, gy); x.lineTo(gx + w * 0.62, gy); x.lineTo(gx + w * 0.27, gy + h); x.fill(); }
      if (H(s, 3) > 0.55) { x.fillStyle = lit ? 'rgba(255,236,200,0.85)' : 'rgba(236,230,214,0.85)'; x.fillRect(gx, gy, w, h * (0.18 + H(s, 4) * 0.35)); } };
    if (kind === 0) { // red brick, sash windows, stone sills and lintels
      x.fillStyle = '#b8644a'; x.fillRect(0, 0, 512, 512);
      for (let r = 0; r < 64; r++) for (let q = 0; q < 17; q++) { const v = H(q + r * 17, seed + 1); x.fillStyle = `rgb(${150 + v * 50},${76 + v * 30},${56 + v * 22})`; x.fillRect(q * 32 - (r % 2) * 16, r * 8, 30, 6); }
      for (let f = 0; f < 2; f++) for (let b = 0; b < 4; b++) { const gx = b * 128 + 30, gy = f * 256 + 50; x.fillStyle = '#e8e0d0'; x.fillRect(gx - 10, gy - 16, 88, 14); x.fillRect(gx - 8, gy + 150, 84, 12);
        x.fillStyle = '#3a3634'; x.fillRect(gx - 4, gy - 3, 76, 150); win(gx, gy, 68, 144, H(f * 4 + b, seed + 7) > 0.62, f * 4 + b + seed); x.fillStyle = '#efe8dc'; x.fillRect(gx, gy + 70, 68, 6); x.fillRect(gx + 32, gy, 4, 144); }
      x.fillStyle = 'rgba(60,30,20,0.25)'; x.fillRect(0, 248, 512, 8);
    } else if (kind === 1) { // glass curtain wall
      for (let f = 0; f < 2; f++) { for (let b = 0; b < 4; b++) win(b * 128 + 4, f * 256 + 8, 120, 236, H(f * 4 + b, seed + 9) > 0.7, f * 7 + b + seed * 3);
        x.fillStyle = '#56657a'; x.fillRect(0, f * 256 + 236, 512, 20); }
      x.fillStyle = '#dfe6ee'; for (let b = 0; b <= 4; b++) x.fillRect(b * 128 - 4, 0, 8, 512);
    } else if (kind === 2) { // pastel stucco with balconies
      x.fillStyle = '#ffffff'; x.fillRect(0, 0, 512, 512); for (let i = 0; i < 1800; i++) { x.fillStyle = `rgba(120,110,100,${0.03 + H(i, seed) * 0.05})`; x.fillRect(H(i, 2) * 512, H(i, 3) * 512, 6, 3); }
      for (let f = 0; f < 2; f++) for (let b = 0; b < 4; b++) { const gx = b * 128 + 26, gy = f * 256 + 40; x.fillStyle = '#5a4e48'; x.fillRect(gx - 5, gy - 5, 86, 172); win(gx, gy, 76, 162, H(b, f + seed * 3) > 0.6, b + f * 5 + seed);
        x.fillStyle = '#3d3a3a'; x.fillRect(gx - 12, gy + 120, 100, 6); for (let k = 0; k < 9; k++) x.fillRect(gx - 12 + k * 12.5, gy + 126, 3, 40); x.fillRect(gx - 12, gy + 164, 100, 5); }
    } else { // storefront podium: awning, sign, big window, door
      x.fillStyle = '#2f333b'; x.fillRect(0, 0, 512, 512); const cols = ['#e8433a', '#2a9d8f', '#f4a261', '#3a6ea8', '#e9c46a', '#8a5cc0'];
      for (let q = 0; q < 2; q++) { const ox = q * 256; win(ox + 18, 190, 150, 300, H(q, seed + 2) > 0.3, q + seed); x.fillStyle = '#d9dee6'; x.fillRect(ox + 90, 190, 5, 300);
        x.fillStyle = '#4a3226'; x.fillRect(ox + 182, 230, 58, 270); x.fillStyle = '#e8c878'; x.fillRect(ox + 228, 360, 6, 18);
        const c = cols[Math.floor(H(q, seed + 11) * cols.length)]; x.fillStyle = c; x.fillRect(ox, 104, 256, 74); x.fillStyle = 'rgba(255,255,255,0.8)'; for (let k = 0; k < 16; k += 2) x.fillRect(ox + k * 16, 104, 16, 74);
        x.fillStyle = '#1a1c22'; x.fillRect(ox + 10, 16, 236, 76); x.fillStyle = '#ffe9b0'; x.font = 'bold 50px sans-serif'; x.fillText(['CAFE', 'DELI', 'BANK', 'PIZZA', 'BOOKS', 'SHOES', 'TOYS', 'NEWS'][Math.floor(H(q, seed + 12) * 8)], ox + 26, 72); }
    }
    x.fillStyle = '#ffffff'; x.fillRect(0, 0, 4, 4);
  }, [1, 1]); glow.needsUpdate = true; tex.userData.glow = glow; return tex;
}
function roadTex() { return canvasTex(512, 1024, (x, w, h) => { x.fillStyle = '#4b4e55'; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) { const v = 60 + H(i, 1) * 40; x.fillStyle = `rgba(${v},${v},${v + 4},0.5)`; x.fillRect(H(i, 2) * w, H(i, 3) * h, 2, 2); }
  for (let i = 0; i < 18; i++) { x.fillStyle = `rgba(30,30,34,${0.15 + H(i, 5) * 0.2})`; x.beginPath(); x.ellipse(H(i, 6) * w, H(i, 7) * h, 20 + H(i, 8) * 60, 8 + H(i, 9) * 20, H(i, 4) * 3, 0, 7); x.fill(); }
  x.fillStyle = '#f0c63a'; x.fillRect(w / 2 - 11, 0, 7, h); x.fillRect(w / 2 + 4, 0, 7, h); x.fillStyle = '#eeeeee'; for (let y = 0; y < h; y += 128) { x.fillRect(w * 0.25 - 4, y, 8, 70); x.fillRect(w * 0.75 - 4, y, 8, 70); }
  x.fillStyle = 'rgba(255,255,255,0.85)'; x.fillRect(8, 0, 6, h); x.fillRect(w - 14, 0, 6, h); }, [1, 30]); }
function paveTex() { return canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#c9c4bb'; x.fillRect(0, 0, w, h);
  for (let r = 0; r < 8; r++) for (let q = 0; q < 8; q++) { const v = H(q, r) * 18; x.fillStyle = `rgb(${196 + v},${191 + v},${182 + v})`; x.fillRect(q * 64 + 2, r * 64 + 2, 60, 60); }
  for (let i = 0; i < 9000; i++) { x.fillStyle = `rgba(90,86,80,${H(i, 4) * 0.2})`; x.fillRect(H(i, 5) * w, H(i, 6) * h, 2, 2); } }, [3, 60]); }
function gravelTex() { return canvasTex(512, 512, (x) => { x.fillStyle = '#7d8189'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 26000; i++) { const v = 95 + H(i, 91) * 90; x.fillStyle = `rgba(${v},${v},${v + 6},0.55)`; x.fillRect(H(i, 92) * 512, H(i, 93) * 512, 2, 2); }
  x.strokeStyle = 'rgba(40,42,48,0.5)'; x.lineWidth = 3; for (let k = 0; k <= 4; k++) { x.beginPath(); x.moveTo(k * 128, 0); x.lineTo(k * 128, 512); x.stroke(); x.beginPath(); x.moveTo(0, k * 128); x.lineTo(512, k * 128); x.stroke(); }
  for (let i = 0; i < 14; i++) { x.fillStyle = `rgba(50,52,58,${0.12 + H(i, 94) * 0.15})`; x.beginPath(); x.ellipse(H(i, 95) * 512, H(i, 96) * 512, 20 + H(i, 97) * 50, 10 + H(i, 98) * 30, H(i, 99) * 3, 0, 7); x.fill(); } }, [3, 3]); }
export function faceTex() { // phone screen: WANTED + the hero's face (black head, big eyes, red scarf)
  return canvasTex(128, 256, (x) => { const g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#ff4d5a'); g.addColorStop(1, '#a8102a'); x.fillStyle = g; x.fillRect(0, 0, 128, 256);
    x.fillStyle = '#fff'; x.font = 'bold 22px sans-serif'; x.textAlign = 'center'; x.fillText('WANTED', 64, 34); x.fillStyle = '#ffe7a8'; x.fillRect(14, 48, 100, 120);
    x.fillStyle = '#26262c'; x.beginPath(); x.arc(64, 104, 40, 0, 7); x.fill(); x.fillStyle = '#fff'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(64 + s * 15, 98, 11, 14, 0, 0, 7); x.fill(); } x.fillStyle = '#111'; for (const s of [-1, 1]) { x.beginPath(); x.arc(64 + s * 15, 100, 5, 0, 7); x.fill(); }
    x.fillStyle = '#ff2e3f'; x.fillRect(30, 140, 68, 14); x.fillStyle = '#fff'; x.font = 'bold 18px sans-serif'; x.fillText('$ ? ? ?', 64, 198); x.fillText('REPORT', 64, 232); }); }

// ---------- build ----------
export function buildCity(G, fx, o = {}) {
  fx.PUFF = puffTex();
  // sky, haze mountains, distant skyline
  fx.sky = makeSkyDome(THREE, { r: 1900, sun: SUNDIR.toArray(), zenith: '#3a5fb0', horizon: '#ffd2a6', warm: '#ff8a4a', cover: 0.42 }); G.add(fx.sky);
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 760, r1: 1500, h: 230, haze: '#f0b893', grass: '#6f7d5a', seed: 7, na: 300, nr: 36, freq: 0.0055 }));
  { const parts = []; for (let i = 0; i < 300; i++) { const a = -Math.PI + i / 300 * Math.PI * 2, r = 430 + H(i, 31) * 120, h = 30 + H(i, 32) ** 2 * 150; const b = new THREE.BoxGeometry(18 + H(i, 33) * 16, h, 18); b.translate(0, h / 2, 0); b.rotateY(-a); b.translate(Math.cos(a) * r, 0, Math.sin(a) * r); parts.push(b); }
    fx.skyline = new THREE.Mesh(mergeGeometries(parts), new THREE.MeshBasicMaterial({ color: '#c99a8c', fog: false })); G.add(fx.skyline); }
  fx.glare = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,240,210,1)'], [0.15, 'rgba(255,200,140,0.6)'], [1, 'rgba(255,140,80,0)']]), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }));
  fx.glare.scale.setScalar(420); fx.glare.position.copy(SUNDIR).multiplyScalar(1500); G.add(fx.glare);

  // lights
  const sun = new THREE.DirectionalLight('#ffc89a', 2.5); sun.position.copy(SUNDIR).multiplyScalar(160); G.add(sun); G.add(sun.target); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.06; sun.shadow.radius = 3; Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 70, bottom: -70, near: 10, far: 420 }); fx.sun = sun;
  fx.hemi = new THREE.HemisphereLight('#bcc8f0', '#6a5048', 1.3); G.add(fx.hemi);
  fx.fill = new THREE.DirectionalLight('#8fb0ff', 0.75); fx.fill.position.set(60, 40, 80); G.add(fx.fill);

  // ground: road, sidewalks + curbs, alley, plaza
  const road = new THREE.Mesh(new THREE.PlaneGeometry(10, 600).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: roadTex() })); road.position.set(0, 0, -200 + 64 - 64); road.receiveShadow = true; G.add(road); road.position.z = 64 - 300;
  const pave = paveTex(); for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.BoxGeometry(3.2, SW, 600), toon(THREE, '#ffffff', { map: pave })); sw.position.set(s * 6.6, SW / 2, 64 - 300); sw.receiveShadow = true; G.add(sw);
    const curb = new THREE.Mesh(new THREE.BoxGeometry(0.22, SW + 0.02, 600), toon(THREE, '#d8d4cc')); curb.position.set(s * 5.05, SW / 2, 64 - 300); G.add(curb); }
  const base = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600).rotateX(-Math.PI / 2), toon(THREE, '#8c8a86')); base.position.y = -0.02; base.receiveShadow = true; G.add(base);
  { const pl = canvasTex(1024, 1024, (x, w) => { x.fillStyle = '#d2ccc2'; x.fillRect(0, 0, w, w); for (let r = 0; r < 16; r++) for (let q = 0; q < 16; q++) { const v = H(q, r + 40) * 22; x.fillStyle = `rgb(${200 + v},${194 + v},${184 + v})`; x.fillRect(q * 64 + 2, r * 64 + 2, 60, 60); } });
    const plaza = new THREE.Mesh(new THREE.PlaneGeometry(120, 80).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: pl })); plaza.position.set(0, 0.02, 104); plaza.receiveShadow = true; G.add(plaza); }

  // buildings
  const kinds = [0, 1, 2].map((k) => [0, 1, 2, 3].map((s) => facadeTex(k, s * 13 + k))); const shop = [0, 1, 2, 3].map((s) => facadeTex(3, s * 7 + 3));
  const tints = ['#ffffff', '#f6eadc', '#efe2d2', '#e2e8f0', '#f4dcd0', '#e6efe6', '#dcd6ea', '#fff1d8'];
  const groups = new Map(); const add = (key, mat, geo) => { if (!groups.has(key)) groups.set(key, { mat, geos: [] }); groups.get(key).geos.push(geo); };
  const trimG = [], roofG = [], gearG = [], darkG = [], tankG = [], fireG = [];
  const gravel = gravelTex();
  const building = (x0, x1, z0, z1, h, k, v, side) => { // side: +1 east block (street face at x0), -1 west block (street face at x1)
    (fx.blds ??= []).push({ x0, x1, z0, z1, h, side }); // footprints for overlays (window lights, etc.)
    const w = x1 - x0, d = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, P0 = 4.6; const tint = tints[Math.floor(H(v, k + 3) * tints.length)];
    const shaft = boxGeo(w, h - P0, d, 8, 8); shaft.translate(cx, P0, cz); add('f' + k + v + tint, null, shaft); groups.get('f' + k + v + tint).mat ??= toon(THREE, tint, { map: kinds[k][v], emissive: '#ffffff', emissiveMap: kinds[k][v].userData.glow, emissiveIntensity: 0 });
    const pod = boxGeo(w + 0.2, P0, d + 0.2, 8, P0); pod.translate(cx, 0, cz); add('s' + (v % 4), toon(THREE, '#ffffff', { map: shop[v % 4], emissive: '#ffffff', emissiveMap: shop[v % 4].userData.glow, emissiveIntensity: 0 }), pod);
    trimG.push(bx(w + 0.5, 0.35, d + 0.5, cx, P0 - 0.05, cz)); for (let y = P0 + 8; y < h - 1; y += 8) trimG.push(bx(w + 0.22, 0.22, d + 0.22, cx, y, cz));
    trimG.push(bx(w + 0.6, 0.55, d + 0.6, cx, h - 0.2, cz)); for (const [ox, oz, sx, sz] of [[0, d / 2, w, 0.3], [0, -d / 2, w, 0.3], [w / 2, 0, 0.3, d], [-w / 2, 0, 0.3, d]]) trimG.push(bx(sx + 0.3, 0.9, sz + 0.3, cx + ox, h, cz + oz));
    const rf = new THREE.BoxGeometry(w - 0.3, 0.06, d - 0.3); rf.translate(cx, h + 0.03, cz); roofG.push(rf);
    const n = 2 + Math.floor(H(v + x0, z0) * 4); for (let i = 0; i < n; i++) { const ax = cx + (H(i, z0) - 0.5) * w * 0.6, az = cz + (H(z0, i) - 0.5) * d * 0.6; gearG.push(bx(1.6, 1.1, 1.3, ax, h, az)); darkG.push(bx(1.0, 0.08, 1.0, ax, h + 1.1, az)); }
    if (H(x0, z0 + 2) > 0.5) { tankG.push(new THREE.CylinderGeometry(1.3, 1.3, 2.4, 16).translate(cx + w * 0.22, h + 3.2, cz - d * 0.2), new THREE.ConeGeometry(1.45, 1.0, 16).translate(cx + w * 0.22, h + 4.9, cz - d * 0.2));
      for (const s of [-1, 1]) for (const s2 of [-1, 1]) darkG.push(new THREE.CylinderGeometry(0.08, 0.08, 2, 6).translate(cx + w * 0.22 + s * 0.9, h + 1, cz - d * 0.2 + s2 * 0.9)); }
    if (H(z0, x0 + 5) > 0.55) darkG.push(new THREE.CylinderGeometry(0.06, 0.12, 6, 6).translate(cx - w * 0.25, h + 3, cz + d * 0.25));
    if (k === 0 && h > 14 && d > 8) { const fx0 = side > 0 ? x0 - 0.9 : x1 + 0.9; for (let y = P0 + 4; y < h - 2; y += 4) { fireG.push(bx(0.9, 0.1, 4.4, fx0, y, cz), bx(0.06, 1.0, 4.4, fx0 - side * 0.42, y, cz)); const st = new THREE.BoxGeometry(0.8, 0.08, 5.1); st.rotateX(Math.atan2(4, 4.4) * (y / 4 % 2 ? 1 : -1)); st.translate(fx0, y + 2, cz); fireG.push(st); } }
  };
  let v = 0;
  for (const side of [-1, 1]) { let z = -170; while (z < 64) { const d = 9 + H(z, side) * 9; let z1 = Math.min(64, z + d);
    if (side > 0 && z < 26 && z1 > -26) { // hero rooftops A / B + alley
      if (z < -26) { z1 = -26; } else { z = 26; continue; } }
    const h = 12 + Math.pow(H(z * 3, side + 7), 1.6) * 40 + (Math.abs(z) < 60 ? 0 : 8); const depth = 14 + H(z, side + 2) * 6;
    const x0 = side > 0 ? 8 : -8 - depth, x1 = side > 0 ? 8 + depth : -8; building(x0, x1, z + 0.15, z1 - 0.15, h, Math.floor(H(z, side + 4) * 3), v++ % 4, side); z = z1; } }
  building(ROOF_A[0], ROOF_A[1], ROOF_A[2], ROOF_A[3], RH, 0, 1, 1); building(ROOF_B[0], ROOF_B[1], ROOF_B[2], ROOF_B[3], RH, 2, 2, 1);
  // second row (behind) so gaps never show sky at street level
  for (const side of [-1, 1]) for (let z = -180; z < 60; z += 14) { const h = 20 + H(z, side + 30) * 50; const x0 = side > 0 ? 30 : -46, x1 = x0 + 16; building(x0, x1, z, z + 13.6, h, Math.floor(H(z, side + 31) * 3), (v++) % 4, side); }
  // plaza ring of towers
  for (let i = 0; i < 16; i++) { const a = Math.PI * (0.06 + i / 15 * 0.88), r = 70; const cx = Math.cos(a) * r, cz = 100 + Math.sin(a) * r * 0.75; if (Math.abs(cx) < 12 && cz < 110) continue; const h = 26 + H(i, 50) * 60; building(cx - 8, cx + 8, cz - 8, cz + 8, h, i % 3, i % 4, 1); }
  fx.facadeMats = [...groups.values()].map((q) => q.mat); // set emissiveIntensity > 0 for lit windows at night
  for (const { mat, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), mat); m.castShadow = m.receiveShadow = true; outline(THREE, m, 0.08); G.add(m); }
  const addM = (gs, mat, o = 0) => { const m = new THREE.Mesh(mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g))), mat); m.castShadow = m.receiveShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };
  addM(trimG, toon(THREE, '#efe8dc'), 0.04); addM(roofG, toon(THREE, '#ffffff', { map: gravel })); addM(gearG, toon(THREE, '#c4cad4'), 0.03); addM(darkG, toon(THREE, '#3c4048')); addM(tankG, toon(THREE, '#8a5a3a'), 0.03); addM(fireG, toon(THREE, '#2a2c30'));
  // rooftop A/B extras: hatch, vents, antenna, ledge lights
  for (const R of [ROOF_A, ROOF_B]) { const cx = (R[0] + R[1]) / 2, cz = (R[2] + R[3]) / 2; const hatch = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.6, 2.2), toon(THREE, '#9aa2ae')); hatch.position.set(cx + 3, RH + 0.8, cz); outline(THREE, hatch, 0.03); G.add(hatch);
    for (let i = 0; i < 3; i++) { const vt = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 1.2, 12), toon(THREE, '#b8bec8')); vt.position.set(cx + 4.5, RH + 0.6, cz - 3 + i * 2.2); outline(THREE, vt, 0.02); G.add(vt); } }

  // street furniture
  fx.lampHeads = []; fx.glows = []; fx.pools = []; const lampM = toon(THREE, '#2e3238'); const GL = glowTex([[0, 'rgba(255,236,190,1)'], [0.25, 'rgba(255,200,120,0.5)'], [1, 'rgba(255,170,90,0)']]);
  const poolT = glowTex([[0, 'rgba(255,210,150,0.55)'], [1, 'rgba(255,190,120,0)']]); fx.lampMat = new THREE.MeshBasicMaterial({ color: '#fff1c8' });
  fx.camSpots = [];
  for (let z = -150; z < 64; z += 16) for (const s of [-1, 1]) { const x = s * 5.6, zz = z + (s > 0 ? 8 : 0); const g = new THREE.Group(); g.position.set(x, SW, zz); G.add(g); (fx.lampPoles ??= []).push(g);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 8, 10), lampM); pole.position.y = 4; pole.castShadow = true; outline(THREE, pole, 0.02); g.add(pole);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.8, 8), lampM); arm.rotation.z = Math.PI / 2; arm.position.set(-s * 0.9, 7.9, 0); g.add(arm);
    const head = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.45, 0.32, 14), lampM); head.position.set(-s * 1.7, 7.75, 0); outline(THREE, head, 0.02); g.add(head);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.24, 12, 8), fx.lampMat); bulb.position.set(-s * 1.7, 7.55, 0); g.add(bulb);
    const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: GL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); gl.scale.setScalar(3.2); gl.position.copy(bulb.position); g.add(gl); fx.glows.push(gl);
    const pool = new THREE.Mesh(new THREE.PlaneGeometry(7, 7).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: poolT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); pool.position.set(-s * 1.7, 0.03 - SW * (1), 0); g.add(pool); fx.pools.push(pool);
    if (((z / 16) | 0) % 2 === 0) fx.camSpots.push({ p: new THREE.Vector3(x, SW + 6.4, zz), mount: 'pole', s }); }
  // CCTV on building walls
  for (let z = -120; z < 60; z += 21) for (const s of [-1, 1]) if (!(s > 0 && Math.abs(z) < 4)) fx.camSpots.push({ p: new THREE.Vector3(s * 7.9, 7.2, z + 4), mount: 'wall', s });
  fx.cams = o.cctv === false ? [] : fx.camSpots.map((c) => makeCCTV(G, c));
  // traffic lights at crosswalks
  fx.tl = []; for (const z of [-56, 40]) for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 5.4, SW, z); G.add(g); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 4.4, 8), lampM); pole.position.y = 2.2; g.add(pole);
    const box = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.4, 0.45), toon(THREE, '#2a2d33')); box.position.y = 4.8; outline(THREE, box, 0.02); g.add(box); const lamps = ['#ff3b30', '#ffcc00', '#34c759'].map((c, i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.15, 16), new THREE.MeshBasicMaterial({ color: c })); m.position.set(0, 5.25 - i * 0.44, -s * 0.0 + 0.24); g.add(m); return m; }); fx.tl.push(lamps); }
  // crosswalk paint
  for (const z of [-56, 40]) for (let i = 0; i < 8; i++) { const st = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 3).rotateX(-Math.PI / 2), toon(THREE, '#f2f2f2')); st.position.set(-4.2 + i * 1.2, 0.012, z); G.add(st); }
  // parked cars along the curbs (toon)
  fx.cars = []; for (let i = 0; i < 22; i++) { const s = i % 2 ? 1 : -1; const z = -140 + i * 9.5 + H(i, 3) * 3; if (Math.abs(z - 40) < 4 || Math.abs(z + 56) < 4) continue; const c = makeCar(['#d83a3a', '#f2f2f2', '#2b4c7e', '#f2b134', '#2a9d8f', '#3a3a40', '#8fb8de'][i % 7]); c.position.set(s * 4.0, 0, z); c.rotation.y = s > 0 ? Math.PI : 0; G.add(c); fx.cars.push(c); }
  // street trees in pits along sidewalks
  { const items = []; for (let z = -150; z < 60; z += 12) for (const s of [-1, 1]) items.push({ x: s * 7.4, z: z + 4 + (s > 0 ? 6 : 0), y: SW, s: 1.6 + H(z, s) * 0.4, kind: 'oak' }); G.add(forest(THREE, items)); }

  // rocket pad (optional) + street props
  if (o.pad !== false) buildPad(G, fx); fx.propsReady = buildProps(G, fx, o);
  return fx;
}

function makeCCTV(G, c) {
  const g = new THREE.Group(); g.position.copy(c.p); G.add(g); const body = toon(THREE, '#eef0f3'), dark = toon(THREE, '#2a2d33');
  const br = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 0.7), dark); br.position.set(c.mount === 'wall' ? 0 : 0, 0.0, 0); // bracket
  if (c.mount === 'wall') { br.rotation.y = Math.PI / 2; br.position.x = -c.s * 0.35; } else { br.position.x = -c.s * 0.35; br.rotation.y = Math.PI / 2; }
  g.add(br); const yaw = new THREE.Group(); yaw.position.x = -c.s * 0.75; g.add(yaw); const pitch = new THREE.Group(); yaw.add(pitch);
  const hous = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.38, 1.1), body); hous.position.z = 0.25; outline(THREE, hous, 0.025); pitch.add(hous);
  const hood = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.06, 1.25), body); hood.position.set(0, 0.22, 0.3); pitch.add(hood);
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.08, 18), new THREE.MeshBasicMaterial({ color: '#0a0c14' })); lens.rotation.x = Math.PI / 2; lens.position.z = 0.82; pitch.add(lens);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.1, 18), new THREE.MeshBasicMaterial({ color: '#3a5a9a' })); glass.position.z = 0.865; pitch.add(glass);
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), new THREE.MeshBasicMaterial({ color: '#ff2030' })); led.position.set(0.14, -0.1, 0.81); pitch.add(led);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,60,60,1)'], [1, 'rgba(255,0,0,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); glow.scale.setScalar(0.5); glow.position.copy(led.position); pitch.add(glow);
  return { g, yaw, pitch, led, glow, base: c.s > 0 ? -Math.PI / 2 : Math.PI / 2, ph: H(c.p.z, c.s) * 6 };
}

export function makeCar(col) {
  const g = new THREE.Group(); const paint = toon(THREE, col), glass = toon(THREE, '#9cc6e8'), tire = toon(THREE, '#1c1c20'), chrome = toon(THREE, '#dfe3e8');
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.8, 4.4), paint); body.position.y = 0.75; body.castShadow = true; outline(THREE, body, 0.03); g.add(body);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.7, 2.3), paint); cab.position.set(0, 1.5, -0.2); cab.castShadow = true; outline(THREE, cab, 0.03); g.add(cab);
  for (const [sx, sz, w, d] of [[0.86, -0.2, 0.02, 1.9], [-0.86, -0.2, 0.02, 1.9], [0, 0.96, 1.5, 0.02], [0, -1.36, 1.5, 0.02]]) { const w2 = new THREE.Mesh(new THREE.BoxGeometry(w || 0.02, 0.5, d || 0.02), glass); w2.position.set(sx, 1.52, sz); g.add(w2); }
  for (const sx of [-0.8, 0.8]) for (const sz of [-1.4, 1.4]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.32, 18).rotateZ(Math.PI / 2), tire); t.position.set(sx, 0.42, sz); outline(THREE, t, 0.02); g.add(t); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.34, 12).rotateZ(Math.PI / 2), chrome); hub.position.copy(t.position); g.add(hub); }
  for (const sx of [-0.6, 0.6]) { const hl = new THREE.Mesh(new THREE.CircleGeometry(0.16, 12), new THREE.MeshBasicMaterial({ color: '#fff6d8' })); hl.position.set(sx, 0.85, 2.21); g.add(hl); const tl = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.14), new THREE.MeshBasicMaterial({ color: '#ff3030' })); tl.position.set(sx, 0.9, -2.21); tl.rotation.y = Math.PI; g.add(tl); }
  const bump = new THREE.Mesh(new THREE.BoxGeometry(1.95, 0.22, 0.2), chrome); bump.position.set(0, 0.45, 2.25); g.add(bump); const b2 = bump.clone(); b2.position.z = -2.25; g.add(b2);
  return g;
}

// ---------- rocket + gantry on the plaza ----------
function buildPad(G, fx) {
  const g = new THREE.Group(); g.position.set(PAD[0], 0, PAD[1]); G.add(g); fx.pad = g;
  const pad = new THREE.Mesh(new THREE.CylinderGeometry(15, 16, 1.2, 64), toon(THREE, '#9a9ea6')); pad.position.y = 0.6; pad.receiveShadow = true; outline(THREE, pad, 0.05); g.add(pad);
  const stripe = canvasTex(1024, 64, (x, w, h) => { for (let i = 0; i < 32; i++) { x.fillStyle = i % 2 ? '#1c1c1c' : '#f2c21a'; x.beginPath(); x.moveTo(i * 32, h); x.lineTo(i * 32 + 32, 0); x.lineTo(i * 32 + 64, 0); x.lineTo(i * 32 + 32, h); x.fill(); } });
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(15.05, 15.05, 0.5, 64, 1, true), new THREE.MeshToonMaterial({ map: stripe })); ring.position.y = 1.0; g.add(ring);
  const flame = new THREE.Mesh(new THREE.CylinderGeometry(3.4, 3.4, 0.1, 32), toon(THREE, '#2a2a2e')); flame.position.y = 1.22; g.add(flame);
  // rocket: booster, interstage, capsule with window, fins, nozzle
  const R = new THREE.Group(); R.position.y = 1.25; g.add(R); fx.rocket = R; const white = toon(THREE, '#f6f6f2'), red = toon(THREE, '#e63340'), dark = toon(THREE, '#2a2d34'), metal = toon(THREE, '#a8aeb8');
  const prof = [[0, 0], [2.3, 0], [2.4, 0.6], [2.4, 13], [2.2, 14.2], [2.2, 15.4], [1.95, 17.2], [1.25, 19.6], [0.5, 21.2], [0, 21.8]].map(([r, y]) => new THREE.Vector2(r, y));
  const body = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), white); body.castShadow = true; outline(THREE, body, 0.06); R.add(body);
  for (const y of [3.2, 9.6]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(2.43, 2.43, 0.9, 48), dark); b.position.y = y; R.add(b); }
  const band = new THREE.Mesh(new THREE.CylinderGeometry(2.25, 2.25, 1.2, 48), red); band.position.y = 14.8; R.add(band);
  const win = new THREE.Mesh(new THREE.SphereGeometry(0.95, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#7fd2ff' })); win.position.set(0, 17.4, 1.82); win.scale.set(1, 1, 0.35); R.add(win); fx.rocketWin = win;
  const winR = new THREE.Mesh(new THREE.TorusGeometry(0.98, 0.14, 10, 32), metal); winR.position.set(0, 17.4, 1.86); R.add(winR);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.2, 24), red); tip.position.y = 21.8; R.add(tip);
  for (let i = 0; i < 4; i++) { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(2.4, -1.2); sh.lineTo(2.4, -3.4); sh.lineTo(0, -1.6); sh.lineTo(0, 0); const fin = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.28, bevelEnabled: false }), red); fin.position.y = 5.4; fin.rotation.y = i * Math.PI / 2 + Math.PI / 4; fin.children; const piv = new THREE.Group(); piv.rotation.y = i * Math.PI / 2 + Math.PI / 4; fin.rotation.y = 0; fin.position.set(2.2, 5.4, -0.14); outline(THREE, fin, 0.04); piv.add(fin); R.add(piv); }
  const noz = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.8, 1.6, 32, 1, true), dark); noz.position.y = -0.4; R.add(noz);
  // crew hatch (opens) on the booster side facing the street (-z)
  const hp = new THREE.Group(); hp.position.set(0, 3.6, -2.4); R.add(hp); fx.hatch = hp; const door = new THREE.Mesh(new THREE.BoxGeometry(1.5, 2.3, 0.18), toon(THREE, '#d9dde3')); door.position.set(0.75, 0, 0); outline(THREE, door, 0.03); hp.add(door); hp.rotation.y = -1.6;
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 2.3), new THREE.MeshBasicMaterial({ color: '#1a1c22' })); hole.position.set(0, 3.6, -2.42); hole.rotation.y = Math.PI; R.add(hole);
  // ramp up to the hatch
  const ramp = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.25, 7.5), metal); ramp.position.set(0, 2.15, -6.0); ramp.rotation.x = -0.32; outline(THREE, ramp, 0.03); g.add(ramp); fx.ramp = ramp;
  for (const s of [-1, 1]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 7.5), red); rail.position.set(s * 0.9, 3.1, -6.0); rail.rotation.x = -0.32; g.add(rail); }
  // gantry lattice tower
  const gt = new THREE.Group(); gt.position.set(7.5, 1.2, 0); g.add(gt); fx.gantry = gt; const gm = toon(THREE, '#d0452f'); const lat = [];
  for (let y = 0; y < 26; y += 2.6) { for (const [x, z] of [[-1.4, -1.4], [1.4, -1.4], [1.4, 1.4], [-1.4, 1.4]]) lat.push(bx(0.22, 2.6, 0.22, x, y, z)); for (const [x, z, w, d] of [[0, -1.4, 3, 0.16], [0, 1.4, 3, 0.16], [-1.4, 0, 0.16, 3], [1.4, 0, 0.16, 3]]) lat.push(bx(w, 0.16, d, x, y, z));
    for (const s of [-1, 1]) { const dg = new THREE.BoxGeometry(0.12, 3.7, 0.12); dg.rotateX(s * 0.78); dg.translate(-1.4 * s, y + 1.3, 0); lat.push(dg); } }
  const lm = new THREE.Mesh(mergeGeometries(lat.map((q) => q.toNonIndexed())), gm); lm.castShadow = true; outline(THREE, lm, 0.03); gt.add(lm);
  const armG = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.4, 1.4), gm); armG.position.set(-3.6, 17.6, 0); gt.add(armG); fx.gArm = armG;
  // smoke + flame for liftoff
  fx.smoke = []; for (let i = 0; i < 70; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: fx.PUFF, color: ['#f4efe6', '#e6ded2', '#fffaf0'][i % 3], transparent: true, depthWrite: false })); s.userData = { a: H(i, 70) * 6.283, r: H(i, 71), d: 0.4 + H(i, 72) * 0.6, s: 3 + H(i, 73) * 5, h: H(i, 74), rot: H(i, 75) * 6 }; g.add(s); fx.smoke.push(s); }
  const FL = glowTex([[0, 'rgba(255,255,230,1)'], [0.3, 'rgba(255,200,90,0.9)'], [0.7, 'rgba(255,110,40,0.5)'], [1, 'rgba(255,60,20,0)']]);
  fx.flame = []; for (let i = 0; i < 8; i++) { const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: FL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); R.add(f); fx.flame.push(f); }
  fx.flameL = new THREE.PointLight('#ff9a40', 0, 80, 1.4); fx.flameL.position.y = -2; R.add(fx.flameL);
}

function buildProps(G, fx, o) {
  // props: barriers ring the plaza, hydrants/bins/benches on the sidewalks
  return (async () => {
    const put = async (name, size, spots, single = false) => { for (const [x, y, z, r] of spots) { const m = await loadModel(THREE, name, { size: single ? size * 2.1 : size }); if (single) keepOne(m); m.position.set(x, y, z); m.rotation.y = r; G.add(m); } };
    if (o.pad !== false) await put('concrete_road_barrier', 2.6, [[-9, 0, 72, 0.1], [-5, 0, 70.5, 0], [5, 0, 70.5, 0], [9, 0, 72, -0.1], [-12, 0, 76, 0.5], [12, 0, 76, -0.5]]);
    const hy = []; for (let z = -120; z < 60; z += 30) hy.push([5.6, SW, z + 3, -Math.PI / 2], [-5.6, SW, z + 18, Math.PI / 2]); await put('fire_hydrant', 1.2, hy, true);
    const bin = []; for (let z = -110; z < 60; z += 24) bin.push([7.2, SW, z + 9, 0], [-7.2, SW, z + 1, 0]); await put('metal_trash_can', 1.25, bin, true);
    const be = []; for (let z = -100; z < 60; z += 40) be.push([7.3, SW, z + 13, -Math.PI / 2], [-7.3, SW, z + 25, Math.PI / 2]); await put('modular_street_seating', 3.6, be);
  })();
}

// some Poly Haven files hold two variants side by side: keep the left one and centre it
function keepOne(m) { m.updateMatrixWorld(true); const ms = []; m.traverse((o) => { if (o.isMesh && !o.parent.isMesh) ms.push(o); }); const bb = new THREE.Box3(), c = new THREE.Vector3();
  const cs = ms.map((o) => bb.setFromObject(o).getCenter(c).x); const mid = (Math.min(...cs) + Math.max(...cs)) / 2; let keep = new THREE.Box3();
  ms.forEach((o, i) => { if (cs[i] > mid) o.visible = false; else keep.union(bb.setFromObject(o)); });
  const kc = keep.getCenter(new THREE.Vector3()); const inner = m.children[0]; if (inner) { inner.position.x -= kc.x - m.position.x; inner.position.z -= kc.z - m.position.z; } }
