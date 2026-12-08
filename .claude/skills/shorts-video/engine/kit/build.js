// L11 buildings + streets. Procedural, detailed, grounded: every foundation/sidewalk/pole reaches 0.6–1 m below its
// base so a slope never shows a gap (nothing floats). Surfaces use canvas textures at world scale (boxUV) with bump,
// merged per material (few draw calls). Windows are "interior-mapped": a fake 3D room (walls, floor, ceiling, back-wall
// picture, curtains) seen through reflective glass, lit at night.
//   const h = makeHouse(THREE, { w: 8, d: 7, floors: 2, wall: 'siding', color: '#e9dcc4', roof: 'gable', roofColor: '#8a3b2a', seed: 2 });
//   h.g.position.set(x, L.h(x, z), z); h.g.rotation.y = a; scene.add(h.g);   // front = +z
//   const a = makeApartment(THREE, { w: 14, d: 10, floors: 6, wall: 'brick', shop: 'CAFE', seed: 4 });
//   const st = makeStreet(THREE, { len: 80, w: 8 });   // along x, centred on z = 0, road top y = 0, sidewalks y = 0.15
//   night: setNight(k) on any returned object (window glow, lamps)
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { NOISE_GLSL } from './sky.js';
const R = (s) => () => (s = (s * 16807 + 11) % 2147483647) / 2147483647;
const TX = {};
function tex(T, key, w, h, draw) { if (TX[key]) return TX[key]; const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h, R(key.length * 131 + w));
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return (TX[key] = t); }
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16); const f = (v) => Math.max(0, Math.min(255, Math.round(v * k))); return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`; };
// texture library (each tile = `s` metres, see MATS)
const DRAW = {
  brick: (col) => (x, w, h, r) => { x.fillStyle = '#b8b0a4'; x.fillRect(0, 0, w, h); const rows = 16, bw = w / 4;
    for (let j = 0; j < rows; j++) for (let i = -1; i < 5; i++) { const ox = (j % 2) * bw / 2; x.fillStyle = shade(col, 0.78 + r() * 0.36); x.fillRect(i * bw + ox + 2, j * (h / rows) + 2, bw - 4, h / rows - 4);
      for (let k = 0; k < 6; k++) { x.fillStyle = `rgba(0,0,0,${0.08 * r()})`; x.fillRect(i * bw + ox + r() * bw, j * (h / rows) + r() * (h / rows), 3, 2); } } },
  siding: (col) => (x, w, h, r) => { const rows = 10; for (let j = 0; j < rows; j++) { const y = j * h / rows; const g = x.createLinearGradient(0, y, 0, y + h / rows); g.addColorStop(0, shade(col, 1.02)); g.addColorStop(0.85, shade(col, 0.95)); g.addColorStop(1, shade(col, 0.66));
      x.fillStyle = g; x.fillRect(0, y, w, h / rows); for (let k = 0; k < 20; k++) { x.fillStyle = `rgba(0,0,0,${0.03 * r()})`; x.fillRect(r() * w, y + r() * h / rows, 20 + r() * 40, 1); } } },
  plaster: (col) => (x, w, h, r) => { x.fillStyle = col; x.fillRect(0, 0, w, h); for (let k = 0; k < 2500; k++) { x.fillStyle = r() > 0.5 ? 'rgba(0,0,0,0.05)' : 'rgba(255,255,255,0.07)'; x.fillRect(r() * w, r() * h, 2 + r() * 3, 2 + r() * 3); }
    for (let k = 0; k < 8; k++) { const g = x.createRadialGradient(r() * w, r() * h, 0, r() * w, r() * h, 60); g.addColorStop(0, 'rgba(90,80,60,0.08)'); g.addColorStop(1, 'rgba(90,80,60,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h); } },
  stone: (col) => (x, w, h, r) => { x.fillStyle = '#6f6a62'; x.fillRect(0, 0, w, h); for (let j = 0; j < 5; j++) { let px = -r() * 40; const y = j * h / 5; while (px < w) { const sw = 40 + r() * 60; x.fillStyle = shade(col, 0.7 + r() * 0.5); x.beginPath(); x.roundRect(px + 3, y + 3, sw - 6, h / 5 - 6, 8); x.fill(); px += sw; } } },
  tile: (col) => (x, w, h, r) => { const rows = 8, n = 8; for (let j = 0; j < rows; j++) for (let i = -1; i <= n; i++) { const ox = (j % 2) * w / n / 2, cx = i * w / n + ox, y = j * h / rows;
      const g = x.createLinearGradient(cx, 0, cx + w / n, 0); g.addColorStop(0, shade(col, 0.7)); g.addColorStop(0.5, shade(col, 1.12 * (0.88 + r() * 0.2))); g.addColorStop(1, shade(col, 0.68)); x.fillStyle = g; x.fillRect(cx, y, w / n, h / rows);
      x.fillStyle = 'rgba(0,0,0,0.35)'; x.fillRect(cx, y + h / rows - 5, w / n, 5); } },
  shingle: (col) => (x, w, h, r) => { const rows = 12; for (let j = 0; j < rows; j++) { let px = -(j % 2) * 20; while (px < w) { const sw = 26 + r() * 24; x.fillStyle = shade(col, 0.75 + r() * 0.4); x.fillRect(px + 1, j * h / rows, sw - 2, h / rows - 3); px += sw; } x.fillStyle = 'rgba(0,0,0,0.4)'; x.fillRect(0, (j + 1) * h / rows - 3, w, 3); } },
  planks: (col) => (x, w, h, r) => { const n = 6; for (let i = 0; i < n; i++) { x.fillStyle = shade(col, 0.82 + r() * 0.3); x.fillRect(i * w / n, 0, w / n - 3, h); for (let k = 0; k < 30; k++) { x.fillStyle = `rgba(40,20,5,${0.12 * r()})`; x.fillRect(i * w / n + r() * w / n, 0, 1, h); } x.fillStyle = 'rgba(0,0,0,0.5)'; x.fillRect(i * w / n + w / n - 3, 0, 3, h); } },
  asphalt: () => (x, w, h, r) => { x.fillStyle = '#3d3f42'; x.fillRect(0, 0, w, h); for (let k = 0; k < 9000; k++) { const v = 40 + r() * 70; x.fillStyle = `rgb(${v},${v},${v + 3})`; x.fillRect(r() * w, r() * h, 1.5, 1.5); }
    x.strokeStyle = 'rgba(15,15,15,0.7)'; x.lineWidth = 1.5; for (let k = 0; k < 3; k++) { x.beginPath(); let px = r() * w, py = r() * h; x.moveTo(px, py); for (let s = 0; s < 8; s++) { px += (r() - 0.5) * 40; py += (r() - 0.3) * 30; x.lineTo(px, py); } x.stroke(); }
    for (let k = 0; k < 4; k++) { x.fillStyle = 'rgba(20,20,22,0.18)'; x.beginPath(); x.ellipse(r() * w, r() * h, 30 + r() * 40, 20 + r() * 30, r(), 0, 6.28); x.fill(); } },
  pavers: () => (x, w, h, r) => { x.fillStyle = '#9a958c'; x.fillRect(0, 0, w, h); const n = 4; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { x.fillStyle = shade('#c9c3b8', 0.86 + r() * 0.2); x.fillRect(i * w / n + 2, j * h / n + 2, w / n - 4, h / n - 4); for (let k = 0; k < 40; k++) { x.fillStyle = 'rgba(0,0,0,0.06)'; x.fillRect(i * w / n + r() * w / n, j * h / n + r() * h / n, 2, 2); } } },
  concrete: () => (x, w, h, r) => { x.fillStyle = '#b9b5ae'; x.fillRect(0, 0, w, h); for (let k = 0; k < 4000; k++) { x.fillStyle = r() > 0.5 ? 'rgba(0,0,0,0.06)' : 'rgba(255,255,255,0.06)'; x.fillRect(r() * w, r() * h, 2, 2); } },
  louver: (col) => (x, w, h) => { for (let j = 0; j < 16; j++) { const g = x.createLinearGradient(0, j * h / 16, 0, (j + 1) * h / 16); g.addColorStop(0, shade(col, 1.1)); g.addColorStop(1, shade(col, 0.6)); x.fillStyle = g; x.fillRect(0, j * h / 16, w, h / 16); } },
  grille: () => (x, w, h) => { x.fillStyle = '#d8dadc'; x.fillRect(0, 0, w, h); x.fillStyle = '#6a6e72'; for (let i = 0; i < 18; i++) x.fillRect(8, 8 + i * 13, w - 16, 6); },
};
// material cache: kind + colour -> MeshStandardMaterial (map + bump), s = metres per texture tile
const MATS = {}; const S_OF = { brick: 1.6, siding: 2.2, plaster: 3, stone: 2.4, tile: 2.2, shingle: 2.4, planks: 1.4, asphalt: 6, pavers: 2.4, concrete: 3, louver: 1, grille: 0.6 };
export function mat(T, kind, col = '#ffffff', o = {}) { const key = kind + col + (o.rough ?? '') + (o.metal ?? ''); if (MATS[key]) return MATS[key];
  if (!DRAW[kind]) return (MATS[key] = new T.MeshStandardMaterial({ color: col, roughness: o.rough ?? 0.6, metalness: o.metal ?? 0, emissive: o.emissive ?? '#000', emissiveIntensity: o.ei ?? 0 }));
  const t = tex(T, kind + col, 256, 256, DRAW[kind](col)); return (MATS[key] = new T.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: o.bump ?? 1.2, roughness: o.rough ?? 0.88, metalness: 0 })); }
// world-scale UVs (box projection) so every part shows its texture at the same physical size
function boxUV(T, g, s) { const p = g.attributes.position, n = g.attributes.normal; const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)); let u, v; if (ax >= ay && ax >= az) { u = p.getZ(i); v = p.getY(i); } else if (ay >= az) { u = p.getX(i); v = p.getZ(i); } else { u = p.getX(i); v = p.getY(i); } uv[i * 2] = u / s; uv[i * 2 + 1] = v / s; }
  g.setAttribute('uv', new T.BufferAttribute(uv, 2)); return g; }
// builder: collects geometry per material, bakes world UVs, merges
function builder(T) { const parts = new Map(); const M4 = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), P = new T.Vector3(), S = new T.Vector3();
  const B = { add(m, g, { pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1], uvS, keepUV = false } = {}) { g = g.index ? g.toNonIndexed() : g.clone(); g.applyMatrix4(M4.compose(P.set(...pos), Q.setFromEuler(E.set(...rot)), S.set(...scl)));
      if (!keepUV) boxUV(T, g, uvS ?? m.userData?.s ?? 2); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'aSeed'].includes(k)) g.deleteAttribute(k); if (!parts.has(m)) parts.set(m, []); parts.get(m).push(g); return B; },
    box(m, w, h, d, x, y, z, o = {}) { return B.add(m, new T.BoxGeometry(w, h, d), { pos: [x, y + h / 2, z], ...o }); },
    build(shadow = true) { const g = new T.Group(); for (const [m, gs] of parts) { const mm = new T.Mesh(mergeGeometries(gs), m); mm.castShadow = shadow && !m.userData.noShadow; mm.receiveShadow = true; g.add(mm); } return g; } };
  return B; }
// ---------- interior-mapped window glass ----------
const WIN = { mats: [] };
function winMat(T, o = {}) {
  const m = new T.ShaderMaterial({ uniforms: { lit: { value: 0 }, env: { value: 0.55 }, ...T.UniformsLib.fog, depth: { value: o.depth ?? 1.6 }, shop: { value: o.shop ? 1 : 0 } }, fog: true,
    vertexShader: `attribute float aSeed; varying vec2 vUv; varying vec3 vW, vN; varying float vSeed;
      #include <fog_pars_vertex>
      void main(){ vUv = uv; vSeed = aSeed; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
      }`,
    fragmentShader: `uniform float lit, env, depth, shop; varying vec2 vUv; varying vec3 vW, vN; varying float vSeed; ${NOISE_GLSL}
      #include <fog_pars_fragment>
      void main(){ vec3 N = normalize(vN), Tg = normalize(cross(vec3(0., 1., 0.), N)), Bt = vec3(0., 1., 0.); vec3 rd = normalize(vW - cameraPosition);
        vec3 r = vec3(dot(rd, Tg), dot(rd, Bt), dot(rd, N)); vec3 o = vec3(vUv * 2. - 1., 0.); float D = depth;
        float tx = (sign(r.x) - o.x) / r.x, ty = (sign(r.y) - o.y) / r.y, tz = (-D - o.z) / min(r.z, -1e-3); float t = min(min(tx, ty), tz); vec3 h = o + r * t;
        float s = vSeed; vec3 wallc = mix(vec3(0.75, 0.68, 0.55), vec3(0.55, 0.65, 0.72), fract(s * 7.13)) * (0.8 + 0.2 * fract(s * 3.7));
        vec3 c; if (t == tz) { c = wallc; vec2 q = h.xy; if (abs(q.x - (fract(s * 5.1) - 0.5)) < 0.32 && abs(q.y - 0.15) < 0.22) c = mix(vec3(0.25, 0.35, 0.5), vec3(0.8, 0.5, 0.3), fract(s * 9.)) ; // picture
          if (shop > 0.5 && q.y < -0.2) c = mix(vec3(0.6, 0.45, 0.3), vec3(0.9, 0.85, 0.7), step(0.5, fract(q.x * 3.))); }                   // shelves
        else if (t == ty) c = h.y < 0. ? mix(vec3(0.42, 0.28, 0.16), vec3(0.55, 0.38, 0.22), step(0.5, fract(h.x * 4. + h.z))) : vec3(0.9, 0.88, 0.84);
        else c = wallc * 0.8;
        float depthK = clamp(-h.z / D, 0., 1.); float day = 0.22 + 0.25 * (1. - depthK); float night = lit * step(0.35, fract(s * 13.7)) * (1.1 - 0.4 * depthK);
        vec3 col = c * (day + night * vec3(1.5, 1.15, 0.7)); if (t == ty && h.y > 0. && night > 0.) col += vec3(1., 0.8, 0.5) * night * smoothstep(0.9, 0.1, length(h.xz - vec2(0., -D * 0.5))) * 0.8;
        // curtains (fabric folds), some half drawn
        float cw = 0.18 + 0.35 * fract(s * 4.3); float cu = vUv.x < cw ? vUv.x / cw : vUv.x > 1. - cw ? (1. - vUv.x) / cw : -1.;
        if (shop < 0.5 && cu >= 0. && fract(s * 2.9) > 0.4) { float cs = fract(s * 6.1); vec3 cc = cs < 0.5 ? vec3(0.86, 0.83, 0.76) : cs < 0.7 ? vec3(0.45, 0.55, 0.68) : cs < 0.85 ? vec3(0.7, 0.62, 0.45) : vec3(0.62, 0.24, 0.2); col = cc * (0.7 + 0.3 * sin(cu * 18.)) * (0.45 + night * 1.2); }
        // glass: fresnel sky reflection + streak
        float fr = 0.08 + 0.85 * pow(1. - abs(dot(rd, N)), 4.); vec3 sky = mix(vec3(0.75, 0.83, 0.9), vec3(0.35, 0.5, 0.75), clamp(reflect(rd, N).y, 0., 1.)) * (1. - lit * 0.8);
        col = mix(col, sky, fr * env) + vec3(0.06) * smoothstep(0.02, 0., abs(vUv.x + vUv.y * 0.6 - 0.8)) * (1. - lit);
        gl_FragColor = vec4(col, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  m.userData.noShadow = true; WIN.mats.push(m); return m;
}
// a glass quad (uv 0..1) with a per-window random seed attribute
function glass(T, w, h, seed) { const g = new T.PlaneGeometry(w, h); g.setAttribute('aSeed', new T.BufferAttribute(new Float32Array(4).fill(seed), 1)); return g; }
// ---------- window assembly on a wall facing +z (local) ----------
function addWindow(T, B, M, x, y, z, ww, wh, r, o = {}) { const fz = z; const tr = M.trim, fd = 0.07;
  B.add(M.glass, glass(T, ww, wh, r()), { pos: [x, y + wh / 2, fz + 0.005], keepUV: true });
  B.box(tr, ww + 0.16, 0.08, fd, x, y + wh, fz + fd / 2); B.box(tr, ww + 0.16, 0.08, fd, x, y - 0.08, fz + fd / 2);          // head + bottom rail
  B.box(tr, 0.08, wh, fd, x - ww / 2 - 0.04, y, fz + fd / 2); B.box(tr, 0.08, wh, fd, x + ww / 2 + 0.04, y, fz + fd / 2);   // jambs
  B.box(tr, 0.035, wh, 0.03, x, y, fz + 0.02); B.box(tr, ww, 0.035, 0.03, x, y + wh * 0.58, fz + 0.02);                         // mullions
  B.box(M.sill ?? tr, ww + 0.34, 0.06, 0.17, x, y - 0.14, fz + 0.085);                                                          // sill
  if (o.lintel) B.box(o.lintel, ww + 0.4, 0.2, 0.06, x, y + wh + 0.08, fz + 0.03);
  if (o.shutters) for (const s of [-1, 1]) B.box(o.shutters, ww * 0.5, wh + 0.05, 0.04, x + s * (ww * 0.75 + 0.12), y - 0.02, fz + 0.03, { uvS: 1 });
  if (o.box && r() < 0.6) { B.box(M.planter, ww + 0.1, 0.2, 0.2, x, y - 0.36, fz + 0.12); for (let k = 0; k < 7; k++) B.add(r() > 0.5 ? M.bloomA : M.bloomB, new T.SphereGeometry(0.075, 7, 5), { pos: [x - ww / 2 + 0.05 + (k / 6) * (ww - 0.1), y - 0.13 + r() * 0.05, fz + 0.12 + (r() - 0.5) * 0.08] }); }
}
// ---------- house ----------
export function makeHouse(T, o = {}) {
  const w = o.w ?? 8, d = o.d ?? 7, fl = o.floors ?? 2, fh = o.fh ?? 2.75, base = 0.5, H = base + fl * fh, r = R((o.seed ?? 1) * 977 + 3);
  const M = { wall: mat(T, o.wall ?? 'siding', o.color ?? '#e8dcc6'), trim: mat(T, 'paint', o.trim ?? '#f6f3ec', { rough: 0.5 }), found: mat(T, 'stone', '#9a948a'), roof: mat(T, o.roofTex ?? 'tile', o.roofColor ?? '#9a4030', { bump: 2 }),
    glass: winMat(T), door: mat(T, 'planks', o.doorColor ?? '#2f5d8a'), brick: mat(T, 'brick', '#9a4b36'), metal: mat(T, 'paint', '#d9dcdf', { rough: 0.4, metal: 0.4 }), brass: mat(T, 'paint', '#c9a24a', { rough: 0.3, metal: 0.9 }),
    planter: mat(T, 'planks', '#6a4a30'), bloomA: mat(T, 'paint', '#ff5a7a'), bloomB: mat(T, 'paint', '#ffd04a'), shutter: mat(T, 'louver', o.shutterColor ?? '#3f6b4a'), deck: mat(T, 'planks', '#a07a52'), conc: mat(T, 'concrete'),
    bulb: mat(T, 'paint', '#fff3c8', { emissive: '#ffcf7a', ei: 0 }) };
  const B = builder(T);
  B.box(M.found, w + 0.12, base + 1, d + 0.12, 0, -1, 0);                                    // foundation 1 m into the ground
  B.box(M.wall, w, fl * fh, d, 0, base, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) B.box(M.trim, 0.14, fl * fh, 0.14, sx * w / 2, base, sz * d / 2);          // corner boards
  for (let f = 1; f < fl; f++) B.box(M.trim, w + 0.06, 0.12, d + 0.06, 0, base + f * fh - 0.06, 0);                            // floor band
  B.box(M.trim, w + 0.08, 0.2, d + 0.08, 0, H - 0.2, 0);                                                                       // frieze
  // windows on all four faces (front gets the door)
  const subs = [];
  [[0, d / 2, w], [Math.PI, d / 2, w], [Math.PI / 2, w / 2, d], [-Math.PI / 2, w / 2, d]].forEach(([ry, off, len], fi) => { const n = Math.max(1, Math.floor(len / 2.4)), sub = builder(T);
    for (let f = 0; f < fl; f++) for (let i = 0; i < n; i++) { const x = -len / 2 + (i + 0.5) * len / n; if (fi === 0 && f === 0 && Math.abs(x - (o.doorX ?? 0)) < 1.3) continue;
      addWindow(T, sub, M, x, base + f * fh + 0.85, 0, 1.05, 1.3, r, { shutters: o.shutters !== false && fi < 2 ? M.shutter : null, box: f === 0 && fi === 0 }); }
    subs.push([sub, ry, off]); });
  // door + porch (front)
  const dx = o.doorX ?? 0, dz = d / 2;
  B.box(M.trim, 1.3, 2.3, 0.1, dx, base, dz + 0.03); B.box(M.door, 1.0, 2.12, 0.06, dx, base, dz + 0.06, { uvS: 1.2 });
  for (const py of [0.35, 1.25]) for (const px of [-0.22, 0.22]) B.box(M.door, 0.34, py > 1 ? 0.7 : 0.6, 0.03, dx + px, base + py, dz + 0.1, { uvS: 1.2 });       // raised panels
  B.add(M.brass, new T.SphereGeometry(0.04, 10, 8), { pos: [dx + 0.38, base + 1.02, dz + 0.13] });
  for (let s = 0; s < 2; s++) B.box(M.conc, 1.8 - s * 0.3, base - s * 0.25 + 0.6, 0.45, dx, -0.6, dz + 0.25 + (1 - s) * 0.4);                                     // steps, into the ground
  B.box(M.trim, 1.8, 0.08, 1.0, dx, base + 2.55, dz + 0.5, { rot: [0.25, 0, 0] });                                                                        // door canopy
  for (const s of [-1, 1]) B.box(M.trim, 0.06, 0.4, 0.06, dx + s * 0.85, base + 2.18, dz + 0.9);
  B.box(M.metal, 0.12, 0.2, 0.1, dx + 0.75, base + 1.85, dz + 0.1); B.add(M.bulb, new T.SphereGeometry(0.05, 10, 8), { pos: [dx + 0.75, base + 1.82, dz + 0.17] });       // porch light
  // roof
  const pitch = o.pitch ?? 0.62, ov = 0.4, rw = w / 2 + ov, rise = Math.tan(pitch) * (d / 2 + ov), rl = (d / 2 + ov) / Math.cos(pitch);
  if ((o.roof ?? 'gable') === 'gable') {
    for (const s of [-1, 1]) B.box(M.roof, w + 2 * 0.35, 0.14, rl, 0, H + rise / 2 - 0.07 + 0.1, s * (d / 2 + ov) / 2, { rot: [s * pitch, 0, 0] });
    const tri = new T.Shape([new T.Vector2(-d / 2, 0), new T.Vector2(d / 2, 0), new T.Vector2(0, Math.tan(pitch) * d / 2)]); const tg = new T.ShapeGeometry(tri);
    for (const s of [-1, 1]) B.add(M.wall, tg, { pos: [s * w / 2, H, 0], rot: [0, s * Math.PI / 2, 0] });
    B.add(M.trim, new T.CylinderGeometry(0.09, 0.09, w + 0.7, 10), { pos: [0, H + Math.tan(pitch) * d / 2 + 0.18, 0], rot: [0, 0, Math.PI / 2] });             // ridge cap
    for (const s of [-1, 1]) { B.box(M.trim, w + 0.7, 0.2, 0.05, 0, H - 0.25 + 0.02 - ov * Math.tan(pitch) + 0.1, s * (d / 2 + ov + 0.02));                  // fascia
      const gut = new T.CylinderGeometry(0.08, 0.08, w + 0.6, 10, 1, true, Math.PI, Math.PI); B.add(M.metal, gut, { pos: [0, H - 0.3 - ov * Math.tan(pitch) + 0.12, s * (d / 2 + ov + 0.08)], rot: [0, 0, Math.PI / 2] }); // U-shaped, open top
      B.add(M.metal, new T.CylinderGeometry(0.045, 0.045, H + 0.5, 8), { pos: [w / 2 + 0.25, (H - 0.6) / 2 - 0.25, s * (d / 2 + 0.15)] }); }                       // downspouts to the ground
  } else { const hip = new T.ConeGeometry(1, 1, 4, 1); hip.rotateY(Math.PI / 4); B.add(M.roof, hip, { pos: [0, H + rise * 0.55, 0], scl: [(w / 2 + ov) * 1.414, rise * 1.1, (d / 2 + ov) * 1.414] }); }
  if (o.chimney !== false) { const cx = w * 0.28, ch = H + rise + 0.9; B.box(M.brick, 0.7, ch - H + 1.2, 0.7, cx, H - 0.6, -d * 0.12, { uvS: 1.6 }); B.box(M.conc, 0.86, 0.1, 0.86, cx, ch + 0.6, -d * 0.12);
    for (const k of [-0.15, 0.15]) B.add(M.brick, new T.CylinderGeometry(0.08, 0.1, 0.3, 10), { pos: [cx + k, ch + 0.85, -d * 0.12] }); }
  if (o.porch) { B.box(M.deck, w * 0.8, 0.12, 2.2, 0, base - 0.12, d / 2 + 1.1); B.box(M.found, w * 0.8, base + 0.9, 2.2, 0, -1, d / 2 + 1.1);
    for (const s of [-1, 1]) { B.box(M.trim, 0.14, 2.4, 0.14, s * w * 0.38, base, d / 2 + 2.1); } B.box(M.roof, w * 0.85, 0.1, 2.6, 0, base + 2.5, d / 2 + 1.2, { rot: [0.18, 0, 0] });
    B.box(M.trim, w * 0.8, 0.06, 0.06, 0, base + 0.9, d / 2 + 2.15); for (let i = 0; i < 18; i++) { const x = -w * 0.38 + (i / 17) * w * 0.76; if (Math.abs(x - dx) < 0.8) continue; B.box(M.trim, 0.04, 0.85, 0.04, x, base, d / 2 + 2.15); } }
  // flatten window sub-builders into B (rotated onto their faces)
  const g = B.build(); const wg = new T.Group(); for (const [sub, ry, off] of subs) { const sg = sub.build(); sg.rotation.y = ry; sg.position.set(Math.sin(ry) * (off + 0.002), 0, Math.cos(ry) * (off + 0.002)); wg.add(sg); }
  const root = new T.Group(); root.add(g, flattenGroup(T, wg));
  return { g: root, mats: M, H, setNight: (k) => { M.glass.uniforms.lit.value = k; M.bulb.emissiveIntensity = 3 * k; } };
}
// merge every child mesh of a group by material into one mesh per material (world-baked)
function flattenGroup(T, grp) { grp.updateMatrixWorld(true); const by = new Map(); grp.traverse((m) => { if (!m.isMesh) return; const gg = m.geometry.clone().applyMatrix4(m.matrixWorld); if (!by.has(m.material)) by.set(m.material, []); by.get(m.material).push(gg); });
  const out = new T.Group(); for (const [m, gs] of by) { const mm = new T.Mesh(mergeGeometries(gs), m); mm.castShadow = !m.userData.noShadow; mm.receiveShadow = true; out.add(mm); } return out; }
// ---------- apartment block with storefront ----------
const SIGN = {};
function signTex(T, text, bg, fg) { const key = text + bg; if (SIGN[key]) return SIGN[key]; const c = document.createElement('canvas'); c.width = 512; c.height = 128; const x = c.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, 512, 128); x.strokeStyle = fg; x.lineWidth = 6; x.strokeRect(10, 10, 492, 108); x.fillStyle = fg; x.font = '900 78px Montserrat, Arial Black, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 256, 68);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return (SIGN[key] = t); }
function awningTex(T, a, b) { return tex(T, 'awn' + a + b, 128, 64, (x, w, h) => { for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? b : a; x.fillRect(i * w / 8, 0, w / 8, h); } x.fillStyle = 'rgba(0,0,0,0.15)'; x.fillRect(0, h - 6, w, 6); }); }
export function makeApartment(T, o = {}) {
  const w = o.w ?? 14, d = o.d ?? 10, fl = o.floors ?? 6, fh = o.fh ?? 3.1, gh = o.shop ? 4.2 : fh, H = gh + (fl - 1) * fh, r = R((o.seed ?? 1) * 613 + 7);
  const M = { wall: mat(T, o.wall ?? 'brick', o.color ?? '#a65a42'), trim: mat(T, 'paint', o.trim ?? '#efe9de', { rough: 0.6 }), sill: mat(T, 'concrete'), glass: winMat(T), shopGlass: winMat(T, { shop: true, depth: 2.5 }), conc: mat(T, 'concrete'),
    metal: mat(T, 'paint', '#2b2e33', { rough: 0.45, metal: 0.6 }), ac: mat(T, 'grille'), planter: mat(T, 'planks', '#6a4a30'), bloomA: mat(T, 'paint', '#ff5a7a'), bloomB: mat(T, 'paint', '#6fbf4a'), wood: mat(T, 'planks', '#7a5a3a'),
    bulb: mat(T, 'paint', '#fff3c8', { emissive: '#ffcf7a', ei: 0 }) };
  const B = builder(T);
  B.box(M.conc, w + 0.2, 1.2, d + 0.2, 0, -1, 0); B.box(M.wall, w, H, d, 0, 0.2, 0);
  for (let f = 1; f < fl; f++) B.box(M.trim, w + 0.16, 0.16, d + 0.16, 0, 0.2 + gh + (f - 1) * fh - 0.08, 0);                       // floor ledges
  B.box(M.trim, w + 0.5, 0.35, d + 0.5, 0, 0.2 + H, 0); B.box(M.wall, w + 0.2, 0.7, 0.25, 0, 0.55 + H, d / 2 - 0.02); B.box(M.wall, w + 0.2, 0.7, 0.25, 0, 0.55 + H, -d / 2 + 0.02);  // cornice + parapet
  B.box(M.wall, 0.25, 0.7, d, w / 2 - 0.02, 0.55 + H, 0); B.box(M.wall, 0.25, 0.7, d, -w / 2 + 0.02, 0.55 + H, 0);
  // rooftop: water tank on legs, vents, bulkhead, antenna
  const top = 0.55 + H; const tx = -w * 0.25; B.add(M.wood, new T.CylinderGeometry(1.1, 1.1, 2.2, 18), { pos: [tx, top + 1.9, -d * 0.15] }); B.add(M.metal, new T.ConeGeometry(1.2, 0.7, 18), { pos: [tx, top + 3.35, -d * 0.15] });
  for (const a of [0.7, 2.3, 3.9, 5.5]) B.box(M.metal, 0.1, 0.9, 0.1, tx + Math.cos(a) * 0.8, top - 0.1, -d * 0.15 + Math.sin(a) * 0.8);
  B.box(M.wall, 2.4, 2.4, 2.2, w * 0.25, top - 0.3, d * 0.1); for (let k = 0; k < 4; k++) B.box(M.metal, 0.4, 0.5, 0.4, -w * 0.4 + k * 1.3, top - 0.3, d * 0.3);
  B.add(M.metal, new T.CylinderGeometry(0.03, 0.03, 3, 6), { pos: [w * 0.3, top + 3.4, d * 0.15] });
  const subsA = [];
  const faces = [[0, d / 2, w], [Math.PI, d / 2, w], [Math.PI / 2, w / 2, d], [-Math.PI / 2, w / 2, d]];
  faces.forEach(([ry, off, len], fi) => { const n = Math.max(1, Math.floor(len / 2.6)); const sub = builder(T);
    for (let f = 0; f < fl; f++) { const y0 = f === 0 ? 0.2 : 0.2 + gh + (f - 1) * fh;
      if (f === 0 && o.shop && fi === 0) { // storefront: pilasters, display glass, door, awning, sign, lamps
        sub.box(M.trim, len + 0.1, 0.5, 0.25, 0, y0 + gh - 0.6, 0.12); sub.box(M.conc, len + 0.1, 0.45, 0.2, 0, y0, 0.1);
        const nb = Math.max(2, Math.floor(len / 4)); for (let i = 0; i <= nb; i++) sub.box(M.trim, 0.4, gh - 0.6, 0.22, -len / 2 + (i / nb) * len, y0, 0.11);
        for (let i = 0; i < nb; i++) { const x = -len / 2 + (i + 0.5) * len / nb, ww = len / nb - 0.5; if (i === Math.floor(nb / 2)) { sub.box(M.metal, 1.2, 2.4, 0.08, x, y0 + 0.02, 0.05); sub.add(M.shopGlass, glass(T, 1.0, 2.1, r()), { pos: [x, y0 + 1.2, 0.1], keepUV: true }); continue; }
          sub.add(M.shopGlass, glass(T, ww, gh - 1.55, r()), { pos: [x, y0 + 0.45 + (gh - 1.55) / 2, 0.02], keepUV: true }); sub.box(M.metal, ww, 0.05, 0.08, x, y0 + 0.45 + (gh - 1.55) * 0.75, 0.05); }
        const sm = new T.MeshStandardMaterial({ map: signTex(T, o.shop, o.signBg ?? '#1f3a5a', o.signFg ?? '#ffe7a8'), roughness: 0.5, emissive: '#ffffff', emissiveMap: signTex(T, o.shop, o.signBg ?? '#1f3a5a', o.signFg ?? '#ffe7a8'), emissiveIntensity: 0.05 }); M.sign = sm;
        sub.add(sm, new T.PlaneGeometry(Math.min(6, len * 0.5), 1.0), { pos: [0, y0 + gh - 0.35, 0.26], keepUV: true });
        const aw = new T.MeshStandardMaterial({ map: awningTex(T, o.awnA ?? '#c8323c', o.awnB ?? '#f4efe6'), side: T.DoubleSide, roughness: 0.8 }); const ag = new T.CylinderGeometry(1, 1, len * 0.92, 16, 1, true, 0, Math.PI / 2);
        sub.add(aw, ag, { pos: [0, y0 + gh - 1.45, 0.1], rot: [0, 0, Math.PI / 2], scl: [0.9, 1, 1.2], keepUV: true });
        continue; }
      for (let i = 0; i < n; i++) { const x = -len / 2 + (i + 0.5) * len / n; addWindow(T, sub, M, x, y0 + 0.9, 0, 1.25, 1.6, r, { lintel: M.sill, box: fi === 0 && r() < 0.2 });
        if (f > 0 && fi === 0 && (i + f) % 3 === 0) { sub.box(M.conc, 1.9, 0.15, 1.0, x, y0 - 0.05, 0.5); for (let k = 0; k <= 10; k++) sub.box(M.metal, 0.025, 0.95, 0.025, x - 0.92 + k * 0.184, y0 + 0.1, 0.98); sub.box(M.metal, 1.9, 0.05, 0.05, x, y0 + 1.05, 0.98);
          for (const s of [-1, 1]) sub.box(M.metal, 0.05, 1.0, 1.0, x + s * 0.93, y0 + 0.1, 0.5, { scl: [1, 0.95, 0.98] }); if (r() < 0.6) sub.add(M.bloomB, new T.SphereGeometry(0.22, 8, 6), { pos: [x + 0.6, y0 + 0.35, 0.7] }); }
        else if (r() < 0.18) sub.add(M.ac, new T.BoxGeometry(0.75, 0.5, 0.45), { pos: [x + 0.95, y0 + 0.4, 0.23], uvS: 0.6 }); } }
    subsA.push([sub, ry, off]); });
  const root = new T.Group(); root.add(B.build()); const wg = new T.Group(); for (const [sub, ry, off] of subsA) { const sg = sub.build(); sg.rotation.y = ry; sg.position.set(Math.sin(ry) * (off + 0.002), 0, Math.cos(ry) * (off + 0.002)); wg.add(sg); } root.add(flattenGroup(T, wg));
  return { g: root, mats: M, H: top, setNight: (k) => { M.glass.uniforms.lit.value = k; M.shopGlass.uniforms.lit.value = Math.min(1, k * 1.5); if (M.sign) M.sign.emissiveIntensity = 0.05 + 1.2 * k; } };
}
// ---------- street: road, markings, crosswalk, curbs, sidewalks, lamps, hydrants, benches, bins, manholes ----------
export function makeStreet(T, o = {}) {
  const len = o.len ?? 80, w = o.w ?? 8, sw = o.sidewalk ?? 3.2, r = R((o.seed ?? 3) * 71 + 1);
  const M = { road: mat(T, 'asphalt'), walk: mat(T, 'pavers'), curb: mat(T, 'concrete'), line: mat(T, 'paint', '#f2f0e8', { rough: 0.7 }), yel: mat(T, 'paint', '#f2c230', { rough: 0.7 }), iron: mat(T, 'paint', '#2a2b2e', { rough: 0.5, metal: 0.7 }),
    pole: mat(T, 'paint', '#2d3a34', { rough: 0.4, metal: 0.5 }), red: mat(T, 'paint', '#c8262e', { rough: 0.45 }), wood: mat(T, 'planks', '#8a6040'), bin: mat(T, 'paint', '#2f5a3a', { rough: 0.5 }), lamp: mat(T, 'paint', '#fff6dc', { emissive: '#ffd89a', ei: 0 }), soil: mat(T, 'paint', '#3a2a1c', { rough: 1 }) };
  M.road.userData.s = 6; const B = builder(T); const clr = o.clear ?? [], ok = (x, z) => !clr.some(([cx2, cz2, cr]) => Math.hypot(x - cx2, z - cz2) < cr); // clear: [[x, z, r]] local zones left free of furniture (destructible props go there)
  B.box(M.road, len, 1, w, 0, -1, 0, { uvS: 6 });
  for (let x = -len / 2 + 1; x < len / 2 - 3; x += 6) if (Math.abs(x - (o.cross ?? 6)) > 4) B.box(M.yel, 3, 0.012, 0.14, x + 1.5, 0, 0);                    // centre dashes
  for (const s of [-1, 1]) B.box(M.line, len, 0.012, 0.12, 0, 0, s * (w / 2 - 0.35));                                                                     // edge lines
  const cx = o.cross ?? 6; for (let k = -w / 2 + 0.6; k < w / 2 - 0.4; k += 0.9) B.box(M.line, 2.8, 0.014, 0.5, cx, 0, k + 0.25);                           // zebra
  for (const s of [-1, 1]) { B.box(M.curb, len, 0.15 + 0.6, 0.22, 0, -0.6, s * (w / 2 + 0.11)); B.box(M.walk, len, 0.15 + 0.8, sw, 0, -0.8, s * (w / 2 + 0.22 + sw / 2), { uvS: 2.4 }); }
  for (let x = -len / 2 + 8; x < len / 2; x += 23) if (ok(x, w * 0.18)) B.add(M.iron, new T.CylinderGeometry(0.33, 0.33, 0.03, 24), { pos: [x, 0.006, w * 0.18] });              // manholes
  for (let x = -len / 2 + 5; x < len / 2; x += 17) for (const s of [-1, 1]) if (ok(x, s * (w / 2 - 0.2))) B.box(M.iron, 0.9, 0.02, 0.35, x, 0, s * (w / 2 - 0.2));                      // drains
  // lamps (both sides, staggered): base, tapered pole, curved arm, lantern with glowing glass
  const lamps = [];
  for (let x = -len / 2 + 4, i = 0; x < len / 2; x += 14, i++) { const s = i % 2 ? 1 : -1, z = s * (w / 2 + 0.6), y0 = 0.15; if (!ok(x, z)) continue;
    B.add(M.pole, new T.CylinderGeometry(0.16, 0.2, 0.5, 12), { pos: [x, y0 + 0.25 - 0.1, z] }); B.add(M.pole, new T.CylinderGeometry(0.06, 0.09, 5.2, 10), { pos: [x, y0 + 2.6, z] });
    const arm = new T.TorusGeometry(0.6, 0.04, 6, 14, Math.PI / 2); B.add(M.pole, arm, { pos: [x, y0 + 5.2, z - s * 0.6], rot: [0, Math.PI / 2 * (s > 0 ? 1 : -1), 0] });
    B.add(M.pole, new T.CylinderGeometry(0.12, 0.3, 0.3, 10), { pos: [x, y0 + 5.65, z - s * 1.2] }); B.add(M.lamp, new T.CylinderGeometry(0.2, 0.14, 0.25, 10), { pos: [x, y0 + 5.38, z - s * 1.2] }); lamps.push([x, y0 + 5.3, z - s * 1.2]); }
  // street furniture on the sidewalks (all standing on y = 0.15)
  for (let x = -len / 2 + 10, i = 0; x < len / 2 - 4; x += 9 + r() * 6, i++) { const s = i % 2 ? 1 : -1, z = s * (w / 2 + 0.9), y0 = 0.15, kind = i % 4; if (!ok(x, s * (w / 2 + sw / 2))) continue;
    if (kind === 0) { B.add(M.red, new T.CylinderGeometry(0.13, 0.15, 0.6, 14), { pos: [x, y0 + 0.3, z] }); B.add(M.red, new T.SphereGeometry(0.14, 12, 8, 0, 6.28, 0, 1.6), { pos: [x, y0 + 0.6, z] }); B.add(M.red, new T.CylinderGeometry(0.17, 0.17, 0.06, 14), { pos: [x, y0 + 0.08, z] });
      for (const a of [0, Math.PI]) B.add(M.red, new T.CylinderGeometry(0.05, 0.05, 0.14, 8), { pos: [x + Math.cos(a) * 0.15, y0 + 0.42, z + Math.sin(a) * 0.15], rot: [0, 0, Math.PI / 2] }); B.add(M.iron, new T.CylinderGeometry(0.03, 0.03, 0.06, 6), { pos: [x, y0 + 0.75, z] }); }
    else if (kind === 1) { const zz = s * (w / 2 + sw - 0.4); B.box(M.wood, 1.7, 0.06, 0.45, x, y0 + 0.45, zz); B.box(M.wood, 1.7, 0.4, 0.06, x, y0 + 0.55, zz + s * 0.22, { rot: [s * 0.15, 0, 0] }); for (const k of [-0.75, 0.75]) B.box(M.iron, 0.06, 0.48, 0.45, x + k, y0, zz); }
    else if (kind === 2) { B.add(M.bin, new T.CylinderGeometry(0.28, 0.24, 0.9, 16), { pos: [x, y0 + 0.45, z] }); B.add(M.bin, new T.CylinderGeometry(0.31, 0.31, 0.08, 16), { pos: [x, y0 + 0.93, z] }); }
    else { const zz = s * (w / 2 + sw * 0.55); B.box(M.iron, 1.3, 0.04, 1.3, x, y0, zz); B.box(M.soil, 1.2, 0.03, 1.2, x, y0 - 0.005, zz); (o.treeSpots ??= []).push([x, zz]); } }
  // bollards at the crosswalk
  for (const s of [-1, 1]) for (const k of [-1.8, 1.8]) if (ok(cx + k, s * (w / 2 + 0.45))) B.add(M.iron, new T.CylinderGeometry(0.07, 0.08, 0.9, 10), { pos: [cx + k, 0.6, s * (w / 2 + 0.45)] });
  const g = B.build();
  const lights = Array.from({ length: o.lights ?? 0 }, () => { const l = new T.PointLight('#ffc77a', 0, 16, 1.6); g.add(l); return l; });
  // night: glowing lamp heads + real light pools from the `lights` lamps nearest to `focus`
  return { g, mats: M, lamps, treeSpots: o.treeSpots ?? [], top: 0.15, setNight: (k, focus) => { M.lamp.emissiveIntensity = 9 * k;
    const near = focus ? [...lamps].sort((a, b) => Math.hypot(a[0] - focus.x, a[2] - focus.z) - Math.hypot(b[0] - focus.x, b[2] - focus.z)) : lamps;
    lights.forEach((l, i) => { const q = near[i]; if (!q) return; l.position.set(q[0], q[1] - 0.15, q[2]); l.intensity = 22 * k; }); } };
}
export const allWindows = () => WIN.mats;
