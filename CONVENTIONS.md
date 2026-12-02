# Kit conventions

The rules every piece in every family follows. `make check` enforces the ones a machine can check. The design reasons behind them are in [`docs/design/`](docs/design/), and the step-by-step for a new piece is in [`docs/guides/adding-a-piece.md`](docs/guides/adding-a-piece.md).

## Families

The kit is split into families. Each family has its own build script, `.blend`, export folder and metadata file, so a change to one family never touches another family's files.

| Family | Contents |
|---|---|
| `houses` | Walls, openings, corners, storeys, roofs, chimneys, shop fronts, extensions (lean-tos, porches, stairs, dormers), house styles |
| `lines` | Fences, low stone walls, hedges, town wall: span, post, corner, end, gate |
| `ground` | Path and cobble surfaces, kerbs, edges, transitions, steps, doorstep aprons |
| `props` | Loose clutter: barrels, crates, sacks, baskets, pots, buckets, carts, stall parts, a well |
| `attachments` | Things fixed to a building at a decoration point: lanterns, signs, window boxes, awnings, downpipes, ivy |
| `landmarks` | One-off structures off the bay grid: windmill, bell-cote, water wheel, barn doors, market hall parts. Walls and roofs come from `houses` |
| `vegetation` | Bushes, grass tufts, rocks, heaps (sacks, hay, logs), shrubs and trees, built from scripted shapes on our ramps |
| `figures` | People: the humanoid skeleton, heroes, foes and townsfolk in gear tiers, their held items, and the motion library ([docs/figures.md](docs/figures.md)) |
| `creatures` | Foes and beasts that aren't people, skinned with their clips: hounds, boars, slimes, wisps, minions, the undead, bosses (see "Skinned pieces") |

### What a family's build writes

A family's sources are `families/<family>/` (`build.py`, its own `draw.py` and `parts.py` if it has them, `colourways.json`, and its README). `make build FAMILY=<family>` runs them and writes only:
- `textures/<family>/`, the family's own drawings;
- `export/<family>/*.glb`, one GLB per piece, and `export/<family>/kit.json`, the family's metadata;
- `blend/<family>.blend`, the family's Blender file, for inspecting in the app.

Shared code and drawings live in `shared/` (the build library, the palette ramps and shared drawings, the check, the index merge, the quiet budget and `VERSION`) and `textures/d32/` (the shared drawings). A change there affects every family, so rebuild and check them all.

## Where pieces come from

Every piece is built from parts placed by hand in its family's build script (boxes, prisms, extrusions, beams, turned and hulled solids from `shared/kitlib.py` and `families/props/parts.py`). No mesh is imported from another kit or converted from another format. Outside kits may be studied as reference only, for sizes, module boundaries or ideas, and are credited in [`CREDITS.md`](CREDITS.md).

## Units and frame

- 1 Blender unit = 1 world unit. Exported glTF is Y up.
- A wall piece's outer face faces **−Z** in glTF (in Blender, +Y). "Left" and "right" are always as seen from outside.
- Pieces export in their own frame: no node transforms.

## Sizes

| | |
|---|---|
| Bay width | 2.50 |
| Half bay (door slices, corner arms) | 1.25 |
| Storey | **3.30** (top of the top plate; 3.90 before kit 1.0). Corner and end posts cap to 3.38. Read it, don't write it: `STOREY_GROUND` (kitlib), `STOREY.ground` (`families/houses/builders.ts`), `storeys.ground` (kit.json) |
| Upper storey | **2.80** (3.20 before kit 1.0), standing 0.20 above the lower storey on the jetty joists. `STOREY_UPPER`, `STOREY.upper`, `storeys.upper`. Wall tops: 3.30 / 6.30 / 9.10 for 1 / 2 / 3 storeys (one jetty; a third storey stands flush on the second) = `wall_top(n)` (kitlib), `wallTop(n)` (builders.ts), `storeys.wall_top` (kit.json) |
| Roof pitch | **40°** for every gable, hip and thatch roof (45° before kit 1.0; pieces renamed `roof_gable40_*`, `roof_thatch40_*`). Slab underside 0.24 above the wall-top plane at the wall line. `ROOF_PITCH`, `ROOF.pitch`, `roof.pitch`. Each roof piece in kit.json has `apex` (top of the slab at the ridge, above the wall-top plane; `roof_apex(span)` / `roofApex(span)`) and strips have `ridge_cap_top`. Porch and dormer gables are their own 45° |
| Low wall-top | **2.20** for a low range (an outshot under a catslide or a lean-to, a byre, a privy): `wall_low_*`, `storeys.low` (kit.json). Its roof stands on 2.20, 1.1 under a full storey's all along, so where it runs into a full range it is hidden under it |
| Jetty | 0.45 out on every jettied side. Upper corner arms are 1.70 (1.25 + 0.45) |
| Wall thickness | 0.30, outer face to inner face |
| Plinth | 0.48 tall: body 0.20 proud, cap 0.26 proud |
| Timber | 0.14 proud of the infill; heavy members (top plate, lintels) 0.20 |
| Sole plate | 0.45–0.65. Mid rail 1.30–1.50 (the rubble/plaster line). Top plate 3.10–3.30 |
| Hero (for scale) | about 2.4 tall |
| Footprints | multiples of 2.5. A house is its wall segments plus 1.25 at each corner |
| Depth caps | A building's **longer side** is the depth in some view (the game turns in 90° steps), so: at most **7.5** for 1–2 storeys, or **10** if the roof is broken (a cross gable or L wing, a chimney stack, a step in height). 3 storeys, halls and landmarks may run to 10 ([camera and visibility](docs/design/camera-and-visibility.md), rule 2) |
| Streets and squares | The street is a room in every view (rule 3): a town's main street is **7 cells (17.5)**, so a two-storey near row leaves 5–6 of it in view; its fronts and the square's keep **at most 2 storeys** (3 only off them). The square opens off the street, **10 × 5 cells**, a room 25 × 30 with the street. No more than a quarter of a street's length may have under 4 in view past the near row (views S and N), and a square room may be at most 40% hidden in any axis view |
| Facades | Every side is seen (rule 5): a back or end facing a road, court or yard has at least one opening per two bays and never two blank bays side by side; blank sides only against a neighbour within 2.5 or the town wall. A corner house shows a front on both streets |
| Deep spans | The **s84 and s100** roofs (strips, ends, hips, corners, firewalls, tile and thatch) are for **3 storeys, halls and landmarks** only. Two storeys stand flush under an s50 or s75 roof. (A pend house over a lane is the one exception.) |

