# The town generator

A seed goes in and a walled market town comes out, built only from this kit's pieces, with nothing placed by hand. The rig's `corner` scene shows it: run the rig, then open `/?scene=corner&seed=7`.

This page covers:
- the pipeline in call order;
- every URL parameter;
- the scenes;
- the walkable grid and the placement checks;
- how each family's pieces are placed;
- how to add a module.

## The pipeline, in call order

There are three stages:
1. **Layout:** `composeTown(seed, options)` in `gen/town.ts` returns a `Town`. It needs no kit index.
2. **Dressing:** `dressTown(T, meta)` runs in the scene's dress hook, because it needs `export/kit.json`.
3. **Runtime:** the renderer animates the result.

All placement uses a 2.5 grid (`BAY`). Each module gets a plain layout object (cells, kinds, slots) and returns props. Modules never read town.ts internals.

### 1. Layout: `composeTown` (`gen/town.ts`)

| Step | What happens | Code |
|---|---|---|
| Grid | Two blocks either side of a cobbled main street 7 cells (17.5) wide, running east to west: a room in every view ([camera and visibility](design/camera-and-visibility.md), rule 3), so a two-storey near row leaves 5–6 of it in view. Width `w` (default 24 cells at density 1), with a lawn strip of `room` cells up to the wall. `?street=4` is the old 10-wide street, with the old one-view rules. | town.ts |
| Districts | The street is split into three runs (market, crafts, rich, poor) in a seeded order. Each district sets the style pool, storeys, shops, yard theme, trade, clutter, lean-tos, hips and roof materials (`DISTRICTS`, including `DISTRICTS.roofs`). | town.ts |
| Blocks | Wave-function-collapse layout of lanes, plots, fields and small squares on each block. | `gen/wfc.ts` |
| Slots | Carved over the solved blocks, in this order:<br>• the square (10 × 5 cells opening off the street in the market run, so with the street a room 25 × 30; sometimes a covered hall; 4 × 4 with `?street=4`);<br>• with `river`, the river band (2 cells wide) and the quay column;<br>• the church plot (in about 45% of towns, by a seed hash, on the side or run farthest from the focus), then the coaching inn and manor plots (single-level, river-free towns only);<br>• the landmark slots outside the wall (windmill, chapel, barn, stable, watermill);<br>• the pend;<br>• two levels (`levels`): the whole north block and the lawn strip up to the wall are raised 1.2. Its front row becomes a walk, with the retaining wall along the street. | town.ts |
| Houses | Rectangles over grass cells, each facing a road. Heights grade toward the core on both sides of the street alike (every row is the near row in some view); fronts on the street and the square keep at most two storeys. A house's longer side is at most 7.5 on 1–2 storeys, and 10 only for an L house or 3 storeys. Facades for four views (rule 5): backs and ends facing a road or yard are never blank or two blank bays together; corner houses and row ends on a side street get a door there (and a half-hip to it); back doors onto open ground. Market and crafts fronts sometimes take a two-storey shop range 2.5 deep (the s25 roof, end walls two corners and no bay). Rich-district stone and brick two-storey houses on the street or square go stone (`ashlarHouse`: the wall_ashlar pieces, with crow-stepped gables on 7.5 spans). 10-deep roofs take the 32° set beside 40° neighbours (rule 1). Each gets a style, storeys, gable or eaves to the road, setbacks and extensions. Also:<br>• terrace rows of 2–4 one-storey units with party firewalls (a unit of 7.5 may turn a gable to the street);<br>• L houses, some mirrored, on deep plots;<br>• the rare pend: a jettied house over a lane mouth, with a passage on the ground floor.<br>Each house's `cells` are the exact grid cells it stands on. | town.ts, the house builders |
| Footways | On the wide street: a flagged footway one cell wide along each front with a kerb to the carriageway, broken at the square and the bridge. | town.ts |
| Stairs | On two-level towns: where lanes or the square meet the drop, at least every 7 columns. | town.ts |
| Ground | Kit tiles on road cells, grass edges, doorstep aprons, yard paths. `groundFor()` is exported; villages use it, along with `houseColour()` and `onPlot()`. | town.ts `groundFor` |
| Fields | Furrows, crops by season, margins on `field` cells. Rail fences go round rectangular fields in town; hedges or nothing when called from the outskirts (`boundary`). | `gen/fields.ts` |
| Square paving | Banded setts, a centre disc, a border (not under a market hall). | `gen/paving.ts` `squarePaving` |
| Lane paving | Lane surfaces by district: ruts, setts with a drain, flags. | `gen/paving.ts` `lanePaving` |
| Wear | Worn patches, joint grass, mud, straw, puddles. | `gen/wear.ts` |
| Water | With `river`: the river's water region (the band, running 7.5 past the town), its banks, the road bridge on the street, and the quay street (quay walls, water steps, moorings and boats, fishing props, a fish stall by the bridge). Returns `{ props, regions }`. No dock pieces in towns; those are in the kit for scenes. | `gen/water.ts` |
| Town wall | Along the north edge and down both sides past the street, with a gatehouse at each end of the street. | `gen/lines.ts` `genWall` |
| Outskirts | The country outside the wall, on the town's 2.5 grid:<br>• **roads** two cells wide from the gates, with a jog, steps round obstacles and a ford over the stream; lanes to the landmark slots; a crossroads with a signpost and waystone;<br>• **water:** the river carried to the ground's edges, or a stream with banks;<br>• **parcels:** the rest tiled as a patchwork of fields (crops by season; about 160 cropped cells near the town, the rest ploughed or grazed), pastures, orchards, woods and ponds, plus up to two farmsteads (a `house4` with a `stable()`);<br>• **boundaries**, varied by parcel: tall, low or gappy hedges with hedgerow trees, rail fences, dry-stone walls, one gate each.<br>It keeps the landmark slots composeTown passes in (`landmarks`) clear and routes lanes to them. Returns `{ props, water }` (stream and pond regions). | `gen/outskirts.ts` |
| Levels | Everything on the raised north block is lifted to y 1.2 (`liftUpper`). Retaining walls, stairs and parapets go on the edge along the street, and the raised lawn is cut open over each stair (`levels[].holes`). | town.ts |
| Trodden snow | Where feet and wheels clear snow in winter: wheel tracks, front paths, doors, lanes, the square. | town.ts |

