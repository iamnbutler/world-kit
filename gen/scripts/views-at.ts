// Four views of one spot in a generated town, close up: bun gen/scripts/views-at.ts <out.png> <seed> <x> <z> [extra] [ppu=34]
import { open, set, advance, grab } from '../../rig/scripts/browser';
import sharp from 'sharp';
const [out, seedArg, xs, zs, extra = '', ppuArg] = process.argv.slice(2);
const seed = Number(seedArg), ppu = Number(ppuArg ?? 34), focus = [Number(xs), Number(zs)];
const { browser, page, W, H } = await open({ scene: `corner&seed=${seed}${extra}`, art: '640x400' });
const tiles: Buffer[] = [];
for (const y of [0, 90, 180, 270]) {
  await set(page, { focus, yaw: -y, elevation: 32, time: 'day', focusY: 2, ppu }); await advance(page, 1 / 30, 15);
  const rgba = await grab(page, W, H), rgb = Buffer.alloc(W * H * 3);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) { rgb[j] = rgba[i]; rgb[j + 1] = rgba[i + 1]; rgb[j + 2] = rgba[i + 2]; }
  const label = Buffer.from(`<svg width="${W}" height="${H}"><rect x="4" y="4" width="170" height="20" fill="black" opacity="0.6"/><text x="9" y="19" font-family="Menlo" font-size="13" fill="white">seed ${seed} · yaw ${y}</text></svg>`);
  tiles.push(await sharp(rgb, { raw: { width: W, height: H, channels: 3 } }).composite([{ input: label }]).png().toBuffer());
}
await sharp({ create: { width: W * 2, height: H * 2, channels: 3, background: '#000' } }).composite(tiles.map((input, k) => ({ input, left: (k % 2) * W, top: Math.floor(k / 2) * H }))).png().toFile(out);
await browser.close(); console.log('wrote', out); process.exit(0);
