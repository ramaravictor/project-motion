#!/usr/bin/env node
// Potret banyak frame dari satu halaman dalam sekali muat (lebih cepat dari still.mjs berulang, terutama halaman 3D).
// Pakai: node projects/_shared/scripts/stills.mjs <file.html> <outdir> <detik1> <detik2> ...
//   File keluar: <outdir>/t<detik>.png
import puppeteer from 'puppeteer-core';
import { mkdirSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [html, outdir, ...secs] = process.argv.slice(2);
if (!html || !outdir || !secs.length) { console.error('Pakai: node stills.mjs <file.html> <outdir> <detik...>'); process.exit(1); }
mkdirSync(resolve(outdir), { recursive: true });
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new', args: ['--allow-file-access-from-files'],
});
try {
  const page = await browser.newPage();
  page.on('pageerror', e => console.error('[halaman] ' + e.message));
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(resolve(html)).href + '?render=1', { waitUntil: 'networkidle0', timeout: 90000 });
  await page.waitForFunction(() => !window.OPENER || window.OPENER.ready, { timeout: 90000 });
  await page.evaluate(async () => { await document.fonts.ready; });
  for (const s of secs) {
    await page.evaluate(t => window.seekTo && window.seekTo(t), +s);
    const out = join(resolve(outdir), `t${s}.png`);
    await page.screenshot({ path: out, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
    console.log(out);
  }
} finally {
  await browser.close();
}
