# lines: notes for placing them

Fences, low stone walls, hedges and the town wall. Every piece's numbers are in `export/kit.json` (`line`, `size`, `depth`, `open`, `faces`, `decor`, and `legs`/`outward` on corners). This page says how the pieces fit a path.

A worked fill is `lineRun()` in `families/lines/scenes.ts`, and the `lines-runs` and `townwall-run` scenes show it.

## Frame

- A run goes along the piece's local +X.
- The **outer face** is the plane z = 0 in glTF and faces −Z. The body stands behind it (+Z), `depth` deep.
- **Origin:** the bottom centre of the outer face, on the run line.
- With three.js `rotation.y = yawOf(u) = atan2(-u.z, u.x)` for a travel direction `u`, the outside is on the **left of travel** (x right, z toward the camera). To put the outside outward, walk a closed loop clockwise as seen from above.

## Filling a segment

| Line | Spans | Short span | Depth | Height |
|---|---|---|---|---|
| `fence` | `fence_span_a/b/c` | `fence_span_short_a` | 0.20 | 1.14 |
| `fence_rail` | `fence_rail_span_a/b/c` | `fence_rail_span_short_a` | 0.24 | 1.05 |
| `lowwall` | `lowwall_span_a/b/c` | `lowwall_span_short_a` | 0.45 | about 1.0 |
| `hedge` | `hedge_span_a/b/c` | `hedge_span_short_a` | 0.84 | 1.30–1.37 |
| `townwall` | `townwall_span_a/b/c` | `townwall_span_short_a` | 1.60, walk at 4.20 | 5.85 |

- Spans are **2.5** long and short spans **1.25**. Place each at the **centre** of its slot.
  - Fill a segment with whole spans, then one short span if 1.25 is left.
  - Lengths that aren't a multiple of 1.25 can stretch each span along X (the old ±25% rule). Fences and hedges stretch well. On the town wall, stretching changes the merlon rhythm.
- **Variants** `_b` and `_c` change the look but not the fit. Mix them in without repeating a pattern; `_a` should be the most common.
- **Posts** (`<line>_post_a`) sit on a span joint, on the run line, at the span's rotation. On the town wall the post is a buttress, on the outside only.
- Fences carry half-posts at both ends, so two spans make one post.
- The town wall's merlons repeat every 1.25 with a crenel on every joint, so any mix of spans and short spans keeps the rhythm.

## Corners

Runs go **right up to the corner point**, along their outer lines. The corner piece covers or fills the square where the two bodies meet; nothing is mitred.

| Turn | Legs leave the origin along | Outer faces |
|---|---|---|
| convex (`out`): the outside wraps round it | −X and +Z | −Z (the −X leg) and +X (the +Z leg) |
| concave (`in`): the outside is inside the turn | +X and −Z | −Z (the +X leg) and +X (the −Z leg) |

- **Origin:** the corner of the two outer lines, at ground. Turn the piece so its legs lie on the two runs.
- Corners only cover the joint, so there's nothing to trim back from the segments.
- **Fence, rail fence, low wall, hedge:** one piece closes both turns: `fence_corner_a`, `fence_rail_corner_a`, `lowwall_corner_a` and `hedge_corner_a`. Their metadata has `turns: ['out', 'in']` and `legs` for each turn.

  Until 0.6.0 these were `<line>_corner_out_a` and `<line>_corner_in_a`, two copies of the same shape.
- **Town wall:** the two turns differ, so it keeps both names.
  - `townwall_corner_out_a` is a quoin and plinth wrap, with a corbelled turret (bartizan) on the corner.
  - `townwall_corner_in_a` fills the square behind both runs and turns the walk, the kerb and the parapet.
- `lineRun()` picks the piece and the turn.

## Ends

