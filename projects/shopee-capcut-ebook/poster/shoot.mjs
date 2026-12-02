// Potret tiap <section class="poster"> di poster.html jadi PNG.
// Pakai: node projects/shopee-capcut-ebook/poster/shoot.mjs
import { createRequire } from 'module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire('/Users/ramaravictor/rvctr_remotion_demo/package.json');
const puppeteer = require('puppeteer-core');

const here = dirname(fileURLToPath(import.meta.url));
const names = { p1: '1-utama-1x1', p2: '2-isi-1x1', p3: '3-manfaat-1x1', p4: '4-promo-9x16' };

const browser = await puppeteer.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new', args: ['--allow-file-access-from-files'],
});
const page = await browser.newPage();
page.on('pageerror', (e) => console.error('[halaman] ' + e.message));
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(resolve(here, 'poster.html')).href, { waitUntil: 'networkidle0' });
await page.evaluate(async () => { await document.fonts.ready; });
for (const [id, name] of Object.entries(names)) {
  const el = await page.$('#' + id);
  await el.screenshot({ path: resolve(here, name + '.png') });
  console.log('Tersimpan:', name + '.png');
}
await browser.close();
