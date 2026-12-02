import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { mkdirSync } from 'node:fs';
const require = createRequire('/Users/ramaravictor/rvctr_remotion_demo/package.json');
const puppeteer = require('puppeteer-core');
const [html, outDir, ...times] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'], timeout: 90000 });
const p = await b.newPage();
p.on('pageerror', e => console.error('[page] ' + e.message));
await p.setViewport({ width: 1080, height: 1920 });
await p.goto(pathToFileURL(resolve(html)).href + '?render=1', { waitUntil: 'networkidle0' });
await p.waitForFunction(() => window.OPENER && window.OPENER.ready, { timeout: 30000 });
for (const t of times) { await p.evaluate(x => window.seekTo(x), +t); await p.screenshot({ path: `${outDir}/t${String(t).padStart(5, '0')}.png` }); }
await b.close();
