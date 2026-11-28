// The generator's scenes: ?scene=corner is the generated town (gen/town.ts), nothing placed by hand. A maker,
// so the town is generated only when this scene is opened. URL: seed, density, w, room, river, moat, levels,
// season, bscale (scales the whole town about the street centre; characters stay full size).
import type { SceneDesc } from '../rig/src/scene';
import { composeTown, gapList, DISTRICTS } from './town';
import { townScene } from './townscene';

function corner(): SceneDesc {
  const q = new URLSearchParams(typeof location !== 'undefined' ? location.search : '');
  const num = (k: string) => (q.get(k) ? Number(q.get(k)) : undefined);
  const T = composeTown(num('seed') ?? 7, { density: num('density'), w: num('w'), room: num('room'), river: q.has('river'), moat: q.get('moat') === '1', layout: q.get('layout') === '1', street: num('street'), square: q.get('square') ? (q.get('square')!.split('x').map(Number) as [number, number]) : undefined,
    season: (q.get('season') ?? undefined) as any, levels: q.has('levels') ? q.get('levels') !== '0' : undefined, districts: q.get('districts')?.split(',').filter((d) => d in DISTRICTS) });
  if (typeof window !== 'undefined') (window as any).__town = { focus: T.focus, districts: T.districts, gaps: gapList(T), houses: T.houses.map((h) => ({ g: h.g, district: h.district, style: h.style, colour: h.colour, trade: h.trade, storeys: h.storeys, gable: h.gable, setback: h.setback, ext: h.ext, theme: h.theme })) };
  return townScene(T, 'corner', { scale: num('bscale') ?? 1 });
}
export const scenes = { corner };
