// L11 face/emotion kit for the HD stick man (hero.js). Pure functions of time (parallel-render safe).
//   p.emo = 'fear' | { happy: 0.6, surprise: 0.4 }      -> faceParams(p.emo) blends presets
//   emoTrack([[0, 'neutral'], [1.2, 'fear'], [2.0, 'scream']], t)  -> spring-blended emotion mix (natural pop + settle)
//   speak(t, words) -> { open, round, wide } lip-sync from words.json stamps (syllable beats, closes between words)
// Face params (all optional, missing = neutral):
//   brow: browY (raise all), browIn (inner ends up +), browOut (outer ends up +), browKnit (inner pulled together), browAsym (left up/right down), arch
//   eyes: lidUp (upper lid edge, -1 closed .. 0.55 relaxed .. 1 wide), lidLo (lower lid edge, -0.85 relaxed .. -0.1 squint), pupil (scale), gazeX/gazeY, heart (0..1 heart pupils)
//   mouth: w (half width m), open (0..1), smile (-1..1 corners), smirk (-1..1 one corner), upper (sneer, 0..1), round (pucker 0..1), teeth (0..1), teethLo, tongue (0..1)
//   fx: blush, sweat, tears, vein (anger mark), pale (blue forehead shade)
import { springStep } from './anim.js';
export const NEUTRAL = { browY: 0, browIn: 0, browOut: 0, browKnit: 0, browAsym: 0, arch: 0.4, lidUp: 0.55, lidLo: -0.82, pupil: 1, gazeX: 0, gazeY: 0, heart: 0,
  w: 0.062, open: 0, smile: 0.22, smirk: 0, upper: 0, round: 0, teeth: 0, teethLo: 0, tongue: 0, blush: 0, sweat: 0, tears: 0, vein: 0, pale: 0, headTilt: 0, headNod: 0 };
