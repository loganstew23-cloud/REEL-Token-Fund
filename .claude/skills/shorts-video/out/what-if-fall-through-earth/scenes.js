// What If You Fell Through the Earth? — Stick Man toon preset (L4): 80% cartoon / 20% 3D
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { buildMeadow } from '/engine/kit/toonworld.js';
import { toon, outline, skyGradient, sway, holeDiscard, tagSprite } from '/engine/kit/toon.js';
import { buildEarthCutaway, buildTunnel, buildBeach, buildCoreChamber, updateEarth, updateTunnel, updatePuffs, updateBeach, updateCoreChamber } from '/engine/kit/toonsets.js';

export const duration = 48.82;
export const vo = []; // timings from words.json

const RED = '#ff2e3f';
const smooth = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };

// ---------- sets & shots ----------
const A = 0, B = -200, C = 200, D = 400, E = 600;
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx ?? x, ly ?? y, lz] });
export const shots = [
  { set: 'A', start: 0, end: 4.0, move: 'push', from: P(-0.6, 1.55, 5.9, -0.7, 0.9), to: P(-0.65, 1.4, 4.1, -0.7, 0.95) },
  { set: 'A', start: 4.0, end: 5.15, move: 'push', from: P(-0.25, 1.4, 5.0, -0.1, 0.55), to: P(0, 2.6, 3.0, 0, -0.5) },
  { set: 'B', start: 5.15, end: 5.75, move: 'swoosh', from: P(B + 9, 13, 22, B + 3, 9), to: P(B, 8.6, 15, B, 6.4) },
  { set: 'B', start: 5.75, end: 7.85, move: 'push', from: P(B, 8.6, 15, B, 6.4), to: P(B, 7.6, 10.5, B, 5.8) },
  { set: 'C', start: 7.85, end: 10.65, move: 'shake', amount: 0.05, fov: 62, from: P(C, 0.1, 2.4, C, 0, -0.4) },
  { set: 'C', start: 10.65, end: 15.0, move: 'static', fov: 62, from: P(C, 0.1, 2.5, C, 0, -0.4) },
  { set: 'C', start: 15.0, end: 18.95, move: 'push', fov: 55, from: P(C, 0.1, 2.7, C, 0, -0.4), to: P(C, 0.78, 1.15, C, 0.66, -0.4) },
  { set: 'B', start: 18.95, end: 23.7, move: 'push', from: P(B, 1.8, 27, B, 0.6), to: P(B, 0.6, 12.5, B, 0.1) },
  { set: 'E', start: 23.7, end: 27.65, move: 'push', fov: 50, from: P(E, 0.15, 4.6), to: P(E, 0.1, 3.3) },
  { set: 'C', start: 27.65, end: 27.95, move: 'whip', fov: 62, from: P(C, -2.6, 2.4, C, -2.7, -0.4), to: P(C, 0.1, 2.4, C, 0, -0.4) },
  { set: 'C', start: 27.95, end: 30.95, move: 'static', fov: 62, from: P(C, 0.1, 2.4, C, 0, -0.4) },
  { set: 'D', start: 30.95, end: 31.55, move: 'swoosh', fov: 50, from: P(D - 5, 3.2, 5, D - 1.5, 1.6), to: P(D + 0.2, 1.55, 6.6, D + 0.2, 0.55) },
  { set: 'D', start: 31.55, end: 33.9, move: 'shake', amount: 0.06, fov: 50, from: P(D + 0.2, 1.55, 6.6, D + 0.2, 0.55) },
  { set: 'D', start: 33.9, end: 36.6, move: 'static', fov: 50, from: P(D + 0.2, 1.55, 6.6, D + 0.2, 0.55) },
  { set: 'D', start: 36.6, end: 38.45, move: 'push', fov: 50, from: P(D + 0.2, 1.55, 6.6, D + 0.2, 0.55), to: P(D, 0.75, 2.3, D, 0.0) },
  { set: 'B', start: 38.45, end: 42.95, move: 'static', from: P(B, 0.4, 33, B, 0) },
  { set: 'B', start: 42.95, end: 45.85, move: 'shake', amount: 0.3, from: P(B, 0.4, 33, B, 0) },
  { set: 'A', start: 45.85, end: 48.82, move: 'push', from: P(0, 1.3, 4.6, 0, 0.1), to: P(0, 0.75, 2.2, 0, 0.12) },
];
const setAt = (t) => (shots.find((s) => t >= s.start && t < s.end) ?? shots[shots.length - 1]).set;

