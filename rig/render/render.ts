// Render each kit piece's thumbnail through the rig's real pixel pass, at the game camera (32° elevation,
// 34 px per unit, yaw 45, day). It's cropped to the piece and saved at native art size (show it scaled up with
// nearest-neighbour) as <out>/<piece>/y45.png; <out>/index.json records each piece's sizes and a hash of its
// images (v), so a site can cache them for good.
//
//   bun rig/render/render.ts barrel_a crate_a           # these pieces
//   bun rig/render/render.ts --batch list.txt           # the names in a file (one per line, # comments)
//   bun rig/render/render.ts --all                      # every piece in export/kit.json
//   ... --out <dir>                                     # where (default renders/, which git ignores)
//   bun rig/render/render.ts --recipes [name …]         # the recipes (recipes/recipes.ts), all or these, by day at yaw 45:
//                                                       # <out>/recipes/<name>/y45.png and <out>/recipes/index.json, which
//                                                       # also holds each recipe's text, pieces and scene (as data)
//
// It starts its own Vite server for rig/render/ on PORT (default: a free port) and stops it at the end.
// Without characters (no KAYKIT_DIR) it writes an empty character manifest first.
import { chromium } from 'playwright';
import sharp from 'sharp';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { set, advance, grab } from '../scripts/browser';
import { RECIPES, recipeScene, recipePieces } from '../../recipes/recipes';

const REPO = join(import.meta.dir, '../..');
// PORT, else a free one, so several renders (parallel jobs) can run at once
const PORT = process.env.PORT ? Number(process.env.PORT) : await (async () => { const s = Bun.listen({ hostname: '127.0.0.1', port: 0, socket: { data() {} } }); const p = s.port; s.stop(true); return p; })();
const argv = process.argv.slice(2);
const recipes = argv[0] === '--recipes';
// a recipe is a whole plot at the same 34 px per unit, so it needs a far bigger frame than a piece
const ART: [number, number] = recipes ? [2048, 1536] : [1024, 768];
const PAD = 3;
/** The thumbnail: the grid's tile and the detail page's first frame, until the live view takes over.
 *  yaw 45 by day; yaw 0 would look straight at the piece's outer face (it stands turned 180°). */
export const VIEWS: { id: string; yaw: number; time: 'day' | 'dusk'; label: string }[] = [
  { id: 'y45', yaw: 45, time: 'day', label: '45°' },
];

