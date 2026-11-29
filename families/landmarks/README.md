# Landmarks: notes for placing them

One-off structures that give a town a centre or a skyline. Each landmark is a `set` of pieces placed at one origin and turn, each with `slot: landmark` and `landmark: <name>`. Walls and roofs come from the houses family.

| Landmark | Pieces | Footprint and height |
|---|---|---|
| Windmill | `windmill_tower_a`, `windmill_cap_a`, `windmill_gallery_a`, `windmill_sails_a` | Needs a clear 8 × 8 area: the sails sweep 5.3 from the centre and reach 11.05. The door faces local −Z, so turn it toward a path |
| Watermill | `waterwheel_a`, `millstone_a`, with a house and the ground family's `edge_millrace_a` | The wheel goes at the mill race's `water_edge` point, axle 1.0 above the water |
| Chapel | `chapel_gable_front_rubble_a`, `chapel_gable_back_rubble_a`, `chapel_door_a`, `bellcote_a`, `cross_ridge_a`, `lychgate_a`, headstones and graves | About 14 × 16 with its churchyard |
| Church | `tower_church_a` (12.85 on 4.44 square), `tower_cap_a` (to 15.3) or `spire_a` (to 20.45) | Tall enough to stand over the roofs from every view |
| Bell tower | `tower_bell_slender_a/_b`, or its base, shaft and top | 4.1 square, 20.82 tall |
| Market hall | `hall_post_a`, `hall_bay_a`, `hall_tie_a` | Bays of 2.5 by 10, open on all sides |
| Two-storey market hall | `hall_market_l` + `hall_market_mid_*` + `hall_market_r` (oak posts) or `hall_market_stone_*` (arches), `hall_turret_a` | 2 to 4 bays of 2.5 by 7.5; the room above is house2's jettied upper storey on the slices' plates at 3.30, under an s84 roof, the turret on its ridge (recipe `market-hall`) |
| Weighhouse | `weighhouse_a` | 5.0 square, the arch to the square; give it the neighbours' house style (`#stone_slate`) |
| Coaching inn | `inn_gallery_a` | One gallery bay, 2.64 |
| Barn, stable | `barn_doors_a`, `barn_doors_open_a`, `stable_door_a` | Inserts for the houses family's barn and stable doorways |
| Mine | `mine_adit_a` | The mouth only, cut into its own hillside about 9 × 6.5 and 3.8 high; a `track` point for the props' mine track |
| Granary | `granary_staddles_a`, `granary_steps_a` | Nine staddle stones and a floor at 1.00 for a 5.0 × 5.0 granary of house pieces lifted onto it; steps stand free of its door |
| Tithe barn | `barn_buttress_a` | Buttresses on a stone barn's walls at bay joints, in the barn's style |
| Sheds | `shed_open_bay_a/_b`, `shed_open_end_a` | Open bays 2.5, for rope walks, cart sheds and net lofts |
| Ruins | `cottage_ruin_*`, `cottage_ruin_gable_*`, `net_loft_ruin_a` | An abandoned hamlet |
| Stones | `standing_stone_*`, `cairn_*` | Old roads, moors, hilltops |
| Fountain (square) | `fountain_basin_octagon_a` or `fountain_basin_round_a`, with `fountain_centre_tiered_a` or `fountain_centre_figures_a` at the basin's origin, and `fountain_spout_fish_a` on the basin's `spout` points | 3 × 3 cells on a cell centre (a grid point works too; the basin is 7.2 across). The tiered centre is 5.0 tall, the figures 3.9. Water in kit.json `water` at the basin's own surface (0.55), and in the tiered centre's bowls |
| Wall fountain | `fountain_wall_a` (one bay), `fountain_wall_b` (two bays, three masks, a long trough) | Against a front's blank bay(s), at the bay origin and turn like a wall piece; it stands 1.6–1.75 out. Water at 0.56 |
| Horse trough fountain | `fountain_trough_a` | 2 × 1 cells on a grid line, troughs along X, a lamp on its +Y (−Z in glTF) face; leave a cell clear at each end for a horse |
| Guard box | `guardbox_a` (timber), `guardbox_b` (stone) | 1.8 x 1.6 and 2.0 across, open to the front |
| Coast and harbour | `lighthouse_a`, `crane_derrick_a/_b`, `sea_arch_a`, ships and hulls | Ships stand in water (the water frame: surface at y −0.30) |

Tall and thin reads best at the kit camera: a landmark about 3× the houses' ridge or more, on a footprint of 4–6 square, different on each face so the views can be told apart ([camera and visibility](../../docs/design/camera-and-visibility.md), rule 8).

**Fountains:** a big fountain is parts at one origin, so any centre goes in either basin. Basins, troughs and bowls carry their water as kit.json `water` regions (inland, at their own height, CONVENTIONS "Inland water"), so the renderer draws it like every pond and stream; jets and spills are mesh, and the masks' falls `pour`. Lay the square's paving under a basin; `ground_square_moss_*` behind it.

**Rotors:** a piece with `rotor: {axis, centre, rpm}` (glTF frame) is turned by the renderer about that axis, through that centre, on the sim clock.

