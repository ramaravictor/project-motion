#!/usr/bin/env node
// Lanjutkan dialog upload YouTube Studio yang sudah terbuka: pilih "bukan untuk anak" & "tanpa promosi berbayar"
// dengan klik mouse sungguhan, maju ke Visibilitas, buka bagian Jadwalkan, potret.
// Pakai: node projects/_shared/scripts/yt-lanjut.mjs <out.png>
import puppeteer from 'puppeteer-core';
const out = process.argv[2] || 'visibilitas.png';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
const log = [];
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.bringToFront();
  const mouseClick = async (sel, label) => {
    const el = await p.$(sel); if (!el) { log.push(label + ': TIDAK KETEMU'); return false; }
    await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(600);
    const bx = await el.boundingBox(); if (!bx) { log.push(label + ': tidak terlihat'); return false; }
    await p.mouse.click(bx.x + Math.min(20, bx.width / 2), bx.y + bx.height / 2); await sleep(1000);
    const on = await el.evaluate(e => e.hasAttribute('checked') || e.getAttribute('aria-checked') === 'true');
    log.push(`${label}: ${on ? 'terpilih' : 'BELUM terpilih'}`); return on;
  };
  await mouseClick('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]', 'bukan untuk anak');
  await mouseClick('tp-yt-paper-radio-button[name="VIDEO_HAS_ALTERED_CONTENT_NO"]', 'konten sintetis tidak');
  for (let i = 0; i < 3; i++) {
    const n = await p.$('#next-button'); if (!n) break;
    const dis = await n.evaluate(e => e.hasAttribute('disabled') || e.getAttribute('aria-disabled') === 'true');
    if (dis) { log.push(`tombol Berikutnya nonaktif di langkah ${i + 1}`); break; }
    const bx = await n.boundingBox(); await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(2500);
    log.push(`Berikutnya ${i + 1}: ok`);
  }
  const exp = await p.$('#second-container-expand-button');
  if (exp) { const bx = await exp.boundingBox(); if (bx) { await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(2000); log.push('bagian Jadwalkan dibuka'); } }
  else log.push('tombol Jadwalkan TIDAK KETEMU');
  await p.screenshot({ path: out });
  log.push('screenshot: ' + out);
} finally {
  console.log(log.join('\n'));
  b.disconnect();
}
