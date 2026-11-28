// Before and after side by side for the standard set: one row per shot, before on the left.
//   bun rig/scripts/std-compare.ts <beforedir> <afterdir> <out.png> [scale=0.5]
import sharp from 'sharp';
import { readdirSync } from 'fs';
const [bdir, adir, out, sc] = process.argv.slice(2);
const s = Number(sc ?? 0.5);
const names = readdirSync(adir).filter((f) => /^std-.*\.png$/.test(f)).sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
const m = await sharp(`${adir}/${names[0]}`).metadata();
const w = Math.round(m.width! * s), h = Math.round(m.height! * s), gap = 6;
const tile = (f: string) => sharp(f).resize(w, h, { kernel: 'nearest' }).png().toBuffer();
const comps: sharp.OverlayOptions[] = [];
for (const [i, n] of names.entries()) {
  comps.push({ input: await tile(`${bdir}/${n}`), left: 0, top: i * (h + gap) }, { input: await tile(`${adir}/${n}`), left: w + gap, top: i * (h + gap) });
}
await sharp({ create: { width: 2 * w + gap, height: names.length * (h + gap) - gap, channels: 3, background: '#17141c' } }).composite(comps).png().toFile(out);
console.log(out, names.join(' '));
process.exit(0);
