// Flat 2D cast, drawn per frame on a 1200x1800 card (1 px = 1 mm). DEFAULT look: big round white head, dot eyes,
// simple mouth, thick clean black ink, flat colour clothes with one soft shade band, thin limbs. Pure functions of t.
const INK = '#141414', LW = 10;
const ease = (k) => k * k * (3 - 2 * k);
function limb(g, pts, w, color) {   // ink under-stroke + colour stroke = outlined tube with round caps
  g.lineCap = g.lineJoin = 'round';
  for (const [c, lw] of [[INK, w + LW * 2], [color, w]]) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); g.moveTo(...pts[0]);
    if (pts.length === 3) g.quadraticCurveTo(...pts[1], ...pts[2]); else pts.slice(1).forEach((p) => g.lineTo(...p)); g.stroke(); }
}
function shape(g, path, fill, lw = LW) { g.beginPath(); path(g); g.fillStyle = fill; g.fill(); g.lineJoin = 'round'; g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); }
function fist(g, x, y, a = 0) {     // white mitten fist, thumb on top
  g.save(); g.translate(x, y); g.rotate(a);
  shape(g, (c) => { c.ellipse(0, 0, 36, 32, 0, 0, 7); }, '#ffffff');
  g.strokeStyle = INK; g.lineWidth = 7; g.lineCap = 'round';
  for (const yy of [-8, 8]) { g.beginPath(); g.moveTo(-4, yy); g.lineTo(26, yy); g.stroke(); }
  shape(g, (c) => { c.ellipse(-6, -28, 20, 12, -0.3, 0, 7); }, '#ffffff', 9);
  g.restore();
}
function hand(g, x, y, a = 0) {     // relaxed open hand resting
  g.save(); g.translate(x, y); g.rotate(a);
  shape(g, (c) => { c.ellipse(0, 0, 38, 26, 0, 0, 7); }, '#ffffff');
  g.strokeStyle = INK; g.lineWidth = 6; for (const xx of [-8, 8, 22]) { g.beginPath(); g.moveTo(xx, 4); g.lineTo(xx + 2, 24); g.stroke(); }
  g.restore();
}

