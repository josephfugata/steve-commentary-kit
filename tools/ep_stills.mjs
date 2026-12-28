// Run through tools/ep_stills.sh (it does the load check first). <Composition> <out folder> <sec> ... -> stills + sheet_N.jpg, 12 a sheet
import {rmSync} from 'node:fs'; import {bundle} from '@remotion/bundler'; import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {spawnSync} from 'node:child_process'; import fs from 'node:fs';
const [id, out, ...ts] = process.argv.slice(2);
fs.mkdirSync(out, {recursive: true}); for (const f of fs.readdirSync(out)) if (/^(s_|sheet_).*jpg$/.test(f)) fs.unlinkSync(`${out}/${f}`);
const serveUrl = await bundle({entryPoint: 'src/index.ts', symlinkPublicDir: process.platform !== 'win32'}); const b = await openBrowser('chrome');
const q = ts.map(Number), names = q.map((s, i) => `${out}/s_${String(i).padStart(3, '0')}.jpg`);
try { const composition = await selectComposition({serveUrl, id, puppeteerInstance: b}); let k = 0;
  const go = async () => { while (k < q.length) { const i = k++; await renderStill({serveUrl, composition, frame: Math.round(q[i] * 30), output: names[i], imageFormat: 'jpeg', jpegQuality: +(process.env.Q ?? 80), scale: +(process.env.SCALE ?? 1 / 3), puppeteerInstance: b}); } };
  await Promise.all([go(), go(), go()]);
} finally { await b.close({silent: true}); rmSync(serveUrl, {recursive: true, force: true}); }
for (let p = 0; p * 12 < q.length; p++) spawnSync('ffmpeg', ['-nostdin', '-v', 'error', '-y', '-start_number', String(p * 12), '-i', `${out}/s_%03d.jpg`, '-vf', 'tile=3x4:padding=6', '-frames:v', '1', `${out}/sheet_${p}.jpg`]);
console.log(q.length, 'stills');
