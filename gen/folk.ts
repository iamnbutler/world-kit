// Townsfolk for the generated town. The corner scene's dress hook calls
// townsfolk(T, props) once the town is dressed and puts the result after the party in its actors.
//
// Roles are placed from what the generator laid down:
// - merchants behind stalls and trestles (facing their customers), now and then reaching for goods;
// - the smith at the anvil or forge, striking; a farmer or two in the fields, stooping;
// - two guards inside each town gate; children chasing round the square's centrepiece;
// - walkers on the street and lanes, out and back along a run of open road cells, stopping now
//   and then; at dusk a lamplighter going from lamp to lamp.
// Each actor carries `when`, the time presets it shows in: a busy market by day, a few walkers and
// the guards at night. At most CAP load, and at most SHOWN show at once.
// KayKit characters, recoloured by role through the asset remap (source ramp -> our ramp).
import type { ActorDesc } from '../rig/src/actors';
import type { Prop } from '../families/houses/scenes';
import type { Town } from './town';
import { BAY, type V2 } from './types';

type Folk = ActorDesc;
const CAP = 30, SHOWN = 24;
const ALL = ['day', 'dusk', 'night', 'dawn', 'rain'], DAY = ['day', 'dawn'], BUSY = ['day'], LATE = ['dusk', 'rain'];

// role looks: a KayKit model, a recolour of its cloth ramps (source ramp -> ours), and the adventurer's
// gear left off so they read as townspeople: no wizard hats, bear hats, masks, quivers or capes
// (Rogue and Rogue_Hooded wear green `cloth` and `pine`; the Mage's robe is `purple`, the Ranger's tunic `blue`)
type Look = { model: string; remap: any; hide?: string[] };
const CIVIL = ['Cape', 'Hat', 'BearHat', 'Mask', 'Quiver'];
const LOOK: Record<'merchant' | 'smith' | 'farmer' | 'guard' | 'child' | 'walker', Look[]> = {
  merchant: [{ model: 'Adventurers:Rogue', remap: { ramps: { cloth: 'red', pine: 'red' } }, hide: CIVIL }, { model: 'Adventurers:Rogue', remap: { ramps: { cloth: 'blue', pine: 'blue', wood: 'dirt' } }, hide: CIVIL },
             { model: 'Adventurers:Mage', remap: { ramps: { purple: 'autumn' } }, hide: CIVIL }, { model: 'Adventurers:Mage', remap: { ramps: { purple: 'bone', blue: 'red' } }, hide: CIVIL }],
  smith: [{ model: 'Adventurers:Barbarian', remap: {}, hide: CIVIL }],
  farmer: [{ model: 'Adventurers:Ranger', remap: { ramps: { blue: 'grass', dirt: 'wood' } }, hide: CIVIL }, { model: 'Adventurers:Ranger', remap: { ramps: { blue: 'autumn' } }, hide: CIVIL }],
  guard: [{ model: 'Adventurers:Knight', remap: {} }],
  child: [{ model: 'Adventurers:Rogue', remap: { ramps: { cloth: 'blue', pine: 'blue' } }, hide: CIVIL }, { model: 'Adventurers:Rogue', remap: { ramps: { cloth: 'autumn', pine: 'autumn' } }, hide: CIVIL }],
  walker: [{ model: 'Adventurers:Rogue_Hooded', remap: { ramps: { cloth: 'red', pine: 'red' } }, hide: CIVIL }, { model: 'Adventurers:Rogue_Hooded', remap: { ramps: { cloth: 'blue', pine: 'blue' } }, hide: CIVIL },
           { model: 'Adventurers:Rogue_Hooded', remap: { ramps: { cloth: 'dirt', pine: 'wood' } }, hide: CIVIL }, { model: 'Adventurers:Rogue', remap: { ramps: { cloth: 'bone', pine: 'purple' } }, hide: CIVIL },
           { model: 'Adventurers:Ranger', remap: { ramps: { blue: 'red' } }, hide: CIVIL }, { model: 'Adventurers:Mage', remap: { ramps: { purple: 'blue' } }, hide: CIVIL },
           { model: 'Adventurers:Mage', remap: { ramps: { purple: 'grass' } }, hide: CIVIL }, { model: 'Adventurers:Rogue', remap: { ramps: { cloth: 'autumn', pine: 'autumn' } }, hide: CIVIL },
           { model: 'Adventurers:Barbarian', remap: {}, hide: CIVIL }],
};

