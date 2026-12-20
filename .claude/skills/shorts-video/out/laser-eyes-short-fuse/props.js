// Laser Eyes short: procedural props (vending machine + dangling chips, bikes, fries, mirror, Earth that can crack and pop).
import { Reflector } from 'three/addons/objects/Reflector.js';
const hs = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 0.13) * 43758.5453; return x - Math.floor(x); };
const std = (T, color, o = {}) => new T.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0, ...o });
const canvasTex = (T, w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const shadow = (g) => g.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });

// ---------- vending machine: lit snack window, spiral rows, keypad, bill slot, pickup door; chips bag that hangs by one corner ----------
export function vendingMachine(T, { flip = false } = {}) {   // flip: control panel on the left, window on the right
  const g = new T.Group(), W = 1.05, H = 1.95, D = 0.85, sx = flip ? -1 : 1;
  const red = std(T, '#c4202a', { roughness: 0.35, metalness: 0.25 }), dark = std(T, '#1b1d22', { roughness: 0.4, metalness: 0.5 }), steel = std(T, '#b9bec6', { roughness: 0.25, metalness: 0.9 });
  const add = (geo, m, x, y, z, r) => { const o = new T.Mesh(geo, m); o.position.set(x, y, z); if (r) o.rotation.set(...r); g.add(o); return o; };
  add(new T.BoxGeometry(W + 0.04, 0.06, D + 0.04), dark, 0, 0.03, 0);                                           // plinth
  const sign = canvasTex(T, 512, 128, (x, w, h) => { const gr = x.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#fff6d8'); gr.addColorStop(1, '#ffd36a'); x.fillStyle = gr; x.fillRect(0, 0, w, h);
    x.font = '900 92px Montserrat, Arial Black'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#c4202a'; x.fillText('SNAX', w / 2, h / 2 + 4); });
  add(new T.PlaneGeometry(W * 0.9, 0.24), new T.MeshStandardMaterial({ map: sign, emissive: '#ffffff', emissiveMap: sign, emissiveIntensity: 0.55, roughness: 0.4 }), 0, H - 0.1, D / 2 + 0.005);
  // window: dark interior box + shelves + snacks
  const wx = -0.14 * sx, ww = 0.66, wy0 = 0.62, wh = 1.05, y0 = 0.06, T0 = 0.05;
  // hollow cabinet: back, sides, top, bottom + a front frame around the window (so the snacks inside are visible)
  add(new T.BoxGeometry(W, H, T0), red, 0, y0 + H / 2, -D / 2 + T0 / 2); for (const s2 of [-1, 1]) add(new T.BoxGeometry(T0, H, D), red, s2 * (W / 2 - T0 / 2), y0 + H / 2, 0);
  add(new T.BoxGeometry(W, T0, D), red, 0, y0 + H - T0 / 2, 0); add(new T.BoxGeometry(W, wy0 + 0.04, D), red, 0, (wy0 + 0.04) / 2 + 0.0, 0);
  const fl = wx - ww / 2, fr = wx + ww / 2, ft = wy0 + wh; const strip = (x0, x1, ya, yb) => add(new T.BoxGeometry(x1 - x0, yb - ya, T0), red, (x0 + x1) / 2, (ya + yb) / 2, D / 2 - T0 / 2);
  strip(-W / 2, fl, wy0, ft); strip(fr, W / 2, wy0, ft); strip(-W / 2, W / 2, ft, y0 + H - T0);
  add(new T.BoxGeometry(ww, wh, D - 0.12), new T.MeshStandardMaterial({ color: '#2a2d34', roughness: 0.6, side: T.BackSide }), wx, wy0 + wh / 2, 0);   // lit interior lining
  add(new T.BoxGeometry(ww, wh, 0.02), std(T, '#101216'), wx, wy0 + wh / 2, -D / 2 + 0.14);
  const snackC = ['#ff3b3b', '#ffcf2a', '#3a8bff', '#38c25a', '#ff7a1a', '#b04aff', '#ffffff', '#ff4fa0'];
  const rows = 4; g.userData.slots = [];
  for (let r = 0; r < rows; r++) { const y = wy0 + 0.08 + r * (wh / rows); add(new T.BoxGeometry(ww, 0.015, D - 0.2), steel, wx, y, 0.0);
    for (let c = 0; c < 4; c++) { const x = wx - ww / 2 + 0.09 + c * (ww - 0.18) / 3; const col = snackC[(r * 4 + c) % snackC.length];
      for (let k = 0; k < 3; k++) { const s = add(new T.BoxGeometry(0.12, 0.17, 0.05), std(T, col, { roughness: 0.3 }), x, y + 0.095, 0.2 - k * 0.12, [-0.12, 0, 0]); }
      const coil = new T.Mesh(new T.TorusGeometry(0.045, 0.006, 4, 24), steel); coil.position.set(x, y + 0.05, 0.27); g.add(coil); g.userData.slots.push([x, y, col]); } }
  const glass = new T.Mesh(new T.PlaneGeometry(ww + 0.04, wh + 0.04), new T.MeshPhysicalMaterial({ color: '#cfe6ff', roughness: 0.05, metalness: 0, transparent: true, opacity: 0.18, clearcoat: 1, envMapIntensity: 1.6 }));
  glass.position.set(wx, wy0 + wh / 2, D / 2 + 0.006); g.add(glass);
  const inLight = new T.PointLight('#eaf4ff', 0.9, 1.6, 2); inLight.position.set(wx, wy0 + wh - 0.1, 0.1); g.add(inLight);
  const lightStrip = add(new T.BoxGeometry(ww, 0.02, 0.02), new T.MeshStandardMaterial({ color: '#ffffff', emissive: '#eaf4ff', emissiveIntensity: 2.2 }), wx, wy0 + wh - 0.02, D / 2 - 0.05);
  // control panel: keypad, bill slot, coin return, display
  const px = (W / 2 - 0.13) * sx; add(new T.BoxGeometry(0.2, 0.9, 0.03), dark, px, wy0 + 0.5, D / 2 + 0.012);
  const disp = canvasTex(T, 128, 48, (x, w, h) => { x.fillStyle = '#062a12'; x.fillRect(0, 0, w, h); x.font = 'bold 30px monospace'; x.fillStyle = '#5cff8a'; x.fillText('$1.00', 14, 34); });
  add(new T.PlaneGeometry(0.15, 0.055), new T.MeshStandardMaterial({ map: disp, emissive: '#ffffff', emissiveMap: disp, emissiveIntensity: 0.8 }), px, wy0 + 0.86, D / 2 + 0.03);
  for (let i = 0; i < 12; i++) add(new T.BoxGeometry(0.038, 0.03, 0.015), steel, px - 0.045 + (i % 3) * 0.045, wy0 + 0.74 - Math.floor(i / 3) * 0.045, D / 2 + 0.03);
  const slot = add(new T.BoxGeometry(0.13, 0.025, 0.02), std(T, '#050505'), px, wy0 + 0.47, D / 2 + 0.03); g.userData.slot = slot;
  add(new T.BoxGeometry(0.13, 0.05, 0.025), steel, px, wy0 + 0.47, D / 2 + 0.024);
  add(new T.BoxGeometry(0.06, 0.06, 0.02), steel, px, wy0 + 0.33, D / 2 + 0.03);
  // pickup door
  add(new T.BoxGeometry(0.7, 0.24, 0.03), dark, wx, 0.36, D / 2 + 0.012); add(new T.BoxGeometry(0.66, 0.04, 0.035), steel, wx, 0.46, D / 2 + 0.02);
  // chips bag (pillow shape with a printed label), lives in the top-left slot and swings forward to hang by a corner
  const lab = canvasTex(T, 128, 160, (x, w, h) => { const gr = x.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#ffd21a'); gr.addColorStop(1, '#ff8a00'); x.fillStyle = gr; x.fillRect(0, 0, w, h);
    x.fillStyle = '#c4202a'; x.beginPath(); x.ellipse(w / 2, h * 0.42, w * 0.42, h * 0.2, -0.2, 0, 6.3); x.fill(); x.font = '900 34px Montserrat, Arial Black'; x.textAlign = 'center'; x.fillStyle = '#fff'; x.fillText('CHIPS', w / 2, h * 0.46);
    x.fillStyle = '#e9b33a'; for (let i = 0; i < 5; i++) { x.beginPath(); x.ellipse(28 + i * 18, h * 0.78, 12, 8, i, 0, 6.3); x.fill(); } });
  const bagGeo = new T.BoxGeometry(0.15, 0.2, 0.05, 6, 8, 2); const bp = bagGeo.attributes.position;
  for (let i = 0; i < bp.count; i++) { const x = bp.getX(i), y = bp.getY(i), z = bp.getZ(i); const pf = (1 - (x / 0.075) ** 2) * (1 - (y / 0.1) ** 4); bp.setZ(i, z * (0.4 + 1.6 * Math.max(0, pf))); }
  bagGeo.computeVertexNormals(); bagGeo.translate(0.075, -0.1, 0); // pivot at the top-left corner
  const bag = new T.Mesh(bagGeo, new T.MeshStandardMaterial({ map: lab, roughness: 0.25, metalness: 0.35 })); const [bx, sy] = g.userData.slots[flip ? 15 : 12];
  const bagPivot = new T.Group(); bagPivot.position.set(bx - 0.075, sy + 0.2, 0.18); g.userData.bagX = bx; bagPivot.add(bag); g.add(bagPivot); g.userData.bag = bagPivot; g.userData.bagMesh = bag;
  // u: 0 = in its slot, 1 = pushed to the coil end, tipped over and hanging by one corner (with a small pendulum swing)
  g.userData.setBag = (u, swing = 0) => { const k = Math.min(1, Math.max(0, u)); bagPivot.position.z = 0.18 + 0.09 * Math.min(1, k * 1.6); const tip = Math.max(0, (k - 0.55) / 0.45);
    bagPivot.rotation.set(-tip * 0.7 - swing * 0.08, 0, -tip * 0.6 - swing * 0.15); };   // bottom swings out toward the glass, caught by one corner
  shadow(g); glass.castShadow = false; lightStrip.castShadow = false; return g;
}

// ---------- bicycle: tube frame, spoked wheels, saddle, bars ----------
export function bicycle(T, color = '#2a7bd8') {
  const g = new T.Group(), fr = std(T, color, { roughness: 0.3, metalness: 0.4 }), blk = std(T, '#16171a', { roughness: 0.6 }), st = std(T, '#c9cdd3', { roughness: 0.2, metalness: 0.9 });
  const tube = (a, b, r = 0.018, m = fr) => { const A = new T.Vector3(...a), B = new T.Vector3(...b), L = A.distanceTo(B); const o = new T.Mesh(new T.CylinderGeometry(r, r, L, 8), m); o.position.copy(A).add(B).multiplyScalar(0.5); o.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), B.clone().sub(A).normalize()); g.add(o); };
  for (const x of [-0.52, 0.52]) { const w = new T.Mesh(new T.TorusGeometry(0.32, 0.022, 8, 36), blk); w.position.set(x, 0.34, 0); g.add(w); const rim = new T.Mesh(new T.TorusGeometry(0.29, 0.008, 6, 36), st); rim.position.copy(w.position); g.add(rim);
    for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI; tube([x + Math.cos(a) * 0.29, 0.34 + Math.sin(a) * 0.29, 0], [x - Math.cos(a) * 0.29, 0.34 - Math.sin(a) * 0.29, 0], 0.003, st); } }
  const bb = [-0.05, 0.36, 0], seat = [-0.18, 0.86, 0], head = [0.38, 0.84, 0];
  tube(bb, seat); tube(bb, head, 0.022); tube(seat, head); tube(bb, [-0.52, 0.34, 0]); tube(seat, [-0.52, 0.34, 0]); tube(head, [0.52, 0.34, 0]);
  tube(seat, [-0.2, 0.93, 0], 0.012, st); const sd = new T.Mesh(new T.BoxGeometry(0.24, 0.05, 0.11), blk); sd.position.set(-0.22, 0.96, 0); g.add(sd);
  tube(head, [0.4, 1.0, 0], 0.014, st); tube([0.4, 1.0, -0.24], [0.4, 1.0, 0.24], 0.014, st);
  shadow(g); return g;
}

