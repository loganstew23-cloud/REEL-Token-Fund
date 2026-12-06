// What If You Jumped Into a Black Hole? — Stick Man toon preset (L6 kit)
import * as THREE from 'three';
import { makeStickMan, POSE, mixPose } from '/engine/kit/stickman.js';
import { buildMeadow } from '/engine/kit/toonworld.js';
import { toon, outline, skyGradient } from '/engine/kit/toon.js';

export const duration = 51.7;
// scene code is written on a 55 s draft timeline; KN maps voice time (new) -> draft time (old)
const KN = [[0,0],[2.5,2.3],[3.1,2.9],[6.3,6.1],[9.6,10.0],[14.2,13.3],[14.5,13.6],[18.5,17.3],[23.0,21.3],[28.1,26.3],[31.2,30.3],[31.8,30.9],[36.2,35.2],[41.3,40.2],[41.9,40.8],[45.6,46.2],[48.3,50.2],[51.7,55]];
const remap = (x, a, b) => { for (let i = 0; i < KN.length - 1; i++) if (x <= KN[i + 1][a]) return KN[i][b] + (KN[i + 1][b] - KN[i][b]) * (x - KN[i][a]) / (KN[i + 1][a] - KN[i][a]); return KN.at(-1)[b]; };
const toOld = (t) => remap(t, 0, 1), toNew = (t) => remap(t, 1, 0);
export const vo = [
  [0.3, 'What if you jumped into a black hole?'], [2.4, 'Pick a small one first.'], [4.0, "Ten times the Sun's mass."],
  [6.2, 'Gravity at your feet is way stronger than at your head.'], [10.0, 'You get stretched into a noodle.'], [11.6, 'Scientists call it spaghettification.'],
  [13.4, 'But a giant one, like the one in the middle of our galaxy, is gentler.'], [17.4, "You'd float right past the edge and feel... nothing."],
  [21.4, 'To your friend watching, you slow down, turn red, and freeze forever.'], [26.4, 'But your own watch keeps ticking like nothing happened.'],
  [30.4, 'Inside, every path leads one way.'], [32.6, "Even light can't escape."], [35.3, "Near the centre, you'd get spaghettified anyway."], [38.4, 'Just later.'],
  [40.4, 'Good news: the closest known black hole is fifteen hundred light-years away.'], [46.4, "So you're safe."], [48.0, 'For now.'],
  [50.4, 'Would you jump in? Comment below.'],
].map(([t, text]) => ({ t, text }));

const RED = '#ff2e3f';
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };

// sets: M meadow (0), S small hole (300), G giant hole (600), I inside (900)
const S = 300, G = 600, I = 900;
const P = (x, y, z, lx, ly, lz = 0) => ({ pos: [x, y, z], look: [lx ?? x, ly ?? y, lz] });
const draftShots = [
  { set: 'S', start: 0, end: 2.3, move: 'push', fov: 40, from: P(S + 1, 4, 22, S, 0), to: P(S + 0.6, 2.6, 13, S, 0) },
  { set: 'S', start: 2.3, end: 2.9, move: 'swoosh', fov: 45, from: P(S - 9, 6, 9, S - 3, 0.5), to: P(S - 3.5, 1.2, 8.5, S - 3.2, 0.2) },
  { set: 'S', start: 2.9, end: 6.1, move: 'push', fov: 45, from: P(S - 3.5, 1.2, 8.5, S - 3.2, 0.2), to: P(S - 3.4, 0.9, 6.6, S - 3.1, 0.2) },
  { set: 'S', start: 6.1, end: 10.0, move: 'dolly', fov: 35, from: P(S - 3.3, 1.3, 7.8, S - 3.3, 0.5, 1.4), to: P(S - 3.2, 1.1, 5.4, S - 3.2, 0.5, 1.4) },
  { set: 'S', start: 10.0, end: 13.3, move: 'shake', amount: 0.12, fov: 50, from: P(S + 0.3, 2.2, 7, S, 0) },
  { set: 'G', start: 13.3, end: 13.6, move: 'whip', fov: 45, from: P(G - 30, 8, 40, G - 20, 4), to: P(G + 4, 6, 44, G, 2) },
  { set: 'G', start: 13.6, end: 17.3, move: 'push', fov: 45, from: P(G + 4, 6, 44, G, 2), to: P(G + 3, 4, 34, G, 1) },
  { set: 'G', start: 17.3, end: 21.3, move: 'push', fov: 45, from: P(G - 3.6, 2.6, 25.5, G - 4.3, 1.2, 15.1), to: P(G - 3.6, 2.2, 22.5, G - 4.3, 1.2, 15.1) },
  { set: 'G', start: 21.3, end: 26.3, move: 'static', fov: 45, from: P(G - 15, 3.2, 30, G - 5.5, 1.0, 16) },
  { set: 'G', start: 26.3, end: 30.3, move: 'push', fov: 40, from: P(G - 3.2, 1.8, 23, G - 4.3, 1.2, 15.1), to: P(G - 3.5, 1.6, 20.2, G - 4.3, 1.3, 15.1) },
  { set: 'I', start: 30.3, end: 30.9, move: 'swoosh', fov: 60, from: P(I + 5, 3, 6, I, 0, -4), to: P(I, 0.9, 3.2, I, 0.2, -6) },
  { set: 'I', start: 30.9, end: 35.2, move: 'push', fov: 60, from: P(I, 0.9, 3.2, I, 0.2, -6), to: P(I, 0.7, 2.4, I, 0.1, -6) },
  { set: 'I', start: 35.2, end: 40.2, move: 'dolly', fov: 40, from: P(I + 1.0, 1.1, 2.6, I, 0, -2), to: P(I + 0.6, 0.8, 1.6, I, 0, -2) },
  { set: 'M', start: 40.2, end: 40.8, move: 'swoosh', fov: 45, from: P(6, 6, 6, 0, 1.5), to: P(0.6, 1.4, 5.2, 0, 1.1) },
  { set: 'M', start: 40.8, end: 46.2, move: 'push', fov: 45, from: P(0.6, 1.4, 5.2, 0, 1.1), to: P(0.4, 1.3, 4.2, 0, 1.1) },
  { set: 'M', start: 46.2, end: 50.2, move: 'static', fov: 45, from: P(0.4, 1.3, 4.2, 0, 1.1) },
  { set: 'M', start: 50.2, end: 55, move: 'push', fov: 50, from: P(0.6, 0.6, 4.6, 0, 2.4), to: P(0.5, 0.5, 3.8, 0, 2.7) },
];
export const shots = draftShots.map((x) => ({ ...x, start: +toNew(x.start).toFixed(3), end: +toNew(x.end).toFixed(3) }));
const setAt = (t) => (draftShots.find((s) => t >= s.start && t < s.end) ?? draftShots[draftShots.length - 1]).set;

