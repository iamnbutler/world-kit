// Draw a town's walkable grid (gen/walk.ts) to a PNG: bun gen/scripts/walk-map.ts seed [out.png] [levels 0/1] [river]
// white open, black blocked, blue-grey raised, red open but a drop from a neighbour.
import { composeTown, dressTown } from '../town';
import { seasonalize } from '../furniture';
import { walkGrid } from '../walk';
import { readFileSync } from 'node:fs';
import sharp from 'sharp';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const [seed, out = `/tmp/walk-${process.argv[2]}.png`, lv, river] = process.argv.slice(2);
const t = composeTown(+seed, { levels: lv === undefined ? undefined : lv === '1', river: river === '1' });
const ps = seasonalize([...t.props, ...dressTown(t, meta)], meta, t.season) as any[];
const g = walkGrid(t, ps, meta);
const px = Buffer.alloc(g.w * g.h * 3);
for (let k = 0; k < g.w * g.h; k++) {
  const v = g.ok[k] ? (g.y[k] > 0.05 ? [150 + 80 * (g.y[k] / 1.2) | 0, 170, 220] : [235, 235, 225]) : [20, 20, 28];
  px.set(v, k * 3);
}
await sharp(px, { raw: { width: g.w, height: g.h, channels: 3 } }).resize(g.w * 4, g.h * 4, { kernel: 'nearest' }).png().toFile(out);
console.log(out, g.w, g.h, 'open', g.ok.reduce((a, b) => a + b, 0));
