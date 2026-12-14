# Recipes

Common compositions of kit pieces: a house, a shop front, a terrace, a market corner, a yard, a square, a chapel, a bridge, a town gate, a castle, houses on walls and slopes and a few small scenes. Each is a small plot built the way a generator or a level editor should build it, with the same builders (`families/houses/builders.ts`, `families/houses/slopes.ts`, `lineRun()` in `families/lines/scenes.ts`, the landmarks in `gen/landmarks.ts`), and each says in a few short points which slots, holes and decoration points it uses. They are the quickest way to see how pieces are meant to go together.

Every recipe is a scene you can open locally, but the piece gallery's Recipes tab shows only the ones in `recipes/gallery.ts`, in that order (seventeen today, bold in the table below). Everything else is an internal demo: CI doesn't render or publish it, and the gallery has no page for it. A new recipe starts as a demo; see [Promoting a recipe to the gallery](#promoting-a-recipe-to-the-gallery).

The table lists every recipe, demos included. The ones on the gallery are in **bold**.

| Recipe | What |
|---|---|
| **`timber-house`** | A half-timbered house |
| `shop-front` | A shop front on a cobbled street |
| `terrace-row` | A row of terraced houses |
| `market-corner` | A market stall corner |
| `farmyard` | A fenced yard with a cottage |
| `grand-square` | A basketweave square with a tiered fountain, a statue on a dais and a row of two-storey fronts |
| `terraced-square` | Houses on a terrace over a square, a broad flight down, a sunken court and a horse trough fountain |
| `fountain-court` | Two houses round a little square of fan setts with a lion-mask fountain |
| `well-square` | A well in a small square |
| **`chapel`** | A small chapel and its yard |
| `stream-bridge` | A bridge over a stream |
| **`hill-brook`** | A brook from a spring on a rise to a bog, past a ruined croft |
| **`river-gorge`** | A river over a waterfall, under an arch bridge, past a mill |
| **`valley-falls`** | A brook off a two-level crag into a valley of hills, past a cave and a cart ramp |
| `hillside-street` | A hillside street on four levels of the cell grid: a terrace under a 2.40 wall, a cart ramp, a house on a brink |
| `level-edges` | Where level edges meet: a slope turning to rock, a cliff stopping at a wall, a ramp along the wall, a flight up two levels |
| `town-gate` | A gate in the town wall |
| **`smithy`** | A smith's house with an open forge on its gable |
| **`lumbermill`** | A sawyer's house, drying shed and saw pit |
| **`mine`** | A mine entrance and its yard |
| **`tavern`** | An inn with its beer garden |
| `tithe-barn` | A tithe barn |
| `granary` | A granary on staddle stones |
| **`harbour-quay`** | A quay with a jetty |
| `boatyard` | Slips at the foot of a tall quay, a boat cradle, a capstan and a ropewalk |
| `field-plot` | A field with a scarecrow |
| **`smallholding`** | A cottage, its kitchen garden, field and threshing floor |
| **`cob-cottage`** | A dairywoman's cob cottage: an L with a low dairy wing, a sagging thatch, an eyebrow loft, a bake oven, a bench porch and a flower garden |
| `rubble-cottage` | A shepherd's stone cottage with a timber lean-to and a hurdle sheep pen |
| `catslide-cottage` | A carter's cob cottage whose thatch sweeps down over a back outshot |
| `longhouse` | A cruck longhouse: a dwelling and a lower byre under one line of thatch |
| `crosswing-cottage` | A beekeeper's L of two builds: a rubble range and a cob cross wing gable-on to the lane |
| `board-cottage` | A wheelwright's tarred weatherboard T-plan with a lean-to workshop |
| `hamlet` | Five households along a bending lane |
| **`village-green`** | Four households round a green with a pond, a well, an oak and the stocks |
| `crop-sampler` | The newer crops in their three stages |
| **`campsite`** | A camp in a clearing |
| **`windmill`** | A windmill on its rise |
| `castle` | A castle yard: curtain, towers, barbican, barracks and stable |
| **`crossroads`** | Two country roads meet past the last cottage: a cross, a signpost, a toll bar and a pond |
| **`market-hall`** | A stone-arcaded market hall, a weighhouse and stalls of every trade round the square |
| `market-street` | A main street of shops on both sides, a pentice, stalls and a shambles down the middle |
| `wall-houses` | Houses built into the town wall (along it and end-on), a tower with a timber room, half-gable lean-tos against a taller wall |
| `stepped-lane` | A stair street down a steep slope: roofs stepping down, an arch over the stair, houses hanging over the hillside on struts |
| `wall-lane` | A town on a terrace behind its wall: houses built into the wall over the drop, a lane climbing a level, a pend stepping down to a lower street, undercrofts |
| `hillside-terrace` | A terrace of houses stepping down a hillside a level at a time, a split-level house among them, to a stream |

## Look at one

```sh
make preview SCENE=recipe:timber-house      # the rig at the game camera (Q / E turn it, ?time=dusk)
make look PIECES=recipe:chapel OUT=look.png  # four yaws by day and one at dusk, in one sheet
make recipes                                 # check them all, and render every thumbnail, demos too, into renders/recipes/ (local only)
```

## What's where

| Path | What |
|---|---|
| `recipes/recipes.ts` | Every recipe: a name, a title, a one-line blurb, a sentence on what it is (`about`), a few short points on how the pieces go together (`notes`), the plot's size and `build(kit)`, which returns the placed pieces (and any ground regions or water) |
| `recipes/gallery.ts` | The recipes the public gallery lists, in order. Nothing else is published |
| `recipes/scenes.ts` | Registers each recipe as a rig scene, `recipe:<name>` (the rig finds it like a family's `scenes.ts`) |
| `recipes/check.ts` | Fails if a recipe names a piece the kit doesn't have, places a piece twice at one spot, or lacks its text, or if `gallery.ts` names a recipe that doesn't exist. CI runs it |
| `recipes/gallery-check.ts` | Runs main's plan and publish against a faked media store and an old index that lists every recipe, and fails if anything but the gallery's recipes ends up in the published index. CI runs it |
| `rig/render/render.ts --recipes` | Renders each recipe's thumbnail (yaw 45, by day, 34 px per unit) and writes `renders/recipes/index.json`, with each recipe's text, its pieces and its scene as data. On `main`, CI renders and publishes only the gallery's recipes with the piece thumbnails (`rig/render/plan.ts` picks them, `rig/render/publish.ts` writes the index's `recipes`); the piece gallery reads that index every half hour, so a recipe added or removed there shows up or goes with no deploy |

## Adding a recipe

1. Add an entry to `RECIPES` in `recipes/recipes.ts`. Build it round the origin, inside its `size` (keep the plot tight: a plot 20 units across is about 900 px wide at the game camera). Use the builders and the decoration points (`points()` and `at()` read them from `kit.json`) rather than hand-placed numbers where you can, since showing that is the point.
2. `build()` must be pure: it gets the kit index and returns placed pieces. No randomness without a seed (`rng()` from `gen/types.ts`), and no motion that leaves the plot (a flock).
3. Use only pieces in the kit: `make index && bun recipes/check.ts`.
4. Look at it from every side: `make look PIECES=recipe:<name>`. Nothing floats or clips, the spacing reads, and there are a few props and attachments for life.
5. Write for someone new to the kit: `about` says what it is in a sentence; `notes` are three or four short points on what places the pieces (the builder, and CONVENTIONS "Origins", "Holes", "Decoration points", "Joins", "Spanning pieces: slices").
6. Leave it out of `recipes/gallery.ts`. A new recipe is an internal demo: it builds, `check.ts` checks it and you can open it, but it isn't published.

## Promoting a recipe to the gallery

The gallery's Recipes tab is a showcase, so a recipe goes on it only once someone has judged it finished by eye:

1. Look at it from every side, by day and at dusk: `make look PIECES=recipe:<name>`, and walk round it in `make preview SCENE=recipe:<name>`. Nothing floats, clips, z-fights or overlaps; roofs, walls and props meet cleanly; the plot reads at the game camera.
2. Hold it against the ones already listed in `recipes/gallery.ts`: as finished, as alive, no weaker spots.
3. Add its name to `recipes/gallery.ts`, where it should appear, and attach the look sheet to the change for whoever reviews it. Passing checks isn't enough: they say it builds, not that it looks good.
4. Once it lands, main's CI renders it and the gallery picks it up within half an hour. To take one off the gallery, remove it from the list; its page goes at the gallery's next publish.
