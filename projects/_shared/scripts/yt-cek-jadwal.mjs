#!/usr/bin/env node
// Cek jadwal tayang satu Short di YouTube Studio lewat halaman edit (menu Visibilitas).
// Pakai: node projects/_shared/scripts/yt-cek-jadwal.mjs "<potongan judul>" [--tutup]
//   --tutup = tutup Chrome upload setelah selesai (port 9222 membuka akses ke sesi login).
import puppeteer from 'puppeteer-core';
const [q, flag] = process.argv.slice(2);
if (!q) { console.error('Pakai: node yt-cek-jadwal.mjs "<potongan judul>" [--tutup]'); process.exit(1); }
const sleep = ms => new Promise(r => setTimeout(r, ms));
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.goto(`https://studio.youtube.com/channel/${CH}/videos/short`, { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(4000);
  const row = await p.evaluate(q => {
    const r = [...document.querySelectorAll('ytcp-video-row')].find(r => r.innerText.includes(q));
    if (!r) return null;
    const a = r.querySelector('a[href*="/video/"]');
    return { href: a ? a.href.replace(/\/video\/([^/]+).*/, '/video/$1/edit') : null, text: r.innerText.replace(/\s+/g, ' ').slice(0, 200) };
  }, q);
  console.log('baris:', JSON.stringify(row));
  if (row && row.href) {
    await p.goto(row.href, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(4000);
    const trig = await p.$('ytcp-video-metadata-visibility');
    const box = trig && await trig.boundingBox();
    if (box) { await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2); await sleep(2500); }
    const info = await p.evaluate(() => {
      const d = document.querySelector('#datepicker-trigger');
      const ins = [...document.querySelectorAll('input')].filter(e => e.getBoundingClientRect().width > 0).map(e => e.value).filter(Boolean);
      const dlg = document.querySelector('ytcp-video-visibility-select, #visibility-container, tp-yt-paper-dialog');
      const tz = dlg ? (dlg.innerText.match(/GMT[+-−]\d{1,2}(:\d\d)?[^\n]*/) || [null])[0] : null;
      const sched = dlg ? (dlg.innerText.match(/Jadwalkan[\s\S]{0,160}/) || [null])[0] : null;
      return { tanggal: d ? d.innerText.trim() : null, input: ins, zona: tz, teks: sched && sched.replace(/\s+/g, ' ') };
    });
    console.log('jadwal:', JSON.stringify(info));
    const shot = '/tmp/yt-cek-' + q.replace(/[^a-z0-9]+/gi, '-').slice(0, 30) + '.png';
    await p.screenshot({ path: shot }); console.log('screenshot:', shot);
    const esc = await p.$('#close-button, ytcp-button#cancel-button'); if (esc) await esc.click().catch(() => {});
  }
} finally {
  if (flag === '--tutup') { await b.close(); console.log('Chrome upload ditutup'); } else b.disconnect();
}