// ---------- fries: one fry, a carton of them ----------
export function fry(T) { const m = new T.Mesh(new T.BoxGeometry(0.016, 0.12, 0.016), std(T, '#f2c14a', { roughness: 0.6, emissive: '#3a2400', emissiveIntensity: 0.2 })); m.castShadow = true; return m; }
export function friesCarton(T, n = 7) {
  const g = new T.Group(); const box = new T.Mesh(new T.CylinderGeometry(0.075, 0.05, 0.12, 4, 1, true).rotateY(Math.PI / 4), new T.MeshStandardMaterial({ color: '#d8232f', roughness: 0.5, side: T.DoubleSide }));
  box.position.y = 0.06; g.add(box); const bt = new T.Mesh(new T.BoxGeometry(0.07, 0.005, 0.07), std(T, '#b81c27')); bt.position.y = 0.002; g.add(bt);
  for (let i = 0; i < n; i++) { const f = fry(T); f.position.set((hs(i, 1) - 0.5) * 0.07, 0.1 + hs(i, 2) * 0.03, (hs(i, 3) - 0.5) * 0.07); f.rotation.set((hs(i, 4) - 0.5) * 0.5, 0, (hs(i, 5) - 0.5) * 0.5); g.add(f); }
  shadow(g); return g;
}

