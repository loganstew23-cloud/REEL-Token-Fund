// Self-review snapshots: node scripts/snap.mjs <projectDir> <outDir> t1 t2 ...  → outDir/f_<t>.jpg + sheet.jpg (if python3+PIL)
// Frames render in parallel browsers (SNAP_WORKERS, default = CPU cores, max 6).
import { spawn, execFileSync } from 'node:child_process'; import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import os from 'node:os';
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url))); const req = createRequire(import.meta.url); const { chromium } = req('playwright');
const [proj, out, ...ts] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const srv = spawn('node', [path.join(ROOT, 'scripts/render.mjs'), proj, '--preview'], { stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1200));
const W = Math.max(1, Math.min(+(process.env.SNAP_WORKERS || os.cpus().length), 6, Math.ceil(ts.length / 2))); // parallel browsers, frames split round-robin
await Promise.all(Array.from({ length: W }, async (_, k) => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  if (!k) { p.on('pageerror', (e) => console.error('[page]', e.message)); p.on('console', (m) => m.type() === 'error' && console.error('[page]', m.text())); }
  await p.goto(`http://localhost:${process.env.PORT || 5173}/`); await p.waitForFunction('window.ready', null, { timeout: 180000 });
  for (const t of ts.filter((_, i) => i % W === k)) { await p.evaluate((t) => window.renderFrame(t), +t); await p.screenshot({ path: `${out}/f_${t}.jpg`, type: 'jpeg', quality: 80 }); }
  await b.close(); })); srv.kill();
try { execFileSync('python3', ['-c', `from PIL import Image\nts=${JSON.stringify(ts)}\nn=len(ts);c=min(8,n);r=(n+c-1)//c\nW=Image.new('RGB',(270*c,480*r),'white')\nfor i,t in enumerate(ts): W.paste(Image.open('${out}/f_'+t+'.jpg').resize((270,480)),((i%c)*270,(i//c)*480))\nW.save('${out}/sheet.jpg',quality=85)`]); console.log(`${out}/sheet.jpg`); } catch { }
