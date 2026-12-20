// 3D stick man (toon-shaded): black tube limbs with rounded joints, cartoon eyes, red cloth scarf,
// optional heat-suit (glass helmet + tank), sunglasses, straw hat. Exactly 1 torso, 2 arms, 2 legs.
// Pose = 2D joint angles (profile plane XY, facing f = ±1) with left/right limbs separated in depth.
import { toon, outline } from './toon.js';
const CYL = (T) => new T.CylinderGeometry(1, 1, 1, 20, 1, true);
const SPH = (T) => new T.SphereGeometry(1, 24, 16);

export function makeStickMan(T, o = {}) {
  const g = new T.Group(); g.scale.setScalar(o.scale ?? 1); const st0 = {};
  const lw = o.lw ?? 0.045;
  const body = toon(T, '#2a2a31');
  const cyl = CYL(T), sph = SPH(T);
  const bones = {}, joints = [];
  const names = ['neck', 'torso', 'uaL', 'faL', 'uaR', 'faR', 'thL', 'shL', 'thR', 'shR'];
  for (const n of names) { const m = new T.Mesh(cyl, body); m.castShadow = true; bones[n] = m; g.add(m); outline(T, m, 0.3); }
  const joint = (r) => { const m = new T.Mesh(sph, body); m.castShadow = true; m.scale.setScalar(r); g.add(m); outline(T, m, 0.012 / r); joints.push(m); return m; };
  const J = { pelvis: joint(lw * 1.25), chest: joint(lw * 1.25), elL: joint(lw), elR: joint(lw), haL: joint(lw * 1.45), haR: joint(lw * 1.45), knL: joint(lw), knR: joint(lw), anL: joint(lw), anR: joint(lw), shL: joint(lw), shR: joint(lw), hpL: joint(lw), hpR: joint(lw) };
  const feet = [0, 1].map(() => { const m = new T.Mesh(sph, body); m.castShadow = true; g.add(m); outline(T, m, 0.2); const sole = new T.Mesh(sph, toon(T, '#f2f2f2')); sole.scale.set(1.04, 0.45, 1.04); sole.position.y = -0.55; m.add(sole); return m; });
  const thumb = new T.Mesh(cyl, body); g.add(thumb); const thumbTip = joint(lw * 0.9);
  // head
  const head = new T.Group(); head.rotation.order = 'ZYX'; g.add(head);
  const skull = new T.Mesh(sph, body); skull.scale.setScalar(0.23); skull.castShadow = true; head.add(skull); outline(T, skull, 0.06);
  const white = new T.MeshBasicMaterial({ color: '#ffffff' });
  const pupilM = new T.MeshBasicMaterial({ color: '#0b0b0b' });
  const eyes = [-1, 1].map((s) => {
    const e = new T.Group(); e.position.set(s * 0.085, 0.045, 0.185); head.add(e);
    const ball = new T.Mesh(sph, white); ball.scale.set(0.068, 0.082, 0.045); e.add(ball);
    const pu = new T.Mesh(sph, pupilM); pu.scale.set(0.032, 0.04, 0.02); pu.position.z = 0.038; e.add(pu);
    const gl = new T.Mesh(sph, white); gl.scale.setScalar(0.011); gl.position.set(0.012, 0.018, 0.056); e.add(gl);
    return { e, pu, gl };
  });
  const brows = [-1, 1].map((s) => { const b = new T.Mesh(new T.CapsuleGeometry(0.012, 0.07, 4, 8), white); b.rotation.z = Math.PI / 2; b.position.set(s * 0.085, 0.15, 0.17); head.add(b); return b; });
  const mouthG = (arc) => new T.TorusGeometry(0.065, 0.014, 8, 28, arc);
  const mouths = {
    smile: new T.Mesh(mouthG(Math.PI * 0.8), white), worry: new T.Mesh(mouthG(Math.PI * 0.7), white),
    o: new T.Mesh(new T.TorusGeometry(0.035, 0.014, 8, 20), white), flat: new T.Mesh(new T.CapsuleGeometry(0.013, 0.08, 4, 8), white),
  };
  mouths.smile.rotation.z = Math.PI + Math.PI * 0.1; mouths.smile.position.set(0, -0.02, 0.2);
  mouths.worry.rotation.z = Math.PI * 0.15; mouths.worry.position.set(0, -0.13, 0.212);
  mouths.o.position.set(0, -0.1, 0.205); mouths.flat.rotation.z = Math.PI / 2; mouths.flat.position.set(0, -0.1, 0.205);
  // expressive extras (L9): scream (open mouth + tongue), grin (D mouth + teeth), disgust (wavy), blush, pupil size
  const scream = new T.Group(); { const hole = new T.Mesh(sph, new T.MeshBasicMaterial({ color: '#1a0508' })); hole.scale.set(0.07, 0.085, 0.02); scream.add(hole);
    const rim = new T.Mesh(new T.TorusGeometry(1, 0.17, 8, 28), white); rim.scale.set(0.07, 0.085, 0.07); scream.add(rim);
    const tongue = new T.Mesh(sph, new T.MeshBasicMaterial({ color: '#ff5a6a' })); tongue.scale.set(0.045, 0.03, 0.02); tongue.position.set(0, -0.045, 0.005); scream.add(tongue); }
  scream.position.set(0, -0.11, 0.2); mouths.scream = scream;
  const grin = new T.Group(); { const sh = new T.Shape(); sh.moveTo(-0.08, 0); sh.lineTo(0.08, 0); sh.absarc(0, 0, 0.08, 0, -Math.PI, true); const gm2 = new T.Mesh(new T.ShapeGeometry(sh, 16), white); grin.add(gm2);
    const tg = new T.Mesh(new T.CircleGeometry(0.035, 16, Math.PI, Math.PI), new T.MeshBasicMaterial({ color: '#ff5a6a' })); tg.position.set(0, -0.045, 0.002); grin.add(tg);
    const ln = new T.Mesh(new T.PlaneGeometry(0.15, 0.008), new T.MeshBasicMaterial({ color: '#2a2a31' })); ln.position.set(0, -0.022, 0.003); grin.add(ln); }
  grin.position.set(0, -0.06, 0.212); mouths.grin = grin;
  { const pts = []; for (let i = 0; i <= 16; i++) { const u = i / 16; pts.push(new T.Vector3((u - 0.5) * 0.15, Math.sin(u * Math.PI * 3) * 0.014, 0)); } mouths.disgust = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 32, 0.012, 6), white); mouths.disgust.position.set(0, -0.11, 0.205); }
  Object.values(mouths).forEach((m) => head.add(m));
  const det = !!o.detail, lids = [], bags = [];
  if (det) {
    const ew = new T.MeshBasicMaterial({ color: o.eyeWhite ?? '#f3efe6' }), iris = new T.MeshBasicMaterial({ color: o.iris ?? '#6b4a2e' }), cap = new T.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2);
    eyes.forEach(({ e, pu, gl }) => { const ball = e.children[0]; ball.material = ew; ball.scale.set(0.062, 0.072, 0.042); pu.material = iris;
      const pp = new T.Mesh(sph, pupilM); pp.scale.set(0.5, 0.5, 0.6); pp.position.z = 0.55; pu.add(pp);
      const g2 = new T.Mesh(sph, white); g2.scale.setScalar(0.006); g2.position.set(-0.012, -0.012, 0.058); e.add(g2); e.userData.g2 = g2;
      const lid = new T.Mesh(cap, body); lid.scale.set(0.069, 0.079, 0.052); lid.castShadow = false; e.add(lid); outline(T, lid, 0.16); lids.push(lid); });
    const bagM = new T.MeshBasicMaterial({ color: o.lineColor ?? '#ffffff', transparent: true, opacity: 0.55 });
    [-1, 1].forEach((s) => { const b = new T.Mesh(new T.TorusGeometry(0.05, 0.0045, 6, 18, Math.PI * 0.55), bagM); b.position.set(s * 0.085, -0.035, 0.205); b.rotation.set(-0.15, s * 0.35, Math.PI + Math.PI * 0.225); head.add(b); bags.push(b); });
    // curved, tapered brows (built along y so the pose code's rotation.z = PI/2 lays them flat)
    const browGeo = (() => { const pts = []; for (let i = 0; i <= 12; i++) { const u = i / 12 - 0.5; pts.push(new T.Vector3(0.012 * (1 - 4 * u * u), u * 0.095, 0)); } const g = new T.TubeGeometry(new T.CatmullRomCurve3(pts), 24, 0.013, 8); const pa = g.attributes.position;
      for (let i = 0; i < pa.count; i++) { const y = pa.getY(i), k = 1 - 0.55 * Math.abs(y) / 0.05; const cx = 0.012 * (1 - 4 * (y / 0.095) ** 2); pa.setX(i, cx + (pa.getX(i) - cx) * k); pa.setZ(i, pa.getZ(i) * k); } g.computeVertexNormals(); return g; })();
    head.children.forEach((c) => { if (c.geometry?.type === 'CapsuleGeometry' && c !== mouths.flat) c.geometry = browGeo; });
    const nose = new T.Mesh(sph, body); nose.scale.set(0.026, 0.034, 0.03); nose.position.set(0, -0.035, 0.222); head.add(nose); outline(T, nose, 0.12); st0.nose = nose;
    const tooth = new T.MeshBasicMaterial({ color: '#f6f3ea' });
    const t1 = new T.Mesh(new T.BoxGeometry(0.1, 0.022, 0.01), tooth); t1.position.set(0, 0.055, 0.012); mouths.scream.add(t1);
    const t2 = new T.Mesh(new T.BoxGeometry(0.075, 0.016, 0.01), tooth); t2.position.set(0, -0.06, 0.012); mouths.scream.add(t2);
    const t3 = new T.Mesh(new T.BoxGeometry(0.13, 0.02, 0.006), tooth); t3.position.set(0, -0.011, 0.004); mouths.grin.add(t3);
    // flat = slight frown arc; smile gets dimple corners
    mouths.flat.geometry = new T.TorusGeometry(0.09, 0.012, 8, 24, Math.PI * 0.32); mouths.flat.rotation.set(0, 0, Math.PI * 0.34); mouths.flat.position.set(0, -0.19, 0.198);
    for (const s of [-1, 1]) { const d = new T.Mesh(new T.CapsuleGeometry(0.008, 0.02, 3, 6), white); d.position.set(s * 0.066, -0.03, 0.005); d.rotation.z = s * 0.9; mouths.smile.add(d); }
  }
  const blushM = new T.MeshBasicMaterial({ color: '#ff7a9a', transparent: true, opacity: 0.75 });
  const blush = [-1, 1].map((s) => { const b = new T.Mesh(new T.CircleGeometry(0.035, 16), blushM); b.scale.y = 0.6; b.position.set(s * 0.14, -0.04, 0.195); b.rotation.y = s * 0.55; head.add(b); return b; });
  // sweat drops
  const dropM = toon(T, '#7fd0ff');
  const sweat = [-1, 1].map((s) => { const d = new T.Mesh(sph, dropM); d.scale.set(0.035, 0.05, 0.035); head.add(d); d.userData.s = s; return d; });
  // heat suit: glass helmet + collar + tank
  const helmet = new T.Group(); head.add(helmet);
  const glass = new T.Mesh(new T.SphereGeometry(0.36, 40, 28), new T.MeshBasicMaterial({ color: '#cfefff', transparent: true, opacity: 0.25, depthWrite: false }));
  const steel = toon(T, '#c3ccd6');
  const collar = new T.Mesh(new T.TorusGeometry(0.2, 0.05, 14, 40), steel); collar.rotation.x = Math.PI / 2; collar.position.y = -0.3;
  const hrim = new T.Mesh(new T.TorusGeometry(0.36, 0.012, 8, 64), new T.MeshBasicMaterial({ color: '#111' })); const glint = new T.Mesh(new T.TorusGeometry(0.29, 0.018, 8, 24, 1.0), new T.MeshBasicMaterial({ color: '#ffffff' })); glint.position.z = 0.2; glint.rotation.z = 1.9;
  helmet.add(glass, collar, hrim, glint);
  const tank = new T.Group(); g.add(tank);
  const tb = new T.Mesh(new T.CapsuleGeometry(0.1, 0.26, 6, 16), steel); tb.castShadow = true;
  const led = new T.Mesh(sph, new T.MeshBasicMaterial({ color: '#ff3b3b' })); led.scale.setScalar(0.025); led.position.set(0, 0.12, 0.09);
  tank.add(tb, led);
  // accessories
  let glasses = null, hat = null;
  if (o.glasses) {
    glasses = new T.Group(); head.add(glasses);
    const lens = toon(T, '#16161a');
    for (const s of [-1, 1]) { const l = new T.Mesh(sph, lens); l.scale.set(0.085, 0.065, 0.03); l.position.set(s * 0.09, 0.045, 0.215); glasses.add(l); }
    const br = new T.Mesh(new T.CapsuleGeometry(0.01, 0.06, 4, 8), lens); br.rotation.z = Math.PI / 2; br.position.set(0, 0.06, 0.225); glasses.add(br);
  }
  if (o.hat) {
    hat = new T.Group(); hat.position.y = 0.17; head.add(hat);
    const straw = toon(T, '#f5cf6a');
    const brim = new T.Mesh(new T.CylinderGeometry(0.42, 0.42, 0.02, 40), straw); brim.castShadow = true;
    const crown = new T.Mesh(new T.CylinderGeometry(0.2, 0.23, 0.17, 32), straw); crown.position.y = 0.09; crown.castShadow = true;
    const band = new T.Mesh(new T.CylinderGeometry(0.232, 0.232, 0.05, 32, 1, true), toon(T, '#e63946')); band.position.y = 0.035;
    hat.add(brim, crown, band); hat.rotation.z = 0.12;
  }
  // scarf: cloth ribbon (two tails) with knot
  let scarf = null;
  if (o.scarf !== false) {
    const sc = document.createElement('canvas'); sc.width = 64; sc.height = 256; const sg = sc.getContext('2d'); sg.fillStyle = '#ff2e3f'; sg.fillRect(0, 0, 64, 256);
    for (let i = 0; i < 6; i++) { sg.fillStyle = i % 2 ? '#ffffff' : '#b3121f'; sg.fillRect(0, 30 + i * 36, 64, 12); } for (let x = 0; x < 64; x += 8) { sg.fillStyle = '#b3121f'; sg.fillRect(x, 244, 4, 12); }
    const stx = new T.CanvasTexture(sc); stx.colorSpace = T.SRGBColorSpace;
    const cloth = toon(T, '#ffffff', { side: T.DoubleSide, map: stx });
    const N = 14, mk = () => { const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(new Float32Array((N + 1) * 2 * 3), 3)); const uv = new Float32Array((N + 1) * 4); for (let i = 0; i <= N; i++) uv.set([0, 1 - i / N, 1, 1 - i / N], i * 4); geo.setAttribute('uv', new T.BufferAttribute(uv, 2)); const idx = []; for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(idx); const m = new T.Mesh(geo, cloth); m.castShadow = true; m.frustumCulled = false; g.add(m); return m; };
    const knot = new T.Mesh(new T.TorusGeometry(0.075, 0.04, 12, 28), cloth); knot.castShadow = true; g.add(knot);
    scarf = { N, tails: [mk(), mk()], knot };
  }

  const st = { o, g, head, eyes, mouths, sweat, helmet, tank, glasses, hat, scarf, lids, bags, nose: st0.nose, brows };
  const v3 = new T.Vector3(), up = new T.Vector3(0, 1, 0);
  function bone(m, a, b, r) {
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2]; const L = Math.hypot(dx, dy, dz);
    m.visible = L > 1e-4; if (!m.visible) return;
    m.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); m.scale.set(r, L, r);
    m.quaternion.setFromUnitVectors(up, v3.set(dx / L, dy / L, dz / L));
  }
  // p: {x,y,z,rot,f,lean,aL,aR,lL,lR,face,look,wind,flutter,sag,sweat,thumb,helmet,glassesUp,tilt,yaw,twist,hip,roll,turn,cock}  (arm [swing,elbow,abUp,abFore], leg [swing,knee,spread])
  st.pose = (p, t = 0) => {
    const f = p.f ?? 1, lean = p.lean ?? 0, rot = p.rot ?? 0, cr = Math.cos(rot), sr = Math.sin(rot);
    const cl = Math.cos(-lean * f), sl = Math.sin(-lean * f);
    // twist: shoulders turn about the spine (counter-swing); hip: pelvis turn; roll: upper-body side bend (weight shift)
    const tw = p.twist ?? 0, ct = Math.cos(tw), stw = Math.sin(tw), hp = p.hip ?? 0, ch = Math.cos(hp), shp = Math.sin(hp), ro = p.roll ?? 0, cro = Math.cos(ro), sro = Math.sin(ro);
    const TW = ([x, y, z]) => [x * ct - z * stw * f, y, z * ct + x * stw * f], HP = ([x, y, z]) => [x * ch - z * shp * f, y, z * ch + x * shp * f], RO = ([x, y, z]) => [x, y * cro - z * sro, z * cro + y * sro];
    const R = ([x, y, z]) => [x * cr - y * sr, x * sr + y * cr, z];
    const RL = ([x, y, z]) => [x * cl - y * sl, x * sl + y * cl, z];
    const TU = (q) => R(RL(q)), TL = (q) => R(q);
    const dir = (a) => [f * Math.sin(a), -Math.cos(a)];
    const step = (q, a, l) => { const d = dir(a); return [q[0] + d[0] * l, q[1] + d[1] * l, q[2]]; };
    // 3D limb step: a = swing angle in the body plane, ab = abduction out to the side (side = -1 left, +1 right); ab=0 matches step()
    const step3 = (q, a, ab, side, l) => { if (!ab) return step(q, a, l); const c = Math.cos(ab); return [q[0] + f * Math.sin(a) * c * l, q[1] - Math.cos(a) * c * l, q[2] + side * Math.sin(ab) * l]; };
    const pel = [0, 0, 0], chest = [0, 0.6, 0], headC = [0, 0.6 + 0.07 + 0.23, 0];
    // arm a = [swing, elbow, abUpper, abFore(absolute, defaults to abUpper)]; leg a = [swing, knee, spread]
    const arm = (a, z) => { const sd = Math.sign(z); const s = [0, 0.56, z]; const e = step3(s, a[0], a[2] ?? 0, sd, 0.31); const h = step3(e, a[0] + (a[1] ?? 0), a[3] ?? a[2] ?? 0, sd, 0.3); return [s, e, h]; };
    const leg = (a, z) => { const sd = Math.sign(z); const h = [0, 0, z]; const k = step3(h, a[0], a[2] ?? 0, sd, 0.42); const an = step3(k, a[0] - (a[1] ?? 0), a[2] ?? 0, sd, 0.42); return [h, k, an]; };
    const TUA = (q) => TU(RO(TW(q)));
    const [sL, eL, hL] = arm(p.aL ?? [0.18, 0.25], -0.09).map(TUA), [sR, eR, hR] = arm(p.aR ?? [-0.12, 0.2], 0.09).map(TUA);
    const [pL, kL, aL] = leg(p.lL ?? [0.1, 0.06], -0.07).map((q) => TL(HP(q))), [pR, kR, aR] = leg(p.lR ?? [-0.1, 0.06], 0.07).map((q) => TL(HP(q)));
    const c = TU(RO(chest));
    bone(bones.torso, pel, c, lw * 1.25); bone(bones.neck, c, TU(RO([0, 0.74, 0])), lw);
    bone(bones.uaL, sL, eL, lw); bone(bones.faL, eL, hL, lw); bone(bones.uaR, sR, eR, lw); bone(bones.faR, eR, hR, lw);
    bone(bones.thL, pL, kL, lw); bone(bones.shL, kL, aL, lw); bone(bones.thR, pR, kR, lw); bone(bones.shR, kR, aR, lw);
    const put = (m, q) => m.position.set(q[0], q[1], q[2]);
    put(J.pelvis, pel); put(J.chest, c); put(J.elL, eL); put(J.elR, eR); put(J.haL, hL); put(J.haR, hR); put(J.knL, kL); put(J.knR, kR);
    put(J.anL, aL); put(J.anR, aR); put(J.shL, sL); put(J.shR, sR); put(J.hpL, pL); put(J.hpR, pR);
    // feet: small elongated ovals pointing forward along the shin's perpendicular
    [[aL, kL], [aR, kR]].forEach(([an, kn], i) => { const m = feet[i]; let sx = an[0] - kn[0], sy = an[1] - kn[1]; const L = Math.hypot(sx, sy) || 1; sx /= L; sy /= L;
      const px = f > 0 ? -sy : sy, py = f > 0 ? sx : -sx; const ang = Math.atan2(py, px);
      m.position.set(an[0] + px * 0.055, an[1] + py * 0.055, an[2]); m.rotation.set(0, 0, ang); m.scale.set(0.095, lw * 1.15, lw * 1.35); });
    // thumbs-up
    thumb.visible = thumbTip.visible = !!p.thumb;
    if (p.thumb) { const u = R(RL([0, 1, 0])); const tip = [hR[0] + u[0] * 0.1, hR[1] + u[1] * 0.1, hR[2] + 0.03]; bone(thumb, hR, tip, lw * 0.8); put(thumbTip, tip); }
    st.hands = { L: hL, R: hR };
    // head
    const hc = TU(RO(headC)); head.position.set(hc[0], hc[1], hc[2]);
    head.rotation.set(-ro * 0.6 + (p.cock ?? 0), (p.yaw ?? f * 0.45) + (p.turn ?? 0), rot - lean * f + (p.tilt ?? 0));
    const lk = p.look ?? [0, 0];
    const face = p.face ?? 'smile';
    // alive: auto-blink, tiny pupil darts, shocked pupils shrink, worried eyes tilt
    const seed = (o.seed ?? 0) * 1.7, ph = (t + seed) % 3.4, bl = p.blink ?? (ph < 0.14 ? Math.sin(ph / 0.14 * Math.PI) : 0);
    const dart = [Math.sin(Math.floor((t + seed) * 1.3) * 12.9) * 0.25, Math.sin(Math.floor((t + seed) * 1.3) * 7.3) * 0.15];
    const pz = face === 'o' || face === 'scream' ? 0.62 : face === 'worry' ? 0.9 : 1.0;
    eyes.forEach(({ e, pu, gl }, i) => { const lx = lk[0] + dart[0] * 0.4, ly = lk[1] + dart[1] * 0.4; pu.position.set(lx * 0.022, ly * 0.026, 0.038); pu.scale.set(0.032 * pz, 0.04 * pz, 0.02); gl.position.set(0.012 + lx * 0.02, 0.018 + ly * 0.02, 0.056);
      if (det) { e.scale.set(1, 1, 1); const open = p.lid ?? ({ smile: -0.85, grin: -0.5, worry: -1.15, o: -1.3, scream: -1.35, flat: -0.3, disgust: -0.15 }[face] ?? -0.8); lids[i].rotation.set(open + (0.55 - open) * bl, 0, 0); }
      else e.scale.set(1, Math.max(0.08, 1 - bl) * (face === 'disgust' ? 0.55 : face === 'grin' ? 0.85 : 1), 1);
      e.rotation.z = face === 'worry' ? (i ? -0.18 : 0.18) : face === 'disgust' ? (i ? 0.25 : -0.25) : 0; if (e.userData.g2) e.userData.g2.position.set(-0.012 + lx * 0.02, -0.012 + ly * 0.02, 0.058); });
    bags.forEach((b) => (b.visible = false)); // under-eye arcs read as closed eyes on the toon head
    blush.forEach((b) => (b.visible = face === 'smile' || face === 'grin' || !!p.blush));
    const wob = 1 + Math.sin(t * 17) * 0.07; if (face === 'scream') mouths.scream.scale.set(1 / wob, wob, 1); if (face === 'o') mouths.o.scale.set(wob, 1 / wob, 1);
    if (face === 'disgust') mouths.disgust.position.x = Math.sin(t * 6) * 0.01;
    for (const [k, m] of Object.entries(mouths)) m.visible = k === face;
    const bounce = Math.max(0, Math.sin(t * 2.6 + seed)) ** 6 * 0.012;
    const browY = (face === 'o' || face === 'scream' ? 0.18 : face === 'worry' ? 0.16 : face === 'disgust' ? 0.135 : 0.15) + bounce, browR = face === 'worry' || face === 'scream' ? 0.3 : face === 'disgust' ? -0.35 : face === 'smile' || face === 'grin' ? -0.08 : 0;
    brows.forEach((b, i) => { b.position.y = browY; b.rotation.z = Math.PI / 2 + (i ? -browR : browR); b.visible = !glasses || p.glassesUp; });
    sweat.forEach((d, i) => { d.visible = !!p.sweat; const ph = (t * 1.3 + i * 0.5) % 1; d.position.set(d.userData.s * 0.25, 0.12 - ph * 0.3, 0.1); d.scale.set(0.035 * (1 - ph * 0.3), 0.05 * (1 - ph * 0.3), 0.035); });
    helmet.visible = tank.visible = !!p.helmet;
    if (p.helmet) { const tp = TU([-0.16 * f, 0.36, 0]); tank.position.set(tp[0], tp[1], tp[2]); tank.rotation.set(0, 0, rot - lean * f); }
    if (glasses) glasses.position.y = p.glassesUp ? 0.13 : 0;
    g.position.set(p.x ?? 0, p.y ?? 0, p.z ?? 0);
    if (scarf) clothScarf(st, TU([0, 0.62, 0]), p, t);
  };
  return st;
}