// ---------- cracked hand mirror: real reflection + crack lines + frame ----------
export function handMirror(T, renderer) {
  const g = new T.Group(); const R = 0.16;
  const refl = new Reflector(new T.CircleGeometry(R, 40), { textureWidth: 512, textureHeight: 512, color: '#c8ccd2', clipBias: 0.003 }); g.add(refl);
  const crack = canvasTex(T, 512, 512, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = 'rgba(255,255,255,0.9)'; x.lineCap = 'round'; const cx = w * 0.58, cy = h * 0.42;
    for (let i = 0; i < 11; i++) { let a = i / 11 * 6.283 + hs(i, 4) * 0.4, px = cx, py = cy; x.lineWidth = 3.2 - i * 0.12; x.beginPath(); x.moveTo(px, py);
      for (let k = 0; k < 7; k++) { a += (hs(i * 7 + k, 9) - 0.5) * 0.6; const l = 22 + hs(i, k) * 40; px += Math.cos(a) * l; py += Math.sin(a) * l; x.lineTo(px, py); } x.stroke(); }
    x.lineWidth = 1.6; for (let r = 30; r < 120; r += 34) { x.beginPath(); for (let k = 0; k <= 24; k++) { const a = k / 24 * 6.283, rr = r * (0.85 + 0.3 * hs(k, r)); k ? x.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr) : x.moveTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } x.stroke(); } });
  const cm = new T.Mesh(new T.CircleGeometry(R, 40), new T.MeshBasicMaterial({ map: crack, transparent: true, opacity: 0.75, depthWrite: false })); cm.position.z = 0.002; g.add(cm);
  const frame = new T.Mesh(new T.TorusGeometry(R + 0.012, 0.016, 10, 48), std(T, '#c9a24a', { roughness: 0.3, metalness: 0.9 })); g.add(frame);
  const back = new T.Mesh(new T.CircleGeometry(R + 0.02, 40), std(T, '#7a5a2a', { roughness: 0.5, metalness: 0.4 })); back.rotation.y = Math.PI; back.position.z = -0.006; g.add(back);
  const handle = new T.Mesh(new T.CylinderGeometry(0.018, 0.022, 0.16, 12), std(T, '#c9a24a', { roughness: 0.3, metalness: 0.9 })); handle.position.y = -R - 0.09; g.add(handle);
  g.userData.refl = refl; frame.castShadow = handle.castShadow = true; return g;
}

