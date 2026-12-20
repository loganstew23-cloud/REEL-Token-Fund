import * as THREE from 'three';
import { shotCamera, sfxTimes } from '/engine/camera.js';
import { captionAt, buildWords } from '/engine/captions.js';
import * as S from '/project/scenes.js';
import { paceCheck } from '/engine/pace.js';

const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const stage = document.getElementById('stage');
stage.prepend(renderer.domElement);
const cap = document.getElementById('cap');

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, W / H, 0.1, 500);
const ctx = { THREE, scene, camera, renderer };
// caption/HUD font (Montserrat 900) shipped with the engine
try { const ff = new FontFace('Montserrat', await (await fetch('/engine/fonts/montserrat-900.woff2')).arrayBuffer(), { weight: '900' }); await ff.load(); document.fonts.add(ff); } catch (e) { console.warn('font', e); }
await S.setup?.(ctx);
if (S.pace !== false) paceCheck(S);
const words = await buildWords(S);
let lastKey = '';

// L11: frame rate + motion blur. scenes.js may export `fps` (30 default, 60 = smoothest) and `subframes` (n renders per
// frame across a `shutter` fraction of the frame time, averaged = real motion blur; 1 = off). Scenes must be pure in t.
const FPS = S.fps ?? 30, SUB = Math.max(1, S.subframes ?? 1), SHUT = S.shutter ?? 0.5;
let acc = null;
if (SUB > 1) { acc = document.createElement('canvas'); acc.width = W; acc.height = H; acc.style.cssText = 'position:absolute;left:0;top:0'; renderer.domElement.after(acc); }
function drawAt(t) {
  const blur = shotCamera(camera, S.shots, t);
  renderer.domElement.style.filter = blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : '';
  S.update?.(t, ctx);
  if (S.render) S.render(ctx, t); else renderer.render(scene, camera); // scenes may own the pipeline (post FX, transitions)
  return blur;
}
function renderFrame(t, live = false) {
  if (acc && !live) { const g = acc.getContext('2d'); for (let k = 0; k < SUB; k++) { const blur = drawAt(Math.max(0, t + ((k + 0.5) / SUB - 0.5) * SHUT / FPS));
      g.globalAlpha = 1 / (k + 1); g.filter = blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : 'none'; g.drawImage(renderer.domElement, 0, 0); } g.globalAlpha = 1; g.filter = 'none'; acc.style.display = ''; }
  else { if (acc) acc.style.display = 'none'; drawAt(t); }
  const c = captionAt(words, t);
  const key = c ? c.key : '';
  if (key !== lastKey) {
    cap.innerHTML = c ? c.group.map((w, i) => `<span class="${i === c.active ? 'on' : ''}">${w.word}</span>`).join(' ') : '';
    lastKey = key;
  }
}
window.renderFrame = renderFrame;
window.short = { duration: S.duration, fps: FPS, sfx: sfxTimes(S.shots) };

if (!navigator.webdriver) { // live preview
  const fit = () => stage.style.transform = `scale(${Math.min(innerWidth / W, innerHeight / H)})`;
  addEventListener('resize', fit); fit();
  const timer = new THREE.Timer(); let t = 0;
  renderer.setAnimationLoop((ts) => { timer.update(ts); t = (t + timer.getDelta()) % S.duration; renderFrame(t, true); });
}
window.ready = true;
