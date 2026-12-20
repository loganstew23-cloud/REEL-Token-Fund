// Load a .glb from assets/models (scripts/polyhaven.py) or the project folder, restyled to match the toon cast.
// const ship = await loadModel(THREE, 'dutch_ship_medium', { size: 30 });            // longest side = 30 units, base on y=0
// const crate = await loadModel(THREE, '/project/my_crate.glb', { toonify: false }); // keep the PBR look
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { toon, outline } from './toon.js';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
// ---------- auto-upgrade (user rule: every loaded model is revamped to the next level before use) ----------
// smoothed normals with hard edges kept (crease), sharp anisotropic sRGB textures, soft-toon ramp + fresnel rim, saturation lift,
// world-scale micro surface variation (no flat plastic look), contact shading at the base (sits on the ground), shadows, ink.
let SR = null; const softRamp = (T) => SR ??= (() => { const d = new Uint8Array([78, 128, 180, 228, 255]); const t = new T.DataTexture(d, 5, 1, T.RedFormat); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; return t; })();
const UPV = `attribute float aH; varying float vH; varying vec3 vOP; uniform float uDetS;`;
const UPF = `varying float vH; varying vec3 vOP; uniform float uSat, uDet, uAO; uniform vec3 uRim;
  float uh(vec3 p){ return fract(sin(dot(p, vec3(12.99, 78.23, 37.71))) * 43758.55); }
  float un(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(mix(uh(i), uh(i + vec3(1,0,0)), f.x), mix(uh(i + vec3(0,1,0)), uh(i + vec3(1,1,0)), f.x), f.y), mix(mix(uh(i + vec3(0,0,1)), uh(i + vec3(1,0,1)), f.x), mix(uh(i + vec3(0,1,1)), uh(i + vec3(1,1,1)), f.x), f.y), f.z); }`;
