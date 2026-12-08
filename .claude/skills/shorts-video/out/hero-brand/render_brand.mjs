// node out/hero-brand/render_brand.mjs <avatar|banner> [snap t1,t2,...]
// Renders L+X seconds of frames, crossfades the tail onto the head for a seamless loop, writes mp4 + gif + png.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const DIR = path.dirname(fileURLToPath(import.meta.url)); const ROOT = path.resolve(DIR, '../..');
const [mode = 'avatar', snap] = process.argv.slice(2); const req = createRequire(path.join(ROOT, 'package.json'));
const THREE_DIR = path.dirname(path.dirname(req.resolve('three')));
const roots = { '/three/': THREE_DIR, '/engine/': path.join(ROOT, 'engine'), '/project/': DIR };
const types = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const pre = Object.keys(roots).find((p) => u.startsWith(p));
  const f = pre && path.join(roots[pre], u.slice(pre.length)); if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(5174);
const { chromium } = req('playwright');
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 1500, height: 1080 } });
page.on('pageerror', (e) => console.error('[page]', e.message)); page.on('console', (m) => m.type() === 'error' && console.error('[page]', m.text()));
await page.goto(`http://localhost:5174/project/brand.html?m=${mode}`); await page.waitForFunction('window.ready', null, { timeout: 90000 });
const { W, H, L, X } = await page.evaluate('window.brand'); const clip = { x: 0, y: 0, width: W, height: H };
const out = path.join(DIR, mode); fs.mkdirSync(out, { recursive: true });
if (snap) { for (const t of snap.split(',').map(Number)) { await page.evaluate((t) => window.renderFrame(t), t); await page.screenshot({ path: path.join(out, `snap_${t}.png`), clip }); } }
else {
  const fr = path.join(out, 'frames'); fs.rmSync(fr, { recursive: true, force: true }); fs.mkdirSync(fr);
  const fps = 30, n = Math.round((L + X) * fps);
  for (let i = 0; i < n; i++) { await page.evaluate((t) => window.renderFrame(t), i / fps); await page.screenshot({ path: path.join(fr, `r_${String(i).padStart(4, '0')}.png`), clip }); if (i % 15 === 0) process.stdout.write(`\r${Math.round(100 * i / n)}%`); }
  execFileSync('python3', [path.join(DIR, 'loop.py'), fr, String(L), String(X), String(fps)], { stdio: 'inherit' });
  const lp = path.join(fr, 'l_%04d.png');
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(fps), '-i', lp, '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(DIR, `${mode}.mp4`)]);
  const gw = mode === 'avatar' ? 540 : 1500;
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(fps), '-i', lp, '-vf', `fps=20,scale=${gw}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a`, '-loop', '0', path.join(DIR, `${mode}.gif`)]);
  fs.copyFileSync(path.join(fr, 'l_0001.png'), path.join(DIR, `${mode}.png`));
}
await browser.close(); server.close(); console.log('\ndone', mode);
