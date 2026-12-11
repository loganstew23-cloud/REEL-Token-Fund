// Sets for "What if every animal attacked humans at once?" (L9 stick man standard)
// E eye void, F farm, S savanna, Q weight-scale studio, M macro grass, B bunker, plus city C extras (window ledge, power pole, window lights).
import { makeBalance } from '/engine/kit/balance.js';
import * as THREE from 'three';
import { toon, outline } from '/engine/kit/toon.js';
import { makeSkyDome, makeRidges, grassClumps, groundDetailTex, forest } from '/engine/kit/nature.js';
import { makeSwarmGeo } from '/engine/kit/ant.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { H, sm, lerp, canvasTex, glowTex, puffTex, fbm2, bx, boxUV, smokeTex } from '/engine/kit/util.js';

export const U = { uTime: { value: 0 } }; // shared sway clock
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), SV = new THREE.Vector3();
function lights(G, { key = '#fff1d6', ki = 2.5, at = [30, 40, 20], sky = '#d6ecff', grd = '#7a6a48', hi = 1.25, box = 30, target = [0, 0, 0], rim = '#cfe6ff' } = {}) {
  const d = new THREE.DirectionalLight(key, ki); d.position.set(at[0] + target[0], at[1], at[2] + target[2]); d.target.position.set(...target); G.add(d); G.add(d.target); d.castShadow = true;
  d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0004; d.shadow.normalBias = 0.04; d.shadow.radius = 3; Object.assign(d.shadow.camera, { left: -box, right: box, top: box, bottom: -box, near: 1, far: 200 });
  const h = new THREE.HemisphereLight(sky, grd, hi); G.add(h); const r = new THREE.DirectionalLight(rim, 1.0); r.position.set(-at[0], at[1] * 0.6, -at[2]); G.add(r); return { d, h, r };
}
const mesh = (geo, mat, G, o = 0.02, sh = true) => { const m = new THREE.Mesh(geo, mat); m.castShadow = sh; m.receiveShadow = true; if (o) outline(THREE, m, o); G.add(m); return m; };

// ---------- E: void of animal eyes (hook end) ----------
// eye void: each instance is one animal head in the dark — a rim-lit silhouette (species shape) with a pair of
// species-specific eyes and tapetum eyeshine. types: 0 cat (vertical slit), 1 goat (horizontal bar), 2 wolf (round),
// 3 owl (huge round, close-set), 4 snake (thin slit, flat head), 5 croc (slit, gold veins, low wide head)
const EYE_VS = `attribute float aOpen; attribute float aType; attribute vec3 aCol; varying vec2 vP; varying float vOpen; varying float vType; varying vec3 vCol;
  void main(){ vP = (uv - 0.5) * vec2(1.6, 1.2); vOpen = aOpen; vType = aType; vCol = aCol; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }`;
const EYE_FS = `varying vec2 vP; varying float vOpen; varying float vType; varying vec3 vCol; uniform float uSlit; uniform float uT;
  float tri(vec2 p, vec2 a, vec2 b, vec2 c){ vec2 e0=b-a,e1=c-b,e2=a-c; vec2 v0=p-a,v1=p-b,v2=p-c; float s=sign(e0.x*e2.y-e0.y*e2.x);
    vec2 pq0=v0-e0*clamp(dot(v0,e0)/dot(e0,e0),0.,1.),pq1=v1-e1*clamp(dot(v1,e1)/dot(e1,e1),0.,1.),pq2=v2-e2*clamp(dot(v2,e2)/dot(e2,e2),0.,1.);
    vec2 d=min(min(vec2(dot(pq0,pq0),s*(v0.x*e0.y-v0.y*e0.x)),vec2(dot(pq1,pq1),s*(v1.x*e1.y-v1.y*e1.x))),vec2(dot(pq2,pq2),s*(v2.x*e2.y-v2.y*e2.x))); return -sqrt(d.x)*sign(d.y); }
  float ell(vec2 p, vec2 r){ float k = length(p / r); return (k - 1.) * min(r.x, r.y); }
  void main(){ int ty = int(vType + 0.5); vec2 p = vP; float side = sign(p.x); float ax = abs(p.x);
    float sep = ty == 3 ? 0.27 : ty == 4 ? 0.2 : ty == 5 ? 0.3 : 0.33, R = ty == 3 ? 0.23 : ty == 4 ? 0.12 : ty == 5 ? 0.14 : 0.19, ey = ty == 5 ? 0.05 : 0.;
    // head silhouette (signed distance, <0 inside)
    float d;
    if (ty == 0) d = min(ell(p - vec2(0., -0.1), vec2(0.6, 0.42)), tri(vec2(ax, p.y), vec2(0.2, 0.18), vec2(0.58, 0.12), vec2(0.5, 0.56)));
    else if (ty == 1) d = min(ell(p - vec2(0., -0.12), vec2(0.5, 0.44)), ell(vec2(ax - 0.62, p.y - 0.02), vec2(0.2, 0.07)));
    else if (ty == 2) d = min(ell(p - vec2(0., -0.12), vec2(0.62, 0.44)), tri(vec2(ax, p.y), vec2(0.16, 0.2), vec2(0.55, 0.12), vec2(0.42, 0.58)));
    else if (ty == 3) d = min(ell(p - vec2(0., -0.08), vec2(0.66, 0.5)), tri(vec2(ax, p.y), vec2(0.3, 0.3), vec2(0.62, 0.22), vec2(0.6, 0.56)));
    else if (ty == 4) d = ell(p - vec2(0., -0.04), vec2(0.42, 0.2));
    else d = ell(p - vec2(0., -0.03), vec2(0.7, 0.16));
    vec2 q = vec2((ax - sep) / R, (p.y - ey) / R); float er = length(q);
    float lid = pow(max(0., 1. - q.x * q.x), 0.75) * vOpen * (ty == 3 ? 0.95 : ty >= 4 ? 0.7 : 0.62); float ins = lid - abs(q.y);
    float glow = exp(-er * er * 0.9) * vOpen; // eyeshine halo
    if (ins >= 0. && abs(q.x) <= 1.) {
      vec3 iris = vCol; float r = length(q * vec2(1., 1.2)); vec3 c = mix(iris * 1.35, iris * 0.35, smoothstep(0., 1.0, r));
      float ang = atan(q.y, q.x); c *= 0.85 + 0.15 * sin(ang * 23. + r * 9.); // iris fibres
      if (ty == 5) c += vec3(0.5, 0.3, 0.05) * smoothstep(0.05, 0., abs(sin(ang * 7.) * r - 0.1)) * 0.5; // croc veins
      float pup;
      if (ty == 0) pup = step(abs(q.x + side * 0.04), uSlit * 1.3 * (1. - q.y * q.y * 0.7));
      else if (ty == 1) pup = step(abs(q.y), 0.2 * vOpen) * step(abs(q.x), 0.62);
      else if (ty == 2) pup = step(r, 0.34);
      else if (ty == 3) pup = step(r, 0.52 + 0.04 * sin(uT * 2.));
      else if (ty == 4) pup = step(abs(q.x), 0.07 * (1. - q.y * q.y));
      else pup = step(abs(q.x), 0.12 * (1. - q.y * q.y * 0.8));
      c = mix(c, vec3(0.005), pup);
      float gl = smoothstep(0.16, 0.08, length(q - vec2(-0.3, 0.28))); c = mix(c, vec3(1.), gl * step(0.15, vOpen) * 0.95);
      c *= smoothstep(-0.02, 0.08, ins) * 0.75 + 0.25; gl_FragColor = vec4(c, 1.); return; }
    if (ins > -0.08 && abs(q.x) <= 1.05) { gl_FragColor = vec4(0.0006, 0.0006, 0.001, 1.); return; } // lids
    // silhouette with cool rim light from above-left, plus faint eyeshine spill
    float a = smoothstep(0.012, -0.01, d); vec2 g = normalize(vec2(dFdx(d), dFdy(d)) + 1e-5);
    float rim = smoothstep(-0.035, 0., d) * a * max(0., dot(g, normalize(vec2(-0.45, 1.))));
    vec3 col = vec3(0.0012, 0.0012, 0.002) + vec3(0.3, 0.42, 0.65) * rim * 0.07 + vCol * glow * 0.025;
    float ha = max(a, glow * 0.35 * (1. - a));
    if (ha < 0.01) discard;
    gl_FragColor = vec4(a > 0.01 ? col : vCol * glow * 0.12, ha); }`;
