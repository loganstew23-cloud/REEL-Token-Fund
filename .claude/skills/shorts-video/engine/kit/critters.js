// Procedural toon critters with built-in actions (no rig to break): rat.
// makeRat(T) -> { g, pose(t, { mode: 'gnaw' | 'run' | 'cling' | 'idle', k }) }. Facing +z, feet at y=0, ~0.5 long nose-to-rump (scale g to size).
import { toon, outline } from './toon.js';
export function makeRat(T, o = {}) {
  const fur = toon(T, o.fur ?? '#6e6258'), belly = toon(T, o.belly ?? '#b8aa9a'), pink = toon(T, '#e8a0a4'), dark = new T.MeshBasicMaterial({ color: '#0c0a0a' }), white = new T.MeshBasicMaterial({ color: '#ffffff' }), tooth = toon(T, '#f2e2a8');
  const g = new T.Group(), root = new T.Group(); g.add(root);
  const M = (geo, mat, par, ol = 0.006) => { const m = new T.Mesh(geo, mat); m.castShadow = true; if (ol) outline(T, m, ol); par.add(m); return m; };
  const S = (r = 1) => new T.SphereGeometry(r, 24, 16);
  // body: rump + chest, belly
  const body = new T.Group(); body.position.set(0, 0.13, 0); root.add(body);
  const rump = M(S(), fur, body); rump.scale.set(0.105, 0.095, 0.15); rump.position.z = -0.05;
  const chest = M(S(), fur, body); chest.scale.set(0.085, 0.08, 0.11); chest.position.set(0, 0.005, 0.08);
  const bel = M(S(), belly, body, 0); bel.scale.set(0.08, 0.06, 0.15); bel.position.set(0, -0.04, 0.0);
  // head (pivots at the neck): skull, snout, nose, eyes, ears, whiskers, incisors on a jaw
  const neck = new T.Group(); neck.position.set(0, 0.03, 0.17); body.add(neck);
  const head = new T.Group(); neck.add(head);
  const skull = M(S(), fur, head); skull.scale.set(0.065, 0.06, 0.075); skull.position.z = 0.03;
  const snout = M(new T.ConeGeometry(1, 1, 20).rotateX(Math.PI / 2), fur, head); snout.scale.set(0.045, 0.04, 0.1); snout.position.set(0, -0.012, 0.1);
  const nose = M(S(), pink, head, 0.003); nose.scale.setScalar(0.014); nose.position.set(0, -0.01, 0.15);
  for (const s of [-1, 1]) { const e = M(S(), dark, head, 0); e.scale.set(0.014, 0.016, 0.012); e.position.set(s * 0.04, 0.02, 0.07); const h = new T.Mesh(S(), white); h.scale.setScalar(0.0045); h.position.set(s * 0.043, 0.027, 0.08); head.add(h);
    const ear = new T.Group(); ear.position.set(s * 0.045, 0.055, 0.0); ear.rotation.set(-0.2, s * 0.4, s * 0.3); head.add(ear); const eo = M(new T.CylinderGeometry(1, 1, 0.1, 24).rotateX(Math.PI / 2), fur, ear); eo.scale.set(0.04, 0.045, 0.012); const ei = M(new T.CylinderGeometry(1, 1, 0.1, 24).rotateX(Math.PI / 2), pink, ear, 0); ei.scale.set(0.03, 0.034, 0.01); ei.position.z = 0.003;
    for (let k = 0; k < 3; k++) { const w = new T.Mesh(new T.CylinderGeometry(0.0012, 0.0006, 0.09, 4).rotateZ(Math.PI / 2), dark); w.position.set(s * 0.05, -0.012 + k * 0.008, 0.125); w.rotation.set(0, s * (0.25 + k * 0.08), (k - 1) * 0.15 * s); head.add(w); } }
  const jaw = new T.Group(); jaw.position.set(0, -0.035, 0.11); head.add(jaw); const jm = M(S(), belly, jaw, 0.003); jm.scale.set(0.028, 0.012, 0.035);
  for (const s of [-1, 1]) { const tu = M(new T.BoxGeometry(0.008, 0.02, 0.005), tooth, head, 0.002); tu.position.set(s * 0.005, -0.03, 0.142); const tl = M(new T.BoxGeometry(0.007, 0.016, 0.005), tooth, jaw, 0.002); tl.position.set(s * 0.005, 0.01, 0.03); }
  // legs: hip/shoulder pivots, thigh + paw
  const legs = [[-1, -0.1, 0.07], [1, -0.1, 0.07], [-1, 0.12, 0.05], [1, 0.12, 0.05]].map(([s, z, r]) => { const p = new T.Group(); p.position.set(s * 0.065, 0.12, z); root.add(p); const th = M(S(), fur, p, 0.004); th.scale.set(0.03, 0.06, 0.04); th.position.y = -0.045; const sh = M(S(), fur, p, 0.003); sh.scale.set(0.016, 0.04, 0.018); sh.position.y = -0.09; const pw = M(S(), pink, p, 0.003); pw.scale.set(0.022, 0.01, 0.032); pw.position.set(0, -0.12, 0.012); return { p, s, front: z > 0 }; });
  // tail: tapered pink tube rebuilt each frame from a swaying curve
  const tailMat = pink; let tail = null; const TP = Array.from({ length: 9 }, () => new T.Vector3());
  function setTail(t, k) { for (let i = 0; i < TP.length; i++) { const u = i / (TP.length - 1); TP[i].set(Math.sin(t * 3 + u * 4) * 0.08 * u * k, 0.11 - u * 0.1 + Math.sin(u * 3) * 0.04, -0.18 - u * 0.42); }
    const geo = new T.TubeGeometry(new T.CatmullRomCurve3(TP), 24, 0.012, 6); if (tail) { tail.geometry.dispose(); tail.geometry = geo; } else { tail = new T.Mesh(geo, tailMat); tail.castShadow = true; root.add(tail); } }
  setTail(0, 1);
  function pose(t, { mode = 'idle', k = 1 } = {}) {
    let bob = 0, headX = 0, jawX = 0, lean = 0, swing = 0, spread = 0;
    if (mode === 'gnaw') { headX = 0.35 + Math.sin(t * 26) * 0.12; jawX = 0.25 + 0.25 * Math.max(0, Math.sin(t * 26)); lean = 0.12; bob = Math.sin(t * 26) * 0.004; }
    else if (mode === 'run') { swing = 1; bob = Math.abs(Math.sin(t * 18)) * 0.025; headX = Math.sin(t * 18) * 0.08; lean = 0.05; }
    else if (mode === 'cling') { spread = 1; headX = -0.3 + Math.sin(t * 9) * 0.1; jawX = 0.3; swing = 0.4; }
    else { headX = Math.sin(t * 2) * 0.08; }
    root.position.y = bob; body.rotation.x = lean; neck.rotation.x = headX; jaw.rotation.x = jawX;
    legs.forEach(({ p, s, front }, i) => { const ph = t * 18 + (front ? 0 : Math.PI) + (s > 0 ? Math.PI / 2 : 0); p.rotation.x = Math.sin(ph) * 0.9 * swing; p.rotation.z = s * spread * 0.9; });
    setTail(t, mode === 'run' ? 1.6 : mode === 'cling' ? 2.2 : 0.6); }
  return { g, pose, head, jaw };
}
