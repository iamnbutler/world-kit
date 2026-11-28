// Four views at the kit camera (32°, 34 px per unit, day) for the quiet audit and its before/after.
//   bun rig/scripts/quietshots.ts <outdir> <name> <scene> [ppu=34] [yaws=0,90,180,270]
// Writes <outdir>/<name>-y<yaw>.png (art resolution, 2x nearest). No characters. FOCUS=x,z and ART=WxH override.
import { open, set, advance, grab, savePng } from './browser';
const [outdir, name, scene, ppuArg, yawsArg] = process.argv.slice(2);
const ppu = Number(ppuArg ?? 34);
const { browser, page, W, H } = await open({ scene, art: process.env.ART });   // ART=854x640 for a taller frame
const town = await page.evaluate(() => (window as any).__town ?? null);
const focus = process.env.FOCUS ? process.env.FOCUS.split(",").map(Number) : town?.focus ?? (await page.evaluate(() => (window as any).__api.focus));
for (const y of (yawsArg ?? '0,90,180,270').split(',').map(Number)) {
  await set(page, { focus, yaw: -y, elevation: 32, time: 'day', focusY: 1, ppu }); await advance(page, 1 / 30, 15);
  await savePng(await grab(page, W, H), W, H, `${outdir}/${name}-y${y}.png`);
}
await browser.close(); process.exit(0);