### 2. Dressing: `dressTown(T, meta)` (`gen/town.ts`), then `townScene()`'s dress hook

| Step | What happens | Code |
|---|---|---|
| Attachments | `decorate()` on every house: signs (always the trade sign on a trade house), lanterns, window boxes, climbers, firewood, animals at doors, roof clutter (at most one patch or moss decal per four ridge pieces), by season. | `families/attachments/scenes.ts` |
| Wall-base clusters | Props at each house's decoration points, by its theme, trade, clutter and road side. Trade-yard pieces never go on a side facing a road, and clutter keeps 1.6 from doors. | `dress.ts` `dressStreet` |
| Street middle | The wide street's middle row by district: double stalls with goods at both counters in the market run, trees in planters in the rich run, carts and troughs in the crafts run, little in the poor run. Clear of the square's room, the bridge and the gates. | `gen/streetrib.ts` |
| Banners | Guild banners on about 45% of two-storey fronts facing the street or square, at an upper bay away from the door, with the trade's sign. | town.ts |
| Sets | A stall and a well on small squares or the street's middle rows (kept off the town square's area), and a cart at a lane's dead end. | town.ts |
| Landmarks | Outside the wall: windmill, chapel, barn, stable, watermill (the watermill adds water), and in about half the towns a roofless stone ruin north of the wall (`ruin()` in town.ts: wall_stone_ruin bays, rubble). Inside: the church (spire or pyramid cap, churchyard varied by seed), the coaching inn, the manor. | `gen/landmarks.ts` |
| The square | Either a covered `marketHall` (with the doors, so it keeps clear of them) or `squareRecipe(kind, c, w, h, R, season, doors)`. The recipe is one of three:<br>• market: stalls, trestles, the goods of the season, a well or market cross;<br>• fountain;<br>• close: a statue, trees, a hedge.<br>On a two-level town the square's rows are raised and taken by the walk, so the square has no depth. `squareArea()` gives it a band 5 deep on the street instead: the intended street market. | `gen/furniture.ts`, `gen/landmarks.ts` |
| Market goods | Placed after the recipe, clear of it. | town.ts |
| Street furniture | Lamp posts by the `street` rule, lane lamps, square-corner lamps, signposts at junctions, the centrepiece of small squares, the notice board, bunting, hitching rails with horses. It keeps out of the town square. | `gen/furniture.ts` `streetFurniture` |
| Greenery | The tree palette by setting, saplings in yards, an orchard (one tree to a cell), farm animals at farmhouses, planters on small squares, stumps by the wall, bushes, rocks, heaps, tufts. With no trees in the kit, greenery falls back to bushes and tufts. | `gen/greenery.ts` |
| Lift | Dressing on the raised half is lifted to its level. | town.ts |
| Seasons | `seasonalize(props, meta, season)` swaps every piece that has a seasonal variant (autumn, winter or spring trees, bushes, hedges, tufts) and drops flowers in winter. | `gen/furniture.ts`, called in `townScene()` |
| Colourways | `colourize(props, meta, seed, season)` picks a colourway (kit.json) for each prop that has them, stable per position. Fences and hedges take one per run; leaves go `dark` only, in summer; cloths, flags, bunting and laundry pick freely; the rest stay as built 40% of the time. House pieces in a style keep their style's colours. `?nocolourways` turns it off. | town.ts, called in `townScene()` after the seasons |
| Basin water | Raised water regions inside fountains, troughs, wash basins and wells. | `gen/furniture.ts` `basinWater` |
| Townsfolk | Optional. Actors placed by role from the dressed town:<br>• merchants behind stalls, the smith at the forge, farmers in fields;<br>• guards at the gates, children round the centrepiece;<br>• walkers on road cells, the lamplighter at dusk.<br>Each carries `when` (the times it shows) and `folk: true`. At most 30 load and 24 show. The character models aren't part of the kit: they load from a folder named by the `KAYKIT_DIR` environment variable (KayKit's CC0 characters), and without it the town has no townsfolk. | `gen/folk.ts` |
| Walkable grid | With `walk` only: a 0.5 grid of open or blocked cells and ground height.<br>• **Blocked:** buildings, the wall, fences, water, solid props.<br>• **Open:** gates, bridges, fords.<br>• **Stairs:** ramp between the levels.<br>Use `canStep` and `groundY` to move on it. | `gen/walk.ts` |

