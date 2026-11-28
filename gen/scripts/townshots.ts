// The generated town (?scene=corner&seed=N): eight yaws by day, head-on and one diagonal at dusk,
// an overview; plus the generator's house list and kit gaps as JSON.
// bun gen/scripts/townshots.ts <outdir> <seed> [yaws]
import { open, set, advance, grab, savePng } from '../../rig/scripts/browser';
import { writeFileSync } from 'fs';
const [outdir, seedArg, only] = process.argv.slice(2);
const seed = Number(seedArg ?? 7);
const { browser, page, W, H } = await open({ scene: `corner&seed=${seed}${process.env.EXTRA ?? ""}` });
const town = await page.evaluate(() => (window as any).__town);
writeFileSync(`${outdir}/town-${seed}.json`, JSON.stringify(town, null, 2));
const shots: [string, Record<string, unknown>][] = [
  ['overview', { yaw: 0, elevation: 32, time: 'day', focusY: 3, ppu: 16 }],
  ...[0, 45, 90, 135, 180, 225, 270, 315].map((y): [string, Record<string, unknown>] => [`y${y}`, { yaw: -y, elevation: 32, time: 'day', focusY: 2, ppu: 22 }]),
  ['y0-dusk', { yaw: 0, elevation: 32, time: 'dusk', focusY: 2, ppu: 22 }],
  ['y315-dusk', { yaw: 45, elevation: 32, time: 'dusk', focusY: 2, ppu: 22 }],
  ['game', { yaw: 0, elevation: 32, time: 'day', focusY: 1, ppu: 34 }],
];
for (const [name, st] of shots) {
  if (only && !only.split(',').includes(name)) continue;
  await set(page, { focus: town.focus ?? [0, 0], ...st }); await advance(page, 1 / 30, 15);
  await savePng(await grab(page, W, H), W, H, `${outdir}/town-${seed}-${name}.png`);
}
await browser.close(); console.log('done', JSON.stringify(town.gaps));
process.exit(0);   // a browser that would not close must not hold the script