// ---------- motion tables ----------
function speedKmh(t) {
  const k = [[7.85, 0], [10.6, 4000], [15, 12000], [18.9, 18000], [22.6, 28400], [27.6, 28400], [30.9, 2500], [31.5, 0]];
  if (t <= k[0][0]) return 0; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return lerp(k[i][1], k[i + 1][1], (t - k[i][0]) / (k[i + 1][0] - k[i][0])); return 0;
}
const heat = (t) => (t < 27 ? smooth(11.6, 14.4, t) : 1 - 0.85 * smooth(28.2, 30.6, t));
const speedTab = []; { let s = 0; for (let i = 0; i <= duration * 100; i++) { const t = i / 100; speedTab.push(s); s += (0.8 + 11 * speedKmh(t) / 28400) * 0.01 * (t < 27 ? 1 : -1); } }
const scrollAt = (t) => speedTab[Math.max(0, Math.min(speedTab.length - 1, Math.round(t * 100)))];

let ctx, sets = {}, meadow, skyBg, spaceBg, man = {}, beach, mini, miniRing, miniTrail, tun = {}, core = {}, sea = {}, hud;

export async function setup(c) {
  ctx = c; const { scene, renderer } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  // A: detailed meadow with the hole (kit)
  meadow = buildMeadow(THREE, scene, { hole: 0.55 }); sets.A = meadow.group; skyBg = scene.background;
  sets.B = new THREE.Group(); sets.C = new THREE.Group(); sets.D = new THREE.Group(); sets.E = new THREE.Group();
  Object.values(sets).forEach((g) => scene.add(g));
  sets.B.position.x = B; sets.C.position.x = C; sets.D.position.x = D; sets.E.position.x = E;
  core = buildEarthCutaway(THREE, sets.B); spaceBg = core.spaceBg;
  tun = buildTunnel(THREE, sets.C, { boundaryY: -scrollAt(11.5) });
  sea = buildBeach(THREE, sets.D, { u: meadow.u });
  Object.assign(core, buildCoreChamber(THREE, sets.E));
  // characters
  man.A = makeStickMan(THREE); sets.A.add(man.A.g);
  man.C = makeStickMan(THREE); sets.C.add(man.C.g);
  man.D = makeStickMan(THREE); sets.D.add(man.D.g);
  man.E = makeStickMan(THREE); sets.E.add(man.E.g);
  beach = makeStickMan(THREE, { scarf: false, glasses: true, hat: true }); sets.D.add(beach.g);
  mini = makeStickMan(THREE, { scale: 0.42, lw: 0.06 }); sets.B.add(mini.g);
  miniRing = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.07, 10, 48), new THREE.MeshBasicMaterial({ color: RED, depthTest: false })); miniRing.renderOrder = 60; sets.B.add(miniRing);
  miniTrail = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1, 10), new THREE.MeshBasicMaterial({ color: '#ffd23f', transparent: true, opacity: 0.8, depthTest: false })); miniTrail.renderOrder = 59; sets.B.add(miniTrail);
  buildHud();
}

