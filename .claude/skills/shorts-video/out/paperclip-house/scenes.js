// The Paperclip That Became a House — DEFAULT look: flat 2D cartoon characters (canvas-drawn, thick black ink, flat colour,
// round white heads, dot eyes) standing in a glossy stylised 3D set with soft daylight, warm saturated colour and shallow DOF.
// No captions, ever. Shot 1 only for now (first-frame review).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { HorizontalBlurShader } from 'three/addons/shaders/HorizontalBlurShader.js';
import { VerticalBlurShader } from 'three/addons/shaders/VerticalBlurShader.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { drawHero } from '/project/chars.js';
const gl = new GLTFLoader();
// Poly Haven CC0 model (real-world metres). opts: h (fit height) | w (fit width), pos, ry, tint
async function ph(scene, id, { h, w, pos = [0, 0, 0], ry = 0, rx = 0, s } = {}) {
  const g = (await gl.loadAsync(`/project/models/${id}/${id}_1k.gltf`)).scene;
  g.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (o.material.map) o.material.map.anisotropy = 8; } });
  const b = new THREE.Box3().setFromObject(g), sz = b.getSize(new THREE.Vector3());
  const k = s ?? (h ? h / sz.y : w ? w / sz.x : 1); g.scale.setScalar(k);
  const wrap = new THREE.Group(); g.position.set(-(b.min.x + sz.x / 2) * k, -b.min.y * k, -(b.min.z + sz.z / 2) * k); wrap.add(g);
  wrap.position.set(...pos); wrap.rotation.set(rx, ry, 0); scene.add(wrap); return wrap;
}
const TL = new THREE.TextureLoader();
function pbr(id, rep = [1, 1], o = {}) { const ld = (m, srgb) => { const t = TL.load(`/project/tex/${id}_${m}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  return new THREE.MeshStandardMaterial({ map: ld('Diffuse', true), normalMap: ld('nor_gl'), roughnessMap: ld('Rough'), ...o }); }

export const duration = 5.13;
export const fps = 30;
export const vo = [];          // no captions
export const pace = false;
const CAM = { pos: [0.08, 1.36, 2.5], look: [0.06, 1.2, 0] };
export const shots = [{ start: 0, end: duration, move: 'push', fov: 36, from: CAM, to: { pos: [0.07, 1.35, 2.32], look: [0.06, 1.2, 0] } }];

let composer, camBG, camFG, heroTex, heroCtx, clip;
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0, ...o });
const box = (w, h, d, m, r = 0.01) => { const g = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.1, h / 2.1, d / 2.1)), m); g.castShadow = g.receiveShadow = true; return g; };
const at = (o, x, y, z, ry = 0) => { o.position.set(x, y, z); o.rotation.y = ry; return o; };
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ---------- textures ----------
const woodTex = (base, dark, n = 40) => canvasTex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) { g.strokeStyle = dark; g.globalAlpha = 0.08 + rnd() * 0.12; g.lineWidth = 1 + rnd() * 3; g.beginPath(); const y = rnd() * h;
    g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * 0.02 + i) * 4); g.stroke(); } g.globalAlpha = 1; });
const floorTex = () => { const t = canvasTex(512, 512, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ['#b97a46', '#c4864f', '#ad6f3e', '#bf8049'][i % 4]; g.fillRect(0, i * 64, w, 64);
  g.fillStyle = 'rgba(60,30,10,.35)'; g.fillRect(0, i * 64, w, 2); g.fillRect(((i * 197) % 400) + 40, i * 64, 2, 64); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t; };
const wallTex = () => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#f2cfae'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '255,240,220' : '150,90,50'},0.05)`; g.fillRect(rnd() * w, rnd() * h, 3, 3); } });
// laptop screen: a listing page drawn as pictures only (photo of the red paperclip + arrow + little house), no words
const screenTex = () => canvasTex(512, 320, (g, w, h) => {
  g.fillStyle = '#f4f7fb'; g.fillRect(0, 0, w, h); g.fillStyle = '#3d7be0'; g.fillRect(0, 0, w, 34);
  for (const x of [14, 34, 54]) { g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x, 17, 6, 0, 7); g.fill(); }
  g.fillStyle = '#ffe9d6'; g.fillRect(30, 60, 190, 190); g.strokeStyle = '#d0d6e2'; g.lineWidth = 4; g.strokeRect(30, 60, 190, 190);
  g.strokeStyle = '#e12b2b'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath();            // paperclip photo
  g.moveTo(150, 90); g.lineTo(150, 210); g.arc(125, 210, 25, 0, Math.PI); g.lineTo(100, 110); g.arc(122, 110, 22, Math.PI, 0); g.lineTo(144, 190); g.stroke();
  g.fillStyle = '#ffcf3a'; g.beginPath(); g.moveTo(250, 140); g.lineTo(300, 140); g.lineTo(300, 120); g.lineTo(340, 155); g.lineTo(300, 190); g.lineTo(300, 170); g.lineTo(250, 170); g.fill();
  g.fillStyle = '#ffe9d6'; g.fillRect(355, 60, 130, 190); g.fillStyle = '#4fae5a'; g.fillRect(370, 175, 100, 60);   // house picture
  g.fillStyle = '#c0392b'; g.beginPath(); g.moveTo(362, 180); g.lineTo(420, 118); g.lineTo(478, 180); g.fill();
  g.fillStyle = '#fffbe8'; g.fillRect(385, 180, 70, 55); g.fillStyle = '#7a4a24'; g.fillRect(410, 200, 20, 35);
  g.fillStyle = '#3d7be0'; g.fillRect(30, 270, 455, 30); });
