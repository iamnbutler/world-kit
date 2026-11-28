// A contact sheet of pieces in their colourways, through the rig's real pixel pass (yaw 45, day, the game
// camera), for choosing and reviewing colourways (CONVENTIONS.md "Colourways"). One row per piece, one cell
// per colourway, labelled.
//
//   bun rig/render/sheet.ts out.png cart_a stall_cloth_red_a        # each piece in every declared colourway
//   bun rig/render/sheet.ts out.png 'cart_a:wood=dirt|wood=stone'  # ad-hoc remaps ('|' between cells)
//   bun rig/render/sheet.ts out.png --declared                       # every piece that has colourways
//
// Needs the render page served (cd rig/render && ../../node_modules/.bin/vite --port 5297), at URL (default http://127.0.0.1:5297/).
import { chromium } from 'playwright';
import sharp from 'sharp';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { set, advance, grab } from '../scripts/browser';

const REPO = join(import.meta.dir, '../..');
const URL = process.env.URL ?? 'http://127.0.0.1:5297/';
const K = Number(process.env.SCALE ?? 3);
const W = 512, H = 384, PAD = 3, LABEL = 18;
const kit = JSON.parse(readFileSync(join(REPO, 'export/kit.json'), 'utf8'));
const [out, ...args] = process.argv.slice(2);
const rows: { piece: string; cells: string[] }[] = [];
for (const a of args[0] === '--declared' ? Object.keys(kit.pieces).filter((n) => kit.pieces[n].colourways) : args) {
  const [piece, adhoc] = a.split(':');
  if (!kit.pieces[piece]) { console.error('not in export/kit.json:', piece); process.exit(1); }
  const declared = (kit.pieces[piece].colourways ?? []).map((c: { name: string }) => c.name);
  rows.push({ piece, cells: adhoc !== undefined ? ['', ...adhoc.split('|')] : declared.length ? declared : [''] });
}

const browser = await chromium.launch({ channel: 'chromium', headless: true, args: [`--use-angle=${process.env.ANGLE ?? 'metal'}`, '--enable-gpu', '--ignore-gpu-blocklist'] });   // ANGLE=gl-egl on a Linux box without a GPU (Mesa llvmpipe)
const page = await browser.newPage({ viewport: { width: W, height: H } });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`${URL}?scene=piece:${rows[0].piece}&art=${W}x${H}&manual&noui&nochars&merge=0`);
await page.waitForFunction(() => (window as any).__api?.ready, null, { timeout: 120000 });

type Cell = { png: Buffer; w: number; h: number; label: string };
const grid: Cell[][] = [];
for (const r of rows) {
  const line: Cell[] = [];
  for (const [i, c] of r.cells.entries()) {
    const first = i === 0 && (kit.pieces[r.piece].colourways?.[0]?.name === c || c === '');
    await set(page, { scene: first ? `piece:${r.piece}` : `piece:${r.piece}!${c}`, time: 'day' });
    await advance(page, 1 / 30, 1);
    const box = await page.evaluate(() => (window as any).__pieceBox());
    if (!box) continue;
    await set(page, { yaw: 45, elevation: 32, ppu: 34, time: 'day', focus: [(box.min[0] + box.max[0]) / 2, (box.min[2] + box.max[2]) / 2], focusY: (box.min[1] + box.max[1]) / 2 });
    await advance(page, 1 / 30, 15);
    line.push({ ...(await crop(await grab(page, W, H))), label: i === 0 && !c ? `${r.piece}` : c || 'as built' });
  }
  grid.push(line);
  console.log(`${r.piece}: ${r.cells.join(', ')}`);
}
await browser.close();

const cw = Math.max(...grid.flat().map((c) => c.w)) * K + 16, ch = Math.max(...grid.flat().map((c) => c.h)) * K + LABEL + 12;
const cols = Math.max(...grid.map((l) => l.length));
const comp: sharp.OverlayOptions[] = [];
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
grid.forEach((line, y) => line.forEach((c, x) => {
  // the piece stands on the cell's floor, its label under it
  comp.push({ input: c.png, left: x * cw + Math.round((cw - c.w * K) / 2), top: y * ch + 6 + (ch - LABEL - 12 - c.h * K) });
  comp.push({ input: Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${cw}" height="${LABEL}"><text x="${cw / 2}" y="14" fill="#cfc6d8" font-family="Menlo, monospace" font-size="12" text-anchor="middle">${esc(c.label)}</text></svg>`), left: x * cw, top: (y + 1) * ch - LABEL - 2 });
}));
await sharp({ create: { width: cols * cw, height: grid.length * ch, channels: 3, background: '#1a1622' } }).composite(comp).png().toFile(out);
console.log(`${out}: ${grid.length} rows`);
process.exit(0);

async function crop(rgba: Buffer): Promise<{ png: Buffer; w: number; h: number }> {
  const rgb = Buffer.alloc(W * H * 3);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) { rgb[j] = rgba[i]; rgb[j + 1] = rgba[i + 1]; rgb[j + 2] = rgba[i + 2]; }
  const bg = [rgb[0], rgb[1], rgb[2]];
  let x0 = W, y0 = H, x1 = -1, y1 = -1;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const j = (y * W + x) * 3;
    if (rgb[j] !== bg[0] || rgb[j + 1] !== bg[1] || rgb[j + 2] !== bg[2]) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  }
  if (x1 < 0) { x0 = 0; y0 = 0; x1 = 15; y1 = 15; }
  x0 = Math.max(0, x0 - PAD); y0 = Math.max(0, y0 - PAD); x1 = Math.min(W - 1, x1 + PAD); y1 = Math.min(H - 1, y1 + PAD);
  const w = x1 - x0 + 1, h = y1 - y0 + 1;
  const png = await sharp(rgb, { raw: { width: W, height: H, channels: 3 } }).extract({ left: x0, top: y0, width: w, height: h })
    .resize(w * K, h * K, { kernel: 'nearest' }).png().toBuffer();
  return { png, w, h };
}
