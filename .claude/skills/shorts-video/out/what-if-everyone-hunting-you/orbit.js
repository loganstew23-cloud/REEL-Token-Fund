// O set: low Earth orbit. Earth (R 600, ~ISS altitude ratio), star field + milky way, the hero's capsule, the space station.
import * as THREE from 'three';
import { toon, outline } from '/engine/kit/toon.js';
import { H, canvasTex, glowTex, fbm2, bx } from '/engine/kit/util.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const ER = 600, EC = new THREE.Vector3(0, -660, 0);
export const OSUN = new THREE.Vector3(0.75, 0.45, -0.5).normalize();
export const ISS_Z = -24;

function earthTex() { // equirect land/ocean mask + biome colour (toon-flat)
  return canvasTex(2048, 1024, (x, w, h) => { const img = x.createImageData(w, h); const d = img.data;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const lon = i / w * 6.283, lat = (j / h - 0.5) * Math.PI; const px = Math.cos(lat) * Math.cos(lon), pz = Math.cos(lat) * Math.sin(lon), py = Math.sin(lat);
      const n = fbm2(px * 2.2 + 11 + py * 1.3, pz * 2.2 - 4 + py * 0.7, 6) + 0.18 * fbm2(px * 9 + 3, pz * 9 + py * 5, 3); const land = n > 0.58; const k = (j * w + i) * 4; const pol = Math.abs(lat) > 1.22;
      let r, g, b; if (pol) { r = 240; g = 246; b = 252; } else if (land) { const dry = fbm2(px * 5 + 40, pz * 5 + py * 3, 3); const hi = n - 0.58;
        if (dry > 0.58 && Math.abs(lat) < 0.6) { r = 214; g = 182; b = 120; } else if (hi > 0.12) { r = 130; g = 120; b = 100; } else { r = 78 + dry * 40; g = 138 + dry * 20; b = 62; } }
      else { const sh = Math.max(0, 1 - (0.58 - n) * 9); r = 26 + sh * 40; g = 86 + sh * 70; b = 168 + sh * 40; }
      d[k] = r; d[k + 1] = g; d[k + 2] = b; d[k + 3] = 255; }
    x.putImageData(img, 0, 0); }); }
function cloudTex() { return canvasTex(2048, 1024, (x, w, h) => { const img = x.createImageData(w, h); const d = img.data;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const lon = i / w * 6.283, lat = (j / h - 0.5) * Math.PI; const px = Math.cos(lat) * Math.cos(lon), pz = Math.cos(lat) * Math.sin(lon), py = Math.sin(lat);
    const n = fbm2(px * 4 + 70 + py * 3, pz * 4 - 20 + py * 2, 5); const a = Math.max(0, Math.min(1, (n - 0.55) * 5)); const k = (j * w + i) * 4; d[k] = d[k + 1] = d[k + 2] = 255; d[k + 3] = a * 235; }
  x.putImageData(img, 0, 0); }); }
