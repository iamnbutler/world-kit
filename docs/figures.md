# Figures: Dawnmere's people

The `figures` family is Dawnmere's characters as rigged 3D models: one humanoid skeleton every person shares, a body made from parameters, gear by body region and tier, held items as attachments, and a motion library of actions on that skeleton. Everything is built by `families/figures/build.py` from parts; nothing is imported.

The designs come from new-game's 48 px character rig (`tools/art/rig48`): its bodies (`props.mjs`), looks (`looks/*.mjs`: what each person wears per region and tier, what they hold, their palette) and clips (`clips.mjs`, `anim/`, and each look's own). `tools/figures/dump_rig48.ts` snapshots them into `families/figures/rig48_clips.json`, and the build turns that data into meshes and actions. The 48 px pixel style itself isn't copied: the figures are plain low-poly models whose look comes from silhouette and colour blocks, so they work both through world-kit's pixel pass and as stylised full-resolution 3D.

This page is the contract other work builds on: the townsfolk, the humanoid foes, and the Godot client.

## Scale and frame

- **Feet at the origin, facing +Z** in glTF (Blender −Y), Y up, 1 unit = 1 world unit. The figure's right hand is on −X.
- **A hero is 2.4 tall** to the top of a bare head (`kitlib.HERO`). Helmets, crests and hair add a little.
- rig48's model unit is **0.072727** world units (`kit.json` `skeleton.unit`): the reference adult (the Vanguard's body) stands 33 units to the crown.
- Each GLB exports in its own frame: the armature object is named **`rig`** in every figure and every library, so animation tracks address the same paths everywhere.
- Kids and short townsfolk have the same bones with shorter rest lengths (rig48's `KID` set or a look's `body`).

## The skeleton (`humanoid`)

18 deform bones, 7 sockets and 3 motion helpers (`cloth`, `hair`, `socket_nock`, appended last so every other joint keeps its index). Every humanoid has exactly these names (`kit.json` `skeleton.bones`, `skeleton.parents`).

| Bone | Parent | From → to (rest) | Notes |
|---|---|---|---|
| `root` | none | the ground under the figure, pointing forward | Carries the whole body's rigid turn and shift (falls, knockdowns, the corpse, `turn_l`/`turn_r`). Keyed with rotation and location |
| `hips` | `root` | the pelvis, up | rig48's hip frame (hip yaw and roll): the legs hang from it. Keyed with rotation and location (the crouch, the bob) |
| `spine` | `hips` | pelvis → waist | rig48's chest frame (chest yaw, lean, roll) |
| `chest` | `spine` | waist → top of the chest | the same frame; the shoulders hang from it |
| `neck` | `chest` | the neck → the head's centre | |
| `head` | `neck` | the head's centre, up | rig48's head frame (yaw, pitch, roll) |
| `upperarm_l`, `_r` | `chest` | shoulder → elbow | X is the elbow's hinge |
| `forearm_l`, `_r` | `upperarm_*` | elbow → wrist | |
| `hand_l`, `_r` | `forearm_*` | wrist, along the held item | `hand_r` points along rig48's `wDir` (the weapon), rolled by `wRoll`; `hand_l` along `oDir`, or up the bow's stave when the look holds a bow (`bowUp`) |
| `thigh_l`, `_r` | `hips` | hip → knee | X is the knee's hinge |
| `shin_l`, `_r` | `thigh_*` | knee → ankle | |
| `foot_l`, `_r` | `shin_*` | ankle → toe | Z up |

| `cloth` | `hips` | the hips' frame, moved by rig48's secondary lag (`P.sec`) | Hems, robe skirts, panels, sash tails and knots take part of their weight from it, so they trail in a run and swing after a slash. Keyed with location |
| `hair` | `head` | the head's frame, moved by rig48's `P.hair` | Crests, plumes and feathers, long hair, hood tips. Keyed with location |
| `socket_nock` | `hand_l` | from the bow hand (rest) to the drawing hand by rig48's `P.draw` | The bow's string is skinned to it. Keyed with location |

`_l` is the figure's own left (+X). Bones point along +Y (Blender's convention, kept in the GLB's joint nodes).

### Sockets (attachment points)

Sockets are bones with no skin. Parent an item's GLB to the socket's joint node with **no offset**: every item is built in its socket's frame.

