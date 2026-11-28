// A sheet of slice sets assembled at several widths (kit 1.5, CONVENTIONS "Spanning pieces: slices"), through
// the rig's real pixel pass at the kit camera (32° elevation, 34 px per unit), every row at one scale. Columns:
// yaw 0 and 45 by day, 45 at dusk (the seams with the lights on). Each row is a run of pieces:
//
//   bun rig/render/slices.ts <out.png> [--scale 2] 'gate_arch_lane_a' 'gate_arch_lane_l+gate_arch_lane_mid_a*2+gate_arch_lane_r' …
//
// A row is pieces joined by `+`; `*n` repeats one; a trailing `~` turns one 180° (an `lr` end used on the right).
// Each piece takes its kit.json `run` (else its width) along the run, centred on the origin. `label=` before a
// row names it. Nothing in the repo is written. It starts its own Vite server for rig/render/ (or PORT).
import { chromium } from 'playwright';
import sharp from 'sharp';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { set, advance, grab } from '../scripts/browser';

const REPO = join(import.meta.dir, '../..');
const argv = process.argv.slice(2);
let SCALE = 2;
const si = argv.indexOf('--scale');
if (si >= 0) { SCALE = Number(argv[si + 1]); argv.splice(si, 2); }
const [outArg, ...rowsArg] = argv;
if (!outArg || !rowsArg.length) { console.error("usage: bun rig/render/slices.ts <out.png> 'a_l+a_mid_a*2+a_r' … [--scale 2]"); process.exit(1); }
const OUT = resolve(outArg);
const kit = JSON.parse(readFileSync(join(REPO, 'export/kit.json'), 'utf8'));

type Row = { label: string; scene: string; width: number };
const rowsIn: Row[] = rowsArg.map((spec) => {
  let label = spec;
  const eq = spec.indexOf('=');
  if (eq > 0 && !spec.slice(0, eq).includes('+')) { label = spec.slice(0, eq); spec = spec.slice(eq + 1); }
  const items: { n: string; turn: number }[] = [];
  for (let tok of spec.split('+')) {
    const turn = tok.endsWith('~') ? 180 : 0; if (turn) tok = tok.slice(0, -1);
    const [n, rep] = tok.split('*');
    if (!kit.pieces[n]) { console.error(`not in export/kit.json (run make index): ${n}`); process.exit(1); }
    for (let k = 0; k < Number(rep ?? 1); k++) items.push({ n, turn });
  }
  const len = (n: string) => kit.pieces[n].run ?? kit.pieces[n].span ?? kit.pieces[n].size?.[0] ?? 2.5;
  const width = items.reduce((a, it) => a + len(it.n), 0);
  let x = -width / 2;
  const parts = items.map((it) => { const at = x + len(it.n) / 2; x += len(it.n); return `${it.n}@${at.toFixed(3)}@${it.turn}`; });
  return { label: label === spec ? `${width.toFixed(2).replace(/\.?0+$/, '')}: ${spec}` : label, scene: `run:${parts.join(',')}`, width };
});

const manifest = join(REPO, 'rig/public/manifest.json');
if (!existsSync(manifest)) { mkdirSync(dirname(manifest), { recursive: true }); writeFileSync(manifest, JSON.stringify({ worldUnit: 'none', cell: 1, packScale: {}, models: {}, clips: {} })); }

const PORT = process.env.PORT ? Number(process.env.PORT) : await freePort();
const VIEWS = [{ yaw: 0, time: 'day' }, { yaw: 45, time: 'day' }, { yaw: 45, time: 'dusk' }] as const;
const [W, H] = [1600, 900];
const PAD = 4;

const vite = spawn(join(REPO, 'node_modules/.bin/vite'), ['--port', String(PORT), '--strictPort'], { cwd: join(REPO, 'rig/render'), stdio: ['ignore', 'ignore', 'ignore'] });
process.on('exit', () => vite.kill());
process.on('uncaughtException', (e) => { console.error(e); process.exit(1); });
process.on('unhandledRejection', (e) => { console.error(e); process.exit(1); });
const base = `http://127.0.0.1:${PORT}/`;
for (let i = 0; i < 100; i++) { try { await fetch(base); break; } catch { await Bun.sleep(200); } }