// ---------- black hole ----------
const diskVS = `varying vec2 vUv; varying vec3 vP; void main(){ vUv=uv; vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const diskFS = `uniform float uT, uR0, uR1, uSpin, uHot; varying vec3 vP;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
  void main(){ float r=length(vP.xy), a=atan(vP.y,vP.x); float k=(r-uR0)/(uR1-uR0);
    float sw=a+uT*uSpin/(0.4+k*1.6)+k*5.;
    float bands=n(vec2(sw*3.,k*9.))*0.7+n(vec2(sw*9.,k*30.))*0.3;
    float b=floor((1.-k*0.85+bands*0.45)*3.)/3.;            // 3 toon steps
    vec3 c=mix(vec3(0.05,0.01,0.02),vec3(0.35,0.07,0.02),smoothstep(0.2,0.55,b)); c=mix(c,vec3(1.,0.5,0.1),smoothstep(0.75,1.,b)*(1.-smoothstep(0.,0.5,k)));
    c=mix(c,vec3(0.55,0.75,1.),uHot*smoothstep(0.7,1.,b));
    float al=smoothstep(0.,0.04,k)*(1.-smoothstep(0.25,0.9,k))*(0.6+0.3*bands);
    float dop=1.+0.45*sin(a+1.2);
    float fil=smoothstep(0.78,1.,n(vec2(sw*28.,k*70.)));
    c=mix(c,vec3(1.,0.6,0.2),fil*0.35*(1.-k)); c+=vec3(1.,0.55,0.15)*(1.-smoothstep(0.,0.1,k))*0.9;
    float dark=smoothstep(0.55,0.8,n(vec2(sw*5.+3.,k*14.)))*0.35; c*=1.-dark;
    gl_FragColor=vec4(c*dop,al); }`;
function makeHole(T, o = {}) {
  const g = new T.Group(), u = { uT: { value: 0 } };
  const R = o.r ?? 1;
  const ball = new T.Mesh(new T.SphereGeometry(R, 64, 48), new T.MeshBasicMaterial({ color: '#000000' })); ball.renderOrder = 2; g.add(ball);
  const mk = (r0, r1, hot) => new T.ShaderMaterial({ vertexShader: diskVS, fragmentShader: diskFS, transparent: true, depthWrite: false, side: T.DoubleSide, fog: false,
    uniforms: { uT: u.uT, uR0: { value: r0 }, uR1: { value: r1 }, uSpin: { value: o.spin ?? 2.2 }, uHot: { value: hot } } });
  const disk = new T.Mesh(new T.RingGeometry(R * 1.35, R * 4.2, 160, 6), mk(R * 1.35, R * 4.2, o.hot ?? 0)); disk.rotation.x = -Math.PI / 2 + 0.16; g.add(disk);
  // lensed far side of the disk: a ring that always faces the camera, sitting behind the shadow
  const halo = new T.Group(); g.add(halo);
  const lens = new T.Mesh(new T.RingGeometry(R * 1.06, R * 1.7, 160, 4), mk(R * 1.06, R * 1.7, o.hot ?? 0)); lens.position.z = -0.02; halo.add(lens); lens.renderOrder = 1;
  const photon = new T.Mesh(new T.RingGeometry(R * 1.0, R * 1.07, 160), new T.MeshBasicMaterial({ color: '#ffb35a', transparent: true, depthWrite: false, fog: false })); photon.position.z = 0.03; photon.renderOrder = 3; halo.add(photon);
  const gc = document.createElement('canvas'); gc.width = gc.height = 256; const gx = gc.getContext('2d'); const rg = gx.createRadialGradient(128, 128, 30, 128, 128, 128);
  rg.addColorStop(0, 'rgba(255,120,40,0.45)'); rg.addColorStop(0.35, 'rgba(200,60,20,0.18)'); rg.addColorStop(1, 'rgba(120,40,160,0)'); gx.fillStyle = rg; gx.fillRect(0, 0, 256, 256);
  const glow = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(gc), depthWrite: false, fog: false, transparent: true })); glow.scale.setScalar(R * 8); glow.position.z = -R * 0.5; glow.renderOrder = 0; g.add(glow);
  // infalling sparks
  const N = 260, sp = new Float32Array(N * 3); const spark = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(sp, 3)), new T.PointsMaterial({ color: '#ff9a4a', size: R * 0.05, fog: false, transparent: true, depthWrite: false })); g.add(spark);
  const ring2 = new T.Mesh(new T.RingGeometry(R * 1.12, R * 1.16, 160), new T.MeshBasicMaterial({ color: '#ff8a3a', transparent: true, opacity: 0.5, depthWrite: false, fog: false })); ring2.position.z = 0.02; ring2.renderOrder = 3; halo.add(ring2);
  const jc = document.createElement('canvas'); jc.width = 64; jc.height = 256; const jx = jc.getContext('2d'); const jg = jx.createLinearGradient(0, 256, 0, 0); jg.addColorStop(0, 'rgba(170,210,255,0.85)'); jg.addColorStop(0.5, 'rgba(120,150,255,0.35)'); jg.addColorStop(1, 'rgba(120,90,255,0)'); jx.fillStyle = jg; jx.fillRect(0, 0, 64, 256);
  const jtex = new T.CanvasTexture(jc); const jets = [];
  for (const sgn of [1, -1]) { const j = new T.Mesh(new T.CylinderGeometry(R * 0.9, R * 0.08, R * 9, 32, 1, true), new T.MeshBasicMaterial({ map: jtex, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, fog: false }));
    j.position.y = sgn * R * 5.2; if (sgn < 0) j.rotation.x = Math.PI; g.add(j); jets.push(j); }
  const rocks = []; const rg2 = new T.IcosahedronGeometry(1, 1); const rp = rg2.attributes.position; for (let i = 0; i < rp.count; i++) { const v = new T.Vector3().fromBufferAttribute(rp, i); v.multiplyScalar(0.8 + H(i, 7) * 0.4); rp.setXYZ(i, v.x, v.y, v.z); } rg2.computeVertexNormals();
  for (let i = 0; i < 28; i++) { const m = new T.Mesh(rg2, toon(T, ['#6d6470', '#8a7a6a', '#4f4a58'][i % 3], { flatShading: true })); m.scale.setScalar(R * (0.05 + H(i, 8) * 0.1)); outline(T, m, 0.08); m.userData = { r: R * (2.2 + H(i, 9) * 4.5), a: H(i, 10) * 6.28, y: (H(i, 11) - 0.5) * R * 0.5, sp: 0.15 + H(i, 12) * 0.2 }; g.add(m); rocks.push(m); }
  const tilt = new T.Quaternion().setFromEuler(new T.Euler(0.16, 0, 0));
  return { g, u, halo, disk, ball, update(t, cam) {
    u.uT.value = t; halo.quaternion.copy(cam.quaternion); g.updateMatrixWorld();
    const q = new T.Quaternion(); g.getWorldQuaternion(q); halo.quaternion.premultiply(q.invert());
    for (let i = 0; i < N; i++) { const ph = (H(i, 1) + t * (0.08 + H(i, 2) * 0.1)) % 1, r = R * lerp(6, 1.2, ph), a = H(i, 3) * 6.283 + t * (1.5 / (r / R)) ;
      const v = new T.Vector3(Math.cos(a) * r, (H(i, 4) - 0.5) * 0.1 * R, Math.sin(a) * r).applyQuaternion(tilt); sp.set([v.x, v.y, v.z], i * 3); }
    spark.geometry.attributes.position.needsUpdate = true;
    for (const m of rocks) { const d = m.userData, a = d.a + t * d.sp * (3 * R / d.r); const v = new T.Vector3(Math.cos(a) * d.r, d.y, Math.sin(a) * d.r).applyQuaternion(tilt); m.position.copy(v); m.rotation.set(t * 0.7 + d.a, t * 0.5, 0); }
    for (const j of jets) j.material.opacity = 0.35 + 0.1 * Math.sin(t * 9 + j.position.y);
  } };
}
function spaceWorld(T, Gp, o = {}) {
  const sp = new Float32Array(3000 * 3), col = new Float32Array(3000 * 3);
  for (let i = 0; i < 3000; i++) { const u = H(i, 1) * 2 - 1, a = H(i, 2) * 6.283, r = 140 + H(i, 3) * 60; sp.set([Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r, Math.sqrt(1 - u * u) * Math.sin(a) * r], i * 3);
    const c = new T.Color(['#ffffff', '#cfe0ff', '#ffe6c4', '#ffd0f0'][i % 4]); col.set([c.r, c.g, c.b], i * 3); }
  const geo = new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(sp, 3)).setAttribute('color', new T.BufferAttribute(col, 3));
  Gp.add(new T.Points(geo, new T.PointsMaterial({ size: 0.9, vertexColors: true, fog: false })));
  // nebula clouds
  for (let k = 0; k < 7; k++) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const hue = ['#7a3cff', '#ff3c9a', '#2a7bff'][k % 3];
    for (let j = 0; j < 14; j++) { const g2 = x.createRadialGradient(0, 0, 0, 0, 0, 1); g2.addColorStop(0, hue + '55'); g2.addColorStop(1, hue + '00'); x.save(); x.translate(60 + H(k, j) * 136, 60 + H(j, k) * 136); x.scale(40 + H(k + j, 3) * 50, 40 + H(k + j, 3) * 50); x.fillStyle = g2; x.beginPath(); x.arc(0, 0, 1, 0, 7); x.fill(); x.restore(); }
    const s = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(c), depthWrite: false, fog: false, transparent: true, opacity: 0.8 })); const a = H(k, 9) * 6.283;
    s.position.set(Math.cos(a) * 110, (H(k, 8) - 0.5) * 80, -Math.abs(Math.sin(a)) * 110 - 30); s.scale.setScalar(90); Gp.add(s); }
  const st = document.createElement('canvas'); st.width = st.height = 64; const sx = st.getContext('2d'); const sg = sx.createRadialGradient(32, 32, 0, 32, 32, 32); sg.addColorStop(0, '#fff'); sg.addColorStop(0.15, 'rgba(255,255,255,0.9)'); sg.addColorStop(0.4, 'rgba(200,220,255,0.15)'); sg.addColorStop(1, 'rgba(0,0,0,0)'); sx.fillStyle = sg; sx.fillRect(0, 0, 64, 64);
  sx.strokeStyle = 'rgba(255,255,255,0.8)'; sx.lineWidth = 2; sx.beginPath(); sx.moveTo(32, 2); sx.lineTo(32, 62); sx.moveTo(2, 32); sx.lineTo(62, 32); sx.stroke();
  const glint = new T.CanvasTexture(st); const bp = new Float32Array(220 * 3); for (let i = 0; i < 220; i++) { const u = H(i, 21) * 2 - 1, a = H(i, 22) * 6.283, r = 150; bp.set([Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r, Math.sqrt(1 - u * u) * Math.sin(a) * r], i * 3); }
  Gp.add(new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(bp, 3)), new T.PointsMaterial({ map: glint, size: 4.5, transparent: true, depthWrite: false, fog: false, blending: T.AdditiveBlending })));
  const mw = new Float32Array(5000 * 3), mc = new Float32Array(5000 * 3);
  for (let i = 0; i < 5000; i++) { const a = H(i, 31) * 6.283, w = (H(i, 32) + H(i, 33) + H(i, 34) - 1.5) * 16, r = 160; const v = new T.Vector3(Math.cos(a) * r, w, Math.sin(a) * r).applyEuler(new T.Euler(0.5, 0, 0.6)); mw.set([v.x, v.y, v.z], i * 3); const c = new T.Color().setHSL(0.6 + H(i, 35) * 0.35, 0.5, 0.75 + H(i, 36) * 0.25); mc.set([c.r, c.g, c.b], i * 3); }
  Gp.add(new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(mw, 3)).setAttribute('color', new T.BufferAttribute(mc, 3)), new T.PointsMaterial({ size: 0.6, vertexColors: true, fog: false, transparent: true, opacity: 0.85 })));
  for (let k = 0; k < 3; k++) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.translate(128, 128); x.rotate(k);
    for (let j = 0; j < 900; j++) { const arm = j % 2, tt = H(j, k + 40) * 3.2, rr = 8 + tt * 34, aa = tt * 1.9 + arm * Math.PI + (H(j, 41) - 0.5) * 0.5; x.fillStyle = `rgba(${200 + k * 20},${200 - k * 30},255,${0.25 + 0.5 * (1 - tt / 3.2)})`; x.fillRect(Math.cos(aa) * rr, Math.sin(aa) * rr * 0.55, 2, 2); }
    const cg = x.createRadialGradient(0, 0, 0, 0, 0, 30); cg.addColorStop(0, 'rgba(255,240,210,1)'); cg.addColorStop(1, 'rgba(255,200,150,0)'); x.fillStyle = cg; x.fillRect(-30, -30, 60, 60);
    const gs = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false, fog: false, blending: T.AdditiveBlending })); gs.position.set([-70, 60, 30][k], [40, -25, 55][k], -120); gs.scale.setScalar([22, 16, 12][k]); Gp.add(gs); }
  const pc = document.createElement('canvas'); pc.width = 256; pc.height = 128; const px = pc.getContext('2d'); for (let y = 0; y < 128; y += 4) { px.fillStyle = ['#7ad0ff', '#5aa8ff', '#b9e6ff', '#4a8ae0'][(y / 4 + Math.floor(H(y, 1) * 3)) % 4]; px.fillRect(0, y, 256, 4); }
  const ptex = new T.CanvasTexture(pc); ptex.colorSpace = T.SRGBColorSpace;
  const planet = new T.Mesh(new T.SphereGeometry(6, 48, 32), toon(T, '#ffffff', { map: ptex })); planet.position.set(-34, 16, -70); planet.rotation.z = 0.35; outline(T, planet, 0.15); Gp.add(planet);
  const pring = new T.Mesh(new T.RingGeometry(8, 12, 96), new T.MeshToonMaterial({ color: '#e8d7b0', side: T.DoubleSide, transparent: true, opacity: 0.85 })); pring.rotation.x = -Math.PI / 2 + 0.35; planet.add(pring);
  const moon2 = new T.Mesh(new T.SphereGeometry(1.4, 24, 16), toon(T, '#d8c8ff')); moon2.position.set(-20, 26, -66); outline(T, moon2, 0.08); Gp.add(moon2);
  Gp.add(new T.HemisphereLight('#c8d8ff', '#3a2050', 1.2));
  const key = new T.DirectionalLight('#ffb36b', 2.6); key.position.set(4, 3, 2); Gp.add(key); Gp.add(key.target);
  const rim = new T.DirectionalLight('#9fc0ff', 1.4); rim.position.set(-5, 4, -6); Gp.add(rim);
}

const TDE = 700; let tde; let ctx, sets = {}, meadow, skyBg, duskBg, spaceBg, holeS, holeG, holeM, man = {}, wrap = {}, ship, friend, tunnel = {}, hud;

export async function setup(c) {
  ctx = c; const { scene, renderer } = c;
  renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  meadow = buildMeadow(THREE, scene, {}); sets.M = meadow.group; skyBg = scene.background;
  duskBg = skyGradient(THREE, '#120a2e', '#3b1e5e', '#ff8a5a');
  const bc = document.createElement('canvas'); bc.width = 4; bc.height = 512; const bx = bc.getContext('2d'); const gr = bx.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#04030f'); gr.addColorStop(0.55, '#120a33'); gr.addColorStop(1, '#2a1450'); bx.fillStyle = gr; bx.fillRect(0, 0, 4, 512); spaceBg = new THREE.CanvasTexture(bc); spaceBg.colorSpace = THREE.SRGBColorSpace;
  for (const [k, x] of [['S', S], ['G', G], ['I', I]]) { sets[k] = new THREE.Group(); sets[k].position.x = x; scene.add(sets[k]); }
  spaceWorld(THREE, sets.S); spaceWorld(THREE, sets.G);
  holeS = makeHole(THREE, { r: 1, spin: 3 }); sets.S.add(holeS.g);
  holeG = makeHole(THREE, { r: 7, spin: 1.2, hot: 0.6 }); holeG.g.position.set(0, -2, -14); sets.G.add(holeG.g);
  { const pg = new Float32Array(TDE * 3); tde = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pg, 3)), new THREE.PointsMaterial({ color: '#ffb066', size: 0.6, transparent: true, opacity: 0.8, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); sets.G.add(tde);
    const sc = document.createElement('canvas'); sc.width = sc.height = 128; const sx = sc.getContext('2d'); const sg = sx.createRadialGradient(64, 64, 0, 64, 64, 64); sg.addColorStop(0, '#ffffff'); sg.addColorStop(0.25, 'rgba(255,220,150,0.95)'); sg.addColorStop(1, 'rgba(255,120,40,0)'); sx.fillStyle = sg; sx.fillRect(0, 0, 128, 128);
    const star = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false, fog: false })); star.position.set(Math.cos(0.6) * 47, 1.2, -14 + Math.sin(0.6) * 47 * 0.35); star.scale.setScalar(9); sets.G.add(star); }
  holeM = makeHole(THREE, { r: 1.6, spin: 2 }); holeM.g.position.set(0, 9, -14); holeM.g.rotation.x = 0.25; sets.M.add(holeM.g);
  // heroes (wrapped so the whole body can be stretched along its own length)
  for (const k of ['S', 'G', 'I', 'M']) { wrap[k] = new THREE.Group(); sets[k].add(wrap[k]); man[k] = makeStickMan(THREE); wrap[k].add(man[k].g); }
  // friend's little rocket
  ship = new THREE.Group(); ship.position.set(-11.6, 1.0, 23.5); ship.scale.setScalar(0.75); ship.rotation.set(0, 1.1, -0.3); sets.G.add(ship);
  const hull = new THREE.Mesh(new THREE.CapsuleGeometry(0.55, 1.5, 8, 32), toon(THREE, '#f4f4f8')); outline(THREE, hull, 0.04); ship.add(hull);
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.55, 0.8, 32), toon(THREE, RED)); nose.position.y = 1.45; outline(THREE, nose, 0.04); ship.add(nose);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.565, 0.565, 0.22, 32), toon(THREE, RED)); band.position.y = -0.45; ship.add(band);
  for (let i = 0; i < 3; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.7, 0.5), toon(THREE, RED)); const a = i * 2.094; f.position.set(Math.cos(a) * 0.6, -0.95, Math.sin(a) * 0.6); f.rotation.y = -a; outline(THREE, f, 0.04); ship.add(f); }
  const win = new THREE.Mesh(new THREE.SphereGeometry(0.34, 32, 16), new THREE.MeshToonMaterial({ color: '#8fd8ff', transparent: true, opacity: 0.45 })); win.position.set(0, 0.45, 0.42); win.scale.z = 0.6; ship.add(win);
  const winRim = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.05, 10, 32), toon(THREE, '#9aa0ad')); winRim.position.set(0, 0.45, 0.47); ship.add(winRim);
  friend = makeStickMan(THREE, { scale: 0.42, scarf: false, glasses: true }); friend.g.position.set(0, 0.1, 0.2); ship.add(friend.g);
  const flame = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.9, 20), new THREE.MeshBasicMaterial({ color: '#ffb12a' })); flame.rotation.x = Math.PI; flame.position.y = -1.55; ship.add(flame); ship.userData.flame = flame;
  for (let i = 0; i < 10; i++) { const rv = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), toon(THREE, '#7a8090')); const a = i / 10 * 6.283; rv.position.set(Math.cos(a) * 0.41, 0.45 + Math.sin(a) * 0.41, 0.4); ship.add(rv); }
  ship.userData.puffs = []; for (let i = 0; i < 6; i++) { const pf = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 8), toon(THREE, '#d8d0e8', { transparent: true })); ship.add(pf); ship.userData.puffs.push(pf); }
  buildInside(); buildHud();
}

// ---------- I: inside — everything funnels to one point ----------
function buildInside() {
  const Gi = sets.I; const ringMat = (c) => new THREE.MeshBasicMaterial({ color: c, fog: true });
  tunnel.rings = [];
  for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(3.2, 0.12 + (i % 3) * 0.05, 10, 64), ringMat(['#7a3cff', '#ff5a2a', '#ff2e9a', '#3c6bff'][i % 4])); m.position.z = -i * 1.4; Gi.add(m); tunnel.rings.push(m); }
  tunnel.streaks = []; const sg = new THREE.CylinderGeometry(0.02, 0.02, 1, 6); sg.rotateX(Math.PI / 2);
  for (let i = 0; i < 160; i++) { const m = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: i % 2 ? '#ffffff' : '#ffd36a', transparent: true, opacity: 0.8 })); const a = H(i, 1) * 6.283, r = 0.8 + H(i, 2) * 2.2; m.userData = { a, r, z: H(i, 3) * 60, s: 4 + H(i, 4) * 6 }; m.scale.z = 1.5 + H(i, 5) * 3; Gi.add(m); tunnel.streaks.push(m); }
  const gc = document.createElement('canvas'); gc.width = gc.height = 256; const x = gc.getContext('2d'); const rg = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  rg.addColorStop(0, 'rgba(255,255,255,1)'); rg.addColorStop(0.15, 'rgba(255,240,200,0.95)'); rg.addColorStop(0.4, 'rgba(255,140,80,0.4)'); rg.addColorStop(1, 'rgba(120,40,255,0)'); x.fillStyle = rg; x.fillRect(0, 0, 256, 256);
  tunnel.debris = []; const dg = new THREE.IcosahedronGeometry(0.18, 0);
  for (let i = 0; i < 40; i++) { const d = new THREE.Mesh(dg, toon(THREE, ['#6d6470', '#ff7a3a', '#8a7aff'][i % 3], { flatShading: true })); outline(THREE, d, 0.12); d.scale.setScalar(0.5 + H(i, 50) * 1.2); d.userData = { a: H(i, 51) * 6.283, r: 1.2 + H(i, 52) * 1.8, z: H(i, 53) * 60, s: 3 + H(i, 54) * 4 }; Gi.add(d); tunnel.debris.push(d); }
  const ip = new Float32Array(1500 * 3); for (let i = 0; i < 1500; i++) { const a = H(i, 60) * 6.283, rr = 3.6 + H(i, 61) * 3; ip.set([Math.cos(a) * rr, Math.sin(a) * rr, -H(i, 62) * 64], i * 3); }
  Gi.add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(ip, 3)), new THREE.PointsMaterial({ color: '#ffe6ff', size: 0.06 })));
  tunnel.point = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), depthWrite: false, fog: false, transparent: true })); tunnel.point.position.z = -62; tunnel.point.scale.setScalar(26); Gi.add(tunnel.point);
  Gi.add(new THREE.HemisphereLight('#ffd0f0', '#3a2a80', 1.3)); const k = new THREE.DirectionalLight('#ffe0b0', 2.4); k.position.set(0, 2, -6); Gi.add(k); Gi.add(k.target);
  const r = new THREE.DirectionalLight('#9a7bff', 1.4); r.position.set(3, 1, 4); Gi.add(r);
}

// ---------- HUD ----------
const CARDS = [ // text, start, end, accent
  ['<span>10</span> SUNS', 3.2, 6.1], ['SPAGHETTI<span>FICATION</span>', 7.0, 13.3], ['<span>4 MILLION</span> SUNS', 14.0, 17.3],
  ['EVENT <span>HORIZON</span>', 18.2, 21.3], ['TIME <span>× 0.001</span>', 22.6, 26.3], ['NO WAY <span>OUT</span>', 31.2, 35.2],
  ['<span>SINGULARITY</span>', 36.0, 40.2], ['<span>1,560</span> LIGHT-YEARS', 41.6, 46.2],
];
function buildHud() {
  const st = document.getElementById('stage'); const css = document.createElement('style');
  css.textContent = `.bhcard{position:absolute;left:50%;top:8%;transform:translateX(-50%);font-family:Montserrat,sans-serif;font-weight:900;font-size:76px;color:#111;background:#fff;border:7px solid #111;border-radius:28px;box-shadow:10px 10px 0 #111;padding:12px 36px 8px;white-space:nowrap;opacity:0;pointer-events:none}
  .bhcard span{color:${RED}} #bhclock{top:8%;font-size:64px}`;
  document.head.appendChild(css);
  hud = CARDS.map(([html, a, b]) => { const d = document.createElement('div'); d.className = 'bhcard'; d.innerHTML = html; st.appendChild(d); return { d, a, b }; });
  const c = document.createElement('div'); c.className = 'bhcard'; c.id = 'bhclock';
  c.innerHTML = `<svg width="84" height="84" viewBox="0 0 70 70" style="vertical-align:-14px;margin-right:16px"><circle cx="35" cy="35" r="29" fill="#fff" stroke="#111" stroke-width="7"/><line id="bhhand" x1="35" y1="35" x2="35" y2="12" stroke="${RED}" stroke-width="6" stroke-linecap="round"/><circle cx="35" cy="35" r="5" fill="#111"/></svg>TICK... TOCK`;
  st.appendChild(c); hud.push({ d: c, a: 27.0, b: 30.3 }); hud.hand = () => document.getElementById('bhhand');
}
const fade = (t, a, b, f = 0.2) => sm(a, a + f, t) * (1 - sm(b - f, b, t));
function updateHud(t) {
  for (const c of hud) { const k = fade(t, c.a, c.b); c.d.style.opacity = k; c.d.style.transform = `translateX(-50%) scale(${0.7 + 0.3 * sm(c.a, c.a + 0.25, t)})`; }
  hud.hand()?.setAttribute('transform', `rotate(${Math.floor(t * 2) * 30} 35 35)`);
}

