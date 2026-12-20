// HUD: HUMANS vs ANIMALS scoreboard (tug bar, all video), stat panels, BUT… card. DOM over the canvas, kept above the captions.
import { makeDiagram, fmt } from '/engine/kit/diagram.js';
import { sm, kf } from '/engine/kit/util.js';
const pop = (t0, t, d = 0.35) => { const u = (t - t0) / d; if (u <= 0) return 0; if (u >= 1) return 1; return 1 + Math.sin(u * Math.PI) * 0.35 * (1 - u) - (1 - u) ** 3; };
const win = (t, a, b, f = 0.25) => sm(a, a + f, t) * (1 - sm(b - f, b, t));
let D, el = {}, P = {};
export function buildHud(stage) {
  D = makeDiagram(stage); const cap = document.getElementById('cap');
  const css = document.createElement('style'); css.textContent = `
  .hu{position:absolute;left:0;top:0;pointer-events:none;font-family:Montserrat,sans-serif;font-weight:900;color:#fff;opacity:0}
  .sb{left:70px;top:96px;width:940px;padding:18px 30px 22px;border-radius:30px;background:linear-gradient(160deg,rgba(18,26,54,.92),rgba(5,8,22,.86));border:5px solid rgba(255,255,255,.85);box-shadow:0 14px 40px rgba(0,0,0,.5),inset 0 2px 0 rgba(255,255,255,.2)}
  .sb .row{display:flex;justify-content:space-between;align-items:flex-end}
  .sb .tm{font-size:40px;letter-spacing:5px}.sb .tm small{display:block;font-size:26px;letter-spacing:4px;opacity:.8}
  .sb .h{color:#7dff7a;text-shadow:0 0 16px rgba(125,255,122,.6)}.sb .a{color:#ff4d5a;text-align:right;text-shadow:0 0 16px rgba(255,77,90,.6)}
  .sb .vs{font-size:46px;color:#ffd23a;text-shadow:0 3px 0 #000}
  .sb .bar{position:relative;height:34px;margin-top:14px;border-radius:18px;overflow:hidden;border:4px solid #fff;background:#ff4d5a}
  .sb .bar i{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,#3fd84a,#9dff7a)}
  .sb .bar b{position:absolute;top:-6px;width:16px;height:46px;border-radius:8px;background:#fff;box-shadow:0 0 16px #fff;transform:translateX(-8px)}
  .sb .bar:after{content:'';position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 40px,rgba(5,8,22,.35) 40px 44px)}
  .card{left:540px;top:860px;font-size:250px;letter-spacing:10px;text-shadow:0 10px 0 #000,0 0 60px rgba(255,61,77,.8)}`;
  document.head.appendChild(css);
  const mk = (cls, html) => { const d = document.createElement('div'); d.className = 'hu ' + cls; d.innerHTML = html; stage.insertBefore(d, cap); return d; };
  el.sb = mk('sb', `<div class="row"><div class="tm h"><small>HUMANS</small>8.2 BILLION</div><div class="vs">VS</div><div class="tm a"><small>ANIMALS</small><span class="an">EVERY ONE</span></div></div><div class="bar"><i></i><b></b></div>`);
  el.fill = el.sb.querySelector('.bar i'); el.knob = el.sb.querySelector('.bar b'); el.an = el.sb.querySelector('.an');
  el.card = mk('card', 'BUT…');
  P.dogs = D.panel({ label: 'DOGS ON EARTH', value: '0', unit: 'MILLION', sub: 'PETS + STRAYS', color: D.C.amber, bar: true });
  P.hens = D.panel({ label: 'CHICKENS', value: '0', unit: 'PER HUMAN', sub: '≈26 BILLION ALIVE', color: D.C.amber });
  P.dino = D.tag('DINOSAUR DESCENDANT', D.C.cyan); P.dinoL = D.leader(D.C.cyan);
  P.lions = D.panel({ label: 'WILD LIONS LEFT', value: '0', unit: '', sub: 'IN ALL OF AFRICA', color: D.C.red, bar: true });
  P.odds = D.panel({ label: 'WE OUTNUMBER THEM', value: '0', unit: ': 1', sub: '8.2 BILLION vs 25,000', color: D.C.lime });
  P.massH = D.panel({ label: 'HUMANS + FARM', value: '0', unit: '%', sub: 'OF ALL MAMMALS BY WEIGHT', color: D.C.lime, bar: true });
  P.massW = D.panel({ label: 'WILD MAMMALS', value: '0', unit: '%', sub: '', color: D.C.red, bar: true });
  P.ants = D.panel({ label: 'ANTS', value: '0', unit: 'PER HUMAN', sub: '20 QUADRILLION TOTAL', color: D.C.red });
  P.mosq = D.panel({ label: 'DEADLIEST ANIMAL', value: '0', unit: 'DEATHS/YR', sub: 'MALARIA · DENGUE · ZIKA', color: D.C.red, bar: true });
  P.dark = D.tag('⚡ POWER GRID: OFFLINE', D.C.red);
}
export function updateHud(t, { T, dinoAt }) {
  // scoreboard: humans' share of the tug bar
  const show = sm(4.9, 5.3, t) * (1 - sm(49.6, 49.9, t)); el.sb.style.opacity = show; el.sb.style.transform = `translateY(${(1 - show) * -40}px)`;
  const share = kf(t, [[5, 0.5], [8.4, 0.34], [13.8, 0.2], [17.8, 0.62], [22.6, 0.86], [26.5, 0.92], [28.0, 0.55], [33.2, 0.3], [37.6, 0.14], [42.8, 0.05]]);
  el.fill.style.width = `${share * 100}%`; el.knob.style.left = `${share * 100}%`; el.an.textContent = t > 28.5 ? 'WINNING' : t > 17.8 ? 'LOSING' : 'EVERY ONE';
  // BUT card
  const c = win(t, T.but, T.but + 1.3, 0.15); el.card.style.opacity = c; const s = 0.6 + 0.4 * pop(T.but, t, 0.3); el.card.style.transform = `translate(-50%,-50%) scale(${s}) rotate(-4deg)`;
  // panels (centre x, y; all above y≈1350)
  const k1 = win(t, 5.6, 8.55); P.dogs.place(540, 560, k1); P.dogs.set(fmt(900 * sm(5.6, 6.8, t))); P.dogs.bar(sm(5.6, 6.8, t) * 0.9);
  const k2 = win(t, 10.2, 12.9); P.hens.place(540, 560, k2); P.hens.set(String(Math.round(3 * sm(10.2, 10.9, t))));
  const k3 = win(t, 13.15, 14.15, 0.15); P.dino.place(dinoAt ? dinoAt[0] + 60 : 700, dinoAt ? dinoAt[1] - 260 : 600, k3, 'l'); if (dinoAt) P.dinoL.draw(dinoAt, [dinoAt[0] + 60, dinoAt[1] - 260], k3 * sm(13.15, 13.5, t), t); else P.dinoL.draw([0, 0], [0, 0], 0);
  const k4 = win(t, 14.9, 16.85); P.lions.place(540, 560, k4); P.lions.set(fmt(25000 * sm(14.9, 15.8, t))); P.lions.bar(0.08 * sm(14.9, 15.8, t));
  const k5 = win(t, 17.0, 19.55); P.odds.place(540, 560, k5); P.odds.set(fmt(330000 * sm(17.0, 18.2, t)));
  const k6 = win(t, 20.3, 24.45); const m = sm(22.0, 22.8, t); P.massH.place(300, 640, k6); P.massH.set(String(Math.round(96 * m))); P.massH.bar(0.96 * m);
  P.massW.place(800, 640, k6 * sm(22.3, 22.6, t)); P.massW.set(String(Math.round(4 * m))); P.massW.bar(0.04 * m);
  const k7 = win(t, 31.4, 33.75); P.ants.place(540, 520, k7); P.ants.set(fmt(2500000 * sm(31.4, 32.4, t)));
  const k8 = win(t, 36.2, 38.55); P.mosq.place(540, 560, k8); P.mosq.set(fmt(700000 * sm(36.2, 37.2, t))); P.mosq.bar(sm(36.2, 37.2, t));
  P.dark.place(540, 520, win(t, 42.0, 43.05, 0.15));
}
