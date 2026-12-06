// Hero brand loops: ?m=avatar (1080x1080) or ?m=banner (1500x500). Motion is periodic in L; render L+X and crossfade.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeStickMan, POSE } from '/engine/kit/stickman.js';
import { toon } from '/engine/kit/toon.js';
import { makeSkyDome } from '/engine/kit/nature.js';
import { makePost } from '/engine/kit/post.js';

const MODE = new URLSearchParams(location.search).get('m') || 'avatar';
const CFG = { avatar: { W: 1080, H: 1080, L: 4, X: 0.6 }, banner: { W: 1500, H: 500, L: 6, X: 0.6 } }[MODE];
const { W, H, L } = CFG; const TAU = Math.PI * 2;
const stage = document.getElementById('stage'); stage.style.width = W + 'px'; stage.style.height = H + 'px';
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping;
stage.prepend(renderer.domElement);
try { const ff = new FontFace('Montserrat', await (await fetch('/engine/fonts/montserrat-900.woff2')).arrayBuffer(), { weight: '900' }); await ff.load(); document.fonts.add(ff); } catch (e) { console.warn(e); }
const scene = new THREE.Scene(); const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 3000);
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const per = (t, k = 1) => Math.sin(TAU * k * t / L);

// ---------- materials / cast helpers (same look as the short) ----------
function addRim(mat, col, k) { mat.onBeforeCompile = (sh) => { sh.uniforms.rimC = { value: new THREE.Color(col) }; sh.fragmentShader = 'uniform vec3 rimC;\n' + sh.fragmentShader.replace('#include <dithering_fragment>',
  `#include <dithering_fragment>\n float fr = pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.5); gl_FragColor.rgb += rimC * fr * ${k.toFixed(2)};`); }; mat.customProgramCacheKey = () => 'rim' + col + k; mat.needsUpdate = true; return mat; }
const SKIN = addRim(toon(THREE, MODE === 'avatar' ? '#d9d4cf' : '#f3f1ec'), '#ffb0a0', 0.22), INK = new THREE.MeshBasicMaterial({ color: '#1d1d22' }), EYEW = new THREE.MeshBasicMaterial({ color: '#ffffff' });
function bland(r) { const body = r.head.children[0].material; r.g.traverse((o) => { if (o.isMesh && o.material === body) o.material = SKIN; });
  r.eyes.forEach((e) => { const b = e.e.children[0]; b.material = EYEW; const ring = new THREE.Mesh(b.geometry, INK); ring.scale.set(b.scale.x * 1.2, b.scale.y * 1.17, b.scale.z * 0.8); ring.position.z = -0.008; e.e.add(ring); });
  r.lids.forEach((l) => (l.visible = false)); if (r.nose) r.nose.visible = false;
  const ink = (o) => o.traverse((x) => { if (x.isMesh && x.material.isMeshBasicMaterial && x.material.color.getHex() === 0xffffff) x.material = INK; });
  Object.values(r.mouths).forEach(ink); r.brows.forEach(ink); return r; }
function blankFace(r) { r.eyes.forEach((e) => { e.pu.visible = false; e.gl.visible = false; if (e.e.userData.g2) e.e.userData.g2.visible = false; }); r.brows.forEach((b) => (b.visible = false)); for (const m of Object.values(r.mouths)) m.visible = false; }
function rig(o) { const r = makeStickMan(THREE, { detail: true, ...o }); const w = new THREE.Group(); w.add(r.g); scene.add(w); r.w = w; return r; }
const place = (r, x, z, psi = 0) => { r.w.position.set(x, 0, z); r.w.rotation.y = psi - Math.PI / 2; };
function glowTex(stops) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([k, col]) => gr.addColorStop(k, col)); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const glow = (stops, s) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(stops), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); m.scale.setScalar(s); scene.add(m); return m; };

