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
const hero = rig({ seed: 1 }); hero.head.children[0].material = addRim(hero.head.children[0].material.clone(), '#ff5a66', 0.55);
hero.g.traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial && o.material.color.getHex() === 0x2a2a31) o.material = hero.head.children[0].material; });
const blinkAt = (t, at) => { const d = Math.abs(t - at); return d < 0.09 ? Math.cos(d / 0.09 * Math.PI / 2) : 0; };
function heroPose(t, look, yaw) { const p = { ...POSE.stand, f: 1, x: 0, z: 0, y: 0.9 + 0.008 * per(t, 2), face: 'worry', look, yaw: Math.PI / 2 + yaw, sweat: false,
  wind: [-0.75, 0.05, 0.65], flutter: 0.8, sag: 0.3, aL: [0.12 + 0.02 * per(t, 1), 0.2], aR: [-0.1 - 0.02 * per(t, 1), 0.2], tilt: 0.03 * per(t, 1) }; return p; }
// nervous glance path: camera -> left -> right -> camera (periodic)
function glance(t, a, b, c, d) { const l = sm(a, a + 0.25, t) * (1 - sm(b, b + 0.25, t)), r = sm(b, b + 0.25, t) * (1 - sm(c, c + 0.3, t)); return { look: [-0.85 * l + 0.85 * r, 0.05 * (l + r)], yaw: -0.38 * l + 0.38 * r }; }

