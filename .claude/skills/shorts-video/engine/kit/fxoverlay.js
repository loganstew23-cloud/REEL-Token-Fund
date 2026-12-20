// FX overlay kit (from "The Day Keeps Restarting"): screen-space energy on top of the 3D frame (below captions).
//   const fx = makeFxOverlay(stage);
//   fx.burst('POP!', t0, { x: 540, y: 820, color: '#ffd23a', rot: -8, size: 150, dur: 0.9, star: '#ff3d4d' })   comic sound-word with starburst
//   fx.speed(a, b, { mode: 'radial' | 'up', amt })    speed lines between a and b
//   fx.leak(t0, { dur, hue })                         warm light-leak sweep (put it on cuts)
//   fx.update(t)                                     call every frame
const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const back = (k) => { const c = 2.2; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2; }; // overshoot pop
export function makeFxOverlay(stage) {
  if (!document.getElementById('fxo-css')) { const st = document.createElement('style'); st.id = 'fxo-css'; st.textContent = `
    .fxo{position:absolute;inset:0;pointer-events:none;overflow:hidden}
    .fxo-b{position:absolute;left:0;top:0;transform-origin:50% 50%;will-change:transform,opacity;opacity:0}
    .fxo-b svg{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);overflow:visible}
    .fxo-b span{position:relative;display:block;font:900 var(--s) Montserrat,Poppins,'Arial Black',sans-serif;letter-spacing:2px;white-space:nowrap;
      color:var(--c);-webkit-text-stroke:calc(var(--s)*0.09) #111;paint-order:stroke fill;text-shadow:0 calc(var(--s)*0.06) 0 #111,0 0 calc(var(--s)*0.3) rgba(0,0,0,.35)}
    .fxo canvas{position:absolute;inset:0;width:100%;height:100%}`; document.head.appendChild(st); }
  const root = document.createElement('div'); root.className = 'fxo'; const cap = document.getElementById('cap'); stage.insertBefore(root, cap ?? null);
  const cv = document.createElement('canvas'); cv.width = 540; cv.height = 960; root.appendChild(cv); const g = cv.getContext('2d');
  const leakEl = document.createElement('div'); leakEl.style.cssText = 'position:absolute;inset:-20%;mix-blend-mode:screen;opacity:0'; root.appendChild(leakEl);
  const bursts = [], speeds = [], leaks = [];
  const star = (n, r0, r1, col) => { let d = ''; for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2, r = i % 2 ? r0 : r1 * (0.85 + 0.15 * Math.sin(i * 7.7)); d += `${i ? 'L' : 'M'}${(Math.cos(a) * r).toFixed(1)},${(Math.sin(a) * r).toFixed(1)}`; }
    return `<svg width="10" height="10"><path d="${d}Z" fill="${col}" stroke="#111" stroke-width="10" stroke-linejoin="round"/></svg>`; };
  return {
    burst(text, t0, o = {}) { const el = document.createElement('div'); el.className = 'fxo-b'; const size = o.size ?? 140;
      el.style.setProperty('--s', size + 'px'); el.style.setProperty('--c', o.color ?? '#ffd23a');
      const w = text.length * size * 0.62; el.innerHTML = (o.star === false ? '' : star(o.points ?? 14, w * 0.42 + size * 0.2, w * 0.62 + size * 0.5, o.star ?? '#ff3d4d')) + `<span>${text}</span>`;
      root.appendChild(el); bursts.push({ el, t0, dur: o.dur ?? 0.9, x: o.x ?? 540, y: o.y ?? 820, rot: o.rot ?? -6, shake: o.shake ?? 1, at: o.at, hw: Math.min(470, text.length * size * 0.38 + 40) }); return el; },
    speed(a, b, o = {}) { speeds.push({ a, b, mode: o.mode ?? 'radial', amt: o.amt ?? 1, col: o.col ?? '255,255,255' }); },
    leak(t0, o = {}) { leaks.push({ t0, dur: o.dur ?? 0.8, hue: o.hue ?? 28 }); },
    update(t, project) {
      for (const b of bursts) { const u = t - b.t0, on = u > 0 && u < b.dur; b.el.style.opacity = on ? Math.min(1, 1 - sm(b.dur - 0.18, b.dur, u)) : 0; if (!on) continue;
        const k = back(Math.min(1, u / 0.22)), wob = Math.sin(u * 30) * 3 * Math.exp(-u * 5) * b.shake; let x = b.x, y = b.y; if (b.at && project) { const p = project(b.at, t); if (p) { x = p[0]; y = p[1]; } } const hw = b.hw; x = Math.min(1080 - hw, Math.max(hw, x)); y = Math.min(1300, Math.max(260, y));
        b.el.style.transform = `translate(${x}px,${y}px) translate(-50%,-50%) rotate(${b.rot + wob}deg) scale(${Math.max(0.01, k * (1 + 0.04 * u))})`; }
      g.clearRect(0, 0, 540, 960);
      for (const s of speeds) { const k = sm(s.a, s.a + 0.2, t) * (1 - sm(s.b - 0.2, s.b, t)) * s.amt; if (k <= 0.01) continue; const fr = Math.floor(t * 30);
        for (let i = 0; i < 70; i++) { const h = Math.sin(i * 91.7 + fr * 13.1) * 43758.5; const r = h - Math.floor(h); if (r > 0.55) continue; const h2 = Math.sin(i * 12.9 + fr * 7.3) * 9631.7, q = h2 - Math.floor(h2);
          g.strokeStyle = `rgba(${s.col},${(0.25 + q * 0.45) * k})`; g.lineWidth = 1 + q * 3; g.beginPath();
          if (s.mode === 'radial') { const a = (i / 70) * Math.PI * 2 + q * 0.08, r0 = 260 + q * 160, r1 = r0 + 120 + q * 260; g.moveTo(270 + Math.cos(a) * r0, 480 + Math.sin(a) * r0 * 1.5); g.lineTo(270 + Math.cos(a) * r1, 480 + Math.sin(a) * r1 * 1.5); }
          else { const x = (i / 70) * 540 + q * 8; if (Math.abs(x - 270) < 90) continue; const y0 = ((q * 960 + t * 1800 * (0.6 + q)) % 1260) - 150; g.moveTo(x, y0); g.lineTo(x, y0 + 80 + q * 160); }
          g.stroke(); } }
      let lk = 0, hue = 28; for (const l of leaks) { const u = (t - l.t0) / l.dur; if (u > 0 && u < 1) { lk = Math.max(lk, Math.sin(Math.PI * u)); hue = l.hue; leakEl.style.transform = `translateX(${(-30 + 60 * u).toFixed(1)}%) rotate(-12deg)`; } }
      leakEl.style.opacity = (lk * 0.55).toFixed(3); if (lk > 0) leakEl.style.background = `radial-gradient(ellipse 45% 60% at 30% 40%, hsla(${hue},100%,62%,.9), hsla(${hue + 20},100%,55%,.35) 45%, transparent 70%), radial-gradient(ellipse 30% 40% at 75% 70%, hsla(${hue - 18},100%,65%,.6), transparent 70%)`;
    } };
}
