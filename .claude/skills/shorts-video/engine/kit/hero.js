// L11 HD stick man. Same pose API as stickman.js makeStickMan (works with motion.js / anim.js / crowd seeds) plus:
//   p.emo  (emote.js name | mix | params)   p.talk (number | {open,round,wide})   p.gaze [x,y] (alias p.look)
//   p.handL/handR  (HAND.* array or name)  p.palmL/palmR (roll, 1.57 = palm forward)  p.squash (+stretch/-squash)
// Detail: lathe-tapered limbs with biceps/calf shape, shaped torso, 5-finger hands (2 segments each), sneakers whose
// soles sit exactly on the ground when planted, soft-toon ramp + rim light, shader eyes (iris fibres, limbal ring,
// dilating pupil, catchlights, heart pupils), upper/lower lids, surface-hugging brows, dynamic mouth (lip line,
// interior, teeth, tongue), nose, blush, tears, sweat, anger mark, gloom lines, striped scarf.
//   const hero = makeStickManHD(THREE, {});                          // black hero, red scarf
//   const pal = makeStickManHD(THREE, { skin: '#f3f1ec', scarf: false, seed: 3 });  // white extra (ink features)
// Keeps rig.head (skull r 0.23, face +z) and rig.bones.torso anchor so looks.js / outfits.js attach unchanged.
import { outline } from './toon.js';
import { clothScarf } from './stickman.js';
import { faceParams } from './emote.js';
import { HAND } from './anim.js';
const R = 0.23;
const V1FACE = { smile: 'smile', worry: 'worried', o: 'surprise', scream: 'scream', grin: 'happy', flat: 'determined', disgust: 'disgust' };
// ---------- materials ----------
let RAMP = null;
function softRamp(T) { if (RAMP) return RAMP; const n = 32, d = new Uint8Array(n);
  for (let i = 0; i < n; i++) { const x = i / (n - 1), s = (a, b) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
    d[i] = Math.round(255 * (0.36 + 0.36 * s(0.28, 0.4) + 0.28 * s(0.62, 0.74))); }
  RAMP = new T.DataTexture(d, n, 1, T.RedFormat); RAMP.minFilter = RAMP.magFilter = T.LinearFilter; RAMP.generateMipmaps = false; RAMP.needsUpdate = true; return RAMP; }
// cel ramp with soft band edges + fresnel rim (reads round on a black body against any background)
export function softToon(T, color, { rim = '#9fb4ff', rimK = 0.35, ...extra } = {}) {
  const m = new T.MeshToonMaterial({ color, gradientMap: softRamp(T), ...extra }); const rc = new T.Color(rim).multiplyScalar(rimK);
  m.onBeforeCompile = (sh) => { sh.uniforms.uRim = { value: rc }; sh.fragmentShader = 'uniform vec3 uRim;\n' + sh.fragmentShader.replace('#include <opacity_fragment>',
    'float fr = pow(1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0), 3.0);\noutgoingLight += uRim * fr;\n#include <opacity_fragment>'); };
  m.customProgramCacheKey = () => 'softToon'; return m; }
const EYE_VS = `varying vec3 vObjN, vViewN, vViewPos; void main(){ vObjN = normalize(position); vViewN = normalize(normalMatrix * normal);
  vec4 mv = modelViewMatrix * vec4(position, 1.); vViewPos = mv.xyz; gl_Position = projectionMatrix * mv; }`;
