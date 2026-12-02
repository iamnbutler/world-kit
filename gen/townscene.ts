// A scene from any generated settlement (the walled town in gen/town.ts, B's villages in
// gen/village.ts): it renders and dresses a Town-shaped object the same way, so every family's
// dressing (decorate, furniture, greenery, wear, folk, seasons, basin water) runs on it unchanged.
// Family scene files may import it (it imports scenes only for types).
import type { Prop, SceneDesc, TimeDesc } from '../families/houses/scenes';
import { DAY, DUSK, NIGHT, DAWN, WINTER_DAY, RAIN } from '../rig/src/kitscene';
import { dressTown, colourize, type Town } from './town';
import { basinWater } from './furniture';
import * as FURN from './furniture';
import { townsfolk } from './folk';
import { walkGrid } from './walk';

const Q = typeof location !== 'undefined' ? new URLSearchParams(location.search) : null;

/** The scene for a settlement T. scale: the building-scale test (?bscale=), about the origin. */
export function townScene(T: Town, name: string, o: { scale?: number } = {}): SceneDesc {
  const BS = o.scale ?? 1;
  const scaleProp = (p: Prop): Prop => BS === 1 ? p : ({ ...p, p: [p.p[0] * BS, p.p[1] * BS], y: (p.y ?? 0) * BS, s: typeof p.s === 'number' ? p.s * BS : Array.isArray(p.s) ? p.s.map((v) => v * BS) as [number, number, number] : BS,
    pl: p.pl ? [p.pl[0] * BS, p.pl[1] * BS, p.pl[2] * BS] : undefined });
  const scene: SceneDesc = {
    name, size: T.size, base: 'grass', focus: T.focus, time: 'day', season: T.season, trodden: T.trodden,
    times: { day: T.season === 'winter' ? WINTER_DAY : DAY, dusk: DUSK, night: NIGHT, dawn: DAWN, rain: RAIN } as unknown as Record<'day' | 'dusk', TimeDesc>,
    groundY: -0.08, regions: T.regions, water: T.water, levels: T.levels, props: [], lights: [],
    // dressing runs at build time with the kit index: the town's own props and its dressing, seasoned;
    // basin water joins the water; townsfolk join the party
    dress: (meta) => {
      const d = [...T.props, ...dressTown(T, meta)];
      const sz = (FURN as any).seasonalize;
      // colourways (kit.json): carts, stalls, fences, animals and leaves vary by town and spot; ?nocolourways for none
      const ds: Prop[] = Q?.has('nocolourways') ? (sz ? sz(d, meta, T.season) : d) : colourize(sz ? sz(d, meta, T.season) : d, meta, T.seed, T.season);
      scene.water = [...T.water, ...T.extraWater, ...(basinWater(ds) as any)];
      scene.actors = [...scene.actors.filter((a) => !a.folk), ...(Q?.has('nofolk') ? [] : townsfolk(T, ds))];
      if (Q?.has('walk')) (globalThis as any).__walkGrid = walkGrid(T, ds, meta);   // C's walkable demo
      return ds.map(scaleProp);
    },
    actors: [
      { id: 'hero', model: 'own:figure_vanguard_medium', at: [T.focus[0] - 0.5, T.focus[1] + 0.3], face: 15, do: { type: 'idle' as const } },
      { id: 'ranger', model: 'own:figure_warden_medium', at: [T.focus[0] + 0.6, T.focus[1] - 0.4], face: 200, do: { type: 'idle' as const } },
    ],
  };
  return scene;
}