// hand-drawn house sketch on lined notebook paper (pencil look)
const sketchTex = () => canvasTex(420, 560, (g, w, h) => {
  g.fillStyle = '#fffdf3'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a9c8ec'; g.lineWidth = 2;
  for (let y = 60; y < h; y += 34) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  g.strokeStyle = '#f2a0a0'; g.beginPath(); g.moveTo(52, 0); g.lineTo(52, h); g.stroke();
  const wob = (pts) => { g.beginPath(); pts.forEach(([x, y], i) => { const jx = x + (rnd() - 0.5) * 3, jy = y + (rnd() - 0.5) * 3; i ? g.lineTo(jx, jy) : g.moveTo(jx, jy); }); g.stroke(); };
  g.strokeStyle = '#3b3b48'; g.lineWidth = 6; g.lineCap = g.lineJoin = 'round';
  for (let k = 0; k < 2; k++) { wob([[100, 280], [100, 470], [340, 470], [340, 280]]); wob([[80, 290], [220, 160], [360, 290]]);
    wob([[195, 470], [195, 380], [250, 380], [250, 470]]); wob([[125, 320], [175, 320], [175, 360], [125, 360], [125, 320]]); wob([[270, 320], [320, 320], [320, 360], [270, 360], [270, 320]]);
    wob([[290, 215], [290, 165], [315, 165], [315, 240]]); }
  g.lineWidth = 3; for (let i = 0; i < 4; i++) wob([[300 + i * 6, 150 - i * 18], [310 + i * 8, 138 - i * 18]]);   // chimney smoke
  g.strokeStyle = '#e94b3c'; g.lineWidth = 7; wob([[60, 120], [70, 100], [92, 92], [118, 104], [126, 130], [108, 150]]);   // red circle doodle
});
const posterTex = (bg, draw) => canvasTex(256, 340, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); draw(g, w, h); });

