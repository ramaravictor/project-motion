// Pasang file video ke form "Buat reel" tanpa menyentuh caption. Tidak menekan tombol apa pun.
// Pakai: node projects/_shared/scripts/fb-video-only.mjs <video.mp4>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';

const video = path.resolve(process.argv[2] || '');
if (!fs.existsSync(video)) { console.error('butuh <video.mp4>'); process.exit(1); }

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 180000 });
try {
  const page = (await browser.pages()).find(p => p.url().includes('facebook.com/reels/create'));
  if (!page) throw new Error('tab Buat reel tidak ada');
  const state = await page.evaluate(() => ({
    caption: (document.querySelector('[contenteditable="true"][role="textbox"]')?.innerText || '').trim().length,
    uploadBox: /Tambahkan video/.test(document.body.innerText),
    inputs: document.querySelectorAll('input[type="file"]').length,
  }));
  console.log('SEBELUM:', JSON.stringify(state));
  const input = await page.$('input[type="file"]');
  if (!input) throw new Error('input file tidak ditemukan');
  await input.uploadFile(video);
  console.log('FILE DIPASANG:', video);
} finally {
  browser.disconnect();
}
