// Potret beberapa detik dari index.html + catat error console. node frames.mjs <outdir> <detik,detik,...>
import puppeteer from 'puppeteer-core';
import { resolve, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { mkdirSync } from 'node:fs';

const here = dirname(fileURLToPath(import.meta.url));
const [, , outDir = '/tmp/ar-f', list = '6'] = process.argv;
mkdirSync(outDir, { recursive: true });
const browser = await puppeteer.launch({ headless: 'new', executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  args: ['--allow-file-access-from-files', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
const errs = [];
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text()); });
page.on('pageerror', e => errs.push('pageerror: ' + e.message));
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(resolve(here, '../index.html')).href + '?render=1', { waitUntil: 'networkidle0' });
await page.waitForFunction('window.OPENER && window.OPENER.ready', { timeout: 90000 });
for (const s of list.split(',')) {
  const t0 = Date.now();
  await page.evaluate(x => window.seekTo(+x), s);
  await new Promise(r => setTimeout(r, 150));
  await page.screenshot({ path: `${outDir}/t${String(s).padStart(5, '0')}.png` });
  console.log('t', s, (Date.now() - t0) + 'ms');
}
console.log(errs.slice(0, 12).join('\n') || 'no console errors');
await browser.close();