export function buildEyes(G, fx) {
  const N = 1100; const geo = new THREE.PlaneGeometry(1.6, 1.2); const mat = new THREE.ShaderMaterial({ vertexShader: EYE_VS, fragmentShader: EYE_FS, uniforms: { uSlit: { value: 0.1 }, uT: { value: 0 } }, fog: false, transparent: true, depthWrite: false });
  const SP = [['#c6e03a', 0.24], ['#e8a838', 0.14], ['#ffd21a', 0.2], ['#ff8a1a', 0.12], ['#9cff3a', 0.15], ['#ffe27a', 0.15]].map(([c, w]) => [new THREE.Color(c), w]);
  const pick = (u) => { let a = 0; for (let k = 0; k < SP.length; k++) { a += SP[k][1]; if (u < a) return k; } return 0; };
  const list = []; for (let i = 0; i < N; i++) { const r = 1.4 + Math.sqrt(H(i, 1)) * 30, a = H(i, 2) * 6.283, z = -2 - H(i, 3) * 60; const x = Math.cos(a) * r * 0.7, y = Math.sin(a) * r * 1.15;
    const ty = pick(H(i, 7)); const s = (0.45 + H(i, 4) * 0.8 + (-z) * 0.012) * (ty === 3 ? 1.15 : ty >= 4 ? 0.9 : 1); list.push({ x, y, z, s, ty, d: Math.hypot(x, y) / 30 + (-z) / 120, ph: H(i, 5) * 6, tilt: (H(i, 6) - 0.5) * (ty === 3 ? 0.6 : 0.3) }); }
  list.sort((A, B) => A.z - B.z);
  { const c = list.findIndex((e) => e.ty === 0); [list[0], list[c]] = [list[c], list[0]]; } // instance 0 alone fills the closing shot: a cat, so the end loops to the opening cat // far first: painter's order for the soft silhouettes
  const im = new THREE.InstancedMesh(geo, mat, N); im.frustumCulled = false; const open = new Float32Array(N), type = new Float32Array(N), col = new Float32Array(N * 3);
  list.forEach((e, i) => { const c = SP[e.ty][0].clone().offsetHSL((H(i, 8) - 0.5) * 0.04, 0, (H(i, 9) - 0.5) * 0.1); col.set([c.r, c.g, c.b], i * 3); type[i] = e.ty; });
  im.geometry.setAttribute('aOpen', new THREE.InstancedBufferAttribute(open, 1)); im.geometry.setAttribute('aType', new THREE.InstancedBufferAttribute(type, 1)); im.geometry.setAttribute('aCol', new THREE.InstancedBufferAttribute(col, 3));
  G.add(im); fx.eyes = { im, open, list, mat };
}
export function updateEyes(fx, t, t0) {
  const E = fx.eyes; const k = t - t0; E.mat.uniforms.uSlit.value = 0.09 + 0.05 * Math.sin(t * 3) ** 2; E.mat.uniforms.uT.value = t;
  E.list.forEach((e, i) => { const o = sm(e.d * 1.4, e.d * 1.4 + 0.25, k); const bw = Math.sin(t * 0.7 + e.ph * 3); const blink = bw > 0.985 ? 0.15 : e.ty === 3 && bw > 0.96 ? 0.5 : 1; E.open[i] = o * blink;
    const tilt = e.tilt + (e.ty === 3 ? 0.35 * Math.sin(t * 0.9 + e.ph) ** 3 : 0), sway = e.ty === 4 ? Math.sin(t * 1.6 + e.ph) * 0.12 : 0;
    EE.set(0, 0, tilt); QQ.setFromEuler(EE); M4.compose(V1.set(e.x + sway, e.y + Math.sin(t * 0.8 + e.ph) * 0.05, e.z), QQ, SV.setScalar(e.s * (0.85 + 0.15 * o))); E.im.setMatrixAt(i, M4); });
  E.im.geometry.attributes.aOpen.needsUpdate = true; E.im.instanceMatrix.needsUpdate = true;
}

// ---------- shared outdoor ground ----------
function ground(G, { size = 400, c0 = '#6aa84a', c1 = '#4f8f36', c2 = '#9cc25a', dirt = null, h = (x, z) => 0 }) {
  const geo = new THREE.PlaneGeometry(size, size, 220, 220).rotateX(-Math.PI / 2); const p = geo.attributes.position; const col = new Float32Array(p.count * 3), c = new THREE.Color();
  const A = new THREE.Color(c0), B = new THREE.Color(c1), C = new THREE.Color(c2);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, h(x, z)); const n = fbm2(x * 0.05 + 3, z * 0.05, 4), n2 = fbm2(x * 0.3, z * 0.3 + 5, 2);
    c.copy(A).lerp(B, Math.min(1, Math.max(0, (n - 0.42) * 3))); if (n2 > 0.6) c.lerp(C, 0.45); if (dirt) { const d = dirt(x, z); if (d > 0) c.lerp(new THREE.Color('#b08a5a'), Math.min(1, d)); } col.set([c.r, c.g, c.b], i * 3); }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals(); const det = groundDetailTex(THREE); det.repeat.set(size / 4, size / 4);
  const m = new THREE.Mesh(geo, toon(THREE, '#ffffff', { vertexColors: true, map: det })); m.receiveShadow = true; G.add(m); return m;
}
function scatter(n, f) { const pts = []; for (let i = 0; i < n; i++) { const r = f(i); if (r) pts.push(r); } return pts; }

// ---------- F: farm (barn, fence, farmhouse, silo, hay) ----------
export const FARM = { barn: [0, -14], house: [-16, -6], fenceZ: -2, bull: [9, -9] };
function plankTex(base = '#b8322a', trim = '#f2ece0', vertical = true) { return canvasTex(512, 512, (x, w) => { x.fillStyle = base; x.fillRect(0, 0, w, w); const n = 16;
  for (let i = 0; i < n; i++) { const v = H(i, 3) * 26 - 13; const c = new THREE.Color(base).offsetHSL(0, 0, v / 255); x.fillStyle = '#' + c.getHexString(); if (vertical) x.fillRect(i * w / n + 2, 0, w / n - 4, w); else x.fillRect(0, i * w / n + 2, w, w / n - 4);
    for (let k = 0; k < 40; k++) { x.fillStyle = `rgba(0,0,0,${0.05 + H(i, k) * 0.07})`; if (vertical) x.fillRect(i * w / n + 4 + H(k, i) * (w / n - 8), H(k + 3, i) * w, 1.5, 20 + H(k, i + 9) * 50); else x.fillRect(H(k + 3, i) * w, i * w / n + 4 + H(k, i) * (w / n - 8), 20 + H(k, i + 9) * 50, 1.5); }
    x.fillStyle = 'rgba(0,0,0,0.35)'; if (vertical) x.fillRect(i * w / n, 0, 2, w); else x.fillRect(0, i * w / n, w, 2); } }, [1, 1]); }
