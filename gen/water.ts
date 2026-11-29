// Water for the town generator. town.ts calls waterPieces() once,
// after houses, ground and fields, and before the town wall. Return the pieces (banks, bridges,
// docks, stepping stones) and the water regions; the viewer draws regions with viewer/src/water.ts
// (also B's), surface at y -0.30, bed -0.60.
//
// Now: nothing. A stream, a pond or a river along the town's south edge are B's to add. The
// layout is the cell grid: kinds per cell ('street', 'path', 'square', 'trans', 'field',
// 'grass'), houses' cells in t.houses[].cells; claim only 'grass' cells nobody else uses.
import type { Prop } from '../families/houses/scenes';
import type { V2 } from './types';
import { edgeFor } from './edges';

/** y: the surface height, default -0.30 (ground water). Raised surfaces (fountain basins, troughs:
 *  props) give their own y and cut no hole in the ground. flow: [x, z] the current's direction times its
 *  speed in units a second (a stream about 0.5, a river 0.3); none for still water (ponds, the sea). inland: a stream's
 *  or a pond's water, which sits just under the lawn (pieces put it at -0.16) and is drawn clear teal on the
 *  `shallows` ramp, lighter in open water; depth (0..1, default 0.6): how deep it
 *  looks, a ford 0.1, a stream 0.25, a pond 0.7, a plunge pool 1; it fades across joins. */
export type WaterRegion = ({ poly: V2[] } | { rect: [number, number, number, number] }) & { y?: number; flow?: V2; inland?: boolean; depth?: number };
/** A river, a stream, a pond or a moat: inland water at -0.16, drawn by distance to its shore (CONVENTIONS
 *  "Inland water"). The sea and harbours keep the default -0.30. */
export const INLAND_Y = -0.16;
export const inland = <R extends WaterRegion>(r: R, depth = 0.6, flow?: V2): R => ({ ...r, y: INLAND_Y, inland: true, depth, ...(flow ? { flow } : {}) });
// river: with ?river=1, two columns of cells (kinds 'river') crossing the whole town and the
// street, kept clear for a river; x is the band's centre line. The street's cells there stay
// 'street': the bridge goes on them.
export type WaterLayout = { W: number; H: number; X: number; Z: number; kinds: string[]; seed: number; houseCells: Set<number>; river?: { cols: number[]; x: number; quay?: 'west' | 'east' } | null };

const deg = (r: number) => (r * 180) / Math.PI;

/** The river (with ?river=1): one water region down the band, carried 7.5 past the town at both
 *  ends so it doesn't stop at the edge; earth banks along both sides (variants mixed by a slow
 *  walk, so reeds come in stretches); where the band crosses the street, the road bridge: a side
 *  module on the street's outer rows (parapet and cutwaters outward) and mid modules between. */
