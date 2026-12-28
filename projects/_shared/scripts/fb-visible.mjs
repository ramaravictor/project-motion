// Cari elemen dengan teks/aria tertentu yang BENAR-BENAR terlihat (tidak tertutup elemen lain).
// Viewport disamakan 1280x900 dengan skrip lain. Dengan --click, klik mouse sungguhan di tengah
// tombol pertama yang terlihat di atas dan tidak nonaktif, lalu potret.
// Pakai: node projects/_shared/scripts/fb-visible.mjs "<teks>" [--click] [out.png] [tunggu-ms]
import puppeteer from 'puppeteer-core';

const text = process.argv[2];
const doClick = process.argv.includes('--click');
const rest = process.argv.slice(3).filter(a => a !== '--click');
const out = rest[0] || '/tmp/fb-visible.png';
const wait = Number(rest[1] || 5000);

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });
  await new Promise(r => setTimeout(r, 1000));
  const res = await page.evaluate(t => {
    const vp = { w: innerWidth, h: innerHeight };
    const els = [...document.querySelectorAll('[role="button"], button')]
      .filter(el => (el.innerText || '').trim() === t || el.getAttribute('aria-label') === t);
    const list = els.map(el => {
      const r = el.getBoundingClientRect();
      const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
      const top = document.elementFromPoint(cx, cy);
      return {
        cx: Math.round(cx), cy: Math.round(cy), w: Math.round(r.width), h: Math.round(r.height),
        disabled: el.getAttribute('aria-disabled'),
        onTop: !!top && (el === top || el.contains(top)),
        topHit: top ? (top.innerText || top.tagName).trim().slice(0, 30) : null,
      };
    });
    return { vp, list };
  }, text);
  console.log(JSON.stringify(res, null, 1));

  if (doClick) {
    const target = res.list.find(o => o.onTop && o.disabled !== 'true');
    if (!target) {
      console.log('TIDAK ADA TOMBOL TERLIHAT & AKTIF:', text);
    } else {
      await page.mouse.click(target.cx, target.cy);
      console.log('DIKLIK DI:', target.cx, target.cy);
      await new Promise(r => setTimeout(r, wait));
    }
    await page.screenshot({ path: out });
    console.log('SHOT:', out);
  }
} finally {
  browser.disconnect();
}
