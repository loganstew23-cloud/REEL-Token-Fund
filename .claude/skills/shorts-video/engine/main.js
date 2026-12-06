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
const ctx = { THREE, scene, camera, renderer }; window.__ctx = ctx;
await S.setup?.(ctx);
const words = await buildWords(S);
let lastKey = '';

function renderFrame(t) {
  const blur = shotCamera(camera, S.shots, t); shotCamera.lastBlur = blur;
  renderer.domElement.style.filter = blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : '';
  S.update?.(t, ctx);
  S.render ? S.render(ctx) : renderer.render(scene, camera);
  const c = captionAt(words, t);
  const key = c ? c.key : '';
  if (key !== lastKey) {
    cap.innerHTML = c ? c.group.map((w, i) => `<span class="${i === c.active ? 'on' : ''}">${w.word}</span>`).join(' ') : '';
    lastKey = key;
  }
}
window.renderFrame = renderFrame;

// fast capture: composite WebGL canvas + captions on a 2D canvas (≈25x cheaper than page.screenshot)
const out = document.createElement('canvas'); out.width = W; out.height = H; const g = out.getContext('2d');
const FONT = '900 92px Montserrat,Poppins,"Arial Black",sans-serif', LH = 101, PAD = 0.18 * 92;
window.grabFrame = (t) => {
  renderFrame(t);
  const blur = shotCamera.lastBlur ?? 0;
  g.filter = blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : 'none'; g.drawImage(renderer.domElement, 0, 0); g.filter = 'none';
  const c = captionAt(words, t);
  if (c) {
    g.font = FONT; g.textBaseline = 'middle'; g.textAlign = 'center'; g.lineJoin = 'round';
    const ws = c.group.map((w, i) => ({ s: w.word.toUpperCase(), on: i === c.active })); ws.forEach((w) => w.w = g.measureText(w.s).width + PAD * 2 + 24);
    const lines = [[]]; let lw = 0; for (const w of ws) { if (lw + w.w > W - 80 && lines.at(-1).length) { lines.push([]); lw = 0; } lines.at(-1).push(w); lw += w.w; }
    lines.forEach((ln, li) => {
      let x = (W - ln.reduce((a, w) => a + w.w, 0)) / 2; const y = H * 0.76 + LH / 2 + li * LH;
      for (const w of ln) {
        const cx = x + w.w / 2; g.save(); g.translate(cx, y); if (w.on) g.scale(1.15, 1.15);
        g.lineWidth = 8; g.strokeStyle = '#000'; g.strokeText(w.s, 0, 0);
        if (w.on) { g.shadowColor = '#FFB800'; g.shadowBlur = 48; g.fillStyle = '#FFE600'; g.fillText(w.s, 0, 0); g.shadowColor = '#FFE600'; g.shadowBlur = 24; }
        g.fillStyle = w.on ? '#FFE600' : '#fff'; g.fillText(w.s, 0, 0); g.restore(); x += w.w;
      }
    });
  }
  return out.toDataURL('image/jpeg', 0.92);
};
window.short = { duration: S.duration, fps: 30, sfx: sfxTimes(S.shots) };

if (!navigator.webdriver) { // live preview
  const fit = () => stage.style.transform = `scale(${Math.min(innerWidth / W, innerHeight / H)})`;
  addEventListener('resize', fit); fit();
  const timer = new THREE.Timer(); let t = 0;
  renderer.setAnimationLoop((ts) => { timer.update(ts); t = (t + timer.getDelta()) % S.duration; renderFrame(t); });
}
window.ready = true;
