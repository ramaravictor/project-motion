// Gulir tab Reels Halaman dan daftar tautan reel yang tampil, lalu potret (read-only).
// Pakai: node projects/_shared/scripts/fb-reels-list.mjs [out.png]
import puppeteer from 'puppeteer-core';

const out = process.argv[2] || '/tmp/fb-reels-list.png';
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com')) || pages[0];
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });
  await page.evaluate(() => window.scrollBy(0, 600));
  await new Promise(r => setTimeout(r, 4000));
  const links = await page.evaluate(() =>
    [...new Set([...document.querySelectorAll('a[href*="/reel/"]')].map(a => a.href.split('?')[0]))]
  );
  console.log('REELS:', JSON.stringify(links, null, 1));
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
