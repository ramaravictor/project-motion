// Gulir grid Perencana (content calendar) ke jam pagi, daftar teks kartu terjadwal, lalu potret (read-only).
// Pakai: FB_TAB=content_calendar node projects/_shared/scripts/fb-cal-morning.mjs [out.png]
import puppeteer from 'puppeteer-core';

const out = process.argv[2] || '/tmp/fb-cal-morning.png';
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('content_calendar')) || pages.find(p => p.url().includes('facebook.com'));
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });
  await new Promise(r => setTimeout(r, 1500));
  const info = await page.evaluate(() => {
    // cari label "9 am" lalu gulir kontainer yang bisa digulir supaya label itu terlihat
    const label = [...document.querySelectorAll('span, div')].find(el => (el.innerText || '').trim() === '9 am' && el.children.length === 0);
    if (label) label.scrollIntoView({ block: 'start' });
    const times = [...document.querySelectorAll('span, div')]
      .filter(el => el.children.length === 0 && /^\d{2}\.\d{2}$/.test((el.innerText || '').trim()))
      .map(el => (el.innerText || '').trim());
    return { labelFound: !!label, cardTimes: times };
  });
  await new Promise(r => setTimeout(r, 1500));
  console.log(JSON.stringify(info));
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
