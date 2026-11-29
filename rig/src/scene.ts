// Scenes for the rig: the types every scene file uses, and a registry that finds a scene by name.
// Scene files export `scenes`: a map of name -> SceneDesc, or name -> () => SceneDesc for scenes that cost
// something to build (the town); a maker runs only when its scene is opened. The rig looks in
// families/*/scenes.ts, gen/scenes.ts and recipes/scenes.ts; an exploration adds its own with registerScenes() before it boots
// the rig (see registerScenes()).
import type { Region, Mat } from './ground';
import type { ActorDesc } from './actors';
import type { Remap } from './assets';
import type { WaterRegion } from '../../gen/water';
import type { Terrain } from './terrain';

// Scene descriptions: assets placed on a ground mesh. Positions are world units
// (x east, z south). r = yaw in degrees (KayKit models face +Z = toward the default camera).
/** kit.json `layer` (CONVENTIONS, Metadata): a placed prop's own `layer` overrides its piece's (a window upstairs is 'upper'). */
export type Layer = 'ground' | 'upper' | 'roof' | 'crown' | 'whole';
export type Prop = { m: string; p: [number, number]; r?: number; y?: number; s?: number | [number, number, number]; remap?: Remap; light?: string; g?: string; when?: 'day' | 'dusk'; pl?: [number, number, number]; layer?: Layer; c?: string };  // g: pieces sharing a group get one outline id (one building); c: a world-kit piece's colourway (kit.json `colourways`), or an ad-hoc `<material or ramp>=<ramp>,...`
export type LightDesc = { id: string; p: [number, number, number]; color: string; intensity: number; distance: number; shadow?: boolean; flicker?: number };
export type TimeDesc = { tint?: [number, number, number]; sun: { dir: [number, number, number]; color: string; intensity: number }; sky: string; ground: string; hemi: number; bg: string; lights: boolean };
export type SceneDesc = {
  name: string; size: [number, number]; base: Mat; regions: Region[];
  props: Prop[]; lights: LightDesc[]; actors: ActorDesc[];
  focus: [number, number]; time: 'day' | 'dusk'; times: Record<'day' | 'dusk', TimeDesc>;
  extras?: ('campfire')[];
  camera?: { yaw: number; elevation: number; ppu: number };
  generated?: 'corner' | 'empty';
  noGround?: boolean;   // skip the procedural ground (scenes built on kit ground tiles)
  dress?: (index: any) => Prop[];   // extra props chosen from the kit index at build time
  groundY?: number;     // or drop it, e.g. -0.08, just below kit tiles' y = 0 tops
  water?: WaterRegion[];
  levels?: { rect: [number, number, number, number]; y: number; holes?: [number, number][][] }[];
  terrain?: Terrain;    // the ground as levels on the cell grid (terrain.ts): its lawns, the rig's masonry drops, the height haze
  season?: string;      // 'winter' snows every up-facing face (materials.ts)
  trodden?: { rects: [number, number, number, number][]; circles: [number, number, number][] };   // where snow is worn away   // raised lawn planes (two-level towns)   // water surfaces, drawn by water.ts
};

export type SceneMaker = SceneDesc | (() => SceneDesc | Promise<SceneDesc>);
type SceneMap = Record<string, SceneMaker>;

const extra: SceneMap[] = [];
/** An exploration's own scenes; they win over the kit's on a name clash. Call before importing rig/src/main. */
export function registerScenes(map: SceneMap) { extra.unshift(map); }

// families first, then the generator and the recipes; each file is imported only when the registry is first asked
const files = import.meta.glob<{ scenes?: SceneMap }>(['../../families/*/scenes.ts', '../../gen/scenes.ts', '../../recipes/scenes.ts']);
let maps: Promise<SceneMap[]> | null = null;
const allMaps = () => (maps ??= Promise.all(Object.values(files).map((load) => load().then((m) => m.scenes ?? {}))));

export async function sceneNames(): Promise<string[]> {
  return [...new Set([...extra.flatMap((m) => Object.keys(m)), ...(await allMaps()).flatMap((m) => Object.keys(m))])];
}
export async function loadScene(name: string): Promise<SceneDesc> {
  const make = extra.find((m) => name in m)?.[name] ?? (await allMaps()).find((m) => name in m)?.[name];
  if (!make) throw new Error(`unknown scene ${name}: ${(await sceneNames()).join(', ')}`);
  return typeof make === 'function' ? await make() : make;
}
