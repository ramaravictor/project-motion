#!/usr/bin/env node
// Cek status/jadwal video di daftar konten Shorts YouTube Studio, lalu tutup Chrome profil upload.
//   YT_BROWSER_URL='http://[::1]:9222' node projects/_shared/scripts/yt-cek-jadwal.mjs "<kata judul 1>" "<kata judul 2>" ...
//   --keep : jangan tutup Chrome
import puppeteer from 'puppeteer-core';
const args = process.argv.slice(2).filter(a => a !== '--keep');
const keep = process.argv.includes('--keep');
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.goto(`https://studio.youtube.com/channel/${CH}/videos/short`, { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(4000);
  const rows = await p.evaluate(() => [...document.querySelectorAll('ytcp-video-row')].map(r => r.innerText.replace(/\s+/g, ' ').trim()));
  for (const k of args) {
    const hit = rows.filter(r => r.toLowerCase().includes(k.toLowerCase()));
    console.log(`== ${k}: ${hit.length ? hit.map(h => h.slice(0, 260)).join(' || ') : 'TIDAK DITEMUKAN di daftar'}`);
  }
  await p.screenshot({ path: '/tmp/yt-daftar-konten.png' });
  console.log('screenshot: /tmp/yt-daftar-konten.png');
} finally {
  if (!keep) { await b.close(); console.log('Chrome profil upload ditutup'); } else b.disconnect();
}
