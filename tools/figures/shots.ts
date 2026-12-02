// Shots of the figures through the rig's pixel pass at the game camera (32 degrees, 34 px per unit; and 7 px per unit, the
// run with URL=http://127.0.0.1:<port>/ (make figures does); rig/scripts/browser.ts reads it when it loads
// game zoomed all the way out), for review: bun tools/figures/shots.ts <out dir>
// Writes lineup.png (every look, a row per tier), far.png (the same at the far zoom), moves_<look>.png (one hero
// playing every clip, caught mid-move), and dusk.png.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { open, set, advance, grab, savePng } from '../../rig/scripts/browser';

const REPO = join(import.meta.dir, '../..');
const OUT = resolve(process.argv[2] ?? 'renders/figures');
mkdirSync(OUT, { recursive: true });
const manifest = join(REPO, 'rig/public/manifest.json');
if (!existsSync(manifest)) { mkdirSync(join(REPO, 'rig/public'), { recursive: true }); writeFileSync(manifest, JSON.stringify({ worldUnit: 'none', cell: 1, packScale: {}, models: {}, clips: {} })); }
const PORT = Number(new globalThis.URL(process.env.URL ?? "http://127.0.0.1:5297/").port);
const vite = spawn(join(REPO, 'node_modules/.bin/vite'), ['--port', String(PORT), '--strictPort'], { cwd: join(REPO, 'rig'), stdio: ['ignore', 'ignore', 'inherit'] });
process.on('exit', () => vite.kill());
process.env.URL = `http://127.0.0.1:${PORT}/`;
for (let i = 0; i < 100; i++) { try { await fetch(process.env.URL); break; } catch { await Bun.sleep(200); } }

const looks = (process.env.LOOKS ?? 'vanguard').split(',');
const shots: { file: string; scene: string; art: string; set: Record<string, unknown>; t: number; scale?: number }[] = [
  { file: 'lineup.png', scene: 'figures', art: '640x360', set: { yaw: 0, elevation: 32, ppu: 34, focus: [0, 0], time: 'day' }, t: 0.5 },
  { file: 'lineup_45.png', scene: 'figures', art: '640x360', set: { yaw: 45, elevation: 32, ppu: 34, focus: [0, 0], time: 'day' }, t: 0.5 },
  { file: 'dusk.png', scene: 'figures', art: '640x360', set: { yaw: 0, elevation: 32, ppu: 34, focus: [0, 0], time: 'dusk' }, t: 0.5 },
  { file: 'far.png', scene: 'figures_far', art: '320x180', set: { yaw: 0, elevation: 32, ppu: 7, focus: [0, 0], time: 'day' }, t: 0.5, scale: 4 },
  ...looks.map((lk) => ({ file: `moves_${lk}.png`, scene: lk === 'vanguard' ? 'figures_moves' : `figures_moves_${lk}`, art: '640x360', set: { yaw: 0, elevation: 32, ppu: 30, focus: [0, 0], time: 'day' }, t: 2.75 })),
];
// SCENE=<name>: one shot of any scene (a family sheet with its stand-in hero, the town) instead
// (a scene named *_far is shot as far.png is: the game zoomed all the way out, enlarged 4x)
const far = /_far$/.test(process.env.SCENE ?? '');
if (process.env.SCENE) shots.splice(0, shots.length, { file: `${process.env.SCENE.replace(/[^a-z0-9_-]/gi, '_')}.png`, scene: process.env.SCENE,
  art: far ? '320x180' : '640x360', set: far ? { yaw: 0, elevation: 32, ppu: 7, focus: [0, 0], time: 'day' } : { time: 'day' }, t: Number(process.env.T ?? 0.5), ...(far ? { scale: 4 } : {}) });
// EXTRA='{"outline":false}': more rig settings for every shot (comparing pixel-pass options)
const EXTRA = process.env.EXTRA ? JSON.parse(process.env.EXTRA) : {};   // e.g. {"ppu":90,"focus":[-1.1,-3.6]} to look closer
if (process.env.ONLY) shots.splice(0, shots.length, ...shots.filter((s) => process.env.ONLY!.split(',').includes(s.file)));
for (const s of shots) {
  const { browser, page, W, H } = await open({ scene: s.scene, art: s.art, chars: true, scale: 1 });
  await set(page, { ...s.set, ...EXTRA });
  await advance(page, 1 / 30, Math.round((process.env.T ? Number(process.env.T) : s.t) * 30));
  await savePng(await grab(page, W, H), W, H, join(OUT, s.file), s.scale ?? 2);
  console.log(join(OUT, s.file));
  await browser.close();
}
process.exit(0);
