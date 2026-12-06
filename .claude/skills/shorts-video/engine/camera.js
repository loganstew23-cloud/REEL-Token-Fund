// Shot list: [{start,end,move,from:{pos:[x,y,z],look:[x,y,z]},to:{...},fov?,amount?}]
// moves: static | push | swoosh | whip | orbit | dolly | shake
import * as THREE from 'three';
const v = (a) => new THREE.Vector3(...a);
const ease = {
  static: () => 0,
  push: (k) => 0.62 * (1 - Math.pow(1 - k, 3)) + 0.38 * k, // fast in, keeps gliding (never stalls)
  swoosh: (k) => k < .5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2,
  whip: (k) => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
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
