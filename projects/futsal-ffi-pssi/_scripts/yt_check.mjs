// Pakai: node yt_check.mjs <videoId> <shot.png>  -> cetak teks status visibilitas/jadwal
import { createRequire } from 'node:module';
const require = createRequire('/Users/ramaravictor/rvctr_remotion_demo/package.json');
const puppeteer = require('puppeteer-core');
const [id, shot] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', protocolTimeout: 60000, defaultViewport: null });
const pages = await b.pages();
const p = await b.newPage();
await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'networkidle2' });
await sleep(3000);
const info = await p.evaluate(() => {
  const t = document.body.innerText;
  const vis = document.querySelector('ytcp-video-metadata-visibility, #visibility-container, ytcp-video-visibility-select')?.innerText;
  const m = t.match(/(Dijadwalkan|Terjadwal|Jadwal)[^\n]*\n?[^\n]*/);
  return { title: document.querySelector('#title-textarea #textbox')?.innerText, vis, m: m && m[0] };
});
console.log(JSON.stringify(info));
await p.screenshot({ path: shot });
await p.close();
b.disconnect();