// ---------- red paperclip: classic two-loop wire, glossy red coat ----------
function makeClip() {
  // Gem clip, in mm (y up): inner tail -> small top loop -> bottom loop -> big top loop -> outer tail
  const P = []; const S = 0.0019; const L = (x, y) => P.push(new THREE.Vector3(x * S, y * S, 0));
  const A = (cx, cy, r, a0, a1, n = 16) => { for (let i = 1; i < n; i++) { const a = a0 + (a1 - a0) * i / n; L(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } };
  L(5, 28); L(5, 80); A(0, 80, 5, 0, Math.PI); L(-5, 80); L(-5, 12); A(1, 12, 6, Math.PI, 2 * Math.PI); L(7, 12); L(7, 92); A(-1, 92, 8, 0, Math.PI); L(-9, 92); L(-9, 34);
  const curve = new THREE.CatmullRomCurve3(P, false, 'catmullrom', 0.1);
  const g = new THREE.Group();
  const wire = new THREE.Mesh(new THREE.TubeGeometry(curve, 260, 0.0042, 12), new THREE.MeshPhysicalMaterial({ color: '#e3121b', roughness: 0.18, metalness: 0.25, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.6 }));
  const ink = new THREE.Mesh(new THREE.TubeGeometry(curve, 260, 0.0066, 10), new THREE.MeshBasicMaterial({ color: '#111', side: THREE.BackSide }));
  g.add(ink, wire); g.traverse((o) => { o.castShadow = true; }); return g;
}

// ---------- set: cramped apartment living room (Poly Haven CC0 models + PBR textures), warm window light ----------
async function buildRoom(scene) {
  const wallM = pbr('beige_wall_001', [3, 1.6], { color: '#fff4ea' });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(7, 3.2), wallM); at(back, 0, 1.6, -1.9); back.receiveShadow = true; scene.add(back);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(5, 3.2), pbr('beige_wall_001', [2, 1.6], { color: '#ffe9d8' })); side.rotation.y = Math.PI / 2; side.position.set(-1.6, 1.6, 0.4); side.receiveShadow = true; scene.add(side);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), pbr('laminate_floor_02', [4, 4], { color: '#ffe2c4' })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const trim = std('#fffaf0', { roughness: 0.35 });
  scene.add(at(box(7, 0.12, 0.03, trim), 0, 0.06, -1.88), at(box(7, 0.06, 0.04, trim), 0, 3.0, -1.88));
  // window over the couch: bright sky, far apartment blocks, white frame, sill, sheer curtains
  const sky = canvasTex(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#4aa3ff'); gr.addColorStop(0.7, '#bfe4ff'); gr.addColorStop(1, '#fff3da'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,255,255,.95)'; for (const [x, y, r] of [[110, 120, 44], [160, 100, 58], [220, 126, 40], [380, 190, 30], [420, 178, 42], [460, 196, 28]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
    for (let i = 0; i < 12; i++) { const bw = 40 + (i * 37) % 50, bh = 140 + (i * 71) % 180, x = i * 46 - 20; g.fillStyle = ['#d99a74', '#efc8a0', '#b88276', '#e8d6b8', '#c7a58a'][i % 5]; g.fillRect(x, h - bh, bw, bh);
      g.fillStyle = 'rgba(255,255,255,.7)'; for (let yy = h - bh + 14; yy < h - 10; yy += 22) for (let xx = x + 6; xx < x + bw - 10; xx += 14) g.fillRect(xx, yy, 7, 11); } });
  const WX = 0.85, WY = 1.85; const win = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.3), new THREE.MeshBasicMaterial({ map: sky, color: new THREE.Color(1.25, 1.25, 1.25) })); at(win, WX, WY, -1.885); scene.add(win);
  const fm = std('#ffffff', { roughness: 0.3 });
  for (const [x, y, w, h, d] of [[WX, WY + 0.68, 1.34, 0.08, 0.1], [WX, WY - 0.68, 1.34, 0.08, 0.1], [WX - 0.64, WY, 0.07, 1.42, 0.1], [WX + 0.64, WY, 0.07, 1.42, 0.1], [WX, WY, 0.04, 1.3, 0.06], [WX, WY + 0.1, 1.2, 0.04, 0.06], [WX, WY - 0.74, 1.5, 0.04, 0.2]]) scene.add(at(box(w, h, d, fm, 0.01), x, y, -1.86));
  const sheer = new THREE.MeshStandardMaterial({ color: '#fff4dc', roughness: 0.9, transparent: true, opacity: 0.75, side: THREE.DoubleSide });
  for (const x of [WX - 0.78, WX + 0.78]) { const c = new THREE.Group(); for (let i = 0; i < 6; i++) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 1.85, 12, 1, true), sheer); f.position.set((i - 2.5) * 0.045, 0, Math.sin(i * 2.1) * 0.02); c.add(f); } scene.add(at(c, x, 1.68, -1.8)); }
  scene.add(at(box(1.9, 0.025, 0.025, std('#3a2a1a', { metalness: 0.5, roughness: 0.3 })), WX, 2.62, -1.8));
  // furniture
  await ph(scene, 'sofa_02', { w: 1.75, pos: [0.85, 0, -1.4] });
  await ph(scene, 'throw_pillows_01', { w: 0.9, pos: [0.6, 0.42, -1.45] });
  await ph(scene, 'gamepad', { w: 0.16, pos: [1.15, 0.46, -1.15], ry: 0.6 });
  { // bookshelf full of books (screen left)
    const sh = new THREE.Group(); const wd = pbr('wood_table_001', [0.5, 1.5], { color: '#ffffff' });
    sh.add(at(box(0.04, 2.0, 0.34, wd), -0.6, 1.0, 0), at(box(0.04, 2.0, 0.34, wd), 0.6, 1.0, 0), at(box(1.24, 0.04, 0.35, wd), 0, 1.99, 0), at(box(1.2, 2.0, 0.02, wd), 0, 1.0, -0.16));
    const cols = ['#c8463a', '#2f6fb6', '#e2a52b', '#3a8f5f', '#7a4fb0', '#d9703a', '#2a9d9a', '#efe6d0', '#8b2f3a', '#1f3f6f'];
    for (const y of [0.04, 0.52, 1.0, 1.48]) { sh.add(at(box(1.16, 0.035, 0.32, wd), 0, y, 0)); let x = -0.56;
      while (x < 0.52) { if (rnd() < 0.08) { x += 0.1; continue; } const bw = 0.03 + rnd() * 0.035, bh = 0.24 + rnd() * 0.16;
        const b = box(bw, bh, 0.22 + rnd() * 0.04, std(cols[Math.floor(rnd() * cols.length)], { roughness: 0.55 }), 0.004); b.position.set(x + bw / 2, y + 0.018 + bh / 2, 0.02); sh.add(b);
        if (rnd() < 0.5) sh.add(at(box(bw * 0.9, 0.012, 0.005, std('#e8c86a', { metalness: 0.8, roughness: 0.3 }), 0.002), x + bw / 2, y + 0.018 + bh * 0.8, 0.152));
        x += bw + 0.003; } }
    sh.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); scene.add(at(sh, -0.95, 0, -1.7)); }
  await ph(scene, 'potted_plant_02', { h: 0.9, pos: [-0.25, 0, -1.55] });
  await ph(scene, 'potted_plant_04', { h: 0.3, pos: [-0.85, 2.0, -1.6] });
  await ph(scene, 'hanging_picture_frame_01', { h: 0.62, pos: [-0.12, 2.15, -1.88], ry: Math.PI });
  await ph(scene, 'wall_clock', { h: 0.3, pos: [0.85, 2.72, -1.88] });
  await ph(scene, 'cardboard_box_01', { h: 0.34, pos: [1.95, 0, -1.5], ry: 0.3 });
  await ph(scene, 'trashbag', { h: 0.5, pos: [-0.55, 0, -1.3] });
  await ph(scene, 'side_table_01', { h: 0.5, pos: [-0.62, 0, -1.55] });
  // floor lamp (warm glow) beside the couch
  const lamp = new THREE.Group(); lamp.add(at(new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.55, 8), std('#2b2b2b', { metalness: 0.7, roughness: 0.3 })), 0, 0.78, 0), at(new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 0.03, 24), std('#2b2b2b', { metalness: 0.7, roughness: 0.3 })), 0, 0.015, 0));
  const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.21, 0.27, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#fff0d0', emissive: '#ffcf80', emissiveIntensity: 0.9, side: THREE.DoubleSide })); shade.position.y = 1.62; lamp.add(shade);
  const pl = new THREE.PointLight('#ffb870', 1.5, 3.5, 2); pl.position.y = 1.55; lamp.add(pl); scene.add(at(lamp, -0.15, 0, -1.25));
}