| Socket | On | Frame (the item's own glTF frame) | What hangs there |
|---|---|---|---|
| `socket_main` | `hand_r` | the grip at the origin, the item along +Y, its flat facing +Z | the main weapon or tool, the arrow, the Warden's knife |
| `socket_off` | `hand_l` | the same for the left hand | the off-hand blade, the bow (stave along +Y, belly toward +Z), an orb |
| `socket_shield` | `forearm_l` | the shield's face out along +Z, its top +Y | heater and round shields |
| `socket_head` | `head` | on the crown, +Y up, +Z forward | hats, crests, a halo (none yet) |
| `socket_back` | `chest` | between the shoulder blades, +Y up the back, +Z forward, +X the figure's right | the slung lute, quivers, packs |
| `socket_hip_l`, `_r` | `hips` | at the belt, +Y down, +Z forward | sheaths, the Arcanist's card case |

**The bow is skinned** (`skinned: true` in kit.json): it's written on the humanoid skeleton like a gear piece, its stave on `socket_off` and its string's middle on `socket_nock`, so the string draws back to the hand. Merge it into the figure as you merge gear (bind it to the figure's bones by name) rather than parenting it to a socket.

Items carry `points` in kit.json (in the item's frame): `release`, where effects fire from (a staff's head, a blade's tip, the bow's nock).

## Pieces

| Piece | What |
|---|---|
| `figure_<look>_<tier>` | A whole hero or foe: the body and every region at one tier (`light`, `medium`, `heavy`) in the armour family worn at that tier, one skinned mesh |
| `figure_<look>_body` | The bare body (head, face, hair, hands), to dress region by region |
| `figure_<look>_<region>_<tier>` | One region (`head`, `torso`, `legs`) at one tier, in that tier's armour family, skinned and without the body. A region with nothing at a tier (the Vanguard's bare head in light gear) has no piece |
| `figure_<townsperson>` | A named townsperson as rig48 dresses them (`kind: townsfolk`): `baker`, `carter`, `courier`, `crier`, `dockworker`, `elder`, `farmgirl`, `farmwife`, `granny`, `guard`, `hermit`, `kid`, `merchant`, `mother`, `mudlark`, `nurse`, `pedlar`, `pilgrim`, `potboy`, `priest`, `ropemaker`, `sailor`, `traveler`, `veteran`, `villager` |
| `figure_folk_<NN>` | A generated townsperson (`kind: townsfolk`, 01–64): a named one's clothes on another build, dyed, with another skin, hair and headwear (`folk.py`; its kit.json `folk` says how it was drawn) |
| `figure_item_town_<tool>` | A tool the town clips hold (`broom`, `hammer`, `crate` on `socket_main`; `basket` on `socket_off`) |
| `figure_item_<look>_<item>` | A held item, in its socket's frame. `socket`, `family` (rig48's weapon family), `hand` (`main` or `off`), `points` |
| `figure_anims_<look>` | A look's motion library: every clip the game asks for, as that look moves (its stance, its grip, its weight), on its own body |
| `figure_anims_humanoid` | The shared library: the Vanguard's clips as the neutral set, plus `attack_<family>` for every weapon family |

**Armour.** new-game's armour families each come at one tier (`shared/src/data/items.ts` `ARMOR_LOOKS`): ringmail, jerkin and linen are light; scale, hunter's and silk medium; plate, thornweave and starweave heavy. So a tier names its armour (`armor` in kit.json), and a hero is dressed by putting together `figure_<look>_body` and, per region, the piece of the tier its equipped armour has. The game's slots map onto rig48's regions: head → `head`, chest and hands → `torso`, legs and feet → `legs`. Merge the skinned meshes (they share the skeleton and the one material) to keep a figure one draw.

Each figure's kit.json entry lists `clips` (its libraries, the shared one first, its own last: a look's own clip of a name wins), `items` (the pieces it holds by default) and `tris`. Heroes run 1,100–2,000 triangles; an item 40–300.

**Materials.** A figure is **one material**, `palette`, so it is one draw (plus `glow` on the few items that shine, the Lumen's lantern). `palette` is an atlas, `textures/figures/palette.png`: one row per palette ramp (the kit's ramps, then the ten class ramps), one 4 × 4 px cell per step, 32 × 256 px. Every face's UVs sit in the middle of its colour's cell, so sample it **nearest**. Recolouring a figure (an armour family, a team, a dye) is a palette swap: move a ramp's row. The class ramps (`vanguard`, `lancer`, `wraith`, `mystic`, `warden`, `bard`, `arcanist`, `lumen`, `invoker`, `ebbkeeper`) are new in the shared palette (`rig/src/palette.ts`, `shared/draw.py`), and the rig's pixel pass reads each vertex's ramp from the atlas.

## The motion library

