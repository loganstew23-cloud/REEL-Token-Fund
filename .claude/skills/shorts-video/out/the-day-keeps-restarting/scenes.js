// PREVIEW (look test): clock tower over the city, pigeon on the minute hand, hero at the café with his sandwich.
import * as THREE from 'three';
import { makeStickMan, POSE } from '/engine/kit/stickman.js';
import { toon, outline } from '/engine/kit/toon.js';
import { makeSkyDome, makeRidges } from '/engine/kit/nature.js';
import { makeClockTower } from '/engine/kit/clock.js';
import { makePigeon } from '/engine/kit/pigeon.js';
import { loadModel } from '/engine/kit/models.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const duration = 9;
export const vo = [];
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const P = (x, y, z, lx, ly, lz) => ({ pos: [x, y, z], look: [lx, ly, lz] });
const TW = V3(-14, 0, -44);
export const shots = [
  { start: 0, end: 3, move: 'drone', fov: 48, from: P(-2, 48, -14, -14, 50, -38), via: [P(-8, 50, -16, -14, 50.5, -38)], to: P(-15, 51, -17, -14, 50.5, -38) },
  { start: 3, end: 6, move: 'drone', fov: 44, from: P(-9.0, 53.4, -33.2, -12.6, 52.0, -38), via: [P(-9.9, 53.1, -32.8, -12.7, 51.9, -38)], to: P(-10.8, 52.9, -32.6, -12.8, 51.8, -38) },
  { start: 6, end: 9, move: 'drone', fov: 44, from: P(3.2, 1.1, -0.9, 0.2, 1.4, -5.6), via: [P(2.4, 1.05, -1.2, 0.15, 1.45, -5.8)], to: P(1.7, 1.0, -1.6, 0.1, 1.5, -6.0) },
];
let ctx, hero, pig, tower, sand;
function canvasTex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 8; return t; }
function facadeTex(kind) { return canvasTex(512, 512, (x) => { x.fillStyle = '#fff'; x.fillRect(0, 0, 512, 512);
  for (let r = 0; r < 8; r++) { x.fillStyle = '#e4e0d8'; x.fillRect(0, r * 64 + 52, 512, 6); for (let q = 0; q < (kind ? 6 : 8); q++) { const w = kind ? 30 : 40, gx = q * (kind ? 85 : 64) + 12, gy = r * 64 + 10; x.fillStyle = '#9a968e'; x.fillRect(gx - 3, gy - 3, w + 6, 46);
    const lit = H(r + kind, q * 7) > 0.78; const g = x.createLinearGradient(gx, gy, gx + w, gy + 40); g.addColorStop(0, lit ? '#fff0b8' : '#cfe6ff'); g.addColorStop(1, lit ? '#f0a848' : '#3d5f94'); x.fillStyle = g; x.fillRect(gx, gy, w, 40); } } }); }
function boxGeo(w, h, d) { const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv; const dims = [[d, h], [d, h], [0, 0], [0, 0], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; const [fw, fh] = dims[f]; if (!fw) uv.setXY(i, 0.004, 0.996); else uv.setXY(i, uv.getX(i) * fw / 4, uv.getY(i) * fh / 4); } g.translate(0, h / 2, 0); return g; }
function bland(r) { const SKIN = toon(THREE, '#f3f1ec'); const body = r.head.children[0].material; r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; }); return r; }