// HERO: lanky young man, round white head, dot eyes, messy brown hair, bright red hoodie, blue jeans, white sneakers.
export function drawHero(g, t) {
  g.clearRect(0, 0, 1200, 1800);
  const bob = Math.sin(t * 2.4) * 6, sway = Math.sin(t * 1.3) * 0.025;
  const HX = 600, HY = 885 + bob, R = 205;                    // head centre / radius
  const RED = '#e8262d', RED_D = '#b8161d';
  // raised arm keyframes (hand up beside his head, small proud shake)
  const up = 1, hx = 905 + Math.sin(t * 3.1) * 8, hy = 1000 - up * 20 + Math.sin(t * 4.2) * 6 + bob * 0.5;

  // hood (behind the neck)
  shape(g, (c) => { c.ellipse(HX, 1150 + bob * 0.6, 165, 70, 0, Math.PI, 2 * Math.PI); c.closePath(); }, RED_D);
  // torso: hoodie
  const T0 = 1150 + bob * 0.6;
  shape(g, (c) => { c.moveTo(HX - 150, T0 + 20); c.quadraticCurveTo(HX - 160, T0 - 8, HX - 110, T0 - 10); c.lineTo(HX + 110, T0 - 10);
    c.quadraticCurveTo(HX + 160, T0 - 8, HX + 150, T0 + 20); c.lineTo(HX + 135, 1640); c.lineTo(HX - 135, 1640); c.closePath(); }, (() => { const gr = g.createLinearGradient(HX + 160, T0, HX - 120, T0 + 400); gr.addColorStop(0, '#ff3b3f'); gr.addColorStop(0.55, RED); gr.addColorStop(1, '#c81c22'); return gr; })());
  g.save(); g.beginPath(); g.rect(HX - 160, T0 - 20, 70, 700); g.clip();       // one soft shade band on the shadow side
  shape(g, (c) => { c.moveTo(HX - 150, T0 + 20); c.quadraticCurveTo(HX - 160, T0 - 8, HX - 110, T0 - 10); c.lineTo(HX - 110, 1640); c.lineTo(HX - 135, 1640); c.closePath(); }, RED_D, 0);
  g.restore();
  // neck
  shape(g, (c) => { c.rect(HX - 17, HY + R - 25, 34, T0 - (HY + R) + 30); }, '#ffffff', 10);
  // hood rim + drawstrings
  shape(g, (c) => { c.ellipse(HX, T0 - 4, 62, 26, 0, 0, Math.PI); c.closePath(); }, RED_D, 9);
  g.strokeStyle = INK; g.lineWidth = 14; g.lineCap = 'round';
  for (const dx of [-26, 26]) { g.beginPath(); g.moveTo(HX + dx, T0 + 18); g.quadraticCurveTo(HX + dx * 1.2, T0 + 80, HX + dx * 0.9 + sway * 200, T0 + 135); g.stroke(); }
  g.strokeStyle = '#ffffff'; g.lineWidth = 6;
  for (const dx of [-26, 26]) { g.beginPath(); g.moveTo(HX + dx, T0 + 18); g.quadraticCurveTo(HX + dx * 1.2, T0 + 80, HX + dx * 0.9 + sway * 200, T0 + 135); g.stroke(); }

  // resting arm (screen left): shoulder -> elbow down -> hand on the desk near the laptop
  limb(g, [[HX - 135, T0 + 35], [HX - 230, T0 + 210], [HX - 150, 1430]], 42, RED);
  limb(g, [[HX - 165, 1418], [HX - 150, 1430]], 48, RED_D);
  hand(g, HX - 118, 1440, 0.15);
  // raised arm (screen right): shoulder -> elbow out -> fist up beside the head
  limb(g, [[HX + 135, T0 + 35], [HX + 330, T0 + 120], [hx, hy + 55]], 42, RED);
  limb(g, [[hx - 2, hy + 62], [hx, hy + 45]], 48, RED_D);
  fist(g, hx, hy, -0.25);

  // head
  g.save(); g.translate(HX, HY - 20); g.rotate(sway); g.scale(0.86, 1.08);   // egg-shaped head like the references
  shape(g, (c) => { c.ellipse(0, 0, R, R * 0.96, 0, 0, 7); }, (() => { const gr = g.createRadialGradient(R * 0.28, -R * 0.3, R * 0.2, 0, 0, R * 1.05); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.7, '#f7f7f9'); gr.addColorStop(1, '#d7d9e0'); return gr; })(), LW + 3);
  // messy brown hair: cap over the crown with a spiky fringe + a few tufts sticking up
  const HAIR = '#7b4a24', HAIR_D = '#5a3418';
  shape(g, (c) => {
    const top = [[-R - 10, -10], [-R - 22, -80], [-R + 10, -120], [-R + 20, -170], [-R + 75, -175], [-R + 100, -228], [-30, -215], [0, -248], [40, -212],
      [95, -232], [118, -182], [R - 25, -178], [R + 6, -128], [R + 26, -112], [R + 12, -60], [R + 12, -14]];
    c.moveTo(...top[0]); for (let i = 1; i < top.length; i++) { const [x0, y0] = top[i - 1], [x1, y1] = top[i]; c.quadraticCurveTo((x0 + x1) / 2 + (y1 - y0) * 0.12, (y0 + y1) / 2 - Math.abs(x1 - x0) * 0.18 - 6, x1, y1); }
    const fr = [[R - 20, -40], [R - 40, -86], [R - 74, -58], [R - 100, -104], [R - 140, -76], [R - 168, -116], [R - 205, -88], [-R + 170, -120], [-R + 132, -84], [-R + 100, -112], [-R + 70, -66], [-R + 36, -82], [-R + 22, -36]];
    for (const p of fr) c.lineTo(...p); c.closePath(); }, (() => { const gr = g.createLinearGradient(R, -R, -R, -R * 0.2); gr.addColorStop(0, '#8f5a2e'); gr.addColorStop(1, '#6a3c1c'); return gr; })(), LW + 3);
  g.strokeStyle = HAIR_D; g.lineWidth = 7; g.lineCap = 'round';
  for (const [x0, y0, x1, y1] of [[-120, -150, -95, -108], [-40, -190, -28, -130], [30, -200, 22, -140], [100, -175, 88, -120], [-160, -90, -150, -60]]) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }
  // face: dot eyes glancing at the raised clip, raised brows, big proud open grin
  const blink = (t % 3.3) > 3.18 ? 0.15 : 1, ex = 14;
  g.fillStyle = INK; for (const x of [-58, 58]) { g.beginPath(); g.ellipse(x + ex, 8, 17, 19 * blink, 0, 0, 7); g.fill(); }
  g.fillStyle = '#ffffff'; for (const x of [-58, 58]) { if (blink > 0.5) { g.beginPath(); g.arc(x + ex + 6, 1, 5, 0, 7); g.fill(); } }
  g.strokeStyle = INK; g.lineWidth = 10; g.lineCap = 'round';
  for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 80 + ex, -42); g.quadraticCurveTo(s * 58 + ex, -62, s * 32 + ex, -48); g.stroke(); }
  shape(g, (c) => { c.moveTo(-62 + ex, 62); c.quadraticCurveTo(ex, 70, 62 + ex, 58); c.quadraticCurveTo(54 + ex, 132, ex, 134); c.quadraticCurveTo(-56 + ex, 134, -62 + ex, 62); c.closePath(); }, '#3a1414', 11);
  g.save(); g.beginPath(); g.moveTo(-62 + ex, 62); g.quadraticCurveTo(ex, 70, 62 + ex, 58); g.quadraticCurveTo(54 + ex, 132, ex, 134); g.quadraticCurveTo(-56 + ex, 134, -62 + ex, 62); g.clip();
  g.fillStyle = '#ffffff'; g.fillRect(-70 + ex, 55, 140, 22); g.fillStyle = '#ff7a85'; g.beginPath(); g.ellipse(ex + 6, 132, 34, 22, 0, 0, 7); g.fill(); g.restore();
  g.fillStyle = 'rgba(255,140,140,0.18)'; for (const x of [-112, 120]) { g.beginPath(); g.ellipse(x + ex, 60, 24, 13, 0, 0, 7); g.fill(); }
  g.restore();
  return { hand: [hx, hy - 30] };
}
