// Potret halaman board (lebar 1080, tinggi penuh) ke PNG.
// node projects/sejarah-club/barito/style-options/shot.mjs <html> <out.png>
import puppeteer from 'puppeteer-core';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , src, out] = process.argv;
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new',
});
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 800, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(resolve(src)).href, { waitUntil: 'load' });
await page.screenshot({ path: resolve(out), fullPage: true });
console.log(await page.$eval('.meta', (e) => e.textContent));
await browser.close();