export async function setup(c) {
  ctx = c; const { scene, renderer, camera } = c; renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; camera.far = 2400; camera.updateProjectionMatrix();
  scene.fog = new THREE.Fog('#c9d6e4', 80, 520);
  const d = new THREE.DirectionalLight('#fff0d8', 2.5); d.position.set(30, 60, 30); d.castShadow = true; d.shadow.mapSize.set(4096, 4096); Object.assign(d.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 5, far: 200 }); d.shadow.bias = -0.0005; d.shadow.normalBias = 0.05; scene.add(d); scene.add(d.target); d.target.position.set(-6, 20, -20);
  scene.add(new THREE.HemisphereLight('#d6e6ff', '#7a7468', 1.3));
  const sky = makeSkyDome(THREE, { r: 1200, sun: [0.5, 0.35, -0.8], zenith: '#3f78c8', horizon: '#d2e2f0', warm: '#ffe0b0', cover: 0.45 }); scene.add(sky); sky.update?.(3);
  scene.add(makeRidges(THREE, { cx: 0, cz: -40, r0: 260, r1: 700, h: 120, haze: '#c6d2de', seed: 7, na: 300, nr: 36, freq: 0.006 }));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(800, 800).rotateX(-Math.PI / 2), toon(THREE, '#8d929a')); ground.receiveShadow = true; scene.add(ground);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(200, 8).rotateX(-Math.PI / 2), toon(THREE, '#4c525c')); road.position.y = 0.01; scene.add(road);
  const walk = new THREE.Mesh(new THREE.BoxGeometry(200, 0.16, 3).translate(0, 0.08, -5.5), toon(THREE, '#c9c6bf')); walk.receiveShadow = true; scene.add(walk);
  // city: front row along the street + block fill for aerial shots (gap = side street to the tower)
  const kinds = [facadeTex(0), facadeTex(1)], cols = ['#ffffff', '#f3efe6', '#e9e2d4', '#dfe4ea', '#f2e0d2', '#e6efe8', '#f4d8c4'], groups = new Map();
  const add = (k, col, geo) => { const key = k + col; if (!groups.has(key)) groups.set(key, { k, col, geos: [] }); groups.get(key).geos.push(geo); };
  let x = -90, i = 0; while (x < 90) { const w = 5 + H(i, 1) * 4; if (x + w > -18 && x < -10) { x = -10; continue; } if (x + w > -4 && x < 4) { x = 4; continue; } const hgt = 6 + H(i, 5) ** 1.5 * 10, dd = 7; const geo = boxGeo(w, hgt, dd); geo.translate(x + w / 2, 0, -7 - dd / 2); add(i % 2, cols[i % cols.length], geo); x += w + 0.2; i++; }
  for (let gx = -160; gx <= 160; gx += 22) for (let gz = -170; gz <= 80; gz += 22) { if (gz > -24 && gz < 14 && Math.abs(gx) < 100) continue; if (Math.hypot(gx - TW.x, gz - TW.z) < 18) continue; if (Math.abs(gx - TW.x) < 5 && gz > -44 && gz < -10) continue;
    for (let k = 0; k < 2; k++) { const w = 7 + H(gx + k, gz) * 6, dd = 7 + H(gz, gx + k) * 6, hgt = 8 + H(gx * 3 + k, gz * 7) ** 2 * 34; const geo = boxGeo(w, hgt, dd); geo.translate(gx + (k ? 4 : -4), 0, gz); add(H(gx, gz + k) > 0.5 ? 1 : 0, cols[Math.floor(H(gx + k, gz * 3) * cols.length)], geo); } }
  for (const { k, col, geos } of groups.values()) { const m = new THREE.Mesh(mergeGeometries(geos), toon(THREE, col, { map: kinds[k] })); m.castShadow = m.receiveShadow = true; scene.add(m); }
  // café: storefront + striped awning + table, chairs, sandwich
  { const cafe = new THREE.Mesh(boxGeo(8, 8, 7), toon(THREE, '#f4e3c8', { map: kinds[0] })); cafe.position.set(0, 0, -10.5); cafe.castShadow = true; scene.add(cafe);
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(6.5, 2.4), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 384, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#ffe2a8'); g.addColorStop(1, '#c98a4a'); x.fillStyle = g; x.fillRect(0, 0, w, h); for (let k = 0; k < 5; k++) { x.fillStyle = 'rgba(255,250,220,0.9)'; x.beginPath(); x.arc(110 + k * 200, 60, 26, 0, 7); x.fill(); } x.fillStyle = '#3a2a20'; x.fillRect(0, h - 120, w, 120); x.fillStyle = '#2b2b2b'; x.fillRect(620, 90, 300, 150); x.fillStyle = '#fff'; x.font = '700 34px Georgia'; x.fillText('MENU', 700, 140); x.font = '26px Georgia'; x.fillText('Sandwich ....... 3.07', 640, 190); x.fillStyle = 'rgba(255,255,255,0.25)'; x.beginPath(); x.moveTo(60, h); x.lineTo(260, 0); x.lineTo(340, 0); x.lineTo(140, h); x.fill(); x.strokeStyle = '#1e2a24'; x.lineWidth = 18; x.strokeRect(0, 0, w, h); x.fillStyle = '#1e2a24'; x.fillRect(w / 2 - 9, 0, 18, h); }) })); glass.position.set(0, 1.5, -6.98); scene.add(glass);
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(4, 0.8), toon(THREE, '#ffffff', { map: canvasTex(512, 102, (x, w, h) => { x.fillStyle = '#2b4a3a'; x.fillRect(0, 0, w, h); x.fillStyle = '#ffe9b8'; x.font = '900 70px Georgia'; x.textAlign = 'center'; x.fillText('CAFÉ', w / 2, 76); }) })); sign.position.set(0, 3.6, -6.95); scene.add(sign);
    const aw = new THREE.Mesh(new THREE.BoxGeometry(7, 0.08, 1.6).rotateX(0.35), toon(THREE, '#ffffff', { map: canvasTex(128, 32, (x, w, h) => { x.fillStyle = '#e8433a'; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; for (let k = 0; k < 8; k += 2) x.fillRect(k * 16, 0, 16, h); }, [4, 1]) })); aw.position.set(0, 2.95, -6.3); outline(THREE, aw, 0.03); aw.castShadow = true; scene.add(aw);
    const tbl = new THREE.Group(); tbl.position.set(0.55, 0.16, -5.2); scene.add(tbl); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.04, 32).translate(0, 0.74, 0), toon(THREE, '#f2f2ee')); outline(THREE, top, 0.012); top.castShadow = true; tbl.add(top);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.72, 10).translate(0, 0.36, 0), toon(THREE, '#2a2c30')); tbl.add(leg); const ft = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.03, 20), toon(THREE, '#2a2c30')); tbl.add(ft);
    try { const ch = await loadModel(THREE, 'WoodenChair_01', { size: 0.95 }); ch.position.set(-0.2, 0.16, -5.2); ch.rotation.y = Math.PI / 2; scene.add(ch); } catch (e) { console.warn(e); }
    sand = makeSandwich(); scene.add(sand); }
  tower = makeClockTower(THREE, { w: 10, h: 58 }); tower.g.position.copy(TW); scene.add(tower.g); tower.faces.forEach((f) => f.set(15, 7));
  pig = makePigeon(THREE, { scale: 2.2 }); scene.add(pig.g);
  hero = makeStickMan(THREE, { detail: true, seed: 1 }); const w = new THREE.Group(); w.add(hero.g); scene.add(w); hero.w = w;
  for (let k = 0; k < 4; k++) { const r = bland(makeStickMan(THREE, { scarf: false, detail: true, seed: 5 + k })); const ww = new THREE.Group(); ww.add(r.g); ww.position.set(-6 + k * 3.3, 0.16, -6.4); scene.add(ww); r.ww = ww; (hero.extras ??= []).push(r); }
}
function makeSandwich() { const g = new THREE.Group(); const bread = toon(THREE, '#f1c27a'), crust = toon(THREE, '#b8742e');
  const slice = (y) => { const s = new THREE.Shape(); s.moveTo(-0.09, -0.07); s.lineTo(0.09, -0.07); s.lineTo(0.09, 0.04); s.bezierCurveTo(0.09, 0.1, 0.0, 0.1, 0.0, 0.07); s.bezierCurveTo(0.0, 0.1, -0.09, 0.1, -0.09, 0.04); s.lineTo(-0.09, -0.07);
    const geo = new THREE.ExtrudeGeometry(s, { depth: 0.025, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.006, bevelSegments: 2 }).rotateX(-Math.PI / 2); const m = new THREE.Mesh(geo, [bread, crust]); m.position.y = y; outline(THREE, m, 0.004); m.castShadow = true; g.add(m); };
  slice(0); slice(0.07); const let_ = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.012, 16).scale(1, 1, 0.8), toon(THREE, '#6cc24a')); let_.position.y = 0.035; g.add(let_);
  const ch = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.01, 0.17), toon(THREE, '#ffd23a')); ch.position.y = 0.047; ch.rotation.y = 0.3; g.add(ch); const tom = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.014, 16), toon(THREE, '#e8433a')); tom.position.set(0.03, 0.058, 0.02); g.add(tom); return g; }

