# A castle's defences on the town wall's section, run by build.py with its helpers in scope (exec'd, so it shares
# build.py's names): the curtain as slices, a timber hoarding that sits on any span, a portcullis for the gatehouse,
# a barbican in front of it, and round towers with conical or spiked caps.
#
# Everything keeps the town wall's section (1.60 thick, the walk at 4.20, merlons 0.75 wide on a 1.25 rhythm with a
# crenel on every joint), so a curtain run takes gate_townwall_a, townwall_tower_a, the corners and the stairs, and
# the hoarding fits plain townwall spans as well as the curtain.
import parts as PP     # the props family's hull parts (lathe, hull) for cones and drums

CF, CD, CB = 'stone.102', 'stone.103', 'stone.104'   # the wall's calm face, its dressed stone, its dark base
HOARD = 'wood.001'

def mk(name, parts, cutters=()):
    """A piece from the shared parts plus hulls (lathed drums and cones). Cutters go last, after the hulls, as
    kitlib.piece cuts them (exact boolean, box cutters), then the UVs are laid again for the reveal faces."""
    ob = piece(name, [p for p in parts if p[0] != 'hull'])
    hs = [p for p in parts if p[0] == 'hull']
    if hs: PP.add_hulls(ob, hs)
    if not cutters: return ob
    me = ob.data
    for lo, hi in cutters:
        cm = bpy.data.meshes.new(name + '_cut'); co = bpy.data.objects.new(name + '_cut', cm)
        bpy.context.scene.collection.objects.link(co)
        cb = bmesh.new(); box(cb, lo, hi, 0); cb.to_mesh(cm); cb.free()
        mod = ob.modifiers.new('cut', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = co; mod.solver = 'EXACT'
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier='cut')
        bpy.data.objects.remove(co); bpy.data.meshes.remove(cm)
    names = [m.name if m else '' for m in me.materials]
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); planar_uvs(bm, names); bm.to_mesh(me); bm.free()
    return ob

# ---------------------------------------------------------------- the portcullis
# It hangs in a groove 0.45 out from the gatehouse's run line, between the drawbridge (on the outer face, 0.70) and
# the doors (0.56-0.66 in): a grid of oak bars, iron-shod points, iron straps. Lowered it closes the passage; raised,
# only its points and lowest rail hang below the arch, the rest in the chamber over the passage.
PC_Y = (0.36, 0.48)
def portcullis(lift=0.0):
    y0, y1 = PC_Y
    out = []
    xs = [-1.20 + 0.30 * k for k in range(9)]
    for x in xs:
        out.append(('wood', (x - 0.05, y0, 0.22 + lift), (x + 0.05, y1, 3.45 + lift), 'z'))
        out.append(('pxz', 'steel', [(x - 0.05, 0.22 + lift), (x + 0.05, 0.22 + lift), (x, 0.0 + lift)], y0 + 0.01, y1 - 0.01))   # the shod point
    for k, z in enumerate((0.42, 0.98, 1.54, 2.10, 2.66, 3.22)):
        out.append(('wood', (-1.34, y0 - 0.03, z + lift), (1.34, y0, z + 0.12 + lift), 'x'))
        out.append(('wood', (-1.34, y1, z + 0.06 + lift), (1.34, y1 + 0.03, z + 0.18 + lift), 'x'))
        if k % 2 == 0: out.append(('steel', (-1.34, y1 + 0.03, z + 0.08 + lift), (1.34, y1 + 0.05, z + 0.14 + lift), 'x'))
    return out

# ---------------------------------------------------------------- the curtain, as slices
# Each slice is the town wall span with a castle's foot and top: a battered talus to 1.60 on the outer face (the
# span's plinth stays on the walk side), dressed at its top; ends with a pilaster buttress. The mids differ so a long
# run never repeats one face: plain, arrow slits, worn, and a garderobe (the key, for the middle of an odd count).
TALUS = [(-1.72, 0.0), (0.55, 0.0), (0.55, 0.30), (0.04, 1.58), (-1.60, 1.58), (-1.72, 0.75)]
def curtain_body(x0, x1, merlons=None, chipped=()):
    p = [(CB, (x0, -1.72, -0.06), (x1, 0.62, 0.30), None),
         ('ext', CF, TALUS, x0, x1, 4),
         ('ext', CD, [(0.0, 1.54), (0.14, 1.54), (0.04, 1.70), (0.0, 1.70)], x0, x1, 4),
         (CF, (x0, -TD, 0.80), (x1, 0.0, 4.06), None),
         (CD, (x0, -0.44, 4.02), (x1, 0.10, 4.22), 'x'),
         (CF, (x0, -TD, 4.06), (x1, -0.40, WALK), None),
         (CD, (x0, -1.64, 4.10), (x1, -1.46, 4.42), 'x'),
         (CF, (x0, -0.40, 4.20), (x1, 0.0, 5.00), None),
         (CD, (x0, -0.46, 5.00), (x1, 0.06, 5.10), 'x')]
    for c in (merlons if merlons is not None else [x for x in (-0.625, 0.625) if x0 < x < x1]):
        if c in chipped:   # broken: lower, its cap gone, a fallen block on the walk
            p += [(CF, (c - 0.375, -0.40, 5.10), (c + 0.375, 0.0, 5.52), None), (CF, (c - 0.375, -0.40, 5.52), (c + 0.05, 0.0, 5.70), None)]
            continue
        p += [(CF, (c - 0.375, -0.40, 5.10), (c + 0.375, 0.0, 5.85), None), (CD, (c - 0.415, -0.44, 5.85), (c + 0.415, 0.04, 5.95), None)]
    return p