// ---------- Earth: oceans, continents, ice caps, clouds, atmosphere; uCrack spreads glowing fissures from an impact point ----------
const EARTH_N = `float eh(vec3 p){ return fract(sin(dot(p, vec3(12.99, 78.23, 37.71))) * 43758.55); }
  float en(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(eh(i), eh(i + vec3(1,0,0)), f.x), mix(eh(i + vec3(0,1,0)), eh(i + vec3(1,1,0)), f.x), f.y),
    mix(mix(eh(i + vec3(0,0,1)), eh(i + vec3(1,0,1)), f.x), mix(eh(i + vec3(0,1,1)), eh(i + vec3(1,1,1)), f.x), f.y), f.z); }
  float ef(vec3 p){ float s = 0., a = .5; for (int i = 0; i < 6; i++){ s += a * en(p); p = p * 2.03 + 1.7; a *= .5; } return s; }
  float vor(vec3 p){ vec3 i = floor(p), f = fract(p); float d1 = 9., d2 = 9.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++){ vec3 o = vec3(x, y, z); vec3 r = o + vec3(eh(i + o), eh(i + o + 7.1), eh(i + o + 3.3)) - f; float d = dot(r, r); if (d < d1){ d2 = d1; d1 = d; } else if (d < d2) d2 = d; } return sqrt(d2) - sqrt(d1); }`;
