# The families

What each family holds, its sizes, the metadata its pieces carry, and the ramps it usually draws on. Every family follows [`CONVENTIONS.md`](../../CONVENTIONS.md); the details for placing a family's pieces are in its own `families/<family>/README.md`. The hero is about 2.4 tall in every family.

Each family's own drawings are numbered in its range, so drawings from different families never clash in one scene:

| Family | Drawing range | Example |
|---|---|---|
| lines | `.1xx` | `MATS['stone.101'] = 'lines/townwall_blocks'` |
| ground | `.2xx` | `MATS['stone.208'] = 'ground/cobble_worn'` |
| props | `.3xx` | `MATS['wood.302'] = 'props/wicker'` |
| attachments | `.4xx` | `MATS['wood.401'] = 'attachments/<file>'` |
| vegetation | `.5xx` | `MATS['grass.501'] = 'vegetation/<file>'` |
| landmarks | `.6xx` | `MATS['stone.601'] = 'landmarks/<file>'` |
| creatures | `.8xx` | `dirt.810` = `creatures/steps_dirt` (a ramp's step strip, rig.py `mat_of`) |

Houses use the shared drawings in `textures/d32/`, restyled at run time by house styles.

## houses

Walls, openings, corners, storeys, roofs, chimneys, shop fronts, extensions (lean-tos, porches, stairs, dormers) and house styles. The kit's core grid comes from here.

- **Sizes:** bay 2.5, half bay 1.25; ground storey 3.30, upper 2.80 (0.20 above the lower on the jetty joists); wall tops 3.30 / 6.30 / 9.10; walls 0.30 thick; jetty 0.45; roofs 40° (porches and dormers 45°); timber 0.14 proud, heavy members 0.20; plinth 0.48.
- **Holes:** window 1.00 × 1.20 at 1.50; door 1.43 × 2.60 at 0.15 on two slices, +1.25 per middle slice.
- **Origins:** walls at the bottom centre of the outer face; inserts at the bottom centre of their hole; roofs on the ridge line at the wall-top plane; outside corners at the footprint's outer corner.
- **Slots:** `frame`, `infill`, `hole`, `insert`, `wall_slice`, `wall_end`, `wall_bay`, `plinth`, `corner_outside`, `corner_in`, `jetty`, `roof`, `roof_gable`, `roof_hip`, `roof_corner`, `roof_ridge`, `roof_party`, `roof_flat`, `chimney`, `extension`, `decal`, and their `_addon` forms.
- **Fields:** `hole` or `fits`, `open`, `decor` (the decoration points in CONVENTIONS), `span`, `pitch`, `apex`, `ridge_cap_top`, `finish`, `storey`. The top level holds `storeys`, `roof`, `holes`, `roles` and `styles`.
- **Ramps:** material names are roles a style restyles: `wood` timber, `wood.001` door planks, `bone` plaster, `stone` rubble, `stone.001` plinth, `roof` the covering, `blue` and `red` the open and closed shutters; `glow` for lit windows, `steel`, `ink`.
- **Constants:** read `STOREY_GROUND`, `STOREY_UPPER`, `ROOF_PITCH`, `wall_top(n)` and `roof_apex(span)` from `shared/kitlib.py`; never write the numbers.

## lines

Fences, rail fences, low stone walls, dry-stone walls, hedges and the town wall: spans, short spans, posts, corners, ends, gates, towers and stairs.

- **Sizes:** spans 2.5, short spans 1.25. Fence about 1.1, low wall 0.9–1.2, hedge 1.0–1.6, town wall 4.0 or more with a walk on top. A gate fits one 2.5 span (a wicket 1.25); the town-wall gatehouse replaces two spans (5.0).
- **Origin:** the bottom centre of the outer face, on the run line, outer face −Z. Corners: the corner of the two outer lines.
- **Slots:** `line_span`, `line_post`, `line_corner`, `line_end`, `line_gate`, `line_tower`, `line_stair`, `line_insert`, `line_joint`.
- **Fields:** `line`, `faces` (`two-sided`, or which side is outside), `depth`, `open`, `turns` and `legs` on corners, `decor` (`line_base`, `post_top`, `walk`, `tower_top`, `gate`), `snow` (top surfaces a winter pass can cap).
- **Ramps:** `wood`, `wood.001`, `stone`, `stone.001` (ashlar), `grass` (clipped hedge), `pine` (moss), `steel` (hinges, straps), `ink` (slits), `bone`.
- Low walls and fences are what the camera's side of a street is made of, so they must read from behind as well as in front.

## ground

Path, cobble and flag tiles, kerbs, edges onto grass, transitions, verges, terrace edges, steps, doorstep aprons, wear decals, fields and crops, banks, bridges, docks, fords, quays and other water's-edge pieces.

- **Sizes:** tiles 2.5 × 2.5, flat with the top at y = 0, 0.06 thick. Edges run in 2.5 lengths (1.25 short) along a tile edge. Steps rise in 0.15 risers. Aprons fit the house door: 1.43 for two slices, +1.25 per middle slice, under a step 0.15 high and 0.30 deep. Terraces at 0.45 or 1.20 (eight risers). Water surface at y −0.30, bed −0.60.
- **Origins:** tiles at the centre of the top face; edges at the middle of the tile edge, with the surface they border on +Z (banks and quays: the water on +Z).
- **Slots:** `ground_tile`, `ground_edge`, `ground_edge_corner`, `ground_edge_addon`, `ground_step`, `ground_apron`, `ground_decal`, `ground_feature`, `ground_bridge`, `ground_crossing`, `ground_passage`, `field_tile`, `crop`, `field_bed`, `flower_bed`, the `dock_*` slots, `pier`, `gangway`, `water_channel`, `water_weir`.
- **Fields:** `surface` (`cobble`, `path`, `dirt`, `flag`), `walkable`, `open`, `edge`, `turns` and `legs` on corners, `rise`, `risers`, `riser`, `going`, `fits` on aprons, `crop` and `stage` on crops.
- **Ramps:** `stone`, `dirt`, `grass`, `pine`, `wood`, `steel`, `bone`, `ink`; `gold` for ripe wheat; the terrain ramps (`sand`, `wetsand`, `moss`, `shingle`, `straw`, `heath`) for drawings of those materials.
- Ground stays calm: low contrast, mid value, detail at edges and doorways. Every ground drawing over 4 square units is held to the quiet budget. Don't rotate tiles: their drawings repeat seamlessly only edge to edge at rotation 0.

## props

Loose clutter standing on the ground: barrels, crates, sacks, baskets, pots, buckets, carts, stalls and their goods, a well, street furniture (lamp posts, signposts, notice boards, fountains), trade yards (forge, quench tub, sawhorses), animals and boats.

- **Sizes:** barrel about 0.84 tall, crate 0.6, sack 0.5, bucket about 0.34, cart about 1.2 high and 2.0 long, stall about 2.5 wide (one bay) with the counter at about 1.0, well ring about 0.8 tall and 1.6 across.
- **Origin:** bottom centre at y = 0. Props with a front (carts, the barrow, stalls) face −Z and carry `front: true`; long props (lying barrels and sacks, carts) run along X.
- **States:** each prop comes in 2–3 sizes or states (open, closed, tipped, full, empty, lying, broken), so clusters don't repeat a shape.
- **Fields:** `slot: prop_ground`, `size`, `footprint`, `prop`, `state`, `states` (on the first piece of a prop) or `variant_of`, `attach` (`wall_base`, `beside_door`, `street`, `yard`, `stall`), `cluster`, `top` and `stack` (what may stand on what), `set`, `fits` and `note` for sets of pieces at one origin (cart and load, stall frame, cloth and goods, well base and frame), `lights` for things that give light, `place`, `trade` and `theme`.
- **Ramps:** `wood`, `stone`, `dirt`, `steel`, `gold`, `red`, `blue`, `cloth`, `bone`, `roof` (terracotta), `grass` and `pine` (greens), `autumn` (produce), `glow` only for something that gives light. `wood.001` is the plank drawing; `steel`, `gold`, `grass` and `red.001` are flat (no drawing).
- **Reading:** strong silhouettes, chunky hoops and rims, nothing under 0.06. Open containers show their contents.

## attachments

Things fixed to a building at a decoration point: lanterns, hanging signs and trade signs, window boxes, awnings, downpipes, ivy and climbers, firewood, ladders, benches, bird boxes and dovecotes, laundry lines and bunting, banners, and roof clutter (patches, moss, weathervanes, ridge birds).

- **Origin:** the mounting point on the wall face (or at the decoration point), facing out like a wall piece (−Z), so a piece is placed by copying a decoration point's position and facing.
- **Mount heights** for a plain wall: lantern about 2.5–3.1 (above open shutters, which reach 2.68), sign 3.0, awning 2.75, laundry and bunting anchors 3.2.
- **Wall layout:** anything flat on a wall stands off at least 0.15 to clear the timber. Leave the half-posts at bay edges (±1.15 to ±1.25) clear. The window opening is ±0.5 wide, sill at 1.5 (ground storey) and 1.0 (upstairs).
- **Size:** nothing thinner than 0.04 (iron rods 0.04–0.05 square); 2–3 values per part.
- **Fields:** `slot: prop_attached`, `kind`, `attach` (the decoration points it fits), `mount_height`, `size`, `footprint`, `variants` or `variant_of`, `fits` (a window box fits `window`), `lights`, `trade` on signs, and the slice fields with `axis: [0, 0, -1]` for strung lines.
- **Ramps:** `steel` (iron), `wood`, `wood.001`, `stone`, `roof` (terracotta), `gold` (emblems, brass), `red`, `blue`, `cloth` (awnings), `grass` (leaves), `pine` (ivy and moss), `bone`, and `glow` only for glass that gives light.
- If a piece needs a decoration point that doesn't exist, the point is added to the house piece first (CONVENTIONS, "Decoration points").

## landmarks

One-off structures off the bay grid that give a place a centre or a skyline: windmill, watermill and wheel, chapel parts and graves, church tower and spire, bell tower, market hall parts, inn gallery, barn and stable doors, sheds, standing stones, cairns, ruins, ships and hulls, a lighthouse. Walls and roofs come from `houses`.

- **Sets:** a landmark is a `set` of pieces placed at one origin and turn, each with `slot: landmark` and `landmark: <name>`.
- **Sizes:** tall and thin reads best (rule 8 in [camera and visibility](../design/camera-and-visibility.md)): the church tower is 12.85 on 4.44 square, with its cap to 15.3 and spire to 20.45; the windmill's sails reach 11.05.
- **Fields:** `set`, `landmark`, `place`, `front`, `footprint`, `walkable`, `decor`, `lights`, and `rotor: {axis, centre, rpm}` (glTF frame) for things a renderer turns (sails, wheels).
- **Ramps:** as houses and props: `stone`, `stone.001`, `wood`, `bone`, `roof`, `steel`, `ink`, `glow`.

## vegetation

Bushes, hedge clumps, ferns, brambles, bracken, gorse and heather, grass tufts and flowers, reeds and lily pads, rocks (field, shore, reef, tor, half-buried, in water), heaps (hay, logs, sacks, stooks), fallen logs and mushrooms, tub trees and tall pines. The broadleaf trees, saplings and most pines are being rebuilt; see [trees](../design/trees.md).

- **Origin:** bottom centre at y = 0, like props. Pieces in water use the water frame (surface at y −0.30).
- **Sizes:** tufts about 0.4, bushes 1–1.7, tall pines 6–9.5.
- **Seasons:** seasonal pieces are their own builds, named `<piece>_autumn`, `_spring`, `_winter`.
- **Fields:** `slot: prop_ground`, `attach`, `cluster`, `place`, `variants` or `variant_of`, `season`, `sway` (`lean` for crowns), `fade_box` on trees, `in_water`.
- **Ramps:** `grass` (leaves), `pine` (body foliage, moss), `wood` and `bone` (bark), `stone`, `dirt`, `autumn` and `gold` (autumn), the terrain ramps (`moss`, `heath`, `straw`) and quiet colourways for bright clumps that repeat across open ground.

## figures

People: one humanoid skeleton, bodies from parameters, gear by region and tier, held items, and the motion library. The contract (bones, sockets, clips, scale, how to make a new figure) is [docs/figures.md](../figures.md).

- **Origin:** the feet, at y = 0, facing **+Z** (unlike the kit's walls). A hero is 2.4 tall.
- **Pieces:** `figure_<look>_<tier>` (skinned), `figure_item_<look>_<item>` (in its socket's frame), `figure_anims_<look>` and `figure_anims_humanoid` (actions, with a light-tier body to play them on).
- **Fields:** `slot` (`figure`, `figure_item`, `figure_anims`), `look`, `kind` (`hero`, `foe`, `townsfolk`), `tier`, `armor`, `skeleton`, `clips` (libraries, or a library's clips), `items`, `socket`, `family`, `hand`, `points`, `tris`. The top level carries `skeleton`.
- **Material:** one, `palette` (an atlas of every ramp's steps), plus `glow`.