// Barn interior (barn-local: opening at z=+6, inside x ±4.76, z ±5.76): weathered inner planks, straw floor with loose straws,
// timber posts + tie beams, hay loft over the back half with stacked bales, ladder, stalls with gates, nesting boxes, feed sacks,
// a hanging lantern (warm point light) and sun shafts through the loft door. Dim warm palette so it reads as a dark interior.
function buildBarnInside(B) {
  const inT = plankTex('#5e3f27', '#fff', true); inT.wrapS = inT.wrapT = THREE.RepeatWrapping; const inner = toon(THREE, '#ffffff', { map: inT });
  const timber = toon(THREE, '#5a3c22'), dark = toon(THREE, '#3a2616');
  const strawT = canvasTex(512, 512, (x, w) => { x.fillStyle = '#9c7a3a'; x.fillRect(0, 0, w, w); for (let i = 0; i < 2600; i++) { const a = H(i, 1) * 6.283, l = 6 + H(i, 2) * 22, px = H(i, 3) * w, py = H(i, 4) * w; x.strokeStyle = `hsl(${40 + H(i, 5) * 12},${45 + H(i, 6) * 25}%,${38 + H(i, 7) * 30}%)`; x.lineWidth = 1 + H(i, 8) * 1.5; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); } }, [3, 3]);
  const hayT = canvasTex(256, 256, (x, w) => { x.fillStyle = '#c9a24c'; x.fillRect(0, 0, w, w); for (let i = 0; i < 1400; i++) { const px = H(i, 11) * w, py = H(i, 12) * w, l = 8 + H(i, 13) * 18, a = (H(i, 14) - 0.5) * 0.6; x.strokeStyle = `hsl(${42 + H(i, 15) * 10},${50 + H(i, 16) * 20}%,${42 + H(i, 17) * 28}%)`; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); } x.fillStyle = 'rgba(80,50,20,0.5)'; x.fillRect(0, w * 0.3, w, 3); x.fillRect(0, w * 0.7, w, 3); });
  const hay = toon(THREE, '#ffffff', { map: hayT }), straw = toon(THREE, '#ffffff', { map: strawT });
  // inner lining (sits 1 cm inside the red shell, faces inward) + straw floor
  const lin = (w, h, x, y, z, ry) => { const m = mesh(boxUV(new THREE.BoxGeometry(w, h, 0.02), 3), inner, B, 0, false); m.position.set(x, y, z); m.rotation.y = ry; };
  lin(9.52, 6, 0, 3, -5.75, 0); lin(11.5, 6, -4.75, 3, 0, Math.PI / 2); lin(11.5, 6, 4.75, 3, 0, Math.PI / 2); lin(2.36, 6, -3.58, 3, 5.75, 0); lin(2.36, 6, 3.58, 3, 5.75, 0); lin(4.8, 1.6, 0, 5.2, 5.75, 0);
  const fl = mesh(new THREE.PlaneGeometry(9.5, 11.5), straw, B, 0, false); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.02;
  // loose straws scattered on the floor, thickest in the aisle and spilling out the door
  const st = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.006, 0.006, 0.28, 3).rotateZ(Math.PI / 2), toon(THREE, '#d8b45a'), 1400); const D = new THREE.Object3D();
  for (let i = 0; i < 1400; i++) { const z = -5.5 + H(i, 31) * 13.5, x = (H(i, 32) - 0.5) * (z > 5.8 ? 4 + (z - 5.8) * 1.2 : 9.2); D.position.set(x, 0.03 + H(i, 33) * 0.03, z); D.rotation.set(0, H(i, 34) * 6.283, (H(i, 35) - 0.5) * 0.3); D.scale.setScalar(0.6 + H(i, 36) * 0.8); D.updateMatrix(); st.setMatrixAt(i, D.matrix); st.setColorAt(i, new THREE.Color().setHSL(0.11 + H(i, 37) * 0.03, 0.55, 0.45 + H(i, 38) * 0.25)); }
  B.add(st);
  // posts + tie beams + loft floor over the back half
  const post = (x, z, h = 6) => mesh(new THREE.BoxGeometry(0.26, h, 0.26).translate(x, h / 2, z), timber, B, 0.015);
  for (const x of [-2.4, 2.4]) for (const z of [4.6, 1.2, -2.2, -5.5]) post(x, z);
  for (const z of [4.6, 1.2, -2.2]) mesh(new THREE.BoxGeometry(9.5, 0.28, 0.26).translate(0, 4.2, z), timber, B, 0.015);
  for (const x of [-2.4, 2.4]) mesh(new THREE.BoxGeometry(0.26, 0.28, 11.4).translate(x, 4.2, 0), timber, B, 0.015);
  const loftT = plankTex('#6a4628', '#fff', false); loftT.wrapS = loftT.wrapT = THREE.RepeatWrapping; mesh(boxUV(new THREE.BoxGeometry(9.5, 0.14, 4.9).translate(0, 4.42, -3.3), 2.5), toon(THREE, '#ffffff', { map: loftT }), B, 0.012);
  for (let i = 0; i < 26; i++) { const g = new THREE.BoxGeometry(0.06, 0.16 + H(i, 41) * 0.22, 0.012).translate(-4.6 + i * 0.36 + H(i, 42) * 0.1, 4.3 - H(i, 43) * 0.12, -0.84); mesh(g, toon(THREE, '#d2ac50'), B, 0, false); } // straw hanging off the loft edge
  // hay bales: stacked on the loft and in the front stalls
  const bale = (x, y, z, r = 0) => { const m = mesh(new THREE.BoxGeometry(1.1, 0.48, 0.55, 3, 2, 2), hay, B, 0.012); m.position.set(x, y + 0.24, z); m.rotation.y = r; return m; };
  for (let k = 0; k < 14; k++) bale(-4.0 + (k % 7) * 1.15, 4.49 + Math.floor(k / 7) * 0.48, -5.1 + (k % 2) * 0.1, (H(k, 51) - 0.5) * 0.1);
  for (let k = 0; k < 6; k++) bale(3.2 + (k % 2) * 0.9, 4.49, -3.6 + Math.floor(k / 2) * 0.62, 1.57);
  for (const [x, y, z, r] of [[-4.1, 0, 3.4, 0.1], [-4.1, 0.48, 3.5, -0.05], [-4.0, 0, 2.6, 1.6], [4.0, 0, -0.6, 0.2], [3.9, 0.48, -0.5, 1.5], [4.1, 0, 0.3, -0.1]]) bale(x, y, z, r);
  // ladder to the loft
  const lad = new THREE.Group(); lad.position.set(1.7, 0, -0.95); lad.rotation.x = -0.18; B.add(lad); for (const x of [-0.25, 0.25]) mesh(new THREE.BoxGeometry(0.07, 4.6, 0.07).translate(x, 2.3, 0), timber, lad, 0.008); for (let y = 0.35; y < 4.5; y += 0.4) mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 6).rotateZ(Math.PI / 2).translate(0, y, 0), timber, lad, 0);
  // stalls along both side walls: plank partitions + half gates
  const stall = toon(THREE, '#ffffff', { map: inT });
  for (const s of [-1, 1]) for (const z of [3.0, -0.4, -3.8]) { mesh(boxUV(new THREE.BoxGeometry(2.3, 1.45, 0.08).translate(s * 3.6, 0.73, z), 2), stall, B, 0.012); mesh(new THREE.BoxGeometry(2.3, 0.1, 0.12).translate(s * 3.6, 1.5, z), timber, B, 0.01); }
  for (const s of [-1, 1]) for (const z of [1.3, -2.1]) { const g = new THREE.Group(); g.position.set(s * 2.45, 0, z + 0.9); g.rotation.y = s * 0.5; B.add(g); for (const y of [0.35, 0.75, 1.15]) mesh(new THREE.BoxGeometry(0.06, 0.12, 1.6).translate(0, y, -0.8), timber, g, 0.008); mesh(new THREE.BoxGeometry(0.06, 1.2, 0.1).translate(0, 0.65, -1.6), timber, g, 0.008); }
  // nesting boxes on the back wall (where the hens live), straw spilling out
  for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) { const x = -2.0 + c * 1.0, y = 0.7 + r * 0.7, z = -5.45; mesh(new THREE.BoxGeometry(0.92, 0.62, 0.6).translate(x, y, z), dark, B, 0.01); const hole = mesh(new THREE.PlaneGeometry(0.74, 0.46), toon(THREE, '#20140c'), B, 0, false); hole.position.set(x, y + 0.02, z + 0.31); const sp = mesh(new THREE.SphereGeometry(0.3, 10, 6, 0, 6.283, 0, 1.2).scale(1.1, 0.35, 0.6), straw, B, 0, false); sp.position.set(x, y - 0.24, z + 0.22); }
  mesh(new THREE.BoxGeometry(5.2, 0.08, 0.3).translate(0, 0.38, -5.0), timber, B, 0.008); // perch board
  // feed sacks, trough, bucket, pitchfork against a post
  for (const [x, z, r] of [[2.0, 4.9, 0.3], [2.5, 5.0, -0.4], [2.25, 4.7, 1.2]]) { const m = mesh(new THREE.SphereGeometry(0.32, 14, 10).scale(1, 1.35, 0.8), toon(THREE, '#cdb88e'), B, 0.01); m.position.set(x, 0.4, z); m.rotation.y = r; }
  mesh(new THREE.BoxGeometry(2.0, 0.35, 0.5).translate(-3.6, 0.35, 0.9), timber, B, 0.01); mesh(new THREE.BoxGeometry(1.86, 0.06, 0.38).translate(-3.6, 0.5, 0.9), toon(THREE, '#c9a24c'), B, 0, false);
  mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.34, 18).translate(-1.9, 0.17, 4.6), toon(THREE, '#8a8e96'), B, 0.008);
  const pf = new THREE.Group(); pf.position.set(2.55, 0, 1.45); pf.rotation.z = 0.12; B.add(pf); mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.7, 6).translate(0, 0.95, 0), timber, pf, 0); for (const x of [-0.08, 0, 0.08]) mesh(new THREE.CylinderGeometry(0.01, 0.006, 0.32, 5).translate(x, 1.92, 0), toon(THREE, '#6a6e76'), pf, 0);
  // hanging lantern + warm light, sun shafts from the loft door and wall gaps, floating dust
  const lan = new THREE.Group(); lan.position.set(0, 3.2, 1.2); B.add(lan); mesh(new THREE.CylinderGeometry(0.006, 0.006, 1.0, 4).translate(0, 0.5, 0), dark, lan, 0); mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.26, 10), new THREE.MeshBasicMaterial({ color: '#ffd27a' }), lan, 0.006); mesh(new THREE.ConeGeometry(0.16, 0.1, 10).translate(0, 0.18, 0), dark, lan, 0.004);
  const pl = new THREE.PointLight('#ffb35a', 22, 13, 1.6); pl.position.set(0, 3.0, 1.2); B.add(pl);
  const shaftM = new THREE.MeshBasicMaterial({ color: '#ffe3a6', transparent: true, opacity: 0.12, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  for (const [x, w, rz] of [[-3.2, 0.5, 0.5], [-1.0, 0.35, 0.45], [1.8, 0.45, 0.55]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 7), shaftM); m.position.set(x, 2.6, -1.2 + x * 0.3); m.rotation.set(0.25, 0.3, rz); B.add(m); }
  const mp = []; for (let i = 0; i < 420; i++) mp.push((H(i, 61) - 0.5) * 9, 0.3 + H(i, 62) * 4, (H(i, 63) - 0.5) * 11);
  B.add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(mp, 3)), new THREE.PointsMaterial({ color: '#ffe6b0', size: 0.03, transparent: true, opacity: 0.6, depthWrite: false })));
}
export function buildFarm(G, fx) {
  fx.sky = makeSkyDome(THREE, { sun: [0.45, 0.42, -0.78], zenith: '#2c6fd8', horizon: '#d8ecfa', cover: 0.45 }); G.add(fx.sky);
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 140, r1: 420, h: 110, haze: '#d4e8f8', seed: 5, na: 600, nr: 70 }));
  fx.L = lights(G, { at: [36, 46, -40], box: 34, target: [0, 0, -8], grd: '#6f8a48' });
  const hgt = (x, z) => 0.6 * fbm2(x * 0.02, z * 0.02, 3) * Math.min(1, Math.hypot(x, z + 8) / 40) * 6 - 0.0;
  fx.h = (x, z) => (Math.hypot(x, z + 8) < 32 ? 0 : hgt(x, z));
  const path = (x, z) => { const d = Math.abs(x - Math.sin(z * 0.08) * 1.5 - 1); return z > -12 && z < 30 ? (1.6 - d) * 1.5 : 0; };
  ground(G, { size: 420, h: fx.h, dirt: (x, z) => Math.max(path(x, z), Math.hypot(x - FARM.barn[0], z - FARM.barn[1] - 6) < 5 ? 0.9 : 0) });
  // barn: red planks, white trim X doors, gambrel roof, hay loft
  const B = new THREE.Group(); B.position.set(FARM.barn[0], 0, FARM.barn[1]); G.add(B); fx.barn = B; const redT = plankTex(); redT.wrapS = redT.wrapT = THREE.RepeatWrapping; const red = toon(THREE, '#ffffff', { map: redT }), white = toon(THREE, '#f4efe4'), roofM = toon(THREE, '#5a5e66');
  // hollow shell (0.24 m plank walls) with a real door opening, so the doors open INTO the barn, not onto a painted wall
  const wall = (w, h, d, x, y, z) => boxUV(new THREE.BoxGeometry(w, h, d).translate(x, y, z), 4);
  mesh(mergeGeometries([wall(10, 6, 0.24, 0, 3, -5.88), wall(0.24, 6, 12, -4.88, 3, 0), wall(0.24, 6, 12, 4.88, 3, 0), wall(2.6, 6, 0.24, -3.7, 3, 5.88), wall(2.6, 6, 0.24, 3.7, 3, 5.88), wall(4.8, 1.6, 0.24, 0, 5.2, 5.88)]), red, B, 0.05);
  buildBarnInside(B);
  const gab = new THREE.Shape(); gab.moveTo(-5.2, 0); gab.lineTo(-4.2, 2.2); gab.lineTo(0, 3.6); gab.lineTo(4.2, 2.2); gab.lineTo(5.2, 0); gab.lineTo(-5.2, 0);
  for (const z of [6, -6]) { const g = boxUV(new THREE.ShapeGeometry(gab).translate(0, 6, 0), 4); g.translate(0, -6, 0); const m = mesh(g, red, B, 0.04); m.position.set(0, 6, z); m.rotation.y = z > 0 ? 0 : Math.PI; }
  const roofSide = (a0, a1, len) => { const g = new THREE.BoxGeometry(Math.hypot(a1[0] - a0[0], a1[1] - a0[1]) + 0.2, 0.2, len); const m = mesh(g, roofM, B, 0.05); m.position.set((a0[0] + a1[0]) / 2, 6 + (a0[1] + a1[1]) / 2 + 0.1, 0); m.rotation.z = Math.atan2(a1[1] - a0[1], a1[0] - a0[0]); return m; };
  roofSide([-5.4, -0.1], [-4.2, 2.2], 12.8); roofSide([-4.2, 2.2], [0, 3.6], 12.8); roofSide([4.2, 2.2], [0, 3.6], 12.8); roofSide([5.4, -0.1], [4.2, 2.2], 12.8);
  fx.doors = [-1, 1].map((s) => { const hinge = new THREE.Group(); hinge.position.set(s * 2.4, 0, 6.05); B.add(hinge); const d = new THREE.Group(); d.position.x = -s * 1.2; hinge.add(d);
    mesh(boxUV(new THREE.BoxGeometry(2.4, 4.4, 0.16).translate(0, 2.2, 0), 4, (s * 2.4 - s * 1.2) / 4), red, d, 0.03); for (const fz of [0.1, -0.1]) for (const [w, h, y, rz, x] of [[2.4, 0.22, 0.11, 0, 0], [2.4, 0.22, 4.29, 0, 0], [0.22, 4.4, 2.2, 0, 1.09], [0.22, 4.4, 2.2, 0, -1.09], [4.6, 0.2, 2.2, 1.07, 0], [4.6, 0.2, 2.2, -1.07, 0]]) { const m = mesh(new THREE.BoxGeometry(w, h, 0.06), white, d, 0, false); m.position.set(x, y, fz); m.rotation.z = rz; if (rz) m.scale.x = 0.96; }
    return { hinge, s }; });
  mesh(new THREE.BoxGeometry(2.2, 1.8, 0.12).translate(0, 7.3, 6.06), white, B, 0.02); const loft = mesh(new THREE.PlaneGeometry(1.8, 1.4), new THREE.MeshBasicMaterial({ color: '#3a2414' }), B, 0, false); loft.position.set(0, 7.3, 6.13);
  for (const z of [6.1]) for (const y of [0.05, 6.0]) mesh(new THREE.BoxGeometry(10.3, 0.25, 0.1).translate(0, y, z), white, B, 0);
  // silo
  const silo = new THREE.Group(); silo.position.set(7.8, 0, FARM.barn[1] - 2); G.add(silo); mesh(new THREE.CylinderGeometry(2.1, 2.1, 11, 32).translate(0, 5.5, 0), toon(THREE, '#c9ccd2'), silo, 0.04);
  mesh(new THREE.SphereGeometry(2.15, 32, 12, 0, 6.283, 0, Math.PI / 2).translate(0, 11, 0), toon(THREE, '#8a3a30'), silo, 0.04); for (let y = 1.5; y < 11; y += 1.6) mesh(new THREE.TorusGeometry(2.12, 0.05, 6, 40).rotateX(Math.PI / 2).translate(0, y, 0), toon(THREE, '#8a8e96'), silo, 0);
  // farmhouse (termite target): wooden siding, porch, chimney. Group pivots at its base for the sag/collapse.
  const Hs = new THREE.Group(); Hs.position.set(FARM.house[0], 0, FARM.house[1]); Hs.rotation.y = 0.5; G.add(Hs); fx.house = Hs; const siding = toon(THREE, '#ffffff', { map: plankTex('#d9b98a', '#fff', false) }), trimH = toon(THREE, '#fbf6ea');
  fx.houseParts = [];
  const hp = (geo, mat, o = 0.03) => { const m = mesh(geo, mat, Hs, o); m.userData.p0 = m.position.clone(); m.userData.r0 = m.rotation.clone(); fx.houseParts.push(m); return m; };
  hp(new THREE.BoxGeometry(8, 4.2, 6).translate(0, 2.1, 0), siding, 0.04);
  const tri = new THREE.Shape(); tri.moveTo(-4.3, 0); tri.lineTo(0, 2.6); tri.lineTo(4.3, 0); tri.lineTo(-4.3, 0); for (const z of [3, -3]) { const m = hp(new THREE.ShapeGeometry(tri), siding, 0.03); m.position.set(0, 4.2, z); m.rotation.y = z > 0 ? 0 : Math.PI; m.userData.p0.copy(m.position); m.userData.r0.copy(m.rotation); }
  for (const s of [-1, 1]) { const r = hp(new THREE.BoxGeometry(5.2, 0.22, 7), toon(THREE, '#6a3a2a'), 0.04); r.position.set(s * 2.2, 5.45, 0); r.rotation.z = -s * 0.55; r.userData.p0.copy(r.position); r.userData.r0.copy(r.rotation); }
  const ch = hp(new THREE.BoxGeometry(0.8, 2.2, 0.8), toon(THREE, '#a8503a'), 0.03); ch.position.set(2.2, 6.0, -1); ch.userData.p0.copy(ch.position);
  const porch = hp(new THREE.BoxGeometry(8.4, 0.3, 2.2), toon(THREE, '#8a6040'), 0.03); porch.position.set(0, 0.15, 4.1); porch.userData.p0.copy(porch.position);
  for (const x of [-3.8, -1.2, 1.2, 3.8]) { const c = hp(new THREE.CylinderGeometry(0.12, 0.12, 2.8, 10), trimH, 0.02); c.position.set(x, 1.7, 5.0); c.userData.p0.copy(c.position); }
  const proof = hp(new THREE.BoxGeometry(8.6, 0.16, 2.6), toon(THREE, '#6a3a2a'), 0.03); proof.position.set(0, 3.15, 4.2); proof.rotation.x = 0.15; proof.userData.p0.copy(proof.position); proof.userData.r0.copy(proof.rotation);
  for (const [x, y] of [[-2.4, 2.4], [2.4, 2.4], [-2.4, 0.9], [2.4, 0.9]]) { if (y < 1) continue; const w = hp(new THREE.BoxGeometry(1.3, 1.2, 0.1), new THREE.MeshToonMaterial({ color: '#9fd0f2' }), 0.02); w.position.set(x, y, 3.03); w.userData.p0.copy(w.position); }
  const door = hp(new THREE.BoxGeometry(1.2, 2.3, 0.1), toon(THREE, '#7a3a2a'), 0.02); door.position.set(0, 1.15, 3.03); door.userData.p0.copy(door.position);
  // fence with rails (the bull smashes a section)
  fx.rails = []; const wood = toon(THREE, '#9a7048'), post = toon(THREE, '#7a5838');
  for (let i = -12; i <= 12; i++) { const x = i * 2.2; const p = mesh(new THREE.BoxGeometry(0.22, 1.5, 0.22).translate(0, 0.75, 0), post, G, 0.015); p.position.set(x, 0, FARM.fenceZ);
    if (i < 12) for (const y of [0.55, 1.15]) { const r = mesh(new THREE.BoxGeometry(2.3, 0.16, 0.08), wood, G, 0.012); r.position.set(x + 1.1, y, FARM.fenceZ + 0.15); r.userData.p0 = r.position.clone(); r.userData.v = new THREE.Vector3((H(i, y) - 0.5) * 4, 3 + H(y, i) * 3, 5 + H(i + 2, y) * 4); r.userData.w = new THREE.Vector3(H(i, 5) * 8, H(i, 6) * 6, H(i, 7) * 8); r.userData.hit = Math.abs(x + 1.1 - FARM.bull[0]) < 2.6; fx.rails.push(r); } }
  // hay bales, trough, trees, grass, forest band
  for (const [x, z, r] of [[-6.5, -6, 0.3], [-7.6, -7.4, 1.2], [5.8, -4.5, 0.2], [-8, -3.5, 0.8]]) { const b = mesh(new THREE.CylinderGeometry(0.9, 0.9, 1.2, 24).rotateZ(Math.PI / 2), toon(THREE, '#e8c45a', { map: canvasTex(256, 128, (x2, w, h) => { x2.fillStyle = '#e2bd52'; x2.fillRect(0, 0, w, h); for (let i = 0; i < 600; i++) { x2.strokeStyle = `rgba(${H(i, 1) > 0.5 ? '120,90,30' : '255,240,170'},0.5)`; x2.beginPath(); const a = H(i, 2) * w, b2 = H(i, 3) * h; x2.moveTo(a, b2); x2.lineTo(a + 10, b2 + (H(i, 4) - 0.5) * 6); x2.stroke(); } }) }), G, 0.02); b.position.set(x, 0.9, z); b.rotation.y = r; }
  const items = [[-24, -20], [20, -24], [-30, 4], [26, 2], [-12, -30], [14, -34], [32, -14], [-36, -16]].map(([x, z], i) => ({ x, z, y: fx.h(x, z), s: 2.4 + H(i, 3), kind: i % 3 ? 'oak' : 'pine' }));
  G.add(forest(THREE, items)); const far = scatter(1300, (i) => { const a = H(i, 11) * 6.283, r = 55 + H(i, 12) * 70; const x = Math.cos(a) * r, z = Math.sin(a) * r - 8; return { x, z, y: fx.h(x, z) - 0.1, s: 2 + H(i, 13) * 1.8, kind: H(i, 14) > 0.5 ? 'pine' : 'oak' }; }); G.add(forest(THREE, far, { shadow: false, seed: 4 }));
  const gp = scatter(16000, (i) => { const x = (H(i, 21) - 0.5) * 70, z = (H(i, 22) - 0.5) * 70 - 4; if (path(x, z) > 0.2 || (Math.abs(x - FARM.barn[0]) < 6 && Math.abs(z - FARM.barn[1]) < 10) || Math.hypot(x - FARM.house[0], z - FARM.house[1]) < 6) return null; return [x, fx.h(x, z), z]; });
  G.add(grassClumps(THREE, U, gp, { h: 0.34 }));
  fx.PUFF = smokeTex(3); fx.dust = []; for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: fx.PUFF, color: '#d8c4a0', transparent: true, depthWrite: false, opacity: 0 })); G.add(s); fx.dust.push(s); }
  // termites (pale swarm) on the house
  const tg = makeSwarmGeo(THREE); fx.termites = new THREE.InstancedMesh(tg, toon(THREE, '#efe0bc'), 1500); fx.termites.frustumCulled = false; fx.termites.count = 0; G.add(fx.termites);
}

