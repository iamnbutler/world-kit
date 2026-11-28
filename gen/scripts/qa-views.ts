// Per-view occlusion check (docs/design/camera-and-visibility.md rules 3 and 7): for each town and each of the eight
// views (named by the camera's side, S = yaw 0), how much of the main street and the square the buildings
// hide, which doors are hidden in the view they face, and which things people go to (stalls, wells, crosses,
// fountains, notice boards, signposts) are hidden in more than two of the four axis views.
// Kinds:
// - buried-street: in the two views where the street runs across the screen (S, N), more than a quarter of
//   its length keeps under 4 of street in view past the near row (rule 3's table: a main street leaves 4-8
//   visible past a two-storey near row); or over 40% of the square's room (the square and the street in front
//   of it) hidden in an axis view (rule 7). Rule 7's 40% line is for the square only: rule 3's own street
//   (2 storeys on 16-20) hides about 12 of it, 60-75%, in the view where a row is near.
// - hidden-door: a door hidden in the view it faces.
// - hidden-station: a stall, well, cross, fountain, notice board or signpost hidden in 3+ of the axis views.
// No browser. bun gen/scripts/qa-views.ts [seeds=1-60] [--list kind] [--river|--both] [--table] [--street N]
import { composeTown, dressTown } from '../town';
import { heightMap, hidden, hiddenShare, VIEWS, AXIS } from '../visibility';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const BAY = 2.5;
const argv = process.argv.slice(2);
const [s0, s1] = (argv.find((a) => /^\d/.test(a)) ?? '1-60').split('-').map(Number);
const list = argv.includes('--list') ? argv[argv.indexOf('--list') + 1] : '', table = argv.includes('--table');
const rivers = argv.includes('--river') ? [true] : argv.includes('--both') ? [false, true] : [false];
const STREET = argv.includes('--street') ? Number(argv[argv.indexOf('--street') + 1]) : undefined;
const STATION = /^(stall_(frame|double|trestle)|well_base|marketcross|fountain|statue|notice|signpost|pump_|trough_|well_canopy)/;
const nm = (m: string) => (m.startsWith('own:') ? m.slice(4).split('#')[0].split('@')[0].split('!')[0] : '');
type Hit = { seed: string; kind: string; what: string; note?: string };
const hits: Hit[] = [];
const median = (xs: number[]) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[Math.floor(s.length / 2)] : 0; };
const rows: { seed: string; clearS: number; clearN: number; shortS: number; shortN: number; street: Record<string, number>; square: Record<string, number> | null; doors: number; doorsHidden: number; stations: number; stationsHidden: number }[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of rivers) {
  const label = `${river ? 'r' : ''}${seed}`;
  const t: any = composeTown(seed, { river, season: 'summer', levels: seed % 2 === 1, street: STREET });
  const props = [...t.props, ...dressTown(t, meta)];
  const M = t.room, pad = (M + 2) * BAY;
  const H = heightMap(props, meta, [t.X - pad, t.Z - pad, t.X + t.W * BAY + pad, t.Z + t.H * BAY + pad]);
  const yAt = (x: number, z: number) => { for (const L of t.levels) { const [x0, z0, x1, z1] = L.rect; if (x > x0 && x < x1 && z > z0 && z < z1) return L.y; } return 0; };
  // ground points on a 0.5 grid over the given cells
  const pts = (cells: number[]): [number, number, number][] => cells.flatMap((i: number) => {
    const cx = t.X + (i % t.W) * BAY, cz = t.Z + Math.floor(i / t.W) * BAY, out: [number, number, number][] = [];
    for (let a = 0.25; a < BAY; a += 0.5) for (let b = 0.25; b < BAY; b += 0.5) out.push([cx + a, cz + b, yAt(cx + a, cz + b)]);
    return out;
  });
  const streetCells = t.kinds.map((k: string, i: number) => (k === 'street' ? i : -1)).filter((i: number) => i >= 0);
  const street = hiddenShare(H, pts(streetCells));
  // the square's room: its cells and the street in front of them (a hall covers its own floor)
  const sqCols = new Set<number>((t.square?.cells ?? []).map((i: number) => i % t.W));
  const room = t.square && !t.square.hall && t.square.cells.length ? [...t.square.cells, ...streetCells.filter((i: number) => sqCols.has(i % t.W))] : [];
  const square = room.length ? hiddenShare(H, pts(room)) : null;
  // the street across the screen (S and N): per 0.5 along it, the depth of street in view
  const zN = t.Z + t.HN * BAY, zS = t.Z + (t.HN + t.HST) * BAY, clear: Record<string, number[]> = { S: [], N: [] };
  for (const v of ['S', 'N']) {
    const c = VIEWS.find((q) => q.name === v)!.c;
    for (let x = t.X + 0.25; x < t.X + t.W * BAY; x += 0.5) {
      if (sqCols.has(Math.floor((x - t.X) / BAY)) || (t.river && t.river.cols.includes(Math.floor((x - t.X) / BAY)))) continue;   // the square's room is checked as a room; a bridge isn't street
      let n = 0; for (let z = zN + 0.25; z < zS; z += 0.5) if (!hidden(H, x, z, yAt(x, z), c)) n++;
      clear[v].push(n * 0.5);
    }
  }
  const short = (v: string) => clear[v].filter((d) => d < 4).length / Math.max(1, clear[v].length);
  for (const v of ['S', 'N']) if (short(v) > 0.25) hits.push({ seed: label, kind: 'buried-street', what: `street from ${v}`, note: `${Math.round(short(v) * 100)}% of its length under 4 in view` });
  for (const v of AXIS) if (square && square[v] > 0.4) hits.push({ seed: label, kind: 'buried-street', what: `square from ${v}`, note: `${Math.round(square[v] * 100)}%` });
  // doors: hidden in the view the door faces (the camera on the door's road side)
  const SIDE: Record<string, string> = { N: 'N', E: 'E', S: 'S', W: 'W' };
  let doorsHidden = 0;
  for (const h of t.houses) {
    const v = VIEWS.find((q) => q.name === SIDE[h.road])!;
    if (hidden(H, h.door[0], h.door[1], yAt(h.door[0], h.door[1]), v.c)) { doorsHidden++; hits.push({ seed: label, kind: 'hidden-door', what: h.g, note: `faces ${h.road}` }); }
  }
  // stations: hidden in more than two of the four axis views
  const st = props.filter((p: any) => STATION.test(nm(p.m)) && !p.g);
  let stationsHidden = 0;
  for (const p of st) {
    const y = (p.y ?? 0), n = AXIS.filter((v) => hidden(H, p.p[0], p.p[1], y, VIEWS.find((q) => q.name === v)!.c)).length;
    if (n > 2) { stationsHidden++; hits.push({ seed: label, kind: 'hidden-station', what: nm(p.m), note: `${n}/4 views at ${p.p.map((v: number) => v.toFixed(1))}` }); }
  }
  rows.push({ seed: label, street, square, clearS: median(clear.S), clearN: median(clear.N), shortS: short('S'), shortN: short('N'), doors: t.houses.length, doorsHidden, stations: st.length, stationsHidden });
}
const pc = (v: number) => `${Math.round(v * 100)}`.padStart(3);
if (table) {
  console.log('seed   street hidden % (S SE E NE N NW W SW)   in view S/N (median)   square room hidden % (S E N W)   doors hid  stations hid');
  for (const r of rows) console.log(`${r.seed.padEnd(5)}  ${VIEWS.map((v) => pc(r.street[v.name])).join('')}   ${r.clearS.toFixed(1).padStart(5)} ${r.clearN.toFixed(1).padStart(5)}            ${r.square ? AXIS.map((v) => pc(r.square![v])).join('') : '   (none)   '}        ${String(r.doorsHidden).padStart(3)}/${String(r.doors).padEnd(3)}  ${r.stationsHidden}/${r.stations}`);
}
// summary: the mean and worst share per view, over the towns
const mean = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / Math.max(1, xs.length);
console.log(`\ntowns ${rows.length}`);
console.log(`street hidden, mean per view: ${VIEWS.map((v) => `${v.name} ${pc(mean(rows.map((r) => r.street[v.name])))}%`).join(' · ')}`);
console.log(`street hidden, worst axis view per town: mean ${pc(mean(rows.map((r) => Math.max(...AXIS.map((v) => r.street[v])))))}%, max ${pc(Math.max(...rows.map((r) => Math.max(...AXIS.map((v) => r.street[v])))))}%`);
console.log(`street in view past the near row (S / N), median of the medians: ${median(rows.map((r) => r.clearS)).toFixed(1)} / ${median(rows.map((r) => r.clearN)).toFixed(1)}; length under 4 in view, mean: ${pc(mean(rows.map((r) => r.shortS)))}% / ${pc(mean(rows.map((r) => r.shortN)))}%`);
const sq = rows.filter((r) => r.square);
console.log(`square room hidden (${sq.length} open squares), mean per axis view: ${AXIS.map((v) => `${v} ${pc(mean(sq.map((r) => r.square![v])))}%`).join(' · ')}; worst ${pc(Math.max(0, ...sq.map((r) => Math.max(...AXIS.map((v) => r.square![v])))))}%`);
console.log(`doors hidden in the view they face: ${rows.reduce((a, r) => a + r.doorsHidden, 0)} of ${rows.reduce((a, r) => a + r.doors, 0)} · stations hidden in 3+ axis views: ${rows.reduce((a, r) => a + r.stationsHidden, 0)} of ${rows.reduce((a, r) => a + r.stations, 0)}`);
const by = new Map<string, Hit[]>(); for (const h of hits) by.set(h.kind, [...(by.get(h.kind) ?? []), h]);
for (const [k, hs] of by) {
  console.log(`\n${k}: ${hs.length} (towns ${new Set(hs.map((h) => h.seed)).size})`);
  if (k === list) for (const h of hs) console.log('   ', JSON.stringify(h));
}
process.exit(by.has('buried-street') && STREET === undefined ? 1 : 0);   // a buried street fails make qa; doors and stations are reported