// ---------- per-frame ----------
export function update(tn) {
  const t = toOld(tn);
  const s = setAt(t); const { scene, camera } = ctx;
  for (const [k, g] of Object.entries(sets)) g.visible = k === s;
  if (s === 'M') { const d = sm(50.3, 51.8, t); scene.background = d > 0.02 ? duskBg : skyBg; scene.backgroundIntensity = 1; scene.fog.color.set('#bfe6ff').lerp(new THREE.Color('#3b1e5e'), d); scene.fog.near = 28; scene.fog.far = 120; }
  else if (s === 'I') { scene.background = new THREE.Color('#12082a'); scene.fog.color.set('#1a0c3a'); scene.fog.near = 6; scene.fog.far = 60; }
  else { scene.background = spaceBg; scene.fog.near = 1e4; scene.fog.far = 2e4; }
  meadow.update(t);
  if (s === 'S') updateS(t); else if (s === 'G') updateG(t); else if (s === 'I') updateI(t); else updateM(t);
  for (const h of [holeS, holeG, holeM]) if (h.g.parent.visible) h.update(t, camera);
  if (s === 'G') { const sp = tde.geometry.attributes.position.array; for (let i = 0; i < TDE; i++) { const ph = (i / TDE + t * 0.05) % 1, r = lerp(46, 10, ph) + (H(i, 70) - 0.5) * 3.5 * (1 - ph * 0.6), a = 0.6 + ph * 5.2 + (H(i, 71) - 0.5) * 0.12; sp[i * 3] = Math.cos(a) * r; sp[i * 3 + 1] = -2 + (1 - ph) * 2.2 + (H(i, 72) - 0.5) * 1.2 * (1 - ph) - Math.sin(a) * r * 0.16; sp[i * 3 + 2] = -14 + Math.sin(a) * r; } tde.geometry.attributes.position.needsUpdate = true; }
  if (s === 'I') for (const d of tunnel.debris) { const u = d.userData; const z = ((u.z + (t - 30.3) * u.s) % 60) - 58; const k = sm(-58, 2, z); d.position.set(Math.cos(u.a + t * 0.5) * u.r * lerp(0.15, 1, k), Math.sin(u.a + t * 0.5) * u.r * lerp(0.15, 1, k), z); d.rotation.set(t * u.s * 0.2, t * 0.7, 0); }
  updateHud(t);
}