// ---------- the desk the hero sits at (front, in focus) ----------
async function buildDesk(scene) {
  const wn = pbr('wood_table_001', [1.6, 0.8]); const top = std('#ffffff', { map: woodTex('#d0935a', '#7a431c', 70), normalMap: wn.normalMap, roughness: 0.38 }); const side = std('#ffffff', { map: woodTex('#c1834c', '#6a3816', 50), normalMap: wn.normalMap, roughness: 0.45 });
  const d = new THREE.Group();
  d.add(at(box(1.7, 0.05, 0.78, top, 0.015), 0, 0.765, 0));
  d.add(at(box(1.6, 0.5, 0.03, side, 0.01), 0, 0.49, 0.36));
  for (const x of [-0.8, 0.8]) d.add(at(box(0.05, 0.74, 0.74, side, 0.01), x, 0.37, 0));
  const drw = at(box(0.5, 0.16, 0.6, side, 0.012), 0.5, 0.65, 0.05); d.add(drw);
  d.add(at(box(0.12, 0.018, 0.025, std('#c9a46a', { metalness: 0.9, roughness: 0.25 }), 0.008), 0.5, 0.66, 0.37));
  scene.add(at(d, 0, 0, 0.32));
  // laptop (screen left), turned so the listing page shows to camera
  const lap = new THREE.Group(); const alu = std('#b9bec7', { metalness: 0.85, roughness: 0.3 });
  lap.add(at(box(0.36, 0.016, 0.25, alu, 0.007), 0, 0.008, 0));
  const lid = new THREE.Group(); lid.add(at(box(0.36, 0.24, 0.01, alu, 0.005), 0, 0.12, 0));
  lid.add(at(box(0.345, 0.225, 0.002, std('#111', { roughness: 0.2 })), 0, 0.122, 0.005));
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.325, 0.2), new THREE.MeshBasicMaterial({ map: screenTex(), color: new THREE.Color(1.1, 1.1, 1.1) })); scr.position.set(0, 0.124, 0.0065); lid.add(scr);
  lid.position.set(0, 0.016, -0.12); lid.rotation.x = -0.22; lap.add(lid);
  const kb = canvasTex(256, 96, (g, w, h) => { g.fillStyle = '#9aa0a8'; g.fillRect(0, 0, w, h); g.fillStyle = '#26292e'; for (let r = 0; r < 5; r++) for (let c = 0; c < 14; c++) g.fillRect(6 + c * 17.6, 6 + r * 17, 14, 13); });
  const kbm = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.12), new THREE.MeshStandardMaterial({ map: kb, roughness: 0.5 })); kbm.rotation.x = -Math.PI / 2; kbm.position.set(0, 0.0165, -0.03); lap.add(kbm);
  const pad = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.06), std('#a9aeb6', { metalness: 0.6, roughness: 0.35 })); pad.rotation.x = -Math.PI / 2; pad.position.set(0, 0.0166, 0.08); lap.add(pad);
  lap.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  scene.add(at(lap, -0.15, 0.79, 0.44, 0.38));
  { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.038, 0.11, 32), std('#2a9d9a', { roughness: 0.25 })); cup.position.set(0.43, 0.845, 0.2); cup.castShadow = true; scene.add(cup);
    for (let i = 0; i < 5; i++) { const p = new THREE.Group(); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.0055, 0.0055, 0.17, 6), std(['#f4c430', '#e2463a', '#2f6fb6', '#f4c430', '#3a8f5f'][i], { roughness: 0.4 }));
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.0055, 0.018, 6), std('#e9c9a0')); tip.position.y = 0.094; p.add(body, tip); p.position.set(0.43 + (i - 2) * 0.012, 0.92, 0.2 + ((i * 7) % 3 - 1) * 0.012); p.rotation.set(((i * 5) % 3 - 1) * 0.12, 0, (i - 2) * 0.1); p.traverse((o) => { o.castShadow = true; }); scene.add(p); } }
  // coffee mug with coffee
  const mugM = std('#f7f3ea', { roughness: 0.15 }); const mug = new THREE.Group();
  mug.add(new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.038, 0.095, 32, 1, true), mugM), at(new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.038, 0.004, 24), std('#3b1f10', { roughness: 0.1 })), 0, 0.035, 0));
  const hd = new THREE.Mesh(new THREE.TorusGeometry(0.026, 0.007, 10, 20), mugM); hd.position.x = 0.045; mug.add(hd); mug.traverse((o) => { o.castShadow = true; });
  scene.add(at(mug, 0.34, 0.838, 0.38, 0.3));
  // the hand-drawn house sketch leans on the mug
  const sk = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.28), new THREE.MeshStandardMaterial({ map: sketchTex(), roughness: 0.85 })); sk.castShadow = true;
  sk.position.set(0.2, 0.88, 0.5); sk.rotation.set(-0.75, -0.22, 0.05); scene.add(sk);
  for (const [x, c, r] of [[-0.02, '#ffe066', 0.2], [0.06, '#ff9fb2', -0.15]]) scene.add(at(box(0.075, 0.003, 0.075, std(c, { roughness: 0.85 }), 0.001), x, 0.7915, 0.6, r));
}