def crosslet(x, z0=5.22, z1=5.74, y=0.0):
    """An arrow slit through a merlon, with its cross arm."""
    return [('ink', (x - 0.05, y - 0.01, z0), (x + 0.05, y + 0.012, z1), None), ('ink', (x - 0.15, y - 0.01, (z0 + z1) / 2 - 0.04), (x + 0.15, y + 0.012, (z0 + z1) / 2 + 0.04), None)]

def pilaster(x0, x1, s):
    """A buttress at a run end: 0.40 proud of the face, stepping back in two set-offs, quoins on its outer edge."""
    xe = x0 if s < 0 else x1
    p = [(CF, (x0, 0.0, 0.30), (x1, 0.40, 2.60), None),
         ('ext', CD, [(0.0, 2.60), (0.42, 2.60), (0.22, 2.90), (0.0, 2.90)], x0, x1, 4),
         (CF, (x0, 0.0, 2.60), (x1, 0.22, 3.80), None),
         ('ext', CD, [(0.0, 3.80), (0.24, 3.80), (0.10, 4.02), (0.0, 4.02)], x0, x1, 4)]
    z, k = 0.34, 0
    while z < 2.55:
        a = 0.42 if k % 2 == 0 else 0.24
        lo, hi = sorted((xe + 0.02 * s, xe - a * s))
        p.append((CD, (lo, 0.20, z), (hi, 0.42, min(2.58, z + 0.52)), None)); z += 0.54; k += 1
    return p

def curtain(kind):
    h = 1.25
    if kind == 'l':
        return curtain_body(-h, h) + pilaster(-h, -h + 0.80, -1) + [putlog(0.40, 2.40, 0.0), putlog(0.20, 2.20, -TD, -1)]
    if kind == 'r':
        return curtain_body(-h, h) + pilaster(h - 0.80, h, 1) + [putlog(-0.50, 2.30, 0.0), putlog(-0.10, 2.40, -TD, -1)]
    if kind == 'mid_a':
        return curtain_body(-h, h) + [putlog(-0.70, 2.35, 0.0), putlog(0.85, 2.25, 0.0), putlog(0.10, 2.30, -TD, -1),
                                      (CB, (0.20, -0.01, 2.70), (0.95, 0.012, 3.15), None)]           # a refaced patch
    if kind == 'mid_slit':
        return (curtain_body(-h, h) + slit(-0.625, 2.10, 3.20) + slit(0.625, 2.30, 3.40) + crosslet(-0.625) + crosslet(0.625)
                + [putlog(0.0, 3.70, 0.0), putlog(-0.90, 2.30, -TD, -1), putlog(0.90, 2.30, -TD, -1)])
    if kind == 'mid_b':   # worn: a merlon broken down, its stone fallen on the walk, a crack patched, moss along the talus, a spout
        p = curtain_body(-h, h, chipped=(-0.625,))
        p += [(CF, (-0.55, -1.35, WALK), (-0.15, -1.05, WALK + 0.26), None), (CB, (0.35, -0.01, 1.85), (0.60, 0.012, 3.60), None),
              (CB, (-1.10, -0.01, 3.20), (-0.30, 0.012, 3.55), None),
              ('ext', 'pine', [(0.04, 1.70), (0.20, 1.70), (0.20, 1.73), (0.04, 1.73)], -1.0, 0.2, 4),
              (CB, (-0.07, -0.20, 4.25), (0.07, 0.45, 4.37), 'y'), ('ink', (-0.04, 0.44, 4.28), (0.04, 0.46, 4.34), None),
              (CB, (-0.05, 0.0, 2.6), (0.05, 0.012, 4.25), None)]          # the streak the spout leaves
        return p + [putlog(0.90, 2.40, 0.0), putlog(-0.40, 2.30, -TD, -1)]
    if kind == 'key_a':   # a garderobe corbelled out on the outer face: a stone closet on three corbels, its chute and stain
        p = curtain_body(-h, h)
        for k in range(3):
            p.append((CD, (-0.58 + 0.06 * (2 - k), 0.0, 2.10 + 0.22 * k), (0.58 - 0.06 * (2 - k), 0.20 + 0.20 * k, 2.32 + 0.22 * k), None))
        p += [(CF, (-0.62, 0.0, 2.76), (0.62, 0.86, 4.00), None), (CD, (-0.68, 0.0, 4.00), (0.68, 0.94, 4.14), None),
              ('ext', CB, [(0.0, 4.14), (0.94, 4.14), (0.0, 4.56)], -0.68, 0.68, 4),
              ('ink', (-0.05, 0.86, 3.20), (0.05, 0.875, 3.75), None), ('ink', (-0.20, 0.30, 2.10), (0.20, 0.62, 2.12), None),
              (CB, (-0.16, -0.01, 0.40), (0.16, 0.012, 2.10), None)]
        return p + [putlog(-0.95, 2.30, 0.0), putlog(0.95, 2.45, 0.0)]