export function update(t) {
  const { camera } = ctx; tower.faces.forEach((f) => f.set(15, 6.9 + Math.min(t, 3) * 0.03)); tower.bell.rotation.z = Math.sin(t * 3) * 0.15;
  // pigeon riding the minute hand near its tip
  const f = tower.front; f.g.updateMatrixWorld(true); const a = f.minute.rotation.z; const tip = f.g.localToWorld(V3(-Math.sin(a) * tower.faceR * 0.62, Math.cos(a) * tower.faceR * 0.62, 0.45));
  pig.g.position.copy(tip); pig.g.rotation.set(0, -0.55, a * 0.3); pig.pose(t, { bob: 0.5, look: [Math.sin(t * 1.3) * 0.4, 0], puff: Math.max(0, Math.sin(t * 2)) * 0.6 });
  // hero: on the café chair mid-bite (shots 3) / on the tower ledge looking up (shot 2)
  const atCafe = t >= 6; const pose = atCafe ? { ...POSE.sit, lean: 0.05, lL: [1.5, 1.5], lR: [1.45, 1.5], aL: [0.9, 1.4], aR: [1.5, 2.3], y: 0.52, face: 'grin', look: [0.1, 0.1], yaw: Math.PI / 2 - 0.6, wind: [-0.4, -1, 0.3], flutter: 0.3, sag: 0.5 }
    : { ...POSE.stand, y: 0.9, face: 'o', look: [0.3, 0.9], yaw: Math.PI / 2 - 0.5, aL: [0.3, 0.3], aR: [-0.2, 0.2], wind: [-1, 0.2, 0.3], flutter: 0.6 };
  hero.w.position.copy(atCafe ? V3(-0.12, 0.16, -5.2) : V3(TW.x - 0.6, tower.ledgeY, TW.z + tower.ledgeZ + 0.1)); hero.pose(pose, t); hero.w.updateMatrixWorld(true);
  const h = hero.hands?.R ?? [0, 1, 0]; const hw = hero.g.localToWorld(V3(h[0], h[1], h[2])); sand.position.copy(atCafe ? hw.add(V3(0.04, -0.03, 0)) : V3(0.6, 0.94, -5.2)); sand.rotation.set(0, 0, atCafe ? 0.9 : 0);
  hero.extras.forEach((r, k) => { const c = Math.sin(t * 6 + k); r.ww.position.x = -7 + k * 3.3 + t * 0.9 * (k % 2 ? 1 : -1); r.pose({ ...POSE.stand, y: 0.9, lean: 0.08, lL: [0.5 * c, 0.3 + 0.5 * Math.max(0, c)], lR: [-0.5 * c, 0.3 + 0.5 * Math.max(0, -c)], aL: [-0.4 * c, 0.3], aR: [0.4 * c, 0.3], face: 'smile', yaw: Math.PI / 2 * (k % 2 ? 0.2 : -1.8) }, t); r.ww.rotation.y = k % 2 ? 0 : Math.PI; });
}
