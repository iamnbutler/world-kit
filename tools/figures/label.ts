// Put each row's clip name down the left of a clip sheet (tools/figures/look.py clips writes <sheet>.txt beside it):
//   bun tools/figures/label.ts renders/figures/clips_vanguard.png
import sharp from 'sharp';
import { readFileSync } from 'node:fs';
const file = process.argv[2];
const names = readFileSync(file + '.txt', 'utf8').trim().split('\n');
const img = sharp(file); const { width = 0, height = 0 } = await img.metadata();
const rowH = height / names.length, W = 190;
const svg = `<svg width="${W}" height="${height}" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#1d1a24"/>` +
  names.map((n, i) => `<text x="${W - 12}" y="${(i + 0.55) * rowH}" font-family="Helvetica, Arial, sans-serif" font-size="${Math.min(22, rowH * 0.3)}" fill="#e8e2d4" text-anchor="end">${n}</text>`).join('') + '</svg>';
const out = await sharp({ create: { width: width + W, height, channels: 3, background: '#1d1a24' } })
  .composite([{ input: Buffer.from(svg), left: 0, top: 0 }, { input: await img.toBuffer(), left: W, top: 0 }]).png().toBuffer();
await sharp(out).toFile(file.replace(/\.png$/, '_labelled.png'));
console.log(file.replace(/\.png$/, '_labelled.png'));