// ---------- S: savanna (golden grass, acacias, ridges, warm sky) ----------
function acaciaGeo(seed) { const parts = []; const R = (k) => H(seed * 7.3 + k, k * 1.9); const bark = new THREE.Color('#4a3424');
  const limb = (a, b, r0, r1) => { const d = new THREE.Vector3().subVectors(b, a); const g = new THREE.CylinderGeometry(r1, r0, d.length(), 7, 1, true); g.translate(0, d.length() / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())); g.translate(a.x, a.y, a.z); paint(g, () => bark); parts.push(g.toNonIndexed()); };
  const paint = (g, f) => { const p = g.attributes.position; const c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const cc = f(p.getX(i), p.getY(i), p.getZ(i), i); c.set([cc.r, cc.g, cc.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); if (g.attributes.uv) g.deleteAttribute('uv'); };
  const top = new THREE.Vector3((R(1) - 0.5) * 0.6, 2.2, 0); limb(new THREE.Vector3(0, -0.1, 0), top, 0.16, 0.09); const tips = [];
  for (let b = 0; b < 5; b++) { const a = b / 5 * 6.283 + R(b), L = 1.3 + R(b + 3) * 0.7; const e = top.clone().add(new THREE.Vector3(Math.cos(a) * L, 0.8 + R(b + 7) * 0.5, Math.sin(a) * L)); limb(top, e, 0.08, 0.04); tips.push(e); }
  for (let k = 0; k < 26; k++) { const tp = tips[k % 5]; const g = new THREE.SphereGeometry(0.55 + R(k + 20) * 0.35, 9, 6); g.scale(1.3, 0.38, 1.3); g.translate(tp.x + (R(k + 30) - 0.5) * 1.2, 3.15 + (R(k + 40) - 0.5) * 0.3, tp.z + (R(k + 50) - 0.5) * 1.2);
    const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (1 + (H(i, k) - 0.5) * 0.12), p.getY(i), p.getZ(i) * (1 + (H(k, i) - 0.5) * 0.12)); g.computeVertexNormals();
    paint(g, (x, y, z, i) => new THREE.Color('#3f6a24').lerp(new THREE.Color('#8aa83e'), Math.min(1, Math.max(0, (y - 3.0) * 1.8))).multiplyScalar(0.85 + H(i, k) * 0.3)); parts.push(g.toNonIndexed()); }
  const out = mergeGeometries(parts.map((g) => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; })); out.computeVertexNormals(); return out; }
