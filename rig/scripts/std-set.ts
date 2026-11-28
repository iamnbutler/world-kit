// The standard capture set (CRITIQUE.md, "Rules for this round"): seeds 7, 12 and 22 at art=854x480, UI
// hidden, no characters, the game camera head-on and turned 45°, by day; plus seed 12 head-on at dusk.
//   bun rig/scripts/std-set.ts <outdir>             (viewer serving; URL=... for another port)
// Then put two sets side by side with rig/scripts/std-compare.ts.
import { open, set, advance, grab, savePng } from './browser';
import { mkdirSync } from 'fs';
const out = process.argv[2] ?? '/tmp/std';
mkdirSync(out, { recursive: true });
const STD: [number, string, Record<string, unknown>][] = [];
for (const seed of [7, 12, 22]) {
  STD.push([seed, 'y0-day', { yaw: 0, time: 'day' }], [seed, 'y45-day', { yaw: -45, time: 'day' }]);
  if (seed === 12) STD.push([seed, 'y0-dusk', { yaw: 0, time: 'dusk' }]);
}
for (const seed of [7, 12, 22]) {
  const { browser, page, W, H } = await open({ scene: `corner&seed=${seed}${process.env.EXTRA ?? ""}` });
  const town = await page.evaluate(() => (window as any).__town);
  for (const [s, name, st] of STD) if (s === seed) {
    await set(page, { focus: town.focus ?? [0, 0], focusY: 1, elevation: 32, ppu: 34, ...st }); await advance(page, 1 / 30, 15);
    await savePng(await grab(page, W, H), W, H, `${out}/std-${seed}-${name}.png`);
  }
  await browser.close(); console.log('seed', seed, 'done');
}
process.exit(0);   // a browser that would not close must not hold the script
