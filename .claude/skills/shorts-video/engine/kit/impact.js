// Impact kit (L13, from viral stick-fight practice: Alan Becker-style pose-to-pose hits). All pure functions of t.
// Rule of thumb (24 fps): wind-up 4-6 f, strike 1-2 f, hold on contact 3-4 f, recovery 6-8 f. The hit is a blink;
// anticipation + recovery sell it. On contact: hit-stop + 1-2 frame flash + short low-frequency shake + ground ring.

// Strike timing envelope. Returns { ph: 'ant'|'hit'|'hold'|'rec'|'rest', k } with k 0..1 inside the phase.
export const STRIKE = { ant: 0.2, hit: 0.06, hold: 0.14, rec: 0.3 };
export function strike(u, o = {}) { const s = { ...STRIKE, ...o }; let a = 0;
  for (const ph of ['ant', 'hit', 'hold', 'rec']) { if (u < a + s[ph]) return { ph, k: Math.max(0, (u - a) / s[ph]) }; a += s[ph]; }
  return { ph: 'rest', k: 1 }; }

// Hit-stop that keeps sync: animation time freezes for `hold` s at each hit, then catches up over `catchUp` s
// (so voice/captions never drift). Feed the result to poses/props, not to the camera.
export function hitStop(t, hits, { hold = 0.08, catchUp = 0.25 } = {}) { let w = t;
  for (const h of hits) { const d = t - h; if (d <= 0) continue;
    if (d < hold) w -= d; else if (d < hold + catchUp) { const k = (d - hold) / catchUp; w -= hold * (1 - k * k * (3 - 2 * k)); } }
  return w; }

// Decaying camera shake. Low frequency (<= 12 Hz) on purpose: high-frequency jitter ghosts under subframe motion blur.
const hs = (x) => { const s = Math.sin(x * 127.1) * 43758.5453; return s - Math.floor(s); };
const noise = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hs(i) * (1 - u) + hs(i + 1) * u - 0.5; };
export function shake(camera, t, hits, { amp = 0.05, dur = 0.35, freq = 9, roll = 0.012 } = {}) { let e = 0;
  for (const h of hits) { const [ht, s = 1] = Array.isArray(h) ? h : [h, 1]; const d = t - ht; if (d >= 0 && d < dur) e = Math.max(e, s * (1 - d / dur) ** 2); }
  if (e <= 0) return 0; const f = t * freq;
  camera.translateX(noise(f) * amp * e * 2); camera.translateY(noise(f + 31.7) * amp * e * 2); camera.rotateZ(noise(f + 77.3) * roll * e * 2); return e; }

// Contact flash: a camera-attached quad (no outline, no depth). Call flash.update(t, hits).
export function makeFlash(T, camera, { color = '#ffffff', dur = 0.07, max = 0.55 } = {}) {
  const m = new T.Mesh(new T.PlaneGeometry(4, 4), new T.MeshBasicMaterial({ color, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false }));
  m.material.userData.outlineParameters = { visible: false }; m.renderOrder = 999; m.position.z = -0.2; m.frustumCulled = false; camera.add(m);
  if (!camera.parent) console.warn('makeFlash: add the camera to the scene so its children render');
  return { mesh: m, update(t, hits) { let o = 0; for (const h of hits) { const d = t - h; if (d >= 0 && d < dur) o = Math.max(o, max * (1 - d / dur)); } m.visible = o > 0.01; m.material.opacity = o; } };
}

// Ground shock ring at a landing/impact point (lies on the ground, never floats). ring.update(t).
export function makeRing(T, scene, x, y, z, t0, { r = 1.4, dur = 0.45, color = '#ffffff' } = {}) {
  const m = new T.Mesh(new T.RingGeometry(0.8, 1, 40), new T.MeshBasicMaterial({ color, transparent: true, opacity: 0, depthWrite: false }));
  m.material.userData.outlineParameters = { visible: false }; m.rotation.x = -Math.PI / 2; m.position.set(x, y + 0.02, z); scene.add(m);
  return { mesh: m, update(t) { const k = (t - t0) / dur; m.visible = k >= 0 && k < 1; if (!m.visible) return; const e = 1 - (1 - k) ** 3;
    m.scale.setScalar(0.2 + r * e); m.material.opacity = 0.7 * (1 - k); } };
}
