// Lihat elemen paling atas di titik layar tertentu (read-only).
// Pakai: node projects/_shared/scripts/fb-point.mjs <x> <y> [<x> <y> ...]
import puppeteer from 'puppeteer-core';

const nums = process.argv.slice(2).map(Number);
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  for (let i = 0; i < nums.length; i += 2) {
    const info = await page.evaluate((x, y) => {
      const el = document.elementFromPoint(x, y);
      if (!el) return null;
      const btn = el.closest('[role="button"], button');
      return {
        hit: el.tagName + ' ' + (el.innerText || '').trim().slice(0, 30),
        button: btn ? { aria: btn.getAttribute('aria-label'), text: (btn.innerText || '').trim().slice(0, 30), disabled: btn.getAttribute('aria-disabled') } : null,
      };
    }, nums[i], nums[i + 1]);
    console.log(`(${nums[i]},${nums[i + 1]})`, JSON.stringify(info));
  }
} finally {
  browser.disconnect();
}
