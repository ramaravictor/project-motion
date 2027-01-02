// Daftar kolom input di dialog yang sedang terbuka (read-only).
// Pakai: node projects/_shared/scripts/fb-inputs.mjs
import puppeteer from 'puppeteer-core';

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  const res = await page.evaluate(() => {
    const dialogs = [...document.querySelectorAll('[role="dialog"]')];
    const root = dialogs.find(d => /Opsi penjadwalan|Tanggal/.test(d.innerText || '')) || document;
    return [...root.querySelectorAll('input, [role="combobox"], [role="spinbutton"], [contenteditable="true"], [aria-label*="anggal"], [aria-label*="aktu"]')].map(el => {
      const r = el.getBoundingClientRect();
      return {
        tag: el.tagName, type: el.getAttribute('type'), role: el.getAttribute('role'),
        aria: el.getAttribute('aria-label'), placeholder: el.getAttribute('placeholder'),
        value: el.value ?? (el.innerText || '').trim(),
        cx: Math.round(r.x + r.width / 2), cy: Math.round(r.y + r.height / 2), w: Math.round(r.width), h: Math.round(r.height),
      };
    }).filter(o => o.w > 0 && o.h > 0);
  });
  console.log(JSON.stringify(res, null, 1));
} finally {
  browser.disconnect();
}
