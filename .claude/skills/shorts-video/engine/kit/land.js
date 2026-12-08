// L11 landscape kit. Everything placed by this kit samples the ground height at its base and is sunk a few cm,
// so nothing floats (trees bury their root flare, rocks sit ~30% under, fence posts go 0.25 m in, grass roots below).
//   const L = makeLand(THREE, { height: valley({ flat: 30 }), path: [[x,z],...], lakes: [{x, z, r}] });
//   G.add(L.terrain); L.h(x, z) -> ground height
//   G.add(grass(THREE, L, { n: 60000, area: [x0, x1, z0, z1] }).mesh)     // per frame: L.tick(t, pushers[[x, z, r], ...])
//   G.add(flowers(THREE, L, {...}), rocks(THREE, L, {...}), forest(THREE, L, [[x, z, kind, scale], ...]), lake(THREE, L, sky, lakeDef), fence(THREE, L, pts))
import { NOISE_GLSL } from './sky.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vn = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
export const fbm = (x, y, o = 5) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * vn(x * f, y * f); f *= 2.03; a *= 0.5; } return s; };
export const ridged = (x, y, o = 6) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * (1 - Math.abs(vn(x * f, y * f) * 2 - 1)) ** 2; f *= 2.1; a *= 0.5; } return s; };
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const R = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647;
// distance from point to polyline
export function distPath(x, z, pts) { let best = 1e9; for (let i = 1; i < pts.length; i++) { const [ax, az] = pts[i - 1], [bx, bz] = pts[i]; const dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1;
  const k = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)); best = Math.min(best, Math.hypot(x - ax - dx * k, z - az - dz * k)); } return best; }
// height presets: valley = flat play area in the middle, rolling hills, then ridged mountains toward the horizon
export function valley({ flat = 30, hills = 3, mount = 90, cx = 0, cz = 0, seed = 0 } = {}) {
  return (x, z) => { const d = Math.hypot(x - cx, z - cz), m = sm(flat * 1.6, flat * 6, d), hl = sm(flat * 0.6, flat * 1.8, d);
    return fbm(x * 0.035 + seed, z * 0.035) * hills * (0.25 + hl) + ridged(x * 0.006 + 3 + seed, z * 0.006 - 1) * mount * m * m + fbm(x * 0.4, z * 0.4, 2) * 0.08 - hills * 0.5; };
}
// craters: every burn zone [x, z, r, t0] also digs a bowl of radius CRATER * r (laser.js draws the bowl); surfaces drawn over the ground
// (terrain, roads, sidewalks: craterCut(T, material, L.U)) open a hole there once the blast has happened, grass inside is gone.
export const CRATER = 0.5;
const CUT_GLSL = `uniform vec4 uBurn[8]; uniform vec4 uSpare[8]; uniform float uTime; bool inCrater(vec2 p){ for (int i = 0; i < 8; i++){ vec4 B = uBurn[i]; if (B.z > 0. && uTime >= B.w && length(p - B.xy) < B.z * ${CRATER.toFixed(2)} * 0.985 && !(uSpare[i].z > 0. && length(p - uSpare[i].xy) < uSpare[i].z)) return true; } return false; }`;  // uSpare: a pillar of ground that survives (the shooter's footing)
export function craterCut(T, mat, U) { const prev = mat.onBeforeCompile; mat.onBeforeCompile = (sh, r) => { prev?.call(mat, sh, r); sh.uniforms.uBurn = U.burn; sh.uniforms.uSpare = U.spare; sh.uniforms.uTime = U.time;
    if (!sh.vertexShader.includes('varying vec3 vCutW')) sh.vertexShader = 'varying vec3 vCutW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vCutW = (modelMatrix * vec4(transformed, 1.)).xyz;');
    sh.fragmentShader = 'varying vec3 vCutW;\n' + CUT_GLSL + '\n' + sh.fragmentShader.replace('void main() {', 'void main() {\n if (inCrater(vCutW.xz)) discard;'); };
  const k = mat.customProgramCacheKey?.() ?? ''; mat.customProgramCacheKey = () => k + 'cut'; return mat; }
