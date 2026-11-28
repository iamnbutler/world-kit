// Look at pieces the way a reviewer would: each piece through the rig's real pixel pass at the game camera
// (32° elevation, 34 px per unit), from four yaws by day plus 45° at dusk, all at the same scale, in one sheet.
// One row per piece, columns: yaw 0 (its outer face), 90, 180, 270, then 45 at dusk. Put the family neighbours
// (the stand-in, the pieces it sits beside) in the same call to judge the new piece against them at true size.
//
//   bun rig/render/look.ts <out.png> piece_a [neighbour_b …] [--scale 2]
//   bun rig/render/look.ts <out.png> recipe:timber-house     a whole scene (any name with a colon), on a bigger frame
//
// Nothing in the repo is written (unlike render.ts). It starts its own Vite server for rig/render/ on a free
// port (or PORT), so several can run at once.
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
const [outArg, ...names] = argv;
if (!outArg || !names.length) { console.error('usage: bun rig/render/look.ts <out.png> piece [piece …] [--scale 2]'); process.exit(1); }
const OUT = resolve(outArg);
const kit = JSON.parse(readFileSync(join(REPO, 'export/kit.json'), 'utf8'));
const isScene = (n: string) => n.includes(':');
const unknown = names.filter((n) => !isScene(n) && !kit.pieces[n]);
if (unknown.length) { console.error('not in export/kit.json (run make index):', unknown.join(', ')); process.exit(1); }

// The rig fetches /manifest.json (the KayKit characters). Off the Mac there are none: an empty one will do.
const manifest = join(REPO, 'rig/public/manifest.json');
if (!existsSync(manifest)) { mkdirSync(dirname(manifest), { recursive: true }); writeFileSync(manifest, JSON.stringify({ worldUnit: 'none', cell: 1, packScale: {}, models: {}, clips: {} })); }

const PORT = process.env.PORT ? Number(process.env.PORT) : await freePort();
const VIEWS = [
  { yaw: 0, time: 'day' }, { yaw: 90, time: 'day' }, { yaw: 180, time: 'day' }, { yaw: 270, time: 'day' }, { yaw: 45, time: 'dusk' },
] as const;
// a scene (a recipe's plot) is far bigger than a piece at the same 34 px per unit
const [W, H] = names.some(isScene) ? [2048, 1536] : [1024, 768];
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
await page.goto(`${base}?scene=${isScene(names[0]) ? names[0] : 'piece:' + names[0]}&art=${W}x${H}&manual&noui&nochars&merge=0`);
await page.waitForFunction(() => (window as any).__api?.ready, null, { timeout: 120000 });

type Cell = { buf: Buffer; w: number; h: number };
const rows: Cell[][] = [];
for (const name of names) {
  await set(page, { scene: isScene(name) ? name : `piece:${name}`, time: 'day' });
  await advance(page, 1 / 30, 1);
  const box = await page.evaluate(() => (window as any).__pieceBox());
  if (!box) { console.log(`${name}: nothing in the scene`); continue; }
  const focus: [number, number] = [(box.min[0] + box.max[0]) / 2, (box.min[2] + box.max[2]) / 2];
  const focusY = (box.min[1] + box.max[1]) / 2;
  const row: Cell[] = [];
  for (const v of VIEWS) {
    await set(page, { yaw: v.yaw, elevation: 32, ppu: 34, time: v.time, focus, focusY });
    await advance(page, 1 / 30, 15);
    row.push(crop(await grab(page, W, H)));
  }
  const size = box.max.map((m: number, i: number) => (m - box.min[i]).toFixed(2)).join(' x ');
  console.log(`${name}: bounds ${size} (x y z)`);
  rows.push(row);
}
await Promise.race([browser.close(), Bun.sleep(5000)]);
vite.kill();

// One cell size for the whole sheet, so every piece is at the same scale; pieces stand on the cell's bottom.
const cw = Math.max(...rows.flat().map((c) => c.w)), ch = Math.max(...rows.flat().map((c) => c.h));
const GAP = 6;
const SW = VIEWS.length * (cw + GAP) + GAP, SH = rows.length * (ch + GAP) + GAP;
const comps: sharp.OverlayOptions[] = [];
rows.forEach((row, r) => row.forEach((c, i) => comps.push({
  input: c.buf, raw: { width: c.w, height: c.h, channels: 3 },
  left: GAP + i * (cw + GAP) + Math.floor((cw - c.w) / 2), top: GAP + r * (ch + GAP) + (ch - c.h),
})));
mkdirSync(dirname(OUT), { recursive: true });
const sheet = await sharp({ create: { width: SW, height: SH, channels: 3, background: { r: 40, g: 40, b: 46 } } }).composite(comps).png().toBuffer();
await sharp(sheet).resize(SW * SCALE, SH * SCALE, { kernel: 'nearest' }).png().toFile(OUT);
console.log(`${OUT}: rows ${names.join(', ')}; columns yaw 0, 90, 180, 270 (day), 45 (dusk)`);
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