## Origins

- **Wall pieces** (frame, infill, plinth, hole, door slice, end post): bottom centre of the outer face, at ground level.
- **Inserts** (windows, shutters): the bottom centre of the hole they fill. Exception: door leaves take their slice's origin, because a door opening spans several slices.
- **Outside corner:** the footprint's outer corner, at ground level. Its outward faces are +X and −Z; rotate it to each corner (front-right −90°, front-left 180°, back-left 90°, back-right 0°, about Y).
- **Roof pieces:** the ridge line on the wall-top plane (world y = 3.30 on one storey, `wallTop(n)` in general). Gable ends: the end wall's outer face plane.

## Holes

| Hole | Width | Height | Sill (from the bay origin) |
|---|---|---|---|
| `window` | 1.00 | 1.20 | 1.50 |
| `window_small` (glazing built in: rubble, cob, weatherboard) | 0.80 | 1.00 | 1.50 |
| `window_low` (in a low wall) | 0.60 | 0.70 | 1.10 |
| `door_low` (leaf built in) | 0.90 | 1.85 | 0.10 |
| door, two slices (L + R) | 1.43 | 2.60 | 0.15 (on the stone step) |
| each extra middle slice | +1.25 | | |

Proposed, not built yet: arched door 1.20 × 2.70 at 0.65, wide window 1.60 × 1.20 at 1.50.

## Spanning pieces: slices (kit 1.5)

A piece that spans a gap or runs along a line (an arch, a gate, an arcade, a bridge or skyway, a balustrade or railing, a banner, lantern or bunting line, a stall row, a long bench, a dock, a wall with a feature) is **built as slices**, not as one model per width: a left end, a middle that tiles, and a right end. Any width is then `l + n × mid + r`, and slices mix across variants (a worn or ruined mid between whole ends, a keystone mid at the centre, pier ends on one side and a house wall on the other). A one-piece version may stay as a convenience, but it is an **assembly** of its slices, never the only way to get the thing. The reasoning and the widths a town needs are in [`docs/design/slices.md`](docs/design/slices.md).

**The parts**, named `<set>_l`, `<set>_mid_<v>`, `<set>_r` (`gate_arch_lane_l`, `gate_arch_lane_mid_a`, `gate_arch_lane_r`; variants of an end keep the side last, `gate_arch_lane_piers_l`):

| `slice` | What | Run it covers |
|---|---|---|
| `l`, `r` | The two ends: the pier, abutment, hook or post, and the part of the span that belongs to it (the springing and haunch of an arch) | a whole number of half-modules, usually one module |
| `lr` | One end that is both: `l` as built, `r` turned 180° about Y. Only for two-sided pieces (a bridge abutment, a balustrade end) | as `l` |
| `mid` | The tileable middle. Its two seams are the same section, so any number of mids, of any variants, butt end to end | **exactly one module** |
| `key` | A mid variant for the centre of an odd count (a keystone, a crest, a banner): `l, mid…, key, …mid, r` | one module |
| `cap_l`, `cap_r` | A closer that stands **outside** the run's ends (a dressed end pier against nothing) | none: it sits on the run's end line |

**The module** is the kit's bay, 2.5, unless the family's grid says otherwise. Per family:

| Family | Module | Sets |
|---|---|---|
| houses | 2.5 (the bay) | arcades, arcaded or galleried fronts |
| lines | 2.5; 1.25 for narrow sets (stair-head arches) | lane arches, gatehouses, walls with features (the spans, posts and ends were always sliced) |
| ground | 2.5; 5.0 where a bridge's arch repeats at 5.0 | bridge spans, skyways, docks, balustrades, retaining-wall arches, waterfalls (lip, sheet, pool) |
| attachments | 2.5 along the line | banners, lantern strings, bunting, laundry, long benches |
| props, landmarks | 2.5 (one stall bay, one gallery bay) | stall rows, canopies, galleries |