export function makeLand(T, o = {}) {
  const size = o.size ?? 1400, seg = o.seg ?? 360, base = o.height ?? valley(), path = o.path ?? null, pathW = o.pathW ?? 1.3, lakes = o.lakes ?? [], flats = o.flats ?? [];
  // carve: path slightly sunk + smoothed, lakes as bowls, flat pads (building plots / streets) levelled
  const h = (x, z) => { let y = base(x, z);
    for (const f of flats) { const k = 1 - sm(f.r, f.r + (f.blend ?? 6), Math.hypot(x - f.x, z - f.z)); y = y + ((f.y ?? 0) - y) * k; }
    for (const l of lakes) { const d = Math.hypot((x - l.x) / (l.rx ?? l.r), (z - l.z) / (l.rz ?? l.r)); if (d < 1.6) y = Math.min(y, l.y - (l.depth ?? 2.2) * (1 - sm(0.2, 1.15, d)) + 0.35 * sm(0.9, 1.6, d)); }
    if (path) { const d = distPath(x, z, path); y -= 0.06 * (1 - sm(pathW * 0.5, pathW, d)); }
    return y; };
  // terrain: finer grid in the middle (vertices pulled toward the centre) so close-ups stay smooth and far land stays cheap
  const geo = new T.PlaneGeometry(1, 1, seg, seg); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position;
  const warp = (u) => Math.sign(u) * Math.abs(u) ** 2.2 * size / 2; const pathA = new Float32Array(p.count), wetA = new Float32Array(p.count);
  for (let i = 0; i < p.count; i++) { const x = warp(p.getX(i) * 2) + (o.cx ?? 0), z = warp(p.getZ(i) * 2) + (o.cz ?? 0); p.setXYZ(i, x, h(x, z), z);
    if (path) pathA[i] = 1 - sm(pathW * 0.45, pathW, distPath(x, z, path)); for (const l of lakes) wetA[i] = Math.max(wetA[i], 1 - sm(1.0, 1.35, Math.hypot((x - l.x) / (l.rx ?? l.r), (z - l.z) / (l.rz ?? l.r)))); }
  geo.setAttribute('aPath', new T.BufferAttribute(pathA, 1)); geo.setAttribute('aWet', new T.BufferAttribute(wetA, 1)); geo.computeVertexNormals();
  const mat = new T.MeshStandardMaterial({ color: '#ffffff', roughness: 0.95, metalness: 0, envMapIntensity: 0.35 }); // less blue sky bounce on dirt
  const snow = o.snow ?? 70;
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.snowY = { value: snow }; sh.uniforms.uBurn = U.burn; sh.uniforms.uSpare = U.spare; sh.uniforms.uTime = U.time;
    sh.vertexShader = 'attribute float aPath, aWet; varying float vPath, vWet, vUp; varying vec3 vW;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vPath = aPath; vWet = aWet; vUp = normal.y; vW = (modelMatrix * vec4(position, 1.)).xyz;');
    sh.fragmentShader = 'uniform float snowY; varying float vPath, vWet, vUp; varying vec3 vW;\n' + NOISE_GLSL + `
      vec3 bumpN(vec3 sp, vec3 sn, float hgt){ vec3 sx = dFdx(sp), sy = dFdy(sp), r1 = cross(sy, sn), r2 = cross(sn, sx); float det = dot(sx, r1);
        vec2 dh = vec2(dFdx(hgt), dFdy(hgt)); vec3 g = sign(det) * (dh.x * r1 + dh.y * r2); return normalize(abs(det) * sn - g); }
      float terrainH; vec3 terrainCol(){ vec2 q = vW.xz; float n1 = fbm(q * 0.045), n2 = vn(q * 0.6), n3 = vn(q * 5.5), n4 = vn(q * 23.);
        float slope = 1. - vUp; float far = smoothstep(25., 140., distance(cameraPosition, vW)); n4 = mix(n4, 0.5, far); n3 = mix(n3, 0.5, far * 0.7);
        vec3 g = mix(vec3(0.20, 0.34, 0.09), vec3(0.42, 0.56, 0.17), smoothstep(0.3, 0.7, n1));          // lush grass, two tones
        g = mix(g, vec3(0.56, 0.52, 0.25), smoothstep(0.62, 0.78, fbm(q * 0.02 + 7.)) * 0.7);              // dry patches
        g *= 0.82 + 0.3 * n3; g = mix(g, g * vec3(1.1, 1.08, 0.8), smoothstep(0.7, 0.95, n2) * 0.5);
        vec3 dirt = mix(vec3(0.42, 0.29, 0.15), vec3(0.58, 0.43, 0.26), n3) * (0.85 + 0.25 * n4);
        float peb = smoothstep(0.78, 0.86, n4); dirt = mix(dirt, vec3(0.62, 0.58, 0.52), peb * 0.7);           // pebbles on the path
        float pth = smoothstep(0.15, 0.6, vPath + (n2 - 0.5) * 0.35);
        vec3 rock = mix(vec3(0.33, 0.31, 0.29), vec3(0.55, 0.52, 0.48), n3) * (0.8 + 0.3 * mix(sin(vW.y * 3.1 + n2 * 4.), 0., far)); // strata (faded with distance: no moire)
        float rk = smoothstep(0.32, 0.5, slope + (n2 - 0.5) * 0.18);
        vec3 c = mix(g, dirt, pth); c = mix(c, rock, rk);
        c = mix(c, mix(vec3(0.6, 0.53, 0.38), vec3(0.32, 0.28, 0.2), smoothstep(0.5, 1., vWet)), smoothstep(0.05, 0.4, vWet));       // shore sand -> wet mud
        float sn = smoothstep(snowY, snowY + 14., vW.y + n1 * 18.) * (1. - smoothstep(0.45, 0.7, slope)); c = mix(c, vec3(0.93, 0.95, 0.98), sn);
        terrainH = n3 * 0.5 + n4 * 0.25 * (1. - pth * 0.5) + peb * pth * 0.4 + rk * vn(q * 2.) * 0.8;
        return c; }
      ` + sh.fragmentShader;
    sh.fragmentShader = CUT_GLSL + '\n' + sh.fragmentShader.replace('void main() {', 'void main() {\n if (inCrater(vW.xz)) discard;').replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = terrainCol();')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = bumpN(-vViewPosition, normal, terrainH * 0.06);');
  };
  const terrain = new T.Mesh(geo, mat); terrain.receiveShadow = true;
  const U = { time: { value: 0 }, push: { value: Array.from({ length: 6 }, () => new T.Vector4(0, 0, -1, 0)) }, burn: { value: Array.from({ length: 8 }, () => new T.Vector4(0, 0, -1, 0)) }, spare: { value: Array.from({ length: 8 }, () => new T.Vector4(0, 0, -1, 0)) } };
  const L = { terrain, h, path, lakes, U, normal: (x, z) => { const e = 0.3; return new T.Vector3(h(x - e, z) - h(x + e, z), 2 * e, h(x, z - e) - h(x, z + e)).normalize(); },
    burn(list) { U.burn.value.forEach((v, i) => { const q = list[i]; if (q) v.set(q[0], q[1], q[2], q[3]); else v.set(0, 0, -1, 0); U.spare.value[i].set(q?.[4] ?? 0, q?.[5] ?? 0, q?.[6] ?? -1, 0); }); }, // blast zones [[x, z, r, t0]]: grass flattens + chars, leaves char, as the shock front arrives
    tick(t, pushers = []) { U.time.value = t; U.push.value.forEach((v, i) => { const q = pushers[i]; if (q) v.set(q[0], q[1], q[2] ?? 0.6, q[3] ?? 1); else v.set(0, 0, -1, 0); }); } };
  return L;
}
// wind + push-away vertex code shared by grass, flowers and leaves (k = bend strength, uses position.y as height)
const windVS = (k, pushK = 1, flat = 1) => `#include <begin_vertex>
  #ifdef USE_INSTANCING
    vec3 ip = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xyz;
  #else
    vec3 ip = (modelMatrix * vec4(0., 0., 0., 1.)).xyz;
  #endif
  float hk = max(position.y, 0.);
  vec2 wd = normalize(vec2(1., 0.35));
  float gust = sin(dot(ip.xz, wd) * 0.22 - uTime * 1.9) * 0.5 + 0.5; gust = gust * gust;
  float flick = sin(uTime * 5.3 + ip.x * 1.7 + ip.z * 2.3) * 0.25;
  vec2 bend = wd * (0.25 + 0.9 * gust + flick) * ${k.toFixed(3)} * hk * hk;
  for (int i = 0; i < 6; i++) { vec4 P = uPush[i]; if (P.z > 0.) { vec2 dd = ip.xz - P.xy; float dl = length(dd); float f = (1. - smoothstep(P.z * 0.4, P.z, dl)) * P.w; bend += normalize(dd + 1e-4) * f * ${pushK.toFixed(2)} * hk * 1.4; } }
  float bl = length(bend); if (bl > hk * 0.9) bend *= hk * 0.9 / bl;
  mat3 IM = mat3(modelMatrix);
  #ifdef USE_INSTANCING
    IM = mat3(modelMatrix * instanceMatrix);
  #endif
  float hw = max((IM * vec3(0., hk, 0.)).y, 0.05);
  transformed += inverse(IM) * vec3(bend.x, -dot(bend, bend) * 0.5 / hw, bend.y);
  float bk = 0.; for (int i = 0; i < 8; i++) { vec4 B = uBurn[i]; if (B.z > 0.) { float dl = length(ip.xz - B.xy); float arr = B.w + dl / (B.z * 3.);
    bk = max(bk, (1. - smoothstep(B.z * 0.75, B.z * 1.05, dl)) * smoothstep(arr, arr + 0.2, uTime)); if (uTime >= B.w && dl < B.z * ${CRATER.toFixed(2)} * 1.05) transformed *= 0.; } }
  vBurn = bk; transformed *= 1. - 0.9 * bk * ${flat.toFixed(1)};  // burnt grass: short black stubble`;