// ---------- HUD (DOM) ----------
function buildHud() {
  const st = document.getElementById('stage'); const css = document.createElement('style');
  css.textContent = `.hud{position:absolute;left:50%;transform:translateX(-50%);font-family:Montserrat,sans-serif;font-weight:900;color:#111;text-align:center;opacity:0;pointer-events:none}
  .card{background:#fff;border:7px solid #111;border-radius:28px;box-shadow:10px 10px 0 #111;padding:14px 34px 10px}
  #gauge{top:5%;width:540px}#gauge .num{font-size:92px;line-height:1;letter-spacing:-2px}#gauge .unit{font-size:32px;color:#ff2e3f;margin-top:-4px}
  #timer{top:7%;width:520px;font-size:84px}#timer small{display:block;font-size:30px;color:#ff2e3f}
  #trips{top:7%;font-size:64px;white-space:nowrap}#zero{top:7%;font-size:76px;white-space:nowrap}
  .tag{position:absolute;font-family:Montserrat,sans-serif;font-weight:900;font-size:58px;background:#fff;border:7px solid #111;border-radius:22px;box-shadow:8px 8px 0 #111;padding:6px 26px;opacity:0;white-space:nowrap}`;
  document.head.appendChild(css);
  const mk = (id, html) => { const d = document.createElement('div'); d.id = id; d.className = 'hud card'; d.innerHTML = html; st.appendChild(d); return d; };
  hud = {
    gauge: mk('gauge', `<svg width="460" height="160" viewBox="0 0 480 170"><path d="M40 160 A200 200 0 0 1 440 160" fill="none" stroke="#e8e4dc" stroke-width="34" stroke-linecap="round"/>
      <path id="garc" d="M40 160 A200 200 0 0 1 440 160" fill="none" stroke="#ff2e3f" stroke-width="34" stroke-linecap="round" pathLength="100" stroke-dasharray="0 100"/>
      <path d="M40 160 A200 200 0 0 1 440 160" fill="none" stroke="#111" stroke-width="6"/><line id="gneedle" x1="240" y1="160" x2="240" y2="40" stroke="#111" stroke-width="12" stroke-linecap="round"/><circle cx="240" cy="160" r="20" fill="#111"/></svg>
      <div class="num" id="gnum">0</div><div class="unit">KM/H</div>`),
    timer: mk('timer', `<svg width="70" height="70" viewBox="0 0 70 70" style="vertical-align:-8px;margin-right:14px"><circle cx="35" cy="35" r="29" fill="#fff" stroke="#111" stroke-width="7"/><line id="thand" x1="35" y1="35" x2="35" y2="14" stroke="#ff2e3f" stroke-width="6" stroke-linecap="round"/></svg>38 MIN<small>ONE WAY TRIP</small>`),
    trips: mk('trips', `TRIP <span id="tripn" style="color:#ff2e3f">1</span> OF ∞`),
    zero: mk('zero', `0 <span style="color:#ff2e3f">G</span>`),
    tags: [['CRUST', 10.95, 'left', '#111'], ['MANTLE', 12.35, 'right', '#111'], ['3,000°C', 14.15, 'left', '#ff2e3f'], ['MANTLE', 28.6, 'right', '#111'], ['CRUST', 30.1, 'left', '#111']].map(([txt, tl, side, color], i) => {
      const d = document.createElement('div'); d.className = 'tag'; d.textContent = txt; d.style.color = color; d.style[side] = '40px'; st.appendChild(d); return { d, tl, up: tl < 27 }; }),
  };
  hud.garc = document.getElementById('garc'); hud.gneedle = document.getElementById('gneedle'); hud.gnum = document.getElementById('gnum'); hud.thand = document.getElementById('thand'); hud.tripn = document.getElementById('tripn');
}
const fade = (t, a, b, f = 0.25) => smooth(a, a + f, t) * (1 - smooth(b - f, b, t));
function updateHud(t) {
  const sp = speedKmh(t), k = Math.min(1, sp / 28400);
  hud.gauge.style.opacity = fade(t, 7.85, 23.7) + fade(t, 27.95, 30.95);
  hud.garc.setAttribute('stroke-dasharray', `${(k * 100).toFixed(1)} 100`);
  hud.gneedle.setAttribute('transform', `rotate(${(-90 + 180 * k + (k > 0.98 ? Math.sin(t * 40) * 2 : 0)).toFixed(1)} 240 160)`);
  hud.gnum.textContent = (Math.round(sp / 100) * 100).toLocaleString('en-US');
  hud.gauge.style.transform = `translateX(-50%) scale(${1 + (k > 0.99 && t < 23.7 ? 0.06 * Math.abs(Math.sin(t * 9)) : 0)})`;
  hud.timer.style.opacity = fade(t, 33.85, 36.6); hud.timer.style.transform = `translateX(-50%) scale(${0.6 + 0.4 * smooth(33.85, 34.15, t)})`;
  hud.thand.setAttribute('transform', `rotate(${(t * 720) % 360} 35 35)`);
  hud.trips.style.opacity = fade(t, 39.0, 45.85); hud.tripn.textContent = String(1 + Math.max(0, Math.floor((t - 38.45) / 1.3)));
  hud.zero.style.opacity = fade(t, 25.2, 27.65);
  for (const g of hud.tags) { const d = t - g.tl; const y = g.up ? 58 - d * 22 : 24 + d * 18; g.d.style.top = `${y}%`; g.d.style.opacity = smooth(-0.25, 0.05, d) * (1 - smooth(1.3, 1.7, d)) * (setAt(t) === 'C' ? 1 : 0); }
}