const drift = (t) => ({ lean: 0.08 * Math.sin(t * 0.6), aL: [1.25 + Math.sin(t * 0.9) * 0.18, 0.55 + Math.sin(t * 0.7) * 0.15], aR: [-0.95 + Math.sin(t * 0.8 + 1) * 0.18, -0.45 + Math.sin(t * 0.75) * 0.12], lL: [0.32 + Math.sin(t * 0.7) * 0.1, 0.55 + Math.sin(t * 0.9) * 0.1], lR: [0.02 + Math.sin(t * 0.65 + 2) * 0.1, 0.7 + Math.sin(t * 0.8 + 1) * 0.1] });
function stretchTo(w, m, pos, ang, s) { // body long axis along ang (feet first), stretched by s
  w.position.set(...pos); w.rotation.set(0, 0, ang); m.g.scale.set(s ** -0.3, s, s ** -0.3);
}
function updateS(t) {
  const m = man.S, w = wrap.S; m.g.visible = t > 2.3;
  if (t < 6.1) { // floating near a small hole, looking at it
    stretchTo(w, m, [-3.2, -0.6 + Math.sin(t * 1.5) * 0.06, 0], 0.15 * Math.sin(t * 0.8), 1);
    m.pose({ ...drift(t), x: 0, y: 0, face: t < 4 ? 'smile' : 'o', look: [1, -0.2], yaw: 0.5, f: 1, helmet: true, wind: [0.3, 0.6, 0], flutter: 0.3, sag: -0.05 }, t);
  } else if (t < 10) { // feet pulled toward the hole: body rotates feet-first and stretches
    const k = sm(6.3, 9.8, t), s = 1 + 1.6 * sm(7.0, 9.8, t);
    stretchTo(w, m, [lerp(-3.2, -2.2, k), lerp(0.3, 0.7, k), 1.4], lerp(0, Math.PI / 2, sm(6.2, 7.2, t)), s);
    const fl = sm(6.6, 7.4, t); const pp = mixPose({ ...drift(t) }, POSE.jump, sm(6.2, 7.4, t)); pp.aL = [pp.aL[0] + Math.sin(t * 9) * 0.35 * fl, pp.aL[1] + Math.sin(t * 7) * 0.3 * fl]; pp.aR = [pp.aR[0] + Math.sin(t * 8 + 1) * 0.35 * fl, pp.aR[1]];
    m.pose({ ...pp, x: 0, y: 0, face: t < 8 ? 'o' : 'worry', look: [-0.6, 0.3], yaw: 0.3, f: 1, helmet: true, sweat: t > 8, wind: [-1, 0, 0], flutter: 1, sag: 0 }, t);
  } else { // noodle spiral into the disk
    const k = sm(10, 13.2, t), r = lerp(3.2, 1.1, k), a = Math.PI - (t - 10) * 0.32 * (1 + k);
    const p = new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r).applyEuler(new THREE.Euler(0.16, 0, 0));
    stretchTo(w, m, [p.x, p.y + 0.45, p.z], a + Math.PI * 0.75 + Math.sin(t * 5) * 0.12, lerp(2.6, 5, k) * (1 + 0.05 * Math.sin(t * 7))); w.scale.setScalar(lerp(1, 0.35, k));
    m.pose({ ...POSE.jump, x: 0, y: 0, face: 'o', look: [0, 0.5], yaw: 0.2, f: 1, helmet: true, wind: [0, 1, 0], flutter: 1, sag: 0 }, t);
    m.g.visible = k < 0.97;
  }
  if (t < 10) w.scale.setScalar(1);
}
function updateG(t) {
  const m = man.G, w = wrap.G; holeG.g.rotation.y = t * 0.02;
  ship.visible = t > 21.3 && t < 26.3; ship.userData.flame.scale.y = 0.8 + 0.3 * Math.sin(t * 40);
  ship.userData.puffs.forEach((pf, i) => { const ph = (t * 0.8 + i / 6) % 1; pf.position.set(Math.sin(i * 2) * 0.15 * ph, -1.7 - ph * 1.6, 0); pf.scale.setScalar(0.5 + ph * 1.4); pf.material.opacity = 0.8 * (1 - ph); });
  friend.pose({ ...POSE.stand, aR: [2.6 + 0.3 * Math.sin(t * 10), 0.3], x: 0, y: -0.55, face: t > 23 ? 'o' : 'smile', look: [1, -0.1], yaw: 0.6, f: 1 }, t);
  m.g.visible = t > 17.3;
  // calm float toward the horizon; time-freeze from 23.2 seen by the friend
  const freeze = t > 21.3 && t < 26.3 ? sm(22.5, 25.2, t) : 0;
  const tt = freeze > 0 ? lerp(t, 23.4, freeze) : t;
  const red = t > 21.3 && t < 26.3 ? sm(22.0, 25.0, t) : 0;
  const x = -4.3 + (t > 26.3 ? 0 : 0), y = 1.1 + Math.sin(tt * 1.4) * 0.08;
  stretchTo(w, m, [x, y, 15.5 - Math.min(tt, 26) * 0.02], Math.sin(tt * 0.6) * 0.12, 1);
  let p = { ...drift(tt), x: 0, y: 0, face: 'smile', look: [-0.6, 0], yaw: 0.6, f: 1, helmet: true, wind: [0.3, 0.6, 0], flutter: 0.3 * (1 - freeze), sag: -0.05 };
  if (t > 17.6 && t < 21.3) { const wv = sm(17.6, 18.2, t) * (1 - sm(20.6, 21.2, t)); p.aR = [lerp(p.aR[0], 2.7 + 0.35 * Math.sin(t * 9), wv), lerp(p.aR[1], 0.35, wv)]; p.look = [lerp(-0.6, 0.8, wv), 0]; }
  if (t > 26.3) { const sh = sm(28.2, 28.8, t) * (1 - sm(29.5, 30.2, t)); p = mixPose(p, { ...POSE.stand, lean: 0, aL: [1.0, 2.2], aR: [-1.0, -2.2], lL: [0.2, 0.3], lR: [-0.2, 0.3] }, sh); p.helmet = true; p.f = 1; p.yaw = 0.5; p.face = sh > 0.5 ? 'flat' : 'smile'; p.look = sh > 0.5 ? [0.3, 0.3] : [0.2, -0.6]; p.x = 0; p.y = 0;
    if (sh < 0.3) p.aL = [1.4, 1.9]; }
  m.pose(p, tt);
  m.g.traverse((o) => { if (o.material?.isMeshToonMaterial) { o.material.emissive.set('#ff1a00'); o.material.emissiveIntensity = red * 0.9; } });
}
function updateI(t) {
  const m = man.I, w = wrap.I;
  for (const [i, r] of tunnel.rings.entries()) { const z = ((-i * 1.4 + (t - 30.3) * 5) % 64.4 + 64.4) % 64.4 - 61; r.position.z = z; const k = sm(-61, 2, z); r.scale.setScalar(lerp(0.15, 1.15, k)); r.rotation.z = t * 0.6 + i * 0.3; r.position.x = Math.sin(z * 0.08 + t) * (1 - k) * 0.6; }
  for (const s of tunnel.streaks) { const u = s.userData; const z = ((u.z + (t - 30.3) * u.s) % 60) - 58; const k = sm(-58, 2, z); s.position.set(Math.cos(u.a + t * 0.8) * u.r * lerp(0.1, 1, k), Math.sin(u.a + t * 0.8) * u.r * lerp(0.1, 1, k), z); }
  tunnel.point.scale.setScalar(24 + Math.sin(t * 6) * 1.5);
  const s2 = t > 35.2 ? 1 + 2.4 * sm(36.0, 39.5, t) : 1;
  stretchTo(w, m, [0, 0, -0.6 + (t > 35.2 ? -0.4 * sm(36, 39.5, t) : 0)], 0, s2);
  w.rotation.set(Math.PI / 2 + Math.sin(t * 0.9) * 0.08, Math.sin(t * 0.7) * 0.08, t * 0.35);
  m.pose({ ...POSE.pencil, aL: [2.5 + Math.sin(t * 1.3) * 0.2, 0.5 + Math.sin(t * 1.1) * 0.2], aR: [2.6 + Math.sin(t * 1.2 + 1) * 0.2, 0.4], lL: [0.1 + Math.sin(t * 1.1) * 0.1, 0.2], lR: [-0.08, 0.3 + Math.sin(t) * 0.1], x: 0, y: 0, face: t > 35.2 ? 'worry' : 'o', look: [0, 0.8], yaw: 0.6, f: 1, helmet: true, sweat: t > 36, wind: [0, -1, 0], flutter: 1.1, sag: 0 }, t);
}
function updateM(t) {
  const m = man.M, w = wrap.M; stretchTo(w, m, [0, 0, 0], 0, 1); m.g.scale.setScalar(1);
  holeM.g.visible = t > 50.2; holeM.g.scale.setScalar(sm(50.4, 52.4, t) * 1.0 + 0.001);
  const br = Math.sin(t * 2.2) * 0.012;
  const think = { ...POSE.stand, aR: [1.0, 1.9], aL: [0.3, 0.3], lean: 0.05 + Math.sin(t * 0.8) * 0.03, x: 0, y: 0.9 + br, yaw: 0.5 };
  const relax = { ...POSE.stand, aL: [0.5, 0.2], aR: [-0.5, 0.2], lean: -0.15, x: 0, y: 0.9 + br * 1.6, yaw: 0.45 };
  const scared = { ...POSE.stand, aL: [0.7, 0.5], aR: [-0.5, 0.5], lean: -0.28, lL: [0.18, 0.15], lR: [-0.14, 0.12], x: 0, y: 0.88, yaw: 0.2 };
  let p = mixPose(mixPose(think, relax, sm(46.2, 47.0, t)), scared, sm(50.3, 51.0, t));
  Object.assign(p, { f: 1, wind: [lerp(-1, 0.4, sm(50.3, 51.5, t)), lerp(0.2, 1, sm(50.3, 51.5, t)), 0.1], flutter: lerp(0.5, 1.3, sm(50.3, 51.5, t)),
    face: t < 43 ? 'o' : t < 48 ? 'smile' : t < 50.3 ? 'flat' : 'o', look: t < 48 ? [0.3, 0] : t < 50.3 ? [0.6, 0.6] : [0, 1], sweat: t > 51.5 });
  m.pose(p, t);
}
