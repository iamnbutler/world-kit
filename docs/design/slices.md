# Slices: pieces that span

Why spanning pieces are built as slices, and how to decide whether a piece should be. The binding rules (part names, the module per family, frame, origin and metadata, and what `make check` enforces) are in [`CONVENTIONS.md`](../../CONVENTIONS.md), "Spanning pieces: slices".

## Why

A piece modelled at one width fits one gap. Towns have many gaps of many widths, and each new width used to mean a new model. A set of slices fits them all:
- **Any width is one set:** `l + n × mid + r`, on the family's module (2.5 unless the family's grid says otherwise).
- **Slices mix across variants:** a worn or ruined mid between whole ends, a keystone mid at the centre, pier ends on one side and a house wall on the other. Varied mids also stop a long run repeating one shape.
- **One-piece versions stay** as conveniences, but each is an `assembly` of its slices.

## The gaps a town has to fill

These are the widths slices are judged against:

| Gap | Width |
|---|---|
| Lanes, rear lanes, pends | 2.5–5.0 (3.75 is common) |
| A town's main street | 17.5 (7 cells) |
| The square, with the street | 25 × 30 |
| Other streets | 10 and 15 |
| A river band | 5.0 (wider rivers 20; channels 3) |
| Roads outside the town wall | 5.0 |

## Deciding whether to slice

Ask how often a town needs the thing at another width. Rate it by:
- how many of the gaps above it meets;
- whether width variants already exist (each one was a model someone had to make);
- how often it is placed, or asked for.

High payoff: lane arches, bunting, lantern strings and banners across streets, town-wall gatehouses, skyways between upper storeys, city gates, stall rows. Low payoff: long benches, which towns rarely need at more than one width.

**Not sliced:** a thing whose width is fixed by what it is (props, vegetation, animals, single doors and windows, wall bays and corners, towers, signs, flags, single-bay attachments), a one-off landmark that never repeats at another width, and a strung piece one module long. Some pieces span but stay whole because their size is fixed by what they fit: a stair whose length is set by its rise, a balcony that fits one door, a barn doorway that fits its doors.

## Patterns

**Ends carry what belongs to them.** The `l` and `r` hold the pier, abutment, hook or post, and the part of the span that springs from it. Decoration points go with the slice that carries them: a lamp bracket on a pier is on `l` and `r`.

**Arches.** A curve can't tile by translation, so an arch is never cut to one width:
- **Repeating arches** (arcades, viaducts, multi-span bridges, balustrades, water gates): the mid is one whole bay with its arch between half piers; two mids make a full pier. Wider means more arches.
- **One wider opening** (a lane arch, a gatehouse, a passage through a retaining wall): `l` and `r` each carry a pier and a quarter of the arch, ending in half the keystone, so `l + r` alone is the round arch. Each mid carries a flat crown at the crown's height. A wider opening is a round-shouldered arch with a level head, and the clear height never changes. A `key` mid at the centre of an odd count puts a keystone there.

**Strung lines** (bunting, lantern strings, laundry, banners across a street) run out along −Z from an anchor on the first wall (`axis: [0, 0, -1]`). A line can't sag across a whole span inside one slice, so each mid is a festoon: it dips between its own two seams, which sit at the anchor height. A line of n mids reads as n swags hung from a taut head rope, which is how festoon lights and bunting are hung. The cloth of a banner is a natural `key`.

**Runs that were always sliced.** Fence, low-wall, hedge and town-wall runs (spans, posts, ends), wall bays and road-bridge modules were built as runs from the start, and only carry the slice metadata. Posts on a seam and corners at a turn stand on the run line with no run of their own: they are `cap` slices.

## Placing a run

A run of width `W` from `x0` places each slice at `x0 + (covered so far) + run / 2`, each turned with the run. Pick a mid variant per position; use a `key` at the centre of an odd count. If `W` isn't a whole number of modules, use a narrower set (lines have 1.25 sets) or leave the remainder to whatever closes the run.