# ---------------------------------------------------------------- the hoarding, as slices
# A timber gallery over the outer face, on joists through the parapet foot and struts from the face below: a floor
# with a drop slot along the wall (to drop stones on whoever is at the foot), a boarded front with shooting slots,
# and a board roof falling outward from posts on the walk. Its origin and run are the span's it sits on.
HY = 1.30            # the gallery's front face
HZ = 5.10            # its floor (the parapet coping's top)
def hz_roof(y): return 6.52 + (HY + 0.25 - y) * 0.36
def hoarding(kind):
    h = 1.25
    x0, x1 = (-h + 0.06, h) if kind == 'l' else ((-h, h - 0.06) if kind == 'r' else (-h, h))
    p = []
    for x in (-0.625, 0.625):   # joists out under the merlons, struts from the face below
        p += [('wood', (x - 0.08, -0.46, HZ - 0.20), (x + 0.08, HY + 0.12, HZ), 'y'),
              ('beam_y', 'wood', (0.0, 3.80), (HY - 0.10, HZ - 0.20), 0.14, (x - 0.07, x + 0.07))]
    p += [(HOARD, (x0, 0.32, HZ), (x1, HY, HZ + 0.07), 'x'),                                    # the floor, the slot left open by the wall
          (HOARD, (x0, HY - 0.12, HZ), (x1, HY, hz_roof(HY) - 0.02), 'z'),                         # the boarded front
          ('wood', (x0, HY - 0.02, HZ + 0.07), (x1, HY + 0.04, HZ + 0.22), 'x'), ('wood', (x0, HY - 0.02, hz_roof(HY) - 0.20), (x1, HY + 0.04, hz_roof(HY) - 0.06), 'x')]
    posts = {'l': (-h + 0.06, 0.0), 'r': (0.0, h - 0.06), 'mid_a': (0.0,), 'mid_b': (0.0,)}[kind]
    for x in posts:   # front posts and back posts on the walk; the back ones carry the roof's high edge
        a, b = (x, x + 0.14) if x <= -h + 0.1 else ((x - 0.14, x) if x >= h - 0.1 else (x - 0.07, x + 0.07))
        p += [('wood', (a, HY - 0.02, HZ), (b, HY + 0.06, hz_roof(HY)), 'z'), ('wood', (a, -1.42, WALK), (b, -1.28, hz_roof(-1.35)), 'z')]
    for x in (-h, h):    # half posts on each seam, so two slices make one post
        if (kind == 'l' and x < 0) or (kind == 'r' and x > 0): continue
        a, b = (x, x + 0.07) if x < 0 else (x - 0.07, x)
        p += [('wood', (a, HY - 0.02, HZ), (b, HY + 0.06, hz_roof(HY)), 'z'), ('wood', (a, -1.42, WALK), (b, -1.28, hz_roof(-1.35)), 'z')]
    p += [('wood', (x0, -1.44, hz_roof(-1.35) - 0.16), (x1, -1.26, hz_roof(-1.35)), 'x'),            # the back plate on its posts
          ('ext', 'steel.106', [(HY + 0.38, hz_roof(HY + 0.38)), (-1.55, hz_roof(-1.55)), (-1.55, hz_roof(-1.55) + 0.12), (HY + 0.38, hz_roof(HY + 0.38) + 0.12)], x0 - (0.06 if kind == 'l' else 0), x1 + (0.06 if kind == 'r' else 0), 4)]
    slots = {'l': (0.10, 0.80), 'r': (-0.85, -0.15), 'mid_a': (-0.35, 0.80), 'mid_b': (-0.95, 0.30)}[kind]
    for x in slots: p.append(('ink', (x - 0.06, HY + 0.005, HZ + 0.55), (x + 0.06, HY + 0.02, HZ + 1.10), None))
    if kind == 'mid_b':   # a board gone from the front and two new ones, paler, nailed over a hole
        p += [('ink', (0.62, HY - 0.10, HZ + 0.30), (0.78, HY + 0.005, HZ + 1.30), None),
              ('wood', (-0.40, HY + 0.005, HZ + 0.30), (0.10, HY + 0.04, HZ + 0.44), 'x'), ('wood', (-0.40, HY + 0.005, HZ + 0.62), (0.10, HY + 0.04, HZ + 0.76), 'x')]
    if kind in ('l', 'r'):   # the boarded end of the gallery
        xe0, xe1 = (x0, x0 + 0.08) if kind == 'l' else (x1 - 0.08, x1)
        p.append(('ext', HOARD, [(0.0, HZ), (HY, HZ), (HY, hz_roof(HY)), (0.0, hz_roof(0.0))], xe0, xe1, 3))
    return p

