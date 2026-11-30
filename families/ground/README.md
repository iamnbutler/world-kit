# ground: notes for placing them

Surfaces, kerbs, edges, a terrace edge, steps and doorstep aprons. Every piece's numbers are in `export/kit.json` (`slot`, `size`, `surface`, `walkable`, `open`, plus `legs`/`outward` on corners, `rise` on terrace edges, `risers`/`riser`/`going` on steps, `fits` on aprons).

The `ground-street` scene in `families/ground/scenes.ts` places everything, worked by hand. The scenes set `groundY: -0.08`, so the procedural ground shows only as the lawn round the tiles.

## Tiles

| Pieces | Surface |
|---|---|
| `cobble_tile_a/b/c` | `cobble` |
| `path_tile_a/b/c` | `path` |
| `ground_flag_tile_a` | `flag` |
| `path_track_a/b` | `path`: a farm track with wheel ruts along X. Lay tiles in a row along X |
| `ground_cobble_path_a/b` | transition: cobble on its −Z half, path on its +Z half; the boundary is at local z = −0.10 |

- **Size:** 2.5 × 2.5, top face at y = 0, 0.06 thick.
- **Origin:** the centre of the top face. Place tiles on the 2.5 grid.
- **Don't rotate tiles.** Their drawings are 80 texels, one per tile, and repeat seamlessly only edge to edge at rotation 0. The transition tile is the exception: turn it so its cobble half faces the road.
- **Variants** `_b` and `_c` have the same border as `_a`, so any variant meets any other. Mix them in, with `_a` the most common.
- **Edges onto grass:** where tiles stop at grass, drop the procedural ground (`groundY: -0.08`). The tile's 6 cm edge then reads as a lip, and an edge piece breaks it up.

**Puddle:** `path_puddle_a` is a decal, 1.3 across, that lies 4–7 mm over a path, track or yard tile. Turn it freely.

## Edges

Edges run along X, 2.5 long (some have a 1.25 short version).

- **Origin:** the middle of the tile edge they sit on, at ground. The surface they border is on their **+Z** side; −Z is "outside".
- **Placing them:** put the piece on the edge line and turn it so +Z points into the surface (into the road for a kerb, onto the terrace for a retaining edge).

| Piece | Use |
|---|---|
| `kerb_a/b`, `kerb_short_a` | Dressed kerb stones straddling the edge, tops 4.5–6 cm |
| `kerb_corner_a` | One square corner stone, for either turn |
| `edge_cobble_grass_a/b/c/d` | Setts meeting the lawn on a wandering line: each follows its own profile up to 0.3 either side of the tile line, back to it at both ends. Setts run out onto the lawn in places (with a stray sett or two), turf laps over the tile in others. Mirror with scale x −1 |
| `edge_cobble_grass_earth_a` | The same with a strip of bare earth 0.3–0.6 wide between setts and grass, thinning out at both ends |
| `edge_path_grass_a/b/c/d` | A path's edge on the same four wandering profiles |
| `edge_path_grass_corner_out_a`, `edge_path_grass_corner_in_a`, `edge_cobble_grass_corner_out_a`, `edge_cobble_grass_corner_in_a` | Corners for the grass edges. **Outer:** only one of the four cells round the point is road. **Inner:** only one is lawn, for example where two lanes meet. The turns differ, so each has its own piece |
| `edge_cobble_path_a/b`, `edge_cobble_path_short_a` | Seam where a lane meets a square side-on without the transition tile: flush setts along the edge, strays onto the path. Cobbles on −Z, path on +Z |
| `edge_verge_a/b/c`, `edge_verge_short_a`, `edge_verge_corner_a` | Turf over any paving edge: lobes reach up to 0.7 onto the paving, and the strip slopes under the lawn shader about 0.3 out. Use it where paving meets lawn, to break the straight line |
| `edge_retain_a`, `edge_retain_short_a` | The rubble face of a terrace 0.45 up (three risers), coping 2 cm over the terrace tiles |
| `edge_retain_corner_a` | Its corner block, for either turn |