const E = (o) => ({ ...NEUTRAL, ...o });
export const EMO = {
  neutral: E({}),
  smile: E({ smile: 0.75, lidLo: -0.55, browY: 0.004 }),
  happy: E({ smile: 0.95, open: 0.32, teeth: 0.85, w: 0.074, lidUp: 0.5, lidLo: -0.42, browY: 0.01, browIn: 0.006, blush: 0.55, headTilt: 0.08 }),
  laugh: E({ smile: 1, open: 0.85, teeth: 1, tongue: 0.6, w: 0.082, lidUp: -0.05, lidLo: -0.12, browY: 0.016, browIn: 0.01, arch: 0.8, blush: 0.7, headNod: -0.18 }),
  excited: E({ smile: 1, open: 0.7, teeth: 0.9, tongue: 0.3, w: 0.08, lidUp: 0.98, lidLo: -0.75, pupil: 1.25, browY: 0.024, arch: 0.9, blush: 0.4 }),
  love: E({ smile: 0.85, open: 0.18, teeth: 0.4, w: 0.066, lidUp: 0.62, lidLo: -0.5, heart: 1, blush: 1, browY: 0.012, browIn: 0.012, headTilt: 0.14 }),
  sad: E({ smile: -0.7, open: 0.04, w: 0.052, lidUp: 0.3, lidLo: -0.72, pupil: 1.15, browIn: 0.032, browOut: -0.016, arch: 0, gazeY: -0.35, headNod: 0.12 }),
  cry: E({ smile: -0.85, open: 0.5, w: 0.07, teethLo: 0.5, tongue: 0.2, lidUp: 0.1, lidLo: -0.42, pupil: 1.2, browIn: 0.04, browOut: -0.018, arch: 0, tears: 1, blush: 0.35, headNod: 0.1 }),
  angry: E({ smile: -0.45, open: 0.16, upper: 0.55, teeth: 1, teethLo: 0.7, w: 0.07, lidUp: 0.3, lidLo: -0.5, pupil: 0.82, browIn: -0.034, browOut: 0.012, browKnit: 1, arch: -0.4, vein: 0.7, headNod: 0.06 }),
  rage: E({ smile: -0.55, open: 0.75, upper: 0.7, teeth: 1, teethLo: 1, tongue: 0.25, w: 0.086, lidUp: 0.42, lidLo: -0.46, pupil: 0.55, browIn: -0.045, browOut: 0.018, browKnit: 1.3, arch: -0.6, vein: 1, headNod: 0.04 }),
  fear: E({ smile: -0.45, open: 0.32, teethLo: 0.4, w: 0.058, lidUp: 1, lidLo: -0.95, pupil: 0.62, browIn: 0.04, browOut: 0.014, browY: 0.018, arch: 0.2, browKnit: 0.4, sweat: 1, pale: 0.6 }),
  scream: E({ smile: -0.35, open: 1, round: 0.25, teeth: 0.6, teethLo: 0.6, tongue: 0.6, w: 0.07, lidUp: 1.02, lidLo: -0.98, pupil: 0.45, browIn: 0.045, browOut: 0.02, browY: 0.024, arch: 0.3, browKnit: 0.5, sweat: 1, pale: 1, headNod: -0.1 }),
  surprise: E({ smile: 0, open: 0.62, round: 0.75, w: 0.05, lidUp: 1.02, lidLo: -0.95, pupil: 0.8, browY: 0.034, arch: 1, headNod: -0.08 }),
  shock: E({ smile: -0.2, open: 0.95, round: 0.55, tongue: 0.3, teethLo: 0.3, w: 0.06, lidUp: 1.04, lidLo: -1, pupil: 0.42, browY: 0.04, arch: 1.1, pale: 0.7, headNod: -0.12 }),
  disgust: E({ smile: -0.35, smirk: 0.45, upper: 0.85, open: 0.12, teeth: 0.7, w: 0.062, lidUp: 0.28, lidLo: -0.38, browIn: -0.02, browAsym: -0.012, browKnit: 0.6, arch: -0.2, headTilt: -0.1, headNod: 0.05 }),
  smug: E({ smile: 0.4, smirk: 0.85, w: 0.064, lidUp: 0.2, lidLo: -0.6, browAsym: 0.022, arch: 0.6, headTilt: 0.12, headNod: -0.06 }),
  evil: E({ smile: 1.15, open: 0.28, teeth: 1, w: 0.088, lidUp: 0.22, lidLo: -0.45, pupil: 0.7, browIn: -0.034, browOut: 0.02, browKnit: 0.8, arch: -0.2, headNod: 0.1 }),
  determined: E({ smile: -0.08, w: 0.07, lidUp: 0.38, lidLo: -0.55, pupil: 0.92, browIn: -0.026, browY: -0.004, browKnit: 0.7, arch: -0.1, headNod: 0.06 }),
  worried: E({ smile: -0.3, smirk: 0.2, open: 0.05, w: 0.05, lidUp: 0.7, lidLo: -0.85, pupil: 1.05, browIn: 0.032, browOut: -0.006, browKnit: 0.5, arch: 0.1, sweat: 0.6 }),
  thinking: E({ smile: 0.05, smirk: -0.45, round: 0.3, w: 0.048, lidUp: 0.45, lidLo: -0.7, gazeX: 0.45, gazeY: 0.55, browAsym: 0.02, arch: 0.6, headTilt: 0.1 }),
  confused: E({ smile: -0.15, smirk: 0.55, w: 0.055, lidUp: 0.62, lidLo: -0.75, browAsym: 0.03, browKnit: 0.3, arch: 0.4, gazeX: -0.2, headTilt: 0.18 }),
  embarrassed: E({ smile: 0.3, smirk: 0.35, w: 0.055, lidUp: 0.45, lidLo: -0.55, gazeY: -0.5, gazeX: 0.3, browIn: 0.02, blush: 1, sweat: 0.5, headNod: 0.12, headTilt: 0.1 }),
  sleepy: E({ smile: 0, open: 0.1, round: 0.3, w: 0.05, lidUp: -0.35, lidLo: -0.7, browY: -0.008, browIn: 0.008, arch: 0.2, headNod: 0.18, headTilt: 0.15 }),
  pain: E({ smile: -0.6, open: 0.4, upper: 0.5, teeth: 1, teethLo: 1, w: 0.08, lidUp: -0.6, lidLo: -0.3, browIn: 0.03, browKnit: 1.2, arch: -0.3, sweat: 0.8 }),
};
const KEYS = Object.keys(NEUTRAL);
// emo: string | {name: weight} | params object (has 'w' etc.) -> full params
export function faceParams(emo) {
  if (!emo) return { ...NEUTRAL };
  if (typeof emo === 'string') return { ...(EMO[emo] ?? NEUTRAL) };
  if ('lidUp' in emo || 'smile' in emo || 'open' in emo) return { ...NEUTRAL, ...emo };
  const o = {}; let W = 0; for (const k of KEYS) o[k] = 0;
  for (const [name, w] of Object.entries(emo)) { const e = EMO[name] ?? (name.startsWith('_') ? null : NEUTRAL); if (!e || !w) continue; W += w; for (const k of KEYS) o[k] += e[k] * w; }
  if (!W) return { ...NEUTRAL }; for (const k of KEYS) o[k] /= W; return o;
}
// Spring crossfade between emotion keys: [[t, emo, {w, z}?], ...]. Returns a {name: weight} mix usable as p.emo.
// Underdamped springs (z<1) give the expression a tiny overshoot "pop" and settle, like a real face.
export function emoTrack(keys, t, { w = 14, z = 0.62 } = {}) {
  const mix = {}; const c = keys.map((k, i) => (i === 0 ? 1 : springStep(t - k[0], k[2]?.w ?? w, k[2]?.z ?? z)));
  keys.forEach((k, i) => { const wt = c[i] - (c[i + 1] ?? 0); if (Math.abs(wt) < 1e-4) return; const add = (n, v) => (mix[n] = (mix[n] ?? 0) + v);
    if (typeof k[1] === 'string') add(k[1], wt); else for (const [n, v] of Object.entries(k[1])) add(n, v * wt); });
  return mixToParams(mix);
}
// weights may be slightly negative during overshoot: blend params linearly (extrapolation = overshoot)
export function mixToParams(mix) { const o = {}; for (const k of KEYS) o[k] = 0; let W = 0;
  for (const [n, w] of Object.entries(mix)) { const e = EMO[n] ?? NEUTRAL; W += w; for (const k of KEYS) o[k] += e[k] * w; }
  if (Math.abs(W) > 1e-6) for (const k of KEYS) o[k] /= W;
  for (const k of POS) o[k] = Math.max(0, Math.min(1.2, o[k])); // overshoot may bend brows/lids, but never makes a negative opacity (black blush/sweat blob) or an inside-out mouth
  return o; }