export const SAV = { hero: [0, 6], lionZ: -30 };
export function buildSavanna(G, fx) {
  fx.sky = makeSkyDome(THREE, { sun: [-0.35, 0.3, -0.88], zenith: '#3a72d0', horizon: '#ffe2b8', warm: '#ffb070', cover: 0.3 }); G.add(fx.sky);
  G.add(makeRidges(THREE, { cx: 0, cz: 0, r0: 160, r1: 460, h: 80, haze: '#f2d8b4', grass: '#a89a5a', rock: '#9a8a70', seed: 9, na: 600, nr: 60, freq: 0.008 }));
  fx.L = lights(G, { key: '#ffe0b0', ki: 2.7, at: [-30, 30, -60], box: 40, target: [0, 0, -10], sky: '#ffe8c8', grd: '#8a6a3a', hi: 1.3 });
  fx.h = (x, z) => 1.2 * fbm2(x * 0.015 + 4, z * 0.015, 3) * Math.min(1, Math.hypot(x, z + 10) / 50) * 3;
  ground(G, { size: 600, c0: '#c8a45a', c1: '#b08a44', c2: '#d8bc6a', h: fx.h });
  const gp = scatter(26000, (i) => { const x = (H(i, 31) - 0.5) * 90, z = 20 - H(i, 32) ** 0.8 * 110; if (Math.hypot(x - SAV.hero[0], z - SAV.hero[1]) < 0.6) return null; if (Math.abs(x) < 8.5 && z > -42 && z < 4 && H(i, 33) < 0.85) return null; /* trampled game trail so the charging lions read */ return [x, fx.h(x, z), z]; });
  G.add(grassClumps(THREE, U, gp, { h: 0.55, root: '#7a5a28', tipA: '#f2d488', tipB: '#e0b860', k: 1.3 }));
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true }); for (let v = 0; v < 3; v++) { const spots = [[-16, -26], [22, -40], [-40, -60], [34, -12], [-26, 4], [12, -80], [-60, -30], [60, -70], [-8, -120], [40, -110]].filter((_, i) => i % 3 === v);
    const im = new THREE.InstancedMesh(acaciaGeo(v + 1), mat, spots.length); spots.forEach(([x, z], i) => { const s = 2.2 + H(i, v) * 0.8; im.setMatrixAt(i, M4.compose(V1.set(x, fx.h(x, z), z), QQ.setFromEuler(EE.set(0, H(i, v + 5) * 6, 0)), SV.set(s, s, s))); }); im.castShadow = true; im.receiveShadow = true; G.add(im); }
  const bush = scatter(220, (i) => { const a = H(i, 51) * 6.283, r = 30 + H(i, 52) * 120; return { x: Math.cos(a) * r, z: Math.sin(a) * r - 30, y: 0, s: 1.6 + H(i, 53), kind: 'bush' }; }); bush.forEach((b) => (b.y = fx.h(b.x, b.z))); G.add(forest(THREE, bush, { shadow: false, seed: 6 }));
  fx.PUFF = smokeTex(5); fx.dust = []; for (let i = 0; i < 60; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: fx.PUFF, color: '#dcc08c', transparent: true, depthWrite: false, opacity: 0 })); G.add(s); fx.dust.push(s); }
  // far crowd: low-poly white people to the horizon behind the hero
  const body = mergeGeometries([new THREE.CapsuleGeometry(0.16, 0.95, 3, 8).translate(0, 0.95, 0), new THREE.SphereGeometry(0.24, 10, 8).translate(0, 1.85, 0), new THREE.CylinderGeometry(0.06, 0.06, 0.6, 5).rotateZ(2.6).translate(0.3, 1.55, 0), new THREE.CylinderGeometry(0.06, 0.06, 0.6, 5).rotateZ(-2.6).translate(-0.3, 1.55, 0)].map((g) => g.toNonIndexed()));
  const N = 6000; fx.far = { list: [], body: new THREE.InstancedMesh(body, toon(THREE, '#f3f1ec'), N), ink: new THREE.InstancedMesh(body, new THREE.MeshBasicMaterial({ color: '#1d1d22', side: THREE.BackSide }), N) };
  fx.far.body.frustumCulled = fx.far.ink.frustumCulled = false; G.add(fx.far.body); G.add(fx.far.ink);
  for (let i = 0; i < N; i++) { const x = (H(i, 61) - 0.5) * (30 + H(i, 62) * 160), z = 12 + 4 + H(i, 63) ** 0.7 * 140; fx.far.list.push({ x, z: z, s: 0.9 + H(i, 64) * 0.2, ph: H(i, 65) * 6 }); }
}
export function updateFar(fx, t, rise) { const F = fx.far; F.list.forEach((q, i) => { const k = sm(0, 1, rise - (q.z - 20) / 160); const y = fx.h(q.x, q.z) - (1 - k) * 2.4 + Math.abs(Math.sin(t * 6 + q.ph)) * 0.08 * k;
  M4.compose(V1.set(q.x, y, q.z), QQ.identity(), SV.setScalar(q.s)); F.body.setMatrixAt(i, M4); M4.compose(V1.set(q.x, y - 0.03, q.z), QQ.identity(), SV.set(q.s * 1.12, q.s * 1.05, q.s * 1.12)); F.ink.setMatrixAt(i, M4); });
  F.body.instanceMatrix.needsUpdate = F.ink.instanceMatrix.needsUpdate = true; }

