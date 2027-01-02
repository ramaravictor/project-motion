// Debug read-only: jumlah dialog, teks dialog, dan semua input terlihat di halaman + iframe, lalu potret.
// Pakai: node projects/_shared/scripts/fb-inputs-all.mjs [out.png]
import puppeteer from 'puppeteer-core';

const out = process.argv[2] || '/tmp/fb-inputs-all.png';
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  console.log('URL:', page.url());
  for (const frame of page.frames()) {
    const res = await frame.evaluate(() => {
      const dialogs = [...document.querySelectorAll('[role="dialog"]')].map(d => (d.innerText || '').trim().slice(0, 80).replace(/\n/g, ' | '));
      const inputs = [...document.querySelectorAll('input, [role="combobox"], [role="spinbutton"], [role="textbox"]')].map(el => {
        const r = el.getBoundingClientRect();
        return {
          tag: el.tagName, type: el.getAttribute('type'), role: el.getAttribute('role'),
          aria: el.getAttribute('aria-label'), placeholder: el.getAttribute('placeholder'),
          value: (el.value ?? el.innerText ?? '').toString().trim().slice(0, 30),
          cx: Math.round(r.x + r.width / 2), cy: Math.round(r.y + r.height / 2), w: Math.round(r.width), h: Math.round(r.height),
        };
      }).filter(o => o.w > 0 && o.h > 0);
      return { dialogs, inputs };
    }).catch(e => ({ error: e.message }));
    console.log('FRAME', frame.url().slice(0, 80), JSON.stringify(res, null, 1));
  }
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
