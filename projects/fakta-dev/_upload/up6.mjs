import puppeteer from 'puppeteer-core';
import { resolve } from 'node:path';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DIR = 'projects/fakta-dev/_upload/';
const TITLE = 'Satu kabel putus, internet satu negara lemot? 🌊';
const DESC = "18 November 2026, kabel bawah laut SEA-ME-WE 5 (SMW5) rusak sekitar 11 km dari pantai Pakistan. Menurut Cloudflare Radar, lalu lintas internet di Pakistan turun sampai 36%. Datanya dialihkan ke kabel lain, tapi jalurnya jadi padat. Target perbaikan: 6 Desember 2026. Penyebabnya masih diselidiki, dan menurut otoritas telekomunikasi Pakistan (PTA) belum ada bukti sabotase.\n\nSumber: pengumuman PTA, Cloudflare Radar, Transworld Associates (via pemberitaan).\n\nMenurutmu internet Indonesia aman atau rawan kalau satu kabel putus? Tulis di komentar, terus follow buat fakta dev berikutnya.\n\n#faktadev #kabelbawahlaut #internet #shorts";
const TAGS = "kabel bawah laut putus, internet pakistan lemot, smw5, sea-me-we 5, kabel internet bawah laut, fakta internet, fakta dev, edukasi teknologi";

const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 180000 });
const log = [];
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.bringToFront();

  if (/accounts\.google\.com/.test(p.url())) { console.log("BELUM LOGIN"); process.exit(0); }
  await p.goto('https://studio.youtube.com/channel/UCj_TPq2_A3dzXlIZVkSt8KA/videos/upload?d=ud', { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(3000);
  const input = await p.waitForSelector('input[type="file"]', { timeout: 30000 });
  await input.uploadFile(resolve('projects/fakta-dev/ep-6/fakta-dev-ep6.mp4'));
  log.push('file ep6 dikirim');
  await p.waitForSelector('#title-textarea #textbox', { visible: true, timeout: 60000 });
  await sleep(2500);
  const setText = (sel, t) => p.evaluate((s, t) => { const e = document.querySelector(s); e.focus();
    const r = document.createRange(); r.selectNodeContents(e); const g = getSelection(); g.removeAllRanges(); g.addRange(r);
    document.execCommand('delete', false); document.execCommand('insertText', false, t); }, sel, t);
  await setText('#title-textarea #textbox', TITLE); await sleep(700);
  await setText('#description-textarea #textbox', DESC); await sleep(700);
  const clickSel = async (sel, label) => { const el = await p.$(sel); if (!el) { log.push(label + ': TIDAK KETEMU'); return; }
    await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(400); await el.click(); await sleep(1200); log.push(label + ': ok'); };
  await clickSel('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]', 'bukan untuk anak');
  await clickSel('#toggle-button', 'tampilkan lainnya'); await sleep(1500);
  await clickSel('tp-yt-paper-radio-button[name="VIDEO_HAS_ALTERED_CONTENT_NO"]', 'konten sintetis tidak');
  const tag = await p.$('#tags-container input, ytcp-free-text-chip-bar input');
  if (tag) { await tag.evaluate(e => e.scrollIntoView({ block: 'center' })); await tag.click(); await p.keyboard.type(TAGS + ',', { delay: 5 }); await sleep(800); log.push('tag: ok'); }
  const trig = await p.$('ytcp-form-select#category ytcp-dropdown-trigger') || await p.$('#category ytcp-dropdown-trigger');
  if (trig) { await trig.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(500); await trig.click(); await sleep(1500);
    for (const it of await p.$$('tp-yt-paper-item')) { if (await it.boundingBox() && (await it.evaluate(e => e.innerText.trim())) === 'Pendidikan') { await it.click(); break; } }
    await sleep(1200); }
  const st = await p.evaluate(() => ({
    title: document.querySelector('#title-textarea #textbox').innerText,
    desc: document.querySelector('#description-textarea #textbox').innerText.slice(0, 50),
    tags: [...document.querySelectorAll('ytcp-chip')].map(e => e.innerText.trim()).filter(Boolean).length,
    cat: (document.querySelector('#category') || {}).innerText?.replace(/\s+/g, ' ').slice(0, 40),
    lang: (document.querySelector('#language-input, #language') || {}).innerText?.replace(/\s+/g, ' ').slice(0, 40) }));
  log.push(JSON.stringify(st));
  for (let i = 0; i < 3; i++) { const n = await p.$('#next-button'); if (!n) break; await n.click(); await sleep(2500); }
  const exp = await p.$('#second-container-expand-button');
  if (exp) { const bx = await exp.boundingBox(); if (bx) await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(2000); log.push('bagian Jadwalkan dibuka'); }
  await p.screenshot({ path: DIR + 'visibilitas-ep6.png' });
} finally {
  console.log(log.join('\n'));
  b.disconnect();
}
