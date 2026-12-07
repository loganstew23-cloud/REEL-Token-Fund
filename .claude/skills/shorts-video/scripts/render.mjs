// node scripts/render.mjs <projectDir> [voice.mp3] [--preview] [--workers N] [--seconds S] [--phone]
// --phone: also encode short_phone.mp4 (the final deliverable) and delete short.mp4.
// --workers: N browsers render frame ranges in parallel (default = CPU cores, max 6), segments joined losslessly. Frames must be a pure
// function of t (smooth() resamples, so it is); each worker still pre-rolls 0.5 s before its range for safety. --seconds: render only the first S s (speed tests).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { spawn } from 'node:child_process'; import os from 'node:os'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const PORT = +(process.env.PORT || 5173);
const args = process.argv.slice(2); const preview = args.includes('--preview');
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : +args[i + 1]; };
const WORKERS = Math.max(1, Math.min(6, opt('--workers', os.cpus().length))), SECS = opt('--seconds', 0);
const [proj, voice] = args.filter((a, i) => !a.startsWith('--') && !['--workers', '--seconds'].includes(args[i - 1]));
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
  const open = async () => { const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    page.on('console', (m) => m.type() === 'error' && console.error('[page]', m.text()));
    page.on('pageerror', (e) => console.error('[page]', e.message));
    await page.goto(`http://localhost:${PORT}/`); await page.waitForFunction('window.ready', null, { timeout: 120000 }); return { browser, page }; };
  const first = await open();
  const { duration, fps, sfx } = await first.page.evaluate('window.short');
  const out = path.join(proj, 'short.mp4'), silent = path.join(proj, '.video.mp4');
  const n = Math.round((SECS ? Math.min(SECS, duration) : duration) * fps), W = Math.min(WORKERS, Math.max(1, Math.floor(n / fps)));
  const seg = (k) => path.join(proj, `.seg${k}.mp4`); let done = 0; const t0 = Date.now();
  const tick = () => { done++; if (done % fps === 0) { const el = (Date.now() - t0) / 1000, eta = el / done * (n - done); process.stdout.write(`\r${Math.round(100 * done / n)}%  eta ${Math.round(eta / 60)}m${String(Math.round(eta % 60)).padStart(2, '0')}s   `); } };
  const work = async (k) => { const { browser, page } = k ? await open() : first; const a = Math.floor(n * k / W), b = Math.floor(n * (k + 1) / W);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-maxrate', '10M', '-bufsize', '20M', '-profile:v', 'high', '-level', '4.1', '-g', String(fps * 2), W > 1 ? seg(k) : silent], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = Math.max(0, a - Math.round(fps / 2)); i < a; i++) await page.evaluate((t) => window.renderFrame(t), i / fps); // pre-roll
    for (let i = a; i < b; i++) { await page.evaluate((t) => window.renderFrame(t), i / fps); const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r)); tick(); }
    ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await browser.close(); };
  await Promise.all(Array.from({ length: W }, (_, k) => work(k))); server.close();
  if (W > 1) { const list = path.join(proj, '.segs.txt'); fs.writeFileSync(list, Array.from({ length: W }, (_, k) => `file '${path.resolve(seg(k))}'`).join('\n'));
    await new Promise((r) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', silent], { stdio: 'inherit' }).on('close', r));
    for (let k = 0; k < W; k++) fs.rmSync(seg(k)); fs.rmSync(list); }
  console.log(`\nframes ${n} · workers ${W} · ${((Date.now() - t0) / 60000).toFixed(1)} min`);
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
  fs.rmSync(silent);
  if (args.includes('--phone')) { const ph = path.join(proj, 'short_phone.mp4'); // the one deliverable: phone-safe H.264 3 Mbps, AAC 160k, index up front
    await new Promise((r) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-i', out, '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-maxrate', '3M', '-bufsize', '6M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', ph], { stdio: 'inherit' }).on('close', r));
    fs.rmSync(out); console.log(`\nDone: ${ph}`); } else console.log(`\nDone: ${out}`);
}
