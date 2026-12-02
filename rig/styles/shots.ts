// The shots every style is captured at: a scene, a camera and a time. ppu is the pixel pass's art pixels per unit
// (the game's 34 at its own zoom); the full-resolution styles use twice that on a canvas twice the size, so every
// column frames exactly the same view.
export const OUT_W = 1600, OUT_H = 1000;
export type Shot = { scene: string; view: string; yaw: number; elevation: number; ppu: number; focus?: [number, number]; focusY?: number; time?: string };
export const SHOTS: Shot[] = [
  { scene: 'recipe:village-green', view: 'game', yaw: 0, elevation: 32, ppu: 34, focus: [-7, -1] },
  { scene: 'recipe:village-green', view: 'close', yaw: 60, elevation: 28, ppu: 68, focus: [-17.5, 1.5] },
  { scene: 'recipe:castle', view: 'game', yaw: 0, elevation: 32, ppu: 34, focus: [-2, 0] },
  { scene: 'recipe:castle', view: 'close', yaw: 30, elevation: 28, ppu: 68, focus: [-6, 2], focusY: 1 },
  { scene: 'recipe:river-gorge', view: 'game', yaw: 0, elevation: 32, ppu: 34, focus: [1, -2] },
  { scene: 'recipe:river-gorge', view: 'close', yaw: -35, elevation: 28, ppu: 68, focus: [4, -3], focusY: 0.5 },
];
