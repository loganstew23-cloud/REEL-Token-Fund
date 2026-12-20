// Realistic stick-man motion for stickman.pose (body frame f=1). Gaits are foot-locked: the pelvis height is solved so the
// stance foot sits on the ground, which gives the natural double-dip bob for free. Every helper takes a person seed `o`
// ({amp, speed, sw, lag, bias}) so a crowd never moves in lockstep. All angles in radians.
import { POSE, mixPose } from './stickman.js';
export { mixPose };
const TAU = Math.PI * 2, ANK = 0.06;
const wrap = (u) => ((u % 1) + 1) % 1;
const bump = (u, c, w) => { let d = wrap(u - c); if (d > 0.5) d -= 1; return Math.exp(-(d * d) / (2 * w * w)); };
const clamp01 = (x) => Math.max(0, Math.min(1, x));
export const ease = (a, b, t) => { const x = clamp01((t - a) / (b - a)); return x * x * (3 - 2 * x); };
// ankle height under the pelvis for a leg [swing, knee]
const ankY = (l) => -Math.cos(l[0]) * 0.42 - Math.cos(l[0] - l[1]) * 0.42;
export const plant = (p, lift = 0) => { p.y = ANK - Math.min(ankY(p.lL), ankY(p.lR)) + lift; return p; };
// tiny deterministic noise for idle life
const nz = (t, s) => Math.sin(t * 1.7 + s * 3.1) * 0.6 + Math.sin(t * 0.63 + s * 7.7) * 0.4;

export const STAND = { ...POSE.stand, aL: [0.08, 0.14, 0.06], aR: [-0.06, 0.12, 0.06], lL: [0.05, 0.05, 0.04], lR: [-0.05, 0.05, 0.04], y: 0.9, lean: 0.02 };

