// Toon FX kit — port of three.js official example `webgl_materials_toon`:
// MeshToonMaterial + banded gradientMap (DataTexture, NearestFilter) + OutlineEffect (screen-space ink outlines).
// Usage: const fx = makeOutline(renderer); ... export function render({ scene, camera }) { fx.render(scene, camera); }
import { OutlineEffect } from 'three/addons/effects/OutlineEffect.js';

const maps = new Map();
// Same construction as the example: n bands, values c/n*256, RedFormat, Nearest filtering -> hard light steps.
export function gradientMap(T, bands = 3) {
  if (maps.has(bands)) return maps.get(bands);
  const c = new Uint8Array(bands); for (let i = 0; i < bands; i++) c[i] = (i / bands) * 256;
  const tex = new T.DataTexture(c, bands, 1, T.RedFormat); tex.minFilter = tex.magFilter = T.NearestFilter; tex.generateMipmaps = false; tex.needsUpdate = true;
  maps.set(bands, tex); return tex;
}
// opts: bands (2-5), outline {thickness, color:[r,g,b] 0-1, alpha} or false, plus any material params
export function toonMat(T, color, { bands = 3, outline, ...extra } = {}) {
  const m = new T.MeshToonMaterial({ color, gradientMap: gradientMap(T, bands), ...extra });
  if (outline === false) m.userData.outlineParameters = { visible: false };
  else if (outline) m.userData.outlineParameters = { thickness: 0.004, color: [0, 0, 0], alpha: 1, visible: true, ...outline };
  return m;
}
export function makeOutline(renderer, { thickness = 0.004, color = [0, 0, 0], alpha = 1 } = {}) {
  const fx = new OutlineEffect(renderer, { defaultThickness: thickness, defaultColor: color, defaultAlpha: alpha, defaultKeepAlive: true });
  fx.autoClear = true;   // r187: OutlineEffect never sets this -> renderer.autoClear = undefined -> blank frames
  return fx;
}
// Skip OutlineEffect on a subtree (HD rigs already draw their own inverted-hull ink; sky domes, sprites, glows).
export function noOutline(obj) { obj.traverse((o) => { const ms = Array.isArray(o.material) ? o.material : o.material ? [o.material] : [];
  for (const m of ms) m.userData.outlineParameters = { visible: false }; }); return obj; }
// Example lighting: soft ambient + key light orbiting the subject (pure fn of t). Returns {key, fill, update(t)}.
export function toonLights(T, scene, { ambient = 0.9, key = 2.6, r = 9, h = 7, speed = 0.15, target = [0, 1, 0], shadows = true } = {}) {
  const fill = new T.HemisphereLight('#dff1ff', '#6a8a52', ambient); scene.add(fill);
  const k = new T.DirectionalLight('#fff4e0', key); k.castShadow = shadows;
  if (shadows) { k.shadow.mapSize.set(2048, 2048); const c = k.shadow.camera; c.left = c.bottom = -14; c.right = c.top = 14; c.far = 60; k.shadow.bias = -0.0005; k.shadow.normalBias = 0.03; }
  scene.add(k, k.target); k.target.position.set(...target);
  return { key: k, fill, update(t) { const a = 0.8 + t * speed; k.position.set(target[0] + Math.cos(a) * r, target[1] + h, target[2] + Math.sin(a) * r); } };
}
