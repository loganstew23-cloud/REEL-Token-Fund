// Gait kit (from "The Day Keeps Restarting"): foot-planted locomotion for the stick man rig (stickman.js pose angles).
// Feet stay glued to the ground during stance (phase comes from distance travelled, so cadence follows speed and
// rewinds play backwards), swing feet arc with a Hermite curve, the pelvis bobs, arms counter-swing, knees solve by IK.
//   const g = gait(dist, { run: 0..1 });  pose({ ...base, ...g })           walk / jog / run
//   const s = sitStand(k, { seat: 0.46 }); pelvis x offset s.dx, pose({ ...base, ...s })   0 = standing, 1 = seated
//   const c = climb(rise, { y0 }); ladder climb with hands + feet on rungs (diagonal pattern)
//   blendPose(a, b, k) lerps two poses (numbers and [a, b] pairs)
const L = 0.42, ANK = 0.06, lerp = (a, b, k) => a + (b - a) * k, ss = (k) => k * k * (3 - 2 * k);
// leg angles [hip, knee] reaching an ankle target (dx forward, dy up) from the hip; knee bends forward
export function legIK(dx, dy) { const d = Math.min(2 * L - 1e-4, Math.max(0.05, Math.hypot(dx, dy))); const base = Math.atan2(dx, -dy), off = Math.acos(d / (2 * L)); return [base + off, 2 * off]; }
// arm angles [shoulder, elbow] reaching (dx, dy) from the shoulder; bend -1 = elbow back/down
export function armIK(dx, dy, bend = -1) { const l1 = 0.31, l2 = 0.3, d = Math.min(l1 + l2 - 1e-3, Math.max(0.05, Math.hypot(dx, dy)));
  const base = Math.atan2(dx, -dy), off = Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); const c2 = (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2);
  return [base - bend * off, bend * (Math.PI - Math.acos(Math.max(-1, Math.min(1, c2))))]; }
export function blendPose(a, b, k) { const o = { ...a }; for (const key of Object.keys(b)) { const x = a[key], y = b[key];
  if (Array.isArray(y) && Array.isArray(x)) o[key] = y.map((v, i) => (typeof v === 'number' && typeof x[i] === 'number' ? lerp(x[i], v, k) : v));
  else if (typeof y === 'number' && typeof x === 'number') o[key] = lerp(x, y, k); else o[key] = k < 0.5 ? (x ?? y) : y; } return o; }
// relative foot position [forward, lift] at cycle phase u
function foot(u, C, beta, lift) { u -= Math.floor(u); const A = beta * C / 2; if (u < beta) return [A - (u / beta) * 2 * A, 0];
  const k = (u - beta) / (1 - beta), m = -C * (1 - beta), k2 = k * k, k3 = k2 * k; // Hermite: leaves and lands at ground speed (no foot skate)
  const x = (2 * k3 - 3 * k2 + 1) * -A + (k3 - 2 * k2 + k) * m + (-2 * k3 + 3 * k2) * A + (k3 - k2) * m; return [x, lift * Math.sin(Math.PI * k) ** 0.8]; }
export function gait(dist, o = {}) {
  const run = o.run ?? 0, C = o.cycle ?? lerp(1.15, 2.1, run), beta = lerp(0.6, 0.36, run), lift = (o.lift ?? 1) * lerp(0.1, 0.27, run);
  const hip = lerp(0.835, 0.8, run), bob = lerp(0.035, 0.07, run), ph = dist / C;
  const wb = 0.5 + 0.5 * Math.cos(4 * Math.PI * (ph - beta / 2)); const y = hip + bob * lerp(wb, 1 - wb, run) + (o.hipAdd ?? 0);
  const [xL, hL] = foot(ph, C, beta, lift), [xR, hR] = foot(ph + 0.5, C, beta, lift), A = beta * C / 2;
  const sw = lerp(0.32, 0.95, run) * (o.arms ?? 1), el = lerp(0.22, 1.5, run);
  const aR = [sw * xL / A, el + 0.25 * Math.max(0, xL / A)], aL = [sw * xR / A, el + 0.25 * Math.max(0, xR / A)];
  return { y, lL: legIK(xL, ANK + hL - y), lR: legIK(xR, ANK + hR - y), aL, aR, lean: lerp(0.04, 0.26, run) + (o.lean ?? 0), tilt: Math.sin(4 * Math.PI * ph) * 0.02, phase: ph }; }
// standing (k 0) <-> seated (k 1): feet planted, pelvis travels back and down, torso leans forward mid-move
export function sitStand(k, o = {}) { const e = ss(Math.min(1, Math.max(0, k))), seat = (o.seat ?? 0.46) + 0.07, fx = o.footX ?? 0.44;
  const y = lerp(0.88, seat, e), dx = lerp(fx - 0.02, 0, e) * (o.travel ?? 1); // pelvis forward offset (caller adds to x)
  const leg = legIK(fx - dx, ANK - y); return { y, dx, lL: leg, lR: [leg[0] - 0.08, leg[1]], lean: 0.42 * Math.sin(Math.PI * e) + 0.04 * e }; }
// ladder: rise = metres climbed; rungs every `gap`; returns pose + pelvis height; hands/feet hold rungs `reach` in front
export function climb(rise, o = {}) { const gap = o.gap ?? 0.38, C = 2 * gap, P0 = o.p0 ?? 0, fw = o.reach ?? 0.34, ph = rise / C;
  const limb = (off, grab) => { const s = ph + off, n = Math.floor(s), fr = s - n; const H = (m) => P0 + C * (m - off + 0.5) + grab; // rung height grabbed in cycle m
    if (fr >= 0.5) return [fw, H(n), 0]; const k = ss(fr / 0.5); return [fw - 0.12 * Math.sin(Math.PI * k), lerp(H(n - 1), H(n), k), 1]; };
  const P = P0 + C * ph; const hL = limb(0, 1.11), hR = limb(0.5, 1.11), fR = limb(0, -0.41), fL = limb(0.5, -0.41);
  return { pelvis: P, aL: armIK(hL[0], hL[1] - P - 0.56), aR: armIK(hR[0], hR[1] - P - 0.56), lL: legIK(fL[0] - 0.02, fL[1] - P), lR: legIK(fR[0] - 0.02, fR[1] - P), lean: -0.06 }; }
