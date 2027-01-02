// Isi tanggal + jam di dialog "Opsi penjadwalan" Facebook dengan ketikan keyboard, lalu baca balik nilainya.
// Dengan --done, tekan "Selesai" bila nilai cocok. Tidak menekan tombol Jadwalkan akhir.
// Pakai: node projects/_shared/scripts/fb-schedule.mjs "31 Des 2026" "10:00" [--done] [out.png]
import puppeteer from 'puppeteer-core';

const [dateStr, timeStr] = process.argv.slice(2, 4);
const done = process.argv.includes('--done');
const out = process.argv.slice(4).find(a => a.endsWith('.png')) || '/tmp/fb-schedule.png';
if (!dateStr || !timeStr) { console.error('butuh "<tanggal>" "<jam>"'); process.exit(1); }
const sleep = ms => new Promise(r => setTimeout(r, ms));

const browser = await puppeteer.connect({ browserURL: 'http://[::1]:9222', protocolTimeout: 60000 });
try {
  const pages = await browser.pages();
  const page = pages.find(p => p.url().includes('facebook.com/reels/create'));
  if (!page) throw new Error('tab Buat reel tidak ada');
  await page.bringToFront();
  await page.setViewport({ width: 1280, height: 900 });
  await sleep(800);

  const getFields = () => page.evaluate(() => {
    const d = [...document.querySelectorAll('[role="dialog"]')].find(x => /Opsi penjadwalan/.test(x.innerText || ''));
    if (!d) return null;
    return [...document.querySelectorAll('input[type="text"][role="combobox"]')].filter(el => {
      const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0;
    }).map(el => {
      const r = el.getBoundingClientRect();
      return { value: el.value, cx: Math.round(r.x + r.width / 2), cy: Math.round(r.y + r.height / 2) };
    });
  });

  // buka dialog lewat tombol "Jadwalkan" bila belum terbuka (klik mouse sungguhan)
  let f = await getFields();
  if (!f) {
    const btn = await page.evaluate(() => {
      const b = [...document.querySelectorAll('[role="button"], button')].find(x => {
        const r = x.getBoundingClientRect();
        return (x.innerText || '').trim() === 'Jadwalkan' && r.width > 0 && r.height > 0;
      });
      if (!b) return null;
      const r = b.getBoundingClientRect();
      return { cx: r.x + r.width / 2, cy: r.y + r.height / 2 };
    });
    if (!btn) throw new Error('tombol Jadwalkan tidak ditemukan');
    await page.mouse.click(btn.cx, btn.cy);
    console.log('DIALOG DIBUKA LEWAT Jadwalkan');
    await sleep(2500);
  }

  // pastikan opsi "Jadwalkan untuk nanti" terpilih (klik mouse sungguhan, hanya bila belum)
  const radio = await page.evaluate(() => {
    const r = document.querySelector('input[type="radio"][value="SCHEDULE_FOR_LATER"]');
    if (!r || r.checked) return null;
    const b = r.getBoundingClientRect();
    return { cx: b.x + b.width / 2, cy: b.y + b.height / 2 };
  });
  if (radio) { await page.mouse.click(radio.cx, radio.cy); await sleep(800); }

  f = await getFields();
  if (!f || f.length < 2) throw new Error('kolom tanggal/jam tidak ditemukan');

  async function fill(idx, val) {
    const fld = (await getFields())[idx];
    await page.mouse.click(fld.cx, fld.cy, { clickCount: 3 });
    await sleep(300);
    await page.keyboard.down('Meta'); await page.keyboard.press('KeyA'); await page.keyboard.up('Meta');
    await page.keyboard.press('Backspace');
    await page.keyboard.type(val, { delay: 60 });
    await sleep(400);
    await page.keyboard.press('Enter');
    await sleep(600);
  }
  await fill(0, dateStr);
  await fill(1, timeStr);
  await page.keyboard.press('Tab');
  await sleep(800);

  f = await getFields();
  const got = { tanggal: f?.[0]?.value, jam: f?.[1]?.value };
  console.log('NILAI:', JSON.stringify(got));
  const ok = got.tanggal === dateStr && (got.jam || '').replace('.', ':') === timeStr;
  console.log('COCOK:', ok);

  if (done && ok) {
    const sel = await page.evaluate(() => {
      const d = [...document.querySelectorAll('[role="dialog"]')].find(x => /Opsi penjadwalan/.test(x.innerText || ''));
      if (!d) return null;
      const b = [...document.querySelectorAll('[role="button"], button')].find(x => {
        const r = x.getBoundingClientRect();
        return (x.innerText || '').trim() === 'Selesai' && r.width > 0 && r.height > 0 && x.getAttribute('aria-disabled') !== 'true';
      });
      if (!b) return null;
      const r = b.getBoundingClientRect();
      return { cx: r.x + r.width / 2, cy: r.y + r.height / 2 };
    });
    if (sel) { await page.mouse.click(sel.cx, sel.cy); console.log('SELESAI DIKLIK'); await sleep(2000); }
    else console.log('tombol Selesai tidak ditemukan');
  }
  await page.screenshot({ path: out });
  console.log('SHOT:', out);
} finally {
  browser.disconnect();
}
