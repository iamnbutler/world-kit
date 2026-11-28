// Contact sheet: bun rig/scripts/grid.ts <out.png> <cols> <scale> <img...>
import sharp from 'sharp';
const [out, colsA, scaleA, ...files] = process.argv.slice(2);
const cols = +colsA, s = +scaleA;
const m = await sharp(files[0]).metadata();
const w = Math.round(m.width! * s), h = Math.round(m.height! * s);
const tiles = await Promise.all(files.map((f) => sharp(f).resize(w, h, { kernel: 'nearest' }).png().toBuffer()));
await sharp({ create: { width: w * cols, height: h * Math.ceil(files.length / cols), channels: 3, background: '#17141c' } })
  .composite(tiles.map((t, i) => ({ input: t, left: (i % cols) * w, top: Math.floor(i / cols) * h }))).png().toFile(out);
