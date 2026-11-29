# Attachments: notes for placing them

Things fixed to a building: one GLB each in `export/attachments/`, listed in `export/kit.json` with `family: attachments`.

## Frame and origin

- **Origin:** a piece's origin is its mounting point.
- **Facing:** it faces out of the wall like a wall piece (−Z in glTF). Place it by copying a decoration point's position, and turn it so its −Z runs along the point's `facing`.

| Kind | Points (`attach`) | Origin, and how to place it |
|---|---|---|
| lantern | `over_door_lamp`, `wall` | The wall face at the mounting plate. At a door, use the point. On a plain wall, use the face at `mount_height`. Each lantern has `lights` (point lights, glTF frame) |
| sign | `over_shop`, `over_door_lamp`, `wall` | The wall face at the bracket root. Place it at `mount_height` (3.0) above the point's foot, not at the point's own height |
| awning | `over_shop`, `wall` | The wall face at the awning's top centre (2.75). `awning_plank_a` is a door hood: centre it over the door |
| window box | `under_window` (with `fits: window`) | The `under_window` point: the window hole's bottom centre on the outer face (the sill line), the same as the window insert's origin. Place it there directly |
| bird box | `under_eave`, `wall` | The `under_eave` point on the plaster under the top plate. The box hangs below it |
| laundry line, bunting | `wall_pair`, `wall` | The anchor on the first wall's face at `mount_height` (3.2). The line runs straight out (−Z) for `span` to the facing wall. Pick the span (2.5, 4.0, 5.0) that matches the gap |
| ladder | `wall_base` | The `wall_base` point. The foot stands on the ground 0.48 below |
| roof patch, ridge bird, weathervane | `ridge` | The `ridge` point, on top of the ridge cap. Patches lie on one slope; turn them 180° for the other. Patches are for tile roofs only |
| roof moss | `roof_edge` | The `roof_edge` point on the finished surface. The clumps lie up the slope |
| dovecote | `gable_apex`, `under_eave` | The point on the wall face. The dovecote hangs around it, with its roof 0.44 above |
| downpipe | `corner_base` | The `corner_base` point on the ground, turned to its diagonal facing. Use `downpipe_jetty_a` on a jettied two-storey house |
| pentice | `wall` | `awning_pentice_l` + mids + `_r`, slices along the wall: each at a wall bay's origin (the wall face at the ground), turned like the wall. It hangs off a ledger at 2.85–3.00, so it fits under a jetty; keep it off bays with a shutter hood (`shopfront_shutter_*`) |
| strung awning | `wall_pair`, `wall` | `awning_span_l` + mids + `_r`, the strung frame: the line runs out along −Z from the first wall at `mount_height` (4.5), a slice every 2.5 |
| ivy, firewood, bench | `wall_base` | The `wall_base` point (the front edge of the plinth cap, 0.48 up). The piece reaches down to the ground 0.48 below |

## Metadata per piece

| Field | Meaning |
|---|---|
| `slot` | `prop_attached` |
| `kind` | `lantern`, `sign`, `awning`, `window_box`, `downpipe`, `ivy`, `firewood`, `bench`, `birdbox`, `dovecote`, `laundry`, `bunting`, `ladder`, `roof_patch`, `roof_moss`, `ridge` |
| `variants` | On the first piece of each kind: the list of its variants |
| `variant_of` | On the other variants: the first piece |
| `size` | [width, full height], measured from the mesh |
| `footprint` | [width, depth out from the wall], measured from the mesh |
| `mount_height`, `origin`, `note` | As described above |
| `lights` | On lanterns: `at`, `color`, `intensity`, `distance` |
| `trade` | On hanging signs: `inn`, `smith`, `tavern`; on `sign_trade_*`: `cobbler`, `baker`, `smith`, `tavern`, `locksmith`, `fishmonger`, `draper`, `cooper`, `carpenter`, `wheelwright` |

## Dressing a house automatically

`decorate(props)` in `families/attachments/scenes.ts` is a working example: it walks a house's wall pieces, reads their decoration points, and places window boxes, lanterns, signs, awnings, downpipes, ivy, firewood, benches, bird boxes, dovecotes and roof clutter by a hash of each point's position, so a house always dresses the same way. Roof patch and moss decals: at most one per four ridge pieces on a house.

## Castle fittings

- `torch_sconce_a` (an upright torch in an iron cup) and `torch_sconce_b` (leaning out of a ring over a drip pan): lit, with a flickering light. Mount them at 2.4 on castle walls, either side of a gate passage or a door.
- `shields_wall_a`: three painted shields on a peg board, 2.2 wide, for a barracks or guardhouse front (an `under_eave` point, dropped about 0.5).
- `hoist_hayloft_a`: a hoist beam with a pulley and a hanging bale, for a stable's or barn's gable (`gable_apex`, dropped to the loft door).