export function earth(T, R = 26) {
  const g = new T.Group(); const U = { uCrack: { value: 0 }, uHit: { value: new T.Vector3(0, 1, 0) }, uTime: { value: 0 }, uSun: { value: new T.Vector3(0.6, 0.5, 0.6).normalize() } };
  const m = new T.ShaderMaterial({ uniforms: U, vertexShader: `varying vec3 vP, vN, vV; void main(){ vP = normalize(position); vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uCrack, uTime; uniform vec3 uHit, uSun; varying vec3 vP, vN, vV; ${EARTH_N}
      void main(){ vec3 p = vP; float c = ef(p * 2.2 + 3.), lat = abs(dot(p, normalize(vec3(0.15, 0.45, -0.88)))); /* poles off to the side: camera sees oceans + continents, not the ice cap */
        float land = smoothstep(0.5, 0.53, c + 0.04 * en(p * 30.)); vec3 ocean = mix(vec3(0.02, 0.09, 0.28), vec3(0.05, 0.3, 0.55), smoothstep(0.3, 0.5, c));
        vec3 gr = mix(vec3(0.16, 0.42, 0.12), vec3(0.55, 0.46, 0.24), smoothstep(0.55, 0.75, ef(p * 5. + 9.)) * (1. - lat));
        vec3 col = mix(ocean, gr, land); col = mix(col, vec3(0.95), smoothstep(0.8, 0.86, lat + 0.05 * en(p * 9.)));
        float cl = smoothstep(0.55, 0.75, ef(p * 3.4 + vec3(uTime * 0.01, 0., 0.) + 20.)); col = mix(col, vec3(0.92), cl * 0.6);
        vec3 n = normalize(vN); float dif = clamp(dot(n, normalize(uSun)), 0., 1.); vec3 lit = col * (0.05 + 0.95 * dif);
        float fr = pow(1. - clamp(dot(n, normalize(vV)), 0., 1.), 2.5); lit += vec3(0.3, 0.55, 1.) * fr * (0.15 + 0.5 * dif);
        // cracks: voronoi edges inside a cap that grows from the beam's impact point; magma glow + light leaking out
        float d = acos(clamp(dot(p, normalize(uHit)), -1., 1.)); float cap = 1. - smoothstep(uCrack * 3.3 - 0.25, uCrack * 3.3, d);
        float v = vor(p * 6.), v2 = vor(p * 17. + 4.); float edge = (1. - smoothstep(0.02, 0.07, v)) + 0.6 * (1. - smoothstep(0.02, 0.05, v2)) * step(0.4, uCrack);
        vec3 mag = vec3(3.2, 0.9, 0.12) * (0.75 + 0.25 * sin(uTime * 20. + d * 30.)); lit = mix(lit, lit * 0.35, cap * uCrack * 0.6);
        lit += mag * edge * cap * (0.5 + 1.5 * uCrack); lit += vec3(1.4, 0.3, 0.05) * smoothstep(0.7, 1., uCrack) * 0.6;
        gl_FragColor = vec4(1. - exp(-lit * 1.5), 1.); }` }); /* soft tone curve: no clipped white */
  const ball = new T.Mesh(new T.SphereGeometry(R, 96, 64), m); g.add(ball);
  const atm = new T.Mesh(new T.SphereGeometry(R * 1.035, 64, 48), new T.ShaderMaterial({ transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.BackSide, uniforms: U,
    vertexShader: `varying vec3 vN, vV; void main(){ vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uCrack; varying vec3 vN, vV; void main(){ float f = pow(1. - abs(dot(normalize(vN), normalize(vV))), 3.); vec3 c = mix(vec3(0.25, 0.55, 1.), vec3(1., 0.3, 0.05), uCrack); gl_FragColor = vec4(c * f * 1.6, 1.); }` }));
  g.add(atm); g.userData = { U, ball, atm, R }; return g;
}