**Corners:** the origin is the corner of the two edge lines, with outward faces +X and −Z, as in `families/lines/README.md`.
- One piece serves both turns. Its metadata has `turns: ['out', 'in']` and `legs` for each.
- `out`: the surface is inside the turn; the legs leave along −X and +Z.
- `in`: the outside is inside the turn (for example where a side street opens off a road); the legs leave along +X and −Z.
- Until 0.6.0 these were separate `_corner_out_a` / `_corner_in_a` copies.

**Terraces:** place the terrace's tiles at y = 0.45. Put `edge_retain_a` along every edge that drops to the ground.

**Picking corners from a cell map:** at each grid point, look at the four cells round it.
- **One road cell:** place the outer corner. Turn it so the surface quadrant (local −X, +Z) points at that cell. For the road cell's quadrant (x, z) relative to the point, the turn is (−1,+1) 0°, (+1,+1) 90°, (+1,−1) 180°, (−1,−1) −90°.
- **One lawn cell:** place the inner corner. Turn it so the lawn quadrant (local +X, −Z) points at that cell. For the lawn cell's quadrant, the turn is (+1,−1) 0°, (−1,−1) 90°, (−1,+1) 180°, (+1,+1) −90°.

`lanes()` in `families/ground/scenes.ts` does exactly this; see the `lanes` scene.

**Gatehouse floor:** `ground_passage_cobble_a` and `ground_passage_path_a` take `gate_townwall_a`'s origin and turn. They're 6 mm proud, so lane tiles can run under them.

## Lane tiles

Lane tiles run along their local X; lay them turned along the lane, and give ends and junctions a plain tile of the same surface.
- **Cart ruts:** `path_track_a/b`.
- **Earth with a run of setts and a drain line:** `path_lane_setts_a/b` (b has a grate).
- **Flags with dressed edges:** `path_lane_flags_a`.

The `lane-districts` scene shows them side by side.

## Wear

Decals lie a few mm over any tile, built from overlapping lobes with tops a millimetre apart so they never z-fight. Turn them freely.
- `ground_wear_dirt_a/b`: worn earth at doors and gateways.
- `ground_wear_smooth_a`: one 2.5 length of a wheel rut or door path along X: whole setts of the cobble drawing a step lighter (setts step 3, joints step 2), most near the axis. Ends join; lay it on a cell centre with no turn so its setts sit over the tile's. Only in tracks of four or more.
- `ground_joint_grass_a/b`: grass in the joints, a row along X at a wall's foot.
- `ground_mud_a`, `ground_straw_a`.
- `path_puddle_a/b/c`.

Keep wear in big soft masses with most cells left plain: worn earth beyond doors and at gateways, wheel ruts in tracks of four or more lengths, the odd puddle, joint grass where paving meets a wall with no door near.

`ground_gutter_a` and `ground_drain_a` are in the kit. A gutter down a street's centre line reads as a road marking head-on, so if a street has one, run it along a kerb.

## Terrain

- **Rises:** `ground_rise_top_a` (turf top at 0.60) and `ground_slope_a/b`/`_short_a`. Use the edge frame: the rise on +Z, the slope running 1.25 down onto the lower side. `ground_slope_corner_out_a` is a stepped cone; `_corner_in_a` dresses the valley.
- **Low cliffs:** `edge_cliff_a/b`/`_short_a` (1.20, rock in an earth face, a turf lip), with `ground_rise_top_h12_a` on top and `edge_cliff_corner_out_a`/`_in_a`.
- **Features:** `ground_outcrop_a/b/c` and `ground_waystone_a`.
- **`path_holloway_a/b`:** a lane sunk between banks 0.9 high, along X.
- **`path_ford_a`:** a road along X dipping through a stream 2.5 wide; give the stream its water region.

## Squares

Square paving: a centre piece, a border band and banded setts. The `squares` scene lays it on a 4 × 4 and a 6 × 6 square.
- **`ground_square_centre_large_a`:** 10 × 10 (4 × 4 cells), origin at its centre (a grid point). A flagged disc of radius 3.0 in a dressed ring, then radial setts to a dressed border. It fits a fountain up to about 5.6 across. For squares at least 4 × 4 cells.
- **`ground_square_centre_a`:** 5 × 5 (2 × 2 cells), with a disc of radius 2.0. For smaller squares.
- **Centre point:** both have a `square_centre` decoration point at the origin. That's where a fountain or well goes.
- **`ground_square_border_a` and `ground_square_border_corner_a`:** a band of flagstones 0.6 wide just inside the square's edge, with corners by the one-in-four rule. Run it round every square.
- **`ground_square_setts_a/b`:** banded setts for the other cells. Turn each tile so its bands run parallel to the nearest side of the square. b has a drain grate.

