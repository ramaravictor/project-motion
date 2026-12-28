// Style frame per scene (Tahap 2): seekTo(t1 - 0.5) in render mode, plus a contact sheet.
import puppeteer from 'puppeteer-core';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
const here = dirname(fileURLToPath(import.meta.url)), out = join(here, process.argv[2] || 'tahap2');
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'] });
const p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920 });
await p.goto(pathToFileURL(join(here, '..', 'index.html')).href + '?render=1');
await p.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 120000 });
const S = await p.evaluate(() => window.OPENER.SCENES.map(s => [s.id, s.t1]));
for (const [id, t1] of S) { await p.evaluate(t => window.seekTo(t), t1 - 0.5); await new Promise(r => setTimeout(r, 120));
  await p.screenshot({ path: join(out, id + '.png'), clip: { x: 0, y: 0, width: 1080, height: 1920 } }); }
await b.close(); console.log('stills', S.length);
