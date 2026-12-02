// Pakai: node yt_upload.mjs <file.mp4> <judul-file.txt> <caption-file.txt> <shot.png>
// Upload 1 video, isi judul + deskripsi + "bukan untuk anak", lanjut ke langkah Visibilitas -> Jadwalkan. Jam diisi user.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire('/Users/ramaravictor/rvctr_remotion_demo/package.json');
const puppeteer = require('puppeteer-core');
const [file, titleF, descF, shot] = process.argv.slice(2);
const title = readFileSync(titleF, 'utf8').trim(), desc = readFileSync(descF, 'utf8').trim();
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', protocolTimeout: 60000, defaultViewport: null });
const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com'));
await p.bringToFront();
await p.goto('https://studio.youtube.com/channel/UCj_TPq2_A3dzXlIZVkSt8KA/videos/upload?d=ud', { waitUntil: 'networkidle2' });
const input = await p.waitForSelector('input[type=file]', { timeout: 30000 });
await input.uploadFile(file);
await p.waitForSelector('#title-textarea #textbox', { timeout: 60000 }); await sleep(2500);
async function setBox(sel, text) {
  await p.evaluate((sel, text) => {
    const el = document.querySelector(sel); el.focus();
    const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r);
    document.execCommand('delete'); document.execCommand('insertText', false, text);
  }, sel, text);
  await sleep(700);
}
await setBox('#title-textarea #textbox', title);
await setBox('#description-textarea #textbox', desc);
const kids = await p.$('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]');
if (kids) { await kids.click(); await sleep(800); }
for (let i = 0; i < 3; i++) { const nx = await p.$('#next-button'); await nx.click(); await sleep(1800); }
const sch = await p.$('#schedule-radio-button, tp-yt-paper-radio-button[name="SCHEDULE"]');
if (sch) { await sch.click(); await sleep(1500); }
const info = await p.evaluate(() => ({
  title: document.querySelector('#title-textarea #textbox')?.innerText,
  link: [...document.querySelectorAll('a')].map(a => a.href).find(h => /youtu\.be\/|shorts\//.test(h)),
  progress: document.querySelector('.progress-label, ytcp-video-upload-progress')?.innerText,
}));
console.log(JSON.stringify(info));
await p.screenshot({ path: shot });
b.disconnect();