const addWind = (mat, U, k, pushK, flat = pushK > 0 ? 1 : 0) => { const prev = mat.onBeforeCompile; mat.onBeforeCompile = (sh, r) => { prev?.call(mat, sh, r); sh.uniforms.uTime = U.time; sh.uniforms.uPush = U.push; sh.uniforms.uBurn = U.burn;
  sh.vertexShader = 'uniform float uTime; uniform vec4 uPush[6]; uniform vec4 uBurn[8]; varying float vBurn;\n' + sh.vertexShader.replace('#include <begin_vertex>', windVS(k, pushK, flat));
  sh.fragmentShader = 'varying float vBurn;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.03, 0.026, 0.022), vBurn);'); };
  mat.customProgramCacheKey = () => 'wind' + k + pushK + flat; return mat; };
// ---------- grass: individual curved blades ----------
function bladeGeo(T) { const g = new T.PlaneGeometry(0.034, 1, 1, 5); g.translate(0, 0.5, 0); const p = g.attributes.position, c = [];
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * (1 - y) ** 0.9); p.setZ(i, y * y * 0.18); const k = y; c.push(0.35 + 0.65 * k, 0.4 + 0.6 * k, 0.3 + 0.7 * k); }
  g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, n.getX(i) * 0.3, 1, n.getZ(i) * 0.3); g.normalizeNormals?.(); return g; }