export function waterPieces(L: WaterLayout, R: () => number): { props: Prop[]; regions: WaterRegion[] } {
  const props: Prop[] = [], regions: WaterRegion[] = [];
  if (!L.river) return { props, regions };
  const { W, H, X, Z, kinds } = L, B = 2.5, EXT = 7.5;
  const x0 = L.river.x - B, x1 = L.river.x + B;
  const put = (m: string, p: V2, r = 0) => props.push({ m: `own:${m}`, p, r, g: 'river' });
  regions.push(inland({ rect: [x0, Z - EXT, x1, Z + H * B + EXT] }, 0.7, [0, 0.3]));
  // which rows are the street (the bridge) and which are river
  const col = L.river.cols[0];
  const isBridge = (y: number) => y >= 0 && y < H && kinds[y * W + col] === 'street';
  // the riverside quarter: one bank, inside the town, is a quay (quay walls, water steps now and
  // then); the other stays an earth bank. Outside the town both are earth banks.
  const quayWest = L.river.quay ? L.river.quay === 'west' : R() < 0.5;   // town.ts keeps a 'quay' column on that side
  const qx = quayWest ? x0 : x1, qr = quayWest ? 90 : -90, toWater = quayWest ? 1 : -1;
  const landCol = quayWest ? L.river.cols[0] - 1 : L.river.cols[L.river.cols.length - 1] + 1;
  let walk = Math.floor(R() * 5), qn = 0;
  for (let z = Z - EXT + 1.25; z < Z + H * B + EXT; z += B) {
    const y = Math.floor((z - Z) / B);
    if (isBridge(y)) continue;
    walk = (walk + (R() < 0.35 ? 1 : 0)) % 5;
    const v = (k: number) => `edge_bank_${'aabcb'[(walk + k) % 5]}`;
    const inTown = y >= 0 && y < H;
    if (inTown) {
      put(qn % 5 === 2 ? 'step_quay_a' : qn % 2 ? 'edge_quay_b' : 'edge_quay_a', [qx, z], qr);
      // mooring: a post in the water on every other quay span, a boat beside it
      if (qn % 2 === 0) {
        put('dock_post_a', [qx + toWater * 0.45, z - 0.9], 0);
        // every third mooring a decked fishing boat (boat_fishing_a, 5.7 long, its side 0.2 off the quay); the draws stay
        if (R() < 0.7) { const m = R() < 0.65 ? 'dock_boat_row_a' : 'dock_punt_a', dz = (R() - 0.5) * 0.4, tr = 90 + (R() - 0.5) * 8;
          if (qn % 6 === 0) put('boat_fishing_a', [qx + toWater * 1.35, z + 1.25], 90 + (tr - 90) * 0.3); else put(m, [qx + toWater * 1.15, z + dz], tr); }
      }
      // the quay street: pave the free grass cell behind the quay
      const li = y * W + landCol;
      if (landCol >= 0 && landCol < W && (kinds[li] === 'quay' || (kinds[li] === 'grass' && !L.houseCells.has(li)))) {
        put(`cobble_tile_${'aabac'[(y * 3 + L.seed) % 5]}`, [qx - toWater * 1.25, z], 0);
        // life on the quay (the fishing props), one thing per cell, by turns
        const along = 90, craneR = -90 * toWater;          // the crane's jib (local -Z) out over the water
        const k = (qn + L.seed) % 4;
        if (k === 0) put('net_rack_a', [qx - toWater * 1.2, z], along);
        else if (k === 1) put('crane_quay_a', [qx - toWater * 0.75, z], craneR);
        else if (k === 2) { put('net_heap_a', [qx - toWater * 1.0, z - 0.5], R() * 360); put('rope_coil_a', [qx - toWater * 1.5, z + 0.6], 0); }
        else put('creels_a', [qx - toWater * 1.1, z], R() * 360);
        // the quay street's edges onto lawn (north, south and inland sides): ragged cobbles into grass
        for (const [dx, dz] of [[0, -1], [0, 1], [-toWater, 0]] as V2[]) {
          const ni = (y + dz) * W + landCol + dx;
          if (y + dz < 0 || y + dz >= H || kinds[ni] !== 'grass' || L.houseCells.has(ni)) continue;
          R();   // the old a/b draw, kept so what follows is unchanged
          const pe: V2 = [qx - toWater * 1.25 + dx * 1.25, z + dz * 1.25], rr = deg(Math.atan2(-dx, -dz)), e = edgeFor('cobble', pe, rr);
          props.push({ m: `own:${e.m}`, p: pe, r: rr, g: 'river', ...(e.s ? { s: e.s } : {}) });
        }
      }
      qn++;
    } else put(quayWest ? v(0) : v(2), [qx, z], qr);
    put(quayWest ? v(2) : v(0), [quayWest ? x1 : x0, z], quayWest ? -90 : 90);   // the far bank stays earth
  }
  // the fish-market edge: by the bridge on the quay side, a fish stall facing the water, barrels
  // and crates on the quay
  const bridgeRows = [...Array(H).keys()].filter(isBridge);
  if (bridgeRows.length) {
    const yb = bridgeRows[0] - 1, z = Z + (yb + 0.5) * B;
    if (yb >= 0 && !isBridge(yb)) {
      const sx = qx - toWater * 1.4;
      put('stall_trestle_a', [sx, z + 0.2], qr + 180); put('stall_goods_fish_a', [sx, z + 0.2], qr + 180);
      put('barrel_a', [sx - toWater * 0.2, z - 0.9], 0); put('crate_a', [sx + toWater * 0.3, z + 1.1], 25); put('barrel_open_a', [sx - toWater * 0.6, z + 1.0], 0);
    }
  }
  // the bridge, one module per street row
  const rows = [...Array(H).keys()].filter(isBridge);
  for (const y of rows) {
    const z = Z + (y + 0.5) * B;
    const first = y === rows[0], last = y === rows[rows.length - 1];
    if (first) put('bridge_road_side_a', [L.river.x, z], 0);          // parapet to the north (-Z)
    else if (last) put('bridge_road_side_a', [L.river.x, z], 180);    // and to the south
    else put('bridge_road_mid_a', [L.river.x, z], 0);
  }
  void deg;
  return { props, regions };
}