The dress hook is `townScene(T, name)` in `gen/townscene.ts`. It is shared by the `corner` scene and the villages, and it calls dressTown, seasons, colourways, basin water, the townsfolk and the walkable grid. It sets the scene's `water` and `actors` as side effects, before the renderer loads them.

### 3. Runtime (`rig/src/main.ts`)

- **Rotors:** kit `rotor: {axis, centre, rpm}` turns windmill sails and water wheels.
- **Ambient motion:** kit `sway` and `loop` drive tree crowns, flags, banners, hanging signs and lanterns, washing, bunting, the weathervane, and animal loops (peck, flick, hop, flock, nod). Everything steps on an 8 Hz clock. `rig/src/anim.ts`; main.ts calls `attachMotion` and `tickMotion`.
- **Water:** water regions are drawn with their surface at y −0.30 (or the region's own `y`), the body on the steel ramp, and blue ripples on the sim clock. Ground water is cut out of the lawn plane. `rig/src/water.ts`.
- **Lights:** kit `lights` on lamps, lanterns and windows. Lit windows show at dusk and night.
- **Moods:** day, dusk, night, dawn and rain presets.
  - **Snow:** winter snow is a shader on up-facing faces, with trodden patches.
  - **Smoke:** chimney smoke rises at `smoke` points.
  - **Rain:** rain streaks, and wet surfaces drawn a step darker.
  - **Mist:** at dawn and in rain, a post pass after quantising, dithered by depth.
- **Townsfolk:** visibility follows `when` as the time changes. Hidden actors aren't updated.
- **Roof cutaway and see-through hole:** for the party only, not townsfolk.
  - The cutaway also cuts tall ungrouped pieces whole (the church tower, trees), and darkens the cut house's floor.
- **Shutters:** they partly close when the lights come on.

## URL parameters

### Any scene (main.ts)

| Param | Meaning |
|---|---|
| `scene=<name>` | Which scene (see below). |
| `time=day\|dusk\|night\|dawn\|rain` | The mood preset. Most scenes have only day and dusk; `corner` has all five. |
| `art=WxH` | A fixed art resolution, e.g. `854x480`. Otherwise the art size fits the window. |
| `noui` | Hide the dev panel. |
| `manual` | Manual clock: frames advance only through `__api.advance(dt, n)`. Used by captures and benches. |

### The generated town (`scene=corner`)

| Param | Meaning |
|---|---|
| `seed=N` | The town. The default is 7. |
| `season=spring\|summer\|autumn\|winter` | The season. The default is summer. |
| `river` | Present means a river runs north to south through the town. No two levels with a river. |
| `levels=0\|1` | Force one level (0) or two (1). Absent means by seed (odd seeds rise). |
| `density=0..1` | How built-up the town is (default 1). 1: the town is 22 cells wide (18 at 0); the street front near the core fills first with continuous rows, lanes that run straight into a block stay as alleys (with up to three pends over them), a rear lane behind the frontage carries back rows, the middle mixes rows and detached houses, and the edges and the poor district keep detached houses with yards. 0: looser towns. |
| `moat=1` | A moat round the north side and both wall legs, with drawbridges at the gatehouses. |
| `districts=market,crafts,…` | Force the district order (from `market`, `crafts`, `rich`, `poor`). |
| `w=N` | Cells along the street. The default is 24 (20 with `street=4`). |
| `street=N` | The main street's width in cells. The default is 7 (17.5); 4 is the old town (a 10 × 10 square, the south block kept low). |
| `square=WxD` | The square's cells along and back from the street. The default is 10x5 (4x4 with `street=4`). |
| `room=N` | Lawn cells between the blocks and the wall. The default is 1. |
| `bscale=0.8` | Building-scale test: scales the whole town about the street centre while characters stay full size. |
| `nofolk` | No townsfolk. |
| `nomotion` | No ambient motion. |
| `walk` | Build the walkable grid (`globalThis.__walkGrid`). The demo sets this. |

### Villages (`scene=village`)

`gen/village.ts` (`composeVillage(seed, { form, season })`) builds an unwalled village and returns the same Town shape as composeTown, so `townScene()` dresses it with every module. Open it with `?scene=village&seed=N&form=green|street|crossroads`; without `form`, the seed picks one.
- **Forms:** green (a village green with a pond and well, ringed by a lane, with lanes out east, west and north); street (one earth street end to end); crossroads (a street crossed by a lane, carrying on north and south through the country).
- **Plots:** 3 deep and 3–4 wide, facing each lane, with a garden gap between them. Each house stands at its plot's road side (`onPlot`, `houseColour`) and has a back garden bed. One plot is a farm (a farmhouse and a stable); the two nearest the middle are the inn (two storeys, theme tavern) and the smithy (trade smith).
- **Chapel:** placed by dressTown from an `outside` slot, sometimes with a windmill.
- **The green:** open lawn with a pond, a well, one big oak and a few trees at its edges. Its cells are `quiet` (greenery leaves them open). Elsewhere only about half the cells beside plots are open for greenery, so trees don't swallow the houses.
- **Ground:** `groundFor`, earth lanes from `lanePaving` by district (crafts for a street village, poor otherwise), path aprons, wear, and `outskirtsPieces` all round with the village's bounds as its wall, so the hedged fields reach the gardens.

## Scenes

- **The generated town:** `corner`; villages: `village`.
- **Family sheets and test scenes** (`families/*/scenes.ts`):
  - **lines:** `lines`, `townwall`, `lines-runs`, `townwall-run`;
  - **ground:** `terrain`, `squares`, `terrace`, `water`, `water-sheet`, `lane-districts`, `lanes`, `farm`, `farm-sheet`, `ground`, `ground-street`, `quay`;
  - **props:** `props`, `props_sets`, `street_furniture`, `square`, `square_assets`, `square_recipes`, `trades`, `stall_themes`, `animals`;
  - **attachments:** `attachments`, `attachments_house`, `trade_signs`;
  - **vegetation:** `vegetation`, `trees`, `seasons`;
  - **landmarks:** `landmarks`, `landmark_buildings`, `skyline`.

## How each family's pieces are placed

### Lines

`gen/lines.ts` builds the town wall and fences through `lineRun()` (`families/lines/scenes.ts`), which fills each segment with spans, short spans, posts, corners, ends and gates by the rules in `families/lines/README.md`.

### Ground

- **Grass edges:** `gen/edges.ts` (`edgeFor`) picks the edge piece: profile and mirror step on with the edge's place along its line, so two neighbours never match, and about a third of a cobble edge, in runs of two, is the earth strip. It makes no random draws. town.ts (the street out of the gates, and `groundFor`), water.ts (the quay) and outskirts.ts (country roads) all use it.
- **Lanes by district:** `lanePaving()` in `gen/paving.ts` paves every path cell by its district. Straight cells get a lane tile turned along the lane; ends and junctions get a plain tile of the same surface. Poor: cart ruts, `path_track_a/b`. Market and crafts: earth with a run of setts and a drain line, `path_lane_setts_a/b`. Rich: flags with dressed edges, `path_lane_flags_a`.
- **Squares:** `squarePaving` puts `ground_square_centre_large_a` (10 × 10) on squares at least 4 × 4 cells and `ground_square_centre_a` (5 × 5) on smaller ones, a border band of `ground_square_border_a` round every square, and banded setts elsewhere, each tile turned so its bands run parallel to the nearest side. The fountain or well goes on the centre piece's `square_centre` point.
- **Wear:** `gen/wear.ts` (`wearPieces`) places decals in big soft masses with most cells left plain: worn earth beyond every door's apron (except a door with a worn cobble path); two wheel ruts along each straight street run (the two cells either side of the middle, 2.5 apart), in tracks of 4 to 9 lengths with gaps of 2 to 4, never over the bridge; a worn path from about one street door in three (none within 7.5 of another) out to the nearer rut; a puddle on about one path cell in six; joint grass where paving meets a house wall with no door near, and at the town wall's inner foot; straw now and then on the square. There is no street gutter: down the centre line it read as a road marking. `gen/fields.ts` adds worn earth, and sometimes a puddle, at each fenced field's gateway.
- **The outskirts:** `gen/outskirts.ts` (`outskirtsPieces`) keeps the town and the landmark footprints clear, and lets roads, but not fields, pass a landmark's margin. Most boundaries between two fields are left open (open-field strips), neighbouring pastures mostly run together as a common, and some field/pasture edges are open, so the patchwork doesn't read as a grid of boxes; each pair of parcels decides once, so a whole boundary goes. The road hedges always stay. Parcels are 5–11 by 3–7 cells. One boundary goes on every remaining edge between parcels and along the roads, never doubled; corners, ends and posts follow the style most of the meeting boundaries have. Each parcel has a gate, toward a road where it can. Crops are heavy, so only about 160 cells per town are cropped, nearest the town first.
- **The moat (`?moat=1`):** water 5.0 wide, from 1.25 to 6.25 out from the wall's line, round the north side and down both legs to the wall's south end. It is one U-shaped outline (two L's either side of the river), so the lawn's holes never share an edge. Stone revetments line both sides (`townwall_moat_edge_a`, `_short_a`), with corners and closed ends (`townwall_moat_edge_corner_a`). They stop at the gates, where town.ts lays `gate_townwall_drawbridge_a`, and at the river, where a short stub and an inner corner turn the counterscarp up the river's banks. The moat's cells take no fields and no road tiles.
- **The river:** `gen/water.ts` (`waterPieces`), from the band town.ts reserves with `?river=1`: one water region down the band, 7.5 past the town at both ends; banks down both edges; the road bridge on the street rows. Inside the town one bank becomes a quay (the side town.ts keeps as a quay column, or a coin toss): `edge_quay_a/b` with `step_quay_a` every fifth span; a mooring post on every other span, with a rowing boat or a punt beside it; cobbles on the quay column, grass edges where it meets lawn, and one fishing prop per cell (net rack, crane, net heap and rope, eel pots); a fish stall with barrels and crates by the bridge.

### Attachments

`decorate(props)` in `families/attachments/scenes.ts` walks a house's wall pieces, reads their decoration points, and places pieces:
- **Windows:** a window box on two windows in three, including dormers.
- **Roofs:** a weathervane or birds on the first ridge strip, a tile patch on the second, and moss on one eave in six; at most one patch or moss decal per four ridge pieces.
- **Eaves and gables:** a bird box under one eave point in four, and one dovecote per house, on the gable the seed picks.
- **Doors:** a lantern over the left slice, and sometimes a hanging sign over the right slice. A barrel, pot or crate stands beside the door.
- **Shop:** an awning over the shop opening, with a name board above it.
- **Corners:** downpipes at two diagonal corners. A jettied house gets the jettied pipe.
- **Plinth under a window:** a bench, a low ivy or nothing. **Under a solid bay:** firewood, a tall ivy or nothing.

Pass `trade` (and `theme`) and a trade house always shows its sign: smith → anvil, carpenter → saw, wheelwright → wheel, cooper → barrel, baker → pretzel, cobbler → boot, tavern → tankard; with no trade, a `market` theme picks pretzel, fish, cloth, boot or key, and `cellar` picks tankard or barrel. Each choice comes from a hash of the point's position, so a house always dresses the same way; `seed` shifts the choices. `decorate()` writes each attachment's `layer` from its decoration point.

### Landmarks

`gen/landmarks.ts` has a recipe per landmark, placing its set of pieces at one origin and turn:

| Landmark | Recipe | Needs | Place |
|---|---|---|---|
| Windmill | `windmill(c, r, R)` | A clear 8 × 8 area (the sails sweep 5.3 from the centre). The door faces local −Z, so turn it toward a path | Open ground near fields, the town's edge, or a rise |
| Watermill | `watermill(c, r, R)` → `{ props, water }` | About 14 × 10: the race (5.0 along local X) plus the mill house on its −Z bank. Add `water` to the scene's water regions | On a stream bank, or anywhere with the race as its own leat |
| Chapel | `chapel(c, r, R)` | About 14 × 16 with its churchyard; the door faces +Z | A square's edge, or the town's end |
| Barn | `barn(c, r, R)` | 12.5 × 10 plus a yard of about 4 in front | Farm yards, by the fields |
| Stable | `stable(c, r, R)` | 7.5 × 5 plus the lean-to (2.4) and a yard | Inn yards, farm yards |
| Church | `church(c, r, R, cap?)` | About 20 × 18 with the tower (west, local −X) and churchyard; the spire reaches 20.3 | The town's centre: the square's north side, so the tower stands over the roofs |
| Coaching inn | `coachingInn(c, r, R)` | 15 wide, about 22 deep with its yard; the arch at local x +1.25 | On the main street, its yard behind |
| Manor | `manor(c, r, R)` | About 18 × 17 with its forecourt | The rich district |
| Market hall | `marketHall(c, r, R, bays)` | bays × 2.5 by 10, open on all sides | A large square, or the street's widening |

### Slices

`gen/slices.ts` lays a run of slices across any width: `sliceSet(meta, 'gate_arch_lane')` collects a set, `sliceWidths` lists the widths it can make, and `sliceRun(meta, set, width, { at, r })` places the slices, with a mid variant per position.

## The walkable grid

With `?walk`, the `corner` scene builds a walkable grid (`gen/walk.ts`): the hero can walk the town with collision from it. `bun gen/scripts/walk-map.ts <seed> [out.png] [levels 0/1] [river 0/1]` draws a town's grid.

## Per-view occlusion: `gen/scripts/qa-views.ts` (in `make qa`)

`gen/visibility.ts` builds a heightmap of everything that stands up and doesn't fade (house cores, roofs as 40° prisms, chimneys, landmarks, the town wall; trees fade, so they don't count) and, for a ground point and a view, marches toward the camera: the point is hidden if anything along the line stands above the 32° line of sight. Views are named by the side the camera stands on: S is yaw 0, then every 45°.

`bun gen/scripts/qa-views.ts 1-60 --both --table` prints per town the street's hidden share in all eight views, the street in view past the near row (S and N), the square room's hidden share and the hidden doors and stations. Kinds: `buried-street` (fails `make qa`: a street with more than a quarter of its length under 4 in view past the near row, or a square room over 40% hidden in any axis view), `hidden-door`, `hidden-station` (reported). `--street 4` measures the old layout. `gen/scripts/qa-depth.ts` checks the depth caps.

## Placement checks: `make qa`

`make qa` (`SEEDS=1-60`, `LIST=<kind>` to list the hits) runs `gen/scripts/qa-check.ts`, `qa-depth.ts` and `qa-views.ts`. It needs no browser. It builds each town as the `corner` scene does, with and without the river, and flags free-standing props:
- on-road: trees, pens, hay on a road cell;
- inside a house;
- within 0.75 of a door;
- overlapping (excluding a set's parts at one point, and stacks);
- a lamp or post inside a solid prop;
- a stall cloth without its frame;
- an upper-level prop below its level;
- missing or off-map pieces.

`bun gen/scripts/qa-near.ts seed x z [r] [river] [levels] [season]` lists the props around a point, so you can find which module placed a hit. Run `make qa` before changing any generator module; the only expected hits are a few intended crate stacks.

## Adding a module

1. **Find the hook.** Decide which slot or data your module needs from the layout, and what it returns (props, water regions, actors). town.ts owns the call order and the signatures, so a new module needs a call there.
2. **Write `gen/<name>.ts`** with one exported function that takes a plain object (cells, kinds, `X`/`Z`/`W`/`H`, the slots you need, `seed`) and an `R` random function, and returns `Prop[]` (or `{ props, water }`).
   - Take randomness only from the `R` you're given, so seeds stay stable.
   - Keep clear of what is already placed: use the `used` list or the `clear`/`free` functions the dressing passes.
   - If your pieces have seasonal variants, `seasonalize` handles them, so place the base names.
3. **Land the hook as a stub** that reproduces today's behaviour. Move existing code into it, so nothing changes visually until you fill it in.
4. **Add the step** to this page in call order.
5. **Check:**
   - `make qa` shows no new hits;
   - the `corner` scene looks right from all 8 yaws, by day and at dusk, on a few seeds (with and without `river`, with both `levels` values).

Adding calls to `R()` in an existing pass shifts every later random draw, so layouts change: compare a few seeds before and after.
