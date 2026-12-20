// Shot list: [{start,end,move,from:{pos:[x,y,z],look:[x,y,z]},to:{...},fov?,amount?}]
// moves: static | push | swoosh | whip | orbit | dolly | shake | drone
// drone: smooth spline flight through from -> via[] -> to (each {pos,look}); never stops (min speed > 0),
//        constant-speed (arc length), banks into turns (bank: max roll in rad, default 0.1).
import * as THREE from 'three';
const v = (a) => new THREE.Vector3(...a);
const ease = {
  static: () => 0,
  push: (k) => 0.62 * (1 - Math.pow(1 - k, 3)) + 0.38 * k, // fast in, keeps gliding (never stalls)
  swoosh: (k) => k < .5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2,
  whip: (k) => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
  drone: (k) => 0.78 * k + 0.22 * k * k * (3 - 2 * k), // keeps flying through the cut, never parks
  orbit: (k) => 0.72 * k * k * (3 - 2 * k) + 0.28 * k, dolly: (k) => 0.72 * k * k * (3 - 2 * k) + 0.28 * k, shake: () => 0,
};
const BLUR = { swoosh: 18, whip: 26 };

export function shotCamera(cam, shots, t) {
  const s = shots.find((x) => t >= x.start && t < x.end) ?? shots[shots.length - 1];
  const k = Math.min(1, Math.max(0, (t - s.start) / (s.end - s.start)));
  const e = (ease[s.move] ?? ease.static)(k);
  const to = s.to ?? s.from;
  const look = v(s.from.look).lerp(v(to.look), e);
  let pos;
  if (s.move === 'drone') return droneCam(cam, s, e);
  if (s.move === 'swoosh' || s.move === 'orbit') { // arc around look target
    const a = v(s.from.pos).sub(v(s.from.look)), b = v(to.pos).sub(v(to.look));
    const r = THREE.MathUtils.lerp(a.length(), b.length(), e);
    const sa = new THREE.Spherical().setFromVector3(a), sb = new THREE.Spherical().setFromVector3(b);
    let dθ = sb.theta - sa.theta; if (s.move === 'orbit' && s.amount) dθ = THREE.MathUtils.degToRad(s.amount);
    pos = new THREE.Vector3().setFromSpherical(new THREE.Spherical(r,
      THREE.MathUtils.lerp(sa.phi, sb.phi, e), sa.theta + dθ * e)).add(look);
  } else pos = v(s.from.pos).lerp(v(to.pos), e);
  let fov = s.fov ?? 45;
  if (s.move === 'dolly') { // keep subject size while fov widens
    const d0 = v(s.from.pos).distanceTo(v(s.from.look)), d = pos.distanceTo(look);
    fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(fov / 2)) * d0 / d));
  }
  if (s.move === 'shake') { const m = (s.amount ?? .15) * (1 - k); pos.x += Math.sin(t * 90) * m; pos.y += Math.cos(t * 73) * m; }
  cam.position.copy(pos); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(look);
  const peak = BLUR[s.move] ? BLUR[s.move] * Math.sin(Math.PI * k) ** 4 : 0; // motion blur at mid-move
  return peak;
}
export const sfxTimes = (shots) => shots.filter((s) => BLUR[s.move]).map((s) => s.start);

function droneCam(cam, s, u) {
  if (!s._dc) { const keys = [s.from, ...(s.via ?? []), s.to ?? s.from];
    const mk = (k) => keys.length > 1 ? new THREE.CatmullRomCurve3(keys.map((p) => v(p[k])), false, 'centripetal') : null;
    s._dc = { p: mk('pos'), l: mk('look') }; }
  const { p, l } = s._dc; const at = (c, x, key) => (c ? c.getPoint(Math.min(1, Math.max(0, x))) : v(s.from[key]));
  const pos = at(p, u, 'pos'), look = l ? l.getPoint(Math.min(1, Math.max(0, u))) : v(s.from.look); // look follows the keys, so each key frames what it names
  cam.position.copy(pos); cam.fov = s.fov ?? 45; cam.updateProjectionMatrix(); cam.lookAt(look);
  if (p) { const h = 0.03, a = at(p, u - h, 'pos'), b = at(p, u + h, 'pos'); // bank into the turn like a drone
    const d1 = pos.clone().sub(a), d2 = b.clone().sub(pos); let dpsi = Math.atan2(d2.x, d2.z) - Math.atan2(d1.x, d1.z);
    dpsi = Math.atan2(Math.sin(dpsi), Math.cos(dpsi)); const m = s.bank ?? 0.1; cam.rotateZ(Math.max(-m, Math.min(m, -dpsi * 1.6))); }
  return 0;
}
