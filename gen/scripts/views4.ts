// Four views of a generated town at the kit camera (32°), as one 2 x 2 sheet with the view named in each
// corner: bun gen/scripts/views4.ts <out.png> <seed> [extra url params, e.g. &levels=0] [ppu=20]
// Needs the viewer running (URL=http://127.0.0.1:<port>/).
import { open, set, advance, grab } from '../../rig/scripts/browser';
import sharp from 'sharp';
const [out, seedArg, extra = '', ppuArg] = process.argv.slice(2);
const seed = Number(seedArg ?? 7), ppu = Number(ppuArg ?? 20);
const { browser, page, W, H } = await open({ scene: `corner&seed=${seed}${extra}`, art: '960x600' });
const town = await page.evaluate(() => (window as any).__town);
const tiles: Buffer[] = [];
for (const [y, name] of [[0, 'S (yaw 0)'], [90, 'yaw 90'], [180, 'N (yaw 180)'], [270, 'yaw 270']] as [number, string][]) {
  await set(page, { focus: [0, (town?.focus?.[1] ?? 0)], yaw: -y, elevation: 32, time: 'day', focusY: 2, ppu });
  await advance(page, 1 / 30, 15);
  const rgba = await grab(page, W, H), rgb = Buffer.alloc(W * H * 3);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) { rgb[j] = rgba[i]; rgb[j + 1] = rgba[i + 1]; rgb[j + 2] = rgba[i + 2]; }
  const label = Buffer.from(`<svg width="${W}" height="${H}"><rect x="6" y="6" width="${name.length * 9 + 60}" height="22" fill="black" opacity="0.6"/><text x="12" y="22" font-family="Menlo" font-size="14" fill="white">seed ${seed} · ${name}</text></svg>`);
  tiles.push(await sharp(rgb, { raw: { width: W, height: H, channels: 3 } }).composite([{ input: label }]).png().toBuffer());
}
await sharp({ create: { width: W * 2, height: H * 2, channels: 3, background: '#000' } })
  .composite(tiles.map((input, k) => ({ input, left: (k % 2) * W, top: Math.floor(k / 2) * H }))).png().toFile(out);
await browser.close(); console.log('wrote', out); process.exit(0);
