// Isi (ulang) kotak deskripsi di form Buat reel, lalu verifikasi panjang teksnya. Tidak menekan tombol apa pun.
// Pakai: node projects/_shared/scripts/fb-caption-fill.mjs <caption.txt> [out.png]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const caption = fs.readFileSync(process.argv[2], 'utf8').trim();
const out = process.argv[3] || '/tmp/fb-caption-fill.png';
const sleep = ms => new Promise(r => setTimeout(r, ms));

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 120000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create'));
  if (!page) throw new Error('tab Buat reel tidak ada');
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });
  await sleep(800);

  const readLen = () => page.evaluate(() => {
    const el = document.querySelector('[contenteditable="true"][role="textbox"]');
    return el ? (el.innerText || '').trim().length : -1;
  });

  // Lewat Edit = dialog jadwal terbuka, atau tombol "Posting" terlihat di atas (bukan panel tersembunyi),
  // atau kotak deskripsi tidak terlihat/tertutup elemen lain.
  await page.evaluate(() => {
    const box = document.querySelector('[contenteditable="true"][role="textbox"]');
    if (box) box.scrollIntoView({ block: 'start' });
  });
  await sleep(800);
  const lewatEdit = await page.evaluate(() => {
    const onTop = el => {
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return false;
      const top = document.elementFromPoint(r.x + r.width / 2, r.y + Math.min(r.height / 2, 20));
      return !!top && (el === top || el.contains(top));
    };
    if ([...document.querySelectorAll('[role="dialog"]')].some(d => /Opsi penjadwalan/.test(d.innerText || ''))) return true;
    const posting = [...document.querySelectorAll('[role="button"], button')].find(b => (b.innerText || '').trim() === 'Posting' && onTop(b));
    if (posting) return true;
    const box = document.querySelector('[contenteditable="true"][role="textbox"]');
    if (!box) return true;
    const r = box.getBoundingClientRect();
    return r.width === 0 || r.height === 0;
  });
  if (lewatEdit) { console.log('Form sudah lewat langkah Edit, tidak mengetik apa pun.'); process.exit(0); }
  const before = await readLen();
  console.log('PANJANG SEBELUM:', before);
  if (before < 0) throw new Error('kotak deskripsi tidak ditemukan');
  if (before > 0) { console.log('Kotak sudah berisi, tidak diisi ulang.'); }
  else {
    const box = await page.$('[contenteditable="true"][role="textbox"]');
    await box.click();
    await sleep(300);
    const lines = caption.split('\n');
    for (let i = 0; i < lines.length; i++) {
      if (lines[i]) await page.keyboard.sendCharacter(lines[i]);
      if (i < lines.length - 1) { await page.keyboard.down('Shift'); await page.keyboard.press('Enter'); await page.keyboard.up('Shift'); }
    }
    await page.keyboard.press('Escape');
    await sleep(2000);
  }
  const after = await readLen();
  console.log('PANJANG SESUDAH:', after, '/ target ±', caption.length);
  console.log(after > caption.length * 0.9 ? 'OK: caption masuk' : 'GAGAL: caption tidak lengkap');
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
