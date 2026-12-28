// Daftar elemen yang teks/aria-label-nya mengandung kata tertentu di tab Facebook (read-only).
// Pakai: node projects/_shared/scripts/fb-find.mjs "<teks>"
import puppeteer from 'puppeteer-core';

const text = process.argv[2];
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  const found = await page.evaluate(t => {
    const els = [...document.querySelectorAll('[role="button"], button, a, [role="menuitem"], [role="link"], div[aria-label]')];
    return els.map(el => {
      const r = el.getBoundingClientRect();
      return {
        tag: el.tagName, role: el.getAttribute('role'),
        text: (el.innerText || '').trim().slice(0, 40),
        aria: el.getAttribute('aria-label'),
        disabled: el.getAttribute('aria-disabled'),
        x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
      };
    }).filter(o => (o.text.includes(t) || (o.aria || '').includes(t)) && o.w > 0 && o.h > 0);
  }, text);
  console.log(JSON.stringify(found, null, 1));
} finally {
  browser.disconnect();
}