const EYE_FS = `uniform vec3 gaze, sclera, irisA, irisB, ink, heartCol; uniform float irisR, pupilR, heart, glow; varying vec3 vObjN, vViewN, vViewPos;
  void main(){ vec3 n = normalize(vObjN), g = normalize(gaze); float ang = acos(clamp(dot(n, g), -1., 1.));
    vec3 tx = normalize(cross(vec3(0., 1., 0.), g)), ty = cross(g, tx); vec2 q = vec2(dot(n, tx), dot(n, ty)); float phi = atan(q.y, q.x);
    vec3 N = normalize(vViewN); vec3 col = sclera; float edge = 1. - clamp(N.z, 0., 1.);
    col *= 1. - 0.38 * edge * edge; col *= 1. - 0.22 * smoothstep(0.15, 0.95, n.y);
    float r = ang / irisR; float iris = 1. - smoothstep(0.95, 1.03, r);
    vec3 ic = mix(irisB, irisA, smoothstep(0.15, 0.9, r)); float fib = 0.5 + 0.5 * sin(phi * 41. + sin(phi * 6. + r * 9.) * 2.4);
    ic *= 0.82 + 0.3 * fib * smoothstep(0.35, 0.9, r); ic = mix(ic, ink, smoothstep(0.8, 1.0, r) * 0.9); col = mix(col, ic, iris);
    float pr = pupilR / irisR; col = mix(col, vec3(0.008), 1. - smoothstep(pr * 0.9, pr * 1.05, r));
    if (glow > 0.) { float hotI = 1. - smoothstep(0.55, 1.25, r) * (1. - 0.55 * glow); vec3 hot = mix(vec3(3.2, 0.22, 0.1), vec3(7., 5.5, 4.2), (1. - smoothstep(0., 0.7, r)) * glow);  // laser charge: iris -> red-hot, white core, whole eye flushes
      col = mix(col, hot, clamp(glow * 1.3, 0., 1.) * hotI); col += vec3(0.9, 0.06, 0.03) * glow * glow; }
    if (heart > 0.) { vec2 h = q / sin(irisR) * 1.25; h.y = -h.y + 0.25; float x = h.x, y = h.y; float f = pow(x * x + y * y - 1., 3.) - x * x * y * y * y;
      float hm = (1. - smoothstep(-0.02, 0.02, f)) * heart; col = mix(col, heartCol, hm); }
    vec3 V = normalize(-vViewPos); float s1 = pow(max(dot(reflect(-normalize(vec3(-0.45, 0.6, 0.75)), N), V), 0.), 70.);
    float s2 = pow(max(dot(reflect(-normalize(vec3(0.5, -0.35, 0.85)), N), V), 0.), 300.);
    col += vec3(smoothstep(0.35, 0.55, s1) * 0.95 + smoothstep(0.35, 0.55, s2) * 0.55);
    gl_FragColor = vec4(col, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;
// ---------- geometry helpers ----------
function lathe(T, prof, seg = 18) { // prof: [[r, y]], y 0..1 along the bone; radius relative to the bone's r0
  return new T.LatheGeometry(prof.map(([r, y]) => new T.Vector2(r, y)), seg); }
const limbProf = (rt, bulge, at = 0.4) => Array.from({ length: 11 }, (_, i) => { const y = i / 10; return [(1 + (rt - 1) * y) * (1 + bulge * Math.exp(-(((y - at) / 0.24) ** 2))), y]; });
function tubeGeo(T, P, M = 8) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P * M * 3), 3)); const idx = [];
  for (let i = 0; i < P - 1; i++) for (let j = 0; j < M; j++) { const a = i * M + j, b = i * M + (j + 1) % M, c = a + M, d = b + M; idx.push(a, c, b, b, c, d); }
  g.setIndex(idx); g.userData = { P, M }; return g; }
const _t = [0, 0, 0];
function tubeSet(g, pts, rad, nrm) { const { P, M } = g.userData, a = g.attributes.position;
  for (let i = 0; i < P; i++) { const p = pts[i], q = pts[Math.min(P - 1, i + 1)], o = pts[Math.max(0, i - 1)]; let tx = q[0] - o[0], ty = q[1] - o[1], tz = q[2] - o[2]; const tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
    let [nx, ny, nz] = nrm(p); const dt = nx * tx + ny * ty + nz * tz; nx -= dt * tx; ny -= dt * ty; nz -= dt * tz; const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx, r = rad(i / (P - 1));
    for (let j = 0; j < M; j++) { const th = (j / M) * Math.PI * 2, c = Math.cos(th) * r, s = Math.sin(th) * r * 0.8; a.setXYZ(i * M + j, p[0] + nx * c + bx * s, p[1] + ny * c + by * s, p[2] + nz * c + bz * s); } }
  a.needsUpdate = true; g.computeVertexNormals(); g.computeBoundingSphere(); }
// strip with RW rows between a top and a bottom curve (face coords), each vertex projected onto the skull so big open
// mouths never dip under the curved face (flat chords z-fought with the head)
const RW = 5;
function stripGeo(T, N) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array((N + 1) * (RW + 1) * 3), 3)); const idx = [];
  for (let i = 0; i < N; i++) for (let r = 0; r < RW; r++) { const a = i * (RW + 1) + r, b = a + 1, c = a + RW + 1, d = c + 1; idx.push(a, b, c, b, d, c); } g.setIndex(idx); g.userData.N = N; return g; }
function stripSet(g, top, bot, off) { const a = g.attributes.position; for (let i = 0; i <= g.userData.N; i++) for (let r = 0; r <= RW; r++) { const k = r / RW;
  a.setXYZ(i * (RW + 1) + r, ...surf(top[i][0] + (bot[i][0] - top[i][0]) * k, top[i][1] + (bot[i][1] - top[i][1]) * k, off)); } a.needsUpdate = true; g.computeBoundingSphere(); }
// point on the skull surface at face coords (x, y), pushed out by off along the normal
const surf = (x, y, off = 0) => { const z = Math.sqrt(Math.max(R * R - x * x - y * y, 1e-5)); const k = 1 + off / R; return [x * k, y * k, z * k]; };
const outN = (p) => [p[0], p[1], p[2]];
// ---------- hands ----------
const FL = [[0.03, 0.026], [0.033, 0.028], [0.031, 0.026], [0.025, 0.021]], FX = [0.022, 0.0075, -0.0075, -0.021], FR = [0.0098, 0.0102, 0.0096, 0.0085];
function makeHand(T, mat, ink) {
  const g = new T.Group(); const palm = new T.Mesh(new T.SphereGeometry(1, 20, 14), mat); palm.scale.set(0.034, 0.043, 0.017); palm.position.y = 0.04; palm.castShadow = true; g.add(palm); outline(T, palm, 0.22, ink);
  const wrist = new T.Mesh(new T.SphereGeometry(1, 14, 10), mat); wrist.scale.set(0.028, 0.02, 0.016); wrist.position.y = 0.006; g.add(wrist);
  const seg = (r, l) => { const b = new T.Group(); const m = new T.Mesh(new T.CapsuleGeometry(r, l, 4, 10), mat); m.position.y = l / 2; m.castShadow = true; b.add(m); outline(T, m, 0.0035, ink); return b; };
  const fingers = FL.map(([l1, l2], i) => { const b1 = seg(FR[i], l1), b2 = seg(FR[i] * 0.92, l2); b2.position.y = l1; b1.add(b2); b1.position.set(FX[i], 0.074, 0); g.add(b1); return { b1, b2 }; });
  const t1 = seg(0.0105, 0.026), t2 = seg(0.0098, 0.022); t2.position.y = 0.026; t1.add(t2); t1.position.set(0.03, 0.022, -0.006); g.add(t1);
  return { g, fingers, thumb: { b1: t1, b2: t2 } };
}
const handVec = (h) => (Array.isArray(h) ? h : HAND[h] ?? HAND.relax);
function poseHand(H, sh, c) { // c = +-1: which local x side the thumb sits on
  H.fingers.forEach(({ b1, b2 }, i) => { b1.position.x = FX[i] * c * (1 + sh[5] * 0.4); b1.rotation.set(-sh[i] * 1.5, 0, c * sh[5] * (0.24 - i * 0.16)); b2.rotation.x = -sh[i] * 1.65; });
  const th = sh[4]; H.thumb.b1.position.x = 0.03 * c; H.thumb.b1.rotation.set(-0.35 - 0.55 * Math.max(0, th), 0, -c * (0.62 - 0.75 * th)); H.thumb.b2.rotation.x = -0.9 * Math.max(0, th) + 0.1;
}
// ---------- shoes (+x forward, origin at the ankle, sole bottom at y = -0.06 = motion.js ANK) ----------
function makeShoe(T, upperM, soleM, laceM, ink) {
  const g = new T.Group(); const S = (sx, sy, sz, x, y) => new T.SphereGeometry(1, 22, 14).scale(sx, sy, sz).translate(x, y, 0);
  const up = new T.Mesh(S(0.094, 0.046, 0.05, 0.036, -0.018), upperM); up.castShadow = true; g.add(up); outline(T, up, 0.006, ink);
  const toe = new T.Mesh(S(0.052, 0.034, 0.047, 0.088, -0.03), upperM); toe.castShadow = true; g.add(toe);
  const sole = new T.Mesh(S(0.108, 0.0155, 0.056, 0.04, -0.045), soleM); sole.castShadow = true; g.add(sole); outline(T, sole, 0.004, ink);
  for (const x of [0.026, 0.05, 0.072]) { const yy = -0.018 + 0.046 * Math.sqrt(Math.max(0, 1 - ((x - 0.036) / 0.094) ** 2)); const l = new T.Mesh(new T.CapsuleGeometry(0.0055, 0.044, 3, 6), laceM); l.rotation.x = Math.PI / 2; l.position.set(x, yy - 0.002, 0); g.add(l); }
  const heel = new T.Mesh(new T.BoxGeometry(0.012, 0.03, 0.03), laceM); heel.position.set(-0.056, -0.012, 0); g.add(heel);
  return g;
}

export function makeStickManHD(T, o = {}) {
  const g = new T.Group(); const base = o.scale ?? 1; g.scale.setScalar(base);
  const hero = !o.skin || o.skin === '#26262d', skinC = o.skin ?? '#26262d', inkC = o.ink ?? (hero ? '#ffffff' : '#1d1d22'), lineC = '#111111';
  const body = softToon(T, skinC, { rim: hero ? '#8ea2ff' : '#ffffff', rimK: hero ? 0.32 : 0.12 });
  const inkM = new T.MeshBasicMaterial({ color: inkC });
  // limbs: lathe with taper + muscle bulge; r0 = start radius
  const LG = { ua: lathe(T, limbProf(0.84, 0.1, 0.38)), fa: lathe(T, limbProf(0.78, 0.07, 0.3)), th: lathe(T, limbProf(0.8, 0.07, 0.35)), sh: lathe(T, limbProf(0.74, 0.12, 0.3)), neck: lathe(T, limbProf(0.9, 0, 0.5)),
    torso: lathe(T, [[0.8, -0.04], [1, 0.02], [0.96, 0.16], [0.86, 0.36], [0.96, 0.6], [1.04, 0.78], [0.92, 0.94], [0.62, 1.04], [0.3, 1.08]], 22) };
  const RAD = { ua: 0.043, fa: 0.036, th: 0.053, sh: 0.044, neck: 0.032, torso: 0.064 };
  const bones = {}; const mk = (n, geo) => { const m = new T.Mesh(LG[geo], body); m.castShadow = true; g.add(m); outline(T, m, 0.012 / RAD[geo], lineC); bones[n] = m; return m; };
  mk('torso', 'torso'); mk('neck', 'neck'); for (const s of ['L', 'R']) { mk('ua' + s, 'ua'); mk('fa' + s, 'fa'); mk('th' + s, 'th'); mk('sh' + s, 'sh'); }
  const torsoAnchor = new T.Object3D(); g.add(torsoAnchor);
  const sph = new T.SphereGeometry(1, 22, 16); const joints = {};
  const joint = (n, r) => { const m = new T.Mesh(sph, body); m.scale.setScalar(r); m.castShadow = true; g.add(m); outline(T, m, 0.012 / r, lineC); joints[n] = m; return m; };
  joint('pelvis', 0.058); joint('chest', 0.05); for (const s of ['L', 'R']) { joint('sh' + s, 0.045); joint('el' + s, 0.037); joint('hp' + s, 0.052); joint('kn' + s, 0.045); joint('an' + s, 0.034); }
  const hands = { L: makeHand(T, body, lineC), R: makeHand(T, body, lineC) }; g.add(hands.L.g, hands.R.g);
  const upperM = softToon(T, o.shoe ?? (hero ? '#24242b' : '#cfd3da'), { rimK: 0.15 }), soleM = softToon(T, '#f5f3ee', { rimK: 0.05 }), laceM = softToon(T, o.lace ?? (hero ? '#ff2e3f' : '#ffffff'), { rimK: 0.05 });
  const shoes = { L: makeShoe(T, upperM, soleM, laceM, lineC), R: makeShoe(T, upperM, soleM, laceM, lineC) }; g.add(shoes.L, shoes.R); shoes.L.rotation.order = shoes.R.rotation.order = 'YZX';
  // ---------- head ----------
  const head = new T.Group(); head.rotation.order = 'ZYX'; g.add(head);
  const skull = new T.Mesh(new T.SphereGeometry(R, 48, 36), body); skull.castShadow = true; head.add(skull); outline(T, skull, 0.012, lineC);
  const nose = new T.Mesh(sph, body); nose.scale.set(0.024, 0.03, 0.026); nose.position.set(...surf(0, -0.048, -0.008)); head.add(nose); outline(T, nose, 0.16, lineC);
  const eyeMat = () => new T.ShaderMaterial({ vertexShader: EYE_VS, fragmentShader: EYE_FS, uniforms: { gaze: { value: new T.Vector3(0, 0, 1) }, irisR: { value: 0.52 }, pupilR: { value: 0.25 }, heart: { value: 0 }, glow: { value: 0 },
    sclera: { value: new T.Color(o.eyeWhite ?? '#f4f1ea') }, irisA: { value: new T.Color(o.iris ?? '#4a2f1c') }, irisB: { value: new T.Color(o.iris2 ?? '#b07a42') }, ink: { value: new T.Color('#120c08') }, heartCol: { value: new T.Color('#ff2f6b') } } });
  const capTop = new T.SphereGeometry(1, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), capBot = new T.SphereGeometry(1, 32, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2);
  const lidM = softToon(T, skinC, { rimK: 0.1, side: T.DoubleSide });
  const ES = [0.066, 0.078, 0.042];
  const eyes = [-1, 1].map((s) => { const e = new T.Group(); const c = surf(s * 0.088, 0.04, -0.026); e.position.set(...c);
    e.quaternion.setFromUnitVectors(new T.Vector3(0, 0, 1), new T.Vector3(...c).normalize()); head.add(e);
    const ball = new T.Mesh(new T.SphereGeometry(1, 36, 26), eyeMat()); ball.scale.set(...ES); e.add(ball);
    // lids rotate inside a pivot scaled like the eye, so the rotated cap always encloses the eyeball (no white poking through)
    const piv = new T.Group(); piv.scale.set(...ES); e.add(piv);
    const up = new T.Mesh(capTop, lidM); up.scale.setScalar(1.07); piv.add(up); outline(T, up, 0.07, lineC);
    const lo = new T.Mesh(capBot, lidM); lo.scale.setScalar(1.05); piv.add(lo); outline(T, lo, 0.05, lineC);
    return { e, ball, up, lo, s, qi: e.quaternion.clone().invert() }; });
  const brows = [-1, 1].map((s) => { const m = new T.Mesh(tubeGeo(T, 12, 8), inkM); m.frustumCulled = false; head.add(m); m.userData.s = s; return m; });
  // mouth: interior, tongue, upper + lower teeth, lip lines (upper/lower), smile creases
  const MN = 24, DS = { side: T.DoubleSide }; const mouthM = new T.MeshBasicMaterial({ color: hero ? '#6a1422' : '#4a1018', ...DS }), toothM = new T.MeshBasicMaterial({ color: o.teeth ?? '#f6f3ec', ...DS }), tongueM = new T.MeshBasicMaterial({ color: '#ff6f86', ...DS });
  const mouth = { inner: new T.Mesh(stripGeo(T, MN), mouthM), tongue: new T.Mesh(stripGeo(T, MN), tongueM), tUp: new T.Mesh(stripGeo(T, MN), toothM), tLo: new T.Mesh(stripGeo(T, MN), toothM),
    lipU: new T.Mesh(tubeGeo(T, MN + 1, 6), inkM), lipL: new T.Mesh(tubeGeo(T, MN + 1, 6), inkM), creases: [-1, 1].map(() => new T.Mesh(tubeGeo(T, 6, 5), inkM)) };
  for (const m of [mouth.inner, mouth.tongue, mouth.tUp, mouth.tLo, mouth.lipU, mouth.lipL, ...mouth.creases]) { m.frustumCulled = false; head.add(m); }
  mouth.inner.renderOrder = 1; mouth.tongue.renderOrder = 2; mouth.tUp.renderOrder = mouth.tLo.renderOrder = 3;
  // fx
  const blushM = new T.MeshBasicMaterial({ color: '#ff7a96', transparent: true, opacity: 0, depthWrite: false });
  const onSurf = (m, x, y, off) => { const c = surf(x, y, off); m.position.set(...c); m.quaternion.setFromUnitVectors(new T.Vector3(0, 0, 1), new T.Vector3(...c).normalize()); head.add(m); return m; };
  const blush = [-1, 1].map((s) => { const b = onSurf(new T.Mesh(new T.CircleGeometry(0.036, 20), blushM), s * 0.135, -0.05, 0.003); b.scale.y = 0.58; return b; });
  const waterM = softToon(T, '#8fd8ff', { rim: '#ffffff', rimK: 0.6, transparent: true, opacity: 0.9 }); const tearM = softToon(T, '#8fd8ff', { rim: '#ffffff', rimK: 0.6, transparent: true, opacity: 0.9, depthWrite: false }); // own material: tears fade without hiding sweat
  const dropGeo = (() => { const pts = []; for (let i = 0; i <= 12; i++) { const a = (i / 12) * Math.PI; pts.push(new T.Vector2(Math.sin(a) * (1 - Math.cos(a)) * 0.5 * 0.9 + 1e-3, -Math.cos(a))); } return new T.LatheGeometry(pts, 14).rotateZ(Math.PI); })(); // round belly at the bottom, point on top (a real drop)
  const sweat = [0, 1].map((i) => { const d = new T.Mesh(dropGeo, waterM); d.scale.setScalar(0.03); head.add(d); return d; });
  const tears = [-1, 1].map((s) => { const pts = []; for (let i = 0; i < 8; i++) { const k = i / 7; pts.push(surf(s * (0.1 + 0.03 * k), -0.03 - 0.16 * k, 0.004)); }
    const m = new T.Mesh(tubeGeo(T, 8, 6), tearM); tubeSet(m.geometry, pts, (k) => 0.008 + 0.006 * k, outN); m.frustumCulled = false; head.add(m);
    const drop = new T.Mesh(dropGeo, tearM); drop.scale.setScalar(0.022); head.add(drop); return { m, drop, s, pts }; });
  const vein = new T.Group(); { const vm = new T.MeshBasicMaterial({ color: '#ff2a3a' }); for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + Math.PI / 4; const arc = new T.Mesh(new T.TorusGeometry(0.018, 0.0045, 5, 12, Math.PI * 0.62), vm);
    arc.position.set(Math.cos(a) * 0.022, Math.sin(a) * 0.022, 0); arc.rotation.z = a + Math.PI * 0.69; vein.add(arc); } onSurf(vein, 0.12, 0.15, 0.004); }
  const gloom = new T.Group(); { const gm = new T.MeshBasicMaterial({ color: '#6f7dff', transparent: true, opacity: 0.8, depthWrite: false });
    for (let k = 0; k < 6; k++) { const x = -0.1 + k * 0.04, pts = []; for (let i = 0; i < 6; i++) pts.push(surf(x, 0.2 - i * 0.017 - (k % 2) * 0.01, 0.003));
      const m = new T.Mesh(tubeGeo(T, 6, 4), gm); tubeSet(m.geometry, pts, (q) => 0.0035 * (1 - q * 0.6), outN); gloom.add(m); } head.add(gloom); }
  // scarf (hero): striped cloth tails + knot (stickman.js clothScarf) with a collar wrap
  let scarf = null;
  if (o.scarf ?? hero) {
    const sc = document.createElement('canvas'); sc.width = 64; sc.height = 256; const sg = sc.getContext('2d'); sg.fillStyle = '#ff2e3f'; sg.fillRect(0, 0, 64, 256);
    for (let i = 0; i < 6; i++) { sg.fillStyle = i % 2 ? '#ffffff' : '#b3121f'; sg.fillRect(0, 30 + i * 36, 64, 12); } for (let y = 0; y < 256; y += 3) { sg.fillStyle = `rgba(0,0,0,${0.05 + 0.05 * (y % 2)})`; sg.fillRect(0, y, 64, 1); }
    for (let x = 0; x < 64; x += 8) { sg.fillStyle = '#b3121f'; sg.fillRect(x, 244, 4, 12); }
    const stx = new T.CanvasTexture(sc); stx.colorSpace = T.SRGBColorSpace; const cloth = softToon(T, '#ffffff', { side: T.DoubleSide, map: stx, rimK: 0.15 });
    const N = 14, mkT = () => { const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(new Float32Array((N + 1) * 2 * 3), 3)); const uv = new Float32Array((N + 1) * 4); for (let i = 0; i <= N; i++) uv.set([0, 1 - i / N, 1, 1 - i / N], i * 4); geo.setAttribute('uv', new T.BufferAttribute(uv, 2)); const idx = []; for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(idx); const m = new T.Mesh(geo, cloth); m.castShadow = true; m.frustumCulled = false; g.add(m); return m; };
    const knot = new T.Mesh(new T.TorusGeometry(0.052, 0.03, 14, 32), cloth); knot.castShadow = true; g.add(knot); outline(T, knot, 0.006, lineC);
    const bump = new T.Mesh(new T.SphereGeometry(0.038, 16, 12), cloth); bump.scale.set(1, 0.85, 0.9); g.add(bump); outline(T, bump, 0.005, lineC);
    scarf = { N, tails: [mkT(), mkT()], knot, bump };
  }
  const st = { o, g, head, eyes, brows, mouth, bones: { ...bones, torso: torsoAnchor }, limbs: bones, joints, hands: { L: [0, 0, 0], R: [0, 0, 0] }, handRigs: hands, shoes, scarf, blush, sweat, tears, vein, gloom, nose, lids: [], bags: [], mouths: {}, hero };
  // ---------- pose ----------
  const up = new T.Vector3(0, 1, 0), v3 = new T.Vector3(), M4 = new T.Matrix4(), X = new T.Vector3(), Y = new T.Vector3(), Z = new T.Vector3(), Sd = new T.Vector3();
  function boneTo(m, a, b, r0, sx = 1, sz = 1) { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz); m.visible = L > 1e-4; if (!m.visible) return;
    m.position.set(a[0], a[1], a[2]); m.scale.set(r0 * sx, L, r0 * sz); m.quaternion.setFromUnitVectors(up, v3.set(dx / L, dy / L, dz / L)); }
  st.pose = (p, t = 0) => {
    const f = p.f ?? 1, lean = p.lean ?? 0, rot = p.rot ?? 0, cr = Math.cos(rot), sr = Math.sin(rot), cl = Math.cos(-lean * f), sl = Math.sin(-lean * f);
    const tw = p.twist ?? 0, ct = Math.cos(tw), stw = Math.sin(tw), hp = p.hip ?? 0, ch = Math.cos(hp), shp = Math.sin(hp), ro = p.roll ?? 0, cro = Math.cos(ro), sro = Math.sin(ro);
    const TW = ([x, y, z]) => [x * ct - z * stw * f, y, z * ct + x * stw * f], HP = ([x, y, z]) => [x * ch - z * shp * f, y, z * ch + x * shp * f], RO = ([x, y, z]) => [x, y * cro - z * sro, z * cro + y * sro];
    const Rr = ([x, y, z]) => [x * cr - y * sr, x * sr + y * cr, z], RL = ([x, y, z]) => [x * cl - y * sl, x * sl + y * cl, z];
    const TU = (q) => Rr(RL(q)), TL = (q) => Rr(q), TUA = (q) => TU(RO(TW(q)));
    const dir = (a) => [f * Math.sin(a), -Math.cos(a)];
    const step3 = (q, a, ab, side, l) => { if (!ab) { const d = dir(a); return [q[0] + d[0] * l, q[1] + d[1] * l, q[2]]; } const c = Math.cos(ab); return [q[0] + f * Math.sin(a) * c * l, q[1] - Math.cos(a) * c * l, q[2] + side * Math.sin(ab) * l]; };
    const arm = (a, z) => { const sd = Math.sign(z); const s = [0, 0.56, z]; const e = step3(s, a[0], a[2] ?? 0, sd, 0.31); const h = step3(e, a[0] + (a[1] ?? 0), a[3] ?? a[2] ?? 0, sd, 0.3); return [s, e, h]; };
    const leg = (a, z) => { const sd = Math.sign(z); const h = [0, 0, z]; const k = step3(h, a[0], a[2] ?? 0, sd, 0.42); const an = step3(k, a[0] - (a[1] ?? 0), a[2] ?? 0, sd, 0.42); return [h, k, an]; };
    const [sL, eL, hL] = arm(p.aL ?? [0.18, 0.25], -0.095).map(TUA), [sR, eR, hR] = arm(p.aR ?? [-0.12, 0.2], 0.095).map(TUA);
    const [pL, kL, aL] = leg(p.lL ?? [0.1, 0.06], -0.072).map((q) => TL(HP(q))), [pR, kR, aR] = leg(p.lR ?? [-0.1, 0.06], 0.072).map((q) => TL(HP(q)));
    const pel = [0, 0, 0], c = TU(RO([0, 0.6, 0])), neckTop = TU(RO([0, 0.75, 0]));
    boneTo(bones.torso, TU(RO([0, -0.02, 0])), TU(RO([0, 0.6, 0])), RAD.torso, 0.9, 1.12); boneTo(bones.neck, TU(RO([0, 0.58, 0])), neckTop, RAD.neck);
    torsoAnchor.position.set(c[0] / 2, c[1] / 2, c[2] / 2); torsoAnchor.quaternion.copy(bones.torso.quaternion);
    boneTo(bones.uaL, sL, eL, RAD.ua); boneTo(bones.faL, eL, hL, RAD.fa); boneTo(bones.uaR, sR, eR, RAD.ua); boneTo(bones.faR, eR, hR, RAD.fa);
    boneTo(bones.thL, pL, kL, RAD.th); boneTo(bones.shL, kL, aL, RAD.sh); boneTo(bones.thR, pR, kR, RAD.th); boneTo(bones.shR, kR, aR, RAD.sh);
    const put = (m, q) => m.position.set(q[0], q[1], q[2]);
    put(joints.pelvis, pel); put(joints.chest, c); put(joints.shL, sL); put(joints.shR, sR); put(joints.elL, eL); put(joints.elR, eR); put(joints.hpL, pL); put(joints.hpR, pR); put(joints.knL, kL); put(joints.knR, kR); put(joints.anL, aL); put(joints.anR, aR);
    // hands: frame from forearm direction + body side; palm roll; thumb toward the facing side
    for (const [s, w, el, sd] of [['L', hL, eL, -1], ['R', hR, eR, 1]]) {
      const H = hands[s]; Y.set(w[0] - el[0], w[1] - el[1], w[2] - el[2]).normalize(); const sv = TUA([0, 0, sd]); Sd.set(sv[0], sv[1], sv[2]);
      Z.copy(Sd).addScaledVector(Y, -Sd.dot(Y)); if (Z.lengthSq() < 1e-4) Z.set(f, 0, 0).addScaledVector(Y, -Y.x * f); Z.normalize(); X.crossVectors(Y, Z);
      const cc = -sd * f, r = (p['palm' + s] ?? 0) * cc, cs = Math.cos(r), sn = Math.sin(r); const X2 = X.clone().multiplyScalar(cs).addScaledVector(Z, sn), Z2 = Z.clone().multiplyScalar(cs).addScaledVector(X, -sn);
      M4.makeBasis(X2, Y, Z2); H.g.quaternion.setFromRotationMatrix(M4); put(H.g, w);
      const hv = p['hand' + s] !== undefined ? handVec(p['hand' + s]) : (() => { const k = p['curl' + s] ?? 0.35; return [k * 0.9, k, k * 1.08, k * 1.15, 0.15, 0.06]; })();
      poseHand(H, hv, cc);
    }
    st.hands = { L: hL, R: hR };
    // shoes: flat on the ground when planted (sole bottom = ankle - 0.06), follow the shin when lifted
    for (const [s, an, kn] of [['L', aL, kL], ['R', aR, kR]]) { const sh = shoes[s]; let sx = an[0] - kn[0], sy = an[1] - kn[1]; const L = Math.hypot(sx, sy) || 1; sx /= L; sy /= L;
      const px = f > 0 ? -sy : sy, py = f > 0 ? sx : -sx; const pitchShin = Math.atan2(py, px * f);
      const wy = (p.y ?? 0) + an[1] * Math.cos(rot); const plantK = Math.min(1, Math.max(0, 1 - (wy - 0.065) / 0.09)); const pitch = pitchShin * (1 - plantK) + (p['toe' + s] ?? 0);
      put(sh, an); sh.rotation.set(0, f < 0 ? Math.PI : 0, pitch); }
    // head
    const P = faceParams(p.emo ?? V1FACE[p.face]); const hc = TU(RO([0, 0.9, 0])); head.position.set(hc[0], hc[1], hc[2]);
    head.rotation.set(-ro * 0.6 + (p.cock ?? 0) + P.headTilt * 0.5, (p.yaw ?? f * 0.45) + (p.turn ?? 0), rot - lean * f + (p.tilt ?? 0) + P.headNod * 0.6);
    face(P, p, t);
    const q = p.squash ?? 0; g.scale.set(base / Math.sqrt(1 + q), base * (1 + q), base / Math.sqrt(1 + q));
    g.position.set(p.x ?? 0, (p.y ?? 0) * base * (1 + q), p.z ?? 0);
    if (scarf) { clothScarf(st, TU(RO([0, 0.64, 0])), p, t); const n = TU(RO([0, 0.655, 0])); scarf.knot.position.set(...n); scarf.knot.quaternion.setFromUnitVectors(Z.set(0, 0, 1), v3.set(neckTop[0] - c[0], neckTop[1] - c[1], neckTop[2] - c[2]).normalize());
      const fw = TU(RO([0.05 * f, 0.635, 0.035])); scarf.bump.position.set(...fw); }
  };
  // ---------- face ----------
  function face(P, p, t) {
    const seed = (o.seed ?? 0) * 1.7, talk = typeof p.talk === 'number' ? { open: p.talk, round: 0, wide: 0, beat: 0 } : p.talk ?? { open: 0, round: 0, wide: 0, beat: 0 };
    // blinks: every ~3.4 s (seeded), sometimes double; half-speed open
    const ph = (t + seed) % 3.4, b1 = ph < 0.16 ? Math.sin((ph / 0.16) * Math.PI) ** 0.7 : 0, ph2 = (t + seed * 2.1) % 9.7, b2 = ph2 > 0.22 && ph2 < 0.38 ? Math.sin(((ph2 - 0.22) / 0.16) * Math.PI) : 0;
    const blink = p.blink ?? Math.max(b1, b2);
    const dart = [Math.sin(Math.floor((t + seed) * 1.3) * 12.9) * 0.12, Math.sin(Math.floor((t + seed) * 1.3) * 7.3) * 0.08];
    const lk = p.gaze ?? p.look ?? [0, 0], gx = lk[0] + P.gazeX + dart[0], gy = lk[1] + P.gazeY + dart[1];
    eyes.forEach(({ ball, up: lu, lo, s, qi }) => { const u = ball.material.uniforms; u.glow.value = Math.max(0, p.eyeGlow ?? 0); v3.set(gx * 0.55 - s * 0.05, gy * 0.5, 1).normalize().applyQuaternion(qi); u.gaze.value.copy(v3);
      u.pupilR.value = 0.25 * Math.max(0.3, P.pupil); u.heart.value = P.heart;
      let eu = P.lidUp - (P.browKnit > 0.6 ? 0.05 : 0), el = P.lidLo; if (eu < el + 0.04) eu = el = (eu + el) / 2; eu = eu + (el + 0.02 - eu) * blink;
      lu.rotation.x = -Math.asin(Math.max(-1, Math.min(1, eu))); lo.rotation.x = -Math.asin(Math.max(-1, Math.min(1, el))); });
    // brows hug the skull: inner/outer heights, knit, asym, arch; micro-raise on talk beats
    const bt = talk.beat * 0.008;
    brows.forEach((m) => { const s = m.userData.s, asym = P.browAsym * (s < 0 ? 1 : -1); const pts = [];
      for (let i = 0; i < 12; i++) { const u = i / 11; const x = s * (0.034 - P.browKnit * 0.008 * (1 - u) + u * 0.104);
        const y = 0.152 + P.browY + bt + asym + P.browIn * (1 - u) ** 1.5 + P.browOut * u ** 1.5 + P.arch * 0.012 * Math.sin(Math.PI * u) - P.browKnit * 0.006 * (1 - u); pts.push(surf(x, y, 0.006)); }
      tubeSet(m.geometry, pts, (u) => 0.0125 * (1 - 0.6 * u) + 0.002, outN); });
    // mouth
    const open = Math.min(1.1, P.open + talk.open * (1 - P.open * 0.6)), round = Math.min(1, P.round + talk.round * 0.6), w = P.w * (1 + talk.wide * 0.2 - round * 0.35) * (1 + 0.1 * Math.max(0, P.smile));
    const cy = -0.112 + 0.008 * P.smile, gap = open * 0.105, pu = 0.22 + 0.4 * P.upper;
    const U = [], L = [], N = MN; const prof = (u) => (1 - u * u) ** (0.62 - 0.2 * round);
    for (let i = 0; i <= N; i++) { const u = (i / N) * 2 - 1, side = u < 0 ? P.smile + P.smirk : P.smile - P.smirk; const curve = side * 0.03 * u * u - 0.004 * P.smile * (1 - u * u);
      const x = u * w, sneer = P.upper * 0.012 * Math.max(0, 1 - Math.abs(u + 0.35 * P.smirk) * 1.6); U.push([x, cy + curve + gap * pu * prof(u) + sneer * open]); L.push([x, cy + curve - gap * (1 - pu) * prof(u)]); }
    const S3 = (a, off) => surf(a[0], a[1], off);
    stripSet(mouth.inner.geometry, U, L, 0.0015); mouth.inner.visible = open > 0.02;
    const tz = (u) => Math.max(0, 1 - Math.max(0, Math.abs(u) - 0.7) / 0.2), uu = (i) => (i / N) * 2 - 1;
    stripSet(mouth.tUp.geometry, U.map((a) => [a[0], a[1] - 0.003]), U.map((a, i) => [a[0], Math.max(a[1] - 0.003 - 0.026 * P.teeth * tz(uu(i)), L[i][1])]), 0.0028);
    stripSet(mouth.tLo.geometry, L.map((a, i) => [a[0], Math.min(a[1] + 0.003 + 0.018 * P.teethLo * tz(uu(i)), U[i][1])]), L.map((a) => [a[0], a[1] + 0.003]), 0.0028);
    mouth.tUp.visible = P.teeth > 0.02 && open > 0.02; mouth.tLo.visible = P.teethLo > 0.02 && open > 0.02;
    stripSet(mouth.tongue.geometry, L.map((a, i) => { const k = Math.max(0, 1 - (uu(i) / 0.6) ** 2); return [a[0], Math.max(a[1], Math.min(a[1] + 0.04 * P.tongue * k, U[i][1] - 0.004))]; }), L, 0.0022);
    mouth.tongue.visible = P.tongue > 0.02 && open > 0.1;
    const lipR = (u) => 0.0055 + 0.0055 * Math.sin(Math.PI * u) ** 0.5;
    tubeSet(mouth.lipU.geometry, U.map((a) => S3(a, 0.004)), lipR, outN); tubeSet(mouth.lipL.geometry, L.map((a) => S3(a, 0.004)), (u) => lipR(u) * (open > 0.05 ? 0.85 : 1), outN);
    mouth.creases.forEach((m, k) => { const s = k ? 1 : -1, side = s < 0 ? P.smile + P.smirk : P.smile - P.smirk, v = Math.max(0, side - 0.45); m.visible = v > 0.01;
      if (m.visible) { const c0 = U[s < 0 ? 0 : N]; const pts = []; for (let i = 0; i < 6; i++) { const q = i / 5; pts.push(surf(c0[0] + s * (0.012 + 0.008 * Math.sin(q * 2.4)), c0[1] + 0.022 - q * 0.04 * Math.min(1, v * 2), 0.004)); } tubeSet(m.geometry, pts, (q) => 0.004 * Math.sin(Math.PI * q) + 0.001, outN); } });
    // fx
    blushM.opacity = Math.min(0.8, P.blush * 0.8 + (p.blush ? 0.6 : 0));
    const sw = Math.max(P.sweat, p.sweat ? 1 : 0); sweat.forEach((d, i) => { d.visible = sw > 0.05; const ph = (t * 0.7 + i * 0.47) % 1; const x = (i ? 0.19 : -0.2), y = 0.12 - ph * 0.2; d.position.set(...surf(x, y, 0.012)); d.scale.setScalar(0.03 * sw * (1 - ph * 0.3)); });
    tears.forEach(({ m, drop, s, pts }) => { m.visible = drop.visible = P.tears > 0.05; m.material.opacity = 0.9 * P.tears; const ph = (t * 1.1 + (s > 0 ? 0.4 : 0)) % 1; const k = Math.min(7, Math.floor(ph * 7)), fr = ph * 7 - k; const a = pts[k], b = pts[Math.min(7, k + 1)];
      drop.position.set(a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr - 0.012, a[2] + (b[2] - a[2]) * fr + 0.004); drop.scale.setScalar(0.02 * P.tears); });
    vein.visible = P.vein > 0.05; vein.scale.setScalar(Math.max(0.01, P.vein * (1 + 0.15 * Math.sin(t * 14))));
    gloom.visible = P.pale > 0.05; gloom.children.forEach((m) => (m.material.opacity = 0.8 * P.pale));
  }
  st.pose({}, 0);
  return st;
}
