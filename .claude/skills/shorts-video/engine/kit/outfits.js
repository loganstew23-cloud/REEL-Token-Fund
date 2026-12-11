// Role outfits for side characters (from "The Day Keeps Restarting"): bodies stay plain, props say who they are.
//   dress(THREE, rig, 'scientist', { height: 1.03 })   call after makeStickMan (and after any recolour, e.g. bland()). height scales the whole rig (feet stay on the ground).
// Roles: scientist, watchmaker, cafe, business, jogger, mail, tourist, chef, builder, painter, musician, balloons.
// Props ride on three anchors that follow the pose: torso frame (+x = chest front, y = spine, z = side; pelvis y -0.3, chest +0.3),
// head (skull r 0.23, face +z) and the hands (hang upright).
import { toon, outline } from './toon.js';
export const ROLES = ['scientist', 'watchmaker', 'cafe', 'business', 'jogger', 'mail', 'tourist', 'chef', 'builder', 'painter', 'musician', 'balloons'];
export function dress(T, r, role, { height = 1 } = {}) {
  const M = (geo, col, ol = 0.008, extra) => { const m = new T.Mesh(geo, toon(T, col, extra)); m.castShadow = true; if (ol) outline(T, m, ol); return m; };
  const B = (c) => new T.MeshBasicMaterial({ color: c });
  const at = (m, x, y, z, rx = 0, ry = 0, rz = 0) => { m.position.set(x, y, z); m.rotation.set(rx, ry, rz); return m; };
  const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
  const torso = new T.Group(), hL = new T.Group(), hR = new T.Group(), head = r.head; r.g.add(torso, hL, hR);
  const cyl = (rt, rb, h, n = 20, open = false) => new T.CylinderGeometry(rt, rb, h, n, 1, open), sph = (rad, sx = 1, sy = 1, sz = 1) => new T.SphereGeometry(rad, 20, 14).scale(sx, sy, sz), box = (x, y, z) => new T.BoxGeometry(x, y, z);
  const strap = (a, b, col, rad = 0.012) => { const d = new T.Vector3().subVectors(b, a), m = M(cyl(rad, rad, d.length(), 8), col, 0); m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()); return m; };
  const V = (x, y, z) => new T.Vector3(x, y, z);
  const cap = (col, visor = true) => { const g = new T.Group(); g.add(at(M(new T.SphereGeometry(0.245, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), col), 0, 0.1, -0.01)); if (visor) g.add(at(M(cyl(0.15, 0.15, 0.02, 20).scale(1, 1, 0.7), col), 0, 0.12, 0.21, 0.22)); g.rotation.x = -0.12; head.add(g); return g; };
  const anim = [];
  ({
    scientist() { // lab coat, goggles pushed up, wild grey hair, pens in the pocket, clipboard
      const coat = M(new T.CylinderGeometry(0.12, 0.25, 0.98, 28, 1, true, Math.PI / 2 + 0.4, Math.PI * 2 - 0.8), '#e2edf6', 0.01, { side: T.DoubleSide }); at(coat, 0, -0.17, 0); torso.add(coat);
      for (const s of [-1, 1]) torso.add(at(M(box(0.012, 0.2, 0.05), '#cfdde9', 0.006), 0.11, 0.22, s * 0.05, s * 0.35, 0, -0.25));
      torso.add(at(M(box(0.008, 0.08, 0.06), '#cfdde9', 0.005), 0.135, 0.05, 0.09, 0, 0.3, -0.2));
      ['#2f6cd2', '#e23038'].forEach((c, i) => torso.add(at(M(cyl(0.006, 0.006, 0.07, 6), c, 0), 0.14, 0.1, 0.075 + i * 0.022, 0, 0, -0.2)));
      torso.add(at(M(box(0.006, 0.035, 0.05), '#ffd23a', 0.004), 0.135, 0.12, -0.08, 0, -0.3, -0.2));
      const gg = new T.Group(); gg.add(at(M(new T.TorusGeometry(0.236, 0.016, 8, 40), '#ff8a3d', 0), 0, 0.12, 0, Math.PI / 2 - 0.25));
      for (const s of [-1, 1]) { const l = M(cyl(0.06, 0.06, 0.05, 20), '#222', 0.006); at(l, s * 0.085, 0.17, 0.2, Math.PI / 2 - 0.5); l.add(at(new T.Mesh(cyl(0.048, 0.048, 0.052, 20), toon(T, '#5ad1ff')), 0, 0.001, 0)); gg.add(l); }
      head.add(gg); for (const s of [-1, 1]) for (let k = 0; k < 4; k++) head.add(at(M(sph(0.065 - k * 0.006), '#c9cdd6', 0.006), s * (0.19 + k * 0.012), 0.12 - k * 0.07, -0.05 - k * 0.03));
      head.add(at(M(sph(0.06, 1, 0.7, 1), '#c9cdd6', 0.006), 0, 0.2, -0.16));
      const cb = new T.Group(); cb.add(at(M(box(0.2, 0.26, 0.012), '#8a5a33', 0.006), 0, -0.05, 0)); cb.add(at(new T.Mesh(new T.PlaneGeometry(0.17, 0.21), new T.MeshBasicMaterial({ map: tex(64, 80, (x) => { x.fillStyle = '#fff'; x.fillRect(0, 0, 64, 80); x.fillStyle = '#7a8aa0'; for (let i = 0; i < 7; i++) x.fillRect(6, 10 + i * 9, 30 + (i * 13) % 22, 3); x.strokeStyle = '#e23038'; x.lineWidth = 3; x.strokeRect(40, 50, 16, 16); }) })), 0, -0.065, 0.008));
      cb.add(at(M(box(0.07, 0.02, 0.02), '#c3ccd6', 0), 0, 0.08, 0.008)); cb.rotation.set(0, -Math.PI / 2, 0.15); hL.add(cb);
    },
    watchmaker() { // eye loupe, leather apron with tools, bow tie, moustache, half-moon glasses on a chain
      const lp = M(cyl(0.045, 0.055, 0.075, 20), '#1d1d22', 0.006); at(lp, 0.085, 0.045, 0.235, Math.PI / 2); lp.add(at(M(new T.TorusGeometry(0.047, 0.01, 8, 24), '#d9a43a', 0), 0, 0.04, 0, Math.PI / 2)); head.add(lp);
      for (const s of [-1, 1]) head.add(at(M(sph(0.05, 1.3, 0.45, 0.6), '#6a5a4a', 0.005), s * 0.045, -0.07, 0.21, 0, 0, s * 0.3));
      head.add(at(M(new T.SphereGeometry(0.235, 24, 10, 0, Math.PI * 2, Math.PI * 0.62, Math.PI * 0.3), '#bfc3cc', 0.005), 0, 0, -0.01));
      const ap = M(box(0.018, 0.72, 0.25), '#7a4b2a', 0.008); at(ap, 0.085, -0.25, 0); torso.add(ap);
      torso.add(strap(V(0.07, 0.11, -0.1), V(0.04, 0.4, 0), '#5a3418')); torso.add(strap(V(0.07, 0.11, 0.1), V(0.04, 0.4, 0), '#5a3418'));
      torso.add(at(M(box(0.02, 0.14, 0.2), '#5a3418', 0.006), 0.088, -0.16, 0));
      [['#c3ccd6', 0.04], ['#ffd23a', -0.02], ['#e23038', -0.07]].forEach(([c, z]) => torso.add(at(M(cyl(0.008, 0.008, 0.11, 6), c, 0), 0.095, -0.08, z)));
      const bt = new T.Group(); for (const s of [-1, 1]) bt.add(at(M(new T.ConeGeometry(0.045, 0.07, 4), '#c0392b', 0.005), 0, 0, s * 0.035, s * Math.PI / 2, 0, 0)); bt.add(M(sph(0.018), '#8e2a1f', 0)); at(bt, 0.06, 0.33, 0); torso.add(bt);
      const tw = new T.Group(); tw.add(M(cyl(0.035, 0.035, 0.012, 20), '#d9a43a', 0.004).rotateX(Math.PI / 2)); tw.add(at(new T.Mesh(cyl(0.028, 0.028, 0.014, 20), B('#fffaf0')), 0, 0, 0.001, Math.PI / 2)); at(tw, 0, -0.03, 0.05); hR.add(tw);
    },
    cafe() { // fedora, morning paper, coffee cup
      const h = new T.Group(); h.add(M(cyl(0.34, 0.34, 0.02, 32), '#5b5f6b')); h.add(at(M(cyl(0.18, 0.21, 0.17, 24), '#5b5f6b'), 0, 0.09, 0)); h.add(at(M(cyl(0.212, 0.212, 0.04, 24, true), '#2b2b33', 0), 0, 0.03, 0)); h.position.y = 0.17; h.rotation.z = -0.08; head.add(h);
      const cup = new T.Group(); cup.add(M(cyl(0.045, 0.035, 0.09, 20), '#ffffff')); cup.add(at(new T.Mesh(cyl(0.041, 0.041, 0.005, 20), B('#5a3418')), 0, 0.04, 0)); cup.add(at(M(new T.TorusGeometry(0.025, 0.008, 6, 14), '#ffffff', 0), 0, 0, 0.05, 0, Math.PI / 2)); at(cup, 0.02, 0.05, 0.03); hR.add(cup);
      const np = new T.Mesh(new T.PlaneGeometry(0.34, 0.24), new T.MeshToonMaterial({ side: T.DoubleSide, map: tex(128, 90, (x) => { x.fillStyle = '#efeae0'; x.fillRect(0, 0, 128, 90); x.fillStyle = '#222'; x.font = '900 16px Montserrat'; x.fillText('DAILY', 8, 20); x.fillStyle = '#888'; for (let i = 0; i < 7; i++) x.fillRect(8 + (i % 2) * 62, 30 + Math.floor(i / 2) * 14, 52, 5); x.fillStyle = '#c9b48a'; x.fillRect(70, 26, 50, 24); }) }));
      at(np, 0.05, 0.05, -0.05, 0, -Math.PI / 2 + 0.5, 0.1); outline(T, np, 0.004); hL.add(np);
    },
    business() { // tie, side-part hair, briefcase
      torso.add(at(M(new T.ConeGeometry(0.035, 0.32, 4).rotateZ(Math.PI), '#1f3f8a', 0.005), 0.065, 0.12, 0)); torso.add(at(M(box(0.03, 0.035, 0.05), '#1f3f8a', 0.004), 0.065, 0.3, 0));
      head.add(at(M(new T.SphereGeometry(0.238, 24, 10, 0, Math.PI * 2, 0, Math.PI * 0.42), '#2d2d36', 0.005), 0, 0.01, -0.01, -0.15, 0, 0.12));
      const bc = new T.Group(); bc.add(at(M(box(0.28, 0.2, 0.07), '#6b3e22'), 0, -0.13, 0)); bc.add(at(M(new T.TorusGeometry(0.035, 0.01, 6, 12, Math.PI), '#2b1a10', 0), 0, -0.03, 0)); bc.add(at(M(box(0.03, 0.03, 0.075), '#d9a43a', 0), 0, -0.07, 0)); hL.add(bc);
    },
    jogger() { // headband, wristbands, race bib, water bottle
      head.add(at(M(new T.TorusGeometry(0.232, 0.03, 8, 40), '#ff3d4d', 0.004), 0, 0.1, 0, Math.PI / 2 - 0.15));
      for (const h of [hL, hR]) h.add(at(M(cyl(0.035, 0.035, 0.05, 14), '#ff3d4d', 0.004), 0, 0.05, 0));
      const bib = new T.Mesh(new T.PlaneGeometry(0.15, 0.13), new T.MeshToonMaterial({ side: T.DoubleSide, map: tex(64, 56, (x) => { x.fillStyle = '#fff'; x.fillRect(0, 0, 64, 56); x.fillStyle = '#e23038'; x.font = '900 34px Montserrat'; x.textAlign = 'center'; x.fillText('07', 32, 42); x.fillStyle = '#2f6cd2'; x.fillRect(0, 0, 64, 7); }) }));
      at(bib, 0.065, 0.12, 0, 0, Math.PI / 2, 0); outline(T, bib, 0.004); torso.add(bib);
      hR.add(at(M(cyl(0.035, 0.035, 0.16, 14), '#3aa0ff'), 0, 0.02, 0.02)); hR.add(at(M(cyl(0.02, 0.03, 0.04, 10), '#f4f4f4', 0), 0, 0.11, 0.02));
    },
    mail() { // blue cap, satchel with strap, a letter
      cap('#2c4f9e'); torso.add(strap(V(0.05, 0.3, -0.08), V(-0.02, -0.28, 0.14), '#5a3418', 0.014));
      const sb = new T.Group(); sb.add(M(box(0.12, 0.2, 0.08), '#7a4b2a')); sb.add(at(M(box(0.125, 0.09, 0.085), '#5a3418', 0.004), 0, 0.06, 0)); sb.add(at(new T.Mesh(box(0.06, 0.05, 0.01), B('#fff6e0')), 0, 0.12, 0.02)); at(sb, 0, -0.33, 0.16); torso.add(sb);
      const lt = new T.Mesh(new T.PlaneGeometry(0.16, 0.1), new T.MeshToonMaterial({ side: T.DoubleSide, map: tex(64, 40, (x) => { x.fillStyle = '#fff6e0'; x.fillRect(0, 0, 64, 40); x.fillStyle = '#e23038'; x.fillRect(48, 4, 12, 12); x.fillStyle = '#999'; x.fillRect(12, 20, 30, 3); x.fillRect(12, 27, 24, 3); }) })); at(lt, 0.05, 0.02, 0, 0, -Math.PI / 2, 0.3); outline(T, lt, 0.004); hR.add(lt);
    },
    tourist() { // bucket hat, camera round the neck, sunglasses, map
      const h = new T.Group(); h.add(M(cyl(0.22, 0.32, 0.08, 28, true), '#d9c58a', 0.006, { side: T.DoubleSide })); h.add(at(M(cyl(0.2, 0.23, 0.14, 24), '#d9c58a'), 0, 0.1, 0)); h.position.y = 0.13; head.add(h);
      for (const s of [-1, 1]) head.add(at(M(sph(0.065, 1, 0.75, 0.4), '#16161a', 0.004), s * 0.085, 0.04, 0.215)); head.add(at(M(cyl(0.008, 0.008, 0.06, 6), '#16161a', 0), 0, 0.055, 0.225, 0, 0, Math.PI / 2));
      const cm = new T.Group(); cm.add(M(box(0.06, 0.08, 0.12), '#222')); cm.add(at(M(cyl(0.032, 0.032, 0.05, 16), '#444', 0.004), 0.05, 0, 0, 0, 0, Math.PI / 2)); cm.add(at(new T.Mesh(cyl(0.022, 0.022, 0.052, 16), B('#5ad1ff')), 0.051, 0, 0, 0, 0, Math.PI / 2)); at(cm, 0.08, 0.12, 0); torso.add(cm);
      torso.add(strap(V(0.07, 0.15, -0.05), V(0, 0.33, -0.06), '#222', 0.007)); torso.add(strap(V(0.07, 0.15, 0.05), V(0, 0.33, 0.06), '#222', 0.007));
      const mp = new T.Mesh(new T.PlaneGeometry(0.3, 0.22), new T.MeshToonMaterial({ side: T.DoubleSide, map: tex(96, 70, (x) => { x.fillStyle = '#e9f3d8'; x.fillRect(0, 0, 96, 70); x.fillStyle = '#9fd0f0'; x.fillRect(0, 40, 96, 12); x.strokeStyle = '#e8b24a'; x.lineWidth = 4; x.beginPath(); x.moveTo(5, 10); x.lineTo(50, 30); x.lineTo(90, 15); x.stroke(); x.fillStyle = '#e23038'; x.beginPath(); x.arc(50, 30, 5, 0, 7); x.fill(); }) }));
      at(mp, 0.06, 0.04, 0, -0.2, -Math.PI / 2 + 0.3, 0); outline(T, mp, 0.004); hL.add(mp);
    },
    chef() { // toque, blue neckerchief, bag of baguettes
      const tq = new T.Group(); tq.add(M(cyl(0.17, 0.19, 0.2, 24), '#ffffff', 0.008)); for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; tq.add(at(M(sph(0.1), '#ffffff', 0.006), Math.cos(a) * 0.12, 0.13, Math.sin(a) * 0.12)); } tq.add(at(M(sph(0.12), '#ffffff', 0.006), 0, 0.17, 0)); tq.position.y = 0.24; head.add(tq);
      const nk = M(new T.ConeGeometry(0.09, 0.12, 3).rotateZ(Math.PI), '#3a78d8', 0.005); at(nk, 0.04, 0.28, 0, 0, Math.PI / 2, 0); torso.add(nk); torso.add(at(M(new T.TorusGeometry(0.06, 0.02, 6, 16), '#3a78d8', 0), 0, 0.33, 0, Math.PI / 2));
      const bg = new T.Group(); bg.add(at(M(cyl(0.08, 0.07, 0.24, 16), '#c9a46a'), 0, -0.16, 0)); for (let k = 0; k < 3; k++) bg.add(at(M(new T.CapsuleGeometry(0.025, 0.3, 4, 10), '#e0a040', 0.004), (k - 1) * 0.035, 0.02, (k % 2) * 0.02, 0, 0, (k - 1) * 0.15)); hL.add(bg);
    },
    builder() { // hard hat, hi-vis vest, toolbox
      const hh = new T.Group(); hh.add(M(new T.SphereGeometry(0.25, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), '#ffcf1a')); hh.add(at(M(cyl(0.3, 0.3, 0.02, 28), '#ffcf1a'), 0, 0.005, 0.02)); hh.add(at(M(box(0.03, 0.05, 0.4), '#e0b000', 0), 0, 0.22, 0, 0, Math.PI / 2, 0)); hh.position.y = 0.05; head.add(hh);
      const vest = M(new T.CylinderGeometry(0.115, 0.13, 0.5, 24, 1, true, Math.PI / 2 + 0.45, Math.PI * 2 - 0.9), '#ff7a1a', 0.008, { side: T.DoubleSide }); at(vest, 0, 0.03, 0); torso.add(vest);
      for (const y of [-0.08, 0.06]) torso.add(at(new T.Mesh(new T.CylinderGeometry(0.133 - (y + 0.22) * 0.03, 0.133 - (y + 0.22) * 0.03, 0.03, 24, 1, true, Math.PI / 2 + 0.45, Math.PI * 2 - 0.9), new T.MeshBasicMaterial({ color: '#e8f0f4', side: T.DoubleSide })), 0, y, 0));
      const tb = new T.Group(); tb.add(at(M(box(0.3, 0.13, 0.12), '#e23038'), 0, -0.13, 0)); tb.add(at(M(box(0.16, 0.02, 0.02), '#333', 0), 0, -0.03, 0)); tb.add(at(M(box(0.31, 0.015, 0.125), '#9e1f27', 0), 0, -0.1, 0)); hR.add(tb);
    },
    painter() { // beret, paint-splashed smock, palette and brush
      const br = M(sph(0.2, 1.25, 0.35, 1.25), '#1d1d22', 0.005); at(br, 0.02, 0.2, -0.02, 0, 0, 0.25); br.add(at(M(cyl(0.012, 0.012, 0.05, 6), '#1d1d22', 0), 0, 0.2, 0)); head.add(br);
      const sm = M(new T.CylinderGeometry(0.12, 0.2, 0.7, 24, 1, true), '#9fd8e8', 0.008, { side: T.DoubleSide }); sm.material.map = tex(64, 64, (x) => { x.fillStyle = '#ffffff'; x.fillRect(0, 0, 64, 64); ['#ff3d4d', '#ffe14d', '#3aa0ff', '#5fd068'].forEach((c, i) => { x.fillStyle = c; for (let k = 0; k < 3; k++) { x.beginPath(); x.arc((i * 17 + k * 23) % 64, (i * 29 + k * 11) % 64, 3 + k, 0, 7); x.fill(); } }); }); at(sm, 0, -0.05, 0); torso.add(sm);
      const pl = new T.Group(); pl.add(M(cyl(0.12, 0.12, 0.012, 24).scale(1.25, 1, 1), '#c48a52', 0.004)); ['#ff3d4d', '#ffe14d', '#3aa0ff', '#5fd068', '#9b5de5'].forEach((c, i) => { const a = i / 5 * 3.6 + 0.6; pl.add(at(new T.Mesh(sph(0.022, 1, 0.4, 1), B(c)), Math.cos(a) * 0.09, 0.01, Math.sin(a) * 0.07)); }); at(pl, 0, 0, 0.05, Math.PI / 2 - 0.3, 0, 0); hL.add(pl);
      hR.add(at(M(cyl(0.007, 0.007, 0.22, 6), '#8a5a33', 0), 0, 0.06, 0, 0, 0, -0.4)); hR.add(at(new T.Mesh(sph(0.016, 1, 1.8, 1), B('#3aa0ff')), -0.045, 0.165, 0, 0, 0, -0.4));
    },
    musician() { // guitar on the back, headphones
      const gt = new T.Group(); const sh = new T.Shape(); sh.absellipse(0, 0, 0.17, 0.13, 0, Math.PI * 2); const body = M(new T.ExtrudeGeometry(sh, { depth: 0.07, bevelEnabled: false }).translate(0, 0, -0.035), '#b5652a', 0.006); body.scale.set(1, 1, 1); gt.add(body);
      gt.add(at(M(new T.ExtrudeGeometry((() => { const s = new T.Shape(); s.absellipse(0, 0, 0.13, 0.1, 0, Math.PI * 2); return s; })(), { depth: 0.07, bevelEnabled: false }).translate(0, 0, -0.035), '#b5652a', 0.006), 0, 0.17, 0)); gt.add(at(new T.Mesh(cyl(0.04, 0.04, 0.072, 16), B('#2b1a10')), 0, 0.08, 0, Math.PI / 2));
      gt.add(at(M(box(0.045, 0.4, 0.03), '#5a3418', 0.004), 0, 0.45, 0)); gt.add(at(M(box(0.065, 0.1, 0.035), '#2b1a10', 0.004), 0, 0.68, 0)); gt.rotation.set(0, Math.PI / 2, 0.55); gt.position.set(-0.1, -0.22, 0); torso.add(gt);
      torso.add(strap(V(0.05, 0.3, -0.07), V(-0.08, -0.25, 0.08), '#222', 0.01));
      const hp = new T.Group(); hp.add(at(M(new T.TorusGeometry(0.25, 0.02, 8, 30, Math.PI), '#222', 0), 0, 0.01, 0, 0, Math.PI / 2, 0)); for (const s of [-1, 1]) hp.add(at(M(cyl(0.07, 0.07, 0.05, 18), '#9b5de5', 0.005), s * 0.235, 0, 0, 0, 0, Math.PI / 2)); head.add(hp);
    },
    balloons() { // balloon seller: striped vest, flat cap, a bunch of balloons that bob in the breeze
      cap('#3a6b3a'); const vest = M(new T.CylinderGeometry(0.115, 0.13, 0.45, 24, 1, true, Math.PI / 2 + 0.45, Math.PI * 2 - 0.9), '#ffffff', 0.008, { side: T.DoubleSide });
      vest.material.map = tex(64, 64, (x) => { for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#ffffff' : '#ff6fb5'; x.fillRect(i * 8, 0, 8, 64); } }); at(vest, 0, 0.06, 0); torso.add(vest);
      const cols = ['#ff3d4d', '#ffe14d', '#3aa0ff', '#5fd068', '#9b5de5']; const bun = new T.Group(); hL.add(bun);
      cols.forEach((c, i) => { const a = i / cols.length * Math.PI * 2, top = V(Math.cos(a) * 0.2, 1.35 + (i % 2) * 0.18, -0.3 + Math.sin(a) * 0.16); const b = M(sph(0.13, 1, 1.18, 1), c, 0.006); b.position.copy(top); const k = at(M(new T.ConeGeometry(0.02, 0.04, 8), c, 0), 0, -0.165, 0, Math.PI); b.add(k); bun.add(b);
        const st = strap(V(0, 0, 0), top.clone().add(V(0, -0.17, 0)), '#f4f4f4', 0.004); bun.add(st); anim.push((t) => { b.position.set(top.x + Math.sin(t * 1.7 + i) * 0.04, top.y + Math.sin(t * 2.3 + i * 1.3) * 0.03, top.z); }); });
    },
  })[role]?.();
  r.g.scale.setScalar(height); const pose = r.pose; r.pose = (p, t = 0) => { pose(p, t); r.g.position.y = (p.y ?? 0) * height; const tb = r.bones.torso; torso.position.copy(tb.position); torso.quaternion.copy(tb.quaternion); torso.scale.x = (p.f ?? 1) < 0 ? -1 : 1;
    hL.position.fromArray(r.hands.L); hR.position.fromArray(r.hands.R); anim.forEach((f) => f(t)); };
  r.outfit = { role, torso, hL, hR }; return r;
}
