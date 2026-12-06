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

// Wind sway for toon foliage (instanced or not): bends vertices by height (local y).
export function sway(mat, u, k = 1) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = u.uTime;
    sh.vertexShader = 'uniform float uTime;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      float hh = max(position.y, 0.0);
      #ifdef USE_INSTANCING
        vec3 ip = instanceMatrix[3].xyz;
      #else
        vec3 ip = vec3(0.0);
      #endif
      float ph = ip.x * 0.9 + ip.z * 0.7;
      transformed.x += (sin(uTime * 2.1 + ph) * 0.6 + sin(uTime * 4.3 + ph * 1.3) * 0.25) * ${k.toFixed(3)} * hh * hh;`);
  };
  mat.customProgramCacheKey = () => 'sway' + k;
  return mat;
}

// Cut a round hole (world xz centre, radius) in any material via fragment discard.
export function holeDiscard(mat, cx, cz, r) {
  const prev = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, rd) => {
    prev?.(sh, rd);
    sh.vertexShader = 'varying vec3 vWpH;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWpH = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = 'varying vec3 vWpH;\n' + sh.fragmentShader.replace('void main() {', `void main() {\n if (length(vWpH.xz - vec2(${cx.toFixed(3)}, ${cz.toFixed(3)})) < ${r.toFixed(3)}) discard;`);
  };
  mat.customProgramCacheKey = () => `hole${cx},${cz},${r}`;
  return mat;
}
// Text tag sprite (white rounded card, black border) for in-world labels.
export function tagSprite(T, text, { color = '#111', h = 0.5 } = {}) {
  const c = document.createElement('canvas'); const g = c.getContext('2d'); g.font = '900 72px Montserrat, Arial Black, sans-serif';
  const w = Math.ceil(g.measureText(text).width) + 80; c.width = w; c.height = 120; const x = c.getContext('2d');
  x.fillStyle = '#111'; x.beginPath(); x.roundRect(6, 10, w - 6, 108, 26); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.roundRect(0, 0, w - 8, 104, 24); x.fill();
  x.strokeStyle = '#111'; x.lineWidth = 8; x.stroke(); x.fillStyle = color; x.font = '900 72px Montserrat, Arial Black, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, (w - 8) / 2, 56);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace;
  const s = new T.Sprite(new T.SpriteMaterial({ map: t, depthTest: false, fog: false })); s.scale.set(h * w / 120, h, 1); s.renderOrder = 100; return s;
}