const gpu = process.platform === 'darwin' ? ['--use-angle=metal'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const browser = await chromium.launch({ channel: 'chromium', headless: true, args: [...gpu, '--enable-gpu', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: W, height: H } });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`${base}?scene=${encodeURIComponent(rowsIn[0].scene)}&art=${W}x${H}&manual&noui&nochars&merge=0`);
await page.waitForFunction(() => (window as any).__api?.ready, null, { timeout: 120000 });

type Cell = { buf: Buffer; w: number; h: number };
const rows: Cell[][] = [];
for (const row of rowsIn) {
  await set(page, { scene: row.scene, time: 'day' });
  await advance(page, 1 / 30, 1);
  const box = await page.evaluate(() => (window as any).__pieceBox());
  if (!box) { console.log(`${row.label}: nothing in the scene`); continue; }
  const focus: [number, number] = [(box.min[0] + box.max[0]) / 2, (box.min[2] + box.max[2]) / 2];
  const focusY = (box.min[1] + box.max[1]) / 2;
  const cells: Cell[] = [];
  for (const v of VIEWS) {
    await set(page, { yaw: v.yaw, elevation: 32, ppu: 34, time: v.time, focus, focusY });
    await advance(page, 1 / 30, 15);
    cells.push(crop(await grab(page, W, H)));
  }
  console.log(`${row.label}: bounds ${box.max.map((m: number, i: number) => (m - box.min[i]).toFixed(2)).join(' x ')}`);
  rows.push(cells);
}
await Promise.race([browser.close(), Bun.sleep(5000)]);
vite.kill();

// columns share a width, rows keep their own height; pieces stand on the row's bottom, a label above each row
const GAP = 6, LH = 11;
const cw = VIEWS.map((_, i) => Math.max(...rows.map((r) => r[i].w)));
const rh = rows.map((r) => Math.max(...r.map((c) => c.h)));
const SW = cw.reduce((a, b) => a + b + GAP, GAP), SH = rh.reduce((a, b) => a + b + GAP + LH, GAP);
const comps: sharp.OverlayOptions[] = [];
let top = GAP;
rows.forEach((row, r) => {
  const esc = rowsIn[r].label.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  comps.push({ input: Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${SW}" height="${LH}"><text x="${GAP}" y="${LH - 2}" font-family="Menlo, monospace" font-size="9" fill="#bdb6c8">${esc}</text></svg>`), left: 0, top });
  top += LH;
  let left = GAP;
  row.forEach((c, i) => {
    comps.push({ input: c.buf, raw: { width: c.w, height: c.h, channels: 3 }, left: left + Math.floor((cw[i] - c.w) / 2), top: top + (rh[r] - c.h) });
    left += cw[i] + GAP;
  });
  top += rh[r] + GAP;
});
mkdirSync(dirname(OUT), { recursive: true });
const sheet = await sharp({ create: { width: SW, height: SH, channels: 3, background: { r: 40, g: 40, b: 46 } } }).composite(comps).png().toBuffer();
await sharp(sheet).resize(SW * SCALE, SH * SCALE, { kernel: 'nearest' }).png().toFile(OUT);
console.log(`${OUT}: ${rows.length} rows; columns yaw 0 (day), 45 (day), 45 (dusk)`);
process.exit(0);

function crop(rgba: Buffer): Cell {
  const rgb = Buffer.alloc(W * H * 3);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) { rgb[j] = rgba[i]; rgb[j + 1] = rgba[i + 1]; rgb[j + 2] = rgba[i + 2]; }
  let x0 = W, y0 = H, x1 = -1, y1 = -1;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const j = (y * W + x) * 3;
    if (rgb[j] !== rgb[0] || rgb[j + 1] !== rgb[1] || rgb[j + 2] !== rgb[2]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  if (x1 < 0) { x0 = 0; y0 = 0; x1 = 15; y1 = 15; }
  x0 = Math.max(0, x0 - PAD); y0 = Math.max(0, y0 - PAD); x1 = Math.min(W - 1, x1 + PAD); y1 = Math.min(H - 1, y1 + PAD);
  const w = x1 - x0 + 1, h = y1 - y0 + 1, buf = Buffer.alloc(w * h * 3);
  for (let y = 0; y < h; y++) rgb.copy(buf, y * w * 3, ((y0 + y) * W + x0) * 3, ((y0 + y) * W + x1 + 1) * 3);
  return { buf, w, h };
}

async function freePort(): Promise<number> {
  const s = Bun.listen({ hostname: '127.0.0.1', port: 0, socket: { data() {} } });
  const p = s.port; s.stop(true); return p;
}