const name = (p: Prop) => (p.m.startsWith('own:') ? p.m.slice(4).split('#')[0] : '');
const front = (r: number): V2 => [-Math.sin((r * Math.PI) / 180), -Math.cos((r * Math.PI) / 180)];   // a piece's -Z, in world
const faceTo = (d: V2) => (Math.atan2(d[0], d[1]) * 180) / Math.PI;                                     // actor yaw that looks along d

export function townsfolk(t: Town, props: Prop[], seed = t.seed): Folk[] {
  let s = (seed * 2654435761) >>> 0;
  const R = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const pick = <T,>(xs: readonly T[]) => xs[Math.floor(R() * xs.length)];
  const out: Folk[] = [];
  let n = 0;
  const add = (role: keyof typeof LOOK, at: V2, when: string[], d: Folk['do'], extra: Partial<Folk> = {}) => {
    if (out.length >= CAP) return;
    const look = pick(LOOK[role]);
    out.push({ id: `folk_${role}_${n++}`, model: look.model, remap: look.remap, hide: look.hide, s: role === 'child' ? undefined : 0.93 + R() * 0.1, at, when, do: d, folk: true, ...extra });   // adults vary a little in height
  };

  // solid ground props block walking: a cell is open if no solid prop stands within 0.9 of its centre
  const SOLID = /^(stall_|well_|fountain_|marketcross|statue|tree_|bush_|cart_|haystack|woodshed|pig_pen|trough|bench|lamppost|signpost|hitching|noticeboard|crate|barrel|heap_|forge|anvil|pump|flagpole|pole_|tree_planter|goods_spill|sack|basket|table_|stool_|stocks|pillory|bucket|horse_)/;
  // each solid with a rough radius by kind (the folk module gets no kit index), so routes keep clear of its edge
  const RAD: [RegExp, number][] = [[/^fountain_c/, 2.4], [/^(fountain_|cart_a|stall_)/, 1.35], [/^(haystack|woodshed|pig_pen|well_|marketcross|statue|pillory)/, 1.1],
    [/^(cart_barrow|trough|table_|stocks|bench|noticeboard|hitching_rail|goods_spill|horse_)/, 0.85], [/^tree_(?!planter)/, 0.5], [/^tree_planter/, 1.1]];
  const solids = props.filter((p) => SOLID.test(name(p)) && !p.g).map((p) => ({ p: p.p, r: RAD.find(([re]) => re.test(name(p)))?.[1] ?? 0.45 }));
  const centre = (i: number): V2 => [t.X + ((i % t.W) + 0.5) * BAY, t.Z + (Math.floor(i / t.W) + 0.5) * BAY];
  const isRoad = (i: number) => ['street', 'path', 'square', 'trans'].includes(t.kinds[i]);
  const open = (p: V2, r = 0.9) => solids.every((q) => Math.hypot(q.p[0] - p[0], q.p[1] - p[1]) > q.r + r - 0.45);   // r: the walker's clearance (0.45 = touching a small prop)
  const clearLeg = (a: V2, b: V2) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25); for (let k = 1; k < n; k++) if (!open([a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], 0.7)) return false; return true; };
  const upper = (p: V2) => t.levels.find((L) => p[0] > L.rect[0] && p[0] < L.rect[2] && p[1] > L.rect[1] && p[1] < L.rect[3]);
  const lowerOnly = (p: V2) => !upper(p);   // actors walk on y 0; keep them off a raised level

  // merchants: behind stalls (front row) and trestles, facing the customers; more by day
  const stalls = props.filter((p) => /^stall_(frame|trestle)/.test(name(p)) && lowerOnly(p.p));
  const spots: V2[] = [];   // back-to-back trestles share a back: one merchant there, not two
  stalls.sort(() => R() - 0.5).filter((p) => {
    const f = front(p.r ?? 0), back = name(p).startsWith('stall_frame') ? 0.95 : 0.7, at: V2 = [p.p[0] - f[0] * back, p.p[1] - f[1] * back];
    if (spots.some((q) => Math.hypot(q[0] - at[0], q[1] - at[1]) < 1.0)) return false;
    spots.push(at); return true;
  }).slice(0, 6).forEach((p, i) => {
    const f = front(p.r ?? 0), back = name(p).startsWith('stall_frame') ? 0.95 : 0.7;
    const at: V2 = [p.p[0] - f[0] * back, p.p[1] - f[1] * back];
    add('merchant', at, i < 3 ? ['day', 'dawn', 'dusk', 'rain'] : BUSY, { type: 'idle', face: faceTo(f), every: 4 + R() * 4, action: pick(['Interact', 'PickUp', 'Use_Item']), offset: R() * 4 });
  });

  // the smith: at the anvil (or the forge), working
  const anvil = props.find((p) => /^(anvil_a|forge_a)$/.test(name(p)) && lowerOnly(p.p));
  if (anvil) {
    const f = front(anvil.r ?? 0), at: V2 = [anvil.p[0] + f[0] * 0.8 + 0.2, anvil.p[1] + f[1] * 0.8];
    add('smith', at, DAY, { type: 'idle', face: faceTo([-f[0], -f[1]]), every: 1.4, action: 'Melee_1H_Attack_Chop', offset: R() }, { gear: { r: 'Adventurers:axe_1handed' } });
  }

  // farmers: in a field or two, stepping between two spots and stooping
  const fields = t.kinds.map((k, i) => (k === 'field' ? i : -1)).filter((i) => i >= 0 && lowerOnly(centre(i)));
  for (let k = 0; k < Math.min(2, fields.length); k++) {
    const c = centre(fields[Math.floor(R() * fields.length)]), a: V2 = [c[0] - 0.7, c[1] + (R() - 0.5)], b: V2 = [c[0] + 0.7, c[1] + (R() - 0.5)];
    if (!clearLeg(a, b) || !open(a, 0.5) || !open(b, 0.5)) continue;
    add('farmer', a, DAY, { type: 'patrol', path: [a, b], speed: 0.8, wait: 3 + R() * 2, waitClip: 'PickUp' } );
  }

  // guards: two inside each town gate, either side of the passage, facing in
  for (const g of props.filter((p) => name(p) === 'gate_townwall_a')) {
    const inward: V2 = g.p[0] < 0 ? [1, 0] : [-1, 0];
    for (const side of [-1, 1]) add('guard', [g.p[0] + inward[0] * 2.0, g.p[1] + side * 1.6], ALL, { type: 'idle', face: faceTo(inward), every: 9 + R() * 6, action: 'Idle_B', offset: R() * 5 },
      { gear: { r: 'Adventurers:sword_1handed', l: 'Adventurers:shield_round' } });
  }

  // children: round the square's centrepiece, running a loop, by day
  const piece = props.find((p) => /^(fountain_|marketcross_a|statue_a|well_base_a|tree_planter)/.test(name(p)) && t.square && Math.hypot(p.p[0] - t.square.c[0], p.p[1] - t.square.c[1]) < 6 && lowerOnly(p.p));
  if (piece) {
    const r0 = /fountain_c/.test(name(piece)) ? 3.6 : 2.4, loop: V2[] = [];
    for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2; const p: V2 = [piece.p[0] + Math.cos(a) * r0, piece.p[1] + Math.sin(a) * r0]; if (open(p, 0.5)) loop.push(p); }
    if (loop.length >= 3 && loop.every((p, k) => clearLeg(p, loop[(k + 1) % loop.length]))) for (let k = 0; k < 2; k++) add('child', loop[k], BUSY, { type: 'patrol', path: [...loop.slice(k), ...loop.slice(0, k)], speed: 2.6, clip: 'Running_A' }, { s: 0.68 });
  }

  // walkers: out and back along a run of open road cells (the street and lanes), pausing now and then
  const roads = t.kinds.map((_, i) => i).filter((i) => isRoad(i) && open(centre(i)) && lowerOnly(centre(i)));
  const roadSet = new Set(roads);
  const walk = (start: number, len: number): V2[] => {
    const path = [start]; let cur = start, prev = -1;
    for (let k = 0; k < len; k++) {
      const x = cur % t.W, y = Math.floor(cur / t.W);
      const nb = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([dx, dy]) => (y + dy) * t.W + x + dx).filter((i, j) => roadSet.has(i) && i !== prev && Math.abs((i % t.W) - x) <= 1 && i >= 0);
      if (!nb.length) break;
      // keep going straight mostly
      const straight = nb.find((i) => i - cur === cur - prev);
      const next = straight !== undefined && R() < 0.75 ? straight : nb[Math.floor(R() * nb.length)];
      prev = cur; cur = next; path.push(cur);
    }
    // waypoints jittered within their cells, kept only while the straight walk to each is clear of
    // anything standing (stalls, carts, troughs...): the route stops short of the first blocked leg
    const pts: V2[] = [];
    for (const i of path) {
      const c = centre(i); let q: V2 = [c[0] + (R() - 0.5) * 0.8, c[1] + (R() - 0.5) * 0.8];
      if (!open(q, 0.7)) q = c;
      if (pts.length && !clearLeg(pts[pts.length - 1], q)) break;
      if (!open(q, 0.7)) break;
      pts.push(q);
    }
    return [...pts, ...pts.slice(1, -1).reverse()];   // out and back
  };
  const plan: [string[], number][] = [[BUSY, 8], [['day', 'dawn', 'dusk'], 4], [LATE, 3], [['night', 'dusk', 'rain'], 2]];
  for (const [when, k] of plan) for (let j = 0; j < k && roads.length; j++) {
    const p = walk(roads[Math.floor(R() * roads.length)], 6 + Math.floor(R() * 6));
    if (p.length < 2) continue;
    add('walker', p[0], when, { type: 'patrol', path: p, speed: 1.1 + R() * 0.4, wait: R() < 0.5 ? 2 + R() * 3 : 0, clip: pick(['Walking_A', 'Walking_B']) } );
  }

  // the lamplighter at dusk: lamp to lamp along the street, stopping at each
  const lamps = props.filter((p) => /^lamppost_[ab]$/.test(name(p)) && lowerOnly(p.p)).map((p) => p.p).sort((a, b) => a[0] - b[0]).slice(0, 6);
  if (lamps.length >= 2) {   // (the route is cut short at the first leg that would cross a stall or cart)
    const stops = lamps.map((l) => [l[0] + 0.6, l[1] + (l[1] < (t.Z + (t.HN + t.HST / 2) * BAY) ? 0.6 : -0.6)] as V2);
    for (let k = 1; k < stops.length; k++) if (!clearLeg(stops[k - 1], stops[k])) { stops.length = k; break; }   // stop at the first blocked leg
    add('walker', stops[0], ['dusk'], { type: 'patrol', path: [...stops, ...stops.slice(1, -1).reverse()], speed: 1.0, wait: 2.0, waitClip: 'Interact' }, { gear: { r: "Adventurers:staff" } });
  }

  // at most SHOWN at any one time: drop the latest walkers for any time preset that has too many
  for (const tp of ALL) {
    let shown = out.filter((a) => !a.when || a.when.includes(tp));
    while (shown.length > SHOWN) {
      const w = [...shown].reverse().find((a) => a.id.startsWith('folk_walker'));
      if (!w) break;
      w.when = w.when!.filter((x) => x !== tp);
      shown = out.filter((a) => !a.when || a.when.includes(tp));
    }
  }
  return out.filter((a) => !a.when || a.when.length);
}
