# Wishlist: what to build next

These are pieces we want but haven't built, grouped by theme. Each group lists what to make, what we already have nearby, and which reference pack gave the idea. The packs are **visual reference only**. Nothing from them is imported, traced or converted ([CONVENTIONS](../../CONVENTIONS.md), "Where pieces come from"). Every piece is built by hand, in our sizes and on our ramps.

Priority: **P1** fills a hole a town or its surroundings notices now, **P2** adds range to something we have, and **P3** is a new direction that needs a decision first.

## Reference packs

| Pack | Kind | What to study it for |
|---|---|---|
| [Winlu Fantasy Tileset: Exterior](https://winlu.itch.io/winlu-fantasy-tileset-exterior) | 48 px pixel tiles | Castle walls and spiked tower roofs, watermill, waterfalls, ponds, forests, stumps, torches, knight statues, snow and ruined variants |
| [Winlu Fantasy Tileset: Interior](https://winlu.itch.io/winlu-fantasy-tileset-interior) | 48 px pixel tiles | Which rooms a town needs (tavern, smithy, library, chapel, cellar, throne room) and the furniture that tells them apart |
| [Winlu Fantasy Tileset: Dungeon](https://winlu.itch.io/winlu-fantasy-tileset-dungeon) | 48 px pixel tiles | Caves, crystal caves, mines with tracks and carts, sewers, tombs, traps, secret doors |
| [KayKit Medieval Hexagon](https://kaylousberg.itch.io/kaykit-medieval-hexagon) | Low-poly 3D, CC0 | A settlement's building list (barracks, archery range, lumbermill, mine, market), hills and mountains, clouds, team colours |
| [KayKit Dungeon Pack](https://kaylousberg.itch.io/kaykit-dungeon-pack) | Low-poly 3D, CC0 | Module boundaries for floors, walls, ceilings and stairs; a modular bar; tavern furniture |
| [Grasslands: Era of Fantasy](https://aamatniekss.itch.io/grasslands-era-of-fantasy-pixelart-asset-pack) | 16 px pixel tiles | How grass, dirt, sand and beach meet; cliffs of several heights; waterfalls that tile; rocks in water; a giant tree |

Add a pack to [CREDITS](../../CREDITS.md) under "Kits studied as reference" when a piece is actually built from studying it.

## 1. Trees and woodland (P1)

Apart from Scots pines and tub trees, the kit has no trees. These are the largest missing shapes in any scene outside the walls. [Trees](trees.md) is the brief: a crown is one mass, branches are real, and each season is its own build.

- Broadleaf trees: oak, beech, birch, willow, ash, alder by water, each with a seasonal build.
- Fruit trees for orchards (apple, pear) with spring blossom. A pollarded willow for riverbanks.
- A dead or lightning-struck tree, and a giant old tree as a landmark, which could have a hollow, roots over a rock, or a shrine at its foot.
- Stumps (fresh-cut, old and mossy, with an axe in one), a log pile, and fallen trunks longer than `log_fallen_*`.
- Forest-floor ground: leaf litter, roots crossing a path, and a woodland edge with bracken.
- A woodland clearing recipe.

## 2. Water (P1)

We have quays, docks, banks, a weir and a millrace, but no pieces for moving inland water.

- River slices: a bank on both sides, a straight, a bend, a fork, and a meeting with the sea.
- A stream a quarter-cell wide, with stepping stones (`path_stepstones_*` exists), small falls and a culvert.
- Waterfalls that tile in width and height, like the Grasslands pack: a lip, a falling sheet, a plunge pool and spray. These need the cliff heights to match `edge_cliff_*` and `cliff_sea_h24_*`.
- A pond with an edge set and a corner set. Lily pads and reeds exist.
- A watermill house built on the existing `waterwheel_a` and millrace, as a landmark and a recipe.
- A ford with a timber footbridge beside it, a mill pond sluice, and a wash place with steps down to the water.

## 3. Hills, cliffs and mountains (P2)

- Inland cliffs at more heights (h12, h24, h36) for grass and dirt, as Grasslands does with cliffs of adjustable height. These should line up with `edge_rock_h12_*` and `edge_retain_*`.
- A ramp or cut path up a cliff, and cliff-face details: a cave mouth, a ledge, a seam of ivy (`ivy_*` exists for walls).
- Distant hills and mountains as backdrop pieces, and a scree slope. KayKit Hexagon's hills and mountains are the scale reference.
- Clouds and mist banks as optional set dressing.

## 4. Castle and defences (P2)

The town wall, gates and towers exist. A keep and its yard are missing.

- A keep or donjon: a square tower in storeys with a parapet and a machicolation slice.
- Round and square towers with a conical or spiked roof cap (Winlu exterior). Arrow-slit wall slices and crenellations as slices, following [slices](slices.md).
- A curtain wall walk with a hoarding (the timber gallery on top), and a barbican.
- A portcullis, raised and lowered, to fit `gate_townwall_*`.
- Yard pieces: a barracks (KayKit Hexagon), an archery range (`archery_butt_*` exists), a stable block, a well and a smithy.
- Siege and guard props: a ballista, a trebuchet, a stack of stone shot, a guard box and a pike rack.
- Knight or armoured statues on a plinth, beside `statue_*`.

## 5. Settlement buildings (P2)

These complete the building list from KayKit Hexagon and the Winlu exterior. Each one should be a recipe made from `houses` parts plus the few pieces that make the trade recognisable.

- A smithy with an open front: a hood over `forge_a`, a quench trough and a shoeing frame.
- A lumbermill with a saw pit, a sawn plank stack and a log deck, and a lumber camp.
- A mine entrance: a timbered adit, a spoil heap, a winch, mine-cart tracks and a cart. This connects to section 7.
- A tavern front (`inn_gallery_a` exists): a beer garden, a cask stack and a hanging sign (signs exist).
- A tithe barn and granary on staddle stones, and a dovecote as a building (the attachment exists).
- A chapel (gables exist) and a full church with nave slices.

## 6. Farm and field (P2)

- Larger crop sets than cabbage, vine and wheat: barley stooks, turnips, pumpkins, hops on poles, flax and a sunflower row.
- An orchard (see section 1) and beehives (`beehive_*` exists) together as a recipe.
- A vegetable garden fence with a wicket gate. Rows already exist in `field_bed_*`.
- Haystacks with ladders, a hay cart (`cart_load_hay_a` exists), a threshing floor and a flail.

## 7. Under the ground (P3, needs a decision)

All three dungeon references (Winlu Dungeon, KayKit Dungeon, and the cellar and dungeon rooms in Winlu Interior) point at a large new direction: spaces below or inside, seen from above with the roof gone. This would be a new family with its own conventions (floor grid, wall height, a cutaway at the camera), so it needs a design note in `docs/design/` before any piece.

- Cave: rock wall slices, floors, stalagmites, crystal clusters and an underground pool.
- Mine: timbered tunnels, track straights, bends and switches, a cart, a lift cage and ore piles.
- Crypt and tomb: vaulted corridors, sarcophagi, niches with bones, a sealed door and a secret door.
- Sewer: a channel with walkways, a grate and an outfall. The outfall would meet `edge_quay_h18_mid_culvert_a` at the town's edge.
- Cellar, reached by the existing `cellar_hatch_*`: barrel racks and a vaulted bay.
- Dungeon set dressing: a cell door with bars, chains, a cage, a torch sconce, treasure piles and a chest of coins.
- Traps and interactive pieces: floor spikes, a collapsing bridge, a lever and a pressure plate. These need a motion convention.

## 8. Interiors (P3, needs a decision)

Winlu Interior and the KayKit Dungeon tavern update show furnished rooms. Our houses have no floors or insides. A roof-off interior view needs its own camera rule and a floor and inner-wall convention, but the furniture is useful outdoors on its own: tables and benches already stand outside taverns.

- Furniture: a bed, a chair, a shelf and a bookcase, a cupboard, a wardrobe and a long table.
- Hearth and kitchen: a fireplace with a hood, a cooking pot on a crane, a dresser with plates and a bread oven.
- Shop and workshop counters: a modular bar (KayKit) and a shop counter, built as slices.
- Hall pieces: a throne, an altar, a lectern, a chandelier, banners, rugs (`rug_a` exists) and a weapons wall.
- Light: candles, candelabra and wall torches. A torch sconce is also wanted outdoors on castle and dungeon walls.

## 9. Seasons and states (P2)

- Winter: snow-covered roofs and ground, a snow cap for walls and fences, an icy pond and icicles. The Winlu exterior has a winter expansion. Trees already plan a winter build, and `_winter` colourways exist for some vegetation.
- Ruined and burnt: cottage and wall ruins exist. We could add a burnt-out house, scorched ground and a collapsed roof. The Winlu exterior has a destroyed version.
- Heraldic colourways for banners, tents and flags in a few faction colours, like KayKit's four team colours.

## 10. Small props and life (P2)

- Torches, standing and wall-mounted, a campfire with a spit, and braziers (`brazier_a` exists).
- More animals: goats, ducks on a pond, a horse with a cart and a deer at the forest edge.
- Market extras: a weighing scale, a fish table with ice and a meat hook rack.
- Road furniture: a milestone, a gibbet, a roadside cross and a toll gate.
