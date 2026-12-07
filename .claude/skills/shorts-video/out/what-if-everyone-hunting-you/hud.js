// DOM HUD: 3-slot inventory bar (slam in, slot-machine reels, item reveal, crack), WANTED stamp, stat panels,
// thermal camera overlay, fingerprint scanner, endurance inset, people-in-space counter, BUT… card.
import * as THREE from 'three';
import { makeDiagram, toPx, fmt } from '/engine/kit/diagram.js';
const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const pop = (t0, t, d = 0.35) => { const u = (t - t0) / d; if (u <= 0) return 0; if (u >= 1) return 1; return 1 + Math.sin(u * Math.PI) * 0.35 * (1 - u) - (1 - u) ** 3; };
const ICON = {
  cloak: `<svg viewBox="0 0 100 100"><defs><linearGradient id="gc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a66d8"/><stop offset="1" stop-color="#1c2258"/></linearGradient></defs><path d="M50 8 C30 8 26 30 28 40 L12 92 L88 92 L72 40 C74 30 70 8 50 8Z" fill="url(#gc)" stroke="#0b0d22" stroke-width="5"/><path d="M38 34 Q50 22 62 34 Q58 48 50 48 Q42 48 38 34Z" fill="#0b0d22"/><circle cx="30" cy="70" r="3" fill="#dfe6ff"/><circle cx="62" cy="62" r="2.5" fill="#dfe6ff"/><circle cx="72" cy="82" r="3" fill="#dfe6ff"/><circle cx="46" cy="80" r="2" fill="#dfe6ff"/><path d="M14 88 L86 88" stroke="#e8c45c" stroke-width="5"/></svg>`,
  clone: `<svg viewBox="0 0 100 100"><g stroke="#111" stroke-width="7" stroke-linecap="round" fill="none"><circle cx="30" cy="24" r="11" fill="#1d1d22"/><path d="M30 35 L30 62 M30 44 L16 56 M30 44 L44 56 M30 62 L20 86 M30 62 L40 86"/><circle cx="70" cy="24" r="11" fill="#1d1d22"/><path d="M70 35 L70 62 M70 44 L56 56 M70 44 L84 56 M70 62 L60 86 M70 62 L80 86"/></g><path d="M22 38 L40 40" stroke="#e8202e" stroke-width="6"/><path d="M62 38 L80 40" stroke="#e8202e" stroke-width="6"/><path d="M44 18 L56 18 M52 12 L58 18 L52 24" stroke="#7dff7a" stroke-width="5" fill="none" stroke-linecap="round"/></svg>`,
  rocket: `<svg viewBox="0 0 100 100"><path d="M50 6 C66 20 70 44 66 70 L34 70 C30 44 34 20 50 6Z" fill="#f2f2f2" stroke="#111" stroke-width="5"/><path d="M34 52 L20 74 L34 70Z M66 52 L80 74 L66 70Z" fill="#e8202e" stroke="#111" stroke-width="4"/><circle cx="50" cy="38" r="8" fill="#5ad1ff" stroke="#111" stroke-width="4"/><path d="M40 72 Q50 100 60 72Z" fill="#ffb02a"/><path d="M45 72 Q50 88 55 72Z" fill="#fff4c0"/></svg>`,
  q: `<svg viewBox="0 0 100 100"><text x="50" y="76" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="78" fill="#ffffff" stroke="#000" stroke-width="5" paint-order="stroke">?</text></svg>`,
};
const REEL = ['cloak', 'clone', 'rocket', 'q'];
let D, el = {}, P = {}, V = new THREE.Vector3();
export function buildHud(stage, fx) {
  D = makeDiagram(stage); const cap = document.getElementById('cap');
  const css = document.createElement('style'); css.textContent = `
  .hu{position:absolute;left:0;top:0;pointer-events:none;font-family:Montserrat,sans-serif;font-weight:900;color:#fff}
  .inv{left:150px;top:118px;width:780px;height:230px;display:flex;gap:30px;justify-content:center}
  .slot{position:relative;width:220px;height:220px;border-radius:34px;background:linear-gradient(160deg,rgba(26,32,64,.94),rgba(6,8,22,.9));border:6px solid #ffd23a;box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 26px rgba(255,210,58,.45),inset 0 2px 0 rgba(255,255,255,.25);overflow:hidden}
  .slot .num{position:absolute;left:12px;top:6px;font-size:38px;color:#ffd23a;text-shadow:0 2px 0 #000;z-index:3}
  .slot .reel{position:absolute;left:0;top:0;width:100%}.slot .reel div{width:220px;height:220px;display:flex;align-items:center;justify-content:center}.slot .reel svg{width:160px;height:160px;filter:drop-shadow(0 6px 0 rgba(0,0,0,.45))}
  .slot .gl{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55),transparent 22%,transparent 78%,rgba(0,0,0,.55));z-index:2}
  .slot .x{position:absolute;inset:0;z-index:4;opacity:0}.slot .x svg{width:100%;height:100%}
  .slot.dead{border-color:#ff3d4d;box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 34px rgba(255,61,77,.7)}
  .inv-lab{left:0;top:66px;width:1080px;text-align:center;font-size:40px;letter-spacing:9px;color:#ffd23a;text-shadow:0 3px 0 #000,0 0 18px rgba(255,210,58,.6)}
  .stamp{left:540px;top:760px;font-size:190px;letter-spacing:6px;color:#ff2a3a;border:16px solid #ff2a3a;border-radius:28px;padding:0 40px;line-height:1.08;text-shadow:0 0 30px rgba(255,40,60,.6);box-shadow:0 0 50px rgba(255,40,60,.5),inset 0 0 30px rgba(255,40,60,.35);background:rgba(20,0,4,.35);transform-origin:50% 50%;opacity:0}
  .stamp small{display:block;font-size:54px;letter-spacing:5px;text-align:center;line-height:1.3;border-top:8px solid #ff2a3a;margin-bottom:12px}
  .card{left:540px;top:900px;font-size:250px;letter-spacing:10px;text-shadow:0 10px 0 #000,0 0 60px rgba(255,61,77,.8);color:#fff;opacity:0}
  .thermal{left:0;top:0;width:1080px;height:1920px;opacity:0}
  .thermal .tl{position:absolute;font-size:40px;letter-spacing:5px;color:#fff;text-shadow:0 0 10px #ff8a1e}
  .fp{left:0;top:0;opacity:0;width:420px;padding:22px 26px 26px;border-radius:26px;border:4px solid #5ad1ff;background:linear-gradient(160deg,rgba(18,26,54,.95),rgba(5,8,22,.9));box-shadow:0 14px 40px rgba(0,0,0,.5),0 0 30px rgba(90,209,255,.45)}
  .fp .lab{font-size:34px;letter-spacing:6px;color:#5ad1ff}.fp .row{display:flex;gap:16px;margin-top:14px}.fp .pr{position:relative;width:174px;height:200px;border-radius:16px;background:rgba(90,209,255,.08);border:3px solid rgba(90,209,255,.5)}
  .fp .pr svg{position:absolute;inset:10px;width:154px;height:180px}.fp .mk{position:absolute;right:-10px;top:-14px;font-size:70px;text-shadow:0 4px 0 #000;opacity:0}
  .fp .scan{position:absolute;left:0;right:0;height:6px;background:#7dff7a;box-shadow:0 0 18px #7dff7a}
  .fp .res{margin-top:16px;font-size:50px;letter-spacing:4px;text-align:center;border-radius:14px;padding:6px 0}`;
  document.head.appendChild(css);
  const mk = (cls, html) => { const d = document.createElement('div'); d.className = 'hu ' + cls; d.innerHTML = html; stage.insertBefore(d, cap); return d; };
  el.invLab = mk('inv-lab', 'PICK 3 ITEMS');
  el.inv = mk('inv', [0, 1, 2].map((i) => `<div class="slot"><span class="num">${i + 1}</span><div class="reel">${[...REEL, ...REEL, ...REEL].map((k) => `<div>${ICON[k]}</div>`).join('')}</div><div class="gl"></div><div class="x"><svg viewBox="0 0 220 220"><path d="M40 40 L180 180 M180 40 L40 180" stroke="#ff2a3a" stroke-width="26" stroke-linecap="round" style="filter:drop-shadow(0 4px 0 #000)"/><path d="M110 0 L98 60 L124 92 L104 140 L118 220" stroke="#fff" stroke-width="5" fill="none" opacity=".85"/></svg></div></div>`).join(''));
  el.slots = [...el.inv.querySelectorAll('.slot')].map((s) => ({ s, reel: s.querySelector('.reel'), x: s.querySelector('.x') }));
  el.stamp = mk('stamp', '<small>8,000,000,000 HUNTERS</small>WANTED');
  el.card = mk('card', 'BUT…');
  el.you = D.tag('YOU', D.C.red); el.youL = D.leader(D.C.red);
  P.hunt = D.panel({ label: 'HUNTERS', value: '0', unit: '', sub: 'EVERY HUMAN ON EARTH', color: D.C.red, bar: true });
  P.phone = D.panel({ label: 'PHONES', value: '0', unit: '', sub: 'ALL FILMING YOU', color: D.C.amber, bar: true });
  P.cam = D.panel({ label: 'CAMERAS', value: '0', unit: '', sub: 'CCTV WORLDWIDE', color: D.C.cyan, bar: true });
  P.endur = D.panel({ label: 'ENDURANCE HUNTERS', value: '0', unit: 'HOURS', sub: 'HUMANS RUN PREY TO EXHAUSTION', color: D.C.amber, bar: true });
  P.space = D.panel({ label: 'PEOPLE IN SPACE', value: '0', unit: '', sub: 'THE WHOLE POPULATION UP HERE', color: D.C.cyan, dots: 10 });
  // thermal camera overlay
  el.th = mk('thermal', `<svg width="1080" height="1920" style="position:absolute;left:0;top:0"><g stroke="#fff" stroke-width="8" fill="none" opacity=".9"><path d="M70 330 L70 250 L150 250"/><path d="M1010 330 L1010 250 L930 250"/><path d="M70 1340 L70 1420 L150 1420"/><path d="M1010 1340 L1010 1420 L930 1420"/></g>
    <g id="xh" stroke="#fff" stroke-width="5" fill="none"><circle r="70"/><path d="M-110 0 L-80 0 M80 0 L110 0 M0 -110 L0 -80 M0 80 L0 110"/></g>
    <defs><linearGradient id="tg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#14104a"/><stop offset=".35" stop-color="#8a1f78"/><stop offset=".7" stop-color="#ff7a1a"/><stop offset="1" stop-color="#fff6c8"/></linearGradient></defs><rect x="972" y="500" width="34" height="600" rx="8" fill="url(#tg)" stroke="#fff" stroke-width="3"/></svg>
    <div class="tl" style="left:110px;top:272px">● REC THERMAL</div><div class="tl" style="left:905px;top:450px">40°</div><div class="tl" style="left:905px;top:1110px">10°</div><div class="tl" id="tt" style="left:0;top:0;font-size:56px;opacity:0">37°C</div>`);
  el.xh = el.th.querySelector('#xh'); el.tt = el.th.querySelector('#tt');
  // fingerprint scanner
  const fpSvg = (s) => `<svg viewBox="0 0 154 180"><g fill="none" stroke="#5ad1ff" stroke-width="4" stroke-linecap="round">${Array.from({ length: 9 }, (_, i) => { const r = 12 + i * 8; const w = 1 + ((s * 7 + i * 3) % 5) * 0.06; return `<path d="M${77 - r * w} ${100 + i * 2} A${r * w} ${r * 1.15} 0 0 1 ${77 + r * w} ${100 - i * 2 + (s % 3) * 3}"/>`; }).join('')}<path d="M${50 + s * 6} 150 Q77 ${118 + s * 5} ${104 - s * 3} 152"/></g></svg>`;
  el.fp = mk('fp', `<div class="lab">FINGERPRINT SCAN</div><div class="row"><div class="pr">${fpSvg(0)}<i class="scan"></i><b class="mk">✓</b><div style="position:absolute;bottom:-46px;width:100%;text-align:center;font-size:26px;color:#9fb">REAL YOU</div></div><div class="pr">${fpSvg(3)}<i class="scan"></i><b class="mk">✗</b><div class="cid" style="position:absolute;bottom:-46px;width:100%;text-align:center;font-size:26px;color:#fbb">CLONE #01</div></div></div><div class="res" style="margin-top:58px">SCANNING…</div>`);
  el.fpMk = [...el.fp.querySelectorAll('.mk')]; el.fpScan = [...el.fp.querySelectorAll('.scan')]; el.fpRes = el.fp.querySelector('.res'); el.fpId = el.fp.querySelector('.cid'); el.fpPr = [...el.fp.querySelectorAll('.pr svg')];
  const ids = Array.from({ length: 8 }, (_, i) => fpSvg(i + 1)); el.fpIds = ids;
}
let lastId = -1;
export function updateHud(t, { camera, hero, T, thermal, set }) {
  // ---------- inventory ----------
  const invOn = t > T.slots - 0.05; const slam = pop(T.slots, t, 0.4); el.inv.style.opacity = invOn ? 1 : 0; el.invLab.style.opacity = invOn ? Math.min(1, (t - T.slots) * 3) * (t < T.item1 ? 1 : 0) + (t > T.end ? Math.min(1, (t - T.end) * 3) : 0) : 0;
  el.inv.style.transform = `translateY(${(1 - Math.min(1, slam)) * -260}px) scale(${0.7 + 0.3 * slam})`; el.inv.style.transformOrigin = '50% 0';
  const ITEM = [{ k: 'cloak', t: T.item1, x: T.crack1 }, { k: 'clone', t: T.item2, x: T.crack2 }, { k: 'rocket', t: T.item3, x: T.crack3 }];
  el.slots.forEach((S, i) => { const it = ITEM[i]; let idx, sp = 0;
    const spin = (t0, t1) => { const u = Math.max(0, Math.min(1, (t - t0) / (t1 - t0))); const e = 1 - (1 - u) ** 3; return e; };
    if (t < T.respin) { if (t < it.t) { const t1 = 5.0 + i * 0.25; const e = spin(T.slots + 0.15, t1); const target = 8 + 3 /* '?' in the 3rd copy */; idx = e * (target + 4 * 1) ; idx = Math.min(idx, 11); sp = 1 - e; }
      else { const e = spin(it.t, it.t + 0.55); const from = 11, to = 4 + 4 + REEL.indexOf(it.k); idx = from - (from - to) * e; sp = 1 - e; if (idx < to) idx = to; } }
    else { const e = spin(T.respin, T.respin + 1.2 + i * 0.2); const from = 4 + 4 + REEL.indexOf(it.k); idx = from + (11 - from + 0) * e; sp = 1 - e; }
    S.reel.style.transform = `translateY(${-idx * 220}px)`; S.reel.style.filter = sp > 0.05 ? `blur(${sp * 6}px)` : '';
    const dead = t > it.x && t < T.respin; const xk = pop(it.x, t, 0.3); S.x.style.opacity = dead ? 1 : 0; S.x.style.transform = `scale(${dead ? 1.6 - 0.6 * Math.min(1, xk) : 1})`; S.s.classList.toggle('dead', dead); S.s.style.opacity = dead ? 0.78 : 1;
    const bump = pop(it.t, t, 0.3) * (t < it.t + 0.4 ? 1 : 0); const sh = dead && t < it.x + 0.35 ? Math.sin(t * 90) * 10 * (1 - (t - it.x) / 0.35) : 0; S.s.style.transform = `translateX(${sh}px) scale(${1 + (t > it.t && t < it.t + 0.35 ? 0.12 * Math.sin((t - it.t) / 0.35 * Math.PI) : 0)})`; });
  // ---------- WANTED stamp ----------
  const st = (t0, t1) => { if (t < t0 || t > t1) return null; const u = (t - t0) / 0.16; return u < 1 ? 2.6 - 1.6 * u * u : 1 + 0.04 * Math.exp(-(t - t0 - 0.16) * 8) * Math.sin((t - t0) * 50); };
  const s1 = st(T.stamp, T.freeze1 + 0.35), s2 = st(T.stamp2, 99); const ss = s1 ?? s2; el.stamp.style.opacity = ss ? (s1 && t > T.freeze1 ? 1 - sm(T.freeze1, T.freeze1 + 0.35, t) : 1) : 0;
  if (ss) el.stamp.style.transform = `translate(-50%,-50%) rotate(-9deg) scale(${ss})`;
  // YOU tag to the hero's head during the freeze
  const youK = sm(0.92, 1.05, t) * (1 - sm(T.freeze1 - 0.1, T.freeze1 + 0.1, t)); if (youK > 0.01 && hero) { hero.head.getWorldPosition(V); V.y += 0.2; const [x, y] = toPx(camera, V); const tx = Math.min(x + 200, 760), ty = Math.max(y - 260, 430); el.youL.draw([x, y], [tx - 70, ty], youK, t); el.you.place(tx, ty, youK, 'l'); } else { el.youL.draw([0, 0], [0, 0], 0); el.you.place(0, 0, 0); }
  // ---------- stat panels ----------
  const cnt = (t0, d, n) => n * (1 - (1 - sm(t0, t0 + d, t)) ** 2);
  const pv = (t0) => Math.min(1, Math.max(0, (t - t0) * 3)) * (1 - sm(11.95, 12.2, t));
  { const k = pv(6.68); const v = cnt(6.75, 0.9, 8e9); P.hunt.set(fmt(v)); P.hunt.bar(v / 8e9); P.hunt.place(540, 470, k); }
  { const k = pv(8.36); const v = cnt(8.4, 0.9, 5e9); P.phone.set(fmt(v)); P.phone.bar(v / 8e9); P.phone.place(540, 760, k); }
  { const k = pv(10.16); const v = cnt(10.2, 0.9, 1e9); P.cam.set(fmt(v)); P.cam.bar(v / 8e9); P.cam.place(540, 1050, k); }
  { const k = Math.min(1, Math.max(0, (t - 30.6) * 3)) * (1 - sm(32.95, 33.2, t)); const v = cnt(30.7, 1.6, 6); P.endur.set(fmt(v) + '+'); P.endur.bar(v / 6); P.endur.place(540, 470, k); }
  { const k = Math.min(1, Math.max(0, (t - 37.6) * 3)) * (1 - sm(39.95, 40.2, t)); const v = Math.round(cnt(37.7, T.ten - 37.7, 10)); P.space.set(fmt(v)); P.space.dots(v); P.space.place(540, 560, k); }
  // ---------- BUT… card ----------
  { const k = t > T.but && t < T.but + 0.7 ? pop(T.but, t, 0.25) * (1 - sm(T.but + 0.45, T.but + 0.7, t)) : 0; el.card.style.opacity = Math.min(1, k * 1.5); el.card.style.transform = `translate(-50%,-50%) scale(${0.6 + 0.4 * k})`; }
  // ---------- thermal overlay ----------
  el.th.style.opacity = thermal ? 1 : 0;
  if (thermal && hero) { hero.head.getWorldPosition(V); V.y -= 0.5; const [x, y] = toPx(camera, V); const lock = sm(T.glow, T.glow + 0.3, t); const wx = x + Math.sin(t * 2.3) * 120 * (1 - lock) - 140 * (1 - lock), wy = y + Math.cos(t * 1.7) * 90 * (1 - lock) + 60 * (1 - lock);
    el.xh.setAttribute('transform', `translate(${wx},${wy}) scale(${1.25 - 0.35 * lock})`); el.xh.setAttribute('stroke', lock > 0.5 ? '#ff3d4d' : '#fff'); el.tt.style.opacity = lock; el.tt.style.transform = `translate(${wx + 100}px,${wy - 150}px)`; el.tt.style.color = '#fff6c8'; }
  // ---------- fingerprint scanner ----------
  { const on = t > T.scan - 0.2 && t < 27.4; const k = Math.min(1, Math.max(0, (t - (T.scan - 0.2)) * 3)) * (1 - sm(27.1, 27.4, t)); el.fp.style.opacity = on ? k : 0; el.fp.style.transformOrigin = '50% 0'; el.fp.style.transform = `translate(${330}px,${420 + (1 - k) * 30}px) scale(1.45)`;
    if (on) { const id = Math.min(7, Math.floor(Math.max(0, t - T.scan) / 0.27)); if (id !== lastId && t < T.match) { el.fpPr[1].outerHTML = el.fpIds[id]; el.fpPr = [...el.fp.querySelectorAll('.pr svg')]; el.fpId.textContent = `CLONE #${String(1 + id * 6).padStart(2, '0')}`; lastId = id; }
      const u = ((t - T.scan) % 0.27) / 0.27; el.fpScan.forEach((s) => { s.style.top = `${10 + u * 180}px`; s.style.opacity = t < T.match ? 1 : 0; });
      const matched = t > T.match; el.fpMk[1].style.opacity = !matched && u > 0.6 ? 1 : 0; el.fpMk[1].style.color = '#ff3d4d'; el.fpMk[0].style.opacity = matched ? 1 : 0; el.fpMk[0].style.color = '#7dff7a';
      el.fpRes.textContent = matched ? 'MATCH: REAL YOU' : 'NO MATCH'; el.fpRes.style.background = matched ? '#7dff7a' : 'rgba(255,61,77,.18)'; el.fpRes.style.color = matched ? '#06200a' : '#ff8a94'; } }
}
