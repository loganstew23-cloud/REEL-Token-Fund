// Space kit (Stick Man toon preset, L7) from "What If You Jumped Into a Black Hole?".
// makeHole(T,{r,spin,hot}): black sphere, toon accretion disk shader (doppler, filaments, dust lanes), camera-facing lensed ring + photon rings,
//   polar jets, orbiting outlined rocks, infalling sparks; call .update(t, camera) each frame.
// spaceWorld(T, group): coloured star field, glint stars, milky-way band, nebulas, spiral galaxies, ringed planet, moon, lights.
import { toon, outline } from './toon.js';
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const lerp = (a, b, k) => a + (b - a) * k;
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
export function makeHole(T, o = {}) {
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
export function spaceWorld(T, Gp, o = {}) {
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
export function spaceBgTex(T) { const c = document.createElement('canvas'); c.width = 4; c.height = 512; const x = c.getContext('2d'); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#04030f'); g.addColorStop(0.55, '#120a33'); g.addColorStop(1, '#2a1450'); x.fillStyle = g; x.fillRect(0, 0, 4, 512); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; }
