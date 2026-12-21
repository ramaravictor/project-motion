// Potret frame per waktu dengan menunggu Promise seekTo (frame Blender tergambar): node stills.mjs <out-dir> t1 t2 ...
import puppeteer from 'puppeteer-core';
import { resolve, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const [out, ...ts] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'] });
const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.setViewport({ width: 1080, height: 1920 });
await p.goto(pathToFileURL(resolve(here, '../index.html')).href + '?render=1', { waitUntil: 'networkidle0' });
await p.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 60000 });
for (const t of ts) { await p.evaluate(async t => { await window.seekTo(+t); }, t); await p.screenshot({ path: resolve(out, `t${t}.png`) }); }
console.log('ok', ts.length, 'error', errs);
await b.close();
