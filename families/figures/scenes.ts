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

// the townsfolk: rig48's named ones, and the folk drawn from them (folk.py)
const TOWNSFOLK = ['baker', 'carter', 'courier', 'crier', 'dockworker', 'elder', 'farmgirl', 'farmwife', 'granny', 'guard', 'hermit', 'kid',
  'merchant', 'mother', 'mudlark', 'nurse', 'pedlar', 'pilgrim', 'potboy', 'priest', 'ropemaker', 'sailor', 'traveler', 'veteran', 'villager'];
const FOLK = Array.from({ length: 64 }, (_, i) => `folk_${String(i + 1).padStart(2, '0')}`);
const PER = 9;
const town = (ids: string[], dx = 1.6, dz = 2.4) => ids.map((lk, i): ActorDesc => ({
  id: lk, model: `own:figure_${lk}`, at: [((i % PER) - (PER - 1) / 2) * dx, (Math.floor(i / PER) - (Math.ceil(ids.length / PER) - 1) / 2) * dz], face: 0,
  do: { type: 'idle', clip: 'idle', offset: i * 0.37 },
}));
// a town's worth: every named townsperson and every folk figure (and a few again), milling about a square: some walk a
// loop, some chat in pairs, some work, the rest idle
const crowd = (): ActorDesc[] => {
  const ids = [...TOWNSFOLK, ...FOLK, ...FOLK.slice(0, 11)];
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  return ids.map((lk, i): ActorDesc => {
    const x = ((i % 10) - 4.5) * 2.1 + (rnd() - 0.5) * 0.9, z = (Math.floor(i / 10) - 4.5) * 1.9 + (rnd() - 0.5) * 0.8, r = rnd();
    const id = `${lk}_${i}`, model = `own:figure_${lk}`, face = Math.round(rnd() * 8) * 45;
    if (r < 0.22) return { id, model, at: [x, z], do: { type: 'patrol', path: [[x, z], [x + 1.6, z + 0.6], [x + 0.4, z + 1.2]], speed: 0.9, clip: 'walk', wait: 1.5, waitClip: 'idle' } };
    if (r < 0.45) return { id, model, at: [x, z], face, do: { type: 'idle', clip: 'idle', action: rnd() < 0.5 ? 'talk' : 'gesture', every: 2.6, offset: i * 0.3 } };
    if (r < 0.55) return { id, model, at: [x, z], face, do: { type: 'idle', clip: ['sweep', 'hammer', 'sell', 'carry_idle', 'work'][i % 5] } };
    return { id, model, at: [x, z], face, do: { type: 'idle', clip: 'idle', action: ['nod', 'ponder', 'wave'][i % 3], every: 5, offset: i * 0.53 } };
  });
};
// the town clips, a townsperson each: work loops with their tools, carrying, selling, waving, chatting
const TOWN_MOVES: [string, string][] = [['baker', 'sweep'], ['dockworker', 'hammer'], ['carter', 'carry'], ['potboy', 'carry_idle'],
  ['merchant', 'sell'], ['kid', 'wave'], ['farmwife', 'sweep'], ['ropemaker', 'hammer'], ['nurse', 'sell'], ['sailor', 'wave'],
  ['villager', 'talk'], ['granny', 'gesture'], ['mother', 'work'], ['elder', 'sit'], ['courier', 'ponder'], ['mudlark', 'nod']];
const townMoves = (): ActorDesc[] => TOWN_MOVES.map(([lk, c], i): ActorDesc => ({
  id: `${lk}_${c}`, model: `own:figure_${lk}`, at: [((i % 8) - 3.5) * 2.2, (Math.floor(i / 8) - 0.5) * 3.6], face: 20,
  do: c === 'carry' ? { type: 'patrol', path: [[((i % 8) - 3.5) * 2.2 - 0.8, -1.8], [((i % 8) - 3.5) * 2.2 + 0.8, -1.8]], speed: 0.65, clip: 'carry' }
    : ['sweep', 'hammer', 'carry_idle', 'sell', 'talk', 'work', 'sit'].includes(c) ? { type: 'idle', clip: c, face: 20 }
    : { type: 'idle', clip: 'idle', action: c, every: 2.4, offset: i * 0.1 },
}));

export const scenes: Record<string, SceneDesc> = {
  townsfolk: base('townsfolk', town(TOWNSFOLK)),
  townsfolk_far: base('townsfolk_far', town(TOWNSFOLK), { yaw: 0, elevation: 32, ppu: 7 }),
  townsfolk_folk: base('townsfolk_folk', town(FOLK.slice(0, 36), 1.6, 2.4)),
  townsfolk_crowd: base('townsfolk_crowd', crowd()),
  townsfolk_crowd_far: base('townsfolk_crowd_far', crowd(), { yaw: 0, elevation: 32, ppu: 7 }),
  townsfolk_moves: base('townsfolk_moves', townMoves()),
  figures: base('figures', lineup(1.7)),
  // the game zoomed all the way out: a hero about 17 px tall
  figures_far: base('figures_far', lineup(1.7), { yaw: 0, elevation: 32, ppu: 7 }),
  figures_moves: base('figures_moves', moves('vanguard')),
  ...Object.fromEntries(LOOKS.map((lk) => [`figures_moves_${lk}`, base(`figures_moves_${lk}`, moves(lk))])),
};
