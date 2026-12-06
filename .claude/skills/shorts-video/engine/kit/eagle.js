// Detailed stylized bald eagle (Pixar-like). Faces +z, feet at y=0, ~1.5 tall.
// userData: head, pupils, wings[pivot L,R] (rotation.z: 0 = spread, ∓1.35 = folded), accessories.
const texCache = {};
export function featherTex(T, base, edge, light, rows = 9) {
  const key = base + edge + rows;
  if (texCache[key]) return texCache[key];
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const h = 512 / rows, w = h * 1.1;
  for (let r = rows + 1; r >= -1; r--) for (let i = -1; i < 512 / w + 1; i++) {
    const x = i * w + (r % 2) * w / 2, y = r * h;
    const grd = g.createLinearGradient(x, y - h, x, y + h * 0.6);
    grd.addColorStop(0, light); grd.addColorStop(1, base);
    g.fillStyle = grd; g.strokeStyle = edge; g.lineWidth = 3;
    g.beginPath(); g.moveTo(x - w * 0.55, y - h); g.lineTo(x - w * 0.55, y);
    g.quadraticCurveTo(x, y + h * 0.9, x + w * 0.55, y); g.lineTo(x + w * 0.55, y - h); g.fill(); g.stroke();
    g.strokeStyle = 'rgba(0,0,0,.12)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y - h * 0.6); g.lineTo(x, y + h * 0.4); g.stroke();
  }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4;
  return (texCache[key] = t);
}

function featherShape(T, len, wid) {
  const s = new T.Shape();
  s.moveTo(0, -wid * 0.25);
  s.bezierCurveTo(len * 0.3, -wid * 0.6, len * 0.8, -wid * 0.5, len, 0);
  s.bezierCurveTo(len * 0.8, wid * 0.55, len * 0.3, wid * 0.6, 0, wid * 0.25);
  return new T.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 2, curveSegments: 10 });
}

let FEATHER;
function contourFeather(T) { // small cupped contour feather, length along +x, normal +z
  if (FEATHER) return FEATHER;
  const sh = new T.Shape(); sh.moveTo(0, 0);
  sh.bezierCurveTo(0.02, -0.03, 0.07, -0.032, 0.095, -0.01); sh.quadraticCurveTo(0.105, 0, 0.095, 0.01);
  sh.bezierCurveTo(0.07, 0.032, 0.02, 0.03, 0, 0);
  const g = new T.ShapeGeometry(sh, 6); const pa = g.attributes.position;
  for (let i = 0; i < pa.count; i++) { const x = pa.getX(i), y = pa.getY(i); pa.setZ(i, -y * y * 9 + x * 0.25); } // cup + lift tip
  g.computeVertexNormals(); return (FEATHER = g);
}
// scatter feathers over a mesh surface: fn(u,v) -> {p, n, down}; returns InstancedMesh in that mesh's space
function featherCoat(T, mat, count, sample, colorFn, scale = 1) {
  const im = new T.InstancedMesh(contourFeather(T), mat, count), m4 = new T.Matrix4(), c = new T.Color();
  const X = new T.Vector3(), Y = new T.Vector3(), Z = new T.Vector3(), S = new T.Vector3(), Q = new T.Quaternion(), rot = new T.Matrix4();
  let n = 0;
  for (let i = 0; i < count; i++) {
    const r = sample(i); if (!r) continue;
    Z.copy(r.n).normalize(); X.copy(r.down).addScaledVector(Z, r.lift ?? 0.18).normalize(); Y.crossVectors(Z, X).normalize(); X.crossVectors(Y, Z);
    rot.makeBasis(X, Y, Z); Q.setFromRotationMatrix(rot);
    const k = scale * (0.85 + Math.random() * 0.35); S.set(k, k * (0.9 + Math.random() * 0.25), k);
    im.setMatrixAt(n, m4.compose(r.p, Q, S)); im.setColorAt(n, c.set(colorFn(r))); n++;
  }
  im.count = n; im.castShadow = im.receiveShadow = true; return im;
}
function hookedBeak(T) { // lofted upper + lower mandible with tip-darkening vertex colours
  const loft = (len, steps, ring, center, section) => {
    const pos = [], col = [], idx = [], c0 = new T.Color('#f0a81a'), c1 = new T.Color('#b86e05'), cc = new T.Color();
    for (let i = 0; i <= steps; i++) {
      const s = i / steps, { c, up } = center(s);
      for (let j = 0; j < ring; j++) {
        const f = (j / ring) * Math.PI * 2, [x, y] = section(s, f);
        pos.push(x, c.y + up.y * y, c.z + up.z * y);
        cc.copy(c0).lerp(c1, Math.pow(s, 2.2)); col.push(cc.r, cc.g, cc.b);
      }
    }
    for (let i = 0; i < steps; i++) for (let j = 0; j < ring; j++) { const a = i * ring + j, b = i * ring + (j + 1) % ring, c = a + ring, d = b + ring; idx.push(a, c, b, b, c, d); }
    const tip = pos.length / 3; const last = center(1).c; pos.push(0, last.y, last.z); col.push(c1.r, c1.g, c1.b);
    for (let j = 0; j < ring; j++) idx.push(steps * ring + j, tip, steps * ring + (j + 1) % ring);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
  };
  const path = (len, hook, drop) => (s) => { // integrate a curve that bends downward toward the tip
    let y = 0, z = 0, th = 0; const n = 30;
    for (let k = 0; k < n * s; k++) { const u = k / n; th = Math.pow(u, 3.5) * hook; z += Math.cos(th) * len / n; y -= Math.sin(th) * len / n + drop / n; }
    th = Math.pow(s, 3.5) * hook; return { c: new T.Vector3(0, y, z), up: new T.Vector3(0, Math.cos(th), Math.sin(th)) };
  };
  const upper = loft(0.25, 40, 28, path(0.25, 2.3, 0.0), (s, f) => {
    const w = 0.1 * Math.pow(1 - s, 0.6) + 0.003, h = 0.085 * Math.pow(1 - s, 0.7) + 0.003, sf = Math.sin(f);
    return [w * Math.cos(f) * (sf > 0 ? 1 - 0.25 * sf : 1), sf > 0 ? h * Math.pow(sf, 0.8) : h * 0.28 * sf]; // domed top, sharp cutting edges
  });
  const lower = loft(0.15, 24, 20, path(0.15, 0.3, 0.02), (s, f) => {
    const w = 0.07 * Math.pow(1 - s, 0.8) + 0.003, h = 0.028 * (1 - s) + 0.003, sf = Math.sin(f);
    return [w * Math.cos(f), sf > 0 ? h * 0.3 * sf : h * sf];
  });
  return { upper, lower };
}

