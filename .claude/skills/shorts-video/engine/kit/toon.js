// Cartoon look kit (80% animated / 20% 3D): cel-shaded materials with a 3-step ramp, inverted-hull outlines,
// gradient sky. Use instead of PBR for stylized videos.
let ramp = null;
export function toonRamp(T, steps = [0.38, 0.72, 1.0]) {
  if (ramp) return ramp;
  const d = new Uint8Array(steps.map((s) => Math.round(s * 255)));
  ramp = new T.DataTexture(d, d.length, 1, T.RedFormat); ramp.minFilter = ramp.magFilter = T.NearestFilter; ramp.generateMipmaps = false; ramp.needsUpdate = true;
  return ramp;
}
export const toon = (T, color, extra = {}) => new T.MeshToonMaterial({ color, gradientMap: toonRamp(T), ...extra });
const inkM = new Map();
// Inverted hull: black back-faces pushed out along normals by `w` (world units at scale 1).
export function outline(T, mesh, w = 0.03, color = '#111111') {
  const key = color + w;
  if (!inkM.has(key)) {
    const m = new T.MeshBasicMaterial({ color, side: T.BackSide });
    m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n transformed += normalize(normal) * ${w.toFixed(4)};`); };
    m.customProgramCacheKey = () => 'ink' + w; inkM.set(key, m);
  }
  const o = new T.Mesh(mesh.geometry, inkM.get(key)); o.raycast = () => {}; mesh.add(o); return o;
}
// Vertical gradient sky texture (top → horizon) for scene.background
export function skyGradient(T, top = '#4aa8ff', mid = '#9fd8ff', bottom = '#fff1c9') {
  const c = document.createElement('canvas'); c.width = 4; c.height = 512; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, top); gr.addColorStop(0.6, mid); gr.addColorStop(1, bottom); g.fillStyle = gr; g.fillRect(0, 0, 4, 512);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
}
