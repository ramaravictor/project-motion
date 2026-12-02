import puppeteer from 'puppeteer-core';
import { resolve } from 'node:path';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DIR = 'projects/fakta-dev/_upload/';
const TITLE = 'Kenapa error di kode namanya bug? 🐛';
const DESC = `Programmer nyebut error itu bug. Dan dulu, bug-nya beneran serangga.

9 September 1947, komputer Harvard Mark II lagi dites. Operatornya nemu ngengat nyangkut di rilei nomor 70, panel F. Ngengatnya ditempel di buku log dengan catatan: "First actual case of bug being found." Plot twist-nya, kata bug udah dipakai buat gangguan mesin sejak zaman Edison.

Sumber: Naval History and Heritage Command (foto NH 96566-KN); surat Thomas Edison ke Tivadar Puskás, 1878.

Kirim ke temen yang lagi pusing benerin bug, dan follow buat fakta dev berikutnya.

#faktadev #bug #programming #shorts`;
const TAGS = 'asal kata bug, sejarah bug komputer, harvard mark ii, debugging, fakta programming, fakta dev, sejarah komputer, edukasi teknologi';

const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9222', defaultViewport: null, protocolTimeout: 90000 });
const log = [];
try {
  const p = (await b.pages()).find(x => x.url().includes('studio.youtube.com')) || (await b.pages())[0];
  await p.bringToFront();

  // 1. baca jadwal ep 1 (hanya membaca)
  await p.goto('https://studio.youtube.com/channel/UCj_TPq2_A3dzXlIZVkSt8KA/videos/short', { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(4000);
  if (/accounts\.google\.com/.test(p.url())) { console.log('BELUM LOGIN'); process.exit(0); }
  const href = await p.evaluate(() => {
    const row = [...document.querySelectorAll('ytcp-video-row')].find(r => r.innerText.includes('Internet kamu ternyata bukan dari satelit'));
    const a = row && row.querySelector('a[href*="/video/"]');
    return a ? a.href.replace(/\/video\/([^/]+).*/, '/video/$1/edit') : null;
  });
  if (href) {
    await p.goto(href, { waitUntil: 'networkidle2', timeout: 60000 });
    await sleep(4000);
    const v = await p.$('ytcp-video-metadata-visibility');
    const bx = v && await v.boundingBox();
    if (bx) { await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2); await sleep(2500); }
    const info = await p.evaluate(() => ({
      date: document.querySelector('#datepicker-trigger')?.innerText.trim() || null,
      inputs: [...document.querySelectorAll('input')].filter(e => e.getBoundingClientRect().width > 0).map(e => e.value).filter(Boolean) }));
    log.push('jadwal ep1: ' + JSON.stringify(info));
  } else log.push('jadwal ep1: video tidak ketemu di daftar Shorts');

  // 2. upload ep 2 (navigasi baru membuang menu jadwal ep 1 tanpa menyimpan)
  await p.goto('https://studio.youtube.com/channel/UCj_TPq2_A3dzXlIZVkSt8KA/videos/upload?d=ud', { waitUntil: 'networkidle2', timeout: 60000 });
  await sleep(3000);
  const input = await p.waitForSelector('input[type="file"]', { timeout: 30000 });
  await input.uploadFile(resolve('projects/fakta-dev/ep-2/fakta-dev-ep2.mp4'));
  log.push('file ep2 dikirim');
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
  await p.screenshot({ path: DIR + 'visibilitas-ep2.png' });
} finally {
  console.log(log.join('\n'));
  b.disconnect();
}