let update;
if (MODE === 'avatar') {
  // dark crimson studio: halo behind the head, blank-faced crowd fading in fog
  const bg = document.createElement('canvas'); bg.width = bg.height = 512; { const g = bg.getContext('2d'); const gr = g.createRadialGradient(256, 200, 10, 256, 256, 380); gr.addColorStop(0, '#5a1420'); gr.addColorStop(0.45, '#25091a'); gr.addColorStop(1, '#05040a'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512); }
  scene.background = new THREE.CanvasTexture(bg); scene.background.colorSpace = THREE.SRGBColorSpace;
  scene.fog = new THREE.Fog('#1a0812', 2.6, 8.5);
  scene.add(new THREE.HemisphereLight('#ffe8e0', '#301018', 1.25));
  const key = new THREE.DirectionalLight('#fff1e2', 1.6); key.position.set(1.8, 2.6, 3.5); scene.add(key);
  const rim = new THREE.DirectionalLight('#ff3048', 1.4); rim.position.set(-2, 2.5, -2.5); scene.add(rim);
  const halo = glow([[0, 'rgba(255,70,90,0.9)'], [0.35, 'rgba(255,40,70,0.35)'], [1, 'rgba(255,0,40,0)']], 2.2); halo.position.set(0, 1.86, -0.7);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.007, 8, 96), new THREE.MeshBasicMaterial({ color: '#ff6a78', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); ring.position.set(0, 1.83, -0.35); scene.add(ring);
  const crowd = [[-1.05, -2.2, 3], [1.1, -2.5, 5], [-2.0, -3.6, 7], [2.1, -4.0, 9], [-0.6, -5.0, 11], [0.8, -5.6, 13]].map(([x, z, s]) => { const r = bland(rig({ scarf: false, seed: s, iris: '#2a2a30' })); place(r, x, z, Math.atan2(-x, 2 - z)); blankFace(r); r.x = x; return r; });
  const post = makePost(THREE, renderer, { bloom: 0.25, threshold: 0.88, radius: 0.6, pr: 2 }); post.grade.uniforms.aspect.value = 0.5625; post.grade.uniforms.vig.value = 0.45;
  update = (t) => {
    const gl = glance(t, 1.1, 1.75, 2.45); hero.pose({ ...heroPose(t, gl.look, gl.yaw), blink: Math.max(blinkAt(t, 0.85), blinkAt(t, 3.3)) }, t); place(hero, 0, 0, 0);
    crowd.forEach((r, i) => { r.pose({ ...POSE.stand, f: 1, y: 0.9 + 0.008 * per(t, 1), face: 'none', blink: 0, yaw: Math.PI / 2 + Math.sign(r.x) * -0.25, tilt: 0.1 * per(t, 1), aL: [0.08, 0.12], aR: [-0.08, 0.12] }, t); blankFace(r); });
    halo.material.opacity = 0.8 + 0.2 * per(t, 2); ring.material.opacity = 0.55 + 0.35 * per(t, 2); ring.scale.setScalar(1 + 0.03 * per(t, 2));
    cam.fov = 30; cam.position.set(0.05 + 0.04 * per(t, 1), 1.7 + 0.015 * per(t, 1), 2.45); cam.lookAt(0, 1.66, 0); cam.updateProjectionMatrix();
    post.frame({ drawA: () => renderer.render(scene, cam), ca: 0.0025 });
  };
} else {
  document.getElementById('txt').style.display = 'flex';
  const shade = document.createElement('div'); shade.style.cssText = 'position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,4,12,.92) 0%,rgba(6,4,12,.7) 30%,rgba(6,4,12,0) 52%);pointer-events:none'; stage.insertBefore(shade, document.getElementById('txt'));
  const sky = makeSkyDome(THREE, { sun: [0.45, 0.06, -0.9], zenith: '#1d1838', horizon: '#e07a62', warm: '#ffb47a', cover: 0.42 }); scene.add(sky);
  scene.fog = new THREE.Fog('#b9685e', 8, 48);
  scene.add(new THREE.HemisphereLight('#ffd9c8', '#2a1a28', 1.15));
  const sunL = new THREE.DirectionalLight('#ffc89a', 1.4); sunL.position.set(18, 6, -40); scene.add(sunL);
  const key = new THREE.DirectionalLight('#fff0e6', 1.0); key.position.set(3, 4, 10); scene.add(key);
  // boardwalk planks
  const pc = document.createElement('canvas'); pc.width = 256; pc.height = 256; { const g = pc.getContext('2d'); for (let i = 0; i < 8; i++) { g.fillStyle = ['#5a4033', '#634636', '#553c30', '#5e4334'][i % 4]; g.fillRect(i * 32, 0, 32, 256); g.fillStyle = '#2a1c16'; g.fillRect(i * 32, 0, 2, 256); } }
  const pt = new THREE.CanvasTexture(pc); pt.colorSpace = THREE.SRGBColorSpace; pt.wrapS = pt.wrapT = THREE.RepeatWrapping; pt.repeat.set(60, 30); pt.anisotropy = 8;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 120), toon(THREE, '#ffffff', { map: pt })); ground.rotation.x = -Math.PI / 2; ground.position.z = -40; scene.add(ground);
  // near crowd: full rigs, blank faces, breathing and tilting in eerie unison
  const HX = 4.6, HZ = 3.7; const near = []; const rnd = (i) => { const s = Math.sin(i * 91.7) * 43758.5; return s - Math.floor(s); };
  let n = 0; for (let row = 0; row < 4; row++) { const z = 1.9 - row * 1.35; for (let x = 0.6 + (row % 2) * 0.55; x < 10.5; x += 1.1) { n++; const jx = x + (rnd(n) - 0.5) * 0.3, jz = z + (rnd(n + 50) - 0.5) * 0.3; if (Math.abs(jx - HX) < 0.75 && jz > 1.2) continue;
    const r = bland(rig({ scarf: false, seed: n, iris: '#2a2a30' })); place(r, jx, jz, Math.atan2(4 - jx, 10 - jz) * 0.6); blankFace(r); r.ph = rnd(n + 9) * 0.25; near.push(r); } }
  // far crowd: instanced stick figures fading into the dusk haze
  const seg = (a, b, r) => { const d = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)); const g = new THREE.CylinderGeometry(r, r, d.length(), 6); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())); g.translate(...new THREE.Vector3(...a).add(new THREE.Vector3(...b)).multiplyScalar(0.5).toArray()); return g; };
  const hd = new THREE.SphereGeometry(0.23, 12, 9); hd.translate(0, 1.8, 0);
  const fig = mergeGeometries([hd, seg([0, 0.9, 0], [0, 1.52, 0], 0.056), seg([0, 0.9, 0], [0.13, 0.02, 0], 0.045), seg([0, 0.9, 0], [-0.13, 0.02, 0], 0.045), seg([0, 1.46, 0], [0.2, 0.86, 0], 0.045), seg([0, 1.46, 0], [-0.2, 0.86, 0], 0.045)]);
  const far = []; for (let z = -4.3; z > -42; z -= 1.25) for (let x = -14 + ((z * 7) % 1.1); x < 22; x += 1.15) far.push([x + (rnd(x * 3 + z) - 0.5) * 0.4, z + (rnd(x + z * 5) - 0.5) * 0.4]);
  const im = new THREE.InstancedMesh(fig, SKIN, far.length); const M = new THREE.Matrix4(); far.forEach(([x, z], i) => im.setMatrixAt(i, M.makeTranslation(x, 0, z))); scene.add(im);
  // hero glow pool + embers
  const pool = new THREE.Mesh(new THREE.CircleGeometry(1.1, 48), new THREE.MeshBasicMaterial({ map: glowTex([[0, 'rgba(255,60,80,0.8)'], [1, 'rgba(255,0,40,0)']]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(HX, 0.02, HZ); scene.add(pool);
  const back = glow([[0, 'rgba(255,80,100,0.75)'], [0.4, 'rgba(255,40,70,0.25)'], [1, 'rgba(255,0,40,0)']], 3.2); back.position.set(HX, 1.6, HZ - 0.6);
  const EN = 90, ep = new Float32Array(EN * 3), e0 = []; for (let i = 0; i < EN; i++) e0.push([HX - 5 + rnd(i + 300) * 10, rnd(i + 400) * 4, HZ - 3 + rnd(i + 500) * 5, rnd(i + 600) * TAU]);
  const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.BufferAttribute(ep, 3));
  const embers = new THREE.Points(eg, new THREE.PointsMaterial({ size: 0.05, map: glowTex([[0, 'rgba(255,220,200,1)'], [0.3, 'rgba(255,120,110,0.8)'], [1, 'rgba(255,60,60,0)']]), color: '#ffffff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); scene.add(embers);
  const post = makePost(THREE, renderer, { bloom: 0.28, threshold: 0.86, radius: 0.55, pr: 2 }); post.grade.uniforms.aspect.value = 0.5625 * 3; post.grade.uniforms.vig.value = 0.3;
  update = (t) => {
    sky.update(10); const gl = glance(t, 1.6, 2.6, 3.7); place(hero, HX, HZ, -0.12); hero.pose({ ...heroPose(t, gl.look, gl.yaw), blink: Math.max(blinkAt(t, 0.8), blinkAt(t, 4.6)), aL: [0.32, 0.55], aR: [0.26, 0.5] }, t);
    near.forEach((r) => { r.pose({ ...POSE.stand, f: 1, y: 0.9 + 0.01 * per(t, 1), face: 'none', blink: 0, yaw: Math.PI / 2 + 0.15 * per(t - r.ph, 1), tilt: 0.14 * per(t - r.ph * 0.5, 1), aL: [0.08, 0.12], aR: [-0.08, 0.12] }, t); blankFace(r); });
    e0.forEach(([x, y, z, ph], i) => { const yy = (y + t * (4 / L)) % 4; ep.set([x + 0.15 * Math.sin(TAU * t / L + ph), yy, z], i * 3); }); eg.attributes.position.needsUpdate = true;
    back.material.opacity = 0.75 + 0.25 * per(t, 2); pool.material.opacity = 0.8 + 0.2 * per(t, 2);
    cam.fov = 24; cam.position.set(2.9 + 0.12 * per(t, 1), 1.75 + 0.03 * per(t, 1), 11.0); cam.lookAt(2.9, 1.15, 0); cam.updateProjectionMatrix();
    post.frame({ drawA: () => renderer.render(scene, cam), ca: 0.0015 });
    const k = 0.5 + 0.5 * per(t, 2); document.getElementById('t2').style.textShadow = `0 0 ${10 + 14 * k}px rgba(255,46,63,${0.55 + 0.35 * k}), 0 4px 14px rgba(0,0,0,.7)`;
  };
}
window.renderFrame = (t) => update(t);
window.brand = CFG; window.ready = true;