Figures are written by `families/figures/gltf.py`, not Blender's exporter: every joint transform, inverse bind matrix and key is computed in double precision and rounded, so a build is the same bytes on any machine (Blender's single-precision bone maths rounds differently on arm64 and x86). Items, which have no skeleton, go through the exporter as other pieces do.

Clips are actions on the skeleton at 30 samples a second, linear between samples. They key rotations on every bone, and location on `root`, `hips` and `socket_shield` only, so a clip plays on any humanoid whatever its proportions. On a body much shorter than the adult (a kid), scale the `hips` translation by its hip height over the adult's (15.4 units; Godot: `Skeleton3D.motion_scale`), or use the look's own library, which is solved on its own body.

Each library's kit.json entry has `clips`: `{name: {dur, loop, beats: {impact, release}, frames, speed, root_motion}}` in seconds:
- `loop`: whether it cycles (`idle`, `walk`, `run`, `channel`, `sit`, `work`, `talk`, `hire`, `stun`, `corpse`); the others play once and hold their last pose.
- `beats.impact`: the moment an attack lands (rig48's impact frame; the game's hit tick). `beats.release`: when an effect leaves the item (`attack`, `release`, `throw`, `toss`), from its `release` point.
- `frames`: rig48's authored frame starts (its beats: guard, coil, strike, impact, follow-through ...), for a game that wants to step a clip like the sprites.
- `speed`: the ground speed (units a second) at which the feet don't slide (`walk`, `run`). Scale playback by actual speed / `speed`.
- `root_motion`: `{yaw: degrees}` the clip turns the body by (about +Y, counter-clockwise from above); apply it to the node when the clip ends.
- Location tracks: `root`, `hips`, `socket_shield`, `cloth`, `hair` and `socket_nock`; rotations on every joint.
- `items`: the state the held items should be in through the clip (items are rigid, so a state is another piece): `ribbon` `coil` (`figure_item_ebbkeeper_rod_coil`) or `whip` (`figure_item_ebbkeeper_rod`); `arrow` true while one is nocked (`figure_item_warden_bow_arrow` on `socket_main`); `knife` false while the Warden's right hand draws or throws (`figure_item_warden_bow_knife`); `lute` `back` (`figure_item_bard_rod` on `socket_back`) or `played` (`figure_item_bard_rod_played` in the hand). A figure's `items` list is the idle's state.

All clips are in place: the root moves only within a clip (an attack's step in, a fall), and comes back except in `dead` and `knockdown`, whose last pose lies where the body fell (rig48 lays a corpse about where the unit stood).

| Clip | From | Loop | What |
|---|---|---|---|
| `idle` | rig48 | ✓ | breathing in the look's stance |
| `walk` | derived | ✓ | rig48's march, 1.45× slower and upright |
| `run` | new | ✓ | a run for the game's speed (6 units a second, `clips.RUN_SPEED`): each foot down a quarter of the 0.63 s cycle, both off the ground between, the knee driving through, the trunk leant in; the arms and item keep the look's carry |
| `jog` | rig48 | ✓ | rig48's run, a quick march (contact, down, passing, up) at about 1.4 units a second |
| `turn_l`, `turn_r` | new | | a quarter turn on the spot, stepping; `root_motion.yaw` ±90 |
| `attack` | rig48 | | the look's own attack: guard, coil, hold, strike, impact, follow-through, recover (5 beats light, 8 heavy) |
| `attack_<family>` | rig48 (humanoid lib) | | `axe` and `sword` (the Vanguard's chop, keyed for the sword), `spear` (Lancer), `bow` (Warden), `rod` (Invoker), `deck` (Arcanist), `twin` (Mystic), `staff` (Lumen), `lute` (Bard), `ribbon` (Ebbkeeper), `scythe` (Wraith) |
| `attack_knife`, `attack_wand`, `attack_hammer` | new (humanoid lib) | | a knife's coil and thrust and a wand's raise and flick (5 beats), a two-handed hammer over the shoulder and down (8 beats, the left hand on the haft) |
| `cast` | rig48 | | a skill's wind-up (the Vanguard's is the Brace, the shield wall) |
| `channel` | rig48 | ✓ | the held pose while a skill activates |
| `release` | rig48 | | the let-go when it ends; `beats.release` |
| `block` | new | | the guard up in 0.12 s (a shield squared in front, or the weapon held across), held |
| `hurt` | rig48 | | a flinch |
| `stagger` | rig48 | | an interrupt: the stumble back and catch |
| `stun` | new | ✓ | dazed, swaying, the head lolling |
| `knockdown`, `getup` | rig48 | | thrown down (hold the last pose while down), then up |
| `dead` | rig48 | | the fall; its last pose is the corpse |
| `corpse` | derived | ✓ | `dead`'s last pose, held |
| `revive` | rig48 | | up from the corpse |
| `fidget` | rig48 | | the idle's occasional break |
| `sit` | rig48, reworked | ✓ | seated so it reads from the game camera: hips on a seat **0.45 high, 0.25 behind the figure's origin** (put a stool or bench there), thighs level, knees forward, hands on the knees, a shield set down beside the left leg |
| `work` | rig48 | ✓ | town life at a station |
| `talk`, `startle`, `ponder`, `nod` | rig48 | | chats and scene emotes (`!` startle, `?` ponder, `heart` nod ...) |
| `hire` | rig48 | ✓ | a henchman waiting to be hired |
| `pull` | rig48 | | the Ebbkeeper's tether haul |
| `throw`, `toss` | rig48 | | the Warden's knife throw and toss |
| `gesture` | rig48 | | townsfolk's (and the Arcanist's) talking hands |
| `sweep` | new (town) | ✓ | a broom two-handed, the bristles swept across the ground in front; `holds` the broom |
| `hammer` | new (town) | ✓ | one-handed at a bench, the left hand steadying the piece; `beats.impact` is the blow; `holds` the hammer |
| `carry` | new (town) | ✓ | the walk with a crate held at the chest; `speed` as the walk's, a little slower; `holds` the crate |
| `carry_idle` | new (town) | ✓ | standing with the crate |
| `sell` | new (town) | ✓ | a basket on the left arm, the right hand offering and calling out to one side, then the other; `holds` the basket |
| `wave` | new (town) | | the right hand up, three waves, down (loop it for a long goodbye) |

