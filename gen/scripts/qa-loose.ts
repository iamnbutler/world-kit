// CRITIQUE §7.2: loose props sit against something (a wall, stall, cart, fence, table, trough, well), turned to
// its angle within 10 degrees. Counts loose props in towns that stand free (nothing within REACH) or askew.
// bun gen/scripts/qa-loose.ts [seeds=1-30] [--list]
import { composeTown, dressTown } from '../town';
import { readFileSync } from 'node:fs';
const meta = JSON.parse(readFileSync('export/kit.json', 'utf8'));
const [s0, s1] = (process.argv[2] ?? '1-30').split('-').map(Number), list = process.argv.includes('--list');
const base = (m: string) => m.replace(/^own:/, '').split('#')[0].split('~')[0].split('@')[0].replace(/_(spring|summer|autumn|winter)$/, '');
const LOOSE = /^(crate|barrel|sack|basket|bucket|pot_|chest|stool|cart_barrow|firewood|log_|goods_spill|net_heap|rope_coil|creels|oars|wheel_spare|sawhorse|grindstone)/;
const ANCHOR = /^(edge_retain|heap_|windmill|watermill|millstone|gate_|lychgate|wall_|infill|plinth|door_|hole_|shopfront|stall_|cart_a|cart_load|fence|lowwall|hedge|townwall|table|tavern_table|trough|well_|woodshed|bench|forge|anvil|tool_rack|noticeboard|hitching|lean|porch|crane|quay|net_rack|marketcross|fountain)/;
const REACH = 0.8;   // from the anchor's footprint edge to the prop's centre
// turn only shows on boxy pieces: round ones (pots, upright barrels, buckets, baskets, coils) look the same at any angle
const BOXY = /^(crate|chest|cart_barrow|stool_square|sack|barrel_lying|goods_spill|sawhorse|wheel_spare|oars|creels|firewood|log_)/;
let total = 0, free = 0, askew = 0; const kinds = new Map<string, number>(), where: string[] = [];
const off90 = (a: number) => { const d = (((a % 90) + 90) % 90); return Math.min(d, 90 - d); };
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of [false, true]) {
  const t: any = composeTown(seed, { river, season: 'summer', levels: seed % 2 === 1 });
  const all = [...t.props, ...t.houses.flatMap((h: any) => h.props), ...dressTown(t, meta)].filter((p: any) => p.m.startsWith('own:'));
  const anchors = all.filter((p: any) => ANCHOR.test(base(p.m)));
  for (const p of all) {
    const n = base(p.m); if (!LOOSE.test(n) || (p.y ?? 0) > 0.3) continue;   // goods standing on a table or trestle ride it
    total++;
    let best: any = null, bd = REACH;
    for (const a of anchors) {
      // distance to the anchor's footprint: a segment along its local X (half its width), less half its depth
      const pc = meta.pieces[base(a.m)], f = pc?.footprint ?? pc?.size ?? [0.5, 0.5], hx = (f[0] ?? 0.5) / 2, hz = (f[1] ?? f[0] ?? 0.5) / 2;
      const t_ = ((a.r ?? 0) * Math.PI) / 180, ux = Math.cos(t_), uz = -Math.sin(t_);
      const dx = p.p[0] - a.p[0], dz = p.p[1] - a.p[1], along = Math.max(-hx, Math.min(hx, dx * ux + dz * uz));
      const d = Math.max(0, Math.hypot(dx - along * ux, dz - along * uz) - hz);
      if (d < bd) { bd = d; best = a; }
    }
    const why = !best ? 'free' : BOXY.test(n) && off90((p.r ?? 0) - (best.r ?? 0)) > 10.01 ? 'askew' : '';
    if (!why) continue;
    why === 'free' ? free++ : askew++;
    const k = `${why} ${n}`; kinds.set(k, (kinds.get(k) ?? 0) + 1);
    if (list && where.length < 20) where.push(`${river ? -seed : seed} ${why} ${n} [${p.p.map((v: number) => v.toFixed(1))}] r ${Math.round(p.r ?? 0)}${best ? ` by ${base(best.m)} r ${Math.round(best.r ?? 0)}` : ''}`);
  }
}
console.log(`loose props over ${(s1 ?? s0) - s0 + 1} seeds x2: ${total}; free-standing ${free}, askew ${askew}`);
for (const [k, v] of [...kinds].sort((a, b) => b[1] - a[1]).slice(0, 18)) console.log(`  ${v}× ${k}`);
for (const w of where) console.log('   ', w);
