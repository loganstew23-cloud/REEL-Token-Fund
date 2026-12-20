// node scripts/render.mjs <projectDir> [voice.mp3] [--preview]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const PORT = +(process.env.PORT || 5173);
const args = process.argv.slice(2); const preview = args.includes('--preview');
const [proj, voice] = args.filter((a) => !a.startsWith('--'));
if (!proj) { console.log('usage: node scripts/render.mjs <projectDir> [voice.mp3] [--preview]'); process.exit(1); }
const req = createRequire(import.meta.url);
const THREE_DIR = path.dirname(path.dirname(req.resolve('three')));
const roots = { '/three/': THREE_DIR, '/engine/': path.join(ROOT, 'engine'), '/project/': path.resolve(proj), '/assets/': path.join(ROOT, 'assets') };
const types = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const pre = Object.keys(roots).find((p) => u.startsWith(p));
  const f = u === '/' ? path.join(ROOT, 'engine/index.html') : pre && path.join(roots[pre], u.slice(pre.length));
  if (u === '/project/words.json' && !fs.existsSync(f)) { r.writeHead(200); return r.end('null'); }
  if (!f || !f.startsWith(pre ? roots[pre] : ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(PORT);
if (preview) { console.log(`Preview: http://localhost:${PORT}`); }
else {
  const { chromium } = req('playwright');
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', (m) => m.type() === 'error' && console.error('[page]', m.text()));
  page.on('pageerror', (e) => console.error('[page]', e.message));
  await page.goto(`http://localhost:${PORT}/`); await page.waitForFunction('window.ready', null, { timeout: 60000 });
  const { duration, fps, sfx } = await page.evaluate('window.short');
  const out = path.join(proj, 'short.mp4'), silent = process.env.SEG || path.join(proj, '.video.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-maxrate', '10M', '-bufsize', '20M', '-profile:v', 'high', '-level', '4.1', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(duration * fps);
  // parallel chunks: FRAMES=a:b SEG=file renders only frames [a,b) to SEG (no audio); see scripts/render_par.sh
  const [fa, fb] = (process.env.FRAMES || `0:${n}`).split(':').map(Number);
  for (let i = fa; i < Math.min(n, fb); i++) {
    await page.evaluate((t) => window.renderFrame(t), i / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % fps === 0) process.stdout.write(`\r${Math.round(100 * (i - fa) / (Math.min(n, fb) - fa))}%`);
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await browser.close(); server.close();
  if (process.env.SEG) { console.log(`\nSegment done: ${silent}`); process.exit(0); }
  // audio: voice + a pink-noise whoosh at each swoosh/whip. Output is phone-safe: <=10 Mbps High@4.1, 48 kHz AAC, index up front
  // (a 22 Mbps file with the index at the end made phone players drop audio at ~8 s)
  const inputs = ['-i', silent], filters = [], labels = [];
  if (voice) { inputs.push('-i', voice); labels.push('[1:a]'); }
  sfx.forEach((t, k) => {
    inputs.push('-f', 'lavfi', '-t', '0.6', '-i', 'anoisesrc=c=pink:a=0.5');
    const idx = inputs.filter((x) => x === '-i').length - 1;
    filters.push(`[${idx}:a]highpass=f=400,lowpass=f=6000,afade=t=in:d=0.25,afade=t=out:st=0.3:d=0.3,volume=0.6,adelay=${Math.round(t * 1000)}:all=1[w${k}]`);
    labels.push(`[w${k}]`);
  });
  const fc = labels.length ? [...filters, `${labels.join('')}amix=inputs=${labels.length}:normalize=0,apad[a]`].join(';') : null;
  const a = fc ? ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest'] : ['-c', 'copy'];
  await new Promise((r) => spawn('ffmpeg', ['-y', '-loglevel', 'error', ...inputs, ...a, '-c:v', 'copy', '-movflags', '+faststart', out], { stdio: 'inherit' }).on('close', r));
  fs.rmSync(silent); console.log(`\nDone: ${out}`);
}
