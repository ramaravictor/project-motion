// Isi form "Buat reel" Facebook: pasang file video + caption. TIDAK menekan Terbitkan.
// Pakai: node projects/_shared/scripts/fb-reel.mjs <video.mp4> <caption.txt> [out.png]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';

const video = path.resolve(process.argv[2] || '');
const capFile = process.argv[3];
const out = process.argv[4] || '/tmp/fb-reel.png';
if (!fs.existsSync(video) || !capFile) { console.error('butuh <video.mp4> <caption.txt>'); process.exit(1); }
const caption = fs.readFileSync(capFile, 'utf8').trim();

const sleep = ms => new Promise(r => setTimeout(r, ms));
const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 120000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create')) || pages.find(p => p.url().includes('facebook.com'));
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });

  // 1. Pasang file video
  const input = await page.$('input[type="file"]');
  if (!input) throw new Error('input file tidak ditemukan');
  await input.uploadFile(video);
  console.log('FILE DIPASANG:', video);
  await sleep(15000);

  // 2. Isi caption (contenteditable)
  const box = await page.$('[contenteditable="true"][role="textbox"]');
  if (!box) throw new Error('kotak caption tidak ditemukan');
  await box.click();
  const lines = caption.split('\n');
  for (let i = 0; i < lines.length; i++) {
    if (lines[i]) await page.keyboard.sendCharacter(lines[i]);
    if (i < lines.length - 1) { await page.keyboard.down('Shift'); await page.keyboard.press('Enter'); await page.keyboard.up('Shift'); }
  }
  await page.keyboard.press('Escape'); // tutup popup saran hashtag bila ada
  console.log('CAPTION DIISI:', caption.length, 'karakter');
  await sleep(3000);

  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