export async function setup({ scene, renderer, camera }) {
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.08;
  camera.near = 0.05; camera.far = 60; camera.updateProjectionMatrix();
  const pm = new THREE.PMREMGenerator(renderer); const hdr = await new RGBELoader().loadAsync('/project/tex/env.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
  scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.6;
  scene.background = new THREE.Color('#f2cfae');
  scene.add(new THREE.HemisphereLight('#fff1dc', '#9a6a48', 0.7));
  const sun = new THREE.DirectionalLight('#ffe9c8', 2.4); sun.position.set(2.2, 3.2, 3.0); sun.target.position.set(0, 0.8, -0.4);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, far: 12 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 5;
  scene.add(sun, sun.target);
  const back = new THREE.DirectionalLight('#ffd9a0', 1.6); back.position.set(1.0, 2.6, -3.5); back.target.position.set(0, 0.6, 0); back.castShadow = true; back.shadow.mapSize.set(1024, 1024); Object.assign(back.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, far: 10 }); back.shadow.bias = -0.0004; scene.add(back, back.target);
  const before = new Set(scene.children); await buildRoom(scene);
  for (const o of scene.children) if (!before.has(o) && !o.isLight) o.traverse((c) => c.layers.set(1));
  scene.traverse((o) => { if (o.isLight) o.layers.enableAll(); });
  await buildDesk(scene);
  // HERO: flat 2D cartoon on a card, seated behind the desk (desk front hides his legs)
  const c = document.createElement('canvas'); c.width = 1200; c.height = 1800; heroCtx = c.getContext('2d');
  heroTex = new THREE.CanvasTexture(c); heroTex.colorSpace = THREE.SRGBColorSpace; heroTex.anisotropy = 8;
  const card = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.8), new THREE.MeshBasicMaterial({ map: heroTex, color: new THREE.Color(1.2, 1.2, 1.2), transparent: true, alphaTest: 0.5 }));
  card.position.set(0, 0.45 + 0.9, 0.12); scene.add(card);
  const cs = canvasTex(256, 64, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(40,20,10,0.55)'); gr.addColorStop(1, 'rgba(40,20,10,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const csm = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.22), new THREE.MeshBasicMaterial({ map: cs, transparent: true, depthWrite: false })); csm.rotation.x = -Math.PI / 2; csm.position.set(0, 0.7915, 0.2); scene.add(csm);
  clip = makeClip(); scene.add(clip);
  // two-layer depth of field like the references: room (layer 1) rendered, gaussian-blurred, then the in-focus desk + HERO on top
  camBG = camera.clone(); camBG.layers.set(1); camFG = camera.clone(); camFG.layers.set(0);
  composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene, camBG));
  for (let i = 0; i < 3; i++) { const hb = new ShaderPass(HorizontalBlurShader), vb = new ShaderPass(VerticalBlurShader); hb.uniforms.h.value = (2.2 - i * 0.5) / 1080; vb.uniforms.v.value = (2.2 - i * 0.5) / 1920 * 1.0; composer.addPass(hb); composer.addPass(vb); }
  const fg = new RenderPass(scene, camFG); fg.clear = false; fg.clearDepth = true;
  const r0 = fg.render.bind(fg); fg.render = (...a) => { const bgc = scene.background; scene.background = null; r0(...a); scene.background = bgc; };
  composer.addPass(fg); composer.addPass(new OutputPass());
}

export function update(t, { camera }) {
  const pose = drawHero(heroCtx, t);          // returns the raised hand position in card pixels
  heroTex.needsUpdate = true;
  // paperclip pinched in the raised fist: card px -> world (card centre (0, 1.35, 0.12), 1 px = 1 mm)
  clip.position.set((pose.hand[0] - 600) / 1000 + 0.004, 2.25 - pose.hand[1] / 1000 - 0.01, 0.16);
  clip.rotation.set(0.15, -0.35 + Math.sin(t * 2.2) * 0.12, -0.18 + Math.sin(t * 1.7) * 0.05);
  for (const c of [camBG, camFG]) { c.position.copy(camera.position); c.quaternion.copy(camera.quaternion); c.fov = camera.fov; c.aspect = camera.aspect; c.updateProjectionMatrix(); }
}
export function render() { composer.render(); }
