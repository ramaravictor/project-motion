// Potret tab Facebook di Chrome debug (port 9222, IPv6) tanpa menutup browser.
// Pakai: node projects/_shared/scripts/fb-shot.mjs [out.png] [url-opsional-untuk-dibuka]
import puppeteer from 'puppeteer-core';

const out = process.argv[2] || '/tmp/fb-shot.png';
const goto = process.argv[3];

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  let page = (process.env.FB_TAB && pages.find(p => p.url().includes(process.env.FB_TAB)))
    || pages.find(p => p.url().includes('facebook.com/reels/create'))
    || pages.find(p => p.url().includes('facebook.com')) || pages[0];
  await page.bringToFront();
  if (goto) {
    await page.goto(goto, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await new Promise(r => setTimeout(r, 5000));
  }
  await page.setViewport({ width: 1280, height: 900 });
  await page.screenshot({ path: out });
  console.log('URL:', page.url());
  console.log('TITLE:', await page.title());
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
