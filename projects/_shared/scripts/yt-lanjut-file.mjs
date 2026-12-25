#!/usr/bin/env node
// Lanjutkan upload yang "terganggu" di daftar Shorts YouTube Studio: klik "Lanjutkan upload" pada baris
// yang judulnya memuat <kata>, pilih file MP4 yang sama, lalu tunggu sampai upload selesai. Chrome TIDAK ditutup.
// Pakai: YT_BROWSER_URL='http://[::1]:9222' node projects/_shared/scripts/yt-lanjut-file.mjs "<kata judul>" <file.mp4> [out.png]
import puppeteer from 'puppeteer-core';
import { resolve } from 'node:path';
const [KATA, FILE, OUT = '/tmp/yt-lanjut-file.png'] = process.argv.slice(2);
if (!KATA || !FILE) { console.error('Pakai: yt-lanjut-file.mjs "<kata judul>" <file.mp4> [out.png]'); process.exit(1); }
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 120000 });
const log = [];
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.bringToFront();
  await p.goto(`https://studio.youtube.com/channel/${CH}/videos/short`, { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(4000);
  const rows = await p.$$('ytcp-video-row');
  let row = null;
  for (const r of rows) if ((await r.evaluate(e => e.innerText)).includes(KATA)) { row = r; break; }
  if (!row) { log.push('baris tidak ketemu: ' + KATA); process.exit(0); }
  const btn = await row.evaluateHandle(r => [...r.querySelectorAll('button, ytcp-button, tp-yt-paper-button')]
    .find(x => /lanjutkan upload/i.test(x.innerText || x.getAttribute('aria-label') || '')) || null);
  if (!btn.asElement()) { log.push('tombol "Lanjutkan upload" tidak ketemu'); process.exit(0); }
  await btn.asElement().evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(600);
  const [chooser] = await Promise.all([p.waitForFileChooser({ timeout: 30000 }), (async () => {
    const bx = await btn.asElement().boundingBox(); await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); })()]);
  await chooser.accept([resolve(FILE)]);
  log.push('file dipilih ulang: ' + resolve(FILE));
  // pantau teks progres sampai selesai (maks 40 menit)
  let last = '';
  for (let i = 0; i < 480; i++) {
    await sleep(5000);
    const t = await p.evaluate(() => document.body.innerText.match(/(Mengupload[^\n]*|Upload selesai[^\n]*|Memproses[^\n]*|Pemeriksaan selesai[^\n]*|Upload terganggu[^\n]*)/i)?.[0] || '');
    if (t && t !== last) { console.log(new Date().toISOString().slice(11, 19), t); last = t; }
    if (/Upload selesai|Memproses|Pemeriksaan selesai/i.test(t)) { log.push('selesai: ' + t); break; }
    if (/Upload terganggu/i.test(t) && i > 6) { log.push('masih terganggu: ' + t); break; }
  }
  await p.screenshot({ path: OUT }); log.push('screenshot: ' + OUT);
} finally {
  console.log(log.join('\n'));
  b.disconnect();   // sengaja tidak b.close(): upload bisa masih berjalan
}
