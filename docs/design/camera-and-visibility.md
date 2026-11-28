# Camera and visibility

What the game camera sees, and the rules for houses, roofs and towns that follow from it. CONVENTIONS ("Sizes", "Metadata") holds the binding numbers; this page shows where they come from.

## The camera, in numbers

Orthographic, 32° above the horizon, 34 px per unit. It turns in 45° steps; a game may use only the four 90° views.

| | Per unit | Notes |
|---|---|---|
| Ground (depth) | 34 × sin 32° = **18.0 px** | |
| Height | 34 × cos 32° = **28.8 px** | The hero (2.4) is 69 px; a ground storey is 95 px |
| A 40° slope facing the camera | 18.0 + 0.84 × 28.8 = **42.2 px** per unit of run | |
| A slope facing away | **not seen** | Any slope steeper than 32° turns its back on the camera |
| Ground hidden behind a height h | **1.6 h** (h / tan 32°) | |

Vertical faces are squashed to 0.85 of their height on screen, so a feature that must survive is 2 texels tall or runs horizontally.

### Ridge, hidden ground and roof share

For each house: the ridge height above ground, the ground hidden behind the building (1.6 × ridge − half the span, or 1.6 × wall top if that's more), and the roof's share of the building's screen height with the eaves to the camera. From the kit's roof apexes.

| Storeys (wall top) | Span 2.5* | 5.0 | 7.5 | 8.4 | 10.0 |
|---|---|---|---|---|---|
| 1 (3.30) | 4.6 · 6.1 · 36% | 5.9 · 6.9 · 53% | 6.9 · 7.3 · 62% | 7.3 · 7.4 · 65% | 7.9 · 7.7 · 69% |
| 2 (6.30) | 7.6 · 10.9 · 23% | 8.9 · 11.7 · 37% | 9.9 · 12.1 · 47% | 10.3 · 12.2 · 49% | 10.9 · 12.5 · 54% |
| 3 (9.10) | 10.4 · 15.4 · 17% | 11.7 · 16.1 · 29% | 12.7 · 16.6 · 38% | 13.1 · 16.7 · 40% | 13.7 · 17.0 · 45% |

Each cell is ridge · hidden · roof share. \* At the time of measuring, span 2.5 was proposed rather than built.

Because the view turns, every side of a footprint is the depth in some view. "Span" here means the longer side.

## The rules

### 1. Storeys, pitch, ridge and eaves

- Keep the storeys (3.30 and 2.80), the 40° pitch and the 0.45 eaves. The hero is 2.4, a door 2.6 and a storey 3.30: a door is 1.08× the hero and a storey 1.4×, against about 1.2× and 1.7× in real buildings. That compression is what keeps the town readable; lower storeys read as sheds.
- The span matters more than the pitch. Dropping 40° to 30° on a 5.0 span lowers the ridge by 0.65 and shows about 15% less roof. Halving the span halves the roof.
- The eaves give the dark band under the roof. Keep them.
- Steep roofs (45–60°) only on small footprints: dormers, porches, towers, spires, turrets. There the roof is a silhouette, not a surface.
- **32° on deep spans.** A 10-deep roof at 32° (ridge rise 3.12) lands on the ridge of 7.5-deep neighbours at 40° (rise 3.15), so a row reads as one roofline; at 40° the deep roof stands 1.07 higher (about 30 px). The flatter pitch only shows end-on, as a broader gable. Use 32° for s100 roofs, and for the jettied s84 house, beside 40° neighbours at s75 or less. Keep 40° for s75 and below and for every thatched roof. An L or cross-gable house keeps one pitch on both wings.

### 2. Building depth: the longer side is the depth

| Storeys | Longer side | Cap |
|---|---|---|
| 1 | 5.0 | 7.5 with a hip or half-hip end |
| 2 | 7.5 | 10 only if broken by a cross gable, a chimney stack or a step in height |
| 3 | 7.5 | 10, landmarks and corners only |
| Landmark tower | 4–6 square | any height |

- A roof shows about 0.62 × its span on screen, while walls keep 0.85 of their height. A roof stays under half the building's screen height only while the span is ≤ 1.37 × the wall top: 4.5 for one storey, 8.6 for two.
- A 2.5 span drops a two-storey house's roof share from 37% to 23%.
- A long frontage is several houses, each its own roof, with a step in eave or ridge height or a turned roof every 1–2 houses. A deep plot is a front house, a yard of 2.5–5 and a rear building.
- A pent roof falling away from the street is invisible from the street side.
- The s84 and s100 roofs are for 3 storeys, halls and landmarks.

### 3. Streets, squares and courts: the town as rooms

| Space | Size | Edges |
|---|---|---|
| Main or market street | 16–20 wide | 2 storeys, 3 only at the ends. Leaves 4–8 of street visible past a near row |
| Ordinary street | 12–14 | 1–2 storeys, with 1 storey on at least one side per block |
| Lane | 5–7, at most 15 between openings | Buried in most views. Fine, if no door, stall or station is reached only from it |
| Square | at least 1.6 × the near side's ridge + 12 a side (2-storey edges: about 26); up to about 2.5× that | Entered at the corners; one hall or landmark in a corner or standing in it |
| Court | 7.5–12 inside a block | Houses facing in; reads from every side like a small square |

- Every row is the near row in some view, so every street must survive its taller side. A height gradient that only works from one side fails when the view turns.
- A square is the best shape for four views: in each view, the far side's fronts face the camera.
- This camera sees over a wall at a height:width of 1:1.6. A street that feels enclosed at eye level (1:1 to 1:2) is half buried here, so streets run wider (1:2.5–1:3) and get their enclosure from things at ground level: stalls, trees, bunting, awnings.
- The kit's town numbers: the main street is 7 cells (17.5) and the square 10 × 5 cells off it, a room 25 × 30 with the street. No more than a quarter of a street's length may have under 4 in view past the near row, and a square may be at most 40% hidden in any axis view.

### 4. Layers: roofs, upper storeys and crowns are separable

Every piece carries `layer` (`ground`, `upper`, `roof`, `crown`, `whole`), tall loose pieces carry `occludes`, and trees carry `fade_box`. A building's pieces share one group. A renderer can then fade or cut one building's `upper` + `roof`, or a tree's crown, to show a character behind it, without guessing from heights and names. Fading only the roof leaves the upper storey hiding the character, so both layers matter. Large buildings are the hard case, and a per-building tag makes them easy.

### 5. Facades for every view

- At axis-aligned yaws a street's fronts are edge-on in two of four views, and the near row shows only its back in a third. A house is seen from behind as often as from the front.
- A side facing a road, court or yard has at least one opening per two bays, and never two blank bays side by side. Blank sides only for a party wall, a firewall, or against the town wall or a neighbour within 2.5.
- Every house shows one back feature: a back door, a lean-to, an outside stair, a chimney stack.
- A corner house on two streets has a front on both.
- A pend (a passage under the upper storey, 5.0) every 2–4 houses on long rows makes the cross lane that the 90° view reads as a street.

### 6. Quiet roofs, roofs as district identity

- Roofs are the largest planes on screen at this camera, so their ramps are kept at chroma ≤ 0.06 (the `clay` and `terra` ramps) and their drawings at most 8% off the body step, one step each way.
- Roof patch and moss decals: at most one per four strips.
- One roof hue family per district lets a district read from its roofs, while fronts, doors and people carry the eye.
- The brightest, most saturated values are kept for characters and effects.

### 7. Check each view

Occlusion decides layout more than any single piece does. For a town, check each view: a building hides a band of ground 1.6 × its height behind it; a door is hidden if it lies in another building's band in the view where it faces the camera; places people go to (stalls, wells, notice boards) shouldn't be hidden in more than two of four views; and no more than 40% of a main street or square should be hidden in any view.

### 8. Silhouettes and landmarks

- One landmark per place: tall and thin (about 3× the houses' ridge or more, on a footprint of 4–6 square), different on each face so the views can be told apart, and visible over the roofs from every view. Tall and thin hides a strip, not a block, and it is how a player orients after the view turns.
- Height in small footprints (chimneys, dormers, turrets, gables, bell-cotes) varies the skyline without adding roof area.
- Neighbours differ in eave or ridge height by 0.8 or more.

### 9. Verticality

- Level changes sit in the middle of a place (a raised square, a terrace with stairs on two or more sides), not along one edge. Ground that rises away from the camera in one view rises toward it in the opposite one.
- At most one storey (3.3) per step.

### 10. No stage sets

With four or eight yaws every side is seen, so facade-only or one-sided pieces stay out of the kit. The one exception is backdrop past a place's edge that every view sees from the front. The useful half of the stage-set idea is shallow buildings, which rule 2 covers.