### Patterned paving for a city square

A square is the biggest flat area in a town, so its paving keeps to the quiet budget: patterns are told by their joints, wear by joints filling in (flatter, not brighter). Brick is old brick weathered brown on the dirt ramp; `red` and `grey` are colourways. All tiles are 2.5 cells, top at y 0, and meet `ground_square_*` and the street tiles at any cell edge. `recipe:grand-square`, `recipe:fountain-court` and `recipe:terraced-square` lay them out.

| Pieces | What |
|---|---|
| `ground_square_paving_b`, `ground_square_herring_worn_a` | herringbone brick, and worn smooth in the middle of the tile |
| `ground_square_basket_a`, `_basket_worn_a` | basketweave brick (cells 0.31) |
| `ground_square_fan_a`, `_fan_worn_a` | fan setts: segmental arcs, one fan 2.5 across per tile width. Turn the square's fan tiles alike |
| `ground_square_setts_worn_a` | the banded setts worn in the middle |
| `ground_square_floor_hall_a/b` | big flags in courses for a market hall's or an arcade's floor |
| `ground_square_pitch_a` | banded setts with a drain channel along the glTF −Z edge, under a stall row (the channel on the customers' side) |
| `ground_square_compass_a` | a 5.0 centre (a grid point) with an eight-point compass rose on radial setts, `square_centre` point at its middle |

Put the worn tiles where feet go: before doors, round a fountain, at a square's mouth, under a stall row's front. Leave corners and the foot of blank walls to moss.

- **Banded border:** `ground_square_band_a/b` (a pale kerb, a soldier course of brick, a row of flags, 0.80 wide, on +Z of the edge line, 9 mm proud) with `ground_square_band_corner_a` (either turn) round a square's open sides. b has moss along its kerb.
- **Drain line:** `ground_square_drain_l`, `_mid_a`, `_mid_b` (a grate) and `_r` (a catch pit), slices of 2.5 along X down a cell centre line, laid over the tiles.
- **Aprons before an important building:** `apron_square_l`, `_mid_a`, `_mid_b` (worn before a door) and `_r`, slices of one bay each at the bay's origin and turn (as `apron_flag_*`): flags 2 cm proud from 0.28 to 2.20 out, a dressed kerb on the outer edge, the ends turning the kerb back to the wall with moss in the corner.
- **Moss:** `ground_square_moss_corner_a` (the corner frame: moss in the −X, +Z quadrant) for a square's corners, `ground_square_moss_a` along a blank wall's foot.

### Level changes in a square

- **Dais, 0.45 up:** tiles laid at 0.45, edged with `edge_dais_a/b` (dressed face, pale coping; the dais on +Z, edge frame) and `edge_dais_corner_a` (either turn). Steps in place of any face: `step_dais_a/b` (three risers 0.90 out, the full 2.5), `step_dais_corner_a` where two flights meet at an outer corner, `step_dais_cheek_l`/`_r` where a flight stops beside a plain face. `edge_dais_parapet_a` puts a seat-height wall on a face. Give a dais steps on two sides or more (camera rule 9).
- **A broad flight to a 1.20 level:** `step_terrace_h12_l` + `_mid_a` … + `_r`, eight risers the full cell width in place of `edge_retain_h12_*` spans (the level on +Z), cheek walls at the ends. With the run turned 180, `_l` lands at +X.
- **Sunken court:** `ground_square_sunk_a` (flights down on ±X) and `_b` (on all four sides), 3 × 3 cells on a cell centre, 0.60 deep, with a rim of flags, a parapet between flights, bollards at their heads and a drain. Lay no tiles under it; its `lawn_cut` opens the lawn over the pit.

## Two levels (1.20)

For a raised block, place the upper level's tiles at y = 1.20, eight 0.15 risers up. Lay it from a cell map exactly as with lanes. `terrace()` in `families/ground/scenes.ts` and the `terrace` scene show it.
- **Edges:** `edge_retain_h12_a/b/c` and `_short_a` go on every upper-cell side that drops. Use the edge frame: the upper level on +Z.
  - a: rubble with a dressed base and coping;
  - b: a drain spout;
  - c: moss.
- **Corners:** pick them by the one-in-four rule.
  - `edge_retain_h12_corner_out_a`: a dressed pier, for one upper cell of the four.
  - `edge_retain_h12_corner_in_a`: fills the notch, for one lower cell of the four.
- **`step_flight8_in_a`:** 8 risers cut into the upper level. It replaces an edge span, and the upper cell behind it gets no tile.
- **`step_flight8_along_l/_r`:** 8 risers along the wall face, on the lower side, a full cell out like `step_landing_a` (2.3 of tread and a 0.2 kerb on the open side), so flights and landings line up. To climb more than a level, stand the next flight on `step_flight8_along_plinth_a` (one level of rubble under it; stack them) and stack `step_landing_a` at the turns: flight, landing, plinth + flight, two landings.
- **`path_ramp_along_h12_l/_r`:** a cart ramp along the wall face, on the lower side, a full cell out over three cells (its origin on the middle cell's centre), a low kerb on its open side. `_l` climbs toward +X, `_r` toward -X.
- **`path_ramp_cobble_a`:** a cart ramp. It replaces an edge span and climbs into the upper level over three cells, which get no tiles. Its cheeks retain its sides, so those cells' side edges are left out.
- **On the coping:** `edge_retain_planter_a` and `edge_retain_parapet_a`, at the edge's origin.

## Steps

- **`step_stone_a/b`:** one 0.15 riser, 0.35 deep, standing out on −Z from its origin, which is the edge of the upper level, at ground.
- **`step_flight3_a`:** three 0.15 risers with 0.30 treads, 2.2 wide between stepped cheek walls.
  - It replaces one `edge_retain_a` span at the same origin and turn.
  - It stands 0.94 out from the terrace edge on −Z.

## Doorstep aprons

- **Pieces:** `apron_flag_l/m/r` (flagstones, 2 cm proud) and `apron_path_l/m/r` (worn earth, 1 cm proud).
- **Placing them:** each apron has its **door slice's origin**, so place `apron_*_l` exactly where `door_slice_l` is, at the same turn, and the same for `_m` and `_r`.
- **What they cover:** they start 0.28 out from the wall face, under the house's step (0.30 out, 0.15 high), and reach 1.30 out in the middle. The left and right pieces step back away from the door, so the apron fans out.
- **Sizes:**
  - a 2-slice door (1.43 wide) takes `l` + `r`;
  - each `door_slice_m` takes an `m`.
- **`beside_door`:** each side apron has a `beside_door` point on its outer flags, for a barrel or a boot scraper.

## Farm plots

A field is a block of 2.5 cells. For each cell:
1. A furrow tile, `field_furrow_a` (or `_b`, with weeds and stones). It has five ridges along its local X, on a 0.5 pitch, with tops at 0.10. Rows continue tile to tile, so give a whole field one turn: rows along the field's long side.
2. Optionally a crop, with the tile's origin and turn: `crop_<crop>_<stage>`.
   - Crops are `cabbage`, `wheat`, `vine`, `barley` (ripe: cut and in stooks), `turnip`, `pumpkin`, `hops` (on poles 1.25 apart, like vines) and `flax` (in flower at 2); stages are 1 (young), 2 (growing) and 3 (ripe).
   - Use one stage per field, or per crop row of cells.
   - Vines stand in two rows on stakes 1.25 apart, which line up tile to tile.
   - Metadata gives `crop`, `stage`, `stages`, `walkable` (vines aren't) and `blocks_sight` (ripe wheat).
3. **Edges:** on every cell edge that meets anything but another field cell, `field_edge_a/b` (or `_short_a`). It's a turf margin that covers the row ends and slopes into the lawn. Use the edge frame: the field is on +Z. Put `field_edge_corner_a` on every point where the field's outline turns. It closes both turns:
   - **Outer** (one field cell of the four round the point): turn it by the field quadrant with the outer-corner table under Edges.
   - **Inner** (one lawn cell of the four, as in an L-shaped field): turn it by the lawn quadrant with the inner-corner table.
   `fieldMap()` in `families/ground/scenes.ts` fills any field shape this way; the `farm` scene has an L.
4. **Fence, wall or hedge** (optional): run `lineRun('fence_rail' | 'lowwall' | 'hedge', perimeter, { closed: true, gates })` on the same perimeter, clockwise as seen from above. The line's body stands on the margin. The margin's `fits_lines` lists the lines it takes.

Garden beds for cottage yards are free-standing, 2.5 × 1.25, with their origin at the bed's centre:
- `field_bed_a`: cabbages, herbs and flowers;
- `field_bed_b`: leeks and young cabbages;
- `field_bed_c`: seedlings.
Two fit in a cell.

`ground_threshing_floor_a` is a round flagged floor 4.6 across on a grid point (it covers 2 × 2 cells), with straw and a grain heap on it.

The `farm` scene shows a fenced wheat field, a walled cabbage plot, an open vineyard, beds and a bare plot.

## Water's edge, crossings, docks

Inland water (streams, rivers, ponds, moats, mill races) is at y = −0.16, just under the lawn, and drawn as in "Inland water" above: a scene region `{ …, y: -0.16, inland: true, depth }` (gen/water.ts `inland()`), or the water a piece carries. The sea and harbours stay at −0.30. The bed is at −0.60. Floating pieces (lily pads, water reeds, boats) are built for −0.30; placed at height 0 on inland water, the rig lifts them to its surface.

- **Banks:** `edge_bank_a/b/c`, `edge_bank_short_a`.
  - Use the edge frame, but here the **water** is on +Z and the lawn on −Z.
  - A low turf bank (a thin earth lip under turf, grass hanging over in places) whose shore wanders out over the water up to about 0.5 and back to the tile line at both ends, turf covering the region's straight edge, so a pond drawn as a rectangle doesn't read as one.
  - a has a mossy boulder and pebbles, b reed beds, c tufts and pebbles. `edge_bank_ragged_a` wanders further out in a spit.
- **Bank corners:** `edge_bank_corner_out_a` and `edge_bank_corner_in_a`.
  - **Outer:** the water turns a convex corner, as at a pond's corners: turf rounds it over the water (radius 0.7). `edge_bank_curve_out_a` rounds it on 2.5 instead, in place of both runs' last 2.5.
  - **Inner:** a spit of lawn into the water: the runs meet at the tip; a boulder and reeds dress it. `edge_bank_curve_in_a` rounds a lawn corner on 2.5.
  - Turns are as for the grass-edge corners, with water in place of road.
- **Stone banks:** `edge_bank_stone_a`, `_short_a` and `edge_bank_stone_corner_a` (either turn). A plumb rubble revetment with coping, for town channels. You can walk along its top.
- **Stepping stones:** `path_stepstones_a/b`, across one 2.5 water cell along X, tops at −0.05. Origin: the cell's centre.
- **Bridges:** both cross, along X, a channel 2.5 wide (banks at x = ±1.25), and reach x = ±2.5 onto the banks. Origin: the bridge's centre at ground.
  - `bridge_timber_a`: deck at 0.25 with ramps, piles to the bed, handrails.
  - `bridge_stone_a`: a humpback with an arch 2.0 wide and the deck at 0.45.
- **Docks:**
  - `dock_span_a/b`: 2.5 along +X out over the water, deck 1.8 wide at 0.20. The first span starts on the bank line; the piles are at each span's start.
  - `dock_end_a` closes the run with bollards and a ladder.
  - `dock_post_a` is a free mooring pile.

- **Road bridge** for a river two cells wide (5.0): `bridge_road_mid_a` and `bridge_road_side_a`, 2.5-wide modules laid one per street row.
  - Two arches on a central pier, the deck humped to 0.40, landing at x = ±3.75.
  - The side modules carry the parapet, the arch faces and a cutwater on their outer side (−Z). Turn the far one 180°.

- **Covered bridge:** `bridge_covered_a`, a covered timber bridge for a lane over the 5.0 river: deck at 0.30, framed sides, a tile roof.
- **Weir:** `edge_weir_a`, across the 5.0 river (along X, flow to +Z): a dressed crest 8 cm over inland water with white foam spilling over it.
- **Quay:**
  - `edge_quay_a/b`, `_short_a` and `edge_quay_corner_a`: a dressed quay wall for a town riverside, using the bank frame (water on +Z). b has a bollard, an iron ring and a ladder.
  - `step_quay_a` replaces a quay span with four steps down to the water.
- **Mill race:** `edge_millrace_a`, a timber-lined channel 5.0 along X, 1.2 wide inside, bank tops at 0.10, with a sluice at −X.
  - It carries its own water (inland, x ±2.5, z ±0.6, flowing +X): no region to draw.
  - Its `water_edge` point (x +0.8, on the water surface, with a `flow` along +X) is where a waterwheel goes, axle 1.0 above.

**Raised water:** a water region may give its own surface height `y` (fountain basins, troughs). Only regions below the lawn cut holes in the ground (a raised level's water cuts that level's lawn).

The `water` scene shows streams, a pond, and a river with the road bridge. It's drawn with the water region, the ground cut round it.

## Inland water: streams, rivers, ponds, waterfalls

Shaped pieces, each a block of whole cells whose banks are curves through hand-placed points. They carry their own water (kit.json `water`) and their mouths (`ends`), so a stream or a river is laid by placing pieces: no outline to draw. The rules (level −0.16, mouths 1.25 / 5.0, the water's look) are in CONVENTIONS, "Inland water". `recipe:hill-brook` and `recipe:river-gorge` show them assembled.

| Pieces | What |
|---|---|
| `stream_reach_a/b/c` | 3 × 2 cells, mouths at the −X and +X edge centres. a: a pinch between boulders, a pool with a rock islet, a chute in white water, a gravel bar. b: split round an island. c: the crossing, a broad shallow in the middle cell where `path_stepstones_*` (turned 90) or `path_ford_a` stands |
| `stream_bend_a` | 2 × 2, in at −X (the +Z row), out at −Z (the +X column); mirror it for the other hand |
| `stream_fork_a`, `stream_join_a` | 3 × 3, a pool at the split; the join is the same banks with the −Z arm flowing in |
| `stream_source_a`, `stream_end_a` | 2 × 2: a spring in a rock-walled pool; the stream running out into bog |
| `stream_fall_a` | ground_slope_a's frame: off a 0.60 rise over a ledge of rock pillars in two spills (`pour`) into a deep pool. The rise is a scene `level` at 0.60 with stream pieces on it at that height |
| `pond_shape_a/b/c` | whole ponds: 3 × 2 with an island; 4 × 3 with a stream in and out; a 3 × 3 rock pool with a stream through |
| `pond_edge_a/b/c`, `pond_edge_short_a`, `pond_corner_out_a`, `pond_corner_in_a` | the edge set for a pond drawn as a region (inland, at −0.16): a low turf bank wandering out over the water and back to the tile line |
| `river_reach_a/b` | 4 × 3, 5.0 mouths at −X and +X: a gravel bar island and a rocky bank; a long deep pool, a backwater, a riffle |
| `river_bend_a`, `river_fork_a`, `river_join_a` | 5 × 5 |
| `river_mouth_a`, `river_mouth_quay_a` | the river onto a beach (edge_shore_a's frame; over a bar to the sea's level) and between quays (edge_quay_a's frame; over a sill into the harbour) |
| `waterfall_lip_*`, `waterfall_sheet_*`, `waterfall_pool_*` | slices `l`, `mid_a/b`, `r`: the brink on the upper level, one sheet per 1.20 of drop, the foam at the foot. Set them in `edge_rock_h12_*` (boulders read best beside a fall) or `cliff_sea_h24_*` |

Lily pads and floating reeds (vegetation) sit at −0.30; on inland water place them 0.14 up.

## Land: inland cliffs, slopes, hills, scree

Shaped pieces spanning several cells, built in `land.py` (CONVENTIONS "Land"). Cliffs and slopes are a raised level's edge: place them in the edge frame on the level's edge line, at the lower ground, turned so +Z points onto the level. The level's height is the piece's `rise`. `recipe:valley-falls` shows them with the stream pieces and a waterfall.

| Pieces | What |
|---|---|
| `cliff_rock_h12/h24/h36_reach_a/b`, `cliff_earth_h12/h24/h36_reach_a` | 3 cells along X: the crest swinging out and back across the line, straight on it for the last 0.75 at each end |
| `cliff_rock_*_a`, `cliff_earth_*_a` | one cell, the crest bowing a little: fills between reaches and corners |
| `cliff_*_corner_out_a`, `cliff_*_corner_in_a` | a rounded headland and a cove, legs 2.5 on both edge lines (the edge corners' turns) |
| `cliff_rock_h24_cave_a` | 2 cells with a cave mouth 1.4 wide: dark inside, no interior |
| `cliff_rock_h24_ivy_a` | `cliff_rock_h24_a` with a seam of ivy down the face |
| `cliff_rock_h36_ledge_a` | 3 cells with a rock shelf along the face at 1.08 |
| `cliff_*_wall_end_a` | a cliff's last cell, stopping against masonry: the face from the -X end, a dressed pier flush with the edge line at the +X end, so `edge_retain_h12_*` (stacked to the height) or the rig's drawn wall runs on. Mirror it (scale x -1) for masonry on the -X side |
| `cliff_rock_h12_slope_end_a`, `cliff_earth_h12_slope_end_a` | one cell where an h12 cliff gives way to a grassy slope: the face at the -X end, the slope's end profile (fall 1.6) at the +X end, meeting `hill_slope_h12_*`. Mirror it for the slope on the -X side |
| `cliff_rock_h12_ramp_a`, `cliff_rock_h24_ramp_a` | 3 and 4 cells: an earth cart ramp built against the face, climbing along +X to the top; kit.json `ramp` gives its foot, head and width |
| `hill_slope_h12_reach_a/b`, `hill_slope_h12_scree_a`, `hill_slope_h12_corner_out_a`, `hill_slope_h12_corner_in_a` | a 1.20 level's edge as a grassy fall (or scree) 1.6-3.0 out, its crest wandering; the fall is 1.6 at both ends so slopes join |
| `hill_round_a`, `hill_long_a`, `hill_knoll_a`, `hill_twin_a` | hills on any lawn or level: place them at its height |
| `scree_fan_a/b` | a fan of fallen stone for a cliff's foot, set on the edge line under a gully |

- **The waterfall** goes in a one-cell gap in a cliff run: `waterfall_lip_l` + `_r` on the level, a `waterfall_sheet_*` pair per 1.20 of drop, the pool pair at the foot, on the mouths of the stream above and below.
- **Lawn:** each cliff and slope carries `lawn_cut`, so the rig cuts the level's lawn where the crest swings behind the line. A scene needs nothing more than its `levels`.

## Materials

| Material | Drawing |
|---|---|
| `stone.201`/`.202`/`.203` | cobbles a/b/c: setts in ragged courses, step 2 body (75%+), one-texel joints at step 1 (19%), a few whole setts at step 3 in small groups clear of the border (b and c move them) |
| `stone.204` | flagstones |
| `dirt.201`/`.202`/`.203` | path a/b/c |
| `grass.201` | tufts |
| `grass.202` | verge turf, matched to the lawn shader |
| `dirt.204` | tilled soil (80 px, one per field tile) |
| `gold.201` | ripe wheat |
| `stone.205` | banded square setts (80 px per tile) |
| `dirt.230`–`dirt.234` | square brick: herringbone, basketweave, their worn drawings, the band's soldier course |
| `stone.230`–`stone.236` | square setts worn, fan setts and worn, hall flags a/b, big flags and worn |
| `stone.206`, `stone.207` | radial setts for the 5.0 and 10.0 centre pieces |
| `shallows.222` | falling water: a light body streaked down its length (waterfall sheets, spills) |

- All in `textures/ground/`. The tile drawings are 80 px and repeat every 2.5 (the build sets their UV repeat to 2.5).
- Other materials:
  - `stone.001`: shared ashlar (kerbs, steps, coping);
  - `stone`: rubble (retaining faces);
  - `stone.209`: loose stones, flat.
