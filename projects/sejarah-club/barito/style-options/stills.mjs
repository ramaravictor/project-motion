// Potret akhir tiap scene (t1 − 0,5 dtk) dari index.html?render=1, lalu susun sheet.
//   node projects/sejarah-club/barito/style-options/stills.mjs <outdir>
import puppeteer from 'puppeteer-core';
import { mkdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const out = resolve(process.argv[2] || 'tahap2');
mkdirSync(out, { recursive: true });
const page0 = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'index.html');
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new',
  args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
const errs = [];
page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(page0).href + '?render=1', { waitUntil: 'networkidle0' });
await page.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 60000 });
await page.evaluate(() => document.fonts.ready);
const sc = await page.evaluate(() => window.OPENER.SCENES.map(s => [s.id, s.t1]));
for (const [id, t1] of sc) {
  await page.evaluate(t => window.seekTo(t), t1 - .5);
  await page.screenshot({ path: `${out}/${id}.png` });
  console.log(id, (t1 - .5).toFixed(2));
}
await browser.close();
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-pattern_type', 'glob', '-i', `${out}/s*.png`, '-vf', 'scale=270:480,tile=8x2', `${out}/sheet.jpg`]);
console.log('sheet', `${out}/sheet.jpg`, errs.length ? 'ERROR: ' + errs.join(' | ') : 'tanpa error console');
