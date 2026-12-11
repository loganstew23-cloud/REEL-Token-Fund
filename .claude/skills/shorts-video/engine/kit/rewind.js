// VHS rewind / time-glitch overlay (from "The Day Keeps Restarting"): DOM layer over the canvas, under the captions.
// Scanlines, rolling tracking band, chroma noise, white-noise grain, "◀◀ REWIND" OSD + timecode running backwards.
// Pair with post.frame({ ca, blur }) for the RGB split / smear. Deterministic per t (safe for frame rendering).
//   const vhs = makeRewind(document.getElementById('stage')); vhs.update(t, k /*0..1 strength*/, { label: '◀◀ REWIND', time: '15:07:00' })
export function makeRewind(stage) {
  const cap = document.getElementById('cap');
  const wrap = document.createElement('div'); wrap.style.cssText = 'position:absolute;inset:0;pointer-events:none;opacity:0;mix-blend-mode:normal'; stage.insertBefore(wrap, cap);
  const cv = document.createElement('canvas'); cv.width = 270; cv.height = 480; cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;mix-blend-mode:screen;opacity:.55'; wrap.appendChild(cv);
  const lines = document.createElement('div'); lines.style.cssText = 'position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.28) 0 3px,transparent 3px 7px)'; wrap.appendChild(lines);
  const band = document.createElement('div'); band.style.cssText = 'position:absolute;left:0;right:0;height:150px;background:linear-gradient(transparent,rgba(255,255,255,.35) 40%,rgba(120,200,255,.25) 60%,transparent);filter:blur(2px)'; wrap.appendChild(band);
  const osd = document.createElement('div'); osd.style.cssText = 'position:absolute;left:64px;top:150px;font:900 92px/1 Montserrat,monospace;color:#fff;letter-spacing:4px;text-shadow:5px 0 #ff2a5a,-5px 0 #2ad4ff,0 0 24px rgba(255,255,255,.6)'; wrap.appendChild(osd);
  const tc = document.createElement('div'); tc.style.cssText = 'position:absolute;right:64px;top:166px;font:900 60px/1 Montserrat,monospace;color:#fff;letter-spacing:3px;text-shadow:4px 0 #ff2a5a,-4px 0 #2ad4ff'; wrap.appendChild(tc);
  const x = cv.getContext('2d'), img = x.createImageData(270, 480);
  return { el: wrap,
    update(t, k, o = {}) { wrap.style.opacity = Math.min(1, k * 1.4); if (k <= 0.001) return;
      osd.textContent = o.label ?? '◀◀ REWIND'; tc.textContent = o.time ?? ''; osd.style.opacity = tc.style.opacity = (Math.floor(t * 4) % 2 || o.steady) ? 1 : 0.35;
      band.style.top = `${((t * 0.9) % 1.2 - 0.1) * 1920}px`;
      const f = Math.floor(t * 30), d = img.data; let s = (f * 2654435761) >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
      for (let y = 0; y < 480; y++) { const streak = rnd() < 0.02 * k ? 1 : 0, shift = rnd() < 0.04 ? 1 : 0; for (let xx = 0; xx < 270; xx++) { const i = (y * 270 + xx) * 4, n = rnd();
        const v = streak ? 200 + n * 55 : n < 0.06 * k ? 255 * n * 12 : 0; d[i] = v + (shift ? 60 : 0); d[i + 1] = v; d[i + 2] = v + (shift ? 0 : 40) * n; d[i + 3] = 255; } }
      x.putImageData(img, 0, 0); cv.style.transform = `translateX(${(Math.sin(t * 53) * 6 * k).toFixed(1)}px)`; } };
}
