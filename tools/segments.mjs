// node tools/segments.mjs 225-536 672-820 ... -> out/seg/<from>.mp4 (one bundle, one browser)
import {rmSync} from 'node:fs'; import {availableParallelism} from 'node:os'; import {bundle} from '@remotion/bundler'; import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer';
import {spawnSync} from 'node:child_process';
if (spawnSync('bash', ['tools/preflight.sh', 'render', '--wait', '9'], {stdio: 'inherit'}).status !== 0) process.exit(1); // the check lives here so a pipe can't hide its answer
const serveUrl = await bundle({entryPoint: 'src/index.ts', symlinkPublicDir: process.platform !== 'win32'}); const b = await openBrowser('chrome', {chromiumOptions: {gl: process.env.GL ?? null}});
try { const composition = await selectComposition({serveUrl, id: process.env.COMP ?? 'Day61r', puppeteerInstance: b});
  for (const r of process.argv.slice(2)) { const [a, z] = r.split('-').map(Number); const t = Date.now();
    await renderMedia({serveUrl, composition, codec: 'h264', crf: Number(process.env.CRF ?? 14), muted: true, concurrency: Math.min(Number(process.env.CONC ?? 4), availableParallelism()), jpegQuality: 95, frameRange: [a, z], outputLocation: `${process.env.OUT ?? 'out/seg'}/${String(a).padStart(6, '0')}.mp4`, puppeteerInstance: b}); console.log(r, Math.round((Date.now() - t) / 1000) + 's'); }
} finally { await b.close({silent: true}); rmSync(serveUrl, {recursive: true, force: true}); }