const POS = ['open', 'round', 'teeth', 'teethLo', 'tongue', 'blush', 'sweat', 'tears', 'vein', 'pale', 'heart', 'pupil'];
// Lip-sync from word stamps [{word,start,end}]: one open-close beat per syllable, vowels set the shape.
const syl = (w) => Math.max(1, (w.toLowerCase().replace(/[^a-z]/g, '').match(/[aeiouy]+/g) ?? []).length);
export function speak(t, words, { gain = 1 } = {}) {
  if (!words) return { open: 0, round: 0, wide: 0, beat: 0 };
  for (const w of words) {
    if (t < w.start - 0.03 || t > w.end + 0.05) continue;
    const n = syl(w.word), u = Math.min(1, Math.max(0, (t - w.start) / Math.max(0.05, w.end - w.start))), s = u * n, k = s - Math.floor(s);
    const env = Math.sin(Math.PI * Math.min(1, k * 1.15)) ** 0.8; const lw = w.word.toLowerCase();
    const rnd = /o|u|w/.test(lw) ? 0.6 : 0, wide = /ee|i|e/.test(lw) ? 0.5 : 0, loud = /[!]/.test(w.word) || w.word === w.word.toUpperCase() && w.word.length > 1 ? 1.3 : 1;
    return { open: Math.min(1, (0.25 + 0.4 * env) * gain * loud), round: rnd, wide, beat: u < 0.25 ? 1 - u / 0.25 : 0 };
  }
  return { open: 0, round: 0, wide: 0, beat: 0 };
}
// Procedural chatter when there are no word stamps (background talkers): amp 0..1
export function chatter(t, seed = 0, amp = 1) { const a = Math.sin(t * 13.1 + seed) * 0.5 + 0.5, b = Math.sin(t * 7.7 + seed * 2.3) * 0.5 + 0.5, gate = Math.sin(t * 1.9 + seed * 5) > -0.3 ? 1 : 0;
  return { open: amp * gate * (0.15 + 0.45 * a * b), round: Math.max(0, Math.sin(t * 3.1 + seed)) * 0.4, wide: 0, beat: 0 }; }