// hero: black stick man, red scarf, rim light
const hero = rig({ seed: 1 }); hero.head.children[0].material.color.set('#26262e');
const blinkAt = (t, at) => { const d = Math.abs(t - at); return d < 0.09 ? Math.cos(d / 0.09 * Math.PI / 2) : 0; };
function heroPose(t, look, yaw) { const p = { ...POSE.stand, f: 1, x: 0, z: 0, y: 0.9 + 0.008 * per(t, 2), face: 'worry', look, yaw: Math.PI / 2 + yaw, sweat: false,
  wind: [-0.75, 0.05, 0.65], flutter: 0.8, sag: 0.3, aL: [0.12 + 0.02 * per(t, 1), 0.2], aR: [-0.1 - 0.02 * per(t, 1), 0.2], tilt: 0.03 * per(t, 1) }; return p; }
// nervous glance path: camera -> left -> right -> camera (periodic)
function glance(t, a, b, c, d) { const l = sm(a, a + 0.25, t) * (1 - sm(b, b + 0.25, t)), r = sm(b, b + 0.25, t) * (1 - sm(c, c + 0.3, t)); return { look: [-0.85 * l + 0.85 * r, 0.05 * (l + r)], yaw: -0.38 * l + 0.38 * r }; }

let update;
// simple cartoon backdrop: soft radial gradient + flat floor shadow, no story props
function backdrop(c0, c1, cx = 0.5, cy = 0.45) { const c = document.createElement('canvas'); c.width = 1024; c.height = 1024 * H / W | 0; const g = c.getContext('2d');
  const gr = g.createRadialGradient(c.width * cx, c.height * cy, 10, c.width * cx, c.height * cy, Math.max(c.width, c.height) * 0.75); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.fillRect(0, 0, c.width, c.height);
  g.globalAlpha = 0.07; g.fillStyle = '#ffffff'; for (let y = 0; y < c.height; y += 36) for (let x = (y / 36 % 2) * 18; x < c.width; x += 36) { g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.background = t; }
scene.add(new THREE.HemisphereLight('#ffffff', '#9fb8d8', 1.7));
const key = new THREE.DirectionalLight('#ffffff', 1.5); key.position.set(2.5, 4, 5); scene.add(key);
const shadow = new THREE.Mesh(new THREE.CircleGeometry(0.55, 40), new THREE.MeshBasicMaterial({ color: '#000000', transparent: true, opacity: 0.18, depthWrite: false })); shadow.rotation.x = -Math.PI / 2; shadow.scale.y = 0.45; shadow.position.y = 0.005; scene.add(shadow);
const post = makePost(THREE, renderer, { bloom: 0.08, threshold: 0.97, radius: 0.4, pr: 2 }); post.grade.uniforms.aspect.value = 0.5625 * W / H; post.grade.uniforms.vig.value = 0.12; post.grade.uniforms.sat.value = 1.12;
const happy = (o) => ({ ...POSE.stand, f: 1, x: 0, z: 0, y: 0.92, face: 'grin', blink: 0, look: [0, 0.05], sweat: false, wind: [-0.8, 0.25, 0.55], flutter: 0.9, sag: 0.18, blush: true, lid: -1.0, ...o });
if (MODE === 'avatar') {
  backdrop('#ffe27a', '#ffb43c', 0.5, 0.42);
  update = (t) => { place(hero, 0, 0, 0.3); hero.pose(happy({ face: 'smile', yaw: Math.PI / 2 - 0.3, tilt: 0.12, lean: -0.03, aR: [0.15, 0.2], aL: [0.2, 0.25] }), 0.35);
    cam.fov = 30; cam.position.set(0.05, 1.78, 2.2); cam.lookAt(0.03, 1.66, 0); cam.updateProjectionMatrix(); post.frame({ drawA: () => renderer.render(scene, cam) }); };
} else {
  backdrop('#9fe3ff', '#3fa9f5', 0.68, 0.5);
  update = (t) => { place(hero, 0, 0, -1.0); hero.pose(happy({ yaw: Math.PI / 2 + 0.95, tilt: 0.08, aR: [2.2, 0.75], aL: [0.3, 0.35], wind: [-1, 0.2, -0.5], lL: [0.18, 0.08], lR: [-0.14, 0.06] }), 0.35); shadow.position.set(0, 0.005, 0);
    cam.fov = 26; cam.position.set(-1.9, 1.15, 5.3); cam.lookAt(-1.9, 1.1, 0); cam.updateProjectionMatrix(); post.frame({ drawA: () => renderer.render(scene, cam) }); };
}
window.renderFrame = (t) => update(t);
window.brand = CFG; window.ready = true;
