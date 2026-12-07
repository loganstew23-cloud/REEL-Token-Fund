// Toon pigeon (from "The Day Keeps Restarting"): plump lathe body, iridescent neck, head with cere + beak, orange-ring eyes
// with blinking lids, two-bar wings that fold or flap, fanned tail, pink feet. Faces +x; ~0.32 long at scale 1.
//   const p = makePigeon(T); scene.add(p.g); p.pose(t, { flap: 0..1, bob: 0..1, peck: 0..1, puff: 0..1, look: [x, y], walk: 0..1, blink })
import { toon, outline } from './toon.js';

export function makePigeon(T, o = {}) {
  const g = new T.Group(), root = new T.Group(); g.add(root); g.scale.setScalar(o.scale ?? 1);
  const grey = toon(T, o.body ?? '#9aa3b4'), dark = toon(T, '#5f6676'), light = toon(T, '#c9cfda'), pink = toon(T, '#e07a8a'), beakM = toon(T, '#2b2a2e'), cere = toon(T, '#f3efe8');
  const neckTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d'); const gr = x.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#8e98aa'); gr.addColorStop(0.35, '#5fb08a'); gr.addColorStop(0.6, '#9a6ab8'); gr.addColorStop(1, '#8e98aa'); x.fillStyle = gr; x.fillRect(0, 0, 64, 256); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; })();
  const ink = (m, w = 0.006) => { outline(T, m, w); m.castShadow = true; return m; };
  // body: lathe along +x (breast round, tapering to the tail)
  const prof = [[0, 0.13], [0.06, 0.125], [0.1, 0.105], [0.115, 0.07], [0.11, 0.02], [0.095, -0.04], [0.07, -0.09], [0.04, -0.13], [0, -0.155]].map(([r, y]) => new T.Vector2(r, y));
  const bodyGeo = new T.LatheGeometry(prof, 24).rotateZ(-Math.PI / 2); const body = ink(new T.Mesh(bodyGeo, grey)); body.scale.set(1.05, 0.95, 1); root.add(body);
  const breast = ink(new T.Mesh(new T.SphereGeometry(0.092, 20, 14), toon(T, '#ffffff', { map: neckTex }))); breast.position.set(0.085, 0.045, 0); breast.scale.set(0.9, 1.05, 0.95); root.add(breast);
  // head
  const head = new T.Group(); head.position.set(0.12, 0.13, 0); root.add(head);
  const skull = ink(new T.Mesh(new T.SphereGeometry(0.06, 20, 14), grey)); skull.scale.set(1.1, 1, 0.95); head.add(skull);
  const c1 = ink(new T.Mesh(new T.SphereGeometry(0.014, 10, 8), cere), 0.003); c1.position.set(0.058, 0.004, 0); c1.scale.set(1.3, 0.8, 1.2); head.add(c1);
  const beak = ink(new T.Mesh(new T.ConeGeometry(0.012, 0.05, 10).rotateZ(-Math.PI / 2), beakM), 0.003); beak.position.set(0.082, -0.008, 0); head.add(beak);
  const eyes = [-1, 1].map((s) => { const e = new T.Group(); e.position.set(0.03, 0.018, s * 0.048); head.add(e);
    const ring = new T.Mesh(new T.SphereGeometry(0.017, 14, 10), toon(T, '#ff8a1e', { emissive: '#7a2a00', emissiveIntensity: 0.25 })); ring.scale.z = 0.5; e.add(ring);
    const pu = new T.Mesh(new T.SphereGeometry(0.0085, 10, 8), new T.MeshBasicMaterial({ color: '#0a0a0a' })); pu.position.z = s * 0.006; e.add(pu);
    const gl = new T.Mesh(new T.SphereGeometry(0.003, 6, 4), new T.MeshBasicMaterial({ color: '#ffffff' })); gl.position.set(0.004, 0.004, s * 0.0095); e.add(gl);
    const lid = new T.Mesh(new T.SphereGeometry(0.0185, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), grey); lid.scale.z = 0.55; e.add(lid); return { e, pu, lid, s }; });
  // wings: feather-fan shapes with two dark bars + dark primaries, pivot at the shoulder
  const wingGeo = (() => { const s = new T.Shape(); s.moveTo(0, 0); s.bezierCurveTo(0.04, 0.03, 0.02, 0.05, -0.04, 0.045); for (let i = 0; i < 6; i++) { const x = -0.07 - i * 0.032; s.lineTo(x, 0.04 - i * 0.004); s.quadraticCurveTo(x - 0.02, 0.035 - i * 0.004, x - 0.012, 0.022 - i * 0.004); }
    s.lineTo(-0.27, -0.005); s.quadraticCurveTo(-0.14, -0.03, 0, -0.02); s.lineTo(0, 0); return new T.ShapeGeometry(s, 8); })();
  const wingTex = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#a3abbb'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#343842'; x.fillRect(0, 0, 70, 64); x.fillStyle = '#4c5260'; x.fillRect(110, 0, 14, 64); x.fillRect(145, 0, 14, 64); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; })();
  { const uv = wingGeo.attributes.uv, p = wingGeo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (p.getX(i) + 0.29) / 0.32, (p.getY(i) + 0.03) / 0.08); }
  const wM = toon(T, '#ffffff', { map: wingTex, side: T.DoubleSide });
  const wings = [-1, 1].map((s) => { const piv = new T.Group(); piv.position.set(0.06, 0.08, s * 0.08); root.add(piv); const w = new T.Mesh(wingGeo, wM); w.castShadow = true; outline(T, w, 0.004); w.scale.z = s; piv.add(w); return { piv, w, s }; });
  // tail fan
  const tail = new T.Group(); tail.position.set(-0.14, 0.02, 0); root.add(tail);
  for (let i = 0; i < 5; i++) { const f = ink(new T.Mesh(new T.BoxGeometry(0.11, 0.008, 0.03), i === 2 ? dark : grey), 0.003); f.position.set(-0.05, 0, (i - 2) * 0.016); f.rotation.y = (i - 2) * 0.12; tail.add(f);
    const tip = new T.Mesh(new T.BoxGeometry(0.025, 0.01, 0.03), toon(T, '#2c3038')); tip.position.set(-0.1, 0, (i - 2) * 0.016 - (i - 2) * 0.006); tail.add(tip); }
  // legs + toes
  const legs = [-1, 1].map((s) => { const L = new T.Group(); L.position.set(0.02, -0.06, s * 0.035); root.add(L);
    const shin = new T.Mesh(new T.CylinderGeometry(0.006, 0.007, 0.06, 6).translate(0, -0.03, 0), pink); L.add(shin);
    for (const a of [-0.5, 0, 0.5, Math.PI]) { const toe = new T.Mesh(new T.CylinderGeometry(0.004, 0.004, a === Math.PI ? 0.022 : 0.034, 5).rotateZ(Math.PI / 2).translate(a === Math.PI ? -0.011 : 0.017, 0, 0), pink); toe.position.y = -0.06; toe.rotation.y = a === Math.PI ? 0 : a; L.add(toe); } return L; });
  const st = { g, root, head, wings, tail, legs,
    pose(t, p = {}) { const flap = p.flap ?? 0, bob = p.bob ?? 0, walk = p.walk ?? 0, peck = p.peck ?? 0, puff = p.puff ?? 0;
      // head bob: forward thrust then hold (classic pigeon walk), peck dips to the ground
      const ph = (t * 3.2) % 1, thrust = (ph < 0.35 ? Math.sin(ph / 0.35 * Math.PI / 2) : 1 - (ph - 0.35) / 0.65) * bob;
      head.position.set(0.12 + thrust * 0.035 + peck * 0.05, 0.13 - peck * 0.12, 0); head.rotation.z = -peck * 1.1 + (p.tilt ?? 0); head.rotation.y = (p.look?.[0] ?? 0); head.rotation.x = (p.look?.[1] ?? 0);
      root.scale.set(1 + puff * 0.12, 1 + puff * 0.18, 1 + puff * 0.15); root.rotation.z = flap * 0.35 - peck * 0.25;
      const fl = Math.sin(t * 26); wings.forEach(({ piv, s }) => { const open = flap; piv.rotation.set(s * (open * (1.1 + fl * 0.9)), 0, open * 0.25 + (1 - open) * -0.05); piv.position.y = 0.08 + open * 0.02; });
      tail.rotation.z = 0.12 + flap * 0.3 + Math.sin(t * 7) * 0.03 * (1 - flap); tail.scale.z = 1 + flap * 0.5;
      legs.forEach((L, i) => { L.rotation.z = Math.sin(t * 9.5 + i * Math.PI) * 0.5 * walk + flap * 0.6; }); root.position.y = Math.abs(Math.sin(t * 9.5)) * 0.008 * walk;
      const bl = p.blink ?? (((t + (o.seed ?? 0)) % 2.7) < 0.12 ? 1 : 0); eyes.forEach(({ lid, s }) => { lid.rotation.set(s * 0, 0, 0); lid.visible = bl > 0.5; lid.rotation.x = s > 0 ? -Math.PI / 2 : Math.PI / 2; }); } };
  st.pose(0); return st;
}