export function grass(T, L, { n = 50000, area = [-20, 20, -20, 20], seed = 7, hMin = 0.22, hMax = 0.55, keep = (x, z) => true, density = () => 1, tint = ['#4c7a22', '#7aa83a', '#93b04a'] } = {}) {
  const r = R(seed * 9301 + 1), mesh = new T.InstancedMesh(bladeGeo(T), addWind(new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide }), L.U, 0.55, 1), n);
  const M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), S = new T.Vector3(), P = new T.Vector3(), C = new T.Color(), tc = tint.map((x) => new T.Color(x)); let k = 0;
  for (let i = 0; i < n * 3 && k < n; i++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); if (!keep(x, z) || r() > density(x, z)) continue;
    const y = L.h(x, z) - 0.03, hh = hMin + (hMax - hMin) * r() * (0.6 + 0.4 * fbm(x * 0.2, z * 0.2) * 1.4);
    M.compose(P.set(x, y, z), Q.setFromEuler(E.set((r() - 0.5) * 0.3, r() * Math.PI * 2, (r() - 0.5) * 0.3)), S.set(0.8 + r() * 0.6, hh, 1)); mesh.setMatrixAt(k, M);
    const f = fbm(x * 0.06, z * 0.06); C.copy(tc[0]).lerp(tc[1], f).lerp(tc[2], r() * 0.35); mesh.setColorAt(k, C); k++; }
  mesh.count = k; mesh.receiveShadow = true; mesh.frustumCulled = false; return { mesh, count: k };
}
// ---------- flowers: stem + 5 petals + centre, wind ----------
export function flowers(T, L, { n = 1500, area = [-20, 20, -20, 20], seed = 3, keep = () => true, colors = ['#ffffff', '#ffd84a', '#ff6fa0', '#b48cff', '#ff8a3a', '#6fb8ff'] } = {}) {
  const parts = []; const stem = new T.CylinderGeometry(0.006, 0.008, 0.3, 4); stem.translate(0, 0.15, 0); const sc = new Float32Array(stem.attributes.position.count * 3).fill(0); for (let i = 0; i < sc.length; i += 3) { sc[i] = 0.22; sc[i + 1] = 0.45; sc[i + 2] = 0.12; } stem.setAttribute('color', new T.BufferAttribute(sc, 3)); parts.push(stem);
  for (let k = 0; k < 5; k++) { const pg = new T.SphereGeometry(1, 8, 6).scale(0.028, 0.006, 0.014).translate(0.026, 0, 0).rotateY((k / 5) * Math.PI * 2).translate(0, 0.3, 0); pg.setAttribute('color', new T.BufferAttribute(new Float32Array(pg.attributes.position.count * 3).fill(1), 3)); parts.push(pg.index ? pg.toNonIndexed() : pg); }
  const ce = new T.SphereGeometry(0.014, 8, 6).translate(0, 0.305, 0); const cc = new Float32Array(ce.attributes.position.count * 3); for (let i = 0; i < cc.length; i += 3) { cc[i] = 1; cc[i + 1] = 0.75; cc[i + 2] = 0.1; } ce.setAttribute('color', new T.BufferAttribute(cc, 3)); parts.push(ce.toNonIndexed());
  const geo = mergeGeometries(parts.map((g) => { const q = g.index ? g.toNonIndexed() : g; q.deleteAttribute('uv'); return q; }));
  const mat = addWind(new T.MeshLambertMaterial({ vertexColors: true }), L.U, 0.9, 1); const mesh = new T.InstancedMesh(geo, mat, n);
  const r = R(seed * 7 + 5), M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), S = new T.Vector3(), P = new T.Vector3(), C = new T.Color(); let k = 0;
  // flowers grow in patches of one colour
  for (let i = 0; i < n * 6 && k < n; i++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); const patch = fbm(x * 0.15 + seed, z * 0.15); if (patch < 0.52 || !keep(x, z)) continue;
    const s = 0.7 + r() * 0.7; M.compose(P.set(x, L.h(x, z) - 0.02, z), Q.setFromEuler(E.set((r() - 0.5) * 0.25, r() * 6.28, (r() - 0.5) * 0.25)), S.set(s, s * (0.8 + r() * 0.5), s)); mesh.setMatrixAt(k, M);
    C.set(colors[Math.floor(fbm(x * 0.09, z * 0.09 + 4) * 2.2 * colors.length) % colors.length]); mesh.setColorAt(k, C); k++; }
  mesh.count = k; mesh.frustumCulled = false; mesh.castShadow = false; mesh.receiveShadow = true; return mesh;
}
// ---------- rocks: noisy displaced icosahedra, mossy tops, sunk ~30% ----------
export function rockGeo(T, seed = 1) { const g = new T.IcosahedronGeometry(1, 3); const p = g.attributes.position, c = [];
  for (let i = 0; i < p.count; i++) { const v = new T.Vector3().fromBufferAttribute(p, i); const n = fbm(v.x * 1.3 + seed, v.y * 1.3 + v.z * 0.7, 4), f = 0.72 + 0.55 * n + 0.06 * vn(v.x * 7 + seed, v.z * 7);
    v.multiplyScalar(f); v.y *= 0.62; if (v.y < -0.2) v.y = -0.2 + (v.y + 0.2) * 0.3; p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); const nn = g.attributes.normal;
  for (let i = 0; i < p.count; i++) { const moss = sm(0.55, 0.85, nn.getY(i)) * sm(0.4, 0.7, fbm(p.getX(i) * 2 + seed, p.getZ(i) * 2)); const sh = 0.5 + 0.25 * vn(p.getX(i) * 5, p.getZ(i) * 5 + seed);
    const lin = (v) => v * v; c.push(lin(sh * (1 - moss) + 0.26 * moss), lin(sh * 0.97 * (1 - moss) + 0.4 * moss), lin(sh * 0.92 * (1 - moss) + 0.12 * moss)); } // sRGB-ish -> linear
  g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); return g; }