// ---------- planet burst: flash core, fire ring (expanding torus), molten chunks flung outward (pure function of t) ----------
export function planetBurst(T, R = 26, n = 420) {
  const g = new T.Group(); g.visible = false;
  const core = new T.Mesh(new T.SphereGeometry(1, 48, 32), new T.ShaderMaterial({ uniforms: { uA: { value: 0 }, uT: { value: 0 } }, transparent: true, blending: T.AdditiveBlending, depthWrite: false,
    vertexShader: `varying vec3 vN, vV, vP; void main(){ vP = position; vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uA, uT; varying vec3 vN, vV, vP; ${EARTH_N} void main(){ float f = abs(dot(normalize(vN), normalize(vV))); float n = ef(vP * 3. + uT * 2.);
      vec3 c = mix(vec3(1.6, 0.25, 0.03), vec3(4., 2.6, 1.2), pow(f, 2.) * n); gl_FragColor = vec4(c * uA * (0.4 + f), 1.); }` }));
  g.add(core);
  const ring = new T.Mesh(new T.RingGeometry(0.75, 1, 128, 1), new T.ShaderMaterial({ uniforms: { uA: { value: 0 } }, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide,
    vertexShader: `varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uA; varying vec2 vU; void main(){ float r = length(vU - 0.5) * 2.; float k = smoothstep(0.75, 0.9, r) * (1. - smoothstep(0.9, 1., r)); gl_FragColor = vec4(vec3(3., 1.2, 0.3) * k * uA, 1.); }` }));
  ring.rotation.x = -Math.PI / 2 + 0.35; g.add(ring);
  const chunkGeo = new T.DodecahedronGeometry(1, 0); const cm = new T.MeshStandardMaterial({ color: '#4a3a30', roughness: 0.9, emissive: '#ff5a10', emissiveIntensity: 1.2 });
  const chunks = new T.InstancedMesh(chunkGeo, cm, n); chunks.frustumCulled = false; g.add(chunks);
  const C = [], M = new T.Matrix4(), Q = new T.Quaternion(), P = new T.Vector3(), S = new T.Vector3(), E = new T.Euler();
  for (let i = 0; i < n; i++) { const u = hs(i, 1) * 2 - 1, a = hs(i, 2) * 6.283, d = new T.Vector3(Math.sqrt(1 - u * u) * Math.cos(a), u * 0.55, Math.sqrt(1 - u * u) * Math.sin(a)).normalize();
    C.push({ d, sp: 8 + hs(i, 3) * 26, s: 0.25 + hs(i, 4) ** 3 * 2.6, w: [hs(i, 5) * 3, hs(i, 6) * 3, hs(i, 7) * 3], r0: R * (0.6 + 0.4 * hs(i, 8)) }); }
  g.userData.set = (age, t) => { g.visible = age >= 0; if (age < 0) return; const k = Math.min(1, age / 0.25);
    core.scale.setScalar(R * (0.9 + 0.9 * (1 - Math.exp(-age * 2.2)))); core.material.uniforms.uA.value = Math.max(0, 1.4 * (1 - age / 3.2)) * k; core.material.uniforms.uT.value = t;
    ring.scale.setScalar(R * (1.1 + age * 26)); ring.material.uniforms.uA.value = Math.max(0, 1.2 - age * 0.4);
    C.forEach((c, i) => { const r = c.r0 + c.sp * age * (1 - Math.exp(-age * 0.4)) / Math.max(0.2, age * 0.4) * Math.min(1, age); P.copy(c.d).multiplyScalar(c.r0 + c.sp * age);
      Q.setFromEuler(E.set(c.w[0] * age, c.w[1] * age, c.w[2] * age)); M.compose(P, Q, S.setScalar(c.s * Math.min(1, age * 4))); chunks.setMatrixAt(i, M); });
    chunks.instanceMatrix.needsUpdate = true; cm.emissiveIntensity = 2.4 * Math.exp(-age * 0.6) + 0.15; };
  return g;
}
