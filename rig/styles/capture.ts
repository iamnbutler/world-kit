// Capture the style explorations: every shot (scene + camera) through every style, at one output size, so they
// compare like for like. The pixel pass is captured at half size and scaled up 2× nearest, as the game shows it.
//
//   bun rig/styles/capture.ts <outdir> [--styles pixel,diorama,...] [--shots village-green:game,...] [--glb]
//
// --glb also writes each shot's scene as <outdir>/glb/<scene>.glb plus <scene>.json (camera, sun, ground bake) for
// rig/styles/cycles.py.
import { chromium } from 'playwright';
import sharp from 'sharp';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { SHOTS, OUT_W, OUT_H } from './shots';

const REPO = join(import.meta.dir, '../..');
const argv = process.argv.slice(2);
const opt = (k: string) => { const i = argv.indexOf(k); if (i < 0) return undefined; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const styles = (opt('--styles') ?? 'pixel,diorama,tiltshift,toon,painterly').split(',');
const only = opt('--shots')?.split(',');
const glb = argv.includes('--glb'); if (glb) argv.splice(argv.indexOf('--glb'), 1);
const OUT = resolve(argv[0] ?? 'renders/styles');
mkdirSync(OUT, { recursive: true });
const shots = SHOTS.filter((s) => !only || only.includes(`${s.scene}:${s.view}`) || only.includes(s.scene));

const manifest = join(REPO, 'rig/public/manifest.json');
if (!existsSync(manifest)) { mkdirSync(dirname(manifest), { recursive: true }); writeFileSync(manifest, JSON.stringify({ worldUnit: 'none', cell: 1, packScale: {}, models: {}, clips: {} })); }

const PORT = process.env.PORT ? Number(process.env.PORT) : await freePort();
const vite = spawn(join(REPO, 'node_modules/.bin/vite'), ['--port', String(PORT), '--strictPort'], { cwd: join(REPO, 'rig/render'), stdio: ['ignore', 'ignore', 'ignore'] });
process.on('exit', () => vite.kill());
const base = `http://127.0.0.1:${PORT}/`;
for (let i = 0; i < 100; i++) { try { await fetch(base); break; } catch { await Bun.sleep(200); } }
const gpu = process.platform === 'darwin' ? ['--use-angle=metal'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const browser = await chromium.launch({ channel: 'chromium', headless: true, args: [...gpu, '--enable-gpu', '--ignore-gpu-blocklist'] });

const exported = new Set<string>();
for (const style of styles) {
  const pixel = style === 'pixel';
  const [aw, ah] = pixel ? [OUT_W / 2, OUT_H / 2] : [OUT_W, OUT_H];
  const page = await browser.newPage({ viewport: { width: OUT_W, height: OUT_H } });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.log('[page]', m.text().slice(0, 400)); });
  const first = shots[0];
  await page.goto(`${base}?scene=${first.scene}&art=${aw}x${ah}&manual&noui&nochars&merge=0${pixel ? '' : '&style=' + style}`);
  await page.waitForFunction(() => (window as any).__api?.ready, null, { timeout: 300000 });
  for (const s of shots) {
    const t0 = performance.now();
    await page.evaluate((s) => (window as any).__api.set(s), { scene: s.scene, time: s.time ?? 'day' });
    await page.evaluate((s) => (window as any).__api.set(s), { yaw: s.yaw, elevation: s.elevation, ppu: pixel ? s.ppu : s.ppu * 2, focus: s.focus, focusY: s.focusY ?? 0, cutaway: false });
    await page.evaluate(() => (window as any).__api.advance(1 / 30, 4));
    const b64: string = await page.evaluate(() => (window as any).__api.grab());
    const rgba = Buffer.from(b64, 'base64');
    let img = sharp(rgba, { raw: { width: aw, height: ah, channels: 4 } }).removeAlpha();
    if (pixel) img = sharp(await img.png().toBuffer()).resize(OUT_W, OUT_H, { kernel: 'nearest' });
    const file = join(OUT, `${s.scene.replace(/^recipe:/, "")}-${s.view}-${style}.png`);
    await img.png().toFile(file);
    console.log(`${file} ${((performance.now() - t0) / 1000).toFixed(1)}s`);
    if (glb && style === 'diorama' && !exported.has(s.scene)) { exported.add(s.scene); await exportGlb(page, s); }
  }
  await page.close();
}
await Promise.race([browser.close(), Bun.sleep(5000)]);
vite.kill();
process.exit(0);

async function exportGlb(page: any, s: (typeof SHOTS)[number]) {
  const dir = join(OUT, 'glb'); mkdirSync(dir, { recursive: true });
  const { glb, meta, bake } = await page.evaluate(async () => (window as any).__exportForCycles());
  const name = s.scene.replace(/^recipe:/, '');
  writeFileSync(join(dir, `${name}.glb`), Buffer.from(glb, 'base64'));
  await sharp(Buffer.from(bake.rgba, 'base64'), { raw: { width: bake.w, height: bake.h, channels: 4 } }).removeAlpha().flip().png().toFile(join(dir, `${name}-ground.png`));
  writeFileSync(join(dir, `${name}.json`), JSON.stringify({ ...meta, shots: SHOTS.filter((x) => x.scene === s.scene) }, null, 1));
  console.log(`${dir}/${name}.glb`);
}

async function freePort(): Promise<number> {
  const sv = Bun.listen({ hostname: '127.0.0.1', port: 0, socket: { data() {} } });
  const p = sv.port; sv.stop(true); return p;
}