export function clothScarf(st, neck, p, t) {
  const { N, tails, knot } = st.scarf;
  const w = p.wind ?? [-1, 0.15, 0], fl = p.flutter ?? 1, sag = p.sag ?? 0.15;
  const wl = Math.hypot(w[0], w[1], w[2] ?? 0) || 1; const wd = [w[0] / wl, w[1] / wl, (w[2] ?? 0) / wl];
  const perp = [-wd[1], wd[0], 0];
  knot.position.set(neck[0], neck[1], neck[2]); knot.rotation.set(Math.PI / 2, 0, 0);
  tails.forEach((m, ti) => {
    const seg = ti ? 0.055 : 0.07, phase = ti * 1.7, zoff = ti ? -0.05 : 0.05;
    const pts = [[neck[0], neck[1], neck[2] + zoff]];
    for (let i = 1; i <= N; i++) {
      const k = i / N; const wave = (Math.sin(t * 13 + phase - i * 0.8) * 0.06 + Math.sin(t * 7.3 + phase - i * 0.45) * 0.035) * fl * k;
      const d = [wd[0] + perp[0] * wave * 6, wd[1] + perp[1] * wave * 6 - sag * k, wd[2] + Math.sin(t * 9 + i * 0.6 + phase) * 0.25 * fl * k];
      const dl = Math.hypot(...d); const q = pts[i - 1]; pts.push([q[0] + d[0] / dl * seg, q[1] + d[1] / dl * seg, q[2] + d[2] / dl * seg]);
    }
    const a = m.geometry.attributes.position;
    for (let i = 0; i <= N; i++) {
      const q = pts[i], hw = 0.05 * (1 - 0.2 * i / N); const tw = Math.sin(t * 6 + i * 0.5 + phase) * 0.6 * fl * (i / N);
      // ribbon width faces the camera (perpendicular to the wind in XY), twisting with flutter
      const ox = perp[0] * Math.cos(tw) * hw, oy = perp[1] * Math.cos(tw) * hw, oz = Math.sin(tw) * hw;
      a.setXYZ(i * 2, q[0] - ox, q[1] - oy, q[2] - oz); a.setXYZ(i * 2 + 1, q[0] + ox, q[1] + oy, q[2] + oz);
    }
    a.needsUpdate = true; m.geometry.computeVertexNormals(); m.geometry.computeBoundingSphere();
  });
}