An opening without a gate is a skipped slot (`lineRun`'s `skip`): `lineRun` closes it with `<line>_end_a` on both sides.

`<line>_end_a` goes on each open end of a run, at the end point, at the end span's rotation. It's symmetric, so the same piece closes either end.

## Gates

- **Fence, low wall, hedge:** `gate_<line>_a` replaces one 2.5 span. The fence also has `gate_fence_wicket_a`, which replaces a short span.
  - The fence and low-wall gates have their posts or piers inside the span ends.
  - **Hurdles** (wattle, for pens and kitchen gardens): `hurdle_span_a/b/c`, `hurdle_span_short_a`, `hurdle_post_a`, `hurdle_corner_a`, `hurdle_end_a`; `hurdle_gate_a` replaces a span and `gate_hurdle_wicket_a`, a garden wicket, a short span.
  - The hedge gate is an arch with 2.55 clear height, over a wicket gate.
- **Town wall:** `gate_townwall_a` is a gatehouse that replaces **two** spans (5.0), not one. Place it at the joint between them.
  - The passage is 2.6 wide and 2.6–3.4 high (a stepped arch).
  - The walk passes through above it in a tunnel.
  - Doors are inserts with the gate's origin and rotation: `gate_townwall_doors_a` (closed) and `gate_townwall_doors_open_a` (open).
- **Rail fence:** `gate_fence_rail_a` is a five-bar field gate that replaces one span.
- **Stair:** `townwall_stair_l` and `townwall_stair_r` climb the town-side face to the walk.
  - 28 risers of 0.15 over three spans (7.5), 1.15 wide.
  - **Origin:** on the run line at the middle of the three spans.
  - `_l` climbs toward +X, as seen from outside; `_r` toward −X.
  - The top tread is level with the walk. The walk's 0.18 kerb is the only lip between them.
- **Tower:** `townwall_tower_a` stands over a span joint. It's 3.9 wide and covers 1.95 each way, so place it centred on a joint. The walk tunnels through it, and its door faces the town side.

## Decoration points

| Point | On | Facing | Use |
|---|---|---|---|
| `line_base` | every span, twice (`side: outside` / `inside`) | out / in | the foot of the line: plants, barrels, crates, ivy roots |
| `post_top` | posts, ends, corners, gate posts | up | lanterns, birds, pots |
| `walk` | town wall spans and the inside corner | up | where a guard or a brazier stands on the walk |
| `tower_top` | `townwall_tower_a` | up | the tower roof |
| `gate` | `gate_townwall_a` (`side: outside` / `inside`) | out / in | the gate's foot: guards, signs, lanterns |

## Materials

- `wood` and `wood.001`: shared timber and planks.
- `stone`: rubble. `stone.001`: ashlar, used for coping, quoins and dressed stone.
- `stone.101`: town-wall blocks, `textures/lines/townwall_blocks.png`.
- `grass.101`: clipped hedge, `textures/lines/hedge_leaves.png`.
- `pine`: moss, flat. `steel`: hinges, straps and the turret cone, flat. `ink`: slits and put-log holes.

## Snow

Line pieces carry a `snow` list in kit.json, for a winter pass to cap (for example with a snow cap piece scaled to `size`): `{ at: [x, y, z], size: [sx, sz] }` in the piece's own frame (glTF, y up).
- `at` is the centre of a top surface: a coping, a merlon cap, a post cap, a rail, a hedge top, the wall-walk.
- `size` is the surface's extent in x and z.
Turn and place it with the piece.

## The town wall's finish

Every `townwall_*` piece and the gates share one massing:
- a dark chamfered plinth;
- calm faces in `stone.102`, mostly one value with sparse course lines;
- a dressed string course (`stone.103`) standing proud, with a shadow line under it, and a dressed coping;
- merlons 0.75 wide on a 1.25 rhythm, with dressed caps;
- detail only at the edges: alternating quoins, arrow slits, the gate arch.

**Water:**
- `gate_townwall_water_a` carries the wall over a river 5.0 wide on a stepped arch with a part-raised grille. It replaces three spans (7.5) centred on the river.
- `townwall_moat_edge_a`, `_short_a` and `_corner_a` are the moat's revetments; the water is on +Z, as with banks.
- `gate_townwall_drawbridge_a` (down) and `_up_a` (raised) are inserts on `gate_townwall_a`. Hinged at the gatehouse's face, they span a moat 5.0 wide that starts 1.25 out.

The builders still take the finish as a parameter (`STY`), so a later change of finish swaps one line.

## The castle

Castle pieces keep the town wall's section (1.60 thick, the walk at 4.20, merlons 0.75 wide on a 1.25 rhythm), so they take the town wall's gatehouse, towers, corners and stairs.

- **Curtain** (`townwall_curtain_*`, slices, `slice_set: townwall_curtain`): `l` and `r` carry a pilaster buttress at their outer end; `mid_a` (plain), `mid_slit` (slits in the face, crosslets in the merlons), `mid_b` (worn: a broken merlon, a patched crack, a spout) and `key_a` (a garderobe, for the middle of an odd count). A battered talus stands 0.55 out at the foot. Lay a run from one tower or corner to the next: `l, mid…, r`, each at its slot's centre like a span.
- **Hoarding** (`townwall_hoarding_*`, slices): a timber gallery 1.3 out over the outer face, with a drop slot along the wall and a slate roof falling outward from posts on the walk. Each slice goes at the origin and turn of the span or curtain slice under it; `l` and `r` close the gallery's ends.
- **Portcullis**: `gate_townwall_portcullis_a` (down) and `_up_a` (raised) are inserts on `gate_townwall_a`, in a groove 0.45 out from its run line, between the drawbridge and the doors, so all three can be placed together.
- **Barbican**: `gate_barbican_a` stands on the gate's origin and turn and runs 8.6 out in front of it: side walls to an outer gate between two drums.
- **Drum towers**: `townwall_tower_round_a` stands over a span joint like `townwall_tower_a` (the walk tunnels through); `townwall_tower_corner_round_a` replaces `townwall_corner_out_a` on an outside corner, both runs butting into it, with a door where each walk meets it. Caps go on the tower's origin: `townwall_tower_round_cone_a` and `townwall_tower_corner_round_cone_a` (slate cones), and `townwall_tower_spike_a` (a spiked pyramid) for the square `townwall_tower_a`. A tower top without a cap takes a ballista at its `tower_top` point.