export function upMaterial(T, m, { rim = 0.32, sat = 1.12, detail = 0.07, ao = 0.36, detS = 4, toon: tn = true } = {}) {
  const map = m.map ?? null; if (map) { map.anisotropy = 16; map.colorSpace = T.SRGBColorSpace; map.minFilter = T.LinearMipmapLinearFilter; map.needsUpdate = true; }
  const base = { color: m.color ? m.color.clone() : new T.Color('#fff'), map, transparent: !!m.transparent, opacity: m.opacity ?? 1, alphaTest: m.alphaTest || (map && m.transparent ? 0.5 : 0), side: m.side ?? T.FrontSide, name: m.name };
  const n = tn ? new T.MeshToonMaterial({ ...base, gradientMap: softRamp(T) }) : new T.MeshStandardMaterial({ ...base, roughness: m.roughness ?? 0.7, metalness: m.metalness ?? 0, envMapIntensity: 0.8 });
  const rc = new T.Color('#cfe0ff').multiplyScalar(rim);
  n.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, { uSat: { value: sat }, uDet: { value: detail }, uAO: { value: ao }, uRim: { value: rc }, uDetS: { value: detS } });
    sh.vertexShader = UPV + '\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vH = aH; vOP = position * uDetS;');
    sh.fragmentShader = UPF + '\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      vec3 gq = vec3(dot(diffuseColor.rgb, vec3(.299, .587, .114))); diffuseColor.rgb = max(mix(gq, diffuseColor.rgb, uSat), 0.);
      float dn = un(vOP) * 0.6 + un(vOP * 3.7) * 0.4; diffuseColor.rgb *= 1. + (dn - 0.5) * 2. * uDet;
      diffuseColor.rgb *= mix(1. - uAO, 1., smoothstep(0., 0.14, vH));`)
      .replace('#include <opacity_fragment>', 'float frU = pow(1. - clamp(dot(normalize(normal), normalize(vViewPosition)), 0., 1.), 3.); outgoingLight += uRim * frU * (0.4 + 0.6 * smoothstep(0.1, 0.6, vH));\n#include <opacity_fragment>'); };
  n.customProgramCacheKey = () => 'upg' + (tn ? 't' : 's'); return n;
}
const UPG = new WeakMap();
export function upgradeModel(T, root, o = {}) {
  root.updateMatrixWorld(true); const inv = new T.Matrix4().copy(root.matrixWorld).invert(), box = new T.Box3(), M = new T.Matrix4(), v = new T.Vector3(); const list = [];
  root.traverse((m) => { if (!m.isMesh || m.userData.ink) return; list.push(m); M.multiplyMatrices(inv, m.matrixWorld); const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += Math.max(1, Math.floor(p.count / 400))) box.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(M)); });
  const H = Math.max(1e-4, box.max.y - box.min.y), S = box.getSize(new T.Vector3()), big = Math.max(S.x, S.y, S.z);
  for (const m of list) { let g = m.geometry; const key = g;
    if (UPG.has(key)) g = UPG.get(key); else {
      if (!m.isSkinnedMesh && o.crease !== false && g.attributes.position.count < 250000 && !g.morphAttributes?.position) { try { g = toCreasedNormals(g, ((o.crease ?? 40) * Math.PI) / 180); } catch { } }
      M.multiplyMatrices(inv, m.matrixWorld); const p = g.attributes.position, a = new Float32Array(p.count);
      for (let i = 0; i < p.count; i++) a[i] = (v.fromBufferAttribute(p, i).applyMatrix4(M).y - box.min.y) / H;
      g.setAttribute('aH', new T.BufferAttribute(a, 1)); UPG.set(key, g); }
    m.geometry = g; m.castShadow = o.castShadow ?? true; m.receiveShadow = true;
    const mats = Array.isArray(m.material) ? m.material : [m.material];
    const up = mats.map((x) => (x.userData?.keep ? x : upMaterial(T, x, { toon: o.toonify !== false, detS: 8 / big, ...o })));
    m.material = Array.isArray(m.material) ? up : up[0]; }
  return root;
}
// repaint: swap the named materials (string / RegExp / fn on the material name) for glossy clearcoat car paint; the old texture's
// luminance keeps panel lines, badges and dirt, the colour is new.  repaint(THREE, car, /body/, { color: '#0d6b5e' })
export function repaint(T, root, match, { color = '#1f56c8', metalness = 0.55, roughness = 0.32, clearcoat = 1, flake = 0.06 } = {}) {
  const ok = typeof match === 'function' ? match : (n) => (match instanceof RegExp ? match.test(n) : n === match); const cache = new Map();
  root.traverse((m) => { if (!m.isMesh || m.userData.ink) return; const one = (x) => { if (!ok(x.name ?? '')) return x; if (cache.has(x)) return cache.get(x);
      const map = x.map ?? null; const p = new T.MeshPhysicalMaterial({ color, metalness, roughness, clearcoat, clearcoatRoughness: 0.08, map, envMapIntensity: 1.1, name: x.name }); p.userData.keep = true;
      p.onBeforeCompile = (sh) => { sh.uniforms.uFl = { value: flake }; sh.fragmentShader = 'uniform float uFl;\n' + sh.fragmentShader.replace('#include <map_fragment>', `#ifdef USE_MAP
          vec4 tx = texture2D(map, vMapUv); float lu = dot(tx.rgb, vec3(.299, .587, .114)); diffuseColor.rgb *= clamp(pow(lu / 0.62, 1.35), 0.05, 1.25);
        #endif
        float fl = fract(sin(dot(floor(gl_FragCoord.xy * 0.7), vec2(12.9, 78.2))) * 43758.5); diffuseColor.rgb *= 1. + (fl - 0.5) * uFl;`); };
      p.customProgramCacheKey = () => 'paint' + flake; cache.set(x, p); return p; };
    m.material = Array.isArray(m.material) ? m.material.map(one) : one(m.material); });
  return root;
}
const cache = new Map();
let loader; const getLoader = () => { if (!loader) { const d = new DRACOLoader(); d.setDecoderPath('/three/examples/jsm/libs/draco/'); loader = new GLTFLoader(); loader.setDRACOLoader(d); } return loader; }; // Draco-squeezed .glb (scripts/blender_squeeze.py)
export async function loadModel(T, name, { toonify = true, edge = 0.02, size, castShadow = true, tint, upgrade = true, drop } = {}) { // drop: RegExp of node names to remove (e.g. /aged|rust/ variants packed in one file)
  const url = name.includes('/') ? name : `/assets/models/${name}.glb`;
  if (!cache.has(url)) cache.set(url, getLoader().loadAsync(url));
  const root = (await cache.get(url)).scene.clone(true);
  if (drop) { const kill = []; root.traverse((o) => o !== root && drop.test(o.name) && kill.push(o)); kill.forEach((o) => o.parent?.remove(o)); }
  const meshes = [], inked = []; root.traverse((o) => o.isMesh && meshes.push(o)); // collect first: outline() adds child meshes
  if (tint) meshes.forEach((o) => { if (o.material.color) { o.material = o.material.clone(); o.material.color.set(tint); } });
  if (upgrade) upgradeModel(T, root, { toonify, castShadow, ...(typeof upgrade === 'object' ? upgrade : {}) }); // user rule: auto-upgrade every loaded model
  else meshes.forEach((o) => { o.castShadow = castShadow; o.receiveShadow = true; if (toonify) { const m = o.material; o.material = toon(T, m.color ? '#' + m.color.getHexString() : '#ffffff', { map: m.map ?? null, transparent: !!m.transparent, alphaTest: m.alphaTest || (m.map && m.transparent ? 0.5 : 0), side: m.side }); } });
  meshes.forEach((o) => { const m = Array.isArray(o.material) ? o.material[0] : o.material; if (edge && toonify && !m.transparent && !o.isSkinnedMesh) inked.push(o); });
  let k = 1; if (size) { const b = new T.Box3().setFromObject(root), s = b.getSize(new T.Vector3()); k = size / Math.max(s.x, s.y, s.z); root.scale.setScalar(k); const b2 = new T.Box3().setFromObject(root); root.position.y -= b2.min.y; }
  root.updateMatrixWorld(true); const ws = new T.Vector3();
  inked.forEach((o) => { o.getWorldScale(ws); outline(T, o, edge / Math.max(1e-6, (ws.x + ws.y + ws.z) / 3)); }); // ink width in world units, whatever the model's native scale
  const g = new T.Group(); g.add(root); return g;
}
// const b = await loadAnimated(THREE, 'pigeon_kenchoo', { size: 0.35, toonify: false }); scene.add(b.g); b.play(0, t);  // clip index or name, time in s
export async function loadAnimated(T, name, { toonify = false, size, castShadow = true, tint, fitClip, edge = 0, upgrade = true } = {}) {
  const url = name.includes('/') ? name : `/assets/models/${name}.glb`;
  if (!cache.has(url)) cache.set(url, getLoader().loadAsync(url));
  const gltf = await cache.get(url); const { clone } = await import('three/addons/utils/SkeletonUtils.js'); const root = clone(gltf.scene);
  root.traverse((o) => { if (!o.isMesh) return; o.castShadow = castShadow; o.receiveShadow = true; o.frustumCulled = false;
    if (o.material.emissive && !o.material.emissiveMap) o.material.emissive.setRGB(0, 0, 0); // some exports carry a stray white emissive
    if (toonify && !upgrade) { const m = o.material; o.material = toon(T, tint ?? (m.color ? '#' + m.color.getHexString() : '#ffffff'), { map: m.map ?? null, transparent: !!m.transparent, alphaTest: m.alphaTest || 0, side: m.side }); }
    else if (tint && o.material.color) { o.material = o.material.clone(); o.material.color.set(tint); } });
  if (upgrade) upgradeModel(T, root, { toonify, castShadow, crease: false, ...(typeof upgrade === 'object' ? upgrade : {}) });
  const g = new T.Group(); g.add(root); const mixer = new T.AnimationMixer(root); const clips = gltf.animations; let cur = null;
  // size from the POSED skinned mesh (bind-pose boxes of FBX exports are often 100x off): pose at fitClip t=0, then measure
  const posedBox = () => { root.updateMatrixWorld(true); const b = new T.Box3(), bb = new T.Box3();
    root.traverse((o) => { if (!o.isMesh) return; if (o.isSkinnedMesh) { o.skeleton.update(); o.computeBoundingBox(); bb.copy(o.boundingBox).applyMatrix4(o.matrixWorld); } else { o.geometry.computeBoundingBox(); bb.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); } b.union(bb); }); return b; };
  if (size) { const fc = fitClip ?? 0, c = typeof fc === 'number' ? clips[fc] : clips.find((x) => x.name === fc); if (c) { mixer.clipAction(c).play(); mixer.setTime(0); }
    const s = posedBox().getSize(new T.Vector3()); root.scale.multiplyScalar(size / Math.max(s.x, s.y, s.z)); root.position.y -= posedBox().min.y; mixer.stopAllAction(); }
  if (edge) inkSkinned(T, root, edge);
  return { g, root, mixer, clips,
    play(clip = 0, t = 0, { speed = 1 } = {}) { const c = typeof clip === 'number' ? clips[clip] : clips.find((x) => x.name === clip); if (!c) return;
      if (cur?.getClip() !== c) { mixer.stopAllAction(); cur = mixer.clipAction(c); cur.play(); }
      mixer.setTime(((t * speed) % c.duration + c.duration) % c.duration); } };
}
// black ink hull for skinned (and plain) meshes of an animated model: BackSide copy that shares the skeleton, pushed out along the
// skinned normal after skinning, so the outline follows the animation. w = ink width in world units.
const INKS = new Map();
export function inkSkinned(T, root, w = 0.02, color = '#111111') { root.updateMatrixWorld(true); const ws = new T.Vector3(), list = []; root.traverse((o) => o.isMesh && !o.userData.ink && list.push(o));
  for (const o of list) { o.getWorldScale(ws); const k = (w / Math.max(1e-6, (ws.x + ws.y + ws.z) / 3)).toFixed(5); const key = k + color + (o.isSkinnedMesh ? 's' : '');
    if (!INKS.has(key)) { const m = new T.MeshBasicMaterial({ color, side: T.BackSide }); m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <project_vertex>', `#ifdef USE_SKINNING\n transformed += normalize(objectNormal) * ${k};\n#else\n transformed += normalize(normal) * ${k};\n#endif\n#include <project_vertex>`); }; m.customProgramCacheKey = () => 'ink' + key; INKS.set(key, m); }
    const h = o.isSkinnedMesh ? new T.SkinnedMesh(o.geometry, INKS.get(key)) : new T.Mesh(o.geometry, INKS.get(key)); h.userData.ink = true; h.frustumCulled = false; h.castShadow = false;
    if (o.isSkinnedMesh) { h.bind(o.skeleton, o.bindMatrix); h.bindMode = o.bindMode; } o.add(h); }
}
