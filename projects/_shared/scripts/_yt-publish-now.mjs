// Sementara: pilih Publik + Publikasikan di dialog upload yang sedang terbuka, tunggu upload selesai, tutup Chrome.
import puppeteer from 'puppeteer-core';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com'));
const clickEl = async el => { await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(400);
  const bx = await el.boundingBox(); await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(1500); };
const exp = await p.$('#first-container-expand-button');
if (exp) await clickEl(exp);
const pub = await p.$('tp-yt-paper-radio-button[name="PUBLIC"]');
if (!pub) { console.log('radio Publik TIDAK KETEMU'); b.disconnect(); process.exit(1); }
await clickEl(pub);
const btn = await p.$('#done-button');
console.log('tombol: ' + (await btn.evaluate(e => e.innerText.trim())));
await clickEl(btn); await sleep(4000);
await p.screenshot({ path: process.argv[2] + '/thumbnail/publikasi.png' });
let link = await p.evaluate(() => [...document.querySelectorAll('a')].map(a => a.href).find(h => /youtu\.?be.*(shorts|watch)|youtu\.be\//.test(h)) || '');
console.log('link: ' + link);
// tunggu upload selesai (dialog tertutup / tidak ada "Mengupload")
for (let i = 0; i < 120; i++) {
  const st = await p.evaluate(() => (document.body.innerText.match(/Mengupload\s*\d+%/) || [''])[0]);
  if (!st) break; if (i % 6 === 0) console.log(st); await sleep(5000);
}
await sleep(3000);
await p.screenshot({ path: process.argv[2] + '/thumbnail/publikasi-akhir.png' });
console.log('upload selesai, menutup Chrome');
await b.close();