// ---------- Q: weight-scale studio (blueprint floor, giant balance) ----------
export function buildStudio(G, fx) {
  const grid = canvasTex(1024, 1024, (x, w) => { const g = x.createRadialGradient(512, 512, 0, 512, 512, 720); g.addColorStop(0, '#1b3a78'); g.addColorStop(1, '#081430'); x.fillStyle = g; x.fillRect(0, 0, w, w);
    x.strokeStyle = 'rgba(120,200,255,0.25)'; x.lineWidth = 2; for (let i = 0; i <= 32; i++) { x.beginPath(); x.moveTo(i * 32, 0); x.lineTo(i * 32, w); x.stroke(); x.beginPath(); x.moveTo(0, i * 32); x.lineTo(w, i * 32); x.stroke(); }
    x.strokeStyle = 'rgba(150,220,255,0.5)'; x.lineWidth = 4; for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(i * 128, 0); x.lineTo(i * 128, w); x.stroke(); x.beginPath(); x.moveTo(0, i * 128); x.lineTo(w, i * 128); x.stroke(); } }, [6, 6]);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(240, 240).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: grid })); floor.receiveShadow = true; G.add(floor);
  const wall = new THREE.Mesh(new THREE.SphereGeometry(160, 48, 24), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 512, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#050a1c'); g.addColorStop(0.5, '#0e2450'); g.addColorStop(1, '#183a78'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 300; i++) { x.fillStyle = `rgba(160,220,255,${H(i, 1) * 0.5})`; x.fillRect(H(i, 2) * w, H(i, 3) * h * 0.7, 2, 2); } }), side: THREE.BackSide, fog: false })); G.add(wall);
  fx.L = lights(G, { key: '#e8f2ff', ki: 2.2, at: [10, 24, 16], box: 16, sky: '#bcd8ff', grd: '#1a2a5a', hi: 1.4, rim: '#7ad0ff' });
  const B = makeBalance(THREE); G.add(B.g); fx.scale = B.g; fx.beam = B.beam; fx.pans = B.pans;
}

