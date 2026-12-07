// Channel art: node out/channel-art/render.mjs  (run in the shorts-video folder) -> out/channel-art/profile.png + banner.png
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(DIR, '../..'); const { chromium } = createRequire(import.meta.url)('playwright');
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(5174);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const [mode, w, h, name] of [['pfp', 800, 800, 'profile.png'], ['banner', 2560, 1440, 'banner.png']]) {
  const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => console.error('[page]', e.message));
  await p.goto(`http://localhost:5174/out/channel-art/index.html?mode=${mode}`); await p.waitForFunction('window.ready', null, { timeout: 180000 });
  await p.evaluate(() => document.fonts.ready); if (mode === 'banner') console.log(JSON.stringify(await p.evaluate(() => window.bounds()))); await p.screenshot({ path: path.join(DIR, name) }); console.log(path.join(DIR, name)); await p.close();
}
await b.close(); srv.close();