export function rocks(T, L, { n = 120, area = [-30, 30, -30, 30], seed = 11, sMin = 0.15, sMax = 0.9, keep = () => true } = {}) {
  const G = new T.Group(), r = R(seed * 13 + 3), geos = [0, 1, 2].map((i) => rockGeo(T, seed + i * 3.1)); const mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, flatShading: false });
  const ims = geos.map((g) => { const m = new T.InstancedMesh(g, mat, n); m.castShadow = m.receiveShadow = true; m.count = 0; G.add(m); return m; });
  const M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), S = new T.Vector3(), P = new T.Vector3();
  for (let i = 0; i < n * 4; i++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); if (!keep(x, z)) continue; const m = ims[Math.floor(r() * 3)]; if (m.count >= n) continue;
    const s = sMin + (sMax - sMin) * r() ** 2.2; M.compose(P.set(x, L.h(x, z) - s * 0.08, z), Q.setFromEuler(E.set((r() - 0.5) * 0.3, r() * 6.28, (r() - 0.5) * 0.3)), S.set(s * (0.8 + r() * 0.5), s, s * (0.8 + r() * 0.5))); m.setMatrixAt(m.count++, M); }
  return G;
}
// ---------- trees: branching bark tubes + leaf cards with crown-spherical normals (soft, volumetric canopies) ----------
let LEAF = {}, BARK = {};
function leafTex(T, kind) { if (LEAF[kind]) return LEAF[kind]; const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const r = R(kind.length * 99 + 7);
  const pal = { oak: ['#2f5a1c', '#3f7224', '#558a2e', '#6c9e36'], birch: ['#5d8a2a', '#77a335', '#93b947', '#a9c95a'], pine: ['#1d3d22', '#28502c', '#346236', '#2a4a2a'], bush: ['#2e5a20', '#44792a', '#5b9032', '#3a6a26'] }[kind];
  for (let i = 0; i < (kind === 'pine' ? 900 : 340); i++) { const px = 128 + (r() - 0.5) * 230 * Math.sqrt(r()), py = 128 + (r() - 0.5) * 230 * Math.sqrt(r()); if (Math.hypot(px - 128, py - 128) > 118) continue;
    x.fillStyle = pal[Math.floor(r() * pal.length)]; x.save(); x.translate(px, py); x.rotate(r() * 6.28);
    if (kind === 'pine') { x.fillRect(-1, -9, 2.2, 18); } else { x.beginPath(); x.ellipse(0, 0, 4.5 + r() * 3, 9 + r() * 5, 0, 0, Math.PI * 2); x.fill(); x.fillStyle = 'rgba(255,255,255,0.12)'; x.fillRect(-0.5, -8, 1, 14); }
    x.restore(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return (LEAF[kind] = t); }
function barkTex(T, kind) { if (BARK[kind]) return BARK[kind]; const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d'); const r = R(kind.length * 31 + 1);
  if (kind === 'birch') { x.fillStyle = '#e9e5dc'; x.fillRect(0, 0, 128, 256); for (let i = 0; i < 60; i++) { x.fillStyle = r() > 0.3 ? '#2a2522' : '#8a8378'; x.fillRect(r() * 128, r() * 256, 6 + r() * 26, 2 + r() * 3); } }
  else { x.fillStyle = kind === 'pine' ? '#4a3426' : '#4b3a2c'; x.fillRect(0, 0, 128, 256); for (let i = 0; i < 70; i++) { const px = r() * 128; x.fillStyle = r() > 0.5 ? 'rgba(20,12,6,0.55)' : 'rgba(140,110,80,0.35)'; x.fillRect(px, 0, 1.5 + r() * 4, 256); }
    for (let i = 0; i < 40; i++) { x.fillStyle = 'rgba(15,10,6,0.5)'; x.fillRect(r() * 128, r() * 256, 10 + r() * 20, 2); } }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; return (BARK[kind] = t); }
function tube(T, pts, r0, r1, seg = 8) { const curve = new T.CatmullRomCurve3(pts); const n = Math.max(3, pts.length * 3); const g = new T.TubeGeometry(curve, n, 1, seg, false); const p = g.attributes.position, nr = g.attributes.normal;
  for (let i = 0; i <= n; i++) { const k = i / n, c = curve.getPointAt(k), rr = r0 + (r1 - r0) * k; for (let j = 0; j <= seg; j++) { const id = i * (seg + 1) + j; p.setXYZ(id, c.x + nr.getX(id) * rr, c.y + nr.getY(id) * rr, c.z + nr.getZ(id) * rr); } }
  const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * Math.max(1, Math.round(r0 * 14)), uv.getY(i) * curve.getLength() * 1.2); return g; }
export function treeGeo(T, kind = 'oak', seed = 1, H = kind === 'pine' ? 11 : kind === 'bush' ? 1.4 : 8) {
  const r = R(seed * 7919 + kind.length), bark = [], cards = [], V = (x, y, z) => new T.Vector3(x, y, z);
  const crownC = V(0, H * (kind === 'pine' ? 0.5 : kind === 'bush' ? 0.45 : 0.68), 0);
  const card = (c, s, out) => { const g = new T.PlaneGeometry(s, s); const q = new T.Quaternion().setFromEuler(new T.Euler(r() * 6.28, r() * 6.28, r() * 6.28)); g.applyQuaternion(q); g.translate(c.x, c.y, c.z);
    const n = g.attributes.normal; for (let i = 0; i < n.count; i++) { const v = V(g.attributes.position.getX(i), g.attributes.position.getY(i), g.attributes.position.getZ(i)).sub(out ?? crownC).normalize(); n.setXYZ(i, v.x, v.y + 0.25, v.z); } cards.push(g); };
  if (kind === 'pine') { bark.push(tube(T, [V(0, -0.4, 0), V(0, H * 0.5, 0), V((r() - 0.5) * 0.2, H, 0)], 0.28, 0.03, 8));
    const tiers = 9; for (let i = 0; i < tiers; i++) { const k = i / tiers, y = H * (0.18 + 0.8 * k), rad = (1 - k) * H * 0.3 + 0.4; const ax = V(0, y + 0.6, 0);
      for (let j = 0; j < 10 + (1 - k) * 8; j++) { const a = r() * 6.28, d = rad * (0.4 + 0.6 * r()); const c = V(Math.cos(a) * d, y - d * 0.35, Math.sin(a) * d); card(c, 1.2 + (1 - k) * 1.4, ax); } }
    card(V(0, H + 0.2, 0), 1.2, V(0, H - 1, 0)); }
  else { const trunkTop = V((r() - 0.5) * 0.6, H * (kind === 'bush' ? 0.15 : 0.45), (r() - 0.5) * 0.6), rr = kind === 'birch' ? 0.18 : kind === 'bush' ? 0.06 : 0.32;
    // root flare (buried) + trunk
    bark.push(tube(T, [V(0, -0.5, 0), V(0, 0.2, 0), V(trunkTop.x * 0.5, H * 0.25, trunkTop.z * 0.5), trunkTop], rr * 1.5, rr * 0.75, 10));
    for (let k = 0; k < 4; k++) { const a = (k / 4) * 6.28 + r(); bark.push(tube(T, [V(Math.cos(a) * 0.5, -0.3, Math.sin(a) * 0.5), V(Math.cos(a) * 0.18, 0.25, Math.sin(a) * 0.18), V(0, 0.6, 0)], rr * 0.35, rr * 0.5, 6)); }
    const branch = (from, dir, len, rad, depth) => { const pts = [from.clone()]; let p = from.clone(), d = dir.clone();
      for (let i = 0; i < 3; i++) { d.add(V((r() - 0.5) * 0.5, 0.18, (r() - 0.5) * 0.5)).normalize(); p = p.clone().addScaledVector(d, len / 3); pts.push(p); }
      bark.push(tube(T, pts, rad, rad * 0.55, 6));
      if (depth > 0) for (let i = 0; i < (kind === 'birch' ? 2 : 3); i++) { const nd = d.clone().add(V((r() - 0.5) * 1.6, r() * 0.7, (r() - 0.5) * 1.6)).normalize(); branch(p, nd, len * 0.62, rad * 0.55, depth - 1); }
      else for (let i = 0; i < (kind === 'bush' ? 5 : 7); i++) card(p.clone().add(V((r() - 0.5) * 1.6, (r() - 0.3) * 1.1, (r() - 0.5) * 1.6).multiplyScalar(kind === 'bush' ? 0.5 : 1)), (kind === 'bush' ? 0.9 : 1.9) + r() * 0.9); };
    const nb = kind === 'bush' ? 5 : 4 + Math.floor(r() * 2);
    for (let i = 0; i < nb; i++) { const a = (i / nb) * 6.28 + r() * 0.6; branch(trunkTop, V(Math.cos(a), kind === 'birch' ? 1.6 : 0.85, Math.sin(a)).normalize(), H * (kind === 'bush' ? 0.45 : 0.42), rr * 0.6, kind === 'bush' ? 0 : 2); }
    for (let i = 0; i < (kind === 'bush' ? 6 : 14); i++) { const a = r() * 6.28, d = r() * H * 0.22; card(crownC.clone().add(V(Math.cos(a) * d, (r() - 0.3) * H * 0.18, Math.sin(a) * d)), (kind === 'bush' ? 1.1 : 2.4) + r()); } }
  const clean = (gs) => mergeGeometries(gs.map((g) => { const q = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(q.attributes)) if (!['position', 'normal', 'uv'].includes(k)) q.deleteAttribute(k); return q; }));
  return { bark: clean(bark), leaves: clean(cards), H };
}
// items: [[x, z, kind ('oak'|'pine'|'birch'|'bush'), scale, rotY?], ...]. 3 variants per kind, instanced; bases buried 0.15 m.
export function forest(T, L, items, { variants = 3 } = {}) {
  const G = new T.Group(); const groups = {};
  for (const it of items) { const kind = it[2] ?? 'oak', v = Math.floor(hash(it[0], it[1]) * variants); (groups[kind + v] ??= { kind, v, list: [] }).list.push(it); }
  const M = new T.Matrix4(), Q = new T.Quaternion(), S = new T.Vector3(), P = new T.Vector3(), Y = new T.Vector3(0, 1, 0);
  for (const { kind, v, list } of Object.values(groups)) { const tg = treeGeo(T, kind, v + 1);
    const barkM = new T.MeshStandardMaterial({ map: barkTex(T, kind), roughness: 0.95 });
    const leafM = addWind(new T.MeshStandardMaterial({ map: leafTex(T, kind), alphaTest: 0.45, side: T.DoubleSide, roughness: 0.85 }), L.U, kind === 'pine' ? 0.004 : 0.006, 0);
    const b = new T.InstancedMesh(tg.bark, barkM, list.length), l = new T.InstancedMesh(tg.leaves, leafM, list.length);
    list.forEach(([x, z, , s = 1, ry], i) => { M.compose(P.set(x, L.h(x, z) - 0.15 * s, z), Q.setFromAxisAngle(Y, ry ?? hash(x, z + 3) * 6.28), S.setScalar(s * (0.85 + 0.3 * hash(z, x)))); b.setMatrixAt(i, M); l.setMatrixAt(i, M); });
    for (const m of [b, l]) { m.castShadow = true; m.receiveShadow = true; G.add(m); } l.customDepthMaterial = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map: leafTex(T, kind), alphaTest: 0.45 }); }
  return G;
}
// ---------- lake: fresnel sky reflection, layered ripples, sun glint, depth tint, shore foam ----------
export function lake(T, L, sky, l) {
  const geo = new T.CircleGeometry(1, 96); geo.rotateX(-Math.PI / 2); geo.scale(l.rx ?? l.r, 1, l.rz ?? l.r); geo.scale(1.45, 1, 1.45);
  const U = { time: L.U.time, zen: sky.U.zen, hor: sky.U.hor, sunDir: sky.U.sunDir, sunCol: sky.U.sunCol, ctr: { value: new T.Vector2(l.x, l.z) }, rad: { value: new T.Vector2(l.rx ?? l.r, l.rz ?? l.r) }, ...T.UniformsLib.fog };
  const m = new T.ShaderMaterial({ uniforms: U, fog: true, transparent: true, depthWrite: false,
    vertexShader: `varying vec3 vW; #include <fog_pars_vertex>
      void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition; #include <fog_vertex> }`.replace(/#include <(\w+)>/g, '\n#include <$1>\n'),
    fragmentShader: `uniform float time; uniform vec3 zen, hor, sunDir, sunCol; uniform vec2 ctr, rad; varying vec3 vW; ${NOISE_GLSL}
      #include <fog_pars_fragment>
      void main(){ vec2 q = vW.xz; float e = 0.05; vec2 w1 = vec2(time * 0.35, time * 0.21);
        float h0 = vn(q * 1.3 + w1) * 0.5 + vn(q * 3.1 - w1 * 1.6) * 0.3 + vn(q * 7.7 + w1 * 2.3) * 0.2;
        float hx = vn((q + vec2(e, 0.)) * 1.3 + w1) * 0.5 + vn((q + vec2(e, 0.)) * 3.1 - w1 * 1.6) * 0.3 + vn((q + vec2(e, 0.)) * 7.7 + w1 * 2.3) * 0.2;
        float hz = vn((q + vec2(0., e)) * 1.3 + w1) * 0.5 + vn((q + vec2(0., e)) * 3.1 - w1 * 1.6) * 0.3 + vn((q + vec2(0., e)) * 7.7 + w1 * 2.3) * 0.2;
        vec3 n = normalize(vec3(-(hx - h0) / e * 0.08, 1., -(hz - h0) / e * 0.08)); vec3 v = normalize(cameraPosition - vW); vec3 r = reflect(-v, n);
        vec3 skyc = mix(hor, zen, pow(clamp(r.y, 0., 1.), 0.45)); float fr = 0.03 + 0.97 * pow(1. - max(dot(n, v), 0.), 5.);
        float d = length((q - ctr) / rad); vec3 deep = mix(vec3(0.03, 0.16, 0.18), vec3(0.01, 0.06, 0.1), smoothstep(0.2, 0.9, 1. - d));
        vec3 shallow = vec3(0.18, 0.34, 0.28); vec3 body = mix(deep, shallow, smoothstep(0.55, 1.05, d));
        vec3 col = mix(body, skyc, fr) + sunCol * pow(max(dot(r, sunDir), 0.), 220.) * 4.;
        float foam = smoothstep(0.93, 1.0, d + (vn(q * 4. + time * 0.4) - 0.5) * 0.08) * (1. - smoothstep(1.0, 1.06, d)); col = mix(col, vec3(0.95), foam * 0.75);
        float a = 1. - smoothstep(1.02, 1.1, d); gl_FragColor = vec4(col, a * (0.78 + 0.22 * fr));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  const mesh = new T.Mesh(geo, m); mesh.position.set(l.x, l.y, l.z); mesh.renderOrder = 2; return mesh;
}
// ---------- wooden fence along a polyline: posts 0.25 m into the ground, rails follow the terrain ----------
export function fence(T, L, pts, { gap = 2.2, h = 1.0, color = '#8a6a4a' } = {}) {
  const posts = [], rails = []; const wood = new T.MeshStandardMaterial({ color, map: barkTex(T, 'plank'), roughness: 0.9 });
  const P = []; for (let i = 1; i < pts.length; i++) { const [ax, az] = pts[i - 1], [bx, bz] = pts[i]; const n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / gap)); for (let k = i === 1 ? 0 : 1; k <= n; k++) P.push([ax + (bx - ax) * k / n, az + (bz - az) * k / n]); }
  P.forEach(([x, z]) => { const y = L.h(x, z); const g = new T.BoxGeometry(0.12, h + 0.25, 0.12); g.translate(x, y + (h + 0.25) / 2 - 0.25, z); posts.push(g); const cap = new T.ConeGeometry(0.1, 0.1, 4).rotateY(Math.PI / 4); cap.translate(x, y + h + 0.05, z); posts.push(cap.toNonIndexed()); });
  for (let i = 1; i < P.length; i++) { const [ax, az] = P[i - 1], [bx, bz] = P[i]; for (const k of [0.4, 0.8]) { const a = new T.Vector3(ax, L.h(ax, az) + h * k, az), b = new T.Vector3(bx, L.h(bx, bz) + h * k, bz); const len = a.distanceTo(b);
    const g = new T.BoxGeometry(0.05, 0.09, len); const m4 = new T.Matrix4().lookAt(a, b, new T.Vector3(0, 1, 0)); g.applyMatrix4(m4); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); rails.push(g); } }
  const clean = (gs) => mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g)));
  const G = new T.Group(); for (const gs of [posts, rails]) { const m = new T.Mesh(clean(gs), wood); m.castShadow = m.receiveShadow = true; G.add(m); } return G;
}
