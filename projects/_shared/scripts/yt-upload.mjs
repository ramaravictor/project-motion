#!/usr/bin/env node
// Upload satu video ke YouTube Studio sampai halaman Visibilitas (jadwal diisi user secara manual).
// Butuh Chrome profil ~/.chrome-yt-upload yang terbuka dengan --remote-debugging-port=9222.
//
// Pakai:  node projects/_shared/scripts/yt-upload.mjs projects/<nama> "<kategori>" "<tag1, tag2, ...>"
//   Membaca projects/<nama>/judul-caption.txt (blok JUDUL lalu CAPTION) dan projects/<nama>/<nama>.mp4.
//   Screenshot halaman Visibilitas disimpan ke projects/<nama>/thumbnail/visibilitas.png.
import puppeteer from 'puppeteer-core';
import { readFileSync, mkdirSync } from 'node:fs';
import { resolve, basename, join } from 'node:path';

const [proj, CAT = 'Olahraga', TAGS = ''] = process.argv.slice(2);
if (!proj) { console.error('Pakai: node yt-upload.mjs projects/<nama> "<kategori>" "<tag, tag>"'); process.exit(1); }
const name = basename(resolve(proj));
const txt = readFileSync(join(proj, 'judul-caption.txt'), 'utf-8');
const TITLE = txt.split(/^CAPTION\s*$/m)[0].replace(/^JUDUL\s*$/m, '').trim();
// caption berhenti sebelum blok TAGS / CATATAN FAKTA (catatan internal, tidak ikut ke deskripsi YouTube)
const DESC = (txt.split(/^CAPTION\s*$/m)[1] || '').split(/^(TAGS|CATATAN FAKTA\b.*)\s*$/m)[0].trim();
if (!TITLE || !DESC || TITLE.length > 100) { console.error(`judul/caption tidak valid (judul ${TITLE.length} karakter)`); process.exit(1); }
const MP4 = resolve(proj, name + '.mp4');
const T_SEL = 'div#textbox[aria-label^="Tambahkan judul"], #title-textarea #textbox';
const D_SEL = 'div#textbox[aria-label^="Beri tahu penonton"], #description-textarea #textbox';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const CH = 'UCj_TPq2_A3dzXlIZVkSt8KA';

const b = await puppeteer.connect({ browserURL: process.env.YT_BROWSER_URL || 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
const log = [];
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.bringToFront();
  if (/accounts\.google\.com/.test(p.url())) { console.log('BELUM LOGIN'); process.exit(0); }
  // YT_RESUME=1: dialog upload sudah terbuka (file sudah terkirim), cukup isi detailnya tanpa upload ulang
  if (process.env.YT_RESUME) log.push('lanjut dialog yang sudah terbuka (tanpa upload ulang)');
  else {
    await p.goto(`https://studio.youtube.com/channel/${CH}/videos/upload?d=ud`, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(3000);
    const input = await p.waitForSelector('input[type="file"]', { timeout: 30000 });
    await input.uploadFile(MP4);
    log.push('file dikirim: ' + MP4);
  }
  await p.waitForSelector(T_SEL, { visible: true, timeout: 120000 });
  await sleep(2500);
  const setText = (sel, t) => p.evaluate((s, t) => { const e = document.querySelector(s); e.focus();
    const r = document.createRange(); r.selectNodeContents(e); const g = getSelection(); g.removeAllRanges(); g.addRange(r);
    document.execCommand('delete', false); document.execCommand('insertText', false, t); }, sel, t);
  await setText(T_SEL, TITLE); await sleep(700);
  await setText(D_SEL, DESC); await sleep(700);
  const clickSel = async (sel, label) => { const el = await p.$(sel); if (!el) { log.push(label + ': TIDAK KETEMU'); return; }
    await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(400); await el.click(); await sleep(1200); log.push(label + ': ok'); };
  // radio Studio: klik mouse sungguhan, lalu pastikan benar-benar tercentang (el.click() kadang tidak tercatat)
  let bad = 0;
  const tick = async (name, label) => {
    for (let k = 0; k < 3; k++) {
      const el = await p.$(`tp-yt-paper-radio-button[name="${name}"]`);
      if (!el) { log.push(label + ': TIDAK KETEMU'); bad++; return; }
      await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(600);
      const bx = await el.boundingBox(); if (bx) await p.mouse.click(bx.x + 12, bx.y + bx.height / 2); await sleep(1200);
      if (await el.evaluate(e => e.getAttribute('aria-checked') === 'true' || e.hasAttribute('checked'))) { log.push(`${label}: tercentang${k ? ` (percobaan ${k + 1})` : ''}`); return; }
    }
    log.push(label + ': GAGAL tercentang'); bad++; };
  await tick('VIDEO_MADE_FOR_KIDS_NOT_MFK', 'bukan untuk anak');
  await clickSel('#toggle-button', 'tampilkan lainnya'); await sleep(1500);
  await tick('VIDEO_HAS_ALTERED_CONTENT_NO', 'konten sintetis tidak');
  if (TAGS) { const tag = await p.$('#tags-container input, ytcp-free-text-chip-bar input');
    if (tag) { await tag.evaluate(e => e.scrollIntoView({ block: 'center' })); await tag.click(); await p.keyboard.type(TAGS + ',', { delay: 5 }); await sleep(800); log.push('tag: ok'); } }
  const trig = await p.$('ytcp-form-select#category ytcp-dropdown-trigger') || await p.$('#category ytcp-dropdown-trigger');
  if (trig) { await trig.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(500); await trig.click(); await sleep(1500);
    let hit = false;
    for (const it of await p.$$('tp-yt-paper-item')) { if (await it.boundingBox() && (await it.evaluate(e => e.innerText.trim())) === CAT) { await it.click(); hit = true; break; } }
    log.push(`kategori ${CAT}: ${hit ? 'ok' : 'TIDAK KETEMU'}`); await sleep(1200); }
  const st = await p.evaluate((T, D) => ({
    title: document.querySelector(T).innerText,
    desc: document.querySelector(D).innerText.slice(0, 50),
    tags: [...document.querySelectorAll('ytcp-chip')].map(e => e.innerText.trim()).filter(Boolean).length,
    cat: (document.querySelector('#category') || {}).innerText?.replace(/\s+/g, ' ').slice(0, 40) }), T_SEL, D_SEL);
  log.push(JSON.stringify(st));
  for (let i = 0; i < 3; i++) { const n = await p.$('#next-button'); if (!n) break;
    const off = await n.evaluate(e => e.hasAttribute('disabled') || e.getAttribute('aria-disabled') === 'true');
    if (off) { log.push(`Berikutnya MATI di langkah ${i + 1}: ada isian wajib yang belum terisi`); bad++; break; }
    await n.click(); await sleep(2500); }
  const exp = await p.$('#second-container-expand-button');
  if (exp) { const bx = await exp.boundingBox(); if (bx) await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(2000); log.push('bagian Jadwalkan dibuka'); }
  else { log.push('BELUM sampai halaman Visibilitas: cek screenshot'); bad++; }
  if (bad) { log.push(`PERLU DICEK: ${bad} masalah`); process.exitCode = 1; }
  mkdirSync(join(proj, 'thumbnail'), { recursive: true });
  await p.screenshot({ path: join(proj, 'thumbnail', 'visibilitas.png') });
  log.push('screenshot: ' + join(proj, 'thumbnail', 'visibilitas.png'));
} finally {
  console.log(log.join('\n'));
  b.disconnect();
}
