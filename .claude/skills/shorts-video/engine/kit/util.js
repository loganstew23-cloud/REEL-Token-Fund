// shared helpers (sm, lerp, H, kf, P, canvasTex, glowTex, puffTex, fbm2, boxGeo, bx) used by city.js and scenes
import * as THREE from 'three';
export const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
export const lerp = (a, b, k) => a + (b - a) * k;
export const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const kf = (t, K) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const k = sm(K[i - 1][0], K[i][0], t); return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * k; } return K[K.length - 1][1]; };
export const P = (x, y, z, lx, ly, lz) => ({ pos: [x, y, z], look: [lx ?? x, ly ?? y, lz ?? z] });
export const C3 = (a) => new THREE.Color(a);
export const angLerp = (a, b, k) => { const d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * k; };
export const M4 = new THREE.Matrix4(), M5 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), SV = new THREE.Vector3(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
export function canvasTex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; }
export function glowTex(stops) { return canvasTex(256, 256, (x) => { const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); }); }
export function puffTex() { return canvasTex(256, 256, (x) => { const B = [[128, 140, 70], [80, 150, 50], [176, 150, 52], [105, 105, 50], [155, 108, 46], [128, 175, 52]];
  x.fillStyle = 'rgba(40,34,30,0.9)'; for (const [a, b, r] of B) { x.beginPath(); x.arc(a, b, r + 4, 0, 7); x.fill(); }
  for (const [a, b, r] of B) { const g = x.createLinearGradient(0, b - r, 0, b + r); g.addColorStop(0, '#ffffff'); g.addColorStop(0.6, '#efe9e0'); g.addColorStop(1, '#c4baa8'); x.fillStyle = g; x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); }
  x.fillStyle = 'rgba(255,255,255,0.7)'; x.beginPath(); x.arc(100, 100, 18, 0, 7); x.fill(); }); }
export const fbm2 = (x, z, o = 4) => { let s = 0, a = 0.5, n = 0; for (let i = 0; i < o; i++) { const ix = Math.floor(x), iz = Math.floor(z), fx_ = x - ix, fz = z - iz, u = fx_ * fx_ * (3 - 2 * fx_), w = fz * fz * (3 - 2 * fz);
  s += a * ((H(ix, iz) * (1 - u) + H(ix + 1, iz) * u) * (1 - w) + (H(ix, iz + 1) * (1 - u) + H(ix + 1, iz + 1) * u) * w); n += a; x *= 2.03; z *= 2.03; a *= 0.5; } return s / n; };
// box with facade UVs scaled to its size (1 texture tile = tw x th units); roof/floor uvs pinned to the plain corner pixel
export function boxGeo(w, h, d, tw = 4, th = 4) { const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv; const dims = [[d, h], [d, h], [0, 0], [0, 0], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; const [fw, fh] = dims[f]; if (!fw) uv.setXY(i, 0.004, 0.996); else uv.setXY(i, uv.getX(i) * fw / tw, uv.getY(i) * fh / th); }
  g.translate(0, h / 2, 0); return g; }
export const bx = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y + h / 2, z); return g; };
// World-scale box-projected UVs: every surface shows the texture at the same physical size (planks on a door match the wall they sit in).
// s = world units per texture repeat; ox/oy shift the pattern. Use with a RepeatWrapping texture.
export function boxUV(geo, s = 4, ox = 0, oy = 0) { const p = geo.attributes.position, n = geo.attributes.normal ?? (geo.computeVertexNormals(), geo.attributes.normal); const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)); let u, v; if (ax >= ay && ax >= az) { u = p.getZ(i); v = p.getY(i); } else if (ay >= az) { u = p.getX(i); v = p.getZ(i); } else { u = p.getX(i); v = p.getY(i); } uv[i * 2] = u / s + ox; uv[i * 2 + 1] = v / s + oy; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return geo; }
// Soft volumetric smoke/dust puff (no cartoon outline): layered radial blobs with a lit top.
export function smokeTex(seed = 1) { return canvasTex(256, 256, (x) => { for (let i = 0; i < 14; i++) { const a = H(i, seed) * 6.283, r = 18 + H(i, seed + 1) * 44, cx = 128 + Math.cos(a) * r * 0.9, cy = 134 + Math.sin(a) * r * 0.6, R = 46 + H(i, seed + 2) * 40;
    const g = x.createRadialGradient(cx, cy - R * 0.25, 0, cx, cy, R); g.addColorStop(0, 'rgba(255,255,255,0.55)'); g.addColorStop(0.5, 'rgba(235,230,222,0.28)'); g.addColorStop(1, 'rgba(200,195,185,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); } }); }