// ---------- M: macro grass (ant's-eye view) ----------
export function buildMacro(G, fx) {
  fx.L = lights(G, { key: '#fff4dc', ki: 2.4, at: [6, 9, 5], box: 8, sky: '#e8ffd8', grd: '#4a3a22', hi: 1.3 });
  const soil = canvasTex(1024, 1024, (x, w) => { x.fillStyle = '#6a4a2e'; x.fillRect(0, 0, w, w); for (let i = 0; i < 9000; i++) { const v = H(i, 1); x.fillStyle = v > 0.7 ? `rgba(160,120,80,${0.4 + H(i, 2) * 0.4})` : `rgba(40,26,14,${0.3 + H(i, 2) * 0.4})`; x.beginPath(); x.arc(H(i, 3) * w, H(i, 4) * w, 1 + H(i, 5) * 5, 0, 7); x.fill(); }
    for (let i = 0; i < 60; i++) { x.fillStyle = `rgba(${150 + H(i, 7) * 60},${140 + H(i, 8) * 40},${120 + H(i, 9) * 30},0.9)`; x.beginPath(); x.ellipse(H(i, 10) * w, H(i, 11) * w, 6 + H(i, 12) * 16, 4 + H(i, 13) * 10, H(i, 14) * 3, 0, 7); x.fill(); } }, [8, 8]);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60, 120, 120).rotateX(-Math.PI / 2), toon(THREE, '#ffffff', { map: soil })); const p = fl.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, (fbm2(p.getX(i) * 0.6, p.getZ(i) * 0.6, 3) - 0.5) * 0.25); fl.geometry.computeVertexNormals(); fl.receiveShadow = true; G.add(fl);
  // giant grass blades (tapered, curved), dense around the shoe
  const blade = new THREE.PlaneGeometry(0.16, 3, 1, 8); blade.translate(0, 1.5, 0); { const q = blade.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i), k = y / 3; q.setX(i, q.getX(i) * (1 - k * 0.9)); q.setZ(i, k * k * 0.9); } blade.computeVertexNormals(); }
  const cl = []; for (let i = 0; i < blade.attributes.position.count; i++) { const k = blade.attributes.position.getY(i) / 3; const c = new THREE.Color('#2f6a1e').lerp(new THREE.Color('#9fd65a'), k); cl.push(c.r, c.g, c.b); } blade.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3));
  const N = 2600; const bm = new THREE.InstancedMesh(blade, (() => { const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); return m; })(), N); let k = 0;
  for (let i = 0; i < N * 2 && k < N; i++) { const x = (H(i, 41) - 0.5) * 30, z = 3 - H(i, 42) * 26; if (Math.hypot(x - 0.6, z + 1.0) < 2.4 && z > -3.2) continue; if (Math.abs(z - (-1.0 + (x - 0.6) * 0.328)) < 0.6 && x < 0.6 && x > -6.5) continue; if (z > -0.5 && x > -9 && x < 2) continue; const s = 0.7 + H(i, 43) * 1.1; bm.setMatrixAt(k++, M4.compose(V1.set(x, 0, z), QQ.setFromEuler(EE.set((H(i, 44) - 0.5) * 0.3, H(i, 45) * 6.28, (H(i, 46) - 0.5) * 0.3)), SV.set(s, s * (0.8 + H(i, 47) * 0.6), s))); }
  bm.count = k; bm.castShadow = true; bm.receiveShadow = true; G.add(bm); fx.blades = bm;
  // painted out-of-focus meadow + sky backdrop
  const back = new THREE.Mesh(new THREE.PlaneGeometry(160, 80), new THREE.MeshBasicMaterial({ fog: false, map: canvasTex(2048, 1024, (x, w, h) => { const HZ = 600; const sg = x.createLinearGradient(0, 0, 0, HZ); sg.addColorStop(0, '#3f8fe8'); sg.addColorStop(0.7, '#a8d4f6'); sg.addColorStop(1, '#e8f2f6'); x.fillStyle = sg; x.fillRect(0, 0, w, HZ);
    const sr = x.createRadialGradient(1500, 230, 0, 1500, 230, 380); sr.addColorStop(0, 'rgba(255,252,235,1)'); sr.addColorStop(0.1, 'rgba(255,246,210,0.9)'); sr.addColorStop(1, 'rgba(255,230,180,0)'); x.fillStyle = sr; x.fillRect(0, 0, w, HZ);
    x.filter = 'blur(10px)'; for (let i = 0; i < 8; i++) { const cx = H(i, 21) * w, cy = 90 + H(i, 22) * 260; for (let q = 0; q < 6; q++) { x.fillStyle = 'rgba(255,255,255,0.75)'; x.beginPath(); x.ellipse(cx + (q - 3) * 50, cy - Math.sin(q / 5 * Math.PI) * 30, 70, 34, 0, 0, 7); x.fill(); } }
    x.filter = 'blur(8px)'; for (let i = 0; i < 240; i++) { const px = H(i, 31) * w, py = HZ + 20, hh = 80 + H(i, 34) * 90; x.fillStyle = ['#3e6a46', '#4a7a4c', '#355f3c'][i % 3]; x.beginPath(); x.ellipse(px, py - hh * 0.5, hh * 0.45, hh * 0.6, 0, 0, 7); x.fill(); }
    const gg = x.createLinearGradient(0, HZ + 30, 0, h); gg.addColorStop(0, '#6aa84a'); gg.addColorStop(1, '#3f7a2a'); x.fillStyle = gg; x.fillRect(0, HZ + 30, w, h);
    x.filter = 'blur(12px)'; for (let i = 0; i < 70; i++) { x.fillStyle = ['#ffe36a', '#ffffff', '#ff8ab0', '#c9a0ff'][i % 4]; x.globalAlpha = 0.7; x.beginPath(); x.arc(H(i, 5) * w, HZ + 120 + H(i, 6) * 340, 8 + H(i, 7) * 16, 0, 7); x.fill(); } x.globalAlpha = 1;
    x.filter = 'blur(9px)'; for (let i = 0; i < 260; i++) { x.strokeStyle = ['#3f8a2a', '#5aaa38', '#2f7a22'][i % 3]; x.lineWidth = 10 + H(i, 8) * 14; x.beginPath(); const x0 = H(i, 9) * w; x.moveTo(x0, h); x.quadraticCurveTo(x0 + (H(i, 10) - 0.5) * 90, 860, x0 + (H(i, 11) - 0.5) * 200, 620 + H(i, 12) * 260); x.stroke(); } x.filter = 'none'; }) }));
  back.position.set(0, 14, -40); G.add(back);
  // ant nest hole + ants
  const hole = mesh(new THREE.CircleGeometry(0.7, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#140c06' }), G, 0, false); hole.position.set(-5.5, 0.02, -3.0); fx.nest = hole.position.clone();
  const rim = mesh(new THREE.TorusGeometry(0.75, 0.22, 10, 32).rotateX(Math.PI / 2).scale(1, 0.5, 1), toon(THREE, '#5a3c22'), G, 0.01); rim.position.copy(hole.position);
  fx.ants = new THREE.InstancedMesh(makeSwarmGeo(THREE), toon(THREE, '#3a1a10'), 3000); fx.ants.frustumCulled = false; fx.ants.castShadow = true; fx.ants.count = 0; G.add(fx.ants);
}

// ---------- B: bunker (concrete drum, hatch, bunk, shelves, one bulb) ----------
export function buildBunker(G, fx) {
  const conc = canvasTex(1024, 512, (x, w, h) => { x.fillStyle = '#8a8c90'; x.fillRect(0, 0, w, h); for (let i = 0; i < 12000; i++) { const v = 100 + H(i, 1) * 60; x.fillStyle = `rgba(${v},${v},${v + 4},0.45)`; x.fillRect(H(i, 2) * w, H(i, 3) * h, 2, 2); }
    x.strokeStyle = 'rgba(40,40,44,0.5)'; x.lineWidth = 3; for (let k = 0; k <= 8; k++) { x.beginPath(); x.moveTo(k * 128, 0); x.lineTo(k * 128, h); x.stroke(); } for (let k = 0; k < 4; k++) { x.beginPath(); x.moveTo(0, k * 128); x.lineTo(w, k * 128); x.stroke(); }
    for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(60,50,40,${0.1 + H(i, 9) * 0.15})`; x.beginPath(); x.ellipse(H(i, 10) * w, H(i, 11) * h, 20 + H(i, 12) * 60, 30 + H(i, 13) * 90, 0, 0, 7); x.fill(); } }, [3, 1]);
  const room = new THREE.Mesh(new THREE.CylinderGeometry(5.5, 5.5, 5, 48, 1, true), toon(THREE, '#ffffff', { map: conc, side: THREE.BackSide })); room.position.y = 2.5; room.receiveShadow = true; G.add(room);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(5.5, 48).rotateX(-Math.PI / 2), toon(THREE, '#6a6c70', { map: conc })); fl.receiveShadow = true; G.add(fl);
  const ce = new THREE.Mesh(new THREE.CircleGeometry(5.5, 48).rotateX(Math.PI / 2), toon(THREE, '#5a5c60')); ce.position.y = 5; G.add(ce);
  for (let a = 0; a < 6.28; a += 0.52) { const r = mesh(new THREE.BoxGeometry(0.25, 5, 0.3), toon(THREE, '#6a6e74'), G, 0.01); r.position.set(Math.cos(a) * 5.35, 2.5, Math.sin(a) * 5.35); r.rotation.y = -a; }
  // hatch + ladder (back), shelves with cans, bunk bed, table, radio, water jugs
  const hatch = new THREE.Group(); hatch.position.set(0, 5, -3.2); G.add(hatch); fx.hatch = hatch; mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.18, 32), toon(THREE, '#5a6a5a'), hatch, 0.02); mesh(new THREE.TorusGeometry(0.5, 0.06, 8, 24).rotateX(Math.PI / 2).translate(0, -0.15, 0), toon(THREE, '#3a3e44'), hatch, 0);
  for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(0.05, 0.05, 5, 8).translate(s * 0.45, 2.5, -4.6), toon(THREE, '#a0a4aa'), G, 0.01); for (let y = 0.5; y < 5; y += 0.45) mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.9, 6).rotateZ(Math.PI / 2).translate(0, y, -4.6), toon(THREE, '#a0a4aa'), G, 0);
  const shelf = new THREE.Group(); shelf.position.set(4.1, 0, -2.2); shelf.rotation.y = -1.1; G.add(shelf); for (const y of [0.4, 1.2, 2.0, 2.8]) { mesh(new THREE.BoxGeometry(2.4, 0.08, 0.7).translate(0, y, 0), toon(THREE, '#7a5a3a'), shelf, 0.01);
    for (let i = 0; i < 7; i++) { const c = mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.3, 12), toon(THREE, ['#e84a3a', '#f2c23a', '#3a8ae8', '#e8e8e8'][(i + y * 3) % 4 | 0]), shelf, 0.008); c.position.set(-1.0 + i * 0.32, y + 0.19, 0); } }
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(0.08, 3.2, 0.7).translate(s * 1.2, 1.6, 0), toon(THREE, '#6a4a2a'), shelf, 0.01);
  const bunk = new THREE.Group(); bunk.position.set(-4.0, 0, -1.6); bunk.rotation.y = 1.0; G.add(bunk); for (const y of [0.6, 2.0]) { mesh(new THREE.BoxGeometry(3.2, 0.25, 1.3).translate(0, y, 0), toon(THREE, '#5a6a4a'), bunk, 0.02); mesh(new THREE.BoxGeometry(3.0, 0.2, 1.2).translate(0, y + 0.22, 0), toon(THREE, '#e8e2d2'), bunk, 0.01); mesh(new THREE.BoxGeometry(0.6, 0.18, 0.9).translate(-1.2, y + 0.4, 0), toon(THREE, '#ffffff'), bunk, 0.01); }
  for (const x of [-1.55, 1.55]) for (const z of [-0.6, 0.6]) mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.6, 8).translate(x, 1.3, z), toon(THREE, '#3a3e44'), bunk, 0.008);
  for (const [x, z, c] of [[2.8, 1.8, '#4aa8e8'], [3.2, 2.4, '#4aa8e8'], [-2.4, 2.8, '#2a8a4a']]) mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.7, 16).translate(x, 0.35, z), new THREE.MeshToonMaterial({ color: c, transparent: true, opacity: 0.85 }), G, 0.01);
  const tbl = new THREE.Group(); tbl.position.set(0.8, 0, -1.2); G.add(tbl); mesh(new THREE.BoxGeometry(1.8, 0.1, 1.0).translate(0, 1.0, 0), toon(THREE, '#8a6a4a'), tbl, 0.015); for (const x of [-0.8, 0.8]) for (const z of [-0.4, 0.4]) mesh(new THREE.BoxGeometry(0.08, 1.0, 0.08).translate(x, 0.5, z), toon(THREE, '#5a4a3a'), tbl, 0.008);
  mesh(new THREE.BoxGeometry(0.5, 0.3, 0.25).translate(-0.4, 1.2, 0), toon(THREE, '#3a4a3a'), tbl, 0.01); const can = mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.2, 12).translate(0.4, 1.15, 0.1), toon(THREE, '#e84a3a'), tbl, 0.008);
  // the bulb: cord + bulb + point light (swings)
  const sw = new THREE.Group(); sw.position.set(0, 5, 0.2); G.add(sw); fx.bulbSw = sw; mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.4, 6).translate(0, -0.7, 0), toon(THREE, '#222'), sw, 0, false);
  fx.bulbM = new THREE.MeshBasicMaterial({ color: '#fff2c0' }); const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), fx.bulbM); bulb.position.y = -1.5; sw.add(bulb);
  fx.bulbL = new THREE.PointLight('#ffd890', 22, 16, 1.6); fx.bulbL.position.y = -1.55; fx.bulbL.castShadow = true; fx.bulbL.shadow.mapSize.set(1024, 1024); fx.bulbL.shadow.bias = -0.002; sw.add(fx.bulbL);
  fx.bulbG = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,240,190,1)'], [0.2, 'rgba(255,210,130,0.45)'], [1, 'rgba(255,180,90,0)']]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); fx.bulbG.scale.setScalar(1.6); fx.bulbG.position.y = -1.5; sw.add(fx.bulbG);
  fx.hemi = new THREE.HemisphereLight('#8a8e9a', '#3a342e', 0.55); G.add(fx.hemi);
}

// ---------- C extras: cat window ledge, utility pole + cables, window lights ----------
export const LEDGE = [7.62, 6.2, -40];
export const POLE = [6.4, 0, 30];
export function buildCityExtras(G, fx) {
  // window ledge with a flower box under a lit window (the hook cat sits here)
  const L = new THREE.Group(); L.position.set(...LEDGE); G.add(L); const stone = toon(THREE, '#efe8dc');
  mesh(new THREE.BoxGeometry(0.85, 0.16, 1.9).translate(0.0, -0.08, 0), stone, L, 0.015); mesh(new THREE.BoxGeometry(0.1, 1.9, 1.5).translate(0.36, 1.0, 0), toon(THREE, '#3a3634'), L, 0.01);
  const glass = mesh(new THREE.PlaneGeometry(1.3, 1.7), new THREE.MeshBasicMaterial({ map: canvasTex(256, 320, (x, w, h) => { const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#fff2c8'); g.addColorStop(1, '#f0a85a'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    x.fillStyle = 'rgba(180,60,60,0.85)'; x.fillRect(0, 0, 50, h); x.fillRect(w - 50, 0, 50, h); x.fillStyle = '#efe8dc'; x.fillRect(w / 2 - 5, 0, 10, h); x.fillRect(0, h * 0.5 - 5, w, 10); }) }), L, 0, false); glass.position.set(0.3, 1.0, 0); glass.rotation.y = -Math.PI / 2;
  const box = mesh(new THREE.BoxGeometry(0.42, 0.34, 1.7).translate(-0.12, -0.33, 0), toon(THREE, '#7a4a2a'), L, 0.012);
  for (let i = 0; i < 14; i++) { const f = mesh(new THREE.SphereGeometry(0.07 + H(i, 1) * 0.04, 10, 8), toon(THREE, ['#ff5a7a', '#ffd23a', '#ffffff', '#c86aff'][i % 4]), L, 0.006); f.position.set(-0.2 + H(i, 2) * 0.16, -0.05 + H(i, 3) * 0.12, -0.75 + i * 0.11);
    const lf = mesh(new THREE.SphereGeometry(0.07, 8, 6).scale(1, 0.4, 1.5), toon(THREE, '#4a9a3a'), L, 0.005); lf.position.set(-0.08 + H(i, 4) * 0.1, -0.12, -0.8 + i * 0.115); }
  // wooden utility pole with cross-arm + 3 sagging cables along the east sidewalk (the rat chews one)
  const P = new THREE.Group(); P.position.set(...POLE); G.add(P); fx.pole = P; const wd = toon(THREE, '#6a4a30');
  mesh(new THREE.CylinderGeometry(0.16, 0.22, 11, 12).translate(0, 5.5, 0), wd, P, 0.02); mesh(new THREE.BoxGeometry(2.8, 0.2, 0.2).translate(0, 10.2, 0), wd, P, 0.015);
  for (const x of [-1.2, 0, 1.2]) mesh(new THREE.CylinderGeometry(0.06, 0.08, 0.3, 8).translate(x, 10.45, 0), toon(THREE, '#9ad0e8'), P, 0.008);
  mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.0, 16).translate(-0.35, 8.6, 0), toon(THREE, '#9aa0a8'), P, 0.015);
  // cables run along the street (z), one tube per side of the pole, pivoting at the insulator so a cut half can swing down
  fx.cables = [-1.2, 0, 1.2].map((dx) => { const halves = [-1, 1].map((sd) => { const piv = new THREE.Group(); piv.position.set(dx, 10.55, 0); P.add(piv); const pts = []; for (let k = 0; k <= 16; k++) { const u = k / 16; pts.push(new THREE.Vector3(0, -Math.sin(u * Math.PI) * 0.8, sd * u * 30)); }
    piv.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.035, 6), toon(THREE, '#1a1a1e'))); return piv; }); return { halves, dx }; });
  fx.sparks = []; const SP = glowTex([[0, 'rgba(255,255,230,1)'], [0.3, 'rgba(255,200,80,0.8)'], [1, 'rgba(255,120,20,0)']]);
  for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SP, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 })); s.scale.setScalar(0.25); P.add(s); fx.sparks.push(s); }
  fx.sparkL = new THREE.PointLight('#ffd080', 0, 12, 1.5); P.add(fx.sparkL);
}
