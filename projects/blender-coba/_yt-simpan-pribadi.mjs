// Di halaman Visibilitas YouTube Studio: pilih Pribadi lalu Simpan (bukan Jadwalkan/Publikasikan).
import puppeteer from 'puppeteer-core';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com'));
  if (!p) throw new Error('tab Studio tidak ada');
  const exp = await p.$('#first-container-expand-button');
  if (exp) { const bx = await exp.boundingBox(); if (bx) await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(1500); }
  const priv = await p.$('tp-yt-paper-radio-button[name="PRIVATE"]');
  if (!priv) throw new Error('radio Pribadi tidak ketemu');
  await priv.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(400); await priv.click(); await sleep(1500);
  const checked = await priv.evaluate(e => e.hasAttribute('checked') || e.getAttribute('aria-checked') === 'true');
  const done = await p.$('#done-button');
  const label = done ? (await done.evaluate(e => e.innerText.trim())) : '';
  const link = await p.evaluate(() => (document.querySelector('.video-url-fadeable a, ytcp-video-info a') || {}).href || '');
  console.log(JSON.stringify({ pribadi: checked, tombol: label, link }));
  if (!checked || label !== 'Simpan') throw new Error('BATAL: Pribadi belum terpilih atau tombol bukan "Simpan"');
  await done.click(); await sleep(4000);
  await p.screenshot({ path: 'projects/blender-coba/thumbnail/tersimpan.png' });
  console.log('SIMPAN_OK');
} finally { b.disconnect(); }
