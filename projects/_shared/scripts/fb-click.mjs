// Klik elemen (button/link/role=button) di tab Facebook berdasarkan teks persis, lalu potret.
// Pakai: node projects/_shared/scripts/fb-click.mjs "<teks>" [out.png] [tunggu-ms]
import puppeteer from 'puppeteer-core';

const text = process.argv[2];
const out = process.argv[3] || '/tmp/fb-click.png';
const wait = Number(process.argv[4] || 5000);
if (!text) { console.error('butuh teks tombol'); process.exit(1); }

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com')) || pages[0];
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });

  const handles = await page.$$('[role="button"], button, a, [role="menuitem"], [role="link"]');
  let target = null;
  for (const h of handles) {
    const t = await h.evaluate(el => (el.innerText || el.getAttribute('aria-label') || '').trim());
    const visible = await h.evaluate(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
    const disabled = await h.evaluate(el => el.getAttribute('aria-disabled') === 'true' || el.disabled === true);
    if (visible && !disabled && t === text) { target = h; break; }
  }
  if (!target) {
    console.log('TIDAK DITEMUKAN:', text);
  } else {
    await target.scrollIntoView();
    await target.click();
    console.log('DIKLIK:', text);
    await new Promise(r => setTimeout(r, wait));
  }
  await page.screenshot({ path: out });
  console.log('URL:', page.url());
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
