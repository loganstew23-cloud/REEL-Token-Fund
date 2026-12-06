import * as THREE from 'three';
import { shotCamera, sfxTimes } from '/engine/camera.js';
import { captionAt, buildWords } from '/engine/captions.js';
import * as S from '/project/scenes.js';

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
const words = await buildWords(S);
let lastKey = '';

function renderFrame(t) {
  const blur = shotCamera(camera, S.shots, t);
  renderer.domElement.style.filter = blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : '';
  S.update?.(t, ctx);
  if (S.render) S.render(ctx, t); else renderer.render(scene, camera); // scenes may own the pipeline (post FX, transitions)
  const c = captionAt(words, t);
  const key = c ? c.key : '';
  if (key !== lastKey) {
    cap.innerHTML = c ? c.group.map((w, i) => `<span class="${i === c.active ? 'on' : ''}">${w.word}</span>`).join(' ') : '';
    lastKey = key;
  }
}
window.renderFrame = renderFrame;
window.short = { duration: S.duration, fps: 30, sfx: sfxTimes(S.shots) };

if (!navigator.webdriver) { // live preview
  const fit = () => stage.style.transform = `scale(${Math.min(innerWidth / W, innerHeight / H)})`;
  addEventListener('resize', fit); fit();
  const timer = new THREE.Timer(); let t = 0;
  renderer.setAnimationLoop((ts) => { timer.update(ts); t = (t + timer.getDelta()) % S.duration; renderFrame(t); });
}
window.ready = true;
