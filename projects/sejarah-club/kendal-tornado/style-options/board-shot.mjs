// Potret board.html satu halaman penuh: node board-shot.mjs (jalankan dari folder style-options)
import puppeteer from 'puppeteer-core';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new' });
const p = await b.newPage(); const errs = [];
p.on('pageerror', e => errs.push(e.message));
await p.setViewport({ width: 1180, height: 900, deviceScaleFactor: 1 });
await p.goto(pathToFileURL(resolve('../board.html')).href, { waitUntil: 'networkidle0' });
await p.evaluate(async () => { await document.fonts.ready; document.body.classList.add('showsafe'); });
const meta = await p.evaluate(() => document.querySelector('.meta').innerText);
await p.screenshot({ path: 'board.png', fullPage: true });
console.log(meta.replace(/\n/g, ' | '), '| error', errs);
await b.close();
