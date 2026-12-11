// L11 smooth motion kit. Everything is a pure function of t (parallel render seeks frames out of order).
// Springs: analytic step responses superposed over keyframes, so poses/values ease in with natural
// acceleration, overshoot a touch and settle (follow-through) instead of linear/smoothstep snapping.
//   track([[0, 0], [1, 5], [2, 3]], t)                 numbers / arrays / objects
//   poseTrack([[0, STAND], [1.2, (t) => walk(t*7)], [3, POSE_B]], t)   poses or pose functions, spring crossfade
//   secondary((tt) => pose(tt), t)                      overlap/drag: head, forearms, hands trail the body
//   moveAlong(t, pts, { speed, t0, gait })              path locomotion: no foot skate, accel/decel, smooth turning
//   ACT.wave(u) / ACT.jump(u) / ...                      acting library with anticipation -> action -> follow-through
import { STAND, walk, run, plant, ease, walkStride } from './motion.js';
import { POSE } from './stickman.js';
const TAU = Math.PI * 2;
// hand shapes: [index, middle, ring, pinky curl 0..1, thumb (-1 out/up .. 1 tucked), spread] — numeric so they spring-blend
export const HAND = { relax: [0.32, 0.4, 0.46, 0.52, 0.15, 0.06], open: [0.04, 0.03, 0.05, 0.08, -0.25, 0.35], fist: [1, 1, 1, 1, 0.9, 0], point: [0, 1, 1, 1, 0.75, 0],
  thumb: [1, 1, 1, 1, -1, 0], grip: [0.68, 0.74, 0.8, 0.86, 0.55, 0.02], peace: [0, 0, 1, 1, 0.9, 0.32], claw: [0.55, 0.6, 0.62, 0.66, 0.3, 0.4] };
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
// ---------- springs ----------
// step response of a damped spring: 0 for t<0 -> 1. w = stiffness (rad/s), z = damping ratio (<1 overshoots)
export function springStep(t, w = 12, z = 0.7) {
  if (t <= 0) return 0;
  if (z >= 1) { const e = Math.exp(-w * t); return 1 - (1 + w * t) * e; }
  const wd = w * Math.sqrt(1 - z * z), e = Math.exp(-z * w * t);
  return 1 - e * (Math.cos(wd * t) + (z / Math.sqrt(1 - z * z)) * Math.sin(wd * t));
}
// generic weighted sum of numbers / arrays / plain objects (strings & bools from the heaviest entry)
export function wsum(list, ws) {
  let hi = 0; ws.forEach((w, i) => { if (w > ws[hi]) hi = i; });
  const a = list[hi];
  if (typeof a === 'number') { let s = 0; list.forEach((v, i) => (s += (typeof v === 'number' ? v : a) * ws[i])); return s; }
  if (Array.isArray(a)) { const n = Math.max(...list.map((v) => (Array.isArray(v) ? v.length : 0)));
    return Array.from({ length: n }, (_, k) => { const col = list.map((v) => (Array.isArray(v) ? v[k] ?? (k === 3 ? v[2] : undefined) : undefined));
      const ref = col.find((x) => x !== undefined) ?? 0; return typeof ref === 'number' ? wsum(col.map((x) => x ?? 0), ws) : ref; }); }
  if (a && typeof a === 'object' && !a.isVector3) { const o = {}; const keys = new Set(list.flatMap((v) => (v && typeof v === 'object' ? Object.keys(v) : [])));
    for (const key of keys) { const col = list.map((v) => v?.[key]); const ref = col[hi] ?? col.find((x) => x !== undefined);
      if (typeof ref === 'number' || Array.isArray(ref) || (ref && typeof ref === 'object')) o[key] = wsum(col.map((x) => x ?? DEF[key] ?? ref), ws); else o[key] = ref; }
    return o; }
  return a;
}
const DEF = { palmL: 0, palmR: 0, curlL: 0.35, curlR: 0.35, lean: 0, twist: 0, hip: 0, roll: 0, turn: 0, cock: 0, tilt: 0, rot: 0, squash: 0, x: 0, z: 0 };
// value track: v0 + sum (v_i - v_{i-1}) * spring(t - t_i). Keys: [t, value, {w, z}?]
export function track(keys, t, { w = 10, z = 0.72 } = {}) {
  const c = keys.map((k, i) => (i === 0 ? 1 : springStep(t - k[0], k[2]?.w ?? w, k[2]?.z ?? z)));
  const ws = c.map((ci, i) => ci - (c[i + 1] ?? 0)); return wsum(keys.map((k) => k[1]), ws);
}
// pose track: keys [t, pose | (t) => pose, {w, z}?]. Functions are evaluated at t (so a walk keeps cycling while it fades in).
export function poseTrack(keys, t, { w = 9, z = 0.78 } = {}) {
  const c = keys.map((k, i) => (i === 0 ? 1 : springStep(t - k[0], k[2]?.w ?? w, k[2]?.z ?? z)));
  const list = [], ws = [];
  keys.forEach((k, i) => { const wt = c[i] - (c[i + 1] ?? 0); if (Math.abs(wt) < 2e-3) return; list.push(typeof k[1] === 'function' ? k[1](t, t - k[0]) : k[1]); ws.push(wt); });
  const s = ws.reduce((a, b) => a + b, 0); return wsum(list, ws.map((x) => x / s));
}
// ---------- overlap / follow-through ----------
// distal parts trail the body: samples the pose a little in the past for head, forearms and hands (FIR drag).
export function secondary(fn, t, { head = 0.09, fore = 0.06, hand = 0.08 } = {}) {
  const p = fn(t); const back = (d) => { const a = fn(t - d * 0.5), b = fn(t - d); return [a, b]; };
  const [h1, h2] = back(head), [f1, f2] = back(fore), [g1, g2] = back(hand);
  const mix3 = (x, y, z) => (typeof x === 'number' ? x * 0.45 + (y ?? x) * 0.35 + (z ?? x) * 0.2 : x);
  for (const k of ['tilt', 'cock', 'turn', 'yaw']) if (typeof p[k] === 'number') p[k] = mix3(p[k], h1[k], h2[k]);
  for (const k of ['aL', 'aR']) if (p[k] && f1[k] && f2[k]) { p[k] = p[k].slice(); p[k][1] = mix3(p[k][1], f1[k][1], f2[k][1]); if (p[k][3] !== undefined) p[k][3] = mix3(p[k][3], f1[k][3], f2[k][3]); }
  for (const k of ['curlL', 'curlR']) if (typeof p[k] === 'number') p[k] = mix3(p[k], g1[k], g2[k]);
  return p;
}
// ---------- easing helpers ----------
export const E = {
  inOut: (x) => { x = cl(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; },
  outBack: (x, s = 1.70158) => { x = cl(x); const c = s + 1; return 1 + c * (x - 1) ** 3 + s * (x - 1) ** 2; },
  outElastic: (x) => { x = cl(x); return x === 0 || x === 1 ? x : 2 ** (-10 * x) * Math.sin((x * 10 - 0.75) * (TAU / 3)) + 1; },
  // anticipation: dips to -a first, then overshoots and settles at 1
  antic: (x, a = 0.12) => { x = cl(x); return x < 0.25 ? -a * Math.sin((x / 0.25) * Math.PI * 0.5) : -a + (1 + a) * E.outBack((x - 0.25) / 0.75, 1.2); },
};
// envelope: 0 -> 1 (spring in at t0) -> 0 (spring out at t1)
export const env = (u, a = 0, b = 1e9, w = 11, z = 0.75) => springStep(u - a, w, z) - springStep(u - b, w, z);
// ---------- acting library (u = seconds since the action started; pure) ----------
const S = () => ({ ...STAND, handL: HAND.relax, handR: HAND.relax });
export const ACT = {
  idleHD(t, o = {}) { const s = o.seed ?? 0, br = Math.sin(t * 1.9 + s), sh = Math.sin(t * 0.37 + s * 3) * 0.6 + Math.sin(t * 0.23 + s) * 0.4;
    return plant({ ...S(), lL: [0.05 + 0.04 * sh, 0.05 + 0.12 * Math.max(0, sh), 0.05], lR: [-0.05 + 0.04 * sh, 0.05 + 0.12 * Math.max(0, -sh), 0.05],
      aL: [0.06 + 0.02 * br, 0.16 + 0.03 * br, 0.08], aR: [-0.05 + 0.02 * br, 0.15 + 0.03 * br, 0.08], roll: 0.05 * sh, hip: 0.05 * sh, lean: 0.02 + 0.012 * br,
      tilt: -0.012 * br, turn: 0.15 * Math.sin(t * 0.31 + s * 9), squash: 0.006 * br, curlL: 0.35, curlR: 0.35 }, 0.003 * br); },
  wave(u, o = {}) { const k = env(u, 0, o.dur ?? 2.2, 10, 0.7), w = Math.sin((u - 0.35) * 9) * cl((u - 0.3) * 4);
    const p = ACT.idleHD(u, o); const A = o.side === 'L' ? 'L' : 'R'; p['a' + A] = [1.85 * k + 0.05, (0.8 + 0.3 * w) * k + 0.15, 0.5 * k + 0.08, 0.35 * k]; p['hand' + A] = HAND.open; p['palm' + A] = 1.5 * k;
    p.roll = -0.06 * k; p.tilt = -0.06 * k + 0.04 * w * k; p.cock = 0.08 * k; return p; },
  point(u, o = {}) { const k = springStep(u, 13, 0.6) - springStep(u - (o.dur ?? 1e9), 10, 0.8); const up = o.up ?? 0.2;
    const p = ACT.idleHD(u, o); p.aR = [lerp(-0.05, 1.5 + up, k), lerp(0.15, 0.05, k), 0.08, 0.08]; p.handR = k > 0.3 ? HAND.point : HAND.relax; p.lean = 0.02 + 0.1 * k; p.tilt = -up * 0.4 * k; return p; },
  // jump: crouch (anticipation) -> launch -> tuck in air -> land with squash -> settle. h = height (m), dur air time
  jump(u, o = {}) { const h = o.h ?? 0.6, A = 0.28, air = o.air ?? 0.55, L = A + air;
    const p = { ...S(), handL: HAND.open, handR: HAND.open }; let lift = 0, sq = 0;
    if (u < A) { const k = E.inOut(u / A); sq = -0.12 * k; Object.assign(p, { lean: 0.35 * k, aL: [-0.9 * k, 0.4 * k, 0.15], aR: [-1.0 * k, 0.45 * k, 0.15], lL: [0.9 * k, 1.6 * k, 0.06], lR: [0.85 * k, 1.55 * k, 0.06], tilt: 0.15 * k }); }
    else if (u < L) { const k = (u - A) / air; lift = h * 4 * k * (1 - k); const st = cl(1 - k * 4); sq = 0.12 * st - 0.04 * (1 - st);
      const tk = Math.sin(Math.PI * k); Object.assign(p, { lean: -0.05 + 0.1 * tk, aL: [2.7 - 0.6 * k, 0.25 + 0.3 * tk, 0.45], aR: [2.8 - 0.6 * k, 0.25 + 0.3 * tk, 0.45], lL: [0.3 + 0.6 * tk, 0.4 + 1.2 * tk, 0.08], lR: [0.2 + 0.5 * tk, 0.3 + 1.1 * tk, 0.08], tilt: -0.2 * tk }); }
    else { const v = u - L, k = Math.exp(-v * 7) * Math.cos(v * 9); const d = cl(k); sq = -0.16 * k; Object.assign(p, { lean: 0.3 * d, aL: [0.6 * d + 0.06, 0.4 * d + 0.15, 0.3 * d + 0.06], aR: [0.7 * d - 0.05, 0.45 * d + 0.15, 0.3 * d + 0.06], lL: [0.75 * d + 0.05, 1.4 * d + 0.05, 0.05], lR: [0.7 * d - 0.05, 1.35 * d + 0.05, 0.05], tilt: 0.1 * d }); }
    p.squash = sq; return plant(p, lift); },
  shrug(u, o = {}) { const k = env(u, 0, o.dur ?? 1.2, 12, 0.6); const p = ACT.idleHD(u, o);
    p.aL = [0.35 * k + 0.06, 1.9 * k + 0.15, 0.55 * k + 0.08, 0.1]; p.aR = [0.35 * k - 0.05, 1.9 * k + 0.15, 0.55 * k + 0.08, 0.1]; p.palmL = p.palmR = 1.6 * k; p.handL = p.handR = HAND.open; p.cock = 0.16 * k; p.squash = -0.02 * k; p.tilt = 0.05 * k; return p; },
  facepalm(u, o = {}) { const k = springStep(u, 9, 0.8) - springStep(u - (o.dur ?? 1e9), 9, 0.8); const p = ACT.idleHD(u, o);
    p.aR = [2.15 * k, 2.35 * k + 0.15, 0.05, -0.12 * k]; p.handR = HAND.open; p.palmR = -0.3 * k; p.tilt = 0.32 * k; p.lean = 0.12 * k; p.roll = 0.05 * Math.sin(u * 3) * k; return p; },
  think(t, o = {}) { const p = ACT.idleHD(t, o); const tap = Math.max(0, Math.sin(t * 7)) ** 4 * 0.12;
    p.aR = [1.85, 2.35 + tap, 0.04, -0.15]; p.handR = HAND.point; p.palmR = 0.4; p.aL = [0.55, 1.65, 0.12, 0.12]; p.handL = HAND.grip; p.tilt = -0.1; p.cock = 0.12; return p; },
  laugh(t, o = {}) { const b = Math.abs(Math.sin(t * 11 + (o.seed ?? 0))); const p = ACT.idleHD(t, o);
    p.lean = -0.18 + 0.06 * b; p.tilt = -0.3 + 0.08 * b; p.squash = 0.02 * b; p.aL = [0.55 + 0.1 * b, 1.7, 0.2, 0.05]; p.aR = [0.5 + 0.1 * b, 1.7, 0.2, 0.05]; p.handL = p.handR = HAND.fist; p.roll = 0.03 * Math.sin(t * 5); return p; },
  cry(t, o = {}) { const sob = Math.max(0, Math.sin(t * 6.5)) ** 3; const p = ACT.idleHD(t, o);
    p.lean = 0.2 + 0.04 * sob; p.tilt = 0.32 + 0.05 * sob; p.squash = -0.025 * sob; p.aL = [1.85, 2.45, 0.08, -0.25]; p.aR = [1.85, 2.45, 0.08, -0.25]; p.handL = p.handR = HAND.open; p.palmL = p.palmR = -0.4; return p; },
  nod(u, n = 2) { const k = u < n * 0.4 ? Math.sin(u / 0.4 * Math.PI) ** 2 : 0; return { tilt: 0.18 * k }; },
  shake(u, n = 2) { const k = u < n * 0.35 ? Math.sin(u / 0.35 * Math.PI) : 0; return { turn: 0.35 * k * Math.exp(-u * 0.8) }; },
  punch(u, o = {}) { const A = 0.22, H = 0.12; const p = ACT.idleHD(u, o); p.handR = p.handL = HAND.fist; p.lean = 0.05; p.aL = [1.2, 2.0, 0.1, 0.1];
    if (u < A) { const k = E.inOut(u / A); p.aR = [0.6 - 0.4 * k, 1.9 + 0.5 * k, 0.1, 0.1]; p.twist = 0.35 * k; p.lean = -0.05 * k; }
    else if (u < A + H) { const k = E.outBack((u - A) / H, 2); p.aR = [0.2 + 1.35 * k, 2.4 - 2.35 * k, 0.1, 0.1]; p.twist = 0.35 - 0.8 * k; p.lean = 0.2 * k; p.lL = [0.35 * k, 0.2, 0.06]; p.lR = [-0.3 * k, 0.1, 0.06]; }
    else { const k = Math.exp(-(u - A - H) * 5); p.aR = [lerp(0.8, 1.55, k), lerp(1.8, 0.05, k), 0.1, 0.1]; p.twist = -0.45 * k; p.lean = 0.2 * k + 0.04; p.lL = [0.35 * k, 0.2, 0.06]; p.lR = [-0.3 * k, 0.1, 0.06]; }
    return plant(p); },
  celebrate(t, o = {}) { const b = Math.sin(t * 8 + (o.seed ?? 0)), up = Math.max(0, b); const q = Math.sin(t * 10);
    return plant({ ...S(), handL: HAND.fist, handR: HAND.fist, aR: [2.55 + 0.35 * q, 0.55 - 0.45 * q, 0.25], aL: [2.45 - 0.3 * q, 0.5 + 0.4 * q, 0.3], lL: [0.12, 0.2 + 0.5 * up, 0.06], lR: [-0.08, 0.2 + 0.5 * up, 0.06], lean: -0.06, tilt: -0.2 - 0.08 * up, squash: 0.05 * up - 0.03 * (1 - up) }, 0.16 * up * up); },
  fall(u) { const k = E.inOut(u / 0.55), g = cl((u - 0.45) / 0.2); const p = { ...S(), handL: HAND.open, handR: HAND.open };
    Object.assign(p, { rot: 1.45 * k, lean: -0.2 * k, aL: [1.8 * k, 0.4, 0.6 * k], aR: [2.1 * k, 0.3, 0.6 * k], lL: [0.6 * k, 0.3 * k, 0.1], lR: [0.9 * k, 0.6 * k, 0.1], tilt: -0.4 * k + 0.25 * g, squash: -0.08 * g * Math.exp(-(u - 0.6) * 8) });
    p.y = lerp(0.9, 0.14, k); return p; },
  sneak(ph, o = {}) { const p = walk(ph, 0.55, o); p.lean = 0.32; p.aL = [0.9 + 0.2 * Math.sin(ph), 1.5, 0.15]; p.aR = [0.8 - 0.2 * Math.sin(ph), 1.6, 0.15]; p.lL[1] += 0.45; p.lR[1] += 0.45; p.handL = p.handR = HAND.claw; p.tilt = -0.2; return plant(p); },
  skip(ph, o = {}) { const p = walk(ph, 1.1, o); const hop = Math.max(0, Math.sin(ph * 2)) ** 2 * 0.1; p.aL = p.aL.map((v, i) => (i === 0 ? v * 2.2 + 0.3 : v)); p.aR = p.aR.map((v, i) => (i === 0 ? v * 2.2 + 0.3 : v)); p.tilt = -0.1; p.handL = p.handR = HAND.open; return plant(p, hop); },
  tiredWalk(ph, o = {}) { const p = walk(ph, 0.6, { ...o, sw: 0.4 }); p.lean = 0.25; p.tilt = 0.35; p.aL[1] = 0.05; p.aR[1] = 0.05; p.roll = 0.08 * Math.sin(ph); p.squash = -0.02; return plant(p); },
  lookAround(t, o = {}) { const p = ACT.idleHD(t, o); const k = Math.sin(t * 1.6), j = Math.sign(k) * Math.abs(k) ** 0.4; p.turn = 0.7 * j; p.twist = 0.15 * j; p.tilt = -0.05; return p; },
  // beat gestures while talking: hands lift and drop on stressed words (beat from emote.speak)
  talkGesture(t, beat = 0, o = {}) { const p = ACT.idleHD(t, o); const g = 0.5 + 0.5 * Math.sin(t * 2.3 + (o.seed ?? 0));
    p.aR = [0.7 + 0.25 * g + 0.25 * beat, 1.35 - 0.3 * beat, 0.2, 0.12]; p.aL = [0.5 + 0.2 * (1 - g), 1.25, 0.18, 0.12]; p.handR = HAND.open; p.handL = HAND.relax; p.palmR = 1.1; p.palmL = 0.8; p.cock = 0.06 * Math.sin(t * 1.7); p.tilt = -0.05 * beat; return p; },
};
// ---------- path locomotion ----------
// pts: [[x,z],...] polyline. Distance follows an accel/decel profile; gait phase is locked to distance (no foot skate);
// gait amplitude scales with speed so start/stop blends idle <-> walk; heading eases toward the path tangent.
export function moveAlong(t, pts, { speed = 1.25, t0 = 0, acc = 0.6, gait = 'walk', seed = 0 } = {}) {
  const seg = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); tot += l; }
  const Tm = tot / speed + acc; const u = t - t0;
  // smooth distance: integral of a velocity that ramps 0 -> speed over `acc` s and back to 0 at the end
  const dist = (x) => { if (x <= 0) return 0; if (x >= Tm) return tot; const r = (y) => (y <= 0 ? 0 : y >= acc ? y - acc / 2 : y * y / (2 * acc));
    return Math.min(tot, speed * (r(x) - r(x - (Tm - acc)))); };
  const s = dist(u), v = (dist(u + 0.02) - dist(u - 0.02)) / 0.04;
  const at = (d) => { let a = cl(d, 0, tot); for (let i = 0; i < seg.length; i++) { if (a <= seg[i] || i === seg.length - 1) { const k = seg[i] ? a / seg[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)]; } a -= seg[i]; } return pts[0]; };
  const [x, z] = at(s); const ahead = at(s + 0.45), behind = at(s - 0.45); const yaw = Math.atan2(ahead[0] - behind[0], ahead[1] - behind[1]);
  const isRun = gait === 'run', stride = isRun ? 2.3 : walkStride(1); const ph = (s / stride) * TAU;
  const a = cl(v / speed); const moving = isRun ? run(ph, Math.max(0.35, a), { seed }) : walk(ph, Math.max(0.3, a), { seed });
  const still = ACT.idleHD(t, { seed }); const pose = wsum([still, moving], [1 - a, a]); pose.handL = pose.handR = HAND.relax; pose.curlL = pose.curlR = 0.35;
  return { x, z, yaw, pose: plant(pose), speed: v, done: s >= tot - 1e-3 };
}
export { STAND, POSE, plant };