export function makeEagle(T, mats, o = {}) {
  const dark = o.body ?? '#3d2414', headCol = o.head ?? '#f7f4ee';
  const M = (k, f) => mats[k] ??= f();
  const bodyM = M('body' + dark, () => new T.MeshStandardMaterial({ color: '#ffffff', map: featherTex(T, dark, shade(dark, -0.12), shade(dark, 0.14), 10), roughness: 0.85 }));
  const headM = M('head' + headCol, () => new T.MeshStandardMaterial({ color: headCol, roughness: 0.95 }));
  const primM = M('prim' + dark, () => new T.MeshStandardMaterial({ color: shade(dark, -0.25), roughness: 0.7 }));
  const whiteF = M('whiteF', () => new T.MeshStandardMaterial({ color: '#f3efe6', roughness: 0.8 }));
  const beakM = M('beak', () => new T.MeshPhysicalMaterial({ color: '#f5b000', roughness: 0.35, clearcoat: 0.6 }));
  const footM = M('foot', () => new T.MeshStandardMaterial({ color: '#f2b51b', roughness: 0.6 }));
  const clawM = M('claw', () => new T.MeshStandardMaterial({ color: '#1a1a1a', roughness: 0.3 }));
  const irisM = M('iris', () => new T.MeshPhysicalMaterial({ color: '#e8a317', roughness: 0.1, clearcoat: 1 }));
  const blackM = M('black', () => new T.MeshPhysicalMaterial({ color: '#0b0b0b', roughness: 0.15, clearcoat: 1 }));
  const goldM = M('gold', () => new T.MeshStandardMaterial({ color: '#f5b622', metalness: 0.85, roughness: 0.3 }));
  const glintM = M('glint', () => new T.MeshBasicMaterial({ color: '#ffffff' }));
  const add = (geo, mat, parent, p = [0, 0, 0], s = [1, 1, 1], r = [0, 0, 0]) => {
    const m = new T.Mesh(geo, mat); m.position.set(...p); m.scale.set(...s); m.rotation.set(...r);
    m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
  };
  const g = new T.Group(), a = {};
  const root = new T.Group(); g.add(root); a.root = root;

  // body: lathe teardrop, chest forward
  const prof = [[0, -0.42], [0.12, -0.39], [0.21, -0.27], [0.28, -0.06], [0.33, 0.14], [0.31, 0.3], [0.22, 0.43], [0, 0.48]].map(([x, y]) => new T.Vector2(x, y));
  const bodyGeo = new T.LatheGeometry(prof, 28);
  bodyM.map.repeat.set(4, 3);
  const bodyMesh = add(bodyGeo, bodyM, root, [0, 0.62, 0], [1, 1, 0.85], [0.18, 0, 0]);
  const featherM = M('featherM', () => new T.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0.75, sheen: 0.25, sheenRoughness: 0.6, sheenColor: new T.Color('#fff2dd'), side: T.DoubleSide }));
  const rAt = (y) => { for (let k = 1; k < prof.length; k++) if (y <= prof[k].y) { const a = prof[k - 1], b = prof[k], t = (y - a.y) / (b.y - a.y); return a.x + (b.x - a.x) * t; } return 0; };
  const dark0 = new T.Color(dark), white0 = new T.Color(headCol), tmp = new T.Color();
  bodyMesh.add(featherCoat(T, featherM, 900, (i) => {
    const rowN = 30, row = Math.floor(i / 30), col = i % 30; if (row >= rowN) return null;
    const y = 0.44 - row * 0.029 + (Math.random() - 0.5) * 0.008, r = rAt(y); if (r < 0.06) return null;
    const ang = (col + (row % 2) * 0.5) / 30 * Math.PI * 2 + (Math.random() - 0.5) * 0.08;
    const p = new T.Vector3(r * Math.sin(ang), y, r * Math.cos(ang)), dr = rAt(y - 0.01) - r;
    const n = new T.Vector3(Math.sin(ang), -dr / 0.01 * -1 * 0 + (r - rAt(y + 0.01)) / 0.02 * 0.5, Math.cos(ang));
    const down = new T.Vector3(dr * Math.sin(ang), -0.01, dr * Math.cos(ang)).normalize();
    return { p, n, down, y, ang };
  }, (r) => {
    const edge = 0.33 + Math.sin(r.ang * 7) * 0.025 + (Math.random() - 0.5) * 0.03; // ragged white bib edge
    if (r.y > edge) return tmp.copy(white0).multiplyScalar(0.92 + Math.random() * 0.08).getHex();
    return tmp.copy(dark0).multiplyScalar(0.7 + Math.random() * 0.35).getHex();
  }, 0.85));
  // head
  a.head = new T.Group(); a.head.position.set(0, 1.12, 0.06); root.add(a.head);
  const skull = add(new T.SphereGeometry(0.26, 32, 24), headM, a.head, [0, 0, 0], [1, 0.92, 1.12]);
  skull.add(featherCoat(T, featherM, 520, (i) => { // fine white head feathers, swept back
    const row = Math.floor(i / 40), col = i % 40; if (row > 12) return null;
    const phi = 0.15 + row * 0.12, ang = (col + (row % 2) * 0.5) / 40 * Math.PI * 2;
    if (Math.cos(ang) > 0.25 && phi > 0.75) return null; // keep face, eyes and beak clear
    const n = new T.Vector3(Math.sin(phi) * Math.sin(ang), Math.cos(phi), Math.sin(phi) * Math.cos(ang));
    const back = new T.Vector3(0, -0.3, -1).addScaledVector(n, -n.dot(new T.Vector3(0, -0.3, -1))).normalize();
    return { p: n.clone().multiplyScalar(0.258), n, down: back, lift: 0.08 };
  }, () => tmp.copy(white0).multiplyScalar(0.93 + Math.random() * 0.07).getHex(), 0.55));
  const neck = add(new T.SphereGeometry(0.2, 24, 16), headM, a.head, [0, -0.12, -0.02], [1.05, 0.8, 1]); // jowl/neck
  neck.add(featherCoat(T, featherM, 260, (i) => {
    const row = Math.floor(i / 26), col = i % 26; if (row > 9) return null;
    const phi = 1.45 + row * 0.13, ang = (col + (row % 2) * 0.5) / 26 * Math.PI * 2;
    if (Math.cos(ang) > 0.55 && row < 3) return null; // keep the face clear
    const n = new T.Vector3(Math.sin(phi) * Math.sin(ang), Math.cos(phi), Math.sin(phi) * Math.cos(ang));
    return { p: n.clone().multiplyScalar(0.2), n, down: new T.Vector3(Math.cos(phi) * Math.sin(ang), -Math.sin(phi), Math.cos(phi) * Math.cos(ang)) };
  }, () => tmp.copy(white0).multiplyScalar(0.9 + Math.random() * 0.1).getHex(), 0.75));
  // brow ridges (fierce)
  a.browRidge = [-1, 1].map((s) => add(new T.SphereGeometry(0.1, 16, 12), headM, a.head, [s * 0.1, 0.07, 0.2], [1.1, 0.45, 0.7], [0.2, 0, s * 0.35]));
  // eyes
  a.pupils = [];
  for (const s of [-1, 1]) {
    const e = new T.Group(); e.position.set(s * 0.115, 0.02, 0.215); e.rotation.y = s * 0.35; a.head.add(e);
    add(new T.SphereGeometry(0.055, 20, 16), irisM, e);
    const p = add(new T.SphereGeometry(0.028, 16, 12), blackM, e, [0, 0, 0.035], [1, 1, 0.6]);
    add(new T.SphereGeometry(0.009, 8, 6), glintM, p, [0.012 * -s, 0.012, 0.02]);
    a.pupils.push(p);
  }
  // sculpted hooked beak: cere + nostrils + upper/lower mandibles
  const beakV = M('beakV', () => new T.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.42, clearcoat: 0.25, clearcoatRoughness: 0.35 }));
  const bk = hookedBeak(T), beak = new T.Group(); beak.position.set(0, -0.065, 0.19); beak.scale.setScalar(1.35); beak.rotation.x = -0.12; a.head.add(beak);
  add(bk.upper, beakV, beak, [0, 0, 0]); add(bk.lower, beakV, beak, [0, -0.06, -0.01]);
  add(new T.SphereGeometry(0.08, 24, 16), M('cere', () => new T.MeshStandardMaterial({ color: '#f2b52a', roughness: 0.6 })), beak, [0, 0.02, 0.005], [1.05, 0.95, 0.9]);
  for (const sd of [-1, 1]) add(new T.SphereGeometry(0.012, 10, 8), blackM, beak, [sd * 0.05, 0.03, 0.06], [0.6, 1, 1.6], [0, sd * 0.5, 0]);
  a.mouth = null;

  // wings: pivot at shoulder; built spread along ±x
  a.wings = [-1, 1].map((s) => {
    const p = new T.Group(); p.rotation.order = 'ZYX'; p.position.set(s * 0.29, 0.9, -0.03); root.add(p);
    const inner = new T.Group(); inner.scale.x = s; p.add(inner);
    const cov = add(new T.SphereGeometry(0.2, 20, 14), bodyM, inner, [0.28, -0.02, 0], [1.6, 0.35, 0.95], [0, 0, -0.05]);
    cov.add(featherCoat(T, featherM, 160, (i) => {
      const row = Math.floor(i / 16), col = i % 16, th = 0.25 + row * 0.13, ph = (col / 16) * Math.PI * 2;
      const n = new T.Vector3(Math.sin(th) * Math.cos(ph), Math.cos(th), Math.sin(th) * Math.sin(ph));
      return { p: n.clone().multiplyScalar(0.2), n, down: new T.Vector3(0.6, -0.2, -1) };
    }, () => tmp.copy(dark0).multiplyScalar(0.8 + Math.random() * 0.4).getHex(), 0.55));
    const hand = new T.Group(); hand.position.set(0.5, 0, 0); inner.add(hand); p.userData.hand = hand;
    for (let i = 0; i < 7; i++) {
      const f = add(featherShape(T, 0.46 - Math.abs(i - 2) * 0.03, 0.12), i < 2 ? bodyM : primM, hand, [0.02 + i * 0.02, -0.03, 0.12 - i * 0.07]);
      f.rotation.set(Math.PI / 2, 0, -(i - 2) * 0.16);
      add(new T.CylinderGeometry(0.004, 0.002, 0.42, 4), M('rachis', () => new T.MeshStandardMaterial({ color: '#d8cbb4' })), f, [0.21, 0, 0.02], [1, 1, 1], [0, 0, Math.PI / 2]);
    }
    for (let i = 0; i < 8; i++) { const f = add(featherShape(T, 0.28, 0.1), bodyM, inner, [0.08 + i * 0.06, -0.03, -0.1], [1, 1, 1], [Math.PI / 2, 0, -Math.PI / 2 + 0.25 - i * 0.03]); }
    return p;
  });
  a.hands = a.wings.map((w) => w.userData.hand);
  a.setWings = (l, r = l) => { [l, -r].forEach((v, i) => { const w = a.wings[i], f = Math.min(1, Math.max(0, Math.abs(v) / 1.3)); w.rotation.z = v; w.rotation.y = (i ? 1 : -1) * 0.55 * f; w.scale.setScalar(1 - 0.25 * f); }); };
  // tail fan
  const tail = new T.Group(); tail.position.set(0, 0.36, -0.22); tail.rotation.x = -0.55; root.add(tail);
  for (let i = 0; i < 7; i++) {
    const it = new T.Group(); it.rotation.y = Math.PI / 2 + (i - 3) * 0.13; tail.add(it);
    add(featherShape(T, 0.4, 0.11), whiteF, it, [0, (i % 2) * 0.01, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
  }
  // crest tuft at back of head
  for (let i = 0; i < 5; i++) add(new T.ConeGeometry(0.035, 0.16, 6), headM, a.head, [(i - 2) * 0.05, 0.06, -0.26], [1, 1, 0.6], [-2.0, 0, (i - 2) * 0.25]);
  // legs + talons
  for (const s of [-1, 1]) {
    add(new T.SphereGeometry(0.1, 16, 12), bodyM, root, [s * 0.12, 0.24, 0.04], [0.85, 1.5, 0.9]); // feathered trousers
    add(new T.CylinderGeometry(0.035, 0.04, 0.16, 10), footM, root, [s * 0.13, 0.08, 0.06]);
    for (const k of [-1, 0, 1]) {
      const toe = add(new T.CapsuleGeometry(0.022, 0.09, 4, 8), footM, root, [s * 0.13 + k * 0.045, 0.02, 0.12], [1, 1, 1], [Math.PI / 2, 0, -k * 0.35]);
      add(new T.ConeGeometry(0.02, 0.06, 8), clawM, toe, [0, 0.07, -0.015], [1, 1, 1], [0.6, 0, 0]);
    }
  }

  // accessories
  a.shades = new T.Group(); a.shades.position.set(0, 0.045, 0.285); a.head.add(a.shades);
  {
    const lensM = M('lens2', () => new T.MeshPhysicalMaterial({ color: '#07070c', metalness: 0.7, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, iridescence: 0.8, iridescenceIOR: 1.7, iridescenceThicknessRange: [200, 600] }));
    const ls = new T.Shape(); // aviator teardrop, outer edge at +x
    ls.moveTo(-0.07, 0.035); ls.bezierCurveTo(-0.02, 0.055, 0.06, 0.055, 0.085, 0.03);
    ls.bezierCurveTo(0.1, 0.0, 0.085, -0.05, 0.045, -0.065); ls.bezierCurveTo(0.0, -0.075, -0.06, -0.05, -0.075, -0.01);
    ls.bezierCurveTo(-0.08, 0.01, -0.078, 0.03, -0.07, 0.035);
    const bend = (geo, s) => { const pa = geo.attributes.position; for (let i = 0; i < pa.count; i++) { const wx = s * 0.1 + pa.getX(i) * s; pa.setZ(i, pa.getZ(i) - wx * wx * 0.9); } geo.computeVertexNormals(); };
    const pts = ls.getPoints(48);
    for (const s of [-1, 1]) {
      const side = new T.Group(); side.position.x = s * 0.1; side.scale.x = s; side.rotation.y = s * 0.12; a.shades.add(side);
      const lg = new T.ExtrudeGeometry(ls, { depth: 0.006, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.003, bevelSegments: 2, curveSegments: 24 });
      bend(lg, 1); add(lg, lensM, side);
      const curve = new T.CatmullRomCurve3(pts.map((q) => new T.Vector3(q.x, q.y, 0.007 - (0.1 + q.x) ** 2 * 0.9)), true);
      add(new T.TubeGeometry(curve, 96, 0.0055, 8, true), goldM, side);
      // temple arm back along the head
      const arm = new T.CatmullRomCurve3([new T.Vector3(0.095, 0.025, -0.06), new T.Vector3(0.13, 0.03, -0.14), new T.Vector3(0.15, 0.02, -0.28), new T.Vector3(0.14, -0.02, -0.36)]);
      add(new T.TubeGeometry(arm, 24, 0.006, 6), goldM, side);
    }
    for (const y of [0.035, 0.012]) add(new T.TubeGeometry(new T.QuadraticBezierCurve3(new T.Vector3(-0.03, y, -0.002), new T.Vector3(0, y + 0.012, 0.012), new T.Vector3(0.03, y, -0.002)), 12, 0.0045, 6), goldM, a.shades);
  }
  a.chain = new T.Group(); root.add(a.chain);
  {
    g.updateMatrixWorld(true);
    const rc = new T.Raycaster(), pts = [], NN = 48;
    for (let i = 0; i < NN; i++) { // drape: high at the back of the neck, low on the chest
      const ang = (i / NN) * Math.PI * 2, front = Math.max(0, Math.cos(ang)), y = 0.98 - 0.2 * front * front;
      const dir = new T.Vector3(Math.sin(ang), 0, Math.cos(ang));
      rc.set(new T.Vector3(0, y, 0).addScaledVector(dir, 1), dir.clone().negate());
      const hit = rc.intersectObject(bodyMesh, false)[0];
      pts.push(hit ? hit.point.addScaledVector(dir, 0.03) : new T.Vector3(0, y, 0).addScaledVector(dir, 0.3));
    }
    const curve = new T.CatmullRomCurve3(pts, true, 'centripetal'), L = 90;
    const linkG = new T.TorusGeometry(0.019, 0.0075, 8, 16), q = new T.Quaternion(), up = new T.Vector3(0, 0, 1);
    for (let i = 0; i < L; i++) {
      const u = i / L, p = curve.getPointAt(u), tg = curve.getTangentAt(u);
      const link = add(linkG, goldM, a.chain, [p.x, p.y, p.z], [1.35, 1, 0.75]);
      q.setFromUnitVectors(new T.Vector3(1, 0, 0), tg); link.quaternion.copy(q); link.rotateX(i % 2 ? 1.2 : -0.35);
    }
    const low = curve.getPointAt(0), pend = new T.Group(); pend.position.copy(low).add(new T.Vector3(0, -0.11, 0.02)); pend.rotation.x = -0.28; a.chain.add(pend); a.pendant = pend;
    add(new T.TorusGeometry(0.018, 0.006, 8, 16), goldM, pend, [0, 0.085, 0]); // bail
    const B = new T.Shape(); B.moveTo(0, 0); B.lineTo(0, 1); B.lineTo(0.5, 1); B.bezierCurveTo(0.8, 1, 0.8, 0.55, 0.52, 0.53); B.bezierCurveTo(0.88, 0.5, 0.88, 0, 0.52, 0); B.lineTo(0, 0);
    const h1 = new T.Path(); h1.moveTo(0.17, 0.62); h1.lineTo(0.45, 0.62); h1.bezierCurveTo(0.58, 0.62, 0.58, 0.85, 0.45, 0.85); h1.lineTo(0.17, 0.85); h1.lineTo(0.17, 0.62);
    const h2 = new T.Path(); h2.moveTo(0.17, 0.15); h2.lineTo(0.47, 0.15); h2.bezierCurveTo(0.65, 0.15, 0.65, 0.4, 0.47, 0.4); h2.lineTo(0.17, 0.4); h2.lineTo(0.17, 0.15);
    B.holes.push(h1, h2);
    const bg = new T.ExtrudeGeometry(B, { depth: 0.12, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.04, bevelSegments: 3, curveSegments: 12 });
    for (const x of [-0.1, 0.01]) add(bg, goldM, pend, [x, -0.07, 0], [0.13, 0.13, 0.13]);
    const dia = M('diamond', () => new T.MeshPhysicalMaterial({ color: '#ffffff', metalness: 0, roughness: 0, transmission: 1, ior: 2.4, thickness: 0.02, iridescence: 0.5, envMapIntensity: 3 }));
    for (let k = 0; k < 9; k++) add(new T.OctahedronGeometry(0.011, 0), dia, pend, [-0.11 + k * 0.0275, -0.085, 0.03], [1, 1, 0.6], [0, 0, Math.PI / 4]);
  }
  a.cap = new T.Group(); a.cap.position.set(0, 0.12, -0.02); a.cap.rotation.x = -0.2; a.head.add(a.cap);
  const capM = M('cap', () => new T.MeshStandardMaterial({ color: '#6a2cff', roughness: 0.75 }));
  add(new T.SphereGeometry(0.27, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), capM, a.cap, [0, 0, 0], [1, 0.8, 1.1]);
  add(new T.CylinderGeometry(0.2, 0.2, 0.02, 24, 1, false, 0, Math.PI), capM, a.cap, [0, 0, -0.22], [1, 1, 1.2], [0, Math.PI / 2, 0]);
  a.pick = add(new T.CylinderGeometry(0.007, 0.007, 0.3, 6), M('wood', () => new T.MeshStandardMaterial({ color: '#e7c98f' })), a.head, [0.09, -0.11, 0.38], [1, 1, 1], [0.2, 0, 1.25]);
  a.monocle = add(new T.TorusGeometry(0.068, 0.009, 8, 24), goldM, a.head, [0.12, 0.02, 0.29], [1, 1, 1], [0, 0.35, 0]);
  a.brows = [];
  // colourful boombox: candy body + teal stripe, chrome speaker rings, cassette deck, knobs, rainbow EQ
  a.boombox = new T.Group(); a.boombox.position.set(0.72, 0.6, 0.15); root.add(a.boombox);
  {
    const BB = a.boombox, chrome = M('chrome', () => new T.MeshStandardMaterial({ color: '#e8e8ef', metalness: 1, roughness: 0.12 }));
    const candy = M('candy', () => new T.MeshPhysicalMaterial({ color: '#ff2a55', roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05, sheen: 0.3 }));
    const teal = M('teal', () => new T.MeshPhysicalMaterial({ color: '#19d3c5', roughness: 0.25, clearcoat: 1 }));
    const cone = M('cone', () => new T.MeshStandardMaterial({ color: '#1a1a22', roughness: 0.6 }));
    const box = new T.Mesh(new T.BoxGeometry(0.64, 0.36, 0.2, 4, 4, 2), candy); { const p = box.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setY(i, y * (1 - 0.06 * (x / 0.32) ** 2)); } box.geometry.computeVertexNormals(); }
    box.castShadow = true; BB.add(box);
    add(new T.BoxGeometry(0.645, 0.05, 0.205), teal, BB, [0, -0.11, 0]);
    for (const s of [-1, 1]) {
      add(new T.CylinderGeometry(0.115, 0.115, 0.02, 32), cone, BB, [s * 0.18, -0.01, 0.1], [1, 1, 1], [Math.PI / 2, 0, 0]);
      add(new T.SphereGeometry(0.05, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), chrome, BB, [s * 0.18, -0.01, 0.105], [1, 1, 0.5], [Math.PI / 2, 0, 0]);
      add(new T.TorusGeometry(0.118, 0.014, 10, 32), chrome, BB, [s * 0.18, -0.01, 0.112]);
      add(new T.TorusGeometry(0.075, 0.006, 8, 28), M('ringC' + s, () => new T.MeshStandardMaterial({ color: s < 0 ? '#ffd23f' : '#7d3cff', emissive: s < 0 ? '#ffb000' : '#7d3cff', emissiveIntensity: 0.6 })), BB, [s * 0.18, -0.01, 0.114]);
    }
    add(new T.BoxGeometry(0.15, 0.09, 0.012), M('deck', () => new T.MeshPhysicalMaterial({ color: '#111', roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.85 })), BB, [0, 0.03, 0.104]);
    for (const s of [-1, 1]) add(new T.CylinderGeometry(0.016, 0.016, 0.01, 12), M('reel', () => new T.MeshStandardMaterial({ color: '#f2f2f2' })), BB, [s * 0.035, 0.03, 0.108], [1, 1, 1], [Math.PI / 2, 0, 0]);
    for (let k = 0; k < 4; k++) add(new T.CylinderGeometry(0.014, 0.014, 0.02, 12), chrome, BB, [-0.24 + k * 0.035, 0.15, 0.06]);
    a.eq = [];
    const rainbow = ['#ff3b3b', '#ff9f1c', '#ffe600', '#4cd137', '#00d2ff', '#7d3cff', '#ff4fd8'];
    for (let k = 0; k < 7; k++) a.eq.push(add(new T.BoxGeometry(0.012, 0.05, 0.006), M('eq' + k, () => new T.MeshStandardMaterial({ color: rainbow[k], emissive: rainbow[k], emissiveIntensity: 1.4 })), BB, [-0.04 + k * 0.014, 0.1, 0.103]));
    a.eq.forEach((b) => b.geometry.translate(0, 0.025, 0));
    add(new T.TorusGeometry(0.22, 0.02, 10, 28, Math.PI), chrome, BB, [0, 0.18, 0]);
  }
  for (const k of ['shades', 'chain', 'cap', 'pick', 'monocle', 'boombox']) a[k].visible = false;
  g.userData = a; return g;
}

