// Potret tiap shot (default 75 % durasinya), lalu susun jadi satu sheet.
//   node projects/sejarah-club/kendal-tornado/stills.mjs [--guides] [--u 0.75]
// Keluaran: style-options/tahap3/<shot>.png + style-options/tahap3-sheet.jpg
import puppeteer from 'puppeteer-core';
import { mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const dir = new URL('.', import.meta.url).pathname;
const out = dir + 'style-options/tahap3/';
mkdirSync(out, { recursive: true });
const guides = process.argv.includes('--guides');
const ui = process.argv.indexOf('--u'), U = ui > -1 ? +process.argv[ui + 1] : 0.75;
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'] });
try {
  const p = await b.newPage();
  p.on('pageerror', e => console.error('[halaman] ' + e.message));
  p.on('console', m => { if (m.type() === 'error') console.error('[console] ' + m.text()); });
  await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await p.goto(pathToFileURL(dir + 'index.html').href + '?render=1', { waitUntil: 'networkidle0' });
  await p.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 120000 });
  if (guides) await p.evaluate(() => document.getElementById('stage').classList.add('show-guides'));
  const scenes = await p.evaluate(() => window.OPENER.SCENES.map(s => ({ id: s.id, t0: s.t0, t1: s.t1 })));
  for (const s of scenes) {
    const t = s.t0 + (s.t1 - s.t0) * U;
    await p.evaluate(t => window.seekTo(t), t);
    await p.screenshot({ path: `${out}${s.id}.png`, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
    console.log(`${s.id} @ ${t.toFixed(2)} s`);
  }
} finally { await b.close(); }
const r = spawnSync('ffmpeg', ['-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', `${out}q*.png`,
  '-vf', 'scale=270:480,tile=6x5:padding=8:color=0x0B1418', '-frames:v', '1', dir + 'style-options/tahap3-sheet.jpg'], { encoding: 'utf8' });
console.log(r.status === 0 ? 'sheet: style-options/tahap3-sheet.jpg' : 'ffmpeg gagal: ' + r.stderr);
