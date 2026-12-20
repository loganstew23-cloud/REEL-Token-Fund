// Pose smoothing: weighted average of a state fn over the last ~0.14 s. Kills pops/jitter in hand-keyed motion.
// smooth(fn, t, same?) -> fn(t) blended with fn(t - k*dt); `same(a, b)` skips samples from another mode (e.g. jump vs walk).
// Works on numbers, Vector3, arrays and plain objects; strings/bools come from fn(t).
// Usage: import { smooth } from '/engine/kit/smooth.js'; const h = smooth((tt) => heroState(tt), t, (a, b) => a.mode === b.mode);
export const SMW = [0.3, 0.24, 0.19, 0.15, 0.12], SMDT = 0.035;
export function avgState(list, ws) { const a = list[0], W = ws.reduce((x, y) => x + y, 0);
  if (typeof a === 'number') return list.reduce((acc, v, i) => acc + (typeof v === 'number' ? v : a) * ws[i], 0) / W;
  if (a && a.isVector3) { const o = a.clone().set(0, 0, 0); list.forEach((v, i) => o.addScaledVector(v && v.isVector3 ? v : a, ws[i] / W)); return o; }
  if (Array.isArray(a)) return a.map((x, k) => typeof x === 'number' ? avgState(list.map((v) => (Array.isArray(v) ? v[k] : x)), ws) : x);
  if (a && typeof a === 'object') { const o = {}; for (const key in a) o[key] = avgState(list.map((v) => (v && key in v ? v[key] : a[key])), ws); return o; }
  return a; }
export function smooth(fn, t, same = () => true, w = SMW, dt = SMDT) { const s0 = fn(t), list = [s0], ws = [w[0]];
  for (let k = 1; k < w.length; k++) { const s1 = fn(t - k * dt); if (same(s0, s1)) { list.push(s1); ws.push(w[k]); } }
  return list.length === 1 ? s0 : avgState(list, ws); }
