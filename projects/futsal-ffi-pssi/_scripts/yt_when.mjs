// Pakai: node yt_when.mjs <videoId> <shot.png> -> buka menu Visibilitas di halaman edit, cetak tanggal+jam jadwal
import { createRequire } from 'node:module';
const require = createRequire('/Users/ramaravictor/rvctr_remotion_demo/package.json');
const puppeteer = require('puppeteer-core');
const [id, shot] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', protocolTimeout: 60000, defaultViewport: null });
const p = await b.newPage();
await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'networkidle2' });
await sleep(3000);
const v = await p.$('ytcp-video-metadata-visibility #select-button, ytcp-video-metadata-visibility');
if (v) { await v.click(); await sleep(2500); }
const txt = await p.evaluate(() => {
  const d = document.querySelector('ytcp-video-visibility-select, tp-yt-paper-dialog[opened], ytcp-dialog');
  return (d || document.body).innerText.split('\n').filter(l => /\d{1,2}[.:]\d{2}|Nov|nov|GMT|WIB|Jakarta/.test(l)).slice(0, 8);
});
console.log(JSON.stringify(txt));
await p.screenshot({ path: shot });
await p.keyboard.press('Escape'); await sleep(500);
await p.close(); b.disconnect();
