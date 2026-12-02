// Scenes for the figures family (?scene=<name>): the heroes in a row at the game camera, the same at the game's farthest
// zoom, and one hero playing each clip of its motion library.
import type { SceneDesc } from '../houses/scenes';
import type { ActorDesc } from '../../rig/src/actors';
import { DAY, DUSK, ground } from '../../rig/src/kitscene';

const LOOKS = ['vanguard', 'lancer', 'warden', 'invoker', 'arcanist', 'mystic', 'lumen', 'bard', 'ebbkeeper', 'wraith'];
const TIERS = ['light', 'medium', 'heavy'];

const base = (name: string, actors: ActorDesc[], camera?: SceneDesc['camera']): SceneDesc => ({
  name, size: [40, 32], base: 'grass', focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [], lights: [],
  // a stool under whoever sits (the sit clip expects a seat 0.45 high, 0.25 behind the figure's origin)
  props: actors.filter((a) => a.do.type === 'idle' && (a.do as any).action === 'sit').map((a) => ground('stool_a', a.at[0] - 0.25 * Math.sin(((a.face ?? 0) * Math.PI) / 180), a.at[1] - 0.25 * Math.cos(((a.face ?? 0) * Math.PI) / 180), 0)),
  actors, ...(camera ? { camera } : {}),
});

// every look, a row per tier (light at the back), idling
const lineup = (dx: number) => TIERS.flatMap((t, j) => LOOKS.map((lk, i): ActorDesc => ({
  id: `${lk}_${t}`, model: `own:figure_${lk}_${t}`, at: [(i - (LOOKS.length - 1) / 2) * dx, (j - 1) * 2.6], face: 0,
  do: { type: 'idle', clip: 'idle', offset: i * 0.37 },
})));

// the Vanguard playing its clips, one actor each, in reading order
const MOVES = ['idle', 'walk', 'run', 'attack', 'cast', 'channel', 'release', 'block', 'hurt', 'stagger', 'stun', 'knockdown', 'dead',
  'fidget', 'sit', 'work', 'talk', 'startle', 'ponder', 'nod', 'hire', 'turn_l'];
const moves = (look: string) => MOVES.map((c, i): ActorDesc => ({
  id: `${look}_${c}`, model: `own:figure_${look}_medium`, at: [((i % 8) - 3.5) * 2.2, (Math.floor(i / 8) - 1) * 3.6], face: 20,
  do: { type: 'idle', clip: 'idle', action: c, every: 2.4, offset: i * 0.1 },
}));

export const scenes: Record<string, SceneDesc> = {
  figures: base('figures', lineup(1.7)),
  // the game zoomed all the way out: a hero about 17 px tall
  figures_far: base('figures_far', lineup(1.7), { yaw: 0, elevation: 32, ppu: 7 }),
  figures_moves: base('figures_moves', moves('vanguard')),
  ...Object.fromEntries(LOOKS.map((lk) => [`figures_moves_${lk}`, base(`figures_moves_${lk}`, moves(lk))])),
};