const kit = JSON.parse(readFileSync(join(REPO, 'export/kit.json'), 'utf8'));
const outAt = argv.indexOf('--out');
const OUT = outAt >= 0 ? resolve(argv.splice(outAt, 2)[1]) : join(REPO, 'renders');
let names: string[];
if (recipes) names = argv.length > 1 ? argv.slice(1) : RECIPES.map((r) => r.name);
else if (argv[0] === '--all') names = Object.keys(kit.pieces);
else if (argv[0] === '--batch') names = readFileSync(argv[1], 'utf8').split('\n').map((l) => l.replace(/#.*/, '').trim()).filter(Boolean);
else names = argv;
const unknown = names.filter((n) => (recipes ? !RECIPES.some((r) => r.name === n) : !kit.pieces[n]));
if (unknown.length) { console.error(recipes ? 'no such recipe:' : 'not in export/kit.json:', unknown.join(', ')); process.exit(1); }
if (!names.length) { console.error('no pieces: give names, --batch <file> or --all'); process.exit(1); }

const DIR = recipes ? join(OUT, 'recipes') : OUT;
const scene = (n: string) => (recipes ? `recipe:${n}` : `piece:${n}`);
const manifestFile = join(DIR, 'index.json');
const manifest: Record<string, { v: string; views: Record<string, [number, number]>; [k: string]: unknown }> = existsSync(manifestFile) ? JSON.parse(readFileSync(manifestFile, 'utf8')) : {};

const manifestRig = join(REPO, 'rig/public/manifest.json');
if (!existsSync(manifestRig)) { mkdirSync(join(REPO, 'rig/public'), { recursive: true }); writeFileSync(manifestRig, JSON.stringify({ worldUnit: 'none', cell: 1, packScale: {}, models: {}, clips: {} })); }
process.on('exit', () => vite.kill());
process.on('uncaughtException', (e) => { console.error(e); process.exit(1); });
process.on('unhandledRejection', (e) => { console.error(e); process.exit(1); });
const vite = spawn(join(REPO, 'node_modules/.bin/vite'), ['--port', String(PORT), '--strictPort'], { cwd: join(REPO, 'rig/render'), stdio: ['ignore', 'ignore', 'inherit'] });
const base = `http://127.0.0.1:${PORT}/`;
for (let i = 0; i < 100; i++) { try { await fetch(base); break; } catch { await Bun.sleep(200); } }

const [W, H] = ART;
const browser = await chromium.launch({ channel: 'chromium', headless: true, args: [...(process.platform === 'darwin' ? ['--use-angle=metal'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--enable-gpu', '--ignore-gpu-blocklist', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
const page = await browser.newPage({ viewport: { width: W, height: H } });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`${base}?scene=${scene(names[0])}&art=${W}x${H}&manual&noui&nochars&merge=0`);
await page.waitForFunction(() => (window as any).__api?.ready, null, { timeout: 120000 });

const t0 = Date.now();
for (const name of names) {
  await set(page, { scene: scene(name), time: 'day' });
  // C's flock motion (pigeons) sends a piece up and away for a while: wait until it's back near its origin
  await advance(page, 1 / 30, 1);   // motion places things on its first tick
  let box = await page.evaluate(() => (window as any).__pieceBox());
  const flocks = !recipes && [kit.pieces[name].loop ?? []].flat().some((l: any) => l?.kind === 'flock');
  for (let i = 0; box && flocks && i < 120 && Math.hypot((box.min[0] + box.max[0]) / 2, (box.min[2] + box.max[2]) / 2) > 1.5; i++) {
    await advance(page, 0.5, 1);
    box = await page.evaluate(() => (window as any).__pieceBox());
  }
  if (!box) { console.log(`${name}: nothing in the scene, skipped`); continue; }
  const focus: [number, number] = [(box.min[0] + box.max[0]) / 2, (box.min[2] + box.max[2]) / 2];
  const focusY = (box.min[1] + box.max[1]) / 2;
  const out = join(DIR, name); mkdirSync(out, { recursive: true });
  const views: Record<string, [number, number]> = {};
  // a recipe's water is inside its plot, so it crops like anything else
  const wet = !recipes && await page.evaluate((n) => (window as any).__inWater(n), name);
  for (const v of VIEWS) {
    await set(page, { yaw: v.yaw, elevation: 32, ppu: 34, time: v.time, focus, focusY });
    await advance(page, 1 / 30, 15);
    if (!wet) { const rgba = await grab(page, W, H); views[v.id] = await saveCrop(rgba, bounds(rgba), join(out, `${v.id}.png`)); continue; }
    // In water the frame is water to its edges, so the crop comes from the same view without the water: the
    // piece's outline, cut off below where the box of what shows above the surface ends. dt 0: nothing moves.
    await page.evaluate(() => (window as any).__showWater(false)); await advance(page, 0, 1);
    const r = bounds(await grab(page, W, H));
    await page.evaluate(() => (window as any).__showWater(true)); await advance(page, 0, 1);
    const below = await page.evaluate(([b]) => { const api = (window as any).__api; let y = -Infinity;
      for (const x of [b.min[0], b.max[0]]) for (const z of [b.min[2], b.max[2]]) y = Math.max(y, api.project(x, b.min[1], z).y);
      return Math.ceil(y); }, [box]);
    r[3] = Math.min(r[3], below + PAD);
    views[v.id] = await saveCrop(await grab(page, W, H), r, join(out, `${v.id}.png`));
  }
  // v: a hash of this piece's images, so the site's ?v= changes exactly when a render does (they cache forever)
  const h = new Bun.CryptoHasher('sha1'); for (const v of VIEWS) h.update(readFileSync(join(out, `${v.id}.png`)));
  manifest[name] = { v: h.digest('hex').slice(0, 10), views };
  if (recipes) {   // what the gallery shows beside the picture, and the scene itself, so a live view needs no code
    const r = RECIPES.find((x) => x.name === name)!;
    manifest[name] = { ...manifest[name], title: r.title, blurb: r.blurb, about: r.about, notes: r.notes, size: r.size, pieces: recipePieces(r, kit), scene: recipeScene(r, kit) };
  }
  console.log(`${name}: ${Object.entries(views).map(([k, s]) => `${k} ${s[0]}x${s[1]}`).join(', ')}`);
}
mkdirSync(DIR, { recursive: true });
// recipes keep the order they're listed in (recipes/recipes.ts); pieces go by name
const order = recipes ? (a: string, b: string) => RECIPES.findIndex((r) => r.name === a) - RECIPES.findIndex((r) => r.name === b) : (a: string, b: string) => a.localeCompare(b);
writeFileSync(manifestFile, JSON.stringify(Object.fromEntries(Object.entries(manifest).sort(([a], [b]) => order(a, b))), null, 1) + '\n');
console.log(`${names.length} ${recipes ? 'recipes' : 'pieces'} in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
await Promise.race([browser.close(), Bun.sleep(5000)]);
vite.kill();
process.exit(0);

/** Everything that isn't the background (the corner pixel's colour), as [x0, y0, x1, y1], padded. */
function bounds(rgba: Buffer): [number, number, number, number] {
  const bg = [rgba[0], rgba[1], rgba[2]];
  let x0 = W, y0 = H, x1 = -1, y1 = -1;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4;
    if (rgba[i] !== bg[0] || rgba[i + 1] !== bg[1] || rgba[i + 2] !== bg[2]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  if (x1 < 0) { x0 = 0; y0 = 0; x1 = 15; y1 = 15; }
  return [Math.max(0, x0 - PAD), Math.max(0, y0 - PAD), Math.min(W - 1, x1 + PAD), Math.min(H - 1, y1 + PAD)];
}

/** Crop to r and save at native size. */
async function saveCrop(rgba: Buffer, [x0, y0, x1, y1]: [number, number, number, number], file: string): Promise<[number, number]> {
  // drop the outline-flag alpha (the grab is already top row first)
  const rgb = Buffer.alloc(W * H * 3);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) { rgb[j] = rgba[i]; rgb[j + 1] = rgba[i + 1]; rgb[j + 2] = rgba[i + 2]; }
  const w = x1 - x0 + 1, h = y1 - y0 + 1;
  await sharp(rgb, { raw: { width: W, height: H, channels: 3 } }).extract({ left: x0, top: y0, width: w, height: h }).png({ palette: true, compressionLevel: 9 }).toFile(file);
  return [w, h];
}
