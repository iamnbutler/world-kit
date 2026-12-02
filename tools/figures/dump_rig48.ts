// Snapshot new-game's rig48 motion library (the character design source) as pose samples, for families/figures to
// solve onto its skeleton. Run by hand when the design changes; the build only reads the committed JSON, so CI and
// anyone building the kit never need new-game:
//   bun tools/figures/dump_rig48.ts ~/code/new-game > families/figures/rig48_clips.json
// Per look: its body (rig48 props.mjs bodyOf) and every clip the game asks for, sampled every 1000/30 ms from the
// clip's own poseAt / keys (the same call rig48's expand() makes), plus the authored frame starts and the impact beat.
const NG = process.argv[2] ?? `${process.env.HOME}/code/new-game`;
const R = `${NG}/tools/art/rig48`;
const { BASE, scalePose, sample } = await import(`${R}/skel.mjs`);
const { bodyOf, POSE_SCALE } = await import(`${R}/props.mjs`);
// the looks to snapshot: rig48/looks/<file>.mjs; LOOKS=a,b overrides (the townsfolk join the same way)
const LOOKS = process.env.LOOKS ? process.env.LOOKS.split(',') : ['vanguard', 'lancer', 'warden', 'invoker', 'arcanist', 'mystic', 'lumen', 'bard', 'ebbkeeper', 'wraith'];
const FPS = 30;
const r3 = (x: any): any => (Array.isArray(x) ? x.map(r3) : typeof x === 'number' ? Math.round(x * 1000) / 1000 + 0 : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, r3(v)])) : x);
// a sample keeps only what differs from BASE (the solver starts from BASE)
const lean = (o: any) => Object.fromEntries(Object.entries(r3(o)).filter(([k, v]) => JSON.stringify(v) !== JSON.stringify(r3((BASE as any)[k]))));
const out: any = { source: 'new-game tools/art/rig48', fps: FPS, base: r3(BASE), looks: {} };
for (const id of LOOKS) {
  const mod = await import(`${R}/looks/${id}.mjs`);
  const look = (Object.values(mod).find((v: any) => v && v.id === id && v.regions) ?? Object.values(mod).find((v: any) => v && v.regions && v.face)) as any;   // a townsperson's id is tf-<file>
  const clips: any = {};
  const k = POSE_SCALE[look.props] ?? 1;   // rig48 expand(): poses are authored for the adult; a kid's shrink with its body
  for (const c of mod.CLIPS as any[]) {
    const name = c.grip ? `${c.name}@${c.grip}` : c.name;
    const total = c.ms.reduce((a: number, b: number) => a + b, 0);
    const n = Math.max(1, Math.round((total / 1000) * FPS));
    const at = (t: number) => { const raw = c.poseAt ? c.poseAt(t) : sample(c.keys, t); const P = scalePose({ ...BASE, ...raw }, k); const o: any = {}; for (const k of Object.keys(P)) if (k !== 'sweep' && typeof P[k] !== 'function') o[k] = P[k]; return o; };
    const frames = [];
    for (let i = 0; i <= n; i++) frames.push(lean(at(Math.min(total, (i * 1000) / FPS))));
    let t = 0; const starts = c.ms.map((m: number) => { const s = t; t += m; return s; });
    clips[name] = { ms: c.ms, starts, total, impact: c.impact ?? null, box: c.box, frames };
  }
  const { regions, armors, items, loadout, face, geom, ramps } = look;
  out.looks[id] = { kind: look.kind, body: r3(bodyOf(look)), look: JSON.parse(JSON.stringify({ regions, armors, items, loadout, face, geom, ramps })), clips };
}
console.log(JSON.stringify(out));
