// Potret board.html satu halaman penuh: node board-shot.mjs
import puppeteer from 'puppeteer-core';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'] });
const p = await b.newPage(); const errs = [];
p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('gagal ' + r.url()));
await p.setViewport({ width: 1180, height: 900, deviceScaleFactor: 1 });
await p.goto(pathToFileURL(resolve('../board.html')).href, { waitUntil: 'networkidle0' });
await p.evaluate(async () => { await document.fonts.ready; });
const bad = await p.evaluate(() => [...document.images].filter(i => !i.naturalWidth).map(i => i.src));
await p.screenshot({ path: 'board.png', fullPage: true });
console.log('img rusak', bad.length, 'error', errs);
await b.close();
