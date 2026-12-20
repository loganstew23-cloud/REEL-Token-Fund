// Laser Eyes short: screen layer. ANGER METER (glass gauge, needle springs up each trigger, label slams in, shatters at SUPERNOVA),
// scorched + cracked lens after the hook beam, white/red blast flashes. Everything is a pure function of t (drawn on one canvas).
const hs = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 0.13) * 43758.5453; return x - Math.floor(x); };
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const spring = (u, w = 14, z = 0.45) => (u <= 0 ? 0 : 1 - Math.exp(-z * w * u) * (Math.cos(w * Math.sqrt(1 - z * z) * u) + (z / Math.sqrt(1 - z * z)) * Math.sin(w * Math.sqrt(1 - z * z) * u)));
export function makeHUD(stage, { levels, flashes = [], lensHit, lensOff, shatterT, showFrom = 0, showUntil }) {
  const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1920; cv.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none';
  stage.insertBefore(cv, document.getElementById('cap')); const g = cv.getContext('2d');
  // pre-baked lens cracks (two impact stars where the eye beams hit the glass)
  const cracks = []; for (const [cx, cy, sd] of [[470, 860, 1], [640, 880, 2]]) { for (let i = 0; i < 13; i++) { let a = i / 13 * 6.283 + hs(i, sd) * 0.5, x = cx, y = cy; const pts = [[x, y]];
    for (let k = 0; k < 9; k++) { a += (hs(i * 9 + k, sd + 3) - 0.5) * 0.55; const l = 30 + hs(i, k + sd) * 80; x += Math.cos(a) * l; y += Math.sin(a) * l; pts.push([x, y]); } cracks.push({ pts, w: 4.5 - hs(i, sd) * 2.5 }); }
    for (let r = 50; r < 260; r += 55) { const pts = []; for (let k = 0; k <= 30; k++) { const a = k / 30 * 6.283, rr = r * (0.8 + 0.4 * hs(k + r, sd)); pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } cracks.push({ pts, w: 1.6, ring: true }); } }
  const shards = Array.from({ length: 26 }, (_, i) => ({ x: 300 + hs(i, 1) * 480, y: 150 + hs(i, 2) * 90, vx: (hs(i, 3) - 0.5) * 900, vy: -200 - hs(i, 4) * 500, r: (hs(i, 5) - 0.5) * 14, s: 10 + hs(i, 6) * 26 }));
  const lvlAt = (t) => { let L = null; for (const l of levels) if (t >= l.t) L = l; return L; };
  function meter(t) {
    if (t > showUntil || t < showFrom) return; const cx = 540, cy = 230, W = 560, H = 58; const L = lvlAt(t); const prev = levels[Math.max(0, levels.indexOf(L) - 1)];
    const u = L ? t - L.t : 99, val = L ? prev.v + (L.v - prev.v) * spring(u, 12, 0.35) : levels[0].v; const shat = t - shatterT;
    if (shat > 0) { // glass gauge bursts: shards fly, label hangs on
      g.save(); shards.forEach((s, i) => { const x = s.x + s.vx * shat, y = s.y + s.vy * shat + 900 * shat * shat; g.save(); g.translate(x, y); g.rotate(s.r * shat); g.globalAlpha = Math.max(0, 1 - shat * 0.9);
        g.fillStyle = i % 3 ? 'rgba(255,255,255,0.55)' : '#ff2a1a'; g.beginPath(); g.moveTo(0, -s.s); g.lineTo(s.s * 0.7, s.s * 0.6); g.lineTo(-s.s * 0.6, s.s * 0.4); g.closePath(); g.fill(); g.restore(); }); g.restore();
      label('SUPERNOVA', t, shatterT, cx, cy + 4, '#ffffff', 1.35); return; }
    const shake = L && L.v > 0.8 ? Math.sin(t * 60) * 3 * Math.exp(-u * 2) : Math.sin(t * 50) * 4 * Math.exp(-u * 3);
    g.save(); g.translate(shake, 0);
    // glass tube
    const x0 = cx - W / 2, y0 = cy - H / 2; g.fillStyle = 'rgba(10,8,12,0.55)'; rr(x0 - 8, y0 - 8, W + 16, H + 16, 36); g.fill();
    const gr = g.createLinearGradient(x0, 0, x0 + W, 0); gr.addColorStop(0, '#ffd23a'); gr.addColorStop(0.35, '#ff8a1a'); gr.addColorStop(0.65, '#ff2a1a'); gr.addColorStop(1, '#ff0040');
    g.save(); rr(x0, y0, W, H, 29); g.clip(); g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(x0, y0, W, H);
    const fw = W * Math.min(1.05, val); g.fillStyle = gr; g.fillRect(x0, y0, fw, H);
    for (let i = 0; i < 8; i++) { const bx = x0 + ((i * 97 + t * 90) % Math.max(1, fw)), by = y0 + H * (0.25 + 0.5 * hs(i, 3)); g.fillStyle = 'rgba(255,255,255,0.35)'; g.beginPath(); g.arc(bx, by, 3 + hs(i, 4) * 4, 0, 6.3); g.fill(); } // boiling bubbles
    g.fillStyle = 'rgba(255,255,255,0.28)'; g.fillRect(x0, y0 + 8, W, 9); g.restore();
    g.lineWidth = 6; g.strokeStyle = '#ffffff'; rr(x0, y0, W, H, 29); g.stroke();
    for (let i = 1; i < 5; i++) { const x = x0 + W * i / 5; g.lineWidth = 4; g.strokeStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.moveTo(x, y0 + 6); g.lineTo(x, y0 + 18); g.stroke(); }
    g.font = '900 30px Montserrat, Arial Black'; g.textAlign = 'left'; g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 6; g.strokeText('ANGER', x0 + 6, y0 - 18); g.fillText('ANGER', x0 + 6, y0 - 18);
    if (L && L.name) label(L.name, t, L.t, cx, cy + 4, '#ffffff', 1);
    g.restore();
  }
  function label(txt, t, t0, x, y, col, big) { const u = t - t0, k = spring(u, 16, 0.4), s = (0.4 + 0.6 * k) * (1 + 0.5 * Math.exp(-u * 6)) * big;
    g.save(); g.translate(x, y); g.scale(s, s); g.rotate(-0.04 + Math.sin(u * 30) * 0.03 * Math.exp(-u * 4)); g.font = '900 52px Montserrat, Arial Black'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 12; g.strokeStyle = '#000'; g.strokeText(txt, 0, 0); g.fillStyle = col; g.fillText(txt, 0, 0); g.restore(); }
  function rr(x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function lens(t) { if (t < lensHit || t > lensOff) return; const u = t - lensHit, a = Math.min(1, u / 0.06) * (1 - sm(lensOff - 0.15, lensOff, t));
    g.save(); g.globalAlpha = a; for (const [cx, cy] of [[470, 860], [640, 880]]) { const r = g.createRadialGradient(cx, cy, 0, cx, cy, 300); r.addColorStop(0, `rgba(255,${Math.round(240 - u * 200)},180,${Math.max(0.15, 1 - u * 2.5)})`); r.addColorStop(0.12, 'rgba(255,90,20,0.55)'); r.addColorStop(0.35, 'rgba(40,12,4,0.55)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(cx - 320, cy - 320, 640, 640); }
    g.lineCap = 'round'; g.lineJoin = 'round'; const grow = sm(0, 0.12, u);
    for (const c of cracks) { const n = Math.max(2, Math.round(c.pts.length * (c.ring ? sm(0.05, 0.2, u) : grow))); g.beginPath(); c.pts.slice(0, n).forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
      g.strokeStyle = 'rgba(0,0,0,0.55)'; g.lineWidth = c.w + 3; g.stroke(); g.strokeStyle = 'rgba(255,255,255,0.92)'; g.lineWidth = c.w; g.stroke(); }
    g.restore(); }
  function flash(t) { let w = 0, rC = 0; for (const f of flashes) { const u = t - f.t; if (u < 0 || u > 1.2) continue; const k = f.k * Math.exp(-u * (f.decay ?? 7)) * Math.min(1, u / 0.03); if (f.red) rC = Math.max(rC, k); else w = Math.max(w, k); }
    if (w > 0.003) { g.fillStyle = `rgba(255,246,230,${Math.min(0.85, w)})`; g.fillRect(0, 0, 1080, 1920); } if (rC > 0.003) { g.fillStyle = `rgba(255,40,20,${Math.min(0.5, rC)})`; g.fillRect(0, 0, 1080, 1920); } }
  return { update(t) { g.clearRect(0, 0, 1080, 1920); lens(t); flash(t); meter(t); } };
}
