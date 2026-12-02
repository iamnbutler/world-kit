// Scenes for the landmarks family. Helpers: ../kitscene, ../houses (never ../scenes),
// and the recipes in ../gen/landmarks.
import type { SceneDesc } from '../houses/scenes';
import { DAY, DUSK, sheet } from '../../rig/src/kitscene';
import { windmill, watermill, chapel, barn, stable, marketHall, church, coachingInn, manor } from '../../gen/landmarks';
import { rng } from '../../gen/types';

const wm = watermill([12, 2], 0, rng(4));
const mill: SceneDesc = {
  ...sheet('landmarks', [[]], {}), size: [48, 34], focus: [6, -1], time: 'day', times: { day: DAY, dusk: DUSK },
  regions: [{ mat: 'dirt', rect: [-3, 2.6, 3, 6.5], jitter: 0.4 }],
  water: wm.water,
  props: [...windmill([0, 0], 180, rng(2)), ...wm.props],
};
mill.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [2.6, 4.6], face: 15, do: { type: 'idle' as const } }];

// The buildings: chapel, barn, stable and market hall, composed from house pieces.
const town: SceneDesc = {
  ...sheet('landmark_buildings', [[]], {}), size: [80, 44], focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [],
  props: [...chapel([-24, -2], 0, rng(5)), ...barn([-6, -2], 0, rng(6)), ...stable([10, -2], 0, rng(7)), ...marketHall([26, -2], 0, rng(8))],
};
town.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-24, 10.4], face: 15, do: { type: 'idle' as const } }];

// The skyline: the parish church, the coaching inn and the manor.
const skyline: SceneDesc = {
  ...sheet('skyline', [[]], {}), size: [84, 52], focus: [0, 0], time: 'day', times: { day: DAY, dusk: DUSK }, regions: [],
  props: [...church([-24, -4], 0, rng(9), 'spire'), ...coachingInn([0, 2], 0, rng(10)), ...manor([24, -6], 0, rng(11))],
};
skyline.actors = [{ id: 'hero', model: 'own:figure_vanguard_medium', at: [-22, 8], face: 15, do: { type: 'idle' as const } }];

export const scenes: Record<string, SceneDesc> = { landmarks: mill, landmark_buildings: town, skyline };