export const POSE = {
  stand: { lean: 0, aL: [0.18, 0.25], aR: [-0.12, 0.2], lL: [0.1, 0.06], lR: [-0.1, 0.06] },
  peek: { lean: 0.5, aL: [-0.55, 0.35], aR: [-0.3, 0.3], lL: [0.16, 0.1], lR: [-0.2, 0.15] },
  crouch: { lean: 0.45, aL: [-0.9, 0.2], aR: [-1.1, 0.3], lL: [1.2, 2.0], lR: [1.0, 1.9] },
  jump: { lean: 0.05, aL: [2.9, 0.1], aR: [2.75, 0.15], lL: [0.12, 0.25], lR: [-0.05, 0.1] },
  pencil: { lean: 0, aL: [2.95, 0.05], aR: [3.05, 0.05], lL: [0.03, 0], lR: [-0.03, 0] },
  float: { lean: 0, aL: [1.9, 0.5], aR: [-1.9, -0.5], lL: [0.55, 0.3], lR: [-0.55, -0.3] },
  hang: { lean: 0, aL: [-2.18, 0], aR: [2.18, 0], lL: [0.12, 0.2], lR: [-0.08, 0.1] },
  sit: { lean: -0.35, aL: [2.7, 2.3], aR: [1.0, 1.2], lL: [1.5, 1.45], lR: [1.35, 1.35] },
};
export function mixPose(a, b, k) {
  const lerp = (x, y) => x + (y - x) * k;
  const o = { ...a, ...(k > 0.5 ? b : {}) };
  for (const key of ['lean', 'x', 'y', 'z', 'rot', 'tilt', 'yaw', 'flutter', 'sag', 'twist', 'hip', 'roll', 'turn', 'cock']) if (key in a || key in b) o[key] = lerp(a[key] ?? 0, b[key] ?? 0);
  // limb arrays may differ in length (abduction terms): a missing abFore follows abUpper, other gaps read as 0
  const at = (arr, i) => arr[i] ?? (i === 3 ? arr[2] ?? 0 : 0);
  for (const key of ['aL', 'aR', 'lL', 'lR', 'look', 'wind']) if (a[key] && b[key]) { const n = Math.max(a[key].length, b[key].length); o[key] = Array.from({ length: n }, (_, i) => lerp(at(a[key], i), at(b[key], i))); }
  return o;
}
