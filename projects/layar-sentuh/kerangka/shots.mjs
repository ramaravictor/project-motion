#!/usr/bin/env node
// Potret beberapa detik kunci dari satu index.html dalam SATU sesi browser (mode ?render=1).
// Pakai: node projects/layar-sentuh/kerangka/shots.mjs <index.html> <folder-out> <prefix> <detik...>
// Hasil: <folder-out>/<prefix>_<detik>.png (1080x1920)

import puppeteer from 'puppeteer-core';
import { mkdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [html, out, prefix, ...times] = process.argv.slice(2);
if (!html || !out || !prefix || !times.length) { console.error('Pakai: node shots.mjs <index.html> <out> <prefix> <detik...>'); process.exit(1); }
mkdirSync(resolve(out), { recursive: true });

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new', args: ['--allow-file-access-from-files'],
});
try {
  const page = await browser.newPage();
  page.on('pageerror', e => console.error('[halaman] ' + e.message));
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(resolve(html)).href + '?render=1', { waitUntil: 'networkidle0' });
  await page.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 30000 });
  await page.evaluate(async () => { await document.fonts.ready; });
  for (const t of times) {
    await page.evaluate(s => window.seekTo(s), +t);
    await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.screenshot({ path: join(resolve(out), `${prefix}_${t}.png`), clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  }
  console.log(`${times.length} frame → ${resolve(out)}`);
} finally {
  await browser.close();
}