// stride length (m) of one full walk cycle at amp a: use speed = stride * phaseRate / TAU to avoid foot skate
export const walkStride = (a = 1) => 2 * 0.84 * Math.sin(0.4 * a) * 2;
export function walk(ph, a = 1, o = {}) {
  const u = wrap(ph / TAU), sw = o.sw ?? 1, lag = o.lag ?? 0.07;
  const leg = (v) => [0.04 + 0.4 * a * Math.cos(v * TAU) + 0.04 * a * Math.cos(2 * v * TAU),
    0.04 + a * (0.2 * bump(v, 0.12, 0.06) + 1.05 * bump(v, 0.7, 0.11)), 0.03];
  const arm = (v) => { const s = -0.34 * a * sw * Math.cos((v - lag) * TAU); return [s + (o.bias ?? 0.03), 0.18 + 0.32 * Math.max(0, s / (0.34 * a * sw || 1)) * a + 0.05 * Math.sin((v - lag - 0.1) * TAU), 0.07]; };
  const p = { ...POSE.stand, lL: leg(u), lR: leg(u + 0.5), aL: arm(u + 0.5), aR: arm(u),
    lean: 0.05 * a + (o.lean ?? 0), twist: -0.16 * a * Math.cos(u * TAU), hip: 0.1 * a * Math.cos(u * TAU),
    roll: 0.05 * a * Math.sin(u * TAU), tilt: 0.04 * a + 0.025 * a * Math.cos(2 * u * TAU), cock: -0.03 * a * Math.sin(u * TAU) };
  return plant(p);
}
// run: 35% stance, flight phases lift the pelvis, pumping arms with tight elbows, deep forward lean
export function run(ph, a = 1, o = {}) {
  const u = wrap(ph / TAU), sw = o.sw ?? 1;
  const leg = (v) => [0.22 * a + 0.78 * a * Math.cos(v * TAU) + 0.12 * a * Math.sin(v * TAU),
    0.12 + a * (0.42 * bump(v, 0.1, 0.06) + 1.85 * bump(v, 0.62, 0.13)), 0.02];
  const arm = (v) => { const s = Math.cos(v * TAU); return [0.25 + 0.85 * a * sw * -s, 1.35 + 0.45 * Math.max(0, -s) - 0.25 * Math.max(0, s), 0.12]; };
  const p = { ...POSE.stand, lL: leg(u), lR: leg(u + 0.5), aL: arm(u + 0.5), aR: arm(u),
    lean: 0.26 * a + (o.lean ?? 0), twist: -0.24 * a * Math.cos(u * TAU), hip: 0.13 * a * Math.cos(u * TAU),
    roll: 0.06 * a * Math.sin(u * TAU), tilt: 0.2 * a + 0.05 * Math.cos(2 * u * TAU), cock: -0.05 * a * Math.sin(u * TAU) };
  const fl = Math.max(0, Math.sin(2 * (u - 0.2) * TAU)); // two flight windows per cycle
  return plant(p, 0.07 * a * fl * fl);
}
// panic run: legs sprint, arms flail overhead out of sync, head thrown back
export function panicRun(ph, a = 1, o = {}) {
  const p = run(ph, a, o), s = o.seed ?? 0, w = ph * 0.9 + s;
  p.aL = [2.35 + 0.35 * Math.sin(w * 1.3), 0.35 + 0.35 * Math.sin(w * 2.1 + 1), 0.35 + 0.2 * Math.sin(w * 1.7)];
  p.aR = [2.45 + 0.35 * Math.sin(w * 1.1 + 2), 0.35 + 0.35 * Math.sin(w * 1.9 + 3), 0.35 + 0.2 * Math.sin(w * 1.5 + 1)];
  p.lean = 0.16 * a; p.tilt = -0.15 + 0.08 * Math.sin(ph * 2); p.twist *= 0.5; return p;
}
// idle: breathing, slow weight shift to one hip, arms hang with breath, small drifting look
export function idle(t, o = {}) {
  const s = o.seed ?? 0, br = Math.sin(t * (1.9 + (s % 1) * 0.5) + s), sh = nz(t * 0.35, s);
  const p = { ...STAND, lL: [0.05 + 0.04 * sh, 0.05 + 0.12 * Math.max(0, sh), 0.05], lR: [-0.05 + 0.04 * sh, 0.05 + 0.12 * Math.max(0, -sh), 0.05],
    aL: [0.06 + 0.02 * br, 0.14 + 0.03 * br, 0.07 + 0.015 * br], aR: [-0.05 + 0.02 * br, 0.13 + 0.03 * br, 0.07 + 0.015 * br],
    roll: 0.05 * sh, hip: 0.05 * sh, lean: 0.02 + 0.012 * br, tilt: -0.012 * br + 0.03 * nz(t * 0.5, s + 3), turn: 0.18 * nz(t * 0.3, s + 9) * (o.look ?? 1) };
  return plant(p, 0.004 * br);
}
// startle: a hop back, arms fly up and out, head snaps back; k 0..1 envelope, u = seconds since trigger
export function startle(u, o = {}) {
  const hop = Math.max(0, Math.sin(Math.min(u * 7, Math.PI))) * 0.12, k = ease(0, 0.12, u);
  const p = { ...STAND, lean: -0.32 * k, aL: [1.5 * k, 1.55 * k, 0.45 * k], aR: [1.6 * k, 1.6 * k, 0.45 * k], lL: [0.35 * k, 0.5 * k, 0.12], lR: [-0.25 * k, 0.2 * k, 0.12],
    tilt: -0.25 * k, turn: (o.turn ?? 0) * k };
  return plant(p, hop);
}
// cower: crouch, arms wrapped over head, trembling
export function cower(t, k = 1, o = {}) {
  const tr = Math.sin(t * 38 + (o.seed ?? 0)) * 0.03 * k;
  return plant({ ...STAND, lean: 0.5 * k, aL: [2.4 * k + tr, 2.3 * k, 0.5 * k, 0.2], aR: [2.5 * k - tr, 2.3 * k, 0.5 * k, 0.2], lL: [0.9 * k, 1.5 * k, 0.12], lR: [0.75 * k, 1.4 * k, 0.12], tilt: 0.35 * k + tr, roll: tr });
}
// cheer styles: 0 arms-up V jumps, 1 fist pump, 2 clap overhead, 3 wave one arm; each with own bounce timing
export function cheer(t, style = 0, o = {}) {
  const s = o.seed ?? 0, r = o.rate ?? 1, b = Math.sin(t * 8.5 * r + s), up = Math.max(0, b);
  const p = { ...STAND, lL: [0.08, 0.2 + 0.45 * up, 0.06], lR: [-0.08, 0.2 + 0.45 * up, 0.06], lean: -0.06, tilt: -0.18 - 0.08 * up };
  if (style === 0) { p.aL = [2.75 + 0.15 * b, 0.15, 0.55 + 0.1 * b]; p.aR = [2.8 - 0.15 * b, 0.15, 0.55 + 0.1 * b]; }
  else if (style === 1) { const q = Math.sin(t * 10 * r + s); p.aR = [2.5 + 0.45 * q, 0.6 - 0.5 * q, 0.2]; p.aL = [0.3, 1.4, 0.2]; p.roll = 0.08; }
  else if (style === 2) { const c = Math.abs(Math.sin(t * 6 * r + s)); p.aL = [2.85, 0.5 + 0.5 * c, 0.3 * c, 0.05]; p.aR = [2.85, 0.5 + 0.5 * c, 0.3 * c, 0.05]; }
  else { const w = Math.sin(t * 11 * r + s); p.aR = [2.6, 0.5 + 0.4 * w, 0.6 + 0.3 * w]; p.aL = [0.1, 0.3, 0.1]; p.roll = 0.1; }
  p.cock = 0.08 * Math.sin(t * 4 + s);
  return plant(p, 0.13 * up * up * (o.jump ?? 1));
}
// double-biceps flex (arms out to the sides, forearms up) with a pulsing squeeze
export function flex(k, t = 0) {
  const q = Math.sin(t * 9) * 0.08 * ease(0.8, 1, k);
  return plant({ ...STAND, aL: [0.12 * k, 0.15 + (2.85 + q) * k, 0.06 + 1.38 * k, 0.06 - 0.06 * k], aR: [0.12 * k, 0.15 + (2.85 - q) * k, 0.06 + 1.38 * k, 0.06 - 0.06 * k],
    lL: [0.04, 0.12 * k, 0.04 + 0.2 * k], lR: [-0.04, 0.12 * k, 0.04 + 0.2 * k], lean: -0.1 * k, tilt: -0.12 * k });
}
// recoil from something in front: lean back, hands up defensively
export function recoil(k, t = 0) {
  const tr = Math.sin(t * 30) * 0.03;
  return plant({ ...STAND, lean: -0.3 * k, aL: [1.3 * k + tr, 1.6 * k, 0.25 * k], aR: [1.4 * k - tr, 1.7 * k, 0.25 * k], lL: [0.3 * k, 0.35 * k, 0.1], lR: [-0.3 * k, 0.15 * k, 0.1], tilt: -0.2 * k });
}
// sit on a stool/bench: breathing slump; sway is a small sideways rock
export function sit(t, o = {}) {
  const s = o.seed ?? 0, br = Math.sin(t * 1.8 + s);
  return { ...POSE.sit, y: 0.5 + 0.006 * br, lean: 0.12 + 0.02 * br + (o.slump ?? 0), aL: [0.75, 1.4, 0.12], aR: [0.7, 1.45, 0.12], lL: [1.5, 1.5, 0.1], lR: [1.45, 1.45, 0.1], roll: (o.sway ?? 0), tilt: 0.12 + 0.02 * br, turn: 0.15 * nz(t * 0.4, s) };
}
// blend helper: start from pose a, ease into b between t0 and t1
export const blend = (a, b, t0, t1, t) => mixPose(a, b, ease(t0, t1, t));
// per-person seed from an index
export const person = (i) => { const h = (n) => { const x = Math.sin(i * 127.1 + n * 311.7) * 43758.5453; return x - Math.floor(x); };
  return { seed: h(1) * 10, amp: 0.85 + h(2) * 0.3, sw: 0.8 + h(3) * 0.45, lag: 0.04 + h(4) * 0.06, bias: h(5) * 0.08, rate: 0.85 + h(6) * 0.35, lean: (h(7) - 0.5) * 0.06, style: Math.floor(h(8) * 4) }; };