# ---------------------------------------------------------------- the barbican
# A walled forecourt in front of gate_townwall_a, on its origin: two side walls run out from the gatehouse face
# (y = 0.70) to an outer gate between two drum towers, so whoever reaches the gate has walls on three sides. The
# passage is the gate's, 2.6 wide, its outer arch stepped like the gate's, a portcullis groove and a box machicolation
# over it. Lower than the town wall (walk 3.50), so the gatehouse stands over it.
BW = 3.50                  # its walk
BY0, BY1 = 0.66, 7.60      # from inside the gatehouse face to the outer gate's face
DRUM = 1.55
def barbican():
    p = []
    STEPS = [(1.30, 2.60), (1.10, 3.00), (0.80, 3.25), (0.40, 3.40)]
    for s in (-1, 1):
        xa, xb = sorted((s * 1.30, s * 2.30))
        p += [(CB, (xa - 0.06 if s < 0 else xa, BY0, -0.06), (xb if s < 0 else xb + 0.06, BY1 - 1.0, 0.45), None),
              (CF, (xa, BY0, 0.45), (xb, BY1 - 1.0, BW), None), (CD, (xa - 0.04, BY0, BW - 0.20), (xb + 0.04, BY1 - 1.0, BW), None)]
        ox = s * 2.30   # parapet on the outer edge of each side wall, merlons on a 1.25 rhythm
        pa, pb = sorted((ox, ox - s * 0.40))
        p += [(CF, (pa, BY0, BW), (pb, BY1 - 1.0, BW + 0.75), None), (CD, (pa - 0.04, BY0, BW + 0.75), (pb + 0.04, BY1 - 1.0, BW + 0.85), None)]
        for k in range(4):
            y = BY0 + 0.80 + 1.25 * k
            p += [(CF, (pa, y - 0.375, BW + 0.85), (pb, y + 0.375, BW + 1.55), None), (CD, (pa - 0.04, y - 0.415, BW + 1.55), (pb + 0.04, y + 0.415, BW + 1.63), None)]
        for y, z in ((1.80, 1.20), (3.70, 1.40), (5.20, 1.10)):   # slits on the passage side: the forecourt is a killing ground
            ya, yb = sorted((s * 1.30 - s * 0.012, s * 1.30 + s * 0.012))
            p += [('ink', (ya, y - 0.05, z), (yb, y + 0.05, z + 0.95), None)]
        for y, z in ((2.40, 1.50), (4.60, 1.70)):                 # and on the outer face
            ya, yb = sorted((s * 2.30 - s * 0.012, s * 2.30 + s * 0.012))
            p += [('ink', (ya, y - 0.05, z), (yb, y + 0.05, z + 0.90), None)]
        p += hull_drum(s * 2.75, BY1 - 0.85)
    # the outer gate block between the drums, its stepped arch and the walk over it
    p += [(CB, (-2.40, BY1 - 1.0, -0.06), (2.40, BY1 + 0.10, 0.45), None)]
    for s in (-1, 1):
        lo, hi = sorted((s * 2.40, s * 1.30)); p.append((CF, (lo, BY1 - 1.0, 0.45), (hi, BY1, BW + 0.60), None))
        for k, (hw, zh) in enumerate(STEPS):
            nxt = STEPS[k + 1][0] if k + 1 < len(STEPS) else 0.0
            lo, hi = sorted((s * hw, s * nxt)); p.append((CF, (lo, BY1 - 1.0, zh), (hi, BY1, BW + 0.60), None))
    for yy0, yy1 in ((BY1, BY1 + 0.10), (BY1 - 1.10, BY1 - 1.0)):
        p += [(CD, (-1.45, yy0, 0.45), (-1.30, yy1, 2.60), None), (CD, (1.30, yy0, 0.45), (1.45, yy1, 2.60), None),
              (CD, (-1.45, yy0, 2.60), (-1.10, yy1, 3.15), None), (CD, (1.10, yy0, 2.60), (1.45, yy1, 3.15), None),
              (CD, (-1.25, yy0, 3.00), (-0.80, yy1, 3.45), None), (CD, (0.80, yy0, 3.00), (1.25, yy1, 3.45), None),
              (CD, (-0.95, yy0, 3.25), (-0.40, yy1, 3.65), None), (CD, (0.40, yy0, 3.25), (0.95, yy1, 3.65), None),
              (CD, (-0.55, yy0, 3.40), (0.55, yy1, 3.80), None)]
    p += [('ink', (-1.32, BY1 - 0.62, 2.58), (1.32, BY1 - 0.48, 2.62), None)]          # the portcullis groove in the soffit
    p += [(CF, (-2.40, BY1 - 0.30, BW + 0.60), (2.40, BY1, BW + 1.35), None), (CD, (-2.44, BY1 - 0.34, BW + 1.35), (2.44, BY1 + 0.04, BW + 1.45), None)]
    for x in (-1.875, -0.625, 0.625, 1.875):
        p += [(CF, (x - 0.375, BY1 - 0.30, BW + 1.45), (x + 0.375, BY1, BW + 2.15), None), (CD, (x - 0.415, BY1 - 0.34, BW + 2.15), (x + 0.415, BY1 + 0.04, BW + 2.23), None)]
    # a box machicolation over the arch on two long corbels
    p += [(CD, (-0.75, BY1, BW - 0.55), (-0.55, BY1 + 0.60, BW + 0.60), None), (CD, (0.55, BY1, BW - 0.55), (0.75, BY1 + 0.60, BW + 0.60), None),
          (CF, (-0.75, BY1 + 0.40, BW + 0.60), (0.75, BY1 + 0.62, BW + 1.50), None), (CD, (-0.80, BY1 - 0.02, BW + 1.50), (0.80, BY1 + 0.66, BW + 1.60), None),
          ('ink', (-0.55, BY1, BW + 0.55), (0.55, BY1 + 0.40, BW + 0.60), None), ('ink', (-0.05, BY1 + 0.62, BW + 0.80), (0.05, BY1 + 0.635, BW + 1.30), None)]
    # the forecourt's walk behind the outer parapet
    p += [(CF, (-1.30, BY1 - 1.0, BW + 0.40), (1.30, BY1 - 0.30, BW + 0.60), None)]
    return p

