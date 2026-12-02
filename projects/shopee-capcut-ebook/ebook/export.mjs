// Ekspor ebook.html jadi PDF A5.
// Pakai: node projects/shopee-capcut-ebook/ebook/export.mjs
import { createRequire } from 'module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire('/Users/ramaravictor/rvctr_remotion_demo/package.json');
const puppeteer = require('puppeteer-core');

const here = dirname(fileURLToPath(import.meta.url));
const browser = await puppeteer.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new',
});
const page = await browser.newPage();
page.on('pageerror', (e) => console.error('[halaman] ' + e.message));
await page.goto(pathToFileURL(resolve(here, 'ebook.html')).href, { waitUntil: 'networkidle0' });
await page.evaluate(async () => { await document.fonts.ready; });
const out = resolve(here, 'CapCut-dari-Nol-sampai-Cuan.pdf');
await page.pdf({ path: out, format: 'A5', printBackground: true, preferCSSPageSize: true });
console.log('Tersimpan:', out);
await browser.close();
