// Load a .glb from assets/models (scripts/polyhaven.py) or the project folder, restyled to match the toon cast.
// const ship = await loadModel(THREE, 'dutch_ship_medium', { size: 30 });            // longest side = 30 units, base on y=0
// const crate = await loadModel(THREE, '/project/my_crate.glb', { toonify: false }); // keep the PBR look
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { toon, outline } from './toon.js';
const cache = new Map();
let loader; const getLoader = () => { if (!loader) { const d = new DRACOLoader(); d.setDecoderPath('/three/examples/jsm/libs/draco/'); loader = new GLTFLoader(); loader.setDRACOLoader(d); } return loader; }; // Draco-squeezed .glb (scripts/blender_squeeze.py)
export async function loadModel(T, name, { toonify = true, edge = 0.02, size, castShadow = true, tint } = {}) {
  const url = name.includes('/') ? name : `/assets/models/${name}.glb`;
  if (!cache.has(url)) cache.set(url, getLoader().loadAsync(url));
  const root = (await cache.get(url)).scene.clone(true);
  const meshes = [], inked = []; root.traverse((o) => o.isMesh && meshes.push(o)); // collect first: outline() adds child meshes
  meshes.forEach((o) => { o.castShadow = castShadow; o.receiveShadow = true;
    if (toonify) { const m = o.material; o.material = toon(T, tint ?? (m.color ? '#' + m.color.getHexString() : '#ffffff'), { map: m.map ?? null, transparent: !!m.transparent, alphaTest: m.alphaTest || (m.map && m.transparent ? 0.5 : 0), side: m.side });
      if (edge && !m.transparent && !o.isSkinnedMesh) inked.push(o); }
  });
  let k = 1; if (size) { const b = new T.Box3().setFromObject(root), s = b.getSize(new T.Vector3()); k = size / Math.max(s.x, s.y, s.z); root.scale.setScalar(k); const b2 = new T.Box3().setFromObject(root); root.position.y -= b2.min.y; }
  root.updateMatrixWorld(true); const ws = new T.Vector3();
  inked.forEach((o) => { o.getWorldScale(ws); outline(T, o, edge / Math.max(1e-6, (ws.x + ws.y + ws.z) / 3)); }); // ink width in world units, whatever the model's native scale
  const g = new T.Group(); g.add(root); return g;
}

// Rigged + animated .glb (e.g. Sketchfab birds): deterministic playback for frame rendering.
// const b = await loadAnimated(THREE, 'pigeon_kenchoo', { size: 0.35, toonify: false }); scene.add(b.g); b.play(0, t);  // clip index or name, time in s
export async function loadAnimated(T, name, { toonify = false, size, castShadow = true, tint } = {}) {
  const url = name.includes('/') ? name : `/assets/models/${name}.glb`;
  if (!cache.has(url)) cache.set(url, getLoader().loadAsync(url));
  const gltf = await cache.get(url); const { clone } = await import('three/addons/utils/SkeletonUtils.js'); const root = clone(gltf.scene);
  root.traverse((o) => { if (!o.isMesh) return; o.castShadow = castShadow; o.receiveShadow = true; o.frustumCulled = false;
    if (o.material.emissive && !o.material.emissiveMap) o.material.emissive.setRGB(0, 0, 0); // some exports carry a stray white emissive
    if (toonify) { const m = o.material; o.material = toon(T, tint ?? (m.color ? '#' + m.color.getHexString() : '#ffffff'), { map: m.map ?? null, transparent: !!m.transparent, alphaTest: m.alphaTest || 0, side: m.side }); } });
  let k = 1; if (size) { const b = new T.Box3().setFromObject(root), s = b.getSize(new T.Vector3()); k = size / Math.max(s.x, s.y, s.z); root.scale.setScalar(k); const b2 = new T.Box3().setFromObject(root); root.position.y -= b2.min.y; }
  const g = new T.Group(); g.add(root); const mixer = new T.AnimationMixer(root); const clips = gltf.animations; let cur = null;
  return { g, root, mixer, clips,
    play(clip = 0, t = 0, { speed = 1 } = {}) { const c = typeof clip === 'number' ? clips[clip] : clips.find((x) => x.name === clip); if (!c) return;
      if (cur?.getClip() !== c) { mixer.stopAllAction(); cur = mixer.clipAction(c); cur.play(); }
      mixer.setTime(((t * speed) % c.duration + c.duration) % c.duration); } };
}
