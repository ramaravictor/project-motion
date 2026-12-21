// Rekam animatic.html jadi MP4 (540x960), atau potret beberapa detik jadi lembar.
// Pakai: node capture.mjs animatic.html out.mp4 [fps]
//        node capture.mjs animatic.html out-sheet.jpg still 1,5,9,...
import puppeteer from 'puppeteer-core';
import { mkdirSync, rmSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

const [html, out, mode = '15', times = ''] = process.argv.slice(2);
const dir = resolve(out + '.frames'); rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new',
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
try {
  const p = await b.newPage(); p.on('pageerror', e => console.error('[halaman] ' + e.message));
  p.on('console', m => { if (m.type() === 'error') console.error('[console] ' + m.text()); });
  await p.setViewport({ width: 540, height: 960 });
  await p.goto(pathToFileURL(resolve(html)).href, { waitUntil: 'networkidle0', timeout: 90000 });
  await p.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 60000 });
  const D = await p.evaluate(() => window.OPENER.DURATION);
  const T = mode === 'still' ? times.split(',').map(Number) : [...Array(Math.round(D * +mode))].map((_, i) => i / +mode);
  for (let i = 0; i < T.length; i++) {
    await p.evaluate(t => window.seekTo(t), T[i]);
    await p.screenshot({ path: `${dir}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 82 });
    if (mode !== 'still' && i % 90 === 0) console.log('frame', i, '/', T.length);
  }
  if (mode === 'still') {
    const n = T.length, cols = Math.min(n, 6), args = [];
    T.forEach((_, i) => args.push('-i', `${dir}/f${String(i).padStart(4, '0')}.jpg`));
    const rows = Math.ceil(n / cols), lay = T.map((_, i) => `${(i % cols) * 270}_${Math.floor(i / cols) * 480}`).join('|');
    const f = T.map((_, i) => `[${i}]scale=270:480[v${i}];`).join('') + T.map((_, i) => `[v${i}]`).join('') + `xstack=inputs=${n}:layout=${lay}:fill=black`;
    execFileSync('ffmpeg', ['-y', '-v', 'error', ...args, '-filter_complex', n > 1 ? f : '[0]scale=270:480', '-q:v', '3', '-update', '1', resolve(out)]);
  } else {
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', mode, '-i', `${dir}/f%04d.jpg`, '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-shortest', '-c:a', 'aac', '-b:a', '64k', '-vf', 'fps=30,scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-crf', '20', '-tag:v', 'avc1', '-movflags', '+faststart', resolve(out)]);
  }
  console.log('ok', out, D, 'dtk');
} finally {
  await b.close(); rmSync(dir, { recursive: true, force: true });
}
