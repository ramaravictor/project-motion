// Potret frame tiap scene (t1 - 0.5) dari index.html ke style-options/tahap2/ lalu susun sheet.
//   node projects/kursi-warna/style-options/stills.mjs [folder-out]
import puppeteer from 'puppeteer-core';
import { mkdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = resolve(process.argv[2] || join(HERE, 'tahap2'));
mkdirSync(OUT, { recursive: true });
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new', args: ['--allow-file-access-from-files'], protocolTimeout: 300000,
});
try {
  const page = await browser.newPage();
  page.on('pageerror', e => console.error('[halaman] ' + e.message));
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(join(HERE, '..', 'index.html')).href + '?render=1', { waitUntil: 'networkidle0' });
  await page.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 120000 });
  await page.evaluate(() => document.fonts.ready);
  const scenes = await page.evaluate(() => window.OPENER.SCENES.map(s => ({ id: s.id, t0: s.t0, t1: s.t1 })));
  for (const s of scenes) {
    await page.evaluate(t => window.seekTo(t), s.t1 - 0.5);
    await page.screenshot({ path: join(OUT, s.id + '.png'), clip: { x: 0, y: 0, width: 1080, height: 1920 } });
    console.log(s.id, (s.t1 - 0.5).toFixed(2));
  }
  const ins = scenes.flatMap(s => ['-i', join(OUT, s.id + '.png')]);
  const f = scenes.map((_, i) => `[${i}]scale=270:480[v${i}]`).join(';') + ';' + scenes.map((_, i) => `[v${i}]`).join('') + `hstack=${scenes.length}`;
  execFileSync('ffmpeg', ['-y', '-v', 'error', ...ins, '-filter_complex', f, join(OUT, 'sheet.jpg')]);
  console.log('sheet', join(OUT, 'sheet.jpg'));
} finally { await browser.close(); }
