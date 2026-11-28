// A short clip of ambient motion at the kit camera: frames on the 8 Hz motion clock, then an animated GIF.
//   URL=http://127.0.0.1:5231/ bun rig/scripts/motionclip.ts <out.gif> <scene> <x,z> [seconds=12] [ppu=34] [art=320x200] [yaw=0] [t0=0]
// Steps the sim 1/8 s a frame (one motion tick), so the clip plays at real speed at 8 fps. Needs ffmpeg.
import { open, set, advance, grab, savePng } from './browser';
import { mkdtempSync, rmSync } from 'fs';
import { tmpdir } from 'os';
import { join } from 'path';
const [out, scene, at, secs = '12', ppu = '34', art = '320x200', yaw = '0', t0 = '0'] = process.argv.slice(2);
const { browser, page, W, H } = await open({ scene, art });
const focus = at.split(',').map(Number);
await set(page, { focus, yaw: -Number(yaw), elevation: 32, time: 'day', focusY: 0, ppu: Number(ppu) });
if (Number(t0) > 0) await advance(page, 1 / 8, Math.round(Number(t0) * 8));
const dir = mkdtempSync(join(tmpdir(), 'motionclip-'));
const n = Math.round(Number(secs) * 8);
for (let i = 0; i < n; i++) {
  await advance(page, 1 / 8, 1);
  await savePng(await grab(page, W, H), W, H, `${dir}/f${String(i).padStart(4, '0')}.png`);
}
await browser.close();
const p = Bun.spawnSync(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '8', '-i', `${dir}/f%04d.png`,
  '-filter_complex', '[0]split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none', '-loop', '0', out]);
if (p.exitCode) console.log(p.stderr.toString());
rmSync(dir, { recursive: true });
console.log(`${out}: ${n} frames`);
process.exit(0);