**Frame and origin.** A slice runs along its own +X (left to right, as seen from outside, like a wall), outer face −Z in glTF. Its origin is **the bottom centre of its run, on the run line** (the kit's wall rule): an `l` covering 2.5 has its origin 1.25 in from its left end. So a run of width `W` that starts at `x0` places each slice at `x0 + (covered so far) + run / 2`. Pieces strung between two walls keep their strung frame: the line runs out along −Z from the anchor on the first wall, and the slices are laid along that axis (`axis` below), each slice's origin at the centre of its run at the anchor height. Seams are left open (see "Joins"): the faces at a seam only ever face a neighbour. A strung line can't sag across the whole span inside one slice, so its mids are **festoons**: each dips between its own two seams, which are at the anchor height, and a line of n mids reads as n swags hung from a taut head rope (how festoon lights and bunting are actually hung).

**Arches across several mids.** A curve can't tile by translation, so it is never a segmental piece cut to one width. Two patterns:
- **More arches, not a wider one** (arcades, viaducts, multi-span bridges, balustrades): the mid is one whole bay, its arch between half piers; two mids make a full pier. Wider means more bays.
- **One wider opening** (a lane arch, a gatehouse, a retaining-wall passage): the `l` and `r` each carry a pier and **a quarter of the arch**, from the springing to the crown, ending in half the keystone. `l + r` alone is the round arch. Each mid carries a **flat crown** at the crown's height (a jack arch of straight voussoirs, the same ring depth, the spandrel and coping above), so a wider opening is a round-shouldered arch with a level head and the clear height never changes. At `n ≥ 1` the half keystones become the shoulders; put a `key` mid at the centre of an odd count for a keystone there.

**Metadata** (per slice, in the family's kit.json):
- `slice`: one of the table above;
- `slice_set`: the set's name (the prefix: `gate_arch_lane`). Slices of one set share its section at the seams, its module and its height, so any of them mix;
- `module`: the mid's run (2.5);
- `run`: what this slice covers along the run (a mid's equals `module`; a cap's is 0);
- `axis` (only when not +X): the run's direction in the glTF frame, `[0, 0, -1]` for a strung line;
- the usual `size`, `origin`, `decor`, `layer`; decoration points belong to the slice that carries them (a lamp bracket on the pier goes on `l` and `r`).

A one-piece convenience version carries `slice_set` and `assembly`, the slices that rebuild it: `[{"piece": "gate_arch_lane_l", "at": -1.25}, {"piece": "gate_arch_lane_r", "at": 1.25}]` (`at` along its run axis from its origin; a `turn` of 180 for an `lr` used as the right end). `make check` fails a slice without `slice_set`, `module` and `run`, a mid whose run isn't its module, a set without a mid or without both ends (`l` and `r`, an `lr`, or two caps), and an assembly naming a piece outside its set. In a build script, `kitlib.shift`, `mirror_x`, `clip_x`, `slice_meta` and `assembly` help cut and describe slices.

**What isn't sliced:** a thing whose width is fixed by what it is (a well, a cart, a single door, a window, a tower), a one-off landmark that never repeats at another width, and a strung piece that is one module long. When in doubt, ask how often a town needs it at another width.

## Naming

Piece names are unique across the kit (`make index` fails on a duplicate). Each family keeps to its own prefixes:
- **houses:** `wall_`, `infill_`, `hole_`, `window_`, `door_`, `shutters_`, `plinth_`, `jetty_`, `roof_`, `chimney_`, `shopfront_`, `porch_`, `stair_`, `dormer_`, `leanto_`, `gable_` (stepped, ruined, cottage and cruck gables), `balcony_`, `oriel_`, `stain_` (plaster stains), `oven_` (a bread oven on a gable);
- **lines:** `fence_`, `lowwall_`, `drystone_wall_`, `hedge_`, `townwall_`, `gate_`;
- **ground:** `ground_`, `path_` (stepping stones too), `cobble_`, `kerb_`, `edge_`, `step_`, `apron_`, `field_` (furrows, plot edges, beds), `crop_`, `bridge_`, `dock_`, `cliff_` (sea and inland cliffs), `hill_` (hills and slopes), `scree_`, `cistern_`, `cellar_` (hatches), `rubble_` (heaps and blocks), `tide_` (rock pools), `stream_`, `river_`, `pond_`, `waterfall_` (inland water);
- **props:** the object's name (`barrel_`, `crate_`, `sack_`, `cart_`, `stall_`, `well_` ...);
- **attachments:** `lantern_`, `sign_`, `awning_`, `windowbox_`, `downpipe_`, `ivy_`, `bunting_`, `street_` (banners over a street), `flag_`, `guild_` ... (the earlier `wall_lantern_a` and `window_box_flowers_a` keep their names, and the roof decals keep `roof_patch_` and `roof_moss_`);
- **landmarks:** the structure's name (`windmill_`, `tower_`, `spire_`, `hall_`, `barn_`, `hull_`, `shed_`, `cottage_`, `standing_stone_` ...);
- **figures:** `figure_` (`figure_<look>_<tier>`, `figure_item_<look>_<item>`, `figure_anims_<look>`);
- **vegetation:** `tree_`, `bush_` (hedge clumps are `bush_hedge_*`; `hedge_` belongs to lines), `tuft_`, `rock_`, `heap_`, `grass_`, `gorse_`, `heather_`, `lily_`, `reeds_`.
- **creatures:** the kind of creature: `hound_`, `boar_`, `slime_`, `wisp_`, `mushroom_`, `minion_` (the Wraith's raised dead), `undead_`, `bogfolk_` (living humanoid foes), `bird_`, `spirit_`; a boss of a kind keeps it (`slime_bogking_a`, `mushroom_gillmother_a`), a boss of its own is `boss_` (`boss_kelvast_a`).

Within that, `family_part_variant`, lower case: `wall_frame_post_a`, `door_slice_l`, `window_grid_a`. An infill cut for a hole is `infill_<infill>__<hole>` (double underscore). Variants that change the look but not the fit are `_a`, `_b`, `_c`. Slices of a spanning piece end in `_l`, `_r`, `_mid_<v>` and `_key_<v>` (see "Spanning pieces: slices"); an end's own variants put the side last (`gate_arch_lane_piers_l`).

## Materials and textures

- Each material is named after a palette ramp. The renderer's ramps are `ink`, `skin`, `wood`, `red`, `cloth`, `blue`, `purple`, `steel`, `stone`, `dirt`, `grass`, `pine`, `gold`, `bone`, `roof`, `autumn`, `clay`, `terra`, `ochre`, `woad`, `sage`, `rose`, `sand`, `wetsand`, `moss`, `shingle`, `shallows`, `straw` and `heath`, plus the emissive slot `glow` for lamp glass and flames. Use `pine` for moss and ivy and `grass` for leaves. A second drawing on the same ramp is `stone.001`, `wood.001`, and so on. A new ramp is a change to the shared palette (`rig/src/palette.ts` and `shared/draw.py`'s `RAMPS`, kept in step by hand), so it is rare and deliberate: pieces use the ramps that exist.
- **Quiet roof ramps (kit 1.3):** `clay` and `terra` are `roof` and `red` at the same OKLab lightness and hue per step, with chroma cut to 0.03–0.06 (steps 1–3 ≤ 0.06, against 0.09–0.16 before). Roofs are the largest planes at the game camera, so they sit near plaster (0.01–0.03) and dirt (0.04–0.07) and leave saturation to fronts, doors and people (camera and visibility, rule 6). They're **role-only**: styles and district roof picks (`r=clay:tiles`) use them for the roof covering, kit albedo never snaps to them, and pieces don't name them as materials. Keep `roof` and `red` for brick, pots, shutters and cloth.
- **Quiet plaster ramps (kit 1.4):** `ochre`, `woad`, `sage` and `rose` are `gold`, `blue`, `cloth` and `red` at the same OKLab lightness and hue per step, chroma capped at 0.045–0.065 (steps 2–3 were 0.09–0.16). Role-only, like `clay` and `terra`: for the plaster role through a swatch (`p=ochre:plaster3`), never snapped to, not named as piece materials. The plaster drawings also exist on the full ramps (`gold`, `blue`, `pine`, `red`, `cloth`), for one accent house rather than a street.
- **Terrain ramps (kit 1.7):** `sand` (pale, warm; body 3), `wetsand` (darker, cooler; body 2, step 4 a cool sheen for the swash only), `moss` (yellow-green, quieter than `grass`), `shingle` (cool grey-brown, apart from `stone`), `shallows` (turquoise water over sand), `straw` (dry grass, straw gold with olive shadows) and `heath` (heather's dull brown-purple mat; step 4 the bloom, for flecks). For natural ground (a heightfield and its sea) and for kit drawings of those materials. Each is at least 0.042 mean OKLab ΔE per step from every older ramp. Kit albedo never snaps to them (`TERRAIN` in `rig/src/palette.ts`): a drawing on one names its material after it (`sand.2xx`), and a colourway may send a material onto one. On natural ground `moss` replaces "use `pine` for moss".
- **Roof drawings** (tiles, tiles_dark, slate, shingle; `roof_quiet` in shared/draw.py): at most 8% of texels off the body step, only one step either side, and no mark that repeats at the 2.5 strip period. The thatches already meet it. Roof patch and moss decals: at most one per four ridge pieces a house.
- In house pieces the material name is also the surface **role** a style restyles: `wood` timber, `wood.001` door planks, `bone` plaster, `stone` rubble, `stone.001` plinth, `roof` the roof covering, `blue` and `red` the open and closed shutters. Other families don't use styles, so for them the name is just the ramp.
- Shared drawings live in `textures/d32/`. A family's own drawings live in `textures/<family>/`, drawn with the helpers in `shared/draw.py` (`Canvas`, `save`, `png`, `RAMPS`). Register one in the family's build with `MATS['wood.301'] = '<family>/<file>'`. To avoid clashing in a merged scene, a family numbers its own drawings in a range: lines `.1xx`, ground `.2xx`, props `.3xx`, attachments `.4xx`, vegetation `.5xx`, landmarks `.6xx`, figures `.7xx`, creatures `.8xx`.
- Textures are drawn in the ramp's own five colours (step 0 dark to 4 light), one 64 px tile per 2 × 2 units: **32 texels per unit**, sampled nearest with no mipmaps.
- UVs are world-scale. Walls are planar by face, with wood grain along each member's long axis. Roofs are laid along the slope, at true length.
- Features that must survive the camera's vertical squash (0.85 at 32°) are 2 texels tall or run horizontally.

## Quiet budget (kit 1.4)

Large surfaces stay quiet so facades, doors and the street carry the eye ([style guide](docs/design/style-guide.md); camera and visibility, rule 6). A **large surface** is any drawing that covers walls, roofs, ground, fields or hedges: in a generated town at the kit camera these are over 90% of the frame. `shared/quiet.py` finds them itself: a drawing a houses, lines or ground piece lays over 4 square units or more (read from the exported GLBs), plus the style drawings, which are chosen at run time and listed in `LARGE`. Door planks and window glass are openings and never count. Measured on the drawing's ramp steps, before colouring:

| | Large surfaces | Roofs (kit 1.3, unchanged) |
|---|---|---|
| Texels off the body step | ≤ 25% | ≤ 8% |
| Lighter than the body | ≤ 10% | one step only |
| Two or more steps from the body | ≤ 6%, joints and gaps only | none |
| Luma sd (0–255, coloured) | ≤ 22 | — |
| Marks lining up | no row, column or diagonal (mod the tile) with over 8× the average row's marks, once off-step is 10% or more | nothing repeats at the 2.5 strip period |

- **Light marks are the loud ones.** At 34 px per unit a lighter texel on a mid surface reads as a fleck; a dark joint reads as texture. Spend the budget on joints, keep light marks few, and make them whole elements (a sett, a board edge), never single fixed texels.
- **Nothing fixed per tile that the eye can count.** A light element drawn into a tile repeats every 2 or 2.5 units and reads as a regular pattern down a street. Put it in a variant (`_b`, `_c`), not in the tile most placements use.
- **Wear is polish, not paint.** Worn paving keeps the same setts and joints; at most a few setts a step lighter. A track drawn a step lighter throughout reads as a road marking.
- Materials whose joints are the material (brick, boards, herringbone paving) are judged on light and two-step marks only.
- Doors, shutters, awnings, signs and props are not large surfaces: contrast belongs there.
- **Natural ground** (a heightfield, not drawings) is held to the same caps measured on the render, plus a floor (marks are at least 4% of grass, straw and moss bodies, so open ground isn't a flat fill) and a quarter-unit minimum mark.
- **Bright clumps that repeat across natural ground** (heather, gorse, thrift, larkspur, flower tufts) take their `quiet` colourway; the as-built `bloom` goes in grouped patches.

`python3 shared/quiet.py` prints every drawing's numbers; `make check` fails a large-surface drawing over the budget.

## Categories

How pieces are sorted for browsing (the gallery's sidebar, any tool's picker), across families: groups of categories in `shared/categories.json`, each category a list of rules (name globs, `slot:`, `family:`, `<field>=<value>`, `has:<field>`, with `except`). A piece is in every category that names it, so a ruined gable is in Ruins and in Chimneys & gables. `make index` writes each piece's list as `categories` in `export/kit.json`, and fails if a piece is in none or a rule matches nothing: a new piece that no rule covers needs a rule. Categories aren't part of a piece's render fingerprint (`rig/render/plan.ts`), so re-sorting renders nothing.

## Colourways

A **colourway** is a named recolouring of one piece: a map from its materials to other ramps, applied by the renderer at load. There's still one GLB per piece and no new drawings, so colourways cost nothing to add. Use them for what a town repeats: carts, barrels and crates, stall cloths, awnings, flags, bunting, laundry, signs, doors, shutters, boats, fences, hedges, animals, flowers and leaves. Leave alone pieces whose colour is the point (stone, roofs, walls; houses vary by style).

- **Where:** `families/<family>/colourways.json`, a list of groups. Each group has `pieces` (names or `fnmatch` globs within the family) and `colourways`. They're kept outside the family's build so that adding one needs no Blender run. `make index` copies each group's list onto its pieces in `export/kit.json` as `colourways`, and fails if a group matches nothing or a piece is in two groups.
- **Shape:** `"colourways": [{"name": "oak", "ramps": {}}, {"name": "tarred", "ramps": {"wood": "ink"}}, {"name": "painted-blue", "ramps": {"wood": "blue", "wood.001": "red"}, "note": "…"}]`.
  - The first is the piece as built, with no ramps. Its name is what a swatch for it says ("oak", "red", "summer").
  - Names are lower case and unique per piece. Reuse the usual words: `weathered` (→ `dirt`), `silvered` (→ `stone`), `tarred` (→ `ink`), `whitewashed` (→ `bone`), `painted-<colour>`, a colour name for cloth, and `dark`, `turning` and `yellowing` for leaves.
  - A key is either a material name (`wood.001`, that material only) or a bare ramp (`wood`, every material on that ramp: `wood`, `wood.001`, `wood.303` …). An exact name wins over the bare ramp.
  - A value is any palette ramp except `glow`. Don't send a piece onto `roof`; that ramp belongs to roofs.
- **How it renders:** each texel of the drawing is re-inked at the same step of the new ramp (step 0 → 0 … 4 → 4). Drawings are value maps, so detail and shading survive.
- **Limits:**
  - Ramps differ in range. `ink` is dark from end to end, so a tarred piece reads as a silhouette, and `bone` is light, so a bone piece is pale. Look at every colourway in the preview before declaring one.
  - A colourway recolours a whole material. If two parts share one (a cart's body and wheels are both `wood`), they change together. Split the material in the build to paint them apart.
  - Emissive (`glow`) parts never change.
- **Asking for one:** the asset key `own:<piece>!<colourway>` (after any `@set` and `#style…`), or `c: '<colourway>'` on a scene `Prop`. An ad-hoc remap is the same with pairs: `own:cart_a!wood=blue,wood.001=red`. In a styled house piece the colourway applies after the style. See [`rig/README.md`](rig/README.md).
- **Checks:** `make check` fails if the first colourway has ramps, if names repeat, if a key is none of the piece's materials or ramps, or if a value isn't a ramp.

## Joins

- Every face points outward (`make check` measures the signed volume).
- Neighbouring pieces never share a coplanar face. Stop one inside the other (the infill stops at 3.26, inside the 3.30 plate), or offset it by 1 cm.
- Faces where two pieces join are left open (no caps) when they would only ever face each other.
- All pieces of one building share one outline id in the renderer (or are merged into one mesh), so joins between pieces are not outlined.

## Decoration points (settled)

The names a generator and the attachments family can rely on. Each has an `at` [x, y, z] in the piece's exported frame and a unit `facing` vector.

| Name | On | Meaning |
|---|---|---|
| `wall_base` | `plinth_rubble_a` | Foot of a wall bay, on the plinth cap: barrels, crates, plants, ivy roots |
| `under_window` | `hole_window`, `hole_window_u`, `dormer_gable_a` | The window hole's bottom centre on the outer face: the sill line, at 1.50 on the ground storey, 1.00 upstairs and 1.65 in a dormer. It's the same point as the window insert's origin, so a window box is placed at it directly. (Before kit 0.5 it sat 0.20 lower on the timber face.) |
| `beside_window_l` / `_r` | `hole_window` | Either side of the window, at sill height: shutter hooks, small signs |
| `beside_door` | `door_slice_l` / `_r`, `shopfront_bay_a` | Ground beside a door: barrels, a boot scraper, a broom |
| `over_door_lamp` | `door_slice_l` / `_r` | Lantern height beside a door |
| `over_shop` | `shopfront_bay_a` | Awning or sign over the shop opening |
| `corner_base` | `wall_corner_out_a` | Foot of the corner: a downpipe or rain barrel, facing out diagonally |
| `roof_edge`, `ridge` | roof strips | Eave line (gutters, icicles, birds) and ridge (weathervane, birds) |
| `under_eave` | every roof strip (tile and thatch), front and back; the eave-less strip at the back only | On the plaster just under the top plate, at the strip's centre, which is a bay centre: bird boxes, swallows' nests, a dovecote hung on the wall |
| `gable_apex` | every gable end (`*_end`) | On the gable face above the collar, facing out of the gable: a dovecote, an owl hole, a date stone |
| `smoke` | `chimney_stone_ridge_a` | Chimney pots |

Attachment pieces name the points they fit in `attach` (for example `['beside_door', 'wall']`), and their own origin is the mounting point on the wall face, facing out like a wall piece.

## Metadata (`export/<family>/kit.json`, merged into `export/kit.json`)

Each family's build writes its own `export/<family>/kit.json`. `make index` merges them into `export/kit.json`, which is generated and not committed, adding `family` and `path` to every piece. The shared fields (`units`, `holes`, `roles`, `styles` and so on) come from the houses family.

Per piece:
- `slot`
- `size` [width, height]
- `hole` (the hole it has) or `fits` (the hole or piece it fills)
- `open` (sides that join a neighbour)
- `origin` notes for exceptions
- `decor`: decoration points, each with a `name`, `at` [x, y, z] in the exported frame and a unit `facing` vector
- `lights`: light points, for props that give light
- `layer` (every piece, since kit 1.3): which part of a building or thing the piece is, so a renderer or bake can cut away or fade one building's upper storeys and roof, a tree's crown or a stall's cloth, without guessing from heights and names (camera and visibility, rule 4). `make check` fails a piece without one.

  | `layer` | Pieces |
  |---|---|
  | `ground` | The plinth, ground-storey walls, doors, windows and shutters, shopfronts, ground stains; the attachments at ground-storey points (signs, lanterns, awnings, window boxes, ivy, climbers, benches); props, bushes, rocks, heaps; fences, hedges, low walls; every ground-family piece, flat ones included |
  | `upper` | The `_u` walls, infills, braces, corners and stains, `hole_window_u`, `door_upper_a`, jetties; laundry lines and bunting (strung between upper storeys) |
  | `roof` | Roof strips, ends, hips, corners and firewalls; chimneys; dormers; the bell-cote and ridge cross, spire, tower cap, windmill cap and sails; attachments at roof points (`under_eave`, `ridge`, `roof_edge`, `gable_apex`: bird boxes, dovecotes, weathervanes, ridge birds, roof moss and patches) |
  | `crown` | A canopy over the ground that comes away on its own: the stall cloths |
  | `whole` | One piece spanning the layers, cut or faded as a unit: lean-tos, porches, the outside stair, the town wall's spans, posts, towers and gatehouses, the church tower, the windmill's tower and stage, the inn gallery, the lychgate, the covered bridge, the well canopy, woodsheds, downpipes, and the trees (with a `fade_box`) |

  The piece's `layer` is where it's built to go. **A placement can override it**, and whatever places pieces writes it on the placed prop (`Prop.layer`): the house builders tag every prop of an upper storey's wall run `upper` (window inserts and shutters are shared with the ground storey), and `decorate()` tags each attachment it mounts above the ground storey with its decoration point's layer (`kitlib.POINT_LAYER`: `under_eave`, `ridge`, `roof_edge`, `gable_apex` → `roof`; `under_window` on `hole_window_u` → `upper`, on a dormer → `roof`). At the ground storey's points the piece's own layer holds (a downpipe stays `whole`). Keep a building's pieces in one group `g`, so a renderer can cut `upper` + `roof` (+ `crown`) of one group.

  Each family's build sets it in a `layer(name, meta, lo, hi)` function passed to `kitlib.run(..., layer=layer)`.
- `occludes: true` (attachments, ground, landmarks, props): the piece can hide a standing hero (top ≥ 2.4, `kitlib.HERO`, and 1.5 or wider), so a game fades it like a tree. Written by `kitlib.run(..., occluders=True)` from the GLB's bounds; houses and lines pieces are cut by `layer` instead, and trees use `fade_box`.
- `fade_box` (trees): `[x0, y0, z0, x1, y1, z1]` in the glTF frame, the crown above the sway pivot (the same box as `sway.box`); fade what's inside it to show what's under the tree.
- `sway` / `loop`: ambient motion (see Motion below)
- `colourways`: named recolourings (see Colourways), merged in from `families/<family>/colourways.json`
- `categories`: the ids of the categories the piece is browsed under (see Categories), from `shared/categories.json`
- `slice`, `slice_set`, `module`, `run`, `axis` (slices) and `assembly` (a one-piece version made of slices): see "Spanning pieces: slices"
- `in_water`: whether the piece stands in open water: see "Pieces in water"
- `water`: the water a piece carries (streams, rivers, ponds), and `ends`, its mouths: see "Inland water"
- `water_surface`: a number, the height of a water surface the piece has (inland pieces, or a pool that paints its own water in its mesh); never put it in `water`, which is only a list of regions
- `lawn_cut`: the lawn a land piece replaces with its own turf: see "Land"

The top level carries `kit_version`, `holes`, `units`, the shared numbers and `categories` (the groups and their categories, in order).

### Metadata generators read

Pieces carry what a generator needs to place them without a hand-written table: `slot`, `size`, `hole`/`fits`, `open`, `attach`, `decor` points, `layer`, the slice fields and `colourways`. A generator should read these from a pinned `releases/kit-<version>.json` (or from `export/kit.json` after `make index`), never from piece names alone. Each family's README lists its own extra fields.

## Motion (`sway` / `loop`)

A piece moves if its kit.json entry has `sway` (wind) and/or `loop` (creatures, water). The kit only describes the motion; a renderer plays it (in this repo, `rig/src/anim.ts`). Each is a spec or a list of specs in the piece's glTF frame:
`{ kind, pivot: [x, y, z], axis: [x, y, z] | 'wind', amp, freq (Hz), box?: [x0, y0, z0, x1, y1, z1] }`.
With a `box`, only the triangles whose centre lies in it move, so give each bird, head or pad its own box. One spec per box: a part claimed by one spec can't be moved by another. Without a box, the whole piece moves. Everything steps on an 8 Hz clock and moves by whole pixels or quarter-amplitude angles, so the pixel filter never shimmers. `make check` fails an unknown kind. The rig's `?nomotion` stills everything.

| kind | What moves | Fields |
|---|---|---|
| `sway` (default), `flutter` | Wind: turns about `axis`, flutter quicker | `amp` degrees |
| `lean` | A tree crown slides downwind by whole pixels without turning | `amp` pixels |
| `flick` | A tail: still, then a quick flick now and then | `amp` degrees |
| `peck` | A bird's head down and up | `amp` degrees, `axis` across the bird |
| `shift` | A slow nod: a horse's or sheep's head, a rabbit sitting up | `amp` degrees |
| `hop` | A small bird hops and may land facing another way | `amp` degrees per turn step |
| `vane` | Swings to a new heading now and then | `amp` degrees |
| `flock` | **The whole piece** flies up and away, stays gone, comes back. Only for a piece that is nothing but the birds (`pigeons_a`); never on one with a rock or a post | `freq` |
| `flyoff` (1.6.0) | **One bird** (its `box`) crouches, flies off along its heading with its wings beating, stays away, then flies in from behind and lands where it stood | `dir` [x, z] its heading in glTF (default +X); `away` seconds gone (default 6); `freq` how often it may go; `chance` of going each time (default 0.6); `amp` wingbeat rock in degrees (`gulls_a`, `pigeons_a`) |
| `pour` (1.8.0) | Falling water: the part in `box` slides along `dir` (glTF, default straight down) at `speed` units a second by whole pixels and jumps back every `period` units. Its marks repeat every `period` along `dir`, so the jump never shows, and every instance runs in step, so stacked waterfall sheets join | `dir`, `speed`, `period`, `box` |
| `bob` (1.6.0) | A floating thing rises up to `amp` whole art pixels (default 1) and settles back, slowly. It never sinks below where it rests, so a pad on the surface stays out of the water. Each instance and each boxed part has its own phase | `amp` pixels, `freq` about 0.1–0.2. Without a box the whole piece bobs (boats at moorings); give a set (`boat_canopy_a` and `_cloth_a`) the same spec and spot, and its parts move as one. With a box per pad, each pad bobs on its own (lily pads) |

Anything that sits on the water surface (built for y −0.30, `attach: ['water']`) and floats should `bob`. On inland water (−0.16) a floating piece placed at height 0 rides up to the surface (`rig/src/water.ts` `floatOn`). Things stuck fast in the water don't bob: reeds, posts, bank and weir pieces, wrecks in the mud. `flotsam_a` stays still too: it lies washed up against the landing stones, not afloat.

### Pieces in water

A piece that stands in the sea, a harbour or a pond, with water round it on every side, is built in the harbour frame: y 0 is ground level and the water surface is at y −0.30 (the bed at −0.60). A preview or thumbnail should stage such a piece in water (the rig's `rig/src/water.ts` draws a wide sheet at −0.30 in its frame), so what's under the surface is hidden as in the game; on a bare stage a reef reads as stone mushrooms.

- **Which pieces:** `in_water: true` in kit.json, or else `attach: ['water']` (ships, boats, lily pads, water reeds, rocks and reefs in the water). Set `in_water: true` on what stands in water without that attach point (piers, dock spans, posts and dolphins, the dock boats), in the family's `meta()`.
- **`in_water: false`** turns it off for a piece with `attach: ['water']` that doesn't stand in the water itself but on something that does: a ship's rig or deck cargo, a boat's canopy cloth. Alone they're staged dry.
- Not for pieces with land on one side (banks, quays, shores, fords, weirs, `dock_abutment_a`): one sheet of water across the whole stage would drown their land side. Nor for what lies under the surface (`tide_weed_bed_*`): the water is opaque, so it would be hidden.

### Inland water (kit 1.8)

Streams, rivers, ponds and waterfalls (`stream_*`, `river_*`, `pond_*`, `waterfall_*` in ground) are shaped pieces, blocks of whole cells whose banks are curves through hand-placed points, not tiles: a stream that is a row of identical cells reads as a road. They carry their own water.

- **`water`:** a list of regions in the piece's glTF frame, each `{ poly: [[x, z], …], y, flow?, inland, depth? }`. `y` is the surface relative to the piece's origin; `flow` is `[x, z]`, the current times its speed in units a second (still water has none); `depth` (0–1) is how deep it looks (a ford 0.1, a stream 0.25, a pond 0.7, a plunge pool 1). A renderer places each region with its piece (turned, mirrored, raised with it) and cuts the lawn round it, including a raised level's lawn when the water lies on one (`rig/src/water.ts`, `pieceWater`). A scene draws no outline for them.
- **Level:** inland water sits at **−0.16**, just under the lawn (the lawn's shader is at −0.08), so a bank is a thin earth lip under a turf edge, or stacked boulders where a piece wants rock. Rivers, streams, ponds, moats and mill races are inland water, and the bank set (`edge_bank_*`), the weir and the mill race are built for it (kit 1.8); a scene or a generator draws an inland region with `inland()` from `gen/water.ts`. The sea and harbours stay at −0.30.
- **Look:** `inland` regions are drawn on the `shallows` ramp in layers by distance to the shore: depth in hard ragged steps (lighter at the edge, darker toward the middle, sooner and to a darker core for deeper water), the near side a step lighter, a dark band under the far bank (its reflection; the far bank is worked out from the camera's yaw), a light rim at the waterline, lapping dashes. One distance field covers all inland water in a scene, so the bands run across the joins between pieces. Pieces don't paint any of this.
- **Mouths (`ends`):** each `{ at, facing, width }`. A stream mouth is **1.25** wide, centred on a cell edge; a river mouth is **5.0**, centred on a grid line. Within 0.5 of a stream mouth (1.0 of a river's) the banks run straight and square to the edge, so two pieces meet without a kink. Lay the next piece so its mouth meets the last one's, turned or mirrored (scale x −1).
- **Flow when turned or mirrored:** a region's `flow` turns and mirrors with its piece. A piece that reads both ways (a fork and a confluence) comes as two pieces with the same banks.
- **Ponds of any shape:** `pond_shape_*` are whole ponds. For a pond from a cell map, draw its region `{ rect or poly, y: -0.16, inland: true, depth: 0.7 }` and edge it with `pond_edge_*` and `pond_corner_*` (the edge frame, water on +Z).
- **Waterfalls** are slices in width (`l`, `mid`, `r`, module 2.5, so a 5.0 river's fall is `l + mid + r`) and in height (one `waterfall_sheet_*` per 1.20 of drop: one for `edge_rock_h12_*` or `edge_cliff_*`, two for `cliff_sea_h24_*`). The lip sits on the upper level at the upper reach's mouth, the pool at the lower reach's.

### Levels: a map's ground on the cell grid

A map's ground is levels on the 2.5 cell grid, **1.20** apart: a scene's `terrain` (`rig/src/terrain.ts`), one character per cell, level n at n × 1.20. Why 1.20, what reads at the game camera and what the renderer draws instead of pieces: [levels](docs/design/levels.md).

- **Drops are whole levels.** A piece that carries the ground from one level to another (slots `ground_edge`, `ground_edge_corner`, `ground_step`, `foundation`, `foundation_corner`, `line_footing`, `line_span`) has a `rise` that is a whole number of 1.20 levels: h12, h24, h36. Rises under a level stay inside one: kerbs and a dais (0.45), banks and slopes (0.60), a perron (0.90). Quays (`edge: quay_h18`, 1.50 over the ground, 1.80 over still water) are the one exception. `make check` fails on any other; the merged `export/kit.json` carries `levels.step`.
- **The grid:** `rows` from min z to max z, `'0'..'9'`; `faces`, the same shape, says what each cell's drops to lower neighbours are: `w` the rig's masonry (a rubble face with a dressed course under every level line and a coping on the crest), `-` a kit piece stands on that edge, `x` a stair or ramp cell (no lawn; its neighbours' drops go to the level below it). Without `faces` every drop is `-`. `rim` is what the grid's outer edge shows (`s` an earth section, `w` masonry); `haze` the post pass's height haze (about 0.025 per level; 0 or absent is none).
- **Pieces where there's a silhouette or people walk; the rig for plain masonry.** Rock, earth and sea cliffs, slopes, quays, stairs, ramps, arches, buttresses and falls are kit pieces. Plain retaining runs, the walls of pits and stair notches, and foundations under a building on a brink are the grid's `w`, so they need no piece at any height or corner. A foundation with an opening (a window, an undercroft door, a cart arch) is a `plinth_found_*` piece.
- **Where edges meet:** a cliff stops against masonry on `cliff_*_wall_end_a` (a dressed pier at its end), and an h12 cliff gives way to a slope on `cliff_*_h12_slope_end_a`; mirror either (scale x -1) for the other side. Along a wall, a cart ramp is `path_ramp_along_h12_*`, and flights climb past a level on `step_flight8_along_plinth_a` and stacked `step_landing_a`.
- **On the grid:** an edge piece stands on its edge line; one spanning an odd number of cells has its origin on a cell centre, an even number on a cell line (`cliff_rock_h24_ramp_a`, 4 cells). A stair that climbs into a cell (`step_flight8_in_a`, `_in_tall_a`) makes that cell `x`.
- **Brinks:** every drop over 1.20 that people walk beside has a parapet, a fence or a hedge on its brink, so the drop reads when the camera looks down it. Nothing that must be reached stands within 1.6 × (the drop + the height of what stands on its brink) of a drop's foot, unless it can be reached some other way: from that side it is hidden.
- **Placing:** a prop's `y` is its cell's height, `heightAt(terrain, x, z)`; `groundOfTerrain(terrain)` is a ground function for `onGround()` (`families/houses/slopes.ts`). Scenes may still give raised `levels` as rects; the grid replaces them.

### Land: inland cliffs, slopes and hills (kit 1.8)

Inland cliffs (`cliff_rock_*`, `cliff_earth_*`), slopes (`hill_slope_*`), hills (`hill_*`) and scree (`scree_*`) in ground are shaped like inland water: an outline or a crest is a curve through hand-placed points that swings across the grid, a piece spans several cells, and pieces join only at fixed ends.

- **Calm.** Cliffs are broad tiers of rock or earth with few joints, a plant on a ledge now and then; hills are smooth turf with a few stones. They sit behind everything else in a scene, so they stay quiet.
- **Cliffs and slopes are a level's edge.** The high ground is a raised level (a scene's `terrain` grid, or `levels`) at the piece's `rise` (1.20, 2.40, 3.60); the piece stands in the edge frame (the edge line along X at the lower ground, the level on +Z, the face toward -Z). Its crest swings up to about 0.9 out and back across the line, and is straight on the line for the last 0.75 at each end, with the face's foot 0.30 out (a slope's fall 1.6 out), so any two pieces of one height and kind join, and an h12 cliff meets `edge_rock_h12_*` and `edge_cliff_*` spans. Reaches are 3 cells, spans 1, corners have legs of 2.5 on both edge lines (the edge corners' frame).
- **`lawn_cut`:** a list of regions `{ poly: [[x, z], …], y }` in the piece's glTF frame, `y` over its origin. A piece's own turf top sits 0.11 under the level's height, just under the lawn (at -0.08 over a level); where its crest swings back behind the edge line the level's lawn would hang over the drop, so a renderer cuts `lawn_cut` out of whichever lawn lies at that height (the ground's, or a level's), as it cuts water (`rig/src/water.ts`, `pieceLawnCuts`).
- **Hills** stand on any lawn or level and take its height (place them at the level's `y`). Their heightfield dips under the lawn toward the footprint's edge, so the lawn draws the hill's outline where the two cross: a soft contour, never the footprint. kit.json `size[1]` is the summit's height.
- **Details:** a cave mouth (dark inside, no interior), a shelf along an h36 face, a seam of ivy and cart ramps are cliff pieces of their own, joining as the rest.

## Skinned pieces (creatures, figures)

Characters and creatures are skinned: one GLB holds an armature, the mesh skinned to it and its clips.

- **Frame:** feet (or the underside) on the ground at the origin, **facing +Z in glTF**, Y up. The armature node is named `rig` in every GLB, so a game's animation tracks bind by the same paths. Its joints carry the rest pose; `make check` lets a skin's joints (and the armature node over them) have transforms, and no other node.
- **Clips** are glTF animations named as the figures family names them (rig48's): `idle`, `fidget`, `walk`, `run`, `attack`, `cast`, `channel`, `release`, `hurt`, `dead`, `corpse` (dead's last pose, held), plus a piece's own (`spawn`, `split`, `slam` ...). Every clip keys every bone at its start and end, so no clip leaves a bone where the last one put it. kit.json: `clips: {name: {dur, loop, beats?: {impact | release: seconds}, speed?}}`; `speed` is the ground speed (units a second) a locomotion clip is drawn for.
- **Fields:** `slot` (`creature`, `figure` ...), `skeleton` (pieces of one skeleton share bone names), `bones`, `height`, `radius`, `facing`, and for creatures `foes`, the game's creature ids it draws. `layer: whole`.
- **Materials:** palette ramps as everywhere; a creature samples a five-texel step strip per ramp (`textures/creatures/steps_<ramp>.png`), so it is one material per ramp with value blocks, plus `glow`.

### Figures

The figures family ([docs/figures.md](docs/figures.md)) is the humanoid side. What it adds:
- **Frame:** feet at the origin, facing **+Z** in glTF, Y up; a hero 2.4 tall. Every armature object is named `rig`, and its joints are the humanoid skeleton's bones by name (`kit.json` top level `skeleton`). The joint nodes, and the armature node over them, carry the rest pose; every other node still exports in its own frame.
- **One material:** `palette`, an atlas with a 4 × 4 px cell per ramp step (`textures/figures/palette.png`), so a figure is one draw; `glow` for what shines. `make check` allows `palette` on `figure*` slots only. The class ramps (`vanguard` … `ebbkeeper`) are figure ramps: carried by name, never snapped to.
- **Items** are separate pieces built in the frame of the socket they hang from, parented to its joint with no offset.
- **Motion** is actions on the skeleton in `figure_anims_*` pieces (not `sway`/`loop`): rotations on every bone, locations on `root`, `hips` and `socket_shield`, so any humanoid plays any clip. A library's kit.json `clips` gives each clip's `dur`, `loop`, `beats` (`impact`, `release`), `frames`, `speed` and `root_motion`.
- **Designs** come from new-game's rig48 through a committed snapshot (`families/figures/rig48_clips.json`, `tools/figures/dump_rig48.ts`); the build reads only the snapshot.

## Versioning

`kit_version` is semver, kept in `shared/VERSION`. Changes are written in plain words in `CHANGELOG.md` under `## Unreleased`, and gathered under the version number at a release.

- **Breaking (major):** a renamed or removed piece, a moved origin, a changed hole size, a changed bay, storey or wall thickness, a changed metadata field meaning, or a renamed material ramp.
- **Minor:** a new piece, a new variant, a new decoration point, or a new metadata field.
- **Patch:** a redrawn texture or reshaped detail that keeps every size, origin and fit.

Before 1.0.0 the kit is still being found, so breaking changes bump the minor version.
