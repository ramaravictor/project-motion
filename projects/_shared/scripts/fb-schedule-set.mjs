// Coba isi tanggal + jam di dialog "Opsi penjadwalan" lewat native value setter + event React,
// lalu baca balik nilainya. Tidak menekan Selesai / Jadwalkan.
// Pakai: node projects/_shared/scripts/fb-schedule-set.mjs "31 Des 2026" "10:00" [out.png]
import puppeteer from 'puppeteer-core';

const [dateStr, timeStr, outArg] = process.argv.slice(2);
const out = outArg || '/tmp/fb-schedule-set.png';
const sleep = ms => new Promise(r => setTimeout(r, ms));

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create'));
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });
  await sleep(800);

  const fieldsSel = () => page.evaluate(() =>
    [...document.querySelectorAll('input[type="text"][role="combobox"]')]
      .filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; })
      .map(el => el.value));
  console.log('SEBELUM:', JSON.stringify(await fieldsSel()));

  for (const [idx, val] of [[0, dateStr], [1, timeStr]]) {
    await page.evaluate((idx, val) => {
      const els = [...document.querySelectorAll('input[type="text"][role="combobox"]')]
        .filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
      const el = els[idx];
      el.focus();
      const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
      setter.call(el, val);
      el.dispatchEvent(new Event('input', { bubbles: true }));
      el.dispatchEvent(new Event('change', { bubbles: true }));
    }, idx, val);
    await sleep(500);
    await page.keyboard.press('Enter');
    await sleep(500);
    await page.keyboard.press('Tab');
    await sleep(800);
  }

  const after = await fieldsSel();
  console.log('SESUDAH:', JSON.stringify(after));
  console.log('COCOK:', after[0] === dateStr && (after[1] || '').replace('.', ':') === timeStr);
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
