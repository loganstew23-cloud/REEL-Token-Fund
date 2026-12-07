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
  const meshes = []; root.traverse((o) => o.isMesh && meshes.push(o)); // collect first: outline() adds child meshes
  meshes.forEach((o) => { o.castShadow = castShadow; o.receiveShadow = true;
    if (toonify) { const m = o.material; o.material = toon(T, tint ?? (m.color ? '#' + m.color.getHexString() : '#ffffff'), { map: m.map ?? null, transparent: !!m.transparent, alphaTest: m.alphaTest || (m.map && m.transparent ? 0.5 : 0), side: m.side });
      if (edge && !m.transparent && !o.isSkinnedMesh) outline(T, o, edge); }
  });
  if (size) { const b = new T.Box3().setFromObject(root), s = b.getSize(new T.Vector3()); root.scale.setScalar(size / Math.max(s.x, s.y, s.z)); const b2 = new T.Box3().setFromObject(root); root.position.y -= b2.min.y; }
  const g = new T.Group(); g.add(root); return g;
}