// Realistic American white pelican: feathered body, S-curved neck, long bill + orange gular pouch, black primaries, webbed feet.
export function makePelican(T, mats) {
  const M = (k, f) => mats[k] ??= f();
  const featherM = M('featherM', () => new T.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0.75, sheen: 0.25, sheenRoughness: 0.6, sheenColor: new T.Color('#fff2dd'), side: T.DoubleSide }));
  const whiteM = M('pelWhite', () => new T.MeshStandardMaterial({ color: '#f4f1ea', roughness: 0.9 }));
  const billM = M('pelBill', () => new T.MeshPhysicalMaterial({ color: '#f7a23a', roughness: 0.35, clearcoat: 0.6 }));
  const pouchM = M('pelPouch', () => new T.MeshPhysicalMaterial({ color: '#ff8a3d', roughness: 0.3, clearcoat: 0.8, sheen: 0.5, sheenColor: new T.Color('#ffc080'), transparent: true, opacity: 0.92 }));
  const footM = M('pelFoot', () => new T.MeshStandardMaterial({ color: '#ff8a1e', roughness: 0.6 }));
  const blackF = M('pelBlack', () => new T.MeshStandardMaterial({ color: '#1b1b1e', roughness: 0.7, side: T.DoubleSide }));
  const add = (geo, mat, parent, p = [0, 0, 0], s = [1, 1, 1], r = [0, 0, 0]) => { const m = new T.Mesh(geo, mat); m.position.set(...p); m.scale.set(...s); m.rotation.set(...r); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const g = new T.Group(), a = {}; const tmp = new T.Color();
  // body (horizontal lathe), feather coat
  const prof = [[0, -0.55], [0.14, -0.5], [0.27, -0.32], [0.32, -0.05], [0.3, 0.2], [0.2, 0.42], [0, 0.5]].map(([x, y]) => new T.Vector2(x, y));
  const body = add(new T.LatheGeometry(prof, 32), whiteM, g, [0, 0.62, 0], [1, 1, 0.95], [Math.PI / 2 - 0.25, 0, 0]);
  const rAt = (y) => { for (let k = 1; k < prof.length; k++) if (y <= prof[k].y) { const p0 = prof[k - 1], p1 = prof[k], t = (y - p0.y) / (p1.y - p0.y); return p0.x + (p1.x - p0.x) * t; } return 0; };
  body.add(featherCoat(T, featherM, 700, (i) => {
    const row = Math.floor(i / 28), col = i % 28, y = 0.46 - row * 0.04, r = rAt(y); if (r < 0.05 || row > 25) return null;
    const ang = (col + (row % 2) * 0.5) / 28 * Math.PI * 2, dr = rAt(y - 0.01) - r;
    return { p: new T.Vector3(r * Math.sin(ang), y, r * Math.cos(ang)), n: new T.Vector3(Math.sin(ang), 0.2, Math.cos(ang)), down: new T.Vector3(dr * Math.sin(ang), -0.01, dr * Math.cos(ang)).normalize() };
  }, () => tmp.set('#f6f3ec').multiplyScalar(0.9 + Math.random() * 0.1).getHex(), 1.0));
  // S-curved neck
  const neckCurve = new T.CatmullRomCurve3([new T.Vector3(0, 0.85, 0.32), new T.Vector3(0, 1.05, 0.38), new T.Vector3(0, 1.18, 0.28), new T.Vector3(0, 1.3, 0.3)]);
  add(new T.TubeGeometry(neckCurve, 24, 0.085, 16), whiteM, g);
  a.head = new T.Group(); a.head.position.set(0, 1.36, 0.32); g.add(a.head);
  add(new T.SphereGeometry(0.12, 24, 16), whiteM, a.head, [0, 0, 0], [0.9, 1, 1.15]);
  add(new T.SphereGeometry(0.05, 12, 8), M('crest', () => new T.MeshStandardMaterial({ color: '#f6e7b0' })), a.head, [0, 0.1, -0.06], [1, 0.6, 1.4]);
  for (const s of [-1, 1]) {
    add(new T.TorusGeometry(0.026, 0.008, 8, 20), M('eyering', () => new T.MeshStandardMaterial({ color: '#ffb347' })), a.head, [s * 0.095, 0.03, 0.04], [1, 1, 1], [0, s * 1.3, 0]);
    add(new T.SphereGeometry(0.02, 12, 10), M('pelEye', () => new T.MeshPhysicalMaterial({ color: '#2a1a0a', clearcoat: 1, roughness: 0.1 })), a.head, [s * 0.1, 0.03, 0.04]);
  }
  // long bill: upper mandible + hooked nail, pouch beneath
  const billCurve = new T.CatmullRomCurve3([new T.Vector3(0, 0, 0.08), new T.Vector3(0, -0.02, 0.35), new T.Vector3(0, -0.05, 0.62), new T.Vector3(0, -0.09, 0.66)]);
  const bill = add(new T.TubeGeometry(billCurve, 30, 0.035, 10), billM, a.head, [0, -0.02, 0], [1.25, 0.6, 1]);
  add(new T.SphereGeometry(0.03, 12, 10), M('nail', () => new T.MeshStandardMaterial({ color: '#d9641a' })), a.head, [0, -0.1, 0.66], [1, 0.8, 1.2]);
  a.pouch = add(new T.SphereGeometry(0.12, 24, 16), pouchM, a.head, [0, -0.11, 0.36], [0.55, 0.55, 2.3]);
  // wings with black primaries
  a.wings = [-1, 1].map((s) => {
    const p = new T.Group(); p.position.set(s * 0.26, 0.78, 0.05); g.add(p);
    const inner = new T.Group(); inner.scale.x = s; p.add(inner);
    add(new T.SphereGeometry(0.22, 20, 14), whiteM, inner, [0.35, 0, 0], [1.8, 0.22, 1]);
    for (let i = 0; i < 6; i++) add(featherShape(T, 0.42, 0.1), blackF, inner, [0.68 + i * 0.03, 0, 0.12 - i * 0.07], [1, 1, 1], [Math.PI / 2, 0, -(i - 2) * 0.14]);
    return p;
  });
  // tail + legs + webbed feet
  for (let i = 0; i < 5; i++) add(featherShape(T, 0.22, 0.08), whiteM, g, [(i - 2) * 0.04, 0.6, -0.45], [1, 1, 1], [Math.PI / 2, Math.PI / 2 + (i - 2) * 0.15, 0]);
  for (const s of [-1, 1]) {
    add(new T.CylinderGeometry(0.03, 0.035, 0.3, 10), footM, g, [s * 0.13, 0.17, 0.05]);
    const web = new T.Shape(); web.moveTo(0, 0); web.lineTo(-0.07, 0.14); web.quadraticCurveTo(0, 0.1, 0.07, 0.14); web.lineTo(0, 0);
    add(new T.ExtrudeGeometry(web, { depth: 0.01, bevelEnabled: false }), footM, g, [s * 0.13, 0.02, 0.05], [1, 1, 1], [-Math.PI / 2, 0, 0]);
  }
  // delivery box dangling from the bill tip on a string
  a.box = new T.Group(); a.box.position.set(0, -0.12, 0.62); a.head.add(a.box);
  add(new T.CylinderGeometry(0.004, 0.004, 0.2, 4), M('string', () => new T.MeshStandardMaterial({ color: '#d8c49a' })), a.box, [0, -0.1, 0]);
  const crate = add(new T.BoxGeometry(0.3, 0.2, 0.22), M('crate', () => new T.MeshStandardMaterial({ color: '#c98f55', roughness: 0.85 })), a.box, [0, -0.3, 0]);
  add(new T.BoxGeometry(0.305, 0.03, 0.225), M('tape', () => new T.MeshStandardMaterial({ color: '#2ec4b6' })), crate);
  add(new T.BoxGeometry(0.03, 0.205, 0.225), M('tape', () => null), crate);
  g.userData = a; return g;
}

function shade(hex, amt) {
  const n = parseInt(hex.slice(1), 16), f = (v) => Math.max(0, Math.min(255, Math.round(v + (amt > 0 ? (255 - v) * amt : v * amt))));
  return '#' + [n >> 16, (n >> 8) & 255, n & 255].map((v) => f(v).toString(16).padStart(2, '0')).join('');
}
