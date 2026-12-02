// Cek: elemen teks yang terlihat di waktu tertentu + apakah keluar safe zone (x80–950, y180–1470).
// Pakai (dari root repo): node projects/stadion-lintasan-lari/cek-layout.mjs 4.5 10.8 ...
import puppeteer from 'puppeteer-core';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
const times = process.argv.slice(2).map(Number);
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'] });
const p = await b.newPage();
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.setViewport({ width: 1080, height: 1920 });
await p.goto(pathToFileURL(resolve('projects/stadion-lintasan-lari/index.html')).href + '?render=1', { waitUntil: 'networkidle0' });
for (const t of times) {
  const r = await p.evaluate(async t => {
    await window.seekTo(t);
    const out = [];
    document.querySelectorAll('#safe > *, #ov text').forEach(e => {
      const op = +getComputedStyle(e).opacity; if (op < 0.05) return;
      const q = e.getBoundingClientRect(); if (!q.width) return;
      const bad = q.left < 79 || q.right > 951 || q.top < 179 || q.bottom > 1471;
      out.push(`${e.id}${bad ? ' KELUAR' : ''} [${q.left | 0},${q.top | 0}–${q.right | 0},${q.bottom | 0}] op${op.toFixed(2)}`);
    });
    return out;
  }, t);
  console.log(`t=${t}: ` + (r.join(' | ') || '(kosong)'));
}
console.log('error halaman:', errs.length ? errs.join(' / ') : 'tidak ada');
await b.close();