function panelTex() { return canvasTex(512, 256, (x, w, h) => { x.fillStyle = '#c9a24a'; x.fillRect(0, 0, w, h); for (let r = 0; r < 8; r++) for (let q = 0; q < 16; q++) { const v = H(q, r) * 20; x.fillStyle = `rgb(${24 + v},${40 + v},${96 + v * 2})`; x.fillRect(q * 32 + 2, r * 32 + 2, 28, 28); x.fillStyle = 'rgba(160,190,255,0.25)'; x.fillRect(q * 32 + 2, r * 32 + 2, 28, 6); } }); }
function hullTex() { return canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#f2f2ee'; x.fillRect(0, 0, w, h); for (let r = 0; r < 8; r++) for (let q = 0; q < 8; q++) { const v = H(q + 3, r) * 14; x.fillStyle = `rgb(${226 + v},${226 + v},${220 + v})`; x.fillRect(q * 64 + 3, r * 64 + 3, 58, 58); x.fillStyle = 'rgba(120,120,120,0.35)'; x.fillRect(q * 64 + 28, r * 64 + 28, 6, 6); } }, [4, 2]); }

export function buildOrbit(G, o) {
  // stars + milky way band
  { const n = 6000, p = new Float32Array(n * 3), c = new Float32Array(n * 3); const cc = new THREE.Color();
    for (let i = 0; i < n; i++) { const band = i < 3500; let v; if (band) { const a = H(i, 1) * 6.283, w = (H(i, 2) + H(i, 3) + H(i, 4) - 1.5) * 0.28; v = new THREE.Vector3(Math.cos(a), w, Math.sin(a)).normalize().applyEuler(new THREE.Euler(0.9, 0.3, 0.5)); }
      else { const u = H(i, 5) * 2 - 1, a = H(i, 6) * 6.283; v = new THREE.Vector3(Math.sqrt(1 - u * u) * Math.cos(a), u, Math.sqrt(1 - u * u) * Math.sin(a)); }
      v.multiplyScalar(1800); p.set([v.x, v.y, v.z], i * 3); cc.set(['#ffffff', '#cfe0ff', '#ffe6c4', '#dcd2ff'][i % 4]).multiplyScalar(band ? 0.45 + H(i, 7) * 0.5 : 0.7 + H(i, 7) * 0.3); c.set([cc.r, cc.g, cc.b], i * 3); }
    const st = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3)).setAttribute('color', new THREE.BufferAttribute(c, 3)), new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true, fog: false, depthWrite: false }));
    st.renderOrder = -5; G.add(st); o.stars = st; }
  // sun disc + glare
  o.sunSpr = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 'rgba(255,255,250,1)'], [0.06, 'rgba(255,250,235,1)'], [0.12, 'rgba(255,230,190,0.5)'], [1, 'rgba(255,200,140,0)']]), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }));
  o.sunSpr.position.copy(OSUN).multiplyScalar(1600); o.sunSpr.scale.setScalar(520); G.add(o.sunSpr);
  // Earth: toon land/ocean with soft terminator, ocean glint, clouds, atmosphere rim
  const eu = { tMap: { value: earthTex() }, sun: { value: OSUN.clone() }, uT: { value: 0 } };
  const earth = new THREE.Mesh(new THREE.SphereGeometry(ER, 160, 96), new THREE.ShaderMaterial({ uniforms: eu,
    vertexShader: 'varying vec2 vUv; varying vec3 vN, vW; void main(){ vUv = uv; vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform sampler2D tMap; uniform vec3 sun; varying vec2 vUv; varying vec3 vN, vW;
      void main(){ vec3 c = texture2D(tMap, vUv).rgb; float l = dot(normalize(vN), sun); float d = smoothstep(-0.12, 0.25, l); float band = floor(clamp(l, 0., 1.) * 3. + 0.6) / 3.;
        vec3 V = normalize(cameraPosition - vW); vec3 Hh = normalize(V + sun); float ocean = step(c.b, c.r * 0.2 + c.b) * step(c.r, 0.45) * step(0.5, c.b);
        vec3 col = c * (0.35 + 0.65 * mix(d, band, 0.35)); col += vec3(1., 0.95, 0.85) * pow(max(dot(normalize(vN), Hh), 0.), 60.) * 0.55 * ocean * d;
        col = mix(col, vec3(1., 0.62, 0.36), smoothstep(0.25, 0., abs(l)) * 0.22); col += vec3(0.02, 0.03, 0.08) * (1. - d);
        float fr = pow(1. - max(dot(normalize(vN), V), 0.), 3.); col = mix(col, vec3(0.55, 0.78, 1.), fr * 0.55 * smoothstep(-0.2, 0.3, l));
        gl_FragColor = vec4(col, 1.); }` }));
  earth.position.copy(EC); earth.rotation.set(0.35, 1.9, 0.12); G.add(earth); o.earth = earth; o.eu = eu;
  const cl = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.006, 128, 80), new THREE.MeshLambertMaterial({ map: cloudTex(), transparent: true, depthWrite: false })); cl.position.copy(EC); cl.rotation.copy(earth.rotation); G.add(cl); o.clouds = cl;
  const atm = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.035, 128, 80), new THREE.ShaderMaterial({ uniforms: { sun: eu.sun }, transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN, vW; void main(){ vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform vec3 sun; varying vec3 vN, vW; void main(){ vec3 V = normalize(cameraPosition - vW); float f = pow(max(0., 1. - abs(dot(-vN, V)) ), 1.0); f = pow(f, 2.2) * smoothstep(1., 0.55, abs(dot(-vN, V)) + 0.4);
      float lit = smoothstep(-0.35, 0.35, dot(-vN, sun)); gl_FragColor = vec4(mix(vec3(0.2, 0.3, 0.7), vec3(0.45, 0.75, 1.), lit) * f * (0.25 + 0.9 * lit), 1.); }` }));
  atm.position.copy(EC); G.add(atm);

  // lights
  const key = new THREE.DirectionalLight('#fff4e6', 2.8); key.position.copy(OSUN).multiplyScalar(80); G.add(key); G.add(key.target); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 200 }); key.shadow.bias = -0.0005; o.key = key;
  G.add(new THREE.HemisphereLight('#8fb8ff', '#1a2a5a', 0.9)); const earthGlow = new THREE.DirectionalLight('#6aa8ff', 0.8); earthGlow.position.set(0, -60, 10); G.add(earthGlow);

  // capsule: lathe hull, big window on -z, warm cabin, thrusters, antenna
  const cap = new THREE.Group(); G.add(cap); o.cap = cap; const white = toon(THREE, '#f4f4f0', { map: hullTex() }), red = toon(THREE, '#e63340'), dark = toon(THREE, '#2a2d34'), metal = toon(THREE, '#a8aeb8');
  const prof = [[2.6, -2.2], [2.75, -1.6], [2.7, 0.8], [2.2, 2.4], [1.3, 3.6], [0.55, 4.3], [0.3, 4.6]].map(([r, y]) => new THREE.Vector2(r, y));
  const hull = new THREE.Mesh(new THREE.LatheGeometry(prof, 64, Math.PI + 0.62, Math.PI * 2 - 1.24), white); hull.castShadow = true; hull.material.side = THREE.DoubleSide; outline(THREE, hull, 0.05); cap.add(hull);
  // window frame (the gap left in the lathe faces -z)
  const frame = new THREE.Mesh(new THREE.TorusGeometry(1.6, 0.22, 12, 48), metal); frame.position.set(0, 0.6, -2.45); frame.scale.set(1.05, 1.25, 1); cap.add(frame); outline(THREE, frame, 0.03);
  const glassM = new THREE.MeshBasicMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.12, depthWrite: false }); const glass = new THREE.Mesh(new THREE.CircleGeometry(1.6, 48), glassM); glass.position.set(0, 0.6, -2.47); glass.scale.set(1.05, 1.25, 1); glass.rotation.y = Math.PI; cap.add(glass); o.glass = glass;
  const sheen = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 3.0), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.22, depthWrite: false })); sheen.position.set(-0.5, 0.7, -2.5); sheen.rotation.set(0, Math.PI, 0.5); cap.add(sheen);
  // close the hull around the window with a flat panel ring
  const fill = new THREE.Mesh(new THREE.RingGeometry(1.75, 2.75, 48, 1), white); fill.position.set(0, 0.6, -2.3); fill.scale.set(1, 1.15, 1); fill.rotation.y = Math.PI; cap.add(fill);
  const cabin = new THREE.Mesh(new THREE.CylinderGeometry(2.45, 2.55, 4.2, 40, 1, true, Math.PI + 0.66, Math.PI * 2 - 1.32), toon(THREE, '#5a5f6c', { side: THREE.BackSide })); cabin.position.y = 0.5; cap.add(cabin);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(2.5, 40).rotateX(-Math.PI / 2), toon(THREE, '#3a3e48')); fl.position.y = -1.5; cap.add(fl);
  for (let i = 0; i < 10; i++) { const a = Math.PI * 0.2 + i / 9 * Math.PI * 0.6; const pnl = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.6, 0.08), toon(THREE, '#2a2e38')); pnl.position.set(Math.cos(a) * 2.35, 1.4 + (i % 2) * 0.7, Math.sin(a) * 2.35); pnl.lookAt(0, pnl.position.y, 0); cap.add(pnl);
    const led = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.25), new THREE.MeshBasicMaterial({ color: ['#5ad1ff', '#7dff7a', '#ffb02a'][i % 3] })); led.position.copy(pnl.position).multiplyScalar(0.96); led.lookAt(0, led.position.y, 0); cap.add(led); }
  o.cabinL = new THREE.PointLight('#ffe2b8', 12, 8, 1.6); o.cabinL.position.set(0, 2.4, 0.6); cap.add(o.cabinL);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(2.65, 2.4, 0.6, 48), red); base.position.y = -2.3; cap.add(base); outline(THREE, base, 0.04);
  const svc = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.3, 3.2, 48), white); svc.position.y = -4.2; svc.castShadow = true; outline(THREE, svc, 0.05); cap.add(svc);
  const bell = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.6, 1.6, 32, 1, true), dark); bell.position.y = -6.5; cap.add(bell);
  for (let i = 0; i < 2; i++) { const pnl = new THREE.Mesh(new THREE.BoxGeometry(6, 0.08, 2.0), toon(THREE, '#ffffff', { map: panelTex() })); pnl.position.set((i ? 1 : -1) * 5.4, -4.2, 0); cap.add(pnl); outline(THREE, pnl, 0.03); }
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.2, 6), metal); ant.position.set(0, 5.6, 0); cap.add(ant);

  // the space station: truss, solar wings, radiators, modules, a long window module with the crew
  const iss = new THREE.Group(); iss.position.set(0, 1.5, ISS_Z); G.add(iss); o.iss = iss; const tm = toon(THREE, '#c8ccd4'), pT = panelTex();
  const tr = []; for (let x = -34; x < 34; x += 2) { for (const [y, z] of [[-0.8, -0.8], [0.8, -0.8], [0.8, 0.8], [-0.8, 0.8]]) tr.push(bx(2, 0.16, 0.16, x + 1, y - 0.08, z)); const d = new THREE.BoxGeometry(2.8, 0.1, 0.1); d.rotateZ(0.78); d.translate(x + 1, 0, 0.8); tr.push(d); }
  const truss = new THREE.Mesh(mergeGeometries(tr.map((q) => q.toNonIndexed())), tm); truss.position.y = 7; outline(THREE, truss, 0.02); iss.add(truss);
  for (const s of [-1, 1]) for (const k of [0, 1]) { const x = s * (22 + k * 9); const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 30, 8), tm); mast.position.set(x, 7, 0); mast.rotation.x = Math.PI / 2; iss.add(mast);
    for (const sz of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.08, 13), toon(THREE, '#ffffff', { map: pT })); w.position.set(x, 7, sz * 8); outline(THREE, w, 0.03); iss.add(w); } }
  for (const s of [-1, 1]) { const rad = new THREE.Mesh(new THREE.BoxGeometry(2.4, 6, 0.08), toon(THREE, '#f4f4f4')); rad.position.set(s * 12, 11, 0); outline(THREE, rad, 0.02); iss.add(rad); }
  const hm = toon(THREE, '#f2f2ee', { map: hullTex() }); const mod = (L, r, x, y, z, ax) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 32), hm); m.position.set(x, y, z); if (ax === 'x') m.rotation.z = Math.PI / 2; else if (ax === 'z') m.rotation.x = Math.PI / 2; m.castShadow = true; outline(THREE, m, 0.04); iss.add(m);
    for (const e of [-1, 1]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.1, 8, 32), toon(THREE, '#9aa0aa')); ring.position.copy(m.position); if (ax === 'x') { ring.rotation.y = Math.PI / 2; ring.position.x += e * L / 2; } else if (ax === 'z') ring.position.z += e * L / 2; else { ring.rotation.x = Math.PI / 2; ring.position.y += e * L / 2; } iss.add(ring); } return m; };
  mod(8, 1.9, 0, 3.2, 0, 'y'); mod(10, 1.9, -14, 0, -1, 'x'); mod(9, 2.1, 0, -2.6, -6, 'z');
  // window module (open front so the crew shows through a glass strip), facing +z (the capsule)
  const wm = new THREE.Group(); wm.position.set(4, 0, 0); iss.add(wm); o.wm = wm; const WL = 18, WR = 2.4;
  const shell = (a0, a1) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(WR, WR, WL, 48, 1, true, a0, a1), hm); m.rotation.z = Math.PI / 2; m.material = hm; m.castShadow = true; return m; };
  const top = shell(0.55, Math.PI * 2 - 1.1); // gap faces +z (the capsule) wm.add(top); outline(THREE, top, 0.04);
  for (const e of [-1, 1]) { const cap2 = new THREE.Mesh(new THREE.CircleGeometry(WR, 48), hm); cap2.position.x = e * WL / 2; cap2.rotation.y = e * Math.PI / 2; wm.add(cap2); const ring = new THREE.Mesh(new THREE.TorusGeometry(WR, 0.14, 8, 40), toon(THREE, '#9aa0aa')); ring.position.x = e * WL / 2; ring.rotation.y = Math.PI / 2; wm.add(ring); }
  const inner = new THREE.Mesh(new THREE.CylinderGeometry(WR - 0.1, WR - 0.1, WL - 0.2, 40, 1, true), toon(THREE, '#4c5260', { side: THREE.BackSide })); inner.rotation.z = Math.PI / 2; wm.add(inner);
  for (let i = 0; i < 5; i++) { const frm = new THREE.Mesh(new THREE.BoxGeometry(0.22, 1.9, 0.2), toon(THREE, '#8a909a')); frm.position.set(-WL / 2 + 1.5 + i * 3.75, 0, WR * 0.94); wm.add(frm); }
  const wg = new THREE.Mesh(new THREE.PlaneGeometry(WL - 0.6, 1.9), new THREE.MeshBasicMaterial({ color: '#cfeaff', transparent: true, opacity: 0.1, depthWrite: false })); wg.position.set(0, 0, WR * 0.95); wm.add(wg);
  o.issL = new THREE.PointLight('#fff0d8', 7, 16, 1.4); o.issL.position.set(0, 0.6, 0); wm.add(o.issL);
  for (let i = 0; i < 5; i++) { const strip = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.18), new THREE.MeshBasicMaterial({ color: '#fff6e0' })); strip.position.set(-7 + i * 3.5, 2.1, 0); strip.rotation.x = Math.PI / 2; wm.add(strip); }
  return o;
}
