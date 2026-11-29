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
| Coaching inn | `inn_gallery_a` | One gallery bay, 2.64 |
| Barn, stable | `barn_doors_a`, `barn_doors_open_a`, `stable_door_a` | Inserts for the houses family's barn and stable doorways |
| Mine | `mine_adit_a` | The mouth only, cut into its own hillside about 9 × 6.5 and 3.8 high; a `track` point for the props' mine track |
| Granary | `granary_staddles_a`, `granary_steps_a` | Nine staddle stones and a floor at 1.00 for a 5.0 × 5.0 granary of house pieces lifted onto it; steps stand free of its door |
| Tithe barn | `barn_buttress_a` | Buttresses on a stone barn's walls at bay joints, in the barn's style |
| Sheds | `shed_open_bay_a/_b`, `shed_open_end_a` | Open bays 2.5, for rope walks, cart sheds and net lofts |
| Ruins | `cottage_ruin_*`, `cottage_ruin_gable_*`, `net_loft_ruin_a` | An abandoned hamlet |
| Stones | `standing_stone_*`, `cairn_*` | Old roads, moors, hilltops |
| Guard box | `guardbox_a` (timber), `guardbox_b` (stone) | 1.8 x 1.6 and 2.0 across, open to the front |
| Coast and harbour | `lighthouse_a`, `crane_derrick_a/_b`, `sea_arch_a`, ships and hulls | Ships stand in water (the water frame: surface at y −0.30) |

Tall and thin reads best at the kit camera: a landmark about 3× the houses' ridge or more, on a footprint of 4–6 square, different on each face so the views can be told apart ([camera and visibility](../../docs/design/camera-and-visibility.md), rule 8).

**Rotors:** a piece with `rotor: {axis, centre, rpm}` (glTF frame) is turned by the renderer about that axis, through that centre, on the sim clock.