// ---------- per-frame ----------
export function update(t) {
  const s = setAt(t); const { scene } = ctx;
  for (const [k, g] of Object.entries(sets)) g.visible = k === s;
  if (s === 'A' || s === 'D') { scene.background = skyBg; scene.fog = scene.fog ?? null; if (!scene.fog || !scene.fog.isFog) scene.fog = new THREE.Fog('#bfe6ff', 28, 120); scene.fog.color.set('#bfe6ff'); scene.fog.near = 28; scene.fog.far = 120; }
  else if (s === 'B') { scene.background = spaceBg; scene.fog.near = 1e4; scene.fog.far = 2e4; }
  else if (s === 'C') { scene.background = new THREE.Color('#2a1a12'); scene.fog.color.set('#3a2416').lerp(new THREE.Color('#ff7a2a'), heat(t) * 0.5); scene.fog.near = 3; scene.fog.far = 16; }
  else { scene.background = new THREE.Color('#ffb24a'); scene.fog.near = 1e4; scene.fog.far = 2e4; }
  meadow.update(t);
  if (s === 'A') updateA(t); else if (s === 'B') updateB(t); else if (s === 'C') updateC(t); else if (s === 'D') updateD(t); else updateE(t);
  updateHud(t);
}

function updateA(t) {
  const m = man.A; let p;
  if (t < 45.85) {
    const br = Math.sin(t * 2.4) * 0.012;
    if (t < 3.0) {
      p = { ...POSE.peek, x: -0.98, y: 0.86 + br, face: t < 1.9 ? 'o' : 'smile', look: t < 1.9 ? [0.6, -0.8] : [0.3, 0.1], wind: [-1, 0.25, 0.1], flutter: 0.6, yaw: t < 1.9 ? 0.6 : 0.2, tilt: t < 1.9 ? -0.2 : 0 };
      if (t > 1.9) p = mixPose(p, { ...POSE.peek, lean: 0.25, x: -0.98, y: 0.87, yaw: 0.1 }, smooth(1.9, 2.4, t));
    } else if (t < 4.05) { p = mixPose({ ...POSE.peek, lean: 0.25, x: -0.98, y: 0.87, yaw: 0.1 }, { ...POSE.crouch, x: -0.98, y: 0.48, yaw: 0.4 }, smooth(3.1, 4.0, t)); p.face = 'smile'; p.look = [0.5, -0.3]; p.wind = [-1, 0.2, 0]; }
    else {
      const tj = t - 4.05, x = lerp(-0.98, 0, Math.min(1, tj / 0.45)); const y = tj < 0.5 ? 0.48 + 3.6 * tj - 7 * tj * tj : 0.53 - (tj - 0.5) * 2.4 - 9 * (tj - 0.5) ** 2;
      p = mixPose({ ...POSE.crouch }, tj < 0.35 ? POSE.jump : POSE.pencil, Math.max(smooth(4.05, 4.35, t), smooth(4.35, 4.6, t)));
      Object.assign(p, { x, y, face: 'o', look: [0, 0.8], wind: [0.1, 1, 0], flutter: 1.3, sag: 0, yaw: 0.3 });
    }
    p.f = 1; m.g.visible = t < 5.3;
  } else { // loop: he climbs back and peeks out of the hole
    const k = smooth(45.95, 46.8, t);
    p = { ...POSE.hang, x: 0, y: lerp(-1.9, -0.93, k) + Math.sin(t * 2) * 0.01, face: t < 46.7 ? 'flat' : 'smile', look: t < 46.6 ? [0.5, 0.2] : [0, 0], yaw: 0, wind: [-1, 0.1, 0.2], flutter: 0.4, f: 1 };
    m.g.visible = true;
  }
  m.pose(p, t);
}
function updateB(t) {
  updateEarth(core, t);
  let y = 7.9, prev = y, rot = Math.PI, trail = false;
  if (t < 12) { const tt = Math.max(0, t - 5.5); y = 7.9 - 0.45 * tt * tt; prev = 7.9 - 0.45 * Math.max(0, tt - 0.4) ** 2; trail = t > 5.8; }
  else if (t < 30) { const yy = (qq) => 3.2 * Math.cos(Math.min(1, Math.max(0, (qq - 18.95) / 4.05)) * Math.PI / 2); y = yy(t); prev = yy(t - 0.4); trail = t < 23.0; }
  else { const w = Math.PI * 2 / 2.6, yy = (qq) => -7.9 * Math.cos(w * Math.max(0, qq - 38.45)); y = yy(t); prev = yy(t - 0.35); trail = true; rot = y - prev < 0 ? Math.PI : 0; }
  mini.pose({ ...POSE.pencil, x: 0, y: y + (rot ? 0.2 : -0.2), z: 0.45, rot, f: 1, face: 'o', look: [0, 0], wind: [0, rot ? 1 : -1, 0], flutter: 0.6, sag: 0, helmet: t > 15.6, yaw: 0 }, t);
  miniRing.position.set(0, y, 0.45); miniRing.scale.setScalar(1 + 0.1 * Math.sin(t * 8));
  const lo = Math.min(y, prev), hi = Math.max(y, prev); miniTrail.visible = trail && hi - lo > 0.05; miniTrail.position.set(0, (lo + hi) / 2, 0.42); miniTrail.scale.y = Math.max(0.01, hi - lo);
  core.labels.forEach((l) => (l.visible = t < 21.0 || t > 38));
}
function updateC(t) {
  const sc = scrollAt(t), h = heat(t), v = speedKmh(t) / 28400;
  updateTunnel(THREE, tun, t, { scroll: sc, heat: h, v, rising: t > 27 });
  let p;
  if (t < 27) {
    const suit = smooth(15.4, 16.0, t);
    const fl = (s) => ({ aL: [2.2 + Math.sin(t * 17) * 0.7 * s, 0.6 + Math.sin(t * 13) * 0.5], aR: [-2.2 + Math.sin(t * 15 + 1) * 0.7 * s, -0.6 + Math.sin(t * 11) * 0.5], lL: [0.35 + Math.sin(t * 14 + 2) * 0.35 * s, 0.5 + Math.sin(t * 9) * 0.4], lR: [-0.35 + Math.sin(t * 16) * 0.35 * s, 0.4 + Math.sin(t * 12) * 0.4] });
    const base = { ...fl(1 - suit), rot: Math.PI + Math.sin(t * 3) * 0.08, face: h > 0.3 ? 'worry' : 'o', look: [0, -0.4], sweat: h > 0.45 && t < 15.6, wind: [0, -1, 0], flutter: 1.3, sag: 0, yaw: 0.15, y: 0.5 };
    const calm = { ...POSE.pencil, aR: [1.3, 1.7], aL: [0.25, 0.3], lL: [0.06, 0.05], lR: [-0.06, 0.1], rot: Math.sin(t * 2) * 0.05, face: 'smile', look: [0, 0], flutter: 1.0, sag: 0, thumb: t > 16.4, helmet: true, yaw: 0.15, y: -0.35 };
    p = suit < 1 ? mixPose(base, calm, suit) : calm; p.wind = [Math.sin(t) * 0.1, 1, 0.1]; p.helmet = t > 15.75; p.y += Math.sin(t * 5) * 0.03; p.x = Math.sin(t * 1.7) * 0.04;
  } else {
    const slow = smooth(28.0, 30.9, t);
    p = { ...POSE.pencil, aL: [lerp(2.95, 2.2, slow), 0.2], aR: [lerp(3.05, 1.4, slow), 0.3], rot: 0, face: slow > 0.6 ? 'flat' : 'smile', look: [0, 0.6], wind: [0, -1, 0.1], flutter: lerp(1.2, 0.2, slow), sag: lerp(0, 0.6, slow), helmet: true, x: 0, y: -0.45 + Math.sin(t * 4) * 0.03, yaw: 0.15 };
  }
  p.z = -0.4; p.f = 1; man.C.pose(p, t);
  updatePuffs(tun, t, 15.45);
}
function updateD(t) {
  updateBeach(sea, t);
  const m = man.D; let p;
  if (t < 31.3) m.g.visible = false;
  else {
    m.g.visible = true;
    if (t < 32.6) { const k = (t - 31.3) / 1.3, y = lerp(-3.2, -0.25, 1 - (1 - Math.min(1, k)) ** 2.2);
      p = { ...POSE.pencil, aL: [2.6, 0.2], aR: [2.5, 0.2], x: 0, y, face: 'o', look: [0.3, 0.4], wind: [0, -1, 0], flutter: 0.3, sag: 0.5, helmet: true, yaw: 0.2 };
      if (t > 32.15) p = mixPose(p, { ...POSE.hang, x: 0, y: -0.93 }, smooth(32.15, 32.6, t)); }
    else if (t < 37.25) { p = { ...POSE.hang, x: 0, y: -0.93 + Math.sin(t * 3) * 0.01, face: t < 33.8 ? 'smile' : t < 36.0 ? 'flat' : 'worry', look: [1, 0.2], yaw: 0.7, wind: [-1, 0.2, 0], flutter: 0.4, sag: 0.4, helmet: true };
      if (t > 34.4 && t < 35.4) p.aR = [2.18 + 0.45 * Math.sin((t - 34.4) * 18), 0.4]; }
    else { const s1 = smooth(37.25, 37.45, t), s2 = smooth(37.45, 37.65, t), tf = Math.max(0, t - 37.6);
      p = { ...POSE.hang, aR: [lerp(2.18, 2.9, s1), 0.2], aL: [lerp(-2.18, -2.8, s2), -0.2], x: 0, y: -0.93 - lerp(0, 0.15, s1) - 7 * tf * tf, face: 'o', look: [0, 0.6], wind: [0, 1, 0], flutter: 1, sag: 0, helmet: true, yaw: 0.2 }; }
    p.f = 1; m.pose(p, t);
  }
  const bx = 1.33; let b2 = { ...POSE.sit, x: bx, y: 0.47, z: -0.25, f: -1, face: 'smile', look: [-0.3, 0], yaw: -0.5 };
  if (t > 31.9 && t < 33.6) b2 = mixPose(b2, { ...POSE.sit, lean: 0.15, aL: [1.2, 0.6], aR: [1.4, 0.5], x: bx, y: 0.47, z: -0.25, f: -1, yaw: -0.5 }, smooth(31.9, 32.2, t) * (1 - smooth(33.3, 33.6, t)));
  if (t > 31.9) { b2.face = t < 33.6 ? 'o' : 'flat'; b2.look = [-0.8, 0]; }
  b2.glassesUp = t > 34.0 && t < 37.9; if (t > 33.85 && t < 34.3) b2.aL = [lerp(2.7, 3.3, smooth(33.85, 34.1, t)), lerp(2.3, 1.9, smooth(33.85, 34.1, t))];
  if (t > 37.75) { b2.aL = [3.0 + 0.35 * Math.sin(t * 16), 0.3]; b2.face = 'smile'; }
  beach.pose(b2, t);
}
function updateE(t) {
  const k = smooth(23.7, 27.6, t);
  man.E.pose({ ...POSE.float, aL: [1.9 + Math.sin(t * 1.3) * 0.25, 0.5 + Math.sin(t * 1.7) * 0.2], aR: [-1.9 + Math.sin(t * 1.1) * 0.25, -0.5], lL: [0.55 + Math.sin(t * 1.4) * 0.15, 0.3], lR: [-0.55 + Math.sin(t * 1.2 + 1) * 0.15, -0.3],
    x: 0, y: -0.35 + Math.sin(t * 1.6) * 0.06, z: 0, rot: Math.sin(t * 0.7) * 0.25 + k * 0.5, face: t < 25.2 ? 'o' : 'smile', look: [Math.sin(t * 2) * 0.6, 0.2], wind: [Math.sin(t * 0.9), Math.cos(t * 0.7) * 0.5 + 0.3, 0.3], flutter: 0.35, sag: -0.05, helmet: true, f: 1, yaw: 0.2 }, t);
  updateCoreChamber(core, t);
}
