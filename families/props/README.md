# Props: notes for placing them

Every prop is one GLB in `export/props/`, listed in `export/kit.json` with `family: props`. Each is built by hand in `build.py` from boxes, prisms and the turned and hulled solids in `parts.py`.

## Frame and origin

- **Origin:** bottom centre, standing at y = 0. Nothing goes below the ground.
- **Facing:** loose props have no front, so turn them freely (any angle, not only 45° steps).
- **Props with a front:** carts, the barrow and the stall have `front: true`. Their front (the cart's side with its wheel, the stall's counter) faces −Z like a wall, so turn them like a wall piece.
- **Long axis:** lying barrels and sacks, carts and the barrow run along X.

## Metadata per piece

| Field | Meaning |
|---|---|
| `slot` | Always `prop_ground` |
| `size` | [width along X, height], measured from the mesh at build time |
| `footprint` | [X extent, Z extent] on the ground, also measured. Use it for spacing |
| `prop`, `state` | The prop (`barrel`) and this piece's state (`open`, `lying` ...) |
| `states` | On the first piece of each prop: every piece of that prop |
| `variant_of` | On the others: the first piece |
| `attach` | Where it may go: `wall_base`, `beside_door`, `street`, `yard`, `stall` |
| `cluster` | Groups it belongs to: `cellar`, `market`, `yard`, `well` |
| `top` | Height of a flat top another prop may stand on, 5 mm below the real top so stacked faces never meet |
| `stack.on` | The pieces this one may stand on, at their `top` |
| `fits` | For the parts of a set: the piece it goes on, at the same origin and turn |
| `set`, `note` | On the base piece of a set: which pieces go together |

## Sets (several pieces at one origin and turn)

- **Cart:** `cart_a`, plus at most one load: `cart_load_sacks_a` or `cart_load_hay_a`.
- **Stall:** `stall_frame_a`, plus one top (`stall_cloth_red_a` or `stall_cloth_blue_a`), plus at most one goods piece (`stall_goods_produce_a` or `stall_goods_pots_a`). The frame is one bay wide (2.44). The counter is at 1.0. The cloth overhangs 0.34 in front of the front posts.
- **Well:** `well_base_a`, plus either `well_frame_a` + `well_bucket_a` (an open well) or `well_cover_a` (a covered well). The winch runs along X.

## Clusters that work

- **Variety:** mix states of one prop: two closed barrels, a small keg in front, a lying barrel to the side.
- **Stacks:** stack crates two high, with a small crate or a shallow crate of produce on top.
- **Market:** shallow produce crates, baskets and pots around a stall, with an open sack of grain.
- **Yard:** a broken barrel or a broken pot, an empty bucket, a lying sack.

Give each prop a random turn and a jitter of up to 0.1, so a row doesn't look placed by grid.

## Street furniture

| Field | Meaning |
|---|---|
| `place` | Where it suits: `square_centre`, `street_edge`, `junction` |
| `lights` | Lamp posts and the forge: point lights in the glTF frame. A renderer adds them for every placed prop (kit 0.7.2+) |
| `street` | Lamp posts: how to line a street. Posts go on both sides, `spacing` apart along each side, with the far side offset by `stagger`. Each stands `setback` out from the house wall face, or `kerb_inset` in from the kerb, and keeps `clear_of` doors and corners. `lamppost_a` suits streets, `_b` lanes (turn its arm over the street), `_c` the corners of squares |
| `arms` | Signposts: unit directions of the arms, top first. Turn the post so they point down the roads that meet there |
| `hook` | Poles: the bunting and laundry anchor, 3.2 up on the pole's −Z face. Place a `bunting_*` or `laundry_line_*` (attachments) at the hook, turned toward the other pole or wall, `span` away |

Pieces with `front: true` (notice boards, pumps, the small fountain and the hitching rails) face −Z like a wall.

**Square bollards:** `bollard_square_a` (dressed stone, a domed cap), `_b` (an older, worn post) and `_c` (an old cannon set muzzle-up) each have a `chain` point on both ±X faces at 0.62. Stand them 2.5 apart round a dais, a sunken court or a fountain, or across a square's mouth, and hang `bollard_square_chain_a` between two neighbours: its origin is the midpoint at ground, the chain along X. The mooring bollards (`bollard_a/b/c`) are for quays.

## Farmyard, smithy, workshop and stall themes

| Field | Meaning |
|---|---|
| `place` | Where in a town: `farm_yard`, `near_fields`, `smithy`, `workshop` |
| `trade` | Which trade the yard belongs to: `farm`, `smith`, `wheelwright`, `carpenter`. Theme a house's yard by picking the pieces of one trade |
| `theme` | On `stall_goods_*`: `produce`, `pottery`, `fish`, `cloth`, `bread`. All stand on `stall_frame_a`'s counter, at the same origin and turn |