def hull_drum(cx, cy):
    """One of the barbican's drum towers (a hull list): a battered foot, the drum to 6.2, a crenellated top."""
    out = [PP.lathe(CB, [(-0.06, DRUM + 0.30), (0.45, DRUM + 0.30)], 14, c=(cx, cy, 0), grain=0),
           PP.lathe(CF, [(0.45, DRUM + 0.30), (1.40, DRUM), (6.00, DRUM)], 14, c=(cx, cy, 0), grain=0),
           PP.lathe(CD, [(BW - 0.20, DRUM + 0.08), (BW, DRUM + 0.08)], 14, c=(cx, cy, 0), grain=0),
           PP.lathe(CD, [(6.00, DRUM + 0.10), (6.14, DRUM + 0.10)], 14, c=(cx, cy, 0), grain=0)]
    for k in range(14):   # merlons on alternate facets
        if k % 2: continue
        a0, a1 = math.radians(360 / 14 * k), math.radians(360 / 14 * (k + 1))
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a), z) for r in (DRUM - 0.35, DRUM + 0.02) for a in (a0, a1) for z in (6.14, 6.86)]
        out.append(PP.hull(CF, pts, 0))
        out.append(PP.hull(CD, [(cx + r * math.cos(a), cy + r * math.sin(a), z) for r in (DRUM - 0.39, DRUM + 0.06) for a in (a0, a1) for z in (6.86, 6.94)], 0))
    for a, z in ((60, 2.0), (0, 4.2), (110, 4.0), (-30, 2.3)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(PP.hull('ink', [(cx + ca * r - sa * u, cy + sa * r + ca * u, zz) for r in (DRUM - 0.05, DRUM + 0.015) for u in (-0.05, 0.05) for zz in (z, z + 0.95)], 0))
    return out

# ---------------------------------------------------------------- round towers and caps
# townwall_tower_round_a stands over a span joint like townwall_tower_a, a drum 4.6 across centred 0.4 inside the
# run line (so it stands 1.9 proud outside and 1.1 behind the walk); the walk tunnels through it. The corner tower
# stands on the outside corner, its centre out on the diagonal. A cap goes on either: a slate cone on its own drum
# over the parapet, or (on townwall_tower_a) a spiked pyramid.
RT_R, RT_C, RT_TOP = 2.30, -0.40, 7.60
def round_body(cx, cy, door_face):
    p = [PP.lathe(CB, [(-0.06, RT_R + 0.45), (0.35, RT_R + 0.45)], 16, c=(cx, cy, 0), grain=0),
         PP.lathe(CF, [(0.35, RT_R + 0.45), (1.60, RT_R + 0.02)], 16, c=(cx, cy, 0), grain=0),
         PP.lathe(CD, [(1.56, RT_R + 0.08), (1.70, RT_R + 0.08)], 16, c=(cx, cy, 0), grain=0),
         ('pxy', CF, ngon(cx, cy, RT_R, 16), 1.60, RT_TOP),
         ('pxy', CD, ngon(cx, cy, RT_R + 0.08, 16), 4.02, 4.22),
         ('pxy', CD, ngon(cx, cy, RT_R + 0.10, 16), RT_TOP, RT_TOP + 0.10)]
    p += ring(cx, cy, RT_R - 0.40, RT_R, RT_TOP + 0.10, RT_TOP + 0.85, CF, 16, keep=lambda i: i % 2 == 0)
    p += ring(cx, cy, RT_R - 0.44, RT_R + 0.04, RT_TOP + 0.85, RT_TOP + 0.93, CD, 16, keep=lambda i: i % 2 == 0)
    for a, z, h in ((90, 2.20, 1.0), (90, 5.40, 0.9), (40, 3.00, 0.9), (140, 3.30, 0.9), (20, 5.70, 0.8), (160, 5.20, 0.8), (65, 6.40, 0.7)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.append(PP.hull('ink', [(cx + ca * r - sa * u, cy + sa * r + ca * u, zz) for r in (RT_R - 0.06, RT_R + 0.015) for u in (-0.05, 0.05) for zz in (z, z + h)], 0))
    # the door at the foot, on the walk side (door_face: its bearing in degrees, 0 = +X)
    ca, sa = math.cos(math.radians(door_face)), math.sin(math.radians(door_face))
    P_ = lambda r, u, z: (cx + ca * r - sa * u, cy + sa * r + ca * u, z)
    p += [PP.hull(CD, [P_(r, u, z) for r in (RT_R - 0.10, RT_R + 0.08) for u in (-0.70, 0.70) for z in (0.0, 2.75)], 0),
          PP.hull('wood.001', [P_(r, u, z) for r in (RT_R - 0.10, RT_R + 0.12) for u in (-0.50, 0.50) for z in (0.12, 2.45)], 3),
          PP.hull(CD, [P_(r, u, z) for r in (RT_R, RT_R + 0.70) for u in (-0.70, 0.70) for z in (-0.06, 0.12)], 0)]
    return p

def clip_plan(poly, keep):
    """A convex plan polygon cut by a half-plane: keep(x, y) -> signed distance, kept where >= 0."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        da, db = keep(*a), keep(*b)
        if da >= 0: out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db); out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out

def tower_round():
    """The walk's tunnel is built round, not cut: the drum at the walk's height is two slices either side of it."""
    p = [q for q in round_body(0.0, RT_C, -90) if not (q[0] == 'pxy' and q[1] == CF and q[3] == 1.60)]
    drum = ngon(0.0, RT_C, RT_R, 16)
    p += [('pxy', CF, drum, 1.60, WALK), ('pxy', CF, drum, 6.10, RT_TOP),
          ('pxy', CF, clip_plan(drum, lambda x, y: y + 0.55), WALK, 6.10), ('pxy', CF, clip_plan(drum, lambda x, y: -1.45 - y), WALK, 6.10)]
    return p, []

def tower_corner_round():
    """On an outside corner: the drum's centre 0.75 in along both runs from the corner point, so it wraps the corner
    and both runs butt into it; each walk ends at an arched door into the tower."""
    c = -0.75
    p = round_body(c, c, -135)
    for a in (186.2, 263.8):   # where each walk's centre line (0.95 behind its outer face) meets the drum
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        P_ = lambda r, u, z: (c + ca * r - sa * u, c + sa * r + ca * u, z)
        p += [PP.hull(CD, [P_(r, u, z) for r in (RT_R - 0.10, RT_R + 0.06) for u, z in ((-0.62, WALK), (0.62, WALK), (-0.62, WALK + 2.05), (0.62, WALK + 2.05), (0.0, WALK + 2.45))], 0),
              PP.hull('ink', [P_(r, u, z) for r in (RT_R - 0.10, RT_R + 0.09) for u, z in ((-0.42, WALK), (0.42, WALK), (-0.42, WALK + 1.90), (0.42, WALK + 1.90), (0.0, WALK + 2.25))], 0)]
    return p, []

def cap_cone(cx, cy):
    """A slate cone on its own short drum, standing inside the tower's merlons with its eaves out over them."""
    z0 = RT_TOP + 0.10
    return [('pxy', CF, ngon(cx, cy, RT_R - 0.50, 16), z0, z0 + 1.20),
            PP.lathe(CD, [(z0 + 1.20, RT_R + 0.05), (z0 + 1.32, RT_R + 0.05)], 16, c=(cx, cy, 0), grain=0),
            PP.lathe('steel.106', [(z0 + 1.32, RT_R + 0.35), (z0 + 1.55, RT_R + 0.18), (z0 + 6.20, 0.07)], 16, c=(cx, cy, 0), grain=4),
            ('steel', (cx - 0.03, cy - 0.03, z0 + 6.05), (cx + 0.03, cy + 0.03, z0 + 7.00), None),
            PP.lathe('gold', [(z0 + 6.55, 0.10), (z0 + 6.68, 0.10)], 8, c=(cx, cy, 0), grain=0),
            PP.hull('red', [(cx + 0.03, cy - 0.01, z0 + 6.70), (cx + 0.03, cy + 0.01, z0 + 6.70), (cx + 0.03, cy - 0.01, z0 + 6.98), (cx + 0.03, cy + 0.01, z0 + 6.98), (cx + 0.62, cy, z0 + 6.84)], 0)]

TQ = (-1.8, -2.3, 1.8, 1.1)    # townwall_tower_a's body in plan
def cap_spike():
    """A tall spiked pyramid of slate for townwall_tower_a, on a curb inside its merlons, eaves out over them, a lead
    roll on each hip and an iron spike with a ball."""
    x0, y0, x1, y1 = TQ
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    z0 = 6.50
    e = 0.30
    out = [(CF, (x0 + 0.40, y0 + 0.40, z0), (x1 - 0.40, y1 - 0.40, z0 + 1.10), None),
           (CD, (x0 - 0.04, y0 - 0.04, z0 + 1.10), (x1 + 0.04, y1 + 0.04, z0 + 1.22), None),
           PP.hull('steel.106', [(x, y, z0 + 1.22) for x in (x0 - e, x1 + e) for y in (y0 - e, y1 + e)] + [(x, y, z0 + 1.36) for x in (x0 - e, x1 + e) for y in (y0 - e, y1 + e)] + [(cx, cy, z0 + 7.2)], 4)]
    for x in (x0 - e, x1 + e):
        for y in (y0 - e, y1 + e):
            out.append(PP.hull('steel', [(x + dx, y + dy, z0 + 1.32) for dx, dy in ((0.06, 0), (-0.06, 0), (0, 0.06), (0, -0.06))] + [(cx + dx, cy + dy, z0 + 7.24) for dx, dy in ((0.06, 0), (-0.06, 0), (0, 0.06), (0, -0.06))], 0))
    out += [('steel', (cx - 0.04, cy - 0.04, z0 + 7.0), (cx + 0.04, cy + 0.04, z0 + 8.3), None), PP.lathe('gold', [(z0 + 7.45, 0.12), (z0 + 7.62, 0.12)], 8, c=(cx, cy, 0), grain=0)]
    # a lucarne on the outer slope: a small gabled window for the watch
    out += [PP.hull('wood.001', [(x, y, z) for x in (cx - 0.35, cx + 0.35) for y, z in ((y1 - 0.20, z0 + 2.5), (y1 + 0.35, z0 + 1.9), (y1 + 0.35, z0 + 2.65), (y1 - 0.20, z0 + 2.95))], 0),
            ('ink', (cx - 0.16, y1 + 0.35, z0 + 2.00), (cx + 0.16, y1 + 0.37, z0 + 2.45), None)]
    return out

def castle_line_pieces():
    P = []
    P.append(piece('gate_townwall_portcullis_a', portcullis()))
    P.append(piece('gate_townwall_portcullis_up_a', portcullis(2.18)))
    for v in ('l', 'mid_a', 'mid_slit', 'mid_b', 'key_a', 'r'): P.append(piece(f'townwall_curtain_{v}', curtain(v)))
    for v in ('l', 'mid_a', 'mid_b', 'r'): P.append(piece(f'townwall_hoarding_{v}', hoarding(v)))
    P.append(mk('gate_barbican_a', barbican()))
    tp, cut = tower_round(); P.append(mk('townwall_tower_round_a', tp, cut))
    tp, cut = tower_corner_round(); P.append(mk('townwall_tower_corner_round_a', tp, cut))
    P.append(mk('townwall_tower_round_cone_a', cap_cone(0.0, RT_C)))
    P.append(mk('townwall_tower_corner_round_cone_a', cap_cone(-0.75, -0.75)))
    P.append(mk('townwall_tower_spike_a', cap_spike()))
    return P

CASTLE_LINE_LAYER = {'gate_barbican_a': 'whole', 'townwall_tower_round_cone_a': 'roof', 'townwall_tower_corner_round_cone_a': 'roof', 'townwall_tower_spike_a': 'roof'}
CASTLE_LINE_LAYER.update({f'townwall_hoarding_{v}': 'roof' for v in ('l', 'mid_a', 'mid_b', 'r')})

def castle_line_meta(M):
    PCN = 'the portcullis in its groove 0.45 out from the run line, between the drawbridge and the doors'
    M['gate_townwall_portcullis_a'] = {'slot': 'line_insert', 'fits': 'gate_townwall_a', 'origin': "the gate's origin and turn", 'state': 'down',
                                       'note': f'{PCN}: lowered, an oak grid on iron-shod points closing the passage (2.6 x 2.6)'}
    M['gate_townwall_portcullis_up_a'] = {'slot': 'line_insert', 'fits': 'gate_townwall_a', 'origin': "the gate's origin and turn", 'state': 'up', 'variant_of': 'gate_townwall_portcullis_a',
                                          'note': f'{PCN}: raised 2.18, only its points and lowest rail showing under the arch'}
    CN = {'l': ('l', 'the left end: a pilaster buttress at its left end with quoins and two set-offs'),
          'r': ('r', 'the right end: the buttress at its right end'),
          'mid_a': ('mid', 'plain, put-log holes and a refaced patch'),
          'mid_slit': ('mid', 'arrow slits in the face and crosslet slits through both merlons'),
          'mid_b': ('mid', 'worn: a merlon broken down and its stone fallen on the walk, a patched crack, a spout and its streak, moss on the talus'),
          'key_a': ('key', 'a garderobe corbelled out on the face, its chute and stain: for the middle of an odd count')}
    for v, (part, note) in CN.items():
        M[f'townwall_curtain_{v}'] = dict(span('townwall', 2.5, 5.95, TD + 0.55, TW_FACES, base(0.60, -1.70) + TW_WALK(), walk=WALK),
                                          **slice_meta(part, 'townwall_curtain', 2.5),
                                          note=f'castle curtain on the town wall\'s section (takes its gates, towers, corners and stairs), a battered talus 0.55 out at the foot: {note}',
                                          **({'variant_of': 'townwall_curtain_mid_a'} if v in ('mid_slit', 'mid_b') else {}))
    HN = {'l': ('l', 'the left end, boarded shut'), 'r': ('r', 'the right end, boarded shut'), 'mid_a': ('mid', 'two shooting slots'),
          'mid_b': ('mid', 'a board gone and two paler ones nailed over a hole')}
    for v, (part, note) in HN.items():
        M[f'townwall_hoarding_{v}'] = dict({'slot': 'line_top', 'fits': ['townwall_span_*', 'townwall_curtain_*'], 'line': 'townwall', 'size': [2.5, 7.6], 'depth': HY + 1.55,
                                            'origin': 'the span\'s origin and turn: it sits on the span\'s parapet',
                                            'note': f'a timber hoarding: a gallery 1.3 out over the outer face on joists and struts, a drop slot along the wall, a board front, a slate roof falling outward from posts on the walk; {note}'},
                                           **slice_meta(part, 'townwall_hoarding', 2.5), **({'variant_of': 'townwall_hoarding_mid_a'} if v == 'mid_b' else {}))
    M['gate_barbican_a'] = {'slot': 'line_gate_out', 'line': 'townwall', 'fits': 'gate_townwall_a', 'size': [7.4, 6.94], 'depth': 8.2, 'opening': 2.6, 'clear_height': 2.6, 'walk': BW,
                            'origin': "the gate's origin and turn: it stands out in front of the gatehouse (-Z in glTF), from its face to 8.6 out",
                            'decor': [{'name': 'gate', 'side': 'outside', 'at': g(0, BY1 + 0.6, 0), 'facing': OUT_DIR}],
                            'note': 'a barbican: two side walls (walk 3.5) out from the gatehouse face to an outer gate between two drum towers (to 6.9), the same stepped arch with a portcullis groove and a box machicolation over it, slits into the forecourt'}
    M['townwall_tower_round_a'] = {'slot': 'line_tower', 'line': 'townwall', 'size': [5.5, 8.53], 'origin': 'on the run line, centred on a span joint (covers 2.3 each way)', 'faces': TW_FACES, 'walk': WALK,
                                   'decor': [{'name': 'tower_top', 'at': g(0, RT_C, RT_TOP), 'facing': UP}],
                                   'note': 'a drum tower 4.6 across over a span joint, 1.9 proud outside: battered foot, slits, crenellated top; the walk tunnels through; its door at the foot on the town side. Takes townwall_tower_round_cone_a'}
    M['townwall_tower_corner_round_a'] = dict({'slot': 'line_corner', 'line': 'townwall', 'size': [5.5, 8.53], 'faces': TW_FACES, 'walk': WALK,
                                               'decor': [{'name': 'tower_top', 'at': g(-0.75, -0.75, RT_TOP), 'facing': UP}],
                                               'note': 'a drum tower on an outside corner, its centre 0.75 in along both runs: both runs butt into it and the walk turns inside it. Takes townwall_tower_corner_round_cone_a'}, **CORNER_OUT)
    M['townwall_tower_round_cone_a'] = {'slot': 'line_tower_cap', 'fits': 'townwall_tower_round_a', 'origin': 'the tower\'s origin', 'size': [5.3, 14.6],
                                        'note': 'a slate cone on a short drum inside the merlons, its eaves out over them, to 13.9 with a ball and a red vane'}
    M['townwall_tower_corner_round_cone_a'] = dict(M['townwall_tower_round_cone_a'], fits='townwall_tower_corner_round_a', variant_of='townwall_tower_round_cone_a')
    M['townwall_tower_spike_a'] = {'slot': 'line_tower_cap', 'fits': 'townwall_tower_a', 'origin': 'the tower\'s origin', 'size': [4.2, 14.8],
                                   'note': 'a spiked slate pyramid on a curb inside the merlons, lead hips, a lucarne on its outer slope and an iron spike to 14.8'}
