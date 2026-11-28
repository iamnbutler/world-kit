// Roof clutter budget (CRITIQUE.md 1.7; kit 1.3): roof patches and moss at most one per roof face and one per four strips, none on a roof
// shorter than 5 along its ridge; and every patch lying down a slope of its roof, not across the ridge.
// No browser: bun gen/scripts/qa-roofs.ts [seeds=1-60]
import { composeTown } from '../town';
import { decorate } from '../../families/attachments/scenes';
const [s0, s1] = (process.argv[2] ?? '1-60').split('-').map(Number);
const nm = (m: string) => m.replace(/^own:/, '').split('#')[0].split('@')[0].split('~')[0];
const STRIP = /^roof_(gable|thatch)40_s\d+_strip/, CLUTTER = /^roof_(patch|moss)_/;
let faces = 0, nstrips = 0, dense = 0, over = 0, small = 0, across = 0, patches = 0, moss = 0;
const bad: string[] = [];
for (let seed = s0; seed <= (s1 ?? s0); seed++) for (const river of [false, true]) {
  const t = composeTown(seed, { river, season: 'summer', levels: seed % 2 === 1 });
  t.houses.forEach((h: any, i: number) => {
    const att = decorate(h.props, { seed: t.seed + i, trade: h.trade, theme: h.theme, season: t.season } as any).slice(h.props.length);
    const strips = h.props.filter((p: any) => STRIP.test(nm(p.m))).map((p: any) => {
      const a = ((p.r ?? 0) * Math.PI) / 180, ax = Math.round((((p.r ?? 0) % 180) + 180) % 180);
      const n: [number, number] = [Math.sin(a), Math.cos(a)];          // the strip's local +Z in the world: across the ridge
      const perp = p.p[0] * n[0] + p.p[1] * n[1], along = p.p[0] * n[1] - p.p[1] * n[0];
      return { p: p.p, y: p.y ?? 0, n, ax, perp, along };
    });
    // a roof: strips on one ridge line (same axis, ridge position and height), touching along it
    const roofs: (typeof strips)[] = [];
    for (const s of [...strips].sort((a, b) => a.along - b.along)) {
      const r = roofs.find((r) => r[0].ax === s.ax && Math.abs(Math.abs(r[0].perp) - Math.abs(s.perp)) < 0.05 && Math.abs(r[0].y - s.y) < 0.05 && r.some((q) => Math.abs(Math.abs(q.along) - Math.abs(s.along)) < 2.6));
      r ? r.push(s) : roofs.push([s]);
    }
    const count = new Map<string, number>();
    for (const c of att.filter((p: any) => CLUTTER.test(nm(p.m)))) {
      const isPatch = nm(c.m).startsWith('roof_patch'); isPatch ? patches++ : moss++;
      let best = -1, bd = 1e9, ri = -1;
      roofs.forEach((r, k) => r.forEach((s) => { const d = Math.hypot(s.p[0] - c.p[0], s.p[1] - c.p[1]); if (d < bd) { bd = d; best = k; } }));
      ri = best; const s = roofs[ri].reduce((a, b) => Math.hypot(a.p[0] - c.p[0], a.p[1] - c.p[1]) < Math.hypot(b.p[0] - c.p[0], b.p[1] - c.p[1]) ? a : b);
      let side: number;
      if (isPatch) {   // it hangs down its local -Z from the ridge
        const a = ((c.r ?? 0) * Math.PI) / 180, down: [number, number] = [-Math.sin(a), -Math.cos(a)], d = down[0] * s.n[0] + down[1] * s.n[1];
        if (Math.abs(d) < 0.7) { across++; bad.push(`seed ${river ? -seed : seed} ${h.g}: ${nm(c.m)} lies across the ridge (r ${c.r}, strip axis ${s.ax})`); }
        side = Math.sign(d);
      } else side = Math.sign((c.p[0] - s.p[0]) * s.n[0] + (c.p[1] - s.p[1]) * s.n[1]);
      const len = roofs[ri].length * 2.5;
      if (len < 5) { small++; bad.push(`seed ${river ? -seed : seed} ${h.g}: ${nm(c.m)} on a roof ${len} long`); }
      const key = `${ri}:${side}`; count.set(key, (count.get(key) ?? 0) + 1);
    }
    const units = h.props.filter((p: any) => /^roof_(gable|thatch)40_s\d+_(strip|end|hip)/.test(nm(p.m))).length;
    faces += roofs.length * 2; nstrips += units;
    const n = att.filter((p: any) => CLUTTER.test(nm(p.m))).length;
    if (n > Math.floor(units / 4)) { dense++; bad.push(`seed ${h.g}: ${n} patches or moss on ${units} ridge pieces`); }
    for (const [k, n] of count) if (n > 1) { over++; bad.push(`seed ${h.g}: ${n} on one face (${k})`); }
  });
}
console.log(`roof faces ${faces} · ridge pieces ${nstrips} · patches ${patches} · moss ${moss} · faces over one ${over} · on small roofs ${small} · patches across the ridge ${across} · houses over one per four strips ${dense}`);
for (const b of bad.slice(0, 12)) console.log('  ' + b);
