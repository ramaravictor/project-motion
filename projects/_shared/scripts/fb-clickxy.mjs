// Klik mouse sungguhan di titik (x, y) pada tab Buat reel (viewport 1280x900), lalu potret.
// Pakai: node projects/_shared/scripts/fb-clickxy.mjs <x> <y> [out.png] [tunggu-ms]
import puppeteer from 'puppeteer-core';

const x = Number(process.argv[2]), y = Number(process.argv[3]);
const out = process.argv[4] || '/tmp/fb-clickxy.png';
const wait = Number(process.argv[5] || 1500);
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  await page.bringToFront();
  await page.mouse.click(x, y);
  console.log('DIKLIK DI:', x, y);
  await new Promise(r => setTimeout(r, wait));
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