**Trade pieces** (`families/props/trades.py`; `trade` and `place` as above):
- **Smithy:** `forge_b` (a big forge whose stack clears a one-storey ridge) under `forge_hood_a` on a house wall (give the hood the house's style, `#<style>`, so its roof matches), `trough_quench_a`, `shoeing_frame_a` (horse_a stands in it at its origin and turn), `coal_heap_a`.
- **Sawyer:** `saw_pit_a`, `plank_stack_a/b`, `log_deck_a`, all with their long axis along X.
- **Miner:** `mine_track_l` + n × `mine_track_mid_*` + `mine_track_r` (slices; `_r` runs into `mine_adit_a`'s `track` point), `mine_cart_a/b` at a slice's origin and turn, `mine_winch_a`, `spoil_heap_a/b`.
- **Innkeeper:** `cask_stack_a/b` against an inn wall, `pergola_l` + n × `pergola_mid_*` + `pergola_r` (slices) over tavern tables.
- **Threshing:** `flail_a` at the edge of the ground family's `ground_threshing_floor_a`.

**Suggested yards:**
- **Farm:** a haystack, a coop with hens, a beehive, a woodshed against the house, and a scarecrow out in the field.
- **Smithy:** the forge against a wall, the anvil and quench tub in front of it, the tool rack and grindstone to one side.
- **Wheelwright or carpenter:** spare wheels, sawhorses, a woodshed.
- **Castle yard** (`trade: arms`, `place: castle_yard`): `trebuchet_a` with `shot_stack_a` beside it (it throws toward -Z), `pike_rack_a` and `weapon_rack_a` against a barracks, `armour_stand_*`, `training_dummy_*`, `statue_knight_a` facing the gate. `ballista_a` stands on a tower top or a curtain walk.

## Small props and life (`families/props/life.py`)

| Pieces | Place them |
|---|---|
| `torch_standing_a/b/c` | Along a path, a camp's edge or a gate's approach, 3 to 5 apart and never in a straight row; mix in the burnt-out `_c`. For a wall, `torch_sconce_*` (attachments) |
| `campfire_spit_a/b`, `brazier_b` | The spit runs along X, the crank at +X; leave 1.2 clear to sit. `brazier_b` (pedestal) in pairs at a gate or a bridge end; `brazier_a` is the yard's and the camp's |
| `goats_a`, `deer_a/b`, `donkey_a/b`, `dog_sitting_a`, `ducks_b` | Loose animals, head toward +X: any turn. Deer at a wood's edge, looking out |
| `ducks_a` | Afloat: built for water at −0.30; at height 0 on inland water they ride up to its surface (or place them at 0.14). Keep them 0.6 in from a bank |
| `horse_cart_a/b` | On a road's centre line, heading along it (+X); the origin is the middle of horse and cart |
| `scale_*`, `table_fish_a`, `rack_meat_a` | Market extras: a weighhouse or a market corner, a quay, outside a butcher's |
| `milestone_*`, `cross_roadside_*` | Front (−Z) to the road, 0.6 off its edge; crosses in a crossroads' corner |
| `tollgate_bar_a/b` + `tollgate_booth_a` | The bar's pivot post 0.2 off one road edge, the bar turned across the road (4.2 to its rest post); the booth beside the pivot post, its hatch to the road |
| `gibbet_a` | Well off the road at a crossroads or on the approach to a town, its arm over the grass |

## Market pieces (`families/props/market.py`)

Each stall kind is one piece with its own frame, canopy and goods, front (`front: true`, the customers' side) to −Z like a wall. The goods are drawn from a seed, so `_a` and `_b` of a kind, or two bays of the shambles, never carry the same things in the same places.

- **Shambles:** `stall_shambles_l` + n × `stall_shambles_mid_a/b/c` + `stall_shambles_r` (slices, module 2.5): butchers' stone benches under one boarded pent roof, hook rails under the eave. Down a market street's middle, benches to one side.
- **Stalls:** `stall_slab_a/b` (a fishmonger's tilted stone slab), `stall_bolts_a/b` (a draper), `stall_potter_a/b` (stepped staging), `stall_spice_a/b` (spices and herbs). Put the small props thread's `table_fish_a`, `rack_meat_a` and `scale_balance_a` beside them.
- **Against a house front:** `stall_lean_a` (cobbler) and `_b` (chandler), origin on the wall face at a window bay's origin, turned like the wall. Keep them off a bay with a shutter hood or a pentice.
- **Barrows and carts:** `barrow_baker_a/b`, `handcart_a/b`, long axis along X, handles to −X.
- **Clutter:** `crate_stack_a/b/c` (three or four high, against a wall), `sacks_spilled_a` (grain) and `_b` (flour), `basket_pole_a` (a basket seller's pole) and `_b` (a yoke set down).