Townsfolk get `idle`, `walk`, `run`, `turn_l`, `turn_r`, `gesture`, `sit`, `work`, `talk`, `startle`, `ponder`, `nod`, and the town clips `sweep`, `hammer`, `carry`, `carry_idle`, `sell`, `wave` (`town.py`, solved on each look's own body from its stance; the humanoid library has them too, on the Vanguard).

**Tools.** A clip that needs a tool carries `holds: {socket: piece}` in its meta (`sweep` → `figure_item_town_broom` on `socket_main`, `sell` → `figure_item_town_basket` on `socket_off` ...). While it plays, hide the figure's own items on those sockets (the elder's stick, the guard's spear) and hang the tool there with no offset; show them again when it ends. The rig does this (`rig/src/actors.ts` `dressFor`).

**Feet.** The feet are where rig48 solved them; nothing is foot-locked after the fact. `walk` and `run` are cycles whose planted foot travels back at `speed`, so played at that speed the feet stay put; at any other speed, scale playback. Idle stances and emotes keep the feet planted by construction (they are IK targets in rig48).

## Making a new figure from the base body

A figure is a **look**: data in rig48's schema, which the build reads.

```js
{ kind: 'hero' | 'townsfolk', props: 'adult' | 'kid',
  body: { hip, thigh, shin, waist, chest, shoulder, hipW, upper, fore, foot, ankle, hunch, bow, headUp, ... },  // over the props set
  face: { hx, hy, hz, skin, eyes, browC, jawW, ears, hair: { m, grow, mask, style: 'long', len }, beard: { m } },
  regions: { head|torso|legs: { light|medium|heavy: { geom: { pieces: [{ kit, ...params }] } } } },
  armors: { <armour>: { mats: { <mat>: { ramp } }, regions: {...} } },   // colourways and per-armour garments
  items: { <id>: { slot: 'main' | 'off', family, geom: { kit, ...params } } },
  loadout: { armor, main, off },
  geom: { mats: { <name>: { ramp: ['stone1', 'stone2', 'stone3', 'stone4'] } }, hands: <mat> } }
```

- **The body** is the head (with jaw, ears, nose and eyes), hair, beard, neck and hands; everything else is garments. Proportions are rig48's `ADULT` or `KID` with the look's `body` over them (a baker short and round, an elder hunched with `hunch`, a kid with `props: 'kid'`). Heroes keep the adult height; townsfolk and foes may change it.
- **Garments** are rig48's part kits (`families/figures/garments.py`): `trunk`, `hips`, `legs`, `arms`, `boots`, `robe`, `skirt`, `panel`, `tassets`, `pauldrons`, `collar`, `cowl`, `helm`, `nasal`, `crest`, `brim`, `tip`, `bun`, `knot`, `tail`, `slab`, `prop`. Each builds a few faceted tubes, ellipsoids or plates on the rest pose and skins them to the bone they ride.
- **Materials** name rig48 palette steps; `kit.py` `entry()` maps new-game's ramps onto the kit's (`stone` → `steel`, `earth` → `dirt`, `moss` → `grass`, `tide` → `shallows`, `ember` → `red`, `sun` → `gold`, `hex` → `purple`, class ramps as themselves). A part is painted the step rig48 lights it with most.
- **Items** are rig48's item kits (`families/figures/items.py`): `sword`, `axe`, `spear`, `hammer`, `rod`, `scythe`, `twin`, `staff` (knob, crook, lantern), `wand`, `deck`, `ribbon` (whip and coil), `bow` (with arrow and knife), `heater`, `round`, `focus` (orb or case), `lute`.

To add looks: put them in new-game's `tools/art/rig48/looks/` (or extend an existing one), then

```sh
LOOKS=vanguard,...,baker,kid bun tools/figures/dump_rig48.ts ~/code/new-game > families/figures/rig48_clips.json
make build FAMILY=figures
```

Every look in the snapshot is built: heroes and foes in three tiers, townsfolk once. A foe that isn't in rig48 can be written straight into the JSON's schema, or built in Python with `garments.figure()` on a `Ctx` of your own.

## At the farthest zoom

The game zooms out until a hero is about 17 px tall, five to seven pixels wide. Two things keep the ten professions apart there:
- **The pixel pass keeps characters' fills.** Up close a character's silhouette is a solid ink line; below 14 px per unit (`params.charInkPpu` in `rig/src/pixel.ts`) it is the figure's own colour darkened, as scenery's is, because an ink line each side would be most of a figure that narrow and every hero turned into the same black stick. A game drawing its own pixel pass should do the same.
- **Each look differs by value and silhouette, not only hue** (`families/figures/tuning.py`, the kit's changes over rig48's looks): the Ebbkeeper's coral shawl over a dark robe against the Mystic's light teal and long bright blades; the Arcanist's peaked violet hood and light mantle against the Bard's pale wide beret and pink doublet.

## Townsfolk, builds and the folk

The 25 named townsfolk are rig48's looks, built once (`figure_<name>`), each with its own motion library. For a town that doesn't repeat, `families/figures/folk.py` draws more from them:

- **Frames and builds.** `folk.FRAMES` are base bodies (`man` = rig48's adult, `woman`, `elder` with a hunch, `kid` = rig48's kid) and `folk.BUILDS` scale one: `height` scales the bone lengths (the head keeps its size), `girth` the shoulders, the hips and every garment's radii (`folk.fit`), so clothes stay on the body: `average`, `tall`, `short`, `stout`, `thin`, `broad`. `folk.body(B, build)` gives a body; any look can take one.
- **The draw.** Each `figure_folk_NN` takes a named townsperson as its template (its cut, its stance, its motion library: `clips` is `figure_anims_humanoid` then `figure_anims_<template>`), and varies it with a seeded draw: a build that suits the template's frame; each dyeable colour group recoloured from a muted town set (`folk.DYES`), leathers and greys only sometimes; skin one to three steps down the skin ramp; hair colour (greys and whites for elders), sometimes another template's cut, a beard on some men; and sometimes another template's headwear, or none. The guard, the priest and the crier are left out (their dress is who they are).
- **Why in the mesh.** Every colour is a palette atlas cell, so a folk figure reads the same through the pixel pass and at full resolution, with no runtime recolouring. `folk.COUNT` (64) and `folk.SEED` set the draw; it is the same on every machine.

A town of a hundred: the 25 named, the 64 folk, and the folk again where they stand far apart (the rig's `townsfolk_crowd` scene). A game picks a folk figure by name and plays it like any townsperson.

## Looking at them

```sh
make build FAMILY=figures
make preview FAMILY=figures            # the rig: every look idling, a row per tier (scenes figures, figures_far, figures_moves_<look>)
make figures                           # shots through the pixel pass into renders/figures/, and clip sheets
make look PIECES="figure_vanguard_medium figure_lancer_heavy"   # 4 yaws by day, 1 at dusk, posed in idle
```

`tools/figures/look.py` renders Blender sheets from the same build code: `lineup` (every look, any tier), `grid` (looks in rows: `LOOKS=town` the named townsfolk, `LOOKS=folk` the folk), `clips` (a look's clips, a row each, 8 moments across, a red bar over the impact, each clip's tools in hand) and `turn` (8 yaws). The rig's townsfolk scenes: `townsfolk`, `townsfolk_far`, `townsfolk_folk`, `townsfolk_crowd`, `townsfolk_crowd_far`, `townsfolk_moves` (`SCENE=<name> bun tools/figures/shots.ts <dir>`).
