// Blueprint diagram overlay (L8, restyled L9: grid-glass panels, accent stripe, gradient numbers, segmented bars, arrowed dims): glass panels with corner brackets, draw-on leader lines to 3D anchors,
// dimension lines with end ticks, count-up numbers, progress bars and dot grids. DOM/SVG over the canvas,
// kept above the caption band (y < 70%). All elements are driven per frame (deterministic for rendering).
//   const D = makeDiagram(stage); const p = D.panel({ label: 'WEIGHT', value: '0', unit: 'TONS', color: D.C.cyan });
//   p.place(x, y, show); p.set(text); D.leader(color).draw([x1,y1],[x2,y2], k); D.dim(color, '20 KM').draw(a, b, k)
export const C = { cyan: '#5ad1ff', amber: '#ffb02a', red: '#ff3d4d', white: '#ffffff', lime: '#7dff7a' };
const NS = 'http://www.w3.org/2000/svg';
export function makeDiagram(stage) {
  const css = document.createElement('style');
  css.textContent = `.dg{position:absolute;left:0;top:0;transform-origin:0 0;font-family:Montserrat,sans-serif;font-weight:900;color:#fff;pointer-events:none;opacity:0;white-space:nowrap}
  .dg-panel{background:linear-gradient(rgba(255,255,255,.045) 2px,transparent 2px) 0 0/28px 28px,linear-gradient(90deg,rgba(255,255,255,.045) 2px,transparent 2px) 0 0/28px 28px,linear-gradient(160deg,rgba(18,26,54,.93),rgba(5,8,22,.88));
    border:3px solid color-mix(in srgb,var(--c) 85%,#fff);border-radius:22px;padding:16px 38px 18px 44px;box-shadow:0 14px 40px rgba(0,0,0,.45),0 0 30px color-mix(in srgb,var(--c) 40%,transparent),inset 0 1px 0 rgba(255,255,255,.18)}
  .dg-panel>i.st{position:absolute;left:0;top:18px;bottom:18px;width:9px;border-radius:0 6px 6px 0;background:linear-gradient(var(--c),color-mix(in srgb,var(--c) 40%,#000));box-shadow:0 0 14px var(--c)}
  .dg-panel:before,.dg-panel:after{content:'';position:absolute;width:30px;height:30px;border:6px solid var(--c)}
  .dg-panel:before{left:-11px;top:-11px;border-right:0;border-bottom:0;border-radius:12px 0 0 0}.dg-panel:after{right:-11px;bottom:-11px;border-left:0;border-top:0;border-radius:0 0 12px 0}
  .dg-lab{font-size:34px;letter-spacing:7px;color:var(--c);text-shadow:0 0 14px color-mix(in srgb,var(--c) 70%,transparent);display:flex;align-items:center;gap:14px}
  .dg-lab:before{content:'';width:16px;height:16px;border-radius:4px;background:var(--c);box-shadow:0 0 10px var(--c);flex:none}
  .dg-val{font-size:116px;line-height:1.04;letter-spacing:-1px;background:linear-gradient(180deg,#fff 30%,color-mix(in srgb,var(--c) 45%,#fff));-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 5px 0 rgba(0,0,0,.5))}
  .dg-unit{font-size:46px;color:var(--c);margin-left:14px;letter-spacing:2px}
  .dg-sub{font-size:31px;color:rgba(235,242,255,.82);letter-spacing:3px;margin-top:6px;padding-top:8px;border-top:2px solid rgba(255,255,255,.14)}
  .dg-tag{background:linear-gradient(160deg,rgba(18,26,54,.92),rgba(5,8,22,.86));border:3px solid var(--c);border-left:12px solid var(--c);border-radius:12px;padding:8px 24px 8px 18px;font-size:46px;letter-spacing:3px;box-shadow:0 8px 24px rgba(0,0,0,.4),0 0 16px color-mix(in srgb,var(--c) 40%,transparent)}
  .dg-bar{height:26px;border:3px solid var(--c);border-radius:14px;margin-top:12px;overflow:hidden;background:rgba(255,255,255,.06);position:relative}
  .dg-bar i{display:block;height:100%;background:linear-gradient(90deg,color-mix(in srgb,var(--c) 55%,#000),var(--c));box-shadow:0 0 18px var(--c)}
  .dg-bar:after{content:'';position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 30px,rgba(5,8,22,.75) 30px 34px)}
  .dg-dots{display:grid;grid-template-columns:repeat(20,18px);gap:6px;margin-top:12px}.dg-dots b{width:18px;height:18px;border-radius:50%;background:var(--c);opacity:.12}.dg-dots b.on{opacity:1;box-shadow:0 0 8px var(--c)}`;
  document.head.appendChild(css);
  const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('width', 1080); svg.setAttribute('height', 1920); svg.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none';
  const cap = document.getElementById('cap'); stage.insertBefore(svg, cap);
  const mkDiv = (cls, html, color) => { const d = document.createElement('div'); d.className = 'dg ' + cls; d.innerHTML = html; d.style.setProperty('--c', color); stage.insertBefore(d, cap); return d; };
  const placer = (d) => (x, y, show = 1, anchor = 'c') => { // anchor: c (centre), l (left edge), r (right edge)
    const w = d.offsetWidth, h = d.offsetHeight; const ox = anchor === 'c' ? -w / 2 : anchor === 'r' ? -w : 0;
    const s = 0.82 + 0.18 * Math.min(1, show * 1.4); d.style.opacity = Math.min(1, show * 1.6);
    const left = Math.max(24, Math.min(1056 - w * s, x + ox * s)); d.style.transform = `translate(${left}px,${y - h / 2 * s + (1 - show) * 30}px) scale(${s})`; };
  return {
    C,
    panel({ label = '', value = '', unit = '', sub = '', color = C.cyan, bar = false, dots = 0 }) {
      const d = mkDiv('dg-panel', `<i class="st"></i><div class="dg-lab">${label}</div><div><span class="dg-val">${value}</span><span class="dg-unit">${unit}</span></div>${sub ? `<div class="dg-sub">${sub}</div>` : ''}${bar ? '<div class="dg-bar"><i style="width:0%"></i></div>' : ''}${dots ? `<div class="dg-dots">${'<b></b>'.repeat(dots)}</div>` : ''}`, color);
      const val = d.querySelector('.dg-val'), bi = d.querySelector('.dg-bar i'), ds = [...d.querySelectorAll('.dg-dots b')];
      return { d, place: placer(d), set: (v) => { if (val.textContent !== v) val.textContent = v; }, bar: (k) => bi && (bi.style.width = `${(k * 100).toFixed(1)}%`), dots: (n) => ds.forEach((b, i) => b.classList.toggle('on', i < n)) };
    },
    tag(text, color = C.cyan) { const d = mkDiv('dg-tag', text, color); return { d, place: placer(d) }; },
    leader(color = C.cyan) { // elbow line from a 3D anchor (dot + ring) to a label
      const g = document.createElementNS(NS, 'g'); svg.appendChild(g);
      const p = document.createElementNS(NS, 'path'); p.setAttribute('fill', 'none'); p.setAttribute('stroke', color); p.setAttribute('stroke-width', 5); p.setAttribute('stroke-linecap', 'round'); p.style.filter = `drop-shadow(0 0 6px ${color})`; g.appendChild(p);
      const dot = document.createElementNS(NS, 'circle'); dot.setAttribute('r', 9); dot.setAttribute('fill', color); g.appendChild(dot);
      const ring = document.createElementNS(NS, 'circle'); ring.setAttribute('fill', 'none'); ring.setAttribute('stroke', color); ring.setAttribute('stroke-width', 3); g.appendChild(ring);
      return { draw([x1, y1], [x2, y2], k, t = 0) {
        g.style.opacity = k > 0.001 ? 1 : 0; if (k <= 0.001) return; const mx = x1 + (x2 - x1) * 0.35;
        const pts = [[x1, y1], [mx, y2], [x2, y2]]; const L = Math.hypot(mx - x1, y2 - y1) + Math.abs(x2 - mx);
        p.setAttribute('d', `M${x1},${y1} L${mx},${y2} L${x2},${y2}`); p.setAttribute('stroke-dasharray', `${L}`); p.setAttribute('stroke-dashoffset', `${L * (1 - Math.min(1, k))}`);
        dot.setAttribute('cx', x1); dot.setAttribute('cy', y1); ring.setAttribute('cx', x1); ring.setAttribute('cy', y1); const rr = 14 + ((t * 1.2) % 1) * 22; ring.setAttribute('r', rr); ring.setAttribute('opacity', (1 - ((t * 1.2) % 1)) * Math.min(1, k));
      } };
    },
    dim(color = C.cyan, text = '') { // dimension line between two points, ticks at the ends, label centred above
      const g = document.createElementNS(NS, 'g'); svg.appendChild(g); const mk = () => { const l = document.createElementNS(NS, 'line'); l.setAttribute('stroke', color); l.setAttribute('stroke-width', 5); l.setAttribute('stroke-linecap', 'round'); l.style.filter = `drop-shadow(0 0 6px ${color})`; g.appendChild(l); return l; };
      const main = mk(), t1 = mk(), t2 = mk(); const lab = this.tag(text, color);
      const heads = [0, 1].map(() => { const h = document.createElementNS(NS, 'path'); h.setAttribute('fill', color); h.style.filter = `drop-shadow(0 0 6px ${color})`; g.appendChild(h); return h; });
      return { draw([x1, y1], [x2, y2], k, off = 0) {
        g.style.opacity = k > 0.001 ? 1 : 0; lab.place(0, 0, 0); if (k <= 0.001) return;
        const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L; const cx = (x1 + x2) / 2, cy = (y1 + y2) / 2, e = Math.min(1, k);
        const ax = cx - dx / 2 * e + nx * off, ay = cy - dy / 2 * e + ny * off, bx = cx + dx / 2 * e + nx * off, by = cy + dy / 2 * e + ny * off;
        main.setAttribute('x1', ax); main.setAttribute('y1', ay); main.setAttribute('x2', bx); main.setAttribute('y2', by);
        const ux = dx / L, uy = dy / L; heads[0].setAttribute('d', `M${ax},${ay} L${ax + ux * 30 + nx * 13},${ay + uy * 30 + ny * 13} L${ax + ux * 30 - nx * 13},${ay + uy * 30 - ny * 13}Z`); heads[1].setAttribute('d', `M${bx},${by} L${bx - ux * 30 + nx * 13},${by - uy * 30 + ny * 13} L${bx - ux * 30 - nx * 13},${by - uy * 30 - ny * 13}Z`);
        for (const [l, x, y] of [[t1, ax, ay], [t2, bx, by]]) { l.setAttribute('x1', x - nx * 18); l.setAttribute('y1', y - ny * 18); l.setAttribute('x2', x + nx * 18); l.setAttribute('y2', y + ny * 18); }
        lab.place(cx + nx * (off + 52), cy + ny * (off + 52), Math.max(0, (k - 0.5) * 2));
      } };
    },
    arrow(color = C.amber) { // thick arrow with head
      const p = document.createElementNS(NS, 'path'); p.setAttribute('fill', color); p.style.filter = `drop-shadow(0 0 8px ${color})`; svg.appendChild(p);
      return { draw([x1, y1], [x2, y2], k, w = 16) {
        p.style.opacity = k > 0.001 ? 1 : 0; if (k <= 0.001) return; const ex = x1 + (x2 - x1) * k, ey = y1 + (y2 - y1) * k; const dx = ex - x1, dy = ey - y1, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, nx = -uy, ny = ux, hl = Math.min(L, w * 3.2);
        const bx = ex - ux * hl, by = ey - uy * hl;
        p.setAttribute('d', `M${x1 + nx * w / 2},${y1 + ny * w / 2} L${bx + nx * w / 2},${by + ny * w / 2} L${bx + nx * w * 1.6},${by + ny * w * 1.6} L${ex},${ey} L${bx - nx * w * 1.6},${by - ny * w * 1.6} L${bx - nx * w / 2},${by - ny * w / 2} L${x1 - nx * w / 2},${y1 - ny * w / 2} Z`);
      } };
    },
  };
}
// world -> stage pixels
export function toPx(cam, v) { const p = v.clone().project(cam); return [(p.x * 0.5 + 0.5) * 1080, (1 - (p.y * 0.5 + 0.5)) * 1920]; }
export const fmt = (n) => Math.round(n).toLocaleString('en-US');
