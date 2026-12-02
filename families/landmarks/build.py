"""Family: landmarks. One-off structures off the bay grid that give a town a centre
or a skyline: a windmill now; later a chapel's bell-cote, a watermill's wheel, barn and stable doors
and market-hall parts. Walls and roofs on the bay grid come from the houses family; the recipes that
compose them live in viewer/src/gen/landmarks.ts.

  python3 families/landmarks/draw.py
  blender -b -P families/landmarks/build.py     (or: make build FAMILY=landmarks)

Frame (Blender, Z up): origin bottom centre; a landmark's front (its door) faces +Y here, -Z in glTF.
Parts of one landmark share one origin and are placed together. Rotating parts carry
`rotor: {axis, centre, rpm}` in the glTF frame; the viewer spins them.
Reference (look only): Quaternius Medieval Village and other village packs.
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
sys.path.insert(0, os.path.join(HERE, '..', 'props'))
from kitlib import *
from parts import *

MATS.update({'dirt.301': 'props/burlap', 'bone.601': 'landmarks/sailcloth', 'wood.601': 'landmarks/boards_tarred', 'steel.601': 'landmarks/slate_scales', 'steel.602': 'landmarks/slate_quiet'})
STONE, ASHLAR, TIMBER, PLANK, IRON, SAIL, TAR = 'stone', 'stone.001', 'wood', 'wood.001', 'steel', 'bone.601', 'wood.601'
META = {'pieces': {}}
P = lambda name, parts: make(name, parts, META)

# ---------------------------------------------------------------- windmill (a stone tower mill)
TOWER = [(0.0, 2.30), (6.0, 1.75)]     # (height, radius) of the tower's outer face, 12 sides
def tower_r(z): return TOWER[0][1] + (TOWER[1][1] - TOWER[0][1]) * z / TOWER[1][0]
SHAFT = (0.0, 2.65, 6.55)              # where the windshaft leaves the cap (Blender), the sails' centre

def on_face(a_deg, z, w, h, d, mat, out=0.02):
    """A box on the tower's face at bearing a (0 = +Y, the front), centred at height z: w wide, h tall,
    d deep, standing out from the face by `out`. The face is sloped, so it reaches back into the wall."""
    a = math.radians(a_deg); r = tower_r(z) + out
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for u in (-w / 2, w / 2):
        for v in (-h / 2, h / 2):
            for dd in (-d, 0.0):
                rr = tower_r(z + v) + out + dd
                pts.append((sa * rr + ca * u, ca * rr - sa * u, z + v))
    return hull(mat, pts)

def windmill_tower():
    ps = [lathe(STONE, TOWER, 12, rot=0, grain=0), lathe(ASHLAR, [(0.0, 2.48), (0.42, 2.45)], 12, rot=0, grain=0),   # tower and its plinth
          lathe(ASHLAR, [(5.86, 1.86), (6.02, 1.86)], 12, rot=0, grain=0)]                                               # the curb ring the cap turns on
    ps += [on_face(0, 1.20, 1.10, 2.10, 0.30, 'ink', -0.10), on_face(0, 1.14, 0.92, 2.02, 0.20, PLANK, -0.02),               # door recess and leaf
           on_face(0, 2.30, 1.40, 0.18, 0.40, ASHLAR, 0.0)]                                                                      # lintel
    for side in (-1, 1): ps.append(on_face(side * 17.0, 1.15, 0.14, 2.30, 0.30, ASHLAR, 0.0))                                # jambs
    for a, z in ((0, 3.45), (0, 4.90), (90, 2.70), (270, 2.70), (90, 4.30), (180, 3.70), (270, 5.10)):
        ps += [on_face(a, z, 0.46, 0.62, 0.30, ASHLAR, 0.0), on_face(a, z, 0.30, 0.46, 0.30, 'ink', 0.01)]                    # windows in dressed surrounds
    ps.append(lathe(ASHLAR, [(0.0, 0.70), (0.20, 0.70)], 8, c=(0, 2.9, 0), grain=0))                                          # a door step
    return ps

def windmill_cap():
    """A boarded boat-shaped cap on the curb, its long axis along Y, the windshaft out at the front."""
    pts = []
    for y, rx, z0, z1 in ((-2.10, 0.30, 6.00, 6.70), (-1.60, 1.50, 6.00, 7.10), (0.0, 1.95, 6.00, 7.45), (1.60, 1.50, 6.00, 7.10), (2.20, 0.40, 6.00, 6.80)):
        for sx in (-1, 1): pts += [(sx * rx, y, z0), (sx * rx * 0.55, y, z1 - 0.35)]
        pts.append((0.0, y, z1))
    ps = [hull(TAR, pts, 3), lathe(TIMBER, [(1.90, 0.20), (2.70, 0.18)], 8, axis='y', c=(0, 0, SHAFT[2]), grain=2),            # windshaft
          lathe(IRON, [(2.55, 0.30), (2.75, 0.30)], 8, axis='y', c=(0, 0, SHAFT[2]), grain=0),                                    # poll end
          rod(TIMBER, (-1.80, 6.05), (-3.60, 1.20), 0.16, (-0.08, 0.08), plane='y'),                                               # the tail pole, to turn the cap
          rod(TIMBER, (-1.50, 6.05), (-3.30, 2.40), 0.10, (-0.60, -0.50), plane='y'), rod(TIMBER, (-1.50, 6.05), (-3.30, 2.40), 0.10, (0.50, 0.60), plane='y')]
    ps.append(lathe(TIMBER, [(0.0, 0.30), (0.25, 0.30)], 8, c=(0, -3.62, 0), grain=0))   # the tail pole's wheel post at the ground
    return ps

def windmill_sails():
    """Four lattice sails on crossed stocks, cloth spread on the trailing side, in the X-Z plane at the
    front of the cap (y = 2.75). They turn about the windshaft (rotor in the metadata)."""
    cx, cy, cz = SHAFT[0], 2.78, SHAFT[2]
    ps = [lathe(IRON, [(cy - 0.08, 0.22), (cy + 0.08, 0.22)], 8, axis='y', c=(cx, 0, cz), grain=0)]
    for k in range(4):
        a = math.radians(45 + 90 * k); ca, sa = math.cos(a), math.sin(a)
        pa, pb = (-sa, ca), (sa, -ca)
        R0, R1 = 0.35, 5.30
        P2 = lambda r, o, dy: (cx + ca * r + pa[0] * o, cy + dy, cz + sa * r + pa[1] * o)
        ps.append(hull(TIMBER, [P2(r, o, dy) for r in (R0, R1) for o in (-0.08, 0.08) for dy in (-0.08, 0.08)], 1))                # the whip
        ps.append(hull(SAIL, [P2(r, o, dy) for r, w in ((1.30, 0.85), (5.10, 1.00)) for o in (0.12, 0.12 + w) for dy in (0.06, 0.10)], 1))   # cloth
        ps.append(hull(TIMBER, [P2(r, o, dy) for r in (1.20, 5.20) for o in (1.00, 1.16) for dy in (0.0, 0.12)], 1))                  # the outer sail bar
        for r in (1.6, 2.6, 3.6, 4.6):   # cross bars over the cloth
            ps.append(hull(TIMBER, [P2(rr, o, dy) for rr in (r - 0.05, r + 0.05) for o in (0.08, 1.12) for dy in (0.10, 0.16)], 2))
    return ps

def windmill_gallery():
    """A timber reefing stage round the tower at 2.6, on brackets, with a rail: for climbing to the sails."""
    z = 2.60
    ps = ring(PLANK, [(z, tower_r(z) + 0.90), (z + 0.10, tower_r(z) + 0.90)], 0.95, 12, rot=0, grain=0)
    for k in range(12):
        a = math.radians(30 * k); ca, sa = math.cos(a), math.sin(a)
        r0 = tower_r(z - 0.6)
        ps.append(hull(TIMBER, [(sa * rr + ca * u, ca * rr - sa * u, zz) for rr, zz in ((r0, z - 0.6), (r0, z), (tower_r(z) + 0.85, z)) for u in (-0.05, 0.05)]))
        if k % 2 == 0:
            rr = tower_r(z) + 0.85
            ps.append(hull(TIMBER, [(sa * rr + ca * u, ca * rr - sa * u, zz) for u in (-0.04, 0.04) for zz in (z + 0.10, z + 1.00)] + [(sa * (rr - 0.08) + ca * u, ca * (rr - 0.08) - sa * u, zz) for u in (-0.04, 0.04) for zz in (z + 0.10, z + 1.00)]))
    ps += ring(TIMBER, [(z + 0.92, tower_r(z) + 0.90), (z + 1.00, tower_r(z) + 0.90)], 0.08, 12, rot=0, grain=0)
    return ps


# ---------------------------------------------------------------- watermill: an undershot wheel
# Origin: the water_edge point on edge_millrace_a (on the race's centre line, on the water
# surface). The axle stands 1.0 above it, across the race (Blender Y = glTF Z); water flows +X.
WR, WAX = 1.60, 1.00   # wheel radius, axle height above the water
def waterwheel():
    ps = []
    for y0 in (-0.34, 0.26):   # two rims of 16 segments
        ps += ring(TIMBER, [(y0, WR), (y0 + 0.08, WR)], 0.14, 16, axis='y', c=(0, 0, WAX), grain=0)
        for a in range(0, 180, 30):   # six spokes per side, as three diameters
            ca, sa = math.cos(math.radians(a + 15)), math.sin(math.radians(a + 15)); L = WR - 0.12
            ps.append(hull(TIMBER, [(ca * L * s_ - sa * w, y0 + dy, WAX + sa * L * s_ + ca * w) for s_ in (-1, 1) for w in (-0.045, 0.045) for dy in (0.0, 0.08)], 1))
    for k in range(16):   # floats (paddles) between the rims, radial boards
        a = math.radians(360 * k / 16); ca, sa = math.cos(a), math.sin(a)
        ps.append(hull(PLANK, [(ca * r - sa * w, y, WAX + sa * r + ca * w) for r in (WR - 0.42, WR + 0.06) for w in (-0.03, 0.03) for y in (-0.30, 0.30)], 1))
    ps += [lathe(TIMBER, [(-0.95, 0.12), (0.95, 0.12)], 8, axis='y', c=(0, 0, WAX), grain=2),          # axle, through both banks
           lathe(IRON, [(-0.40, 0.22), (-0.30, 0.22)], 8, axis='y', c=(0, 0, WAX), grain=0), lathe(IRON, [(0.30, 0.22), (0.40, 0.22)], 8, axis='y', c=(0, 0, WAX), grain=0)]
    return ps

def millstone():
    """A spare millstone leaning on a block: dressed stone, an iron-bound eye."""
    return [(TIMBER, (-0.45, -0.30, 0.0), (0.45, -0.10, 0.20), 'x'),
            lathe('stone.001', [(-0.14, 0.62), (0.14, 0.62)], 12, axis='y', c=(0, 0, 0.62), grain=0),
            lathe(IRON, [(-0.16, 0.12), (0.16, 0.12)], 8, axis='y', c=(0, 0, 0.62), grain=0)]


# ---------------------------------------------------------------- chapel parts
# Leaves and windows go at their hole's bottom centre on the wall's outer face (the bay origin
# plus the sill); a wall's body is behind its outer face (-Y here), so a leaf sits back in the opening.
def arch_pts(w, h, r, y0, y1, n=8):
    """A round-headed opening's outline (convex): a rectangle w wide to h - r, a semicircle of radius r."""
    pts = []
    for y in (y0, y1):
        pts += [(-w / 2, y, 0.0), (w / 2, y, 0.0)]
        for k in range(n + 1):
            a = math.pi * k / n
            pts.append((r * math.cos(a), y, h - r + r * math.sin(a)))
    return pts

def chapel_door():
    """An oak door filling the arched opening (1.20 x 2.70, head r 0.6), set back 0.12, with iron
    strap hinges and a ring handle."""
    ps = [hull(PLANK, arch_pts(1.16, 2.68, 0.58, -0.14, -0.08), 3)]
    for z in (0.45, 1.55):
        ps.append((IRON, (-0.56, -0.08, z), (0.30, -0.06, z + 0.08), None))
    ps += [lathe(IRON, [(-0.08, 0.05), (-0.06, 0.05)], 8, axis='y', c=(0.38, 0, 1.15), grain=0)]
    return ps

def bellcote():
    """A stone bell-cote standing on the gable end's ridge: two piers, a gabled cap with a cross, a
    bronze bell between them. Origin: the top of the ridge cap at the gable end."""
    ps = [(ASHLAR, (-0.62, -0.30, -0.05), (0.62, 0.30, 0.20), None)]
    for x in (-0.45, 0.45): ps.append((ASHLAR, (x - 0.15, -0.25, 0.20), (x + 0.15, 0.25, 1.20), None))
    ps += [hull(ASHLAR, [(sx * 0.66, sy * 0.30, z) for sx in (-1, 1) for sy in (-1, 1) for z in (1.20, 1.30)] + [(sx * 0.66, 0, 1.62) for sx in (-1, 1)], 1),
           (ASHLAR, (-0.05, -0.05, 1.62), (0.05, 0.05, 2.10), None), (ASHLAR, (-0.20, -0.05, 1.86), (0.20, 0.05, 1.96), None),
           (TIMBER, (-0.32, -0.05, 1.04), (0.32, 0.05, 1.12), 'x'),
           lathe('gold', [(0.56, 0.24), (0.66, 0.22), (0.86, 0.15), (0.98, 0.10), (1.04, 0.04)], 10, grain=0)]
    return ps

def ridge_cross():
    return [(ASHLAR, (-0.15, -0.15, -0.05), (0.15, 0.15, 0.15), None), (ASHLAR, (-0.06, -0.06, 0.15), (0.06, 0.06, 1.00), None),
            (ASHLAR, (-0.28, -0.06, 0.62), (0.28, 0.06, 0.74), None)]

def headstone(kind):
    if kind == 'round':
        return [hull(ASHLAR, arch_pts(0.50, 0.85, 0.25, -0.06, 0.06, 6), 3), (STONE, (-0.30, -0.12, 0.0), (0.30, 0.12, 0.06), None)]
    if kind == 'cross':
        return [(ASHLAR, (-0.06, -0.06, 0.0), (0.06, 0.06, 1.00), None), (ASHLAR, (-0.26, -0.06, 0.62), (0.26, 0.06, 0.74), None), (STONE, (-0.20, -0.20, 0.0), (0.20, 0.20, 0.08), None)]
    return [hull(ASHLAR, [(-0.35, -0.70, 0.0), (0.35, -0.70, 0.0), (-0.35, 0.70, 0.0), (0.35, 0.70, 0.0), (-0.31, -0.66, 0.22), (0.31, -0.66, 0.22), (-0.31, 0.66, 0.22), (0.31, 0.66, 0.22)], 2)]   # a tomb slab

def lychgate():
    """A roofed churchyard gate: four posts, a tiled gable roof, two leaves standing open. Its path
    runs along Y through it."""
    ps = [(TIMBER, (sx * 1.05 - 0.08, sy * 0.70 - 0.08, 0.0), (sx * 1.05 + 0.08, sy * 0.70 + 0.08, 2.20), 'z') for sx in (-1, 1) for sy in (-1, 1)]
    ps += [(TIMBER, (sx * 1.05 - 0.06, -0.80, 2.14), (sx * 1.05 + 0.06, 0.80, 2.26), 'y') for sx in (-1, 1)]
    ps += [(TIMBER, (-1.15, sy * 0.70 - 0.06, 2.14), (1.15, sy * 0.70 + 0.06, 2.26), 'x') for sy in (-1, 1)]
    for sx in (-1, 1):
        ps.append(('ext', 'roof', [(0.0, 3.20), (sx * 1.10, 2.16), (sx * 1.10, 2.24), (0.0, 3.30)], -1.40, 1.40, 4))
    ps += [(TIMBER, (-1.45, -0.06, 3.20), (1.45, 0.06, 3.34), 'x')]
    for sx in (-1, 1):   # leaves swung open against the posts
        ps.append((PLANK, (sx * 0.95 - 0.04, 0.70 - 0.0, 0.10), (sx * 0.95 + 0.04, 0.70 + 0.85, 1.10), 'z'))
    return ps

# ---------------------------------------------------------------- barn and stable leaves
import json as _json
_HOUSES = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'export', 'houses', 'kit.json')))
BARN_H = _HOUSES['holes']['barn_door']['height']     # the barn doorway's opening (houses family): 2.8 since kit 1.0

def barn_doors(open_):
    """Two boarded leaves for the barn doorway (3.0 wide, BARN_H tall from the ground), braced with a Z of
    timbers, on iron straps. Open: both leaves folded back flat against the wall either side."""
    top, brace = BARN_H - 0.04, BARN_H - 0.50
    ps = []
    for s_ in (-1, 1):
        if not open_:
            (x0, x1), y0, y1 = ((-1.48, -0.01) if s_ < 0 else (0.01, 1.48)), -0.16, -0.08
            ps.append((PLANK, (x0, y0, 0.02), (x1, y1, top), 'z'))
            ps += [(TIMBER, (x0 + 0.05, -0.08, z), (x1 - 0.05, -0.02, z + 0.14), 'x') for z in (0.30, brace)]
            ps.append(rod(TIMBER, (x0 + 0.12, 0.44), (x1 - 0.12, brace), 0.12, (-0.08, -0.03)))
        else:
            x0, x1 = (-3.02, -1.55) if s_ < 0 else (1.55, 3.02)
            ps.append((PLANK, (x0, 0.30, 0.02), (x1, 0.38, top), 'z'))     # clear of the timbers (0.14) and plinth cap (0.26)
            ps += [(TIMBER, (x0 + 0.05, 0.38, z), (x1 - 0.05, 0.44, z + 0.14), 'x') for z in (0.30, brace)]
            ps.append(rod(TIMBER, (x0 + 0.12, 0.44), (x1 - 0.12, brace), 0.12, (0.38, 0.43)))
    return ps

def stable_door():
    """A split stable door for the lean-to's 1.2 x 2.2 opening: the lower leaf shut, the upper swung
    open flat against the boards; dark inside."""
    return [('ink', (-0.60, -0.20, 1.10), (0.60, -0.14, 2.20), None),
            (PLANK, (-0.59, -0.10, 0.02), (0.59, -0.04, 1.10), 'z'), (TIMBER, (-0.59, -0.04, 1.02), (0.59, 0.02, 1.12), 'x'),
            (TIMBER, (-0.52, -0.04, 0.20), (0.52, 0.0, 0.30), 'x'),
            (PLANK, (0.62, 0.02, 1.14), (1.80, 0.08, 2.18), 'x'), (IRON, (0.62, 0.08, 1.30), (1.10, 0.10, 1.36), None)]

# ---------------------------------------------------------------- market hall (on posts, under a 10.0-span roof)
# Posts on the bay grid at the hall's two long sides (z = +-5.0) and its ends; top plates 0.20 deep up to
# the ground storey's wall top (kitlib STOREY_GROUND: 3.30 since kit 1.0), so the houses family's s100 roof
# strips sit on them at wall_top(1) as on a wall (landmarks.ts places them there).
HT = STOREY_GROUND
def hall_post():
    return [(ASHLAR, (-0.26, -0.26, 0.0), (0.26, 0.26, 0.30), None), (TIMBER, (-0.13, -0.13, 0.30), (0.13, 0.13, HT - 0.20), 'z')]

def hall_bay():
    """One 2.5 bay of the long side: a top plate between two posts (at x = +-1.25) and knee braces."""
    return [(TIMBER, (-1.26, -0.14, HT - 0.20), (1.26, 0.14, HT), 'x'),
            rod(TIMBER, (-1.14, HT - 0.85), (-0.45, HT - 0.18), 0.11, (-0.06, 0.06)), rod(TIMBER, (1.14, HT - 0.85), (0.45, HT - 0.18), 0.11, (-0.06, 0.06))]

def hall_tie():
    """A tie beam across the 10.0 span at a post line (the posts at y = +-5.0), with braces."""
    return [(TIMBER, (-0.12, -5.10, HT - 0.34), (0.12, 5.10, HT - 0.18), 'y'),
            rod(TIMBER, (-4.88, HT - 0.95), (-4.10, HT - 0.32), 0.11, (-0.06, 0.06), plane='y'), rod(TIMBER, (4.88, HT - 0.95), (4.10, HT - 0.32), 0.11, (-0.06, 0.06), plane='y')]


# ---------------------------------------------------------------- an open-sided shed, bay by bay (a ropewalk)
# One 2.5 bay along X (x = +-1.25), 2.5 deep: posts at y = +-SY on stone pads, a top plate each side, a tie beam,
# king post and struts at each post line, and a low tiled gable with its ridge along X. Bays repeat along X: each
# carries half of the post (and pad, tie, truss) at each of its two lines, so two bays side by side make one whole
# post; the roof's ends are left open where bays join. The end piece is a bay whose +X line is a boarded gable.
SY, SPT = 1.05, 2.05                         # post line, top of the plate
SE, SEZ, SRZ = 1.42, 1.84, 2.72              # eave (y), roof underside at the eave and at the ridge
def shed_roof_z(y): return SEZ + (SRZ - SEZ) * (1.0 - abs(y) / SE)

def shed_line(x, sx, whole=False):
    """The post line at x, built inward toward -sx (half its thickness), or whole when it's the end."""
    def span(w):  # x range of a member w thick on the line: inward half, or whole
        return (x - w, x + w) if whole else tuple(sorted((x, x - sx * w)))
    ps = []
    for sy in (-1, 1):
        x0, x1 = span(0.20); ps.append((ASHLAR, (x0, sy * SY - 0.20, 0.0), (x1, sy * SY + 0.20, 0.18), None))   # pad
        x0, x1 = span(0.11); ps.append((TIMBER, (x0, sy * SY - 0.11, 0.18), (x1, sy * SY + 0.11, SPT - 0.18), 'z'))   # post
    x0, x1 = span(0.08)
    ps.append((TIMBER, (x0, -SY - 0.16, SPT - 0.30), (x1, SY + 0.16, SPT - 0.14), 'y'))                     # tie beam
    ps.append((TIMBER, (x0, -0.07, SPT - 0.14), (x1, 0.07, SRZ - 0.02), 'z'))                               # king post
    for sy in (-1, 1):
        ps.append(rod(TIMBER, (sy * 0.08, SPT - 0.02), (sy * 0.62, shed_roof_z(0.62) - 0.04), 0.09, (x0, x1), plane='y'))   # struts
        ps.append(rod(TIMBER, (x - sx * 0.11, SPT - 0.75), (x - sx * 0.55, SPT - 0.20), 0.09, (sy * SY - 0.045, sy * SY + 0.045)))   # knee brace up to the plate
    return ps

def shed_roof(x0, x1, caps):
    """The two slopes and the ridge from x0 to x1; caps (at x0, at x1) close the ends of a run."""
    ps = []
    for sy in (-1, 1):
        poly = [(sy * SE, SEZ), (0.0, SRZ), (0.0, SRZ + 0.11), (sy * SE, SEZ + 0.11)]
        ps.append(('ext', 'roof', poly if sy < 0 else poly[::-1], x0, x1, 4, caps))
    ps.append(('ext', TIMBER, [(-0.10, SRZ + 0.06), (0.10, SRZ + 0.06), (0.10, SRZ + 0.12), (0.0, SRZ + 0.18), (-0.10, SRZ + 0.12)], x0, x1, 1, caps))   # ridge board
    return ps

def shed_bay(end=False):
    ps = shed_line(-1.25, -1) + (shed_line(1.25, 1, whole=True) if end else shed_line(1.25, 1))
    ps += [(TIMBER, (-1.25, sy * SY - 0.10, SPT - 0.18), (1.33 if end else 1.25, sy * SY + 0.10, SPT), 'x') for sy in (-1, 1)]   # top plates
    if not end: return ps + shed_roof(-1.25, 1.25, (False, False))
    # the gable: boards from the tie beam to the roof, a barge board up each verge, the roof run out 0.15 past it
    G = 1.29
    ps.append(('ext', PLANK, [(-SY - 0.10, SPT - 0.16), (SY + 0.10, SPT - 0.16), (SY + 0.10, shed_roof_z(SY + 0.10) - 0.01), (0.0, SRZ - 0.01), (-SY - 0.10, shed_roof_z(SY + 0.10) - 0.01)], G, G + 0.05, 3))
    ps.append(('ink', (G + 0.04, -0.20, SRZ - 0.62), (G + 0.06, 0.20, SRZ - 0.40), None))   # a vent slot under the ridge
    for sy in (-1, 1):
        ps.append(rod(TIMBER, (sy * (SE + 0.02), SEZ - 0.05), (0.0, SRZ + 0.05), 0.16, (G + 0.10, G + 0.16), plane='y'))   # barge boards
    return ps + shed_roof(-1.25, G + 0.17, (False, True))

def shed_rope():
    """The ropewalk's bay: the spinner's wheel at the -X end, three yarns run along the bay at waist height
    over a stake head, and coils of finished rope on the floor."""
    ROPE = 'dirt.301'
    WX, WY, WZ, WR = -0.55, 0.30, 0.95, 0.52         # the wheel's centre and radius, in the X-Z plane (its axle along Y)
    ps = ring(TIMBER, [(-0.05, WR), (0.05, WR)], 0.10, 14, axis='y', c=(WX, WY, WZ), grain=0)       # rim
    for a in (0, 60, 120):                                                                          # six spokes
        ca, sa = math.cos(math.radians(a + 15)), math.sin(math.radians(a + 15)); L = WR - 0.08
        ps.append(hull(TIMBER, [(WX + ca * L * s_ - sa * w, WY + dy, WZ + sa * L * s_ + ca * w) for s_ in (-1, 1) for w in (-0.035, 0.035) for dy in (-0.03, 0.03)], 1))
    ps.append(lathe(IRON, [(-0.22, 0.06), (0.10, 0.06)], 8, axis='y', c=(WX, WY, WZ), grain=0))   # axle
    for sx in (-1, 1):                                                                              # the A-frame it turns in, behind it
        ps.append(rod(TIMBER, (WX + sx * 0.38, 0.0), (WX, WZ), 0.09, (WY - 0.20, WY - 0.12)))
    ps.append(rod(TIMBER, (WX - 0.30, 0.20), (WX + 0.30, 0.20), 0.08, (WY - 0.20, WY - 0.12)))
    ps.append(rod(TIMBER, (WX + 0.46, WZ - 0.32), (WX + 0.46, WZ + 0.02), 0.07, (WY + 0.06, WY + 0.12)))   # crank handle
    ps.append((TIMBER, (WX + 0.06, WY + 0.06, WZ - 0.33), (WX + 0.46, WY + 0.12, WZ - 0.27), 'x'))
    # the jack: a short head on two legs past the wheel, with the hooks the yarns are twisted from
    HX = WX + 0.62
    ps += [(TIMBER, (HX - 0.06, WY - 0.30, 0.0), (HX + 0.06, WY - 0.20, 1.05), 'z'), (TIMBER, (HX - 0.06, WY + 0.20, 0.0), (HX + 0.06, WY + 0.30, 1.05), 'z'),
           (TIMBER, (HX - 0.08, WY - 0.36, 0.95), (HX + 0.08, WY + 0.36, 1.12), 'y')]
    # a stake head near the far end: a post with a toothed bar the yarns ride on
    SX = 0.95
    ps += [(TIMBER, (SX - 0.06, WY - 0.06, 0.0), (SX + 0.06, WY + 0.06, 0.98), 'z'), (TIMBER, (SX - 0.05, WY - 0.36, 0.92), (SX + 0.05, WY + 0.36, 1.00), 'y')]
    ps += [(TIMBER, (SX - 0.03, y - 0.03, 1.00), (SX + 0.03, y + 0.03, 1.10), 'z') for y in (WY - 0.30, WY - 0.06, WY + 0.18)]
    for y in (WY - 0.18, WY + 0.06, WY + 0.30):                                                   # the yarns, on to the next bay
        ps.append((ROPE, (HX + 0.08, y - 0.035, 1.02), (1.25, y + 0.035, 1.09), 'x'))
    for x, y, r, n in ((0.10, -0.62, 0.30, 3), (0.62, -0.70, 0.24, 2)):                          # coils on the floor
        for k in range(n):
            ps += ring(ROPE, [(0.07 * k, r - 0.02 * k), (0.07 * k + 0.07, r - 0.02 * k)], 0.09, 12, c=(x, y, 0.0), grain=0)
    return shed_bay() + ps


# ---------------------------------------------------------------- the parish church's tower and spire
TW, TH = 2.10, 12.0     # tower half width, height to the parapet's foot
def tower_church():
    """A square stone tower in three stages: an arched west door, a lancet, a clock face, louvred
    belfry openings on all four faces, string courses, dressed quoins and a battlemented parapet.
    Its door faces +Y here (-Z in glTF)."""
    ps = [(STONE, (-TW, -TW, 0.0), (TW, TW, TH), None), (ASHLAR, (-TW - 0.12, -TW - 0.12, 0.0), (TW + 0.12, TW + 0.12, 0.45), None)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in range(0, 12):   # quoins: alternating long and short dressed blocks up each corner
                lx, ly = (0.55, 0.30) if z % 2 else (0.30, 0.55)
                ps.append((ASHLAR, (sx * TW - (lx if sx > 0 else -0.04) - (0.04 if sx > 0 else 0), sy * TW - (ly if sy > 0 else -0.04) - (0.04 if sy > 0 else 0), z * 1.0 + 0.45),
                           (sx * TW + (0.04 if sx > 0 else lx), sy * TW + (0.04 if sy > 0 else ly), z * 1.0 + 0.45 + 0.50), None))
    for z in (4.2, 8.2):   # string courses
        ps.append((ASHLAR, (-TW - 0.10, -TW - 0.10, z), (TW + 0.10, TW + 0.10, z + 0.18), None))
    # the west door (arched) and its surround, on the +Y face
    ps += [hull(ASHLAR, [(x, TW + dy, z) for x, y_, z in [(p[0], 0, p[2]) for p in arch_pts(1.70, 3.30, 0.85, 0, 0, 8)] for dy in (-0.05, 0.08)], 3),
           hull(PLANK, [(x, TW + dy, z) for x, y_, z in [(p[0], 0, p[2]) for p in arch_pts(1.30, 3.05, 0.65, 0, 0, 8)] for dy in (-0.04, 0.10)], 3)]
    ps += [hull('ink', [(x, TW + dy, z + 5.4) for x, y_, z in [(p[0], 0, p[2]) for p in arch_pts(0.46, 1.50, 0.23, 0, 0, 6)] for dy in (-0.04, 0.03)], 0)]   # a lancet
    ps.append(lathe('bone', [(TW - 0.02, 0.62), (TW + 0.08, 0.62)], 12, axis='y', c=(0, 0, 7.0), grain=0))                                    # clock face
    ps += [(IRON, (-0.03, TW + 0.08, 7.0), (0.03, TW + 0.12, 7.45), None), (IRON, (-0.03, TW + 0.08, 6.97), (0.32, TW + 0.12, 7.03), None)]   # hands
    for a in range(4):   # belfry openings, two lights each face, with louvres
        ca, sa = math.cos(math.radians(90 * a)), math.sin(math.radians(90 * a))
        for u in (-0.55, 0.55):
            face = [(p[0] + u, p[2] + 9.0) for p in arch_pts(0.56, 1.80, 0.28, 0, 0, 6)]
            pts = [((TW + d) * sa + x * ca, (TW + d) * ca - x * sa, z) for x, z in face for d in (-0.06, 0.02)]
            ps.append(hull('ink', pts, 0))
            for k in range(4):
                z = 9.25 + 0.36 * k
                ps.append(hull(TIMBER, [((TW + d) * sa + x * ca, (TW + d) * ca - x * sa, zz) for x in (u - 0.26, u + 0.26) for d, zz in ((0.03, z + 0.10), (-0.05, z))]))
    # the parapet: a band and merlons, three a side
    ps.append((ASHLAR, (-TW - 0.12, -TW - 0.12, TH), (TW + 0.12, TW + 0.12, TH + 0.30), None))
    for a in range(4):
        ca, sa = math.cos(math.radians(90 * a)), math.sin(math.radians(90 * a))
        for u in (-1.60, 0.0, 1.60):
            pts = [((TW + d) * sa + x * ca, (TW + d) * ca - x * sa, z) for x in (u - 0.38, u + 0.38) for d in (-0.20, 0.12) for z in (TH + 0.30, TH + 0.85)]
            ps.append(hull(ASHLAR, pts))
    return ps

def spire():
    """A slated spire on the tower top: octagonal, 7.2 tall, with a gilt cock on a rod."""
    z0 = TH + 0.30
    ps = [lathe('steel.601', [(z0, 1.75), (z0 + 0.6, 1.62), (z0 + 7.2, 0.05)], 8, rot=22.5, grain=4),
          lathe(ASHLAR, [(z0, 1.85), (z0 + 0.14, 1.85)], 8, rot=22.5, grain=0),
          (IRON, (-0.03, -0.03, z0 + 7.1), (0.03, 0.03, z0 + 8.0), None), lathe('gold', [(z0 + 7.55, 0.08), (z0 + 7.62, 0.08)], 8, grain=0),
          hull('gold', [(-0.25, -0.02, z0 + 7.8), (0.20, -0.02, z0 + 7.8), (-0.25, 0.02, z0 + 7.8), (0.20, 0.02, z0 + 7.8), (0.0, 0.0, z0 + 8.15), (0.25, 0.0, z0 + 8.0)])]
    return ps

def tower_cap():
    """A low pyramid cap of slates instead of the spire, with a finial."""
    z0 = TH + 0.30
    return [hull('steel.601', [(sx * 2.0, sy * 2.0, z0) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, z0 + 2.4)], 4), (IRON, (-0.03, -0.03, z0 + 2.3), (0.03, 0.03, z0 + 3.0), None)]

# ---------------------------------------------------------------- the coaching inn's yard gallery
def inn_gallery():
    """One 2.5 bay of an open gallery along a wall at first-floor height: a deck on posts at the upper
    storey's floor (STOREY_GROUND + JETTY_RISE), a balustrade, and a pent roof under the upper wall top
    (wall_top(2)). Origin: the wall face at ground, the gallery out along +Y (to 1.66)."""
    D, T = STOREY_GROUND + JETTY_RISE + 0.04, wall_top(2)      # deck top; the two-storey wall top
    ps = [(PLANK, (-1.26, 0.50, D - 0.10), (1.26, 1.62, D), 'x'), (TIMBER, (-1.26, 1.52, D - 0.24), (1.26, 1.66, D - 0.08), 'x')]
    for x in (-1.25, 1.25):
        ps += [(TIMBER, (x - 0.07, 1.48, 0.0), (x + 0.07, 1.62, T - 0.90), 'z'), rod(TIMBER, (1.44, D - 0.74), (0.70, D - 0.12), 0.10, (x - 0.05, x + 0.05), plane='y')]
    ps += [(TIMBER, (-1.26, 1.52, D + 0.82), (1.26, 1.62, D + 0.92), 'x')] + [(TIMBER, (x - 0.03, 1.54, D), (x + 0.03, 1.60, D + 0.82), 'z') for x in (-0.75, -0.25, 0.25, 0.75)]
    ps.append(('ext', 'roof', [(0.40, T - 0.55), (1.85, T - 1.00), (1.85, T - 0.92), (0.40, T - 0.47)], -1.27, 1.27, 4, (False, False)))
    return ps

# ---------------------------------------------------------------- the mage college's tower (stackable)
# Three parts on one origin (bottom centre), stacked: tower_mage_base_a (to 6.0), 1-4 tower_mage_shaft_a
# (8.0 each), tower_mage_top_a (9.0). Octagonal, so it never reads as the square church tower; flats face
# the four axes and the base's door faces +Y here (-Z in glTF).
OCT = 1.0 / math.cos(math.radians(22.5))    # an octagon's corner radius over its flat radius
MB, MS = 2.80, 2.50                         # flat radius of the base and the shaft
def oct_lathe(mat, prof, grain=0):
    """An octagonal solid, flats facing the axes: prof = [(z, flat radius), ...]."""
    return lathe(mat, [(z, r * OCT) for z, r in prof], 8, rot=22.5, grain=grain)

def on_flat(a_deg, R, outline, d0, d1, mat, grain=0):
    """A hull on the flat at bearing a (0 = +Y, the front) whose face is R out: outline is [(u, z), ...]
    across and up the face, from depth d0 to d1 out from it."""
    a = math.radians(a_deg); ca, sa = math.cos(a), math.sin(a)
    return hull(mat, [(sa * (R + d) + ca * u, ca * (R + d) - sa * u, z) for u, z in outline for d in (d0, d1)], grain)

def arch_uz(w, h, r, z0=0.0, n=8): return [(x, z + z0) for x, _, z in arch_pts(w, h, r, 0, 0, n)]

def string_course(z, R):
    """The band that marks each join: dressed, 0.12 proud of the shaft."""
    return oct_lathe(ASHLAR, [(z, R), (z + 0.22, R)])

def lancet(a, R, z0, w=0.50, h=2.60):
    """A tall narrow window in a dressed surround with a sill."""
    return [on_flat(a, R, arch_uz(w + 0.30, h + 0.15, (w + 0.30) / 2, z0 - 0.05), -0.05, 0.05, ASHLAR),
            on_flat(a, R, arch_uz(w, h, w / 2, z0), -0.04, 0.07, 'ink'),
            on_flat(a, R, [(-(w / 2 + 0.22), z0 - 0.22), ((w / 2 + 0.22), z0 - 0.22), (-(w / 2 + 0.22), z0 - 0.06), ((w / 2 + 0.22), z0 - 0.06)], -0.05, 0.14, ASHLAR)]

def tower_mage_base():
    ps = [(ASHLAR, (-3.0, -3.0, 0.0), (3.0, 3.0, 0.42), None), (ASHLAR, (-2.95, -2.95, 0.42), (2.95, 2.95, 0.48), None),   # plinth and its cap
          oct_lathe(STONE, [(0.0, MB), (5.70, MB)]), oct_lathe(ASHLAR, [(5.70, MB + 0.05), (5.84, MB + 0.05), (6.0, MS + 0.12)])]  # body; a sloped course in to the shaft
    ps += [on_flat(0, MB, arch_uz(1.83, 2.85, 0.915), -0.05, 0.08, ASHLAR, 3),        # the arched door: surround, oak leaf, straps, ring
           on_flat(0, MB, arch_uz(1.43, 2.60, 0.715), -0.04, 0.12, PLANK, 3)]
    for z in (0.55, 1.75): ps.append(on_flat(0, MB, [(-0.66, z), (0.30, z), (-0.66, z + 0.09), (0.30, z + 0.09)], 0.12, 0.15, IRON))
    ps.append(on_flat(0, MB, [(0.40, 1.15), (0.50, 1.15), (0.40, 1.25), (0.50, 1.25)], 0.12, 0.18, IRON))
    ps.append(on_flat(0, MB, [(-1.20, 0.0), (1.20, 0.0), (-1.20, 0.18), (1.20, 0.18)], 0.0, 0.85, ASHLAR))           # a door step
    for a in (90, 180, 270): ps += lancet(a, MB, 2.70, 0.40, 1.60)                                                       # slits on the other three faces
    return ps

def tower_mage_shaft():
    ps = [oct_lathe(STONE, [(0.0, MS), (8.0, MS)]), string_course(0.0, MS + 0.12)]
    for a in (0, 90, 180, 270): ps += lancet(a, MS, 3.0)
    return ps

def tower_mage_top():
    """A corbelled gallery 6 across with a parapet, a drum inside it, and a steep octagonal slate roof
    to 9.0 with a gilt orb."""
    G, D, F = 3.0, 2.20, 0.90       # parapet flat radius, drum flat radius, gallery floor top
    ps = [oct_lathe(STONE, [(0.0, MS), (F, MS)]), string_course(0.0, MS + 0.12)]
    for k in range(8):               # corbels, two a face
        for u in (-0.62, 0.62):
            ps.append(on_flat(45 * k, 0.0, [(u - 0.15, 0.25), (u + 0.15, 0.25), (u - 0.15, F - 0.18), (u + 0.15, F - 0.18)], MS - 0.10, MS + 0.10, ASHLAR))
            ps.append(on_flat(45 * k, 0.0, [(u - 0.15, F - 0.42), (u + 0.15, F - 0.42), (u - 0.15, F - 0.18), (u + 0.15, F - 0.18)], MS - 0.10, G - 0.05, ASHLAR))
    ps.append(oct_lathe(ASHLAR, [(F - 0.18, G), (F, G)]))                                       # the gallery floor
    ps += ring(STONE, [(F, G * OCT), (F + 0.85, G * OCT)], 0.22, 8, rot=0, grain=0)            # parapet
    ps += ring(ASHLAR, [(F + 0.85, (G + 0.05) * OCT), (F + 1.0, (G + 0.05) * OCT)], 0.32, 8, rot=0, grain=0)   # its coping
    ps.append(oct_lathe(STONE, [(F - 0.10, D), (3.05, D)]))                                     # the drum
    ps.append(on_flat(0, D, arch_uz(0.70, 1.75, 0.35, F), -0.04, 0.06, 'ink'))                 # its door onto the gallery
    for a in (90, 180, 270): ps.append(on_flat(a, D, arch_uz(0.36, 0.90, 0.18, 1.80), -0.04, 0.06, 'ink'))
    ps += [oct_lathe(ASHLAR, [(2.95, D + 0.12), (3.07, D + 0.12)]),
           oct_lathe('steel.601', [(3.05, D + 0.30), (3.25, D + 0.18), (8.25, 0.05)], 4),          # the roof, steep (about 64 degrees)
           (IRON, (-0.04, -0.04, 8.10), (0.04, 0.04, 8.40), None),
           lathe('gold', [(8.36, 0.08), (8.44, 0.20), (8.56, 0.25), (8.68, 0.20), (8.76, 0.08)], 8, grain=0),   # gilt orb
           lathe('gold', [(8.74, 0.07), (9.0, 0.0)], 4, grain=0)]
    return ps

# ---------------------------------------------------------------- the Ebb Bell's tower: a slender square bell tower (request tower_bell_slender_a)
# Three parts on one origin (bottom centre), stacked like the mage tower: tower_bell_slender_base_a (to 7.0),
# 1-2 tower_bell_slender_shaft_a (6.0 each; _b has the clock), tower_bell_slender_top_a (the open belfry and
# its saddleback roof, 7.8). tower_bell_slender_a and _b are the whole tower in one piece (base, one shaft, top: 20.8).
# Square and thin (3.2 across the shaft) so it never reads as the church's 4.2 tower or the octagonal mage
# tower. Each face differs: the door (+Y here, -Z in glTF), stair slits (+X), a small window and a
# two-light lancet (-Y), and the plain face that carries the clock on _b (-X).
BB, BSH = 1.75, 1.60                  # half width of the foot stage and the shaft
BELL_BASE, BELL_SHAFT, BELL_TOP = 7.0, 6.0, 7.8

def bell_quoins(h, z0, z1, step=0.5):
    """Dressed quoins up each corner, long and short in turn."""
    ps = []
    for k in range(int(round((z1 - z0) / step))):
        z = z0 + k * step
        for sx in (-1, 1):
            for sy in (-1, 1):
                lx, ly = (0.46, 0.26) if (k + (sx * sy > 0)) % 2 else (0.26, 0.46)
                xs = sorted((sx * (h + 0.04), sx * (h - lx))); ys = sorted((sy * (h + 0.04), sy * (h - ly)))
                ps.append((ASHLAR, (xs[0], ys[0], z + 0.02), (xs[1], ys[1], z + step - 0.03), None))
    return ps

def bell_slit(a, R, z, h=0.80, w=0.20):
    """A stair slit in a dressed surround."""
    return [on_flat(a, R, [(-w / 2 - 0.14, z - 0.14), (w / 2 + 0.14, z - 0.14), (-w / 2 - 0.14, z + h + 0.14), (w / 2 + 0.14, z + h + 0.14)], -0.05, 0.05, ASHLAR),
            on_flat(a, R, [(-w / 2, z), (w / 2, z), (-w / 2, z + h), (w / 2, z + h)], -0.04, 0.07, 'ink')]

def bell_base(z0=0.0):
    """The foot stage: a dressed plinth, a battered set-off, the arched door with a step (+Y), two stair
    slits (+X), a small square window (-Y), the plain face (-X); a weathered course in to the shaft at 7.0."""
    ps = [(ASHLAR, (-2.05, -2.05, z0), (2.05, 2.05, z0 + 0.40), None),
          hull(ASHLAR, [(sx * 2.00, sy * 2.00, z0 + 0.40) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * BB, sy * BB, z0 + 0.75) for sx in (-1, 1) for sy in (-1, 1)]),
          (STONE, (-BB, -BB, z0 + 0.40), (BB, BB, z0 + 6.85), None),
          hull(ASHLAR, [(sx * (BB + 0.06), sy * (BB + 0.06), z0 + 6.70) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * (BSH + 0.02), sy * (BSH + 0.02), z0 + 7.0) for sx in (-1, 1) for sy in (-1, 1)])]
    ps += bell_quoins(BB, z0 + 0.75, z0 + 6.75)
    ps += [on_flat(0, BB, arch_uz(1.56, 2.95, 0.78, z0 + 0.40), -0.05, 0.08, ASHLAR, 3),       # the door: surround, oak leaf, straps, ring
           on_flat(0, BB, arch_uz(1.16, 2.70, 0.58, z0 + 0.40), -0.04, 0.12, PLANK, 3)]
    for z in (0.85, 2.05): ps.append(on_flat(0, BB, [(-0.54, z0 + z), (0.26, z0 + z), (-0.54, z0 + z + 0.09), (0.26, z0 + z + 0.09)], 0.12, 0.15, IRON))
    ps.append(on_flat(0, BB, [(0.34, z0 + 1.45), (0.44, z0 + 1.45), (0.34, z0 + 1.55), (0.44, z0 + 1.55)], 0.12, 0.18, IRON))
    ps.append(on_flat(0, BB, [(-1.05, z0), (1.05, z0), (-1.05, z0 + 0.40), (1.05, z0 + 0.40)], 0.0, 0.95, ASHLAR))   # the step
    for z in (2.0, 4.6): ps += bell_slit(90, BB, z0 + z)
    ps += [on_flat(180, BB, [(-0.48, z0 + 4.05), (0.48, z0 + 4.05), (-0.48, z0 + 5.05), (0.48, z0 + 5.05)], -0.05, 0.06, ASHLAR),   # a small window
           on_flat(180, BB, [(-0.30, z0 + 4.25), (0.30, z0 + 4.25), (-0.30, z0 + 4.85), (0.30, z0 + 4.85)], -0.04, 0.08, 'ink'),
           on_flat(180, BB, [(-0.55, z0 + 3.92), (0.55, z0 + 3.92), (-0.55, z0 + 4.05), (0.55, z0 + 4.05)], -0.05, 0.16, ASHLAR)]
    return ps

def bell_shaft(z0=0.0, clock=False):
    """One 6.0 stage, 3.2 across: a string course at its foot, a lancet (+Y), stair slits (+X), a
    two-light lancet (-Y); on _b a clock face 1.5 across on the plain face (-X)."""
    ps = [(STONE, (-BSH, -BSH, z0), (BSH, BSH, z0 + 6.0), None), (ASHLAR, (-BSH - 0.12, -BSH - 0.12, z0), (BSH + 0.12, BSH + 0.12, z0 + 0.22), None)]
    ps += bell_quoins(BSH, z0 + 0.22, z0 + 5.72, 0.5)
    ps += lancet(0, BSH, z0 + 2.2, 0.42, 2.0)
    for z in (1.2, 3.8): ps += bell_slit(90, BSH, z0 + z)
    for u in (-0.36, 0.36):
        ps.append(on_flat(180, BSH, [(x + u, z) for x, z in arch_uz(0.30, 1.70, 0.15, z0 + 2.6)], -0.04, 0.07, 'ink'))
    ps += [on_flat(180, BSH, arch_uz(1.22, 2.0, 0.61, z0 + 2.45), -0.05, 0.05, ASHLAR),
           on_flat(180, BSH, [(-0.66, z0 + 2.28), (0.66, z0 + 2.28), (-0.66, z0 + 2.45), (0.66, z0 + 2.45)], -0.05, 0.15, ASHLAR)]
    if clock:
        zc = z0 + 4.0
        ps += [lathe(ASHLAR, [(-BSH - 0.06, 0.86), (-BSH + 0.02, 0.86)], 16, axis='x', c=(0, 0, zc), grain=0),     # the dial's stone ring
               lathe('bone', [(-BSH - 0.12, 0.72), (-BSH, 0.72)], 16, axis='x', c=(0, 0, zc), grain=0)]            # the face
        for k in range(12):   # hour marks
            a = math.radians(30 * k); y, z = 0.60 * math.sin(a), 0.60 * math.cos(a)
            ps.append((IRON, (-BSH - 0.15, y - 0.04, zc + z - 0.04), (-BSH - 0.10, y + 0.04, zc + z + 0.04), None))
        ps += [(IRON, (-BSH - 0.18, -0.04, zc - 0.02), (-BSH - 0.12, 0.04, zc + 0.52), None),        # hands: ten past eleven, near enough
               (IRON, (-BSH - 0.20, -0.42, zc - 0.04), (-BSH - 0.15, 0.02, zc + 0.04), None)]
    return ps

def bell_top(z0=0.0):
    """The open belfry and its roof: four corner piers carrying round arches on every face, a sill in each
    opening, the Ebb Bell (1.8 across) hung from a timber headstock, a cornice, and a saddleback roof
    (ridge 7.1) with an iron vane to 7.8."""
    P_, SP, R = 0.50, 2.95, 1.10    # pier width; arch springing; arch radius (the opening is 2.2 wide)
    TOPZ = 4.6                      # the top of the belfry wall, under the cornice
    ps = [(ASHLAR, (-BSH - 0.12, -BSH - 0.12, z0), (BSH + 0.12, BSH + 0.12, z0 + 0.22), None),   # string course and belfry floor
          ('ink', (-BSH + 0.05, -BSH + 0.05, z0 + 0.10), (BSH - 0.05, BSH - 0.05, z0 + 0.30), None)]   # the floor, in shadow
    for sx in (-1, 1):   # the corner piers
        for sy in (-1, 1):
            xs = sorted((sx * BSH, sx * (BSH - P_))); ys = sorted((sy * BSH, sy * (BSH - P_)))
            ps.append((STONE, (xs[0], ys[0], z0 + 0.22), (xs[1], ys[1], z0 + TOPZ), None))
    for a in range(4):   # each face: sill, impost blocks, the arch's spandrels, a dressed arch ring
        ps.append(on_flat(90 * a, 0.0, [(-R, z0 + 0.22), (R, z0 + 0.22), (-R, z0 + 0.52), (R, z0 + 0.52)], BSH - 0.30, BSH + 0.04, STONE))
        for s in (-1, 1):
            ps.append(on_flat(90 * a, 0.0, [(s * (R - 0.06), z0 + SP - 0.16), (s * (R + 0.10), z0 + SP - 0.16), (s * (R - 0.06), z0 + SP), (s * (R + 0.10), z0 + SP)], BSH - 0.40, BSH + 0.08, ASHLAR))
        n = 8
        for k in range(n):
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            (u0, w0), (u1, w1) = (R * math.cos(t0), SP + R * math.sin(t0)), (R * math.cos(t1), SP + R * math.sin(t1))
            ps.append(on_flat(90 * a, 0.0, [(u0, z0 + w0), (u1, z0 + w1), (u0, z0 + TOPZ), (u1, z0 + TOPZ)], BSH - 0.40, BSH, STONE))
            ri = R + 0.16
            (v0, x0), (v1, x1) = (ri * math.cos(t0), SP + ri * math.sin(t0)), (ri * math.cos(t1), SP + ri * math.sin(t1))
            ps.append(on_flat(90 * a, 0.0, [(u0, z0 + w0), (u1, z0 + w1), (v0, z0 + x0), (v1, z0 + x1)], BSH - 0.40, BSH + 0.05, ASHLAR))
    # the bell frame: a beam across X, the headstock and the Ebb Bell under it
    ps += [(TIMBER, (-BSH + 0.10, -0.12, z0 + 3.30), (BSH - 0.10, 0.12, z0 + 3.52), 'x'),
           (TIMBER, (-0.30, -0.16, z0 + 3.06), (0.30, 0.16, z0 + 3.30), 'x'),
           lathe('gold', [(z0 + 1.55, 0.85), (z0 + 1.68, 0.84), (z0 + 1.95, 0.70), (z0 + 2.35, 0.55), (z0 + 2.80, 0.48), (z0 + 2.98, 0.40), (z0 + 3.06, 0.22)], 12, grain=0),
           lathe('gold', [(z0 + 1.48, 0.90), (z0 + 1.58, 0.90)], 12, grain=0)]                                  # the lip
    ps.append((ASHLAR, (-BSH - 0.18, -BSH - 0.18, z0 + TOPZ), (BSH + 0.18, BSH + 0.18, z0 + TOPZ + 0.28), None))   # cornice
    return ps + roof_saddle(z0 + TOPZ + 0.22)

def roof_saddle(T):
    """A saddleback: a ridge along X between two stone gables on the side faces (+-X), slated slopes
    toward the door and back faces (+-Y), eaves out 0.35, a vane on the -X gable."""
    H, E = 2.10, BSH + 0.18     # rise to the ridge; gable half width (the cornice)
    ps = []
    for sx in (-1, 1):   # gable walls, coped along both rakes
        ps.append(hull(STONE, [(sx * x, y, z) for x in (E - 0.30, E - 0.02) for y, z in ((-E, T), (E, T), (0, T + H))]))
        for sy in (-1, 1):
            ps.append(hull(ASHLAR, [(sx * x, sy * y, z + dz) for x in (E - 0.32, E + 0.02) for y, z in ((E + 0.06, T - 0.04), (0.0, T + H)) for dz in (0.0, 0.16)]))
    for sy in (-1, 1):   # the slopes
        ps.append(hull('steel.602', [(x, sy * yy, z) for x in (-E + 0.30, E - 0.30) for yy, z in ((E + 0.35, T - 0.28), (E + 0.35, T - 0.12), (0.0, T + H + 0.02), (0.0, T + H + 0.16))], 4))
    return ps + [(IRON, (-E + 0.13, -0.04, T + H + 0.10), (-E + 0.21, 0.04, T + H + 0.90), None),
                 hull('gold', [(-E + 0.17, -0.02, T + H + 0.62), (-E + 0.70, -0.02, T + H + 0.62), (-E + 0.17, 0.02, T + H + 0.62), (-E + 0.70, 0.02, T + H + 0.62), (-E + 0.17, 0.0, T + H + 0.86), (-E + 0.80, 0.0, T + H + 0.72)])]

def bell_tower(clock):
    return bell_base() + bell_shaft(BELL_BASE, clock) + bell_top(BELL_BASE + BELL_SHAFT)

# ---------------------------------------------------------------- the Gannet, a beached hull (request hull_beached_a)
# A ship's hull 11 long lying in the dry harbour, heeled 30 degrees onto its -Y bilge: built upright first,
# stern (-X) to stem (+X), then turned about X so the deck and mast lean toward -Y (+Z in glTF, away from
# the front) and the bottom planking, keel and the bow's missing planks face +Y (-Z in glTF, the front).
# Stations: (x, half-beam at the sheer, sheer height, keel height), keel at 0 amidships.
HB_ST = [(-5.20, 1.18, 2.92, 0.40), (-4.60, 1.48, 2.76, 0.12), (-3.30, 1.70, 2.62, 0.0), (-1.30, 1.78, 2.55, 0.0),
         (0.90, 1.75, 2.55, 0.0), (2.70, 1.55, 2.64, 0.04), (3.90, 1.10, 2.82, 0.18), (4.70, 0.52, 3.02, 0.42), (5.15, 0.05, 3.18, 0.80)]
HB_W = [(0.0, 0.10), (0.12, 0.46), (0.28, 0.74), (0.45, 0.89), (0.62, 0.96), (0.80, 0.99), (1.0, 1.0)]   # half-width / half-beam, keel (0) to sheer (1)
HB_STRAKES = (0.0, 0.12, 0.28, 0.45, 0.62, 0.80, 1.0)    # six strakes a side, garboard to sheer
HB_HEEL, HB_SINK = 30.0, 0.30                            # heel (degrees); how far the low bilge lies in the mud
HB_GAPS = {2: (3.45, 4.30), 3: (2.75, 3.95), 4: (3.15, 3.60)}   # strake: (x0, x1) of planks missing on the high (+Y) side, at the bow
def beached_hull():
    """The Gannet: a carvel ship's hull 10.4 long (11 with the rudder and bowsprit stub), lying over on
    its bilge in the dry harbour, sunk 0.3 in the mud. Tarred planking in six strakes a side with a
    faded blue sheer strake and a capping rail, a dark keel, stem and sternpost; a deck with a hatch;
    the stub of a broken mast with its tanned sail furled on the lowered yard along the deck; the
    rudder hanging askew. Near the bow a few planks are gone on the up side: ribs over the dark hold."""
    ph = math.radians(HB_HEEL); ch, sh = math.cos(ph), math.sin(ph)
    def T(x, y, z): return (x, y * ch - z * sh, y * sh + z * ch)
    lift = -min(T(0, sy * w * 1.78, t * 2.55)[2] for sy in (-1, 1) for t, w in HB_W) - HB_SINK
    def P(x, y, z):
        a = T(x, y, z); return (a[0], a[1], a[2] + lift)
    H = lambda mat, pts, gr=1: hull(mat, [P(*q) for q in pts], gr)
    def w(t):
        for (t0, w0), (t1, w1) in zip(HB_W, HB_W[1:]):
            if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
        return 1.0
    def pt(st, t, inset=0.0):   # a point on the hull's skin at station st, height fraction t, pulled in by inset
        x, b, s, k = st
        return (x, w(t) * b - inset, k + t * (s - k) + inset * 0.4 * (1 - t))
    def box(mat, lo, hi, gr=1): return H(mat, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], gr)
    TH, DK = 0.08, 0.40      # plank thickness; the deck stands DK under the sheer
    def st_at(x):   # the station at x, between two of HB_ST
        a, b = [(a, b) for a, b in zip(HB_ST, HB_ST[1:]) if a[0] <= x <= b[0]][0]
        f = (x - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * f for p, q in zip(a, b))
    ps = []
    for i, (A, B) in enumerate(zip(HB_ST, HB_ST[1:])):
        # the hold: dark, inside the planking, up to the deck
        sec = lambda st: [(st[0], sy * y, z) for t in HB_STRAKES[:-1] + (1.0 - (DK + 0.10) / max(st[2] - st[3], 0.1),) for y, z in [pt(st, t, 0.16)[1:]] for sy in (-1, 1)]
        ps.append(H('ink', sec(A) + sec(B), 0))
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(HB_STRAKES, HB_STRAKES[1:])):
              g = HB_GAPS.get(k) if sy > 0 else None
              cuts = [A[0], B[0]] if not g else sorted({A[0], B[0]} | {x for x in g if A[0] < x < B[0]})
              for xa, xb in zip(cuts, cuts[1:]):
                if g and g[0] <= (xa + xb) / 2 <= g[1]: continue
                pts = []
                for st in (st_at(xa), st_at(xb)):
                    for t in (ta, tb):
                        for ins in (0.0, TH):
                            x, y, z = pt(st, t, ins); pts.append((x, sy * y, z))
                ps.append(H('blue' if k == 5 else TAR, pts))
            # capping rail along the sheer
            ps.append(H(TIMBER, [(st[0], sy * yy, st[2] + dz) for st in (A, B) for yy in (st[1] + 0.04, max(st[1] - TH - 0.06, 0.0)) for dz in (0.0, 0.08)]))
            # a wale along the side, a hand below the sheer strake
            if 0 < i < len(HB_ST) - 2:
                ps.append(H(TIMBER, [(st[0], sy * (w(0.80) * st[1] + o), st[3] + 0.80 * (st[2] - st[3]) + dz) for st in (A, B) for o in (0.0, 0.07) for dz in (-0.05, 0.07)]))
        # the deck
        ps.append(H(PLANK, [(st[0], sy * max(w(1.0 - DK / (st[2] - st[3])) * st[1] - TH, 0.0), st[2] - DK + dz) for st in (A, B) for sy in (-1, 1) for dz in (-0.08, 0.0)], 1))
        # the keel along the bottom
        ps.append(H('ink', [(st[0], sy * 0.11, st[3] + dz) for st in (A, B) for sy in (-1, 1) for dz in (-0.18, 0.12)]))
    # ribs showing in the gap at the bow, between the hold and the missing planks
    for x in (3.00, 3.40, 3.80, 4.15):
        rib = [pt(st_at(x), t, 0.10) for t in (0.20, 0.45, 0.70, 0.84)]
        for (_, ya, za), (_, yb, zb) in zip(rib, rib[1:]):
            ps.append(H(TIMBER, [(x + dx, yy + o, zz) for dx in (-0.09, 0.09) for yy, zz in ((ya, za), (yb, zb)) for o in (-0.06, 0.02)], 3))
    # stem post, sternpost, a stub of bowsprit, the transom
    sx, sb, ss, sk = HB_ST[-1]
    ps.append(H('ink', [(x, sy * 0.10, z) for sy in (-1, 1) for x, z in ((5.00, 0.20), (5.12, 0.80), (5.22, 3.30), (5.38, 3.30), (5.32, 0.90), (5.10, 0.0))], 3))
    ps.append(H(TIMBER, [(x, sy * 0.09, z) for sy in (-1, 1) for x, z in ((5.0, 2.80), (5.0, 3.05), (5.70, 3.38), (5.70, 3.20))], 1))
    tx, tb_, ts, tk = HB_ST[0]
    ps.append(H(TIMBER, [(x, sy * yy, z) for x in (tx - 0.10, tx + 0.02) for sy in (-1, 1) for yy, z in ((tb_ + 0.02, ts + 0.08), (w(0.5) * tb_, tk + 0.5 * (ts - tk)), (0.12, tk))], 2))
    ps.append(H('ink', [(x, sy * 0.10, z) for x in (tx - 0.22, tx - 0.08) for sy in (-1, 1) for z in (tk - 0.1, ts + 0.25)], 3))
    ps.append(H(TIMBER, [(x, y, z) for y in (-0.07, 0.07) for x, z in ((-5.38, 2.70), (-5.38, 0.55), (-5.85, 0.75), (-5.80, 2.10))], 2))   # the rudder, hung loose
    # hatch amidships: coaming and the dark opening
    dz = HB_ST[3][2] - DK
    ps.append(box(TIMBER, (-2.10, -0.65, dz - 0.05), (-0.80, 0.65, dz + 0.20)))
    ps.append(box('ink', (-2.0, -0.55, dz + 0.0), (-0.90, 0.55, dz + 0.22), 0))
    # the mast's broken stub, 3 above the deck, a cap of splinters; the yard lowered along the deck with the sail furled on it
    MX, MZ = 1.10, HB_ST[4][2] - DK
    ps.append(H(TIMBER, [p for p in lathe(TIMBER, [(MZ - 0.3, 0.20), (MZ + 2.10, 0.17)], 8, c=(MX, 0, 0))[2]], 3))
    ps.append(H(TIMBER, [(MX + u, v, MZ + 2.10 + h) for u, v, h in ((-0.14, -0.08, 0.0), (0.12, -0.10, 0.0), (0.0, 0.14, 0.0), (0.06, -0.02, 0.55), (-0.05, 0.03, 0.30))], 3))
    ps.append(H(TIMBER, [(MX + u, v, MZ + h) for u in (-0.30, 0.30) for v in (-0.30, 0.30) for h in (0.0, 0.18)], 0))   # mast partner
    YZ = MZ + 0.55
    yz = lambda x: YZ + 0.35 * (x - (-3.6)) / (MX - (-3.6))
    ps.append(H(TIMBER, [(x, y, yz(x) + dz_) for x in (MX + 0.15, -3.90) for y in (-0.06, 0.06) for dz_ in (-0.06, 0.06)], 1))
    furl = [(MX - 0.10, 0.12), (MX - 0.70, 0.24), (-1.00, 0.28), (-2.40, 0.24), (-3.30, 0.13)]
    for (xa, ra), (xb, rb) in zip(furl, furl[1:]):
        ps.append(H('red', [(x, r * math.cos(a), yz(x) + 0.10 + r * 0.85 * math.sin(a)) for x, r in ((xa, ra), (xb, rb)) for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]], 1))
    for x in (MX - 0.55, -0.40, -1.60, -2.70):   # gaskets round the furled sail
        r = max(rr for xx, rr in furl if xx >= x) + 0.02
        ps.append(H(TIMBER, [(x + d, r * math.cos(a), yz(x) + 0.10 + r * 0.85 * math.sin(a)) for d in (-0.05, 0.05) for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]], 0))
    # a stay from the stub's head down to the stem, slack
    ps.append(H(TIMBER, [(MX + 0.1, sy * 0.025, MZ + 1.95 + dz_) for sy in (-1, 1) for dz_ in (-0.025, 0.025)] + [(5.20, sy * 0.025, 3.30 + dz_) for sy in (-1, 1) for dz_ in (-0.025, 0.025)], 1))
    return ps

# ---------------------------------------------------------------- the Lark, a small beached fishing hull (request hull_small_beached_a)
# A clinker fishing boat 5.2 long sitting upright on its keel in the mud of the Strand, held up by three
# timber shores a side. Built like props' landing boat (stations along X, stern -X to stem +X), but on the
# mud and bigger: keel at the mud line, the sheer 1.36 amidships, the stem head 1.95.
# Stations: (x, half-beam at the gunwale, sheer, keel), keel's skin bottom.
LK_ST = [(-2.40, 0.54, 1.56, 0.38), (-1.90, 0.70, 1.45, 0.22), (-0.85, 0.79, 1.36, 0.15), (0.40, 0.78, 1.36, 0.15),
         (1.30, 0.67, 1.44, 0.17), (1.95, 0.42, 1.60, 0.28), (2.40, 0.04, 1.80, 0.52)]
LK_W = [(0.0, 1.0), (0.22, 0.97), (0.44, 0.88), (0.64, 0.72), (0.82, 0.48), (1.0, 0.14)]   # half-width / half-beam at t (0 gunwale, 1 keel)
LK_STRAKES = (0.0, 0.22, 0.44, 0.64, 0.82, 1.0)                                             # five clinker strakes a side
LK_COL = {0: 'red', 1: PLANK}                                                                # sheer strake red, the next bare; the rest tarred
LK_FLOOR = 0.42
def lk_stick(mat, a, b, w, gr=1):
    """A square timber w across from a to b (3D points)."""
    d = [q - p for p, q in zip(a, b)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]
    u = (d[1], -d[0], 0.0) if abs(d[2]) < 0.99 else (1.0, 0.0, 0.0)
    n = math.hypot(u[0], u[1]) or 1.0; u = (u[0] / n, u[1] / n, u[2])
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    return hull(mat, [tuple(p[i] + su * u[i] * w / 2 + sv * v[i] * w / 2 for i in range(3)) for p in (a, b) for su in (-1, 1) for sv in (-1, 1)], gr)
def small_beached_hull():
    """The Lark: a clinker fishing boat 5.2 long, upright on its keel in the mud, three timber shores
    a side under its bilges. Five lapped strakes a side (a red sheer strake, a bare one, three tarred),
    a gunwale rail, stem post and transom with its rudder shipped; inside, floorboards, three thwarts,
    a little foredeck, the unstepped mast and two oars laid fore and aft, and a heap of net aft."""
    def w(t):
        for (t0, w0), (t1, w1) in zip(LK_W, LK_W[1:]):
            if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
        return LK_W[-1][1]
    def at(x):
        for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(LK_ST, LK_ST[1:]):
            if x0 <= x <= x1:
                f = (x - x0) / (x1 - x0)
                return b0 + (b1 - b0) * f, s0 + (s1 - s0) * f, k0 + (k1 - k0) * f
        raise ValueError(x)
    def half(x, z):
        b, s, k = at(x)
        return w(min(max((s - z) / (s - k), 0.0), 1.0)) * b
    LAP, TH = 0.045, 0.06
    ps = []
    for (x0, b0, s0, k0), (x1, b1, s1, k1) in zip(LK_ST, LK_ST[1:]):
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(LK_STRAKES, LK_STRAKES[1:])):
                pts = []
                for x, b, s, kz in ((x0, b0, s0, k0), (x1, b1, s1, k1)):
                    for t, out in ((ta, 0.0), (tb, LAP)):
                        yy = w(t) * b + out; z = s - t * (s - kz)
                        pts += [(x, sy * yy, z), (x, sy * max(yy - TH, 0.0), z)]
                ps.append(hull(LK_COL.get(k, TAR), pts, 1))
            ps.append(hull(TIMBER, [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b + 0.04, max(b - TH - 0.04, 0.0)) for z in (s - 0.04, s + 0.05)], 1))
        # the keel, dark, its foot 0.06 in the mud amidships
        ps.append(hull('ink', [(x, sy * 0.07, z) for x, kz in ((x0, k0), (x1, k1)) for sy in (-1, 1) for z in (kz - 0.21, kz + 0.08)], 1))
        if x0 >= -1.90 and x1 <= 1.95:
            ps.append(hull(PLANK, [(x, sy * (half(x, LK_FLOOR) - 0.01), LK_FLOOR + dz) for x in (x0, x1) for sy in (-1, 1) for dz in (-0.04, 0.0)], 1))
            ps.append(hull('ink', [(x, sy * (half(x, LK_FLOOR) - 0.02), z) for x in (x0, x1) for sy in (-1, 1) for z in (min(k0, k1) + 0.02, LK_FLOOR - 0.04)], 0))
    # stem post standing proud of the sheer; the transom; the rudder shipped on it, tiller over the stern sheets
    ps.append(hull(TIMBER, [(x, sy * 0.07, z) for sy in (-1, 1) for x, z in ((2.34, 1.95), (2.52, 1.97), (2.46, 0.40), (2.30, 0.30))], 3))
    ps.append(hull(TIMBER, [(x, sy * yy, z) for x in (-2.48, -2.38) for sy in (-1, 1) for yy, z in ((0.58, 1.60), (0.40, 0.95), (0.08, 0.30))], 2))
    ps.append(hull(TIMBER, [(x, y, z) for y in (-0.05, 0.05) for x, z in ((-2.50, 1.62), (-2.50, 0.18), (-2.82, 0.30), (-2.80, 1.30))], 2))
    ps.append(lk_stick(TIMBER, (-2.62, 0.0, 1.50), (-1.75, 0.0, 1.66), 0.07))
    # stern sheets, three thwarts, a little foredeck
    SZ = 1.02
    ps.append(hull(PLANK, [(x, sy * (half(x, SZ) - 0.01), z) for x in (-2.36, -1.75) for sy in (-1, 1) for z in (SZ - 0.06, SZ)], 1))
    for tx in (-0.95, 0.10, 1.10):
        ps.append(hull(TIMBER, [(x, sy * (half(x, SZ) - 0.01), z) for x in (tx - 0.13, tx + 0.13) for sy in (-1, 1) for z in (SZ - 0.06, SZ)], 2))
    FZ = 1.38
    ps.append(hull(PLANK, [(x, sy * (half(x, FZ) - 0.01), z) for x in (1.80, 2.30) for sy in (-1, 1) for z in (FZ - 0.06, FZ)], 1))
    # the mast unstepped, laid fore and aft on the thwarts, its heel out over the stern; two oars beside it
    ps.append(lathe(TIMBER, [(-3.05, 0.075), (1.70, 0.06)], 6, axis='x', c=(0, -0.18, SZ + 0.08)))
    for y, d in ((0.20, 0.0), (0.34, 0.15)):
        ps.append(lk_stick(TIMBER, (1.70 + d, y, SZ + 0.04), (-0.60 + d, y, SZ + 0.04), 0.07))
        ps.append(hull(PLANK, [(x, y + dy, SZ + 0.01 + dz) for x in (-0.50 + d, -1.30 + d) for dy in (-0.09, 0.09) for dz in (0.0, 0.05)]))
    # a heap of brown net on the floorboards forward of the stern sheets
    ps.append(lathe('dirt.301', [(LK_FLOOR - 0.02, 0.36), (LK_FLOOR + 0.20, 0.30), (LK_FLOOR + 0.36, 0.14)], 8, c=(-1.45, 0.12, 0), sx=1.25))
    # three shores a side from pads on the mud up under the bilge; the -Y ones staggered so the two sides differ
    for sy, xs in ((1, (-1.25, 0.05, 1.20)), (-1, (-1.05, 0.30, 1.35))):
        for i, x in enumerate(xs):
            zt = 0.98; yt = half(x, zt) + 0.05
            foot = (x + (-0.28, 0.0, 0.28)[i] * sy, sy * (yt + 0.50), 0.02)
            ps.append(lk_stick(TIMBER, foot, (x, sy * yt, zt), 0.11, 1))
            ps.append(hull(TIMBER, [(foot[0] + dx, foot[1] + dy, z) for dx in (-0.14, 0.14) for dy in (-0.10, 0.10) for z in (-0.03, 0.05)], 1))
    return ps

# ---------------------------------------------------------------- the cog, an old one-masted ship moored for good (request ship_cog_a)
# A round-hulled clinker cog 13 between the posts, afloat. Built about its waterline (z 0 below), then lowered so the
# origin is at ground with the water at -0.30 and the keel on the bed at -0.60, as ship_cargo_a. Stern -X to stem +X, beam along Y; castles fore and aft, one mast, its square
# sail furled on a cocked yard with a few torn cloths hanging, slack rigging. Unpainted weathered timber, weed
# along the waterline. Stations: (x, half-beam at the sheer, sheer, keel skin bottom).
CG_ST = [(-6.05, 1.55, 3.20, 0.05), (-5.45, 2.25, 3.00, -0.12), (-4.20, 2.72, 2.82, -0.20), (-2.20, 2.88, 2.70, -0.20),
         (0.40, 2.90, 2.66, -0.20), (2.60, 2.80, 2.74, -0.20), (4.30, 2.36, 2.98, -0.16), (5.40, 1.50, 3.28, -0.04), (6.05, 0.30, 3.58, 0.20)]
CG_W = [(0.0, 0.50), (0.10, 0.80), (0.25, 0.93), (0.45, 0.99), (0.70, 1.0), (1.0, 0.97)]   # half-width / half-beam, keel (0) to sheer (1): a flat floor, near-upright sides
CG_STRAKES = (0.0, 0.08, 0.17, 0.29, 0.41, 0.53, 0.65, 0.77, 0.89, 1.0)                 # nine lapped strakes a side
CG_MAT = {0: TAR, 1: TAR, 3: TIMBER, 6: TIMBER, 8: TIMBER}                                   # tarred below the water; a few strakes a darker timber
CG_WEED = {(-1, 1), (-1, 2), (-1, 5), (1, 2), (1, 4), (1, 5), (1, 6)}                       # (side, segment): weed on the strake just above the water
CG_DECK, CG_AFT, CG_FWD = 2.05, 4.15, 4.00                                                 # main deck; the after- and forecastle decks
CG_AX, CG_FX = (-6.40, -3.30), (3.70, 6.25)                                                # the castles' x spans
CG_MX, CG_MTOP, CG_YZ = 0.60, 12.75, 10.30                                                 # the mast's x, its truck, the yard
CG_WATER = -0.30                                                                           # the water surface in the kit's harbour frame (origin at ground)
def cg_lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1:]
    for a, b in zip(tab, tab[1:]):
        if a[0] <= x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * f for p, q in zip(a[1:], b[1:]))
    return tab[-1][1:]
def cg_line(pts, w=0.065, mat=TIMBER):
    """A rope through pts, one stick per leg."""
    return [lk_stick(mat, a, b, w, 0) for a, b in zip(pts, pts[1:])]
def cg_sag(a, b, sag, n=4):
    """n legs from a to b, hanging sag at the middle."""
    return [tuple(p + (q - p) * i / n for p, q in zip(a, b))[:2] + (a[2] + (b[2] - a[2]) * i / n - sag * 4 * (i / n) * (1 - i / n),) for i in range(n + 1)]
def ship_cog():
    """An old cog moored for good: a broad clinker hull, castles fore and aft with railed decks, one mast with
    its square sail furled on a cocked yard and a few torn cloths hanging, slack shrouds and stays, weed at the waterline."""
    def w(t):
        for (t0, w0), (t1, w1) in zip(CG_W, CG_W[1:]):
            if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
        return CG_W[-1][1]
    def at(x): return cg_lerp(CG_ST, x)
    def half(x, z):
        b, s, k = at(x); return w(min(max((z - k) / (s - k), 0.0), 1.0)) * b
    LAP, TH = 0.05, 0.08
    ps = []
    # the hull: nine lapped strakes a side, the lower edge of each standing out over the one below
    for i, ((x0, b0, s0, k0), (x1, b1, s1, k1)) in enumerate(zip(CG_ST, CG_ST[1:])):
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(CG_STRAKES, CG_STRAKES[1:])):
                pts = []
                for x, b, s, kz in ((x0, b0, s0, k0), (x1, b1, s1, k1)):
                    for t, out in ((ta, LAP), (tb, 0.0)):
                        yy = w(t) * b + out; z = kz + t * (s - kz)
                        pts += [(x, sy * yy, z), (x, sy * max(yy - TH, 0.0), z)]
                ps.append(hull('pine.503' if k == 2 and (sy, i) in CG_WEED else CG_MAT.get(k, PLANK), pts, 1))
            # the capping rail along the sheer, and a heavy wale a third of the way down
            ps.append(hull(TIMBER, [(x, sy * yy, z) for x, b, s in ((x0, b0, s0), (x1, b1, s1)) for yy in (b + 0.06, max(b - TH - 0.06, 0.0)) for z in (s - 0.02, s + 0.10)], 1))
            ps.append(hull(TAR, [(x, sy * (w(0.62) * b + o), kz + 0.62 * (s - kz) + dz) for x, b, s, kz in ((x0, b0, s0, k0), (x1, b1, s1, k1)) for o in (0.0, 0.11) for dz in (-0.07, 0.07)], 1))
        ps.append(hull('ink', [(x, sy * 0.10, z) for x, kz in ((x0, k0), (x1, k1)) for sy in (-1, 1) for z in (min(kz, -0.10) - 0.10, kz + 0.10)], 1))   # the keel
        # the main deck, under the castles too (their bulkheads close it)
        ps.append(hull(PLANK, [(x, sy * (half(x, CG_DECK) - TH), CG_DECK + dz) for x in (x0, x1) for sy in (-1, 1) for dz in (-0.10, 0.0)], 1))
    # stem and sternpost, straight and raked; the rudder hung on the post, its tiller in under the aftercastle
    ps.append(hull(TIMBER, [(x, sy * 0.12, z) for sy in (-1, 1) for x, z in ((5.85, -0.30), (6.05, -0.30), (6.70, 4.70), (6.48, 4.72))], 3))
    ps.append(hull(TIMBER, [(x, sy * 0.12, z) for sy in (-1, 1) for x, z in ((-5.90, -0.30), (-6.10, -0.30), (-6.55, 3.40), (-6.35, 3.40))], 3))
    ps.append(hull(TAR, [(x, y, z) for y in (-0.08, 0.08) for x, z in ((-6.20, 3.20), (-6.06, -0.28), (-6.95, -0.10), (-7.00, 2.30), (-6.70, 3.20))], 2))
    ps.append(hull(TIMBER, [(x, sy * yy, z) for x in (-6.25, -6.12) for sy in (-1, 1) for yy, z in ((1.58, 3.20), (1.20, 1.20), (0.20, 0.05))], 2))   # the stern planking's flat
    # the aftercastle: planked sides from the sheer up past its deck (a low bulwark), the stern's flat, a bulkhead with a door to the waist
    def castle(xs, top, cw, front, back=None):
        out = []
        for xa, xb in zip(xs, xs[1:]):
            for sy in (-1, 1):
                for j, (za, zb) in enumerate(((0.0, 0.45), (0.45, 0.90), (0.90, None))):
                    seg = []
                    for x in (xa, xb):
                        b, s, _ = at(min(max(x, CG_ST[0][0]), CG_ST[-1][0])); c = cw(x); z0 = s - 0.05
                        z1 = top + 0.38 if zb is None else min(z0 + zb, top + 0.38)
                        seg += [(x, sy * yy, z) for yy in (c + 0.02, c - 0.10) for z in (min(z0 + za, z1 - 0.05), z1)]
                    out.append(hull((PLANK, TIMBER, PLANK)[j], seg, 1))
            out.append(hull(PLANK, [(x, sy * (cw(x) - 0.06), top + dz) for x in (xa, xb) for sy in (-1, 1) for dz in (-0.12, 0.0)], 1))
        fx = front; fw = cw(fx) - 0.05; d = 1 if fx > xs[0] else -1   # d: which way the bulkhead faces (toward the waist)
        out.append(hull(PLANK, [(fx + d * dd, sy * fw, z) for dd in (-0.10, 0.0) for sy in (-1, 1) for z in (CG_DECK, top)], 2))
        out.append(hull('ink', [(fx + d * dd, y, z) for dd in (0.0, 0.04) for y in (-0.45, 0.45) for z in (CG_DECK + 0.02, CG_DECK + 1.55)], 0))
        out.append(hull(TIMBER, [(fx + d * dd, y, z) for dd in (0.0, 0.08) for y in (-0.60, 0.60) for z in (CG_DECK + 1.55, CG_DECK + 1.72)], 1))
        if back is not None:   # the castle's flat end over the sternpost
            bw = cw(back) - 0.02
            out.append(hull(PLANK, [(back + dd, sy * bw, z) for dd in (0.0, 0.10) for sy in (-1, 1) for z in (2.95, top + 0.38)], 2))
        return out
    acw = lambda x: cg_lerp([(-6.40, 1.62), (-5.45, 2.25), (-4.20, 2.72), (-3.30, 2.82)], x)[0]
    fcw = lambda x: cg_lerp([(3.70, 2.62), (4.30, 2.36), (5.40, 1.50), (6.05, 0.30), (6.25, 0.18)], x)[0]
    ps += castle([-6.40, -5.45, -4.20, -3.30], CG_AFT, acw, -3.30, back=-6.40)
    ps += castle([3.70, 4.30, 5.40, 6.05], CG_FWD, fcw, 3.70)
    # the castles' rails: posts round the decks and a top rail, a gap at the ladder
    def rail(pts, top, gaps=()):
        out = []
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            L = math.hypot(xb - xa, yb - ya); n = max(1, round(L / 0.62))
            for i in range(n + 1):
                f = i / n; x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
                out.append(hull(TIMBER, [(x + dx, y + dy, z) for dx in (-0.07, 0.07) for dy in (-0.07, 0.07) for z in (top + 0.30, top + 0.88)], 3))
            out.append(lk_stick(TIMBER, (xa, ya, top + 0.84), (xb, yb, top + 0.84), 0.12, 1))
        return out
    ps += rail([(-3.32, -2.72), (-4.20, -2.66), (-5.45, -2.19), (-6.38, -1.56), (-6.38, 1.56), (-5.45, 2.19), (-4.20, 2.66), (-3.32, 2.72)], CG_AFT)
    ps += rail([(3.72, -2.55), (4.30, -2.30), (5.40, -1.44), (6.10, -0.25), (6.10, 0.25), (5.40, 1.44), (4.30, 2.30), (3.72, 2.55)], CG_FWD)
    ps += rail([(-3.30, -2.75), (-3.30, -0.85)], CG_AFT) + rail([(-3.30, 0.55), (-3.30, 2.75)], CG_AFT)
    ps += rail([(3.70, -2.58), (3.70, -0.55)], CG_FWD) + rail([(3.70, 0.85), (3.70, 2.58)], CG_FWD)
    # ladders up from the waist to each castle, in the rail gaps
    for x0, x1, top, y in ((-2.55, -3.25, CG_AFT, -0.15), (2.95, 3.65, CG_FWD, 0.15)):
        for sy in (-1, 1):
            ps.append(lk_stick(TIMBER, (x0, y + sy * 0.32, CG_DECK), (x1, y + sy * 0.32, top + 0.05), 0.10, 1))
        for i in range(1, 6):
            f = i / 6; x, z = x0 + (x1 - x0) * f, CG_DECK + (top - CG_DECK) * f
            ps.append(hull(TIMBER, [(x + dx, y + yy, z + dz) for dx in (-0.06, 0.06) for yy in (-0.32, 0.32) for dz in (-0.03, 0.03)], 2))
    # the waist: hatch, a pair of barrels and a crate lashed by the mast, a coil of rope
    ps.append(hull(TIMBER, [(x, y, z) for x in (-2.10, -0.70) for y in (-0.80, 0.80) for z in (CG_DECK - 0.02, CG_DECK + 0.24)], 1))
    ps.append(hull('ink', [(x, y, z) for x in (-2.00, -0.80) for y in (-0.70, 0.70) for z in (CG_DECK, CG_DECK + 0.26)], 0))
    for gx in (-1.80, -1.52, -1.24, -0.96):
        ps.append(hull(TIMBER, [(x, y, z) for x in (gx - 0.05, gx + 0.05) for y in (-0.70, 0.70) for z in (CG_DECK + 0.20, CG_DECK + 0.27)], 1))
    for cx, cy in ((1.55, -1.45), (1.65, -0.85)):
        ps.append(lathe(TIMBER, [(CG_DECK, 0.26), (CG_DECK + 0.38, 0.31), (CG_DECK + 0.76, 0.26)], 8, c=(cx, cy, 0)))
        for z in (0.12, 0.62):
            ps.append(lathe(TAR, [(CG_DECK + z, 0.29 if z < 0.3 else 0.285), (CG_DECK + z + 0.07, 0.30)], 8, c=(cx, cy, 0)))
    ps.append(hull(PLANK, [(x, y, z) for x in (1.30, 2.10) for y in (0.70, 1.55) for z in (CG_DECK, CG_DECK + 0.62)], 2))
    ps.append(hull(TIMBER, [(x, y, z) for x in (1.28, 2.12) for y in (1.08, 1.17) for z in (CG_DECK, CG_DECK + 0.64)], 0))
    ps += ring(TIMBER, [(CG_DECK, 0.36), (CG_DECK + 0.16, 0.36)], 0.16, 10, c=(-2.75, 1.70, 0))
    # the mast, its partners, the masthead cap
    ps.append(lathe(TIMBER, [(CG_DECK - 0.1, 0.24), (CG_MTOP - 0.6, 0.16), (CG_MTOP, 0.13)], 8, c=(CG_MX, 0, 0)))
    ps.append(hull(TIMBER, [(CG_MX + u, v, CG_DECK + h) for u in (-0.38, 0.38) for v in (-0.38, 0.38) for h in (0.0, 0.22)], 0))
    ps.append(hull(TIMBER, [(CG_MX + u, v, z) for u in (-0.22, 0.30) for v in (-0.22, 0.22) for z in (CG_MTOP - 1.10, CG_MTOP - 0.80)], 1))
    # the yard, cocked: its -Y arm sags, the sail furled along it in bunts, gaskets round it
    ya, yb = (CG_MX + 0.25, -3.25, CG_YZ - 0.55), (CG_MX + 0.25, 3.25, CG_YZ + 0.10)
    ps.append(lk_stick(TIMBER, ya, yb, 0.16, 1))
    yz = lambda y: ya[2] + (yb[2] - ya[2]) * (y - ya[1]) / (yb[1] - ya[1])
    furl = [(-2.70, 0.10), (-2.10, 0.22), (-1.00, 0.30), (0.10, 0.34), (1.20, 0.30), (2.20, 0.24), (2.80, 0.12)]
    for (ya_, ra), (yb_, rb) in zip(furl, furl[1:]):
        ps.append(hull(SAIL, [(CG_MX + 0.25 + r * math.sin(a), y, yz(y) - 0.08 - r * 0.85 * (1 - math.cos(a)) * 0.6 - r * 0.4) for y, r in ((ya_, ra), (yb_, rb)) for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]], 2))
    for y in (-2.0, -0.8, 0.6, 1.9):
        r = 0.32
        ps.append(hull(TIMBER, [(CG_MX + 0.25 + (r + 0.02) * math.sin(a), y + d, yz(y) - 0.08 - r * 0.4 - (r + 0.02) * 0.85 * math.cos(a) * 0.6) for d in (-0.04, 0.04) for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]], 0))
    # torn cloths hanging out of the furl: ragged strips, longest in the middle of each tear, stirring aft
    for y0, y1, lens in ((-1.75, -0.55, (1.10, 2.05, 1.55, 2.40, 0.90)), (0.85, 1.75, (0.70, 1.35, 0.95, 0.55))):
        n = len(lens); dw = (y1 - y0) / n
        for i, L in enumerate(lens):
            ys = (y0 + i * dw + 0.02, y0 + (i + 1) * dw - 0.02); zt = yz((ys[0] + ys[1]) / 2) - 0.30
            ps.append(hull(SAIL, [(CG_MX + 0.30 + lean, y, z) for y in ys for z, lean in ((zt, 0.0), (zt - L, -0.18 - 0.05 * i))] +
                           [(CG_MX + 0.34 + lean, y, z) for y in ys for z, lean in ((zt, 0.0), (zt - L, -0.18 - 0.05 * i))], 2))
    # shrouds: three a side from under the masthead to the chains at the sheer, with ratlines across them
    MH = CG_MTOP - 1.20
    for sy in (-1, 1):
        feet = []
        for x in (-0.50, 0.25, 1.00):
            b, s, _ = at(x); feet.append((x, sy * (b + 0.14), s + 0.05))
            ps.append(lk_stick(TIMBER, (CG_MX - 0.05, sy * 0.15, MH), feet[-1], 0.07, 0))
            ps.append(hull(TAR, [(x + dx, sy * (b + 0.12 + dy), z) for dx in (-0.07, 0.07) for dy in (0.0, 0.08) for z in (s - 0.65, s + 0.10)], 3))   # chain plate
        top = (CG_MX - 0.05, sy * 0.15, MH)
        for i in range(1, 11):
            f = i / 12
            a = tuple(p + (q - p) * f for p, q in zip(feet[0], top)); c = tuple(p + (q - p) * f for p, q in zip(feet[2], top))
            ps.append(lk_stick(TIMBER, a, c, 0.065, 0))
    # stays and braces, slack: the forestay to the stem head, a backstay over the aftercastle, the yard's braces to the castle rails,
    # a lift from the masthead to each yard arm, and one brace parted and hanging
    ps += cg_line(cg_sag((CG_MX + 0.1, 0, CG_MTOP - 1.0), (6.55, 0, 4.60), 0.55))
    ps += cg_line(cg_sag((CG_MX - 0.1, 0, CG_MTOP - 1.0), (-5.80, 0, CG_AFT + 0.88), 0.45))
    ps += cg_line(cg_sag((ya[0], 3.20, yb[2]), (-5.20, 2.15, CG_AFT + 0.86), 0.90))
    ps += cg_line(cg_sag((ya[0], -3.20, ya[2] + 0.02), (-4.20, -2.62, CG_AFT + 0.86), 0.70))
    for e in (ya, yb):
        ps += cg_line(cg_sag((CG_MX + 0.12, 0, CG_MTOP - 0.95), (e[0], e[1] * 0.97, e[2] + 0.05), 0.12, 2))
    ps += cg_line([(yb[0], 3.0, yz(3.0)), (yb[0] + 0.20, 3.10, yz(3.0) - 1.60), (yb[0] + 0.45, 3.05, yz(3.0) - 3.10)])
    # the bowsprit over the forecastle, a stay down from it to the stem
    ps.append(lk_stick(TIMBER, (5.10, 0, CG_FWD + 0.30), (7.75, 0, CG_FWD + 1.25), 0.20, 1))
    ps += cg_line(cg_sag((7.65, 0, CG_FWD + 1.20), (6.30, 0, 0.90), 0.10, 2))
    # built about the waterline; lowered into the kit's harbour frame (origin at ground, the water at CG_WATER), as ship_cargo_a
    return [(p[0], p[1], [(x, y, z + CG_WATER) for x, y, z in p[2]], p[3]) for p in ps]

# ---------------------------------------------------------------- a moored merchantman (request ship_cargo_a)
# A big old two-masted merchant ship, moored for good off the harbour jetty: built like the Gannet (stations along X,
# stern -X to stem +X), afloat and upright. Origin: the ship's centre at ground (z 0), the water at -0.30 (props'
# boats' frame); the keel 1.25 under it. A raised stern castle (the quarterdeck, its rail and the wheel) and a low
# forecastle stand on the hull's sheer; the main deck runs between them, 0.9 under the sheer.
# Stations: (x, half-beam at the sheer, sheer, keel).
SC_ST = [(-10.40, 2.30, 3.05, -0.55), (-9.60, 2.80, 2.85, -0.95), (-7.80, 3.15, 2.62, -1.20), (-4.50, 3.30, 2.42, -1.25),
         (-0.50, 3.32, 2.35, -1.25), (3.20, 3.20, 2.42, -1.25), (6.00, 2.80, 2.62, -1.18), (8.20, 2.05, 2.88, -0.95),
         (9.60, 1.10, 3.10, -0.55), (10.40, 0.10, 3.30, 0.05)]
SC_W = [(0.0, 0.08), (0.12, 0.45), (0.30, 0.78), (0.50, 0.95), (0.68, 1.0), (0.85, 0.985), (1.0, 0.94)]   # half-width / half-beam, keel (0) to sheer (1)
SC_STRAKES = (0.0, 0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84, 1.0)
SC_WALES = ((0.56, 0.62), (0.80, 0.85))     # two tarred wales standing proud of the planking
SC_DROP, SC_TH = 0.90, 0.10                  # the main deck under the sheer; plank thickness
SC_QD_X, SC_QD_Z, SC_QD_RAIL = -5.20, 3.55, 0.85   # the quarterdeck: its front edge, its floor, its rail's height
SC_FC_X, SC_FC_Z, SC_FC_RAIL = 7.00, 3.15, 0.70    # the forecastle
SC_WATER = -0.30
def sc_w(t):
    for (t0, w0), (t1, w1) in zip(SC_W, SC_W[1:]):
        if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return SC_W[-1][1] if t > 1 else SC_W[0][1]
def sc_st(x):
    x = min(max(x, SC_ST[0][0]), SC_ST[-1][0])
    for a, b in zip(SC_ST, SC_ST[1:]):
        if a[0] <= x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * f for p, q in zip(a, b))
def sc_half(x, z):
    """The hull's half-width at x and height z (outside of the planking)."""
    _, b, s, k = sc_st(x); return sc_w(min(max((z - k) / (s - k), 0.0), 1.0)) * b
def sc_deck(x):
    _, b, s, k = sc_st(x); return s - SC_DROP
def sc_sag(a, b, drop, n=5):
    return [tuple(p + (q - p) * i / n for p, q in zip(a, b))[:2] + (a[2] + (b[2] - a[2]) * i / n - drop * 4 * (i / n) * (1 - i / n),) for i in range(n + 1)]
def sc_line(mat, pts, w=0.07):
    return [lk_stick(mat, p, q, w, 1) for p, q in zip(pts, pts[1:])]

SC_MASTS = {  # name: (x, top platform z, masthead z, truck z, [(yard z, half-length)])
    'fore': (5.20, 8.70, 9.30, 14.60, [(6.70, 3.10), (11.40, 2.30)]),
    'main': (-1.20, 10.20, 10.80, 16.70, [(7.90, 3.45), (13.00, 2.55)]),
}
def ship_cargo():
    """A big old merchantman 21 long on the water (24 with the rudder and bowsprit), 7 across, 18 from keel to the
    main truck: weathered brown carvel planking with two tarred wales, tarred below the water, moss at the
    waterline; a high square stern castle with cabin windows, the quarterdeck, its rail, ladders up and the wheel;
    a low forecastle; two masts with tops, the sails furled on the yards but the main topsail hanging loose and
    torn; shrouds and ratlines, stays to the bowsprit, a few braces hanging slack; a hatch, capstan, barrels."""
    ps = []
    H = lambda mat, pts, gr=1: ps.append(hull(mat, pts, gr))
    box = lambda mat, lo, hi, gr=1: H(mat, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], gr)
    def pt(st, t, inset=0.0):
        x, b, s, k = st
        return (x, sc_w(t) * b - inset, k + t * (s - k))
    t_at = lambda st, z: (z - st[3]) / (st[2] - st[3])
    # ---- the hull: strakes a side, tarred below the water; wales; a cap rail along the sheer
    for A, B in zip(SC_ST, SC_ST[1:]):
        for sy in (-1, 1):
            for ta, tb in zip(SC_STRAKES, SC_STRAKES[1:]):
                pts = [(x, sy * y, z) for st in (A, B) for t in (ta, tb) for ins in (0.0, SC_TH) for x, y, z in [pt(st, t, ins)]]
                zmid = sum(p[2] for p in pts) / len(pts)
                H(TAR if zmid < SC_WATER - 0.05 else PLANK, pts)
            for ta, tb in SC_WALES:
                H('ink', [(x, sy * (y + o), z) for st in (A, B) for t in (ta, tb) for o in (-0.02, 0.12) for x, y, z in [pt(st, t)]])
            H(TIMBER, [(st[0], sy * yy, st[2] + dz) for st in (A, B) for yy in (sc_w(1.0) * st[1] + 0.05, max(sc_w(1.0) * st[1] - SC_TH - 0.06, 0.0)) for dz in (0.0, 0.10)])
            # moss and weed along the waterline, a hand above and below it
            if A[3] < SC_WATER - 0.2 and B[3] < SC_WATER - 0.2:
                H(MOSS, [(x, sy * (y + 0.035), z) for st in (A, B) for zz in (SC_WATER - 0.16, SC_WATER + 0.20) for x, y, z in [pt(st, t_at(st, zz))]] +
                        [(x, sy * (y - 0.02), z) for st in (A, B) for zz in (SC_WATER - 0.16, SC_WATER + 0.20) for x, y, z in [pt(st, t_at(st, zz))]], 1)
        # the keel; the main deck
        H('ink', [(st[0], sy * 0.13, st[3] + dz) for st in (A, B) for sy in (-1, 1) for dz in (-0.12, 0.30)])
        H(PLANK, [(st[0], sy * max(sc_half(st[0], st[2] - SC_DROP) - SC_TH, 0.0), st[2] - SC_DROP + dz) for st in (A, B) for sy in (-1, 1) for dz in (-0.10, 0.0)])
    # stem post standing proud; the transom closing the square stern, raked aft; the rudder
    H(TIMBER, [(x, sy * 0.12, z) for sy in (-1, 1) for x, z in ((10.10, -0.05), (10.50, 0.30), (10.75, 3.75), (10.45, 3.85), (10.25, 3.20))], 3)
    T = SC_ST[0]; TX = T[0]
    rake = lambda z: TX - 0.10 * (z - T[3])
    tr = [(rake(z) + dx, sy * (y - 0.02), z) for t in SC_STRAKES for x, y, z in [pt(T, t)] for sy in (-1, 1) for dx in (0.0, 0.15)]
    H(PLANK, tr, 2)
    H(TAR, [(x - 0.03, y * 1.02, z) for x, y, z in tr if z < 0.6] + [(rake(0.6) - 0.03, sy * sc_w(t_at(T, 0.6)) * T[1], 0.6) for sy in (-1, 1)], 2)
    H(TIMBER, [(x, y, z) for y in (-0.08, 0.08) for x, z in ((TX - 0.15, 3.40), (TX - 0.10, -0.75), (TX - 0.65, -0.55), (TX - 0.75, 2.40))], 2)   # rudder
    # ---- the stern castle: sides on the sheer up to the quarterdeck's rail, a stern wall with windows, the floor
    QT = SC_QD_Z + SC_QD_RAIL
    xs = [TX, -9.60, -8.70, -7.80, -6.50, SC_QD_X]
    for xa, xb in zip(xs, xs[1:]):
        for sy in (-1, 1):
            pts = []
            for x in (xa, xb):
                st = sc_st(x); yy = sc_w(1.0) * st[1]
                for z, inn in ((st[2] - 0.02, 0.0), (QT, 0.16)):
                    pts += [(x, sy * (yy - inn), z), (x, sy * (yy - inn - SC_TH), z)]
            H(PLANK, pts, 1)
            H(TIMBER, [(x, sy * (sc_w(1.0) * sc_st(x)[1] - 0.16 + o), QT + dz) for x in (xa, xb) for o in (0.05, -SC_TH - 0.05) for dz in (0.0, 0.10)])
            H('ink', [(x, sy * (sc_w(1.0) * sc_st(x)[1] - 0.16 * f + 0.06), z) for x in (xa, xb) for f, z in ((0.55, SC_QD_Z - 0.20), (0.55, SC_QD_Z - 0.05)) for _ in (0,)]
                   + [(x, sy * (sc_w(1.0) * sc_st(x)[1] - 0.16 * 0.55 - 0.08), z) for x in (xa, xb) for z in (SC_QD_Z - 0.20, SC_QD_Z - 0.05)])
    hw = lambda x, z: sc_w(1.0) * sc_st(x)[1] - 0.16 * (z - sc_st(x)[2]) / (QT - sc_st(x)[2])
    H(PLANK, [(rake(z) + dx, sy * (hw(TX, z) if z > T[2] else sc_w(1.0) * T[1]), z) for z in (T[2] - 0.05, QT) for sy in (-1, 1) for dx in (-0.02, 0.14)], 2)
    H(TIMBER, [(rake(QT) + dx, sy * (hw(TX, QT) + 0.05), QT + dz) for sy in (-1, 1) for dx in (-0.10, 0.20) for dz in (0.0, 0.14)])   # taffrail
    # the stern windows: a row of four lights under a carved band, in the cabin under the quarterdeck
    for y in (-1.35, -0.45, 0.45, 1.35):
        for z0, z1, d, mat in ((2.00, 2.75, 0.06, TIMBER), (2.08, 2.67, 0.10, 'ink')):
            H(mat, [(rake(z) - d, y + dy, z) for z in (z0, z1) for dy in (-0.32 + (z0 - 2.0), 0.32 - (z0 - 2.0))] + [(rake(z) + 0.05, y + dy, z) for z in (z0, z1) for dy in (-0.3, 0.3)])
    H('ink', [(rake(z) - 0.08, sy * (sc_w(t_at(T, z)) * T[1] - 0.05), z) for z in (2.85, 3.05) for sy in (-1, 1)] + [(rake(z) + 0.05, sy * 1.6, z) for z in (2.85, 3.05) for sy in (-1, 1)])
    # two small cabin lights a side under the quarterdeck
    for sy in (-1, 1):
        for x in (-9.0, -7.3):
            for z0, z1, o, mat in ((2.30, 2.90, 0.05, TIMBER), (2.38, 2.82, 0.08, 'ink')):
                yy = sc_half(x, (z0 + z1) / 2)
                H(mat, [(xx, sy * (yy + o * f), z) for xx in (x - 0.28 + (z0 - 2.3), x + 0.28 - (z0 - 2.3)) for z in (z0, z1) for f in (-1, 1)])
    # the quarterdeck floor, its front wall over the main deck with a door, the breast rail, ladders up
    QW = lambda x: sc_w(1.0) * sc_st(x)[1] - 0.10
    H(PLANK, [(x, sy * QW(x), SC_QD_Z + dz) for x in (TX + 0.05, -8.7, SC_QD_X) for sy in (-1, 1) for dz in (-0.12, 0.0)], 1)
    dz0 = sc_deck(SC_QD_X)
    H(PLANK, [(SC_QD_X + dx, sy * QW(SC_QD_X), z) for dx in (-0.12, 0.0) for sy in (-1, 1) for z in (dz0, SC_QD_Z)], 2)
    for y in (-1.0, 1.0):
        box('ink', (SC_QD_X + 0.0, y - 0.38, dz0), (SC_QD_X + 0.05, y + 0.38, dz0 + 1.55), 0)
        box(TIMBER, (SC_QD_X - 0.02, y - 0.48, dz0 + 1.55), (SC_QD_X + 0.09, y + 0.48, dz0 + 1.68), 2)
    for y in [i * 0.42 - 2.94 for i in range(15)]:
        if abs(abs(y) - 2.1) < 0.5: continue
        box(TIMBER, (SC_QD_X - 0.05, y - 0.04, SC_QD_Z), (SC_QD_X + 0.05, y + 0.04, SC_QD_Z + 0.75), 3)
    for sy in (-1, 1):
        box(TIMBER, (SC_QD_X - 0.07, sy * 1.65, SC_QD_Z + 0.75), (SC_QD_X + 0.07, sy * QW(SC_QD_X), SC_QD_Z + 0.85), 2)
        # a ladder up each side, from the main deck forward of the break
        for i in range(6):
            f = (i + 1) / 7.0; z = dz0 + f * (SC_QD_Z - dz0); x = SC_QD_X + 1.30 * (1 - f)
            box(PLANK, (x - 0.12, sy * 1.65 if sy > 0 else -2.55, z - 0.06), (x + 0.12, sy * 2.55 if sy > 0 else -1.65, z), 1)
        for y in (1.62, 2.58):
            ps.append(lk_stick(TIMBER, (SC_QD_X + 1.35, sy * y, dz0), (SC_QD_X - 0.02, sy * y, SC_QD_Z + 0.05), 0.08))
            ps.append(lk_stick(TIMBER, (SC_QD_X + 1.35, sy * y, dz0 + 0.85), (SC_QD_X + 0.05, sy * y, SC_QD_Z + 0.85), 0.06))
    # the wheel on the quarterdeck, the helm's post, a binnacle; a stern lantern on the taffrail
    WX, WZ, WR = -6.70, SC_QD_Z + 0.95, 0.52
    box(TIMBER, (WX - 0.30, -0.14, SC_QD_Z), (WX - 0.08, 0.14, WZ + 0.06), 3)
    rim = [(WX, WR * math.cos(2 * math.pi * i / 12), WZ + WR * math.sin(2 * math.pi * i / 12)) for i in range(13)]
    ps.extend(sc_line(TIMBER, rim, 0.08))
    for i in range(4):
        a = math.pi * i / 4 + math.pi / 8; ca, sa = math.cos(a), math.sin(a)
        ps.append(lk_stick(TIMBER, (WX, -(WR + 0.16) * ca, WZ - (WR + 0.16) * sa), (WX, (WR + 0.16) * ca, WZ + (WR + 0.16) * sa), 0.065))
    ps.append(lathe(TIMBER, [(-0.10, 0.12), (0.10, 0.12)], 6, axis='x', c=(WX, 0, WZ)))
    ps.append(lathe(TIMBER, [(SC_QD_Z, 0.22), (SC_QD_Z + 0.85, 0.18), (SC_QD_Z + 1.0, 0.12)], 6, c=(WX + 1.1, 0, 0)))
    LX = rake(QT) - 0.15
    box(IRON, (LX - 0.04, -0.04, QT + 0.14), (LX + 0.04, 0.04, QT + 0.70), 3)
    ps.append(lathe(IRON, [(QT + 0.62, 0.13), (QT + 0.95, 0.14), (QT + 1.10, 0.05)], 6, c=(LX - 0.05, 0, 0)))
    ps.append(lathe('ink', [(QT + 0.66, 0.11), (QT + 0.92, 0.11)], 6, c=(LX - 0.05, 0, 0), sx=1.08, sy=1.08))
    # ---- the forecastle: sides on the sheer, the floor, the front wall with a door, a rail
    FT = SC_FC_Z + SC_FC_RAIL
    fx = [SC_FC_X, 8.20, 9.00, 9.60, 10.10]
    FW = lambda x: sc_w(1.0) * sc_st(x)[1]
    for xa, xb in zip(fx, fx[1:]):
        for sy in (-1, 1):
            H(PLANK, [(x, sy * max(FW(x) - o, 0.02), z) for x in (xa, xb) for z in (sc_st(x)[2] - 0.02, FT) for o in (0.0, SC_TH)], 1)
            H(TIMBER, [(x, sy * max(FW(x) + o, 0.02), FT + dz) for x in (xa, xb) for o in (0.05, -SC_TH - 0.05) for dz in (0.0, 0.10)])
    H(PLANK, [(x, sy * max(FW(x) - 0.08, 0.02), SC_FC_Z + dz) for x in fx for sy in (-1, 1) for dz in (-0.12, 0.0)], 1)
    fz0 = sc_deck(SC_FC_X)
    H(PLANK, [(SC_FC_X + dx, sy * (FW(SC_FC_X) - 0.08), z) for dx in (0.0, 0.12) for sy in (-1, 1) for z in (fz0, SC_FC_Z)], 2)
    box('ink', (SC_FC_X - 0.05, -0.40, fz0), (SC_FC_X + 0.02, 0.40, fz0 + 1.20), 0)
    box(TIMBER, (SC_FC_X - 0.09, -0.50, fz0 + 1.20), (SC_FC_X + 0.02, 0.50, fz0 + 1.32), 2)
    for y in [i * 0.45 - 2.25 for i in range(11)]:
        if abs(y) < 0.3: continue
        box(TIMBER, (SC_FC_X - 0.05 + 0.0, y - 0.04, SC_FC_Z), (SC_FC_X + 0.05, y + 0.04, SC_FC_Z + 0.65), 3)
    box(TIMBER, (SC_FC_X - 0.07, -FW(SC_FC_X) + 0.08, SC_FC_Z + 0.65), (SC_FC_X + 0.07, FW(SC_FC_X) - 0.08, SC_FC_Z + 0.75), 2)
    # the bowsprit and its jib-boom, a cathead and an anchor hung at the bow (+Y side)
    ps.append(lk_stick(TIMBER, (8.40, 0, SC_FC_Z + 0.15), (12.40, 0, 5.05), 0.30, 1))
    ps.append(lk_stick(TIMBER, (11.60, 0, 4.82), (13.55, 0, 5.62), 0.16, 1))
    box(TIMBER, (9.05, 0.80, SC_FC_Z + 0.25), (9.30, 1.90, SC_FC_Z + 0.45), 2)
    AX, AY = 9.18, 1.90
    ps.append(lk_stick(IRON, (AX, AY, SC_FC_Z + 0.20), (AX, AY + 0.05, 0.70), 0.10))
    ps.append(lk_stick(IRON, (AX - 0.55, AY + 0.07, 1.05), (AX, AY + 0.05, 0.70), 0.09))
    ps.append(lk_stick(IRON, (AX + 0.55, AY + 0.07, 1.05), (AX, AY + 0.05, 0.70), 0.09))
    ps.append(lk_stick(TIMBER, (AX, AY - 0.55, SC_FC_Z + 0.05), (AX, AY + 0.65, SC_FC_Z + 0.05), 0.10))
    # ---- on the main deck: the hatch, capstan, barrels, a coil of rope, two bitts
    hz = sc_deck(1.8)
    box(TIMBER, (0.90, -1.05, hz - 0.05), (2.75, 1.05, hz + 0.30), 1)
    box('ink', (1.02, -0.93, hz), (2.63, 0.93, hz + 0.32), 0)
    for x in (1.35, 1.85, 2.35):   # the hatch half covered: three boards over the hold
        box(PLANK, (x - 0.22, -1.00, hz + 0.30), (x + 0.22, 1.00, hz + 0.38), 2)
    cz = sc_deck(-3.4)
    ps.append(lathe(TIMBER, [(cz, 0.42), (cz + 0.18, 0.42), (cz + 0.25, 0.30), (cz + 0.75, 0.30), (cz + 0.85, 0.40), (cz + 0.95, 0.40)], 8, c=(-3.4, 0, 0)))
    for i in range(4):
        a = math.pi * i / 4
        ps.append(lk_stick(TIMBER, (-3.4 - 0.75 * math.cos(a), -0.75 * math.sin(a), cz + 0.88), (-3.4 + 0.75 * math.cos(a), 0.75 * math.sin(a), cz + 0.88), 0.08))
    for x, y, r in ((3.65, -1.85, 0.0), (4.20, -1.95, 0.0), (3.85, -1.30, 0.0), (-2.30, 2.10, 0.0)):
        z = sc_deck(x)
        ps.append(lathe(TIMBER, [(z, 0.27), (z + 0.38, 0.33), (z + 0.76, 0.27)], 8, c=(x, y, 0)))
        ps.append(lathe(IRON, [(z + 0.16, 0.315), (z + 0.22, 0.32)], 8, c=(x, y, 0), grain=0))
        ps.append(lathe(IRON, [(z + 0.54, 0.315), (z + 0.60, 0.32)], 8, c=(x, y, 0), grain=0))
    z = sc_deck(-2.6)
    ps.append(lathe('dirt.301', [(z, 0.40), (z + 0.12, 0.42), (z + 0.20, 0.30)], 8, c=(-2.6, -1.9, 0)))
    for x in (-0.20, 6.40):
        for sy in (-1, 1):
            z = sc_deck(x); box(TIMBER, (x - 0.12, sy * 2.35 - 0.12, z), (x + 0.12, sy * 2.35 + 0.12, z + 0.60), 3)
    # ---- the masts: lower mast to its top, a platform, the topmast to the truck; yards with the sails furled
    rnd = _rnd(19)
    for name, (MX, TZ, HZ, TRK, yards) in SC_MASTS.items():
        dz = sc_deck(MX)
        ps.append(lathe(TIMBER, [(dz - 0.2, 0.26), (dz + 0.5, 0.25), (TZ, 0.20), (HZ, 0.17)], 8, c=(MX, 0, 0)))
        ps.append(lathe(TIMBER, [(TZ - 0.6, 0.15), (TRK - 0.25, 0.09), (TRK, 0.06)], 8, c=(MX + 0.30, 0, 0)))
        box(TIMBER, (MX - 0.08, -0.25, HZ - 0.15), (MX + 0.45, 0.25, HZ + 0.05), 1)    # the cap joining the two
        box(TIMBER, (MX - 0.75, -0.95, TZ - 0.10), (MX + 0.55, 0.95, TZ + 0.06), 1)    # the top
        box(TIMBER, (MX - 0.08, -0.80, TZ - 0.34), (MX + 0.08, 0.80, TZ - 0.12), 2)    # trestle trees
        box(TIMBER, (MX + 0.30 - 0.05, -0.55, TRK - 1.55), (MX + 0.30 + 0.05, 0.55, TRK - 1.45), 2)   # crosstrees
        for j, (YZ, YH) in enumerate(yards):
            yx = MX + (0.30 if YZ > HZ else 0.0) + 0.28
            ps.append(lathe(TIMBER, [(-YH, 0.06), (-YH * 0.5, 0.10), (0.0, 0.12), (YH * 0.5, 0.10), (YH, 0.06)], 8, axis='y', c=(yx, 0, YZ)))
            if name == 'main' and j == 1:
                # the main topsail hangs loose from its yard, torn into strips, the clews gone
                k = 6; bottom = [YZ - 2.10, YZ - 1.55, YZ - 2.25, YZ - 1.35, YZ - 1.95, YZ - 1.70]
                for i in range(k):
                    y0 = -YH * 0.86 + 2 * YH * 0.86 * i / k; y1 = y0 + 2 * YH * 0.86 / k - 0.03
                    zb = bottom[i]
                    H(SAIL, [(yx + 0.10 + d, y, YZ - 0.10) for y in (y0, y1) for d in (0.0, 0.05)] +
                            [(yx + 0.28 + d, y, (YZ + zb) / 2) for y in (y0, y1) for d in (0.0, 0.05)] +
                            [(yx + 0.16 + d, y + (0.10 if i < k / 2 else -0.10), zb) for y in (y0 + 0.08, y1 - 0.08) for d in (0.0, 0.05)], 3)
                continue
            # the furled sail: a lumpy roll along the top of the yard, tied with gaskets
            n = 7; ys = [-YH * 0.82 + 2 * YH * 0.82 * i / n for i in range(n + 1)]
            for i, (ya, yb) in enumerate(zip(ys, ys[1:])):
                ra, rb = [0.15 + 0.05 * rnd() - 0.06 * abs(v) / YH for v in (ya, yb)]
                H(SAIL, [(yx + r * 0.9 * math.cos(a) + 0.02, y, YZ - 0.05 + r * math.sin(a) * 0.95) for y, r in ((ya, ra), (yb, rb)) for a in [2 * math.pi * (q + 0.5) / 8 for q in range(8)]], 2)
            for y in ys[1:-1]:
                r = 0.21
                H(TIMBER, [(yx + r * math.cos(a), y + d, YZ - 0.05 + r * math.sin(a)) for d in (-0.04, 0.04) for a in [2 * math.pi * (q + 0.5) / 8 for q in range(8)]], 0)
    # ---- the standing rigging: channels, shrouds and ratlines; topmast shrouds; stays and backstays
    for name, (MX, TZ, HZ, TRK, yards) in SC_MASTS.items():
        for sy in (-1, 1):
            cz = sc_st(MX)[2] - 0.35; cy = sc_half(MX, cz) + 0.04
            box(TIMBER, (MX - 1.55, sy * cy, cz - 0.08), (MX + 0.65, sy * (cy + 0.32), cz + 0.04), 1)
            feet = [(MX + dx, sy * (sc_half(MX + dx, cz) + 0.30), cz) for dx in (-1.40, -0.85, -0.30, 0.25)]
            heads = [(MX - 0.05 * i, sy * 0.24, TZ - 0.30) for i in range(4)]
            for f, h in zip(feet, heads): ps.append(lk_stick('ink', f, h, 0.07))
            # ratlines across the shrouds every 0.55
            nz = int((TZ - 1.2 - cz) / 0.55)
            for i in range(1, nz):
                z = cz + 0.55 * i
                q = [tuple(a + (b - a) * (z - fz) / (hz_ - fz) for a, b in zip(F, Hh)) for F, Hh, fz, hz_ in ((feet[0], heads[0], feet[0][2], heads[0][2]), (feet[-1], heads[-1], feet[-1][2], heads[-1][2]))]
                ps.append(lk_stick('ink', q[0], q[1], 0.065))
            # topmast shrouds from the top's edge to under the crosstrees; a backstay from the topmast head to the side aft
            for dx in (-0.55, 0.15):
                ps.append(lk_stick('ink', (MX + dx, sy * 0.90, TZ), (MX + 0.30, sy * 0.10, TRK - 1.60), 0.065))
            bx = MX - 2.30
            ps.append(lk_stick('ink', (MX + 0.30, sy * 0.10, TRK - 1.60), (bx, sy * (sc_half(bx, sc_st(bx)[2]) + 0.05), sc_st(bx)[2] + 0.05), 0.065))
    F, M_ = SC_MASTS['fore'], SC_MASTS['main']
    ps.append(lk_stick('ink', (F[0], 0, F[2] - 0.2), (10.55, 0, 3.75), 0.08))                       # forestay to the stem head
    ps.append(lk_stick('ink', (F[0] + 0.30, 0, F[3] - 1.55), (13.40, 0, 5.58), 0.07))               # fore topmast stay to the jib-boom end
    ps.append(lk_stick('ink', (M_[0], 0, M_[2] - 0.2), (F[0] - 0.25, 0, sc_deck(F[0]) + 0.6), 0.08))  # mainstay to the foremast's foot
    ps.append(lk_stick('ink', (M_[0] + 0.30, 0, M_[3] - 1.55), (F[0] - 0.2, 0, F[1] + 0.05), 0.07))  # main topmast stay to the fore top
    # ---- the running rigging: braces from the yardarms aft to the rail, some hanging slack; lifts; a slack line overside
    for name, (MX, TZ, HZ, TRK, yards) in SC_MASTS.items():
        for j, (YZ, YH) in enumerate(yards):
            yx = MX + (0.30 if YZ > HZ else 0.0) + 0.28
            for sy in (-1, 1):
                tx = MX - 3.2 - 1.2 * j; tz = sc_st(tx)[2] + (SC_QD_RAIL + (SC_QD_Z - sc_st(tx)[2]) if tx < SC_QD_X else 0.1)
                slack = 0.9 if (name, j, sy) in (('fore', 0, 1), ('main', 0, -1), ('main', 1, 1)) else 0.15
                ps.extend(sc_line('ink', sc_sag((yx, sy * YH, YZ), (tx, sy * (sc_half(tx, sc_st(tx)[2]) - 0.1), tz), slack, 6), 0.065))
                ps.append(lk_stick('ink', (yx, sy * YH, YZ), (MX + (0.30 if YZ > HZ else 0.0), sy * 0.12, (HZ if YZ < HZ else TRK - 0.3)), 0.065))
    # a line hanging off the main yardarm to the water, slack, and a loose rope from the rail
    ps.extend(sc_line('ink', sc_sag((M_[0] + 0.28, -M_[4][0][1], M_[4][0][0]), (M_[0] + 1.2, -3.5, SC_WATER + 0.05), 0.5, 5), 0.065))
    return ps

# ---------------------------------------------------------------- the Kestrel, a walkable merchant ship (request ship_deck_a)
# The ship the game starts on: a two-masted merchant ship 21.6 on deck (25.5 with the bowsprit and rudder), built
# upright, stern (-X) to stem (+X), as four pieces on one origin: ship_deck_hull_a (hull, decks, bulwarks, the stair,
# the wheel, the hatch: the walkable piece), ship_deck_rig_a (masts, yards with furled sails, shrouds, stays),
# ship_deck_cargo_a (the ox pen with two oxen, netted cargo, luggage, barrels, rope) and ship_deck_a, all three in one.
# Origin: the harbour frame, as the boats: y 0 is ground level, the water surface -0.30 (KS_WL). The main deck is flat
# at KS_MAIN, the stern (quarter) deck at KS_QTR over a cabin front at x = KS_BREAK, with a stair up its middle.
# Port is +Y here (-Z in glTF, the front): the entry port (a gap in the bulwark) for the gangway is on that side.
# Stations: (x, half-beam at the sheer, sheer height, keel height).
KS_WL, KS_MAIN, KS_QTR, KS_BREAK = -0.30, 2.30, 3.80, -5.0
KS_ST = [(-11.0, 2.55, 3.60, -1.90), (-10.0, 2.95, 3.52, -2.15), (-8.0, 3.22, 3.44, -2.30), (-5.0, 3.34, 3.36, -2.35), (-2.0, 3.38, 3.30, -2.38),
         (-0.2, 3.38, 3.30, -2.38), (1.0, 3.37, 3.30, -2.38), (3.5, 3.30, 3.34, -2.36), (6.0, 3.05, 3.46, -2.25), (8.0, 2.55, 3.66, -2.00),
         (9.4, 1.80, 3.86, -1.55), (10.4, 0.85, 4.06, -0.85), (10.9, 0.12, 4.20, -0.10)]
KS_W = [(0.0, 0.08), (0.10, 0.42), (0.25, 0.70), (0.42, 0.88), (0.60, 0.97), (0.76, 1.0), (0.90, 0.99), (1.0, 0.96)]   # half-width / half-beam, keel (0) to sheer (1): a little tumblehome
KS_BANDS = [(-9.0, TAR), (-0.95, TAR), (-0.20, TAR), (0.45, PLANK), (1.15, PLANK), (1.80, 'blue'), (2.30, PLANK), (2.85, PLANK), (9.0, None)]   # strake bottoms (absolute z) and paint
KS_TH = 0.10                 # plank thickness
KS_PORT = (-0.2, 1.0)        # the entry port: no bulwark on the +Y side over this run of x, above the main deck
KS_QRAIL = 4.62              # the quarter deck's bulwark top
KS_MASTS = {'main': (-1.6, 16.0), 'fore': (6.6, 14.2)}     # x, truck height
KS_HATCH = (0.4, 2.4, 0.95)  # x0, x1, half-width
KS_PEN = (3.0, 5.8, 1.30)
KS_STAIR = (KS_BREAK, KS_BREAK + 1.80, 0.80)   # x top, x foot, half-width: 6 steps of 0.25
KS_WHEEL = -8.6
def ks_w(t):
    t = min(max(t, 0.0), 1.0)
    for (t0, w0), (t1, w1) in zip(KS_W, KS_W[1:]):
        if t0 <= t <= t1: return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return KS_W[-1][1]
def ks_st(x):
    x = min(max(x, KS_ST[0][0]), KS_ST[-1][0])
    for a, b in zip(KS_ST, KS_ST[1:]):
        if a[0] <= x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * f for p, q in zip(a, b))
def ks_half(x, z, inset=0.0):
    """The hull skin's half-width at x and height z (pulled in by inset)."""
    _, b, s, k = ks_st(x)
    return max(ks_w((z - k) / (s - k)) * b - inset, 0.0)

def ks_box(mat, lo, hi, gr=1): return hull(mat, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], gr)
def ks_rope(a, b, w=0.07, mat=None): return lk_stick(mat or TAR, a, b, w, 1)

def ship_hull():
    """The hull with its decks: carvel planking in horizontal strakes (tarred to a hand above the water, natural
    above, one blue strake under a wale), a capping rail, the flat main deck, the stern deck over a planked cabin
    front with two small windows and a stair up its middle, the wheel on the stern deck, a hatch with its cover, fife
    rails at the masts' feet, the stem, the transom with stern windows, the rudder, the bowsprit, and a stern lantern."""
    ps = []
    xs = sorted({st[0] for st in KS_ST} | {KS_BREAK, KS_PORT[0], KS_PORT[1]})
    for xa, xb in zip(xs, xs[1:]):
        A, B = ks_st(xa), ks_st(xb)
        for sy in (-1, 1):
            for (z0, mat), (z1, _) in zip(KS_BANDS, KS_BANDS[1:]):
                if not mat: continue
                if sy > 0 and KS_PORT[0] <= (xa + xb) / 2 <= KS_PORT[1]: z1 = min(z1, KS_MAIN)   # the entry port
                pts = []
                for st in (A, B):
                    x, b, s, k = st
                    lo, hi = min(max(z0, k), s), min(max(z1, k), s)
                    zz = [lo, hi] + [k + t * (s - k) for t, _ in KS_W if lo < k + t * (s - k) < hi]
                    for z in zz:
                        for ins in (0.0, KS_TH): pts.append((x, sy * ks_half(x, z, ins), z))
                ps.append(hull(mat, pts, 1))
            # the wale over the blue strake, and the capping rail along the sheer
            ps.append(hull(TIMBER, [(st[0], sy * (ks_half(st[0], z) + o), z) for st in (A, B) for o in (-0.02, 0.07) for z in (1.72, 1.86)], 1))
            if not (sy > 0 and KS_PORT[0] <= (xa + xb) / 2 <= KS_PORT[1]):
                ps.append(hull(TIMBER, [(st[0], sy * (ks_half(st[0], st[2]) + o), st[2] + dz) for st in (A, B) for o in (0.04, -KS_TH - 0.05) for dz in (0.0, 0.09)], 1))
        # the main deck and the stern deck: planking to the skin's inside face
        dz = KS_QTR if xb <= KS_BREAK else KS_MAIN
        ps.append(hull(PLANK, [(x, sy * ks_half(x, dz, KS_TH - 0.01), dz + d) for x in (xa, xb) for sy in (-1, 1) for d in (-0.10, 0.0)], 1))
        # the keel, dark, under it all
        ps.append(hull('ink', [(st[0], sy * 0.14, st[3] + d) for st in (A, B) for sy in (-1, 1) for d in (-0.20, 0.10)], 1))
    # the stern deck's bulwark, raised over the hull's sheer from the transom to the break, with its capping rail
    qx = [x for x in xs if x <= KS_BREAK]
    for xa, xb in zip(qx, qx[1:]):
        for sy in (-1, 1):
            ps.append(hull(PLANK, [(x, sy * (ks_st(x)[1] * ks_w(1.0) - ins), z) for x in (xa, xb) for ins in (0.0, KS_TH) for z in (ks_st(x)[2] - 0.05, KS_QRAIL)], 1))
            ps.append(hull(TIMBER, [(x, sy * (ks_st(x)[1] * ks_w(1.0) + o), z) for x in (xa, xb) for o in (0.04, -KS_TH - 0.05) for z in (KS_QRAIL, KS_QRAIL + 0.09)], 1))
    # the step in the bulwark at the break: a stout timber post each side from the main deck to the stern rail
    for sy in (-1, 1):
        hb = ks_half(KS_BREAK, KS_MAIN)
        ps.append(ks_box(TIMBER, (KS_BREAK - 0.08, sy * (hb - 0.22), KS_MAIN), (KS_BREAK + 0.10, sy * (hb + 0.03), KS_QRAIL + 0.16), 3))
    # the cabin front under the stern deck's edge: planked, two small windows, a beam along its top
    hq = ks_half(KS_BREAK, KS_MAIN, KS_TH)
    ps.append(ks_box(PLANK, (KS_BREAK - 0.12, -hq, KS_MAIN - 0.05), (KS_BREAK, hq, KS_QTR - 0.10), 3))
    ps.append(ks_box(TIMBER, (KS_BREAK - 0.10, -hq, KS_QTR - 0.22), (KS_BREAK + 0.06, hq, KS_QTR), 2))
    for sy in (-1, 1):
        ps.append(ks_box('ink', (KS_BREAK, sy * 1.55 - 0.28, 2.85), (KS_BREAK + 0.03, sy * 1.55 + 0.28, 3.35), 0))
        ps.append(ks_box(TIMBER, (KS_BREAK, sy * 1.55 - 0.36, 2.77), (KS_BREAK + 0.05, sy * 1.55 + 0.36, 2.85), 2))
    # the stern deck's front rail, a balustrade either side of the stair head
    sx0, sx1, sw = KS_STAIR
    for sy in (-1, 1):
        y0, y1 = sw + 0.05, ks_half(KS_BREAK, KS_QTR) - 0.15
        ps.append(ks_box(TIMBER, (KS_BREAK - 0.10, sy * y0, KS_QTR + 0.80), (KS_BREAK + 0.06, sy * y1, KS_QTR + 0.92), 2))
        ps.append(ks_box(TIMBER, (KS_BREAK - 0.08, sy * y0, KS_QTR), (KS_BREAK + 0.04, sy * y1, KS_QTR + 0.10), 2))
        n = 6
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            ps.append(lathe(TIMBER, [(KS_QTR + 0.10, 0.045), (KS_QTR + 0.30, 0.07), (KS_QTR + 0.55, 0.05), (KS_QTR + 0.80, 0.045)], 6, c=(KS_BREAK - 0.02, sy * y, 0), grain=3))
    # the stair: six steps up to the stern deck, between two stringers with a hand rope on posts
    for i in range(6):
        x = sx1 - (i + 1) * 0.30
        ps.append(ks_box(PLANK, (x, -sw, KS_MAIN), (sx1 - i * 0.30, sw, KS_MAIN + (i + 1) * 0.25), 2))
        ps.append(ks_box(TIMBER, (sx1 - i * 0.30 - 0.04, -sw, KS_MAIN + (i + 1) * 0.25 - 0.04), (sx1 - i * 0.30, sw, KS_MAIN + (i + 1) * 0.25 + 0.01), 2))
    for sy in (-1, 1):
        ps.append(hull(TIMBER, [(x, sy * yy, z) for yy in (sw, sw + 0.10) for x, z in ((sx1, KS_MAIN), (sx1, KS_MAIN + 0.30), (KS_BREAK, KS_QTR + 0.12), (KS_BREAK, KS_MAIN))], 2))
        ps.append(ks_box(TIMBER, (sx1 - 0.06, sy * (sw + 0.02) - 0.04, KS_MAIN), (sx1 + 0.06, sy * (sw + 0.02) + 0.08, KS_MAIN + 1.05), 3))
        ps.append(lk_stick(TIMBER, (sx1, sy * (sw + 0.05), KS_MAIN + 1.0), (KS_BREAK - 0.02, sy * (sw + 0.05), KS_QTR + 0.90), 0.07))
    # the wheel on the stern deck: a pedestal, the barrel, a spoked wheel 1.3 across facing aft, its handles out
    W = KS_WHEEL
    ps.append(ks_box(TIMBER, (W - 0.25, -0.30, KS_QTR), (W + 0.25, 0.30, KS_QTR + 0.12), 1))
    for sy in (-1, 1):
        ps.append(ks_box(TIMBER, (W - 0.10, sy * 0.24 - 0.06, KS_QTR), (W + 0.10, sy * 0.24 + 0.06, KS_QTR + 1.05), 3))
    ps.append(lathe(TIMBER, [(-0.30, 0.16), (0.30, 0.16)], 8, axis='y', c=(W, 0, KS_QTR + 0.95), grain=2))
    WC = (W - 0.34, 0, KS_QTR + 1.05)
    ps += ring(TIMBER, [(-0.05, 0.62), (0.05, 0.62)], 0.09, 12, axis='x', c=WC, grain=0)
    ps.append(lathe(TIMBER, [(-0.10, 0.11), (0.10, 0.11)], 8, axis='x', c=WC, grain=0))
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8; ca, sa = math.cos(a), math.sin(a)
        ps.append(lk_stick(TIMBER, (WC[0], 0.08 * ca, WC[2] + 0.08 * sa), (WC[0], 0.86 * ca, WC[2] + 0.86 * sa), 0.07))
    # the binnacle before the wheel
    ps.append(ks_box(TIMBER, (W + 0.75, -0.22, KS_QTR), (W + 1.15, 0.22, KS_QTR + 0.90), 3))
    ps.append(lathe(IRON, [(KS_QTR + 0.90, 0.20), (KS_QTR + 1.05, 0.18), (KS_QTR + 1.14, 0.08)], 8, c=(W + 0.95, 0, 0), grain=0))
    # the hatch: a coaming and a planked cover with battens
    hx0, hx1, hw = KS_HATCH
    ps.append(ks_box(TIMBER, (hx0, -hw, KS_MAIN), (hx1, hw, KS_MAIN + 0.30), 1))
    ps.append(ks_box(PLANK, (hx0 + 0.06, -hw + 0.06, KS_MAIN + 0.30), (hx1 - 0.06, hw - 0.06, KS_MAIN + 0.38), 2))
    for y in (-0.45, 0.0, 0.45):
        ps.append(ks_box(TIMBER, (hx0 + 0.02, y - 0.05, KS_MAIN + 0.36), (hx1 - 0.02, y + 0.05, KS_MAIN + 0.43), 1))
    # fife rails round the masts' feet: two posts a side and a rail with pins
    for mx, _ in KS_MASTS.values():
        for sy in (-1, 1):
            for dx in (-0.45, 0.45):
                ps.append(ks_box(TIMBER, (mx + dx - 0.06, sy * 0.55 - 0.06, KS_MAIN), (mx + dx + 0.06, sy * 0.55 + 0.06, KS_MAIN + 0.80), 3))
            ps.append(ks_box(TIMBER, (mx - 0.58, sy * 0.55 - 0.08, KS_MAIN + 0.72), (mx + 0.58, sy * 0.55 + 0.08, KS_MAIN + 0.82), 1))
            for dx in (-0.25, 0.0, 0.25):
                ps.append(ks_box(TIMBER, (mx + dx - 0.035, sy * 0.55 - 0.035, KS_MAIN + 0.82), (mx + dx + 0.035, sy * 0.55 + 0.035, KS_MAIN + 0.98), 3))
        ps.append(lathe(TIMBER, [(KS_MAIN, 0.34), (KS_MAIN + 0.16, 0.30)], 8, c=(mx, 0, 0), grain=0))   # the partners where it goes through the deck
    # pin rails inside the bulwarks abreast of the masts, and the chains (channels) outside them
    for mx, _ in KS_MASTS.values():
        for sy in (-1, 1):
            hb = ks_half(mx, KS_MAIN + 0.75, KS_TH)
            ps.append(ks_box(TIMBER, (mx - 1.6, sy * (hb - 0.14), KS_MAIN + 0.70), (mx + 0.4, sy * hb, KS_MAIN + 0.80), 1))
            s = ks_st(mx)[2]; ho = ks_half(mx, s - 0.25)
            ps.append(ks_box(TIMBER, (mx - 1.9, sy * ho, s - 0.32), (mx + 0.3, sy * (ho + 0.30), s - 0.20), 1))
    # the stem post standing proud at the bow, the cutwater and the bowsprit, with a knighthead each side
    sx, sb, ss, sk = KS_ST[-1]
    ps.append(hull(TIMBER, [(x, sy * 0.14, z) for sy in (-1, 1) for x, z in ((10.70, -0.20), (10.95, 0.20), (11.15, 2.0), (11.10, 4.55), (10.80, 4.55), (10.60, 1.0))], 3))
    ps.append(hull(TIMBER, [(x, sy * 0.10, z) for sy in (-1, 1) for x, z in ((9.80, -1.40), (10.70, -0.30), (11.40, 0.60), (11.30, 0.10), (10.20, -1.55))], 1))
    ps.append(lk_stick(TIMBER, (8.80, 0.0, 3.80), (14.20, 0.0, 5.05), 0.30))
    for sy in (-1, 1):
        ps.append(ks_box(TIMBER, (9.25, sy * 0.28 - 0.09, 3.6), (9.45, sy * 0.28 + 0.09, 4.55), 3))
    # the transom: flat across the stern, stern windows (lit, the cabin), a carved rail, a stern post and the rudder
    tx, tb, ts, tk = KS_ST[0]
    ps.append(hull(PLANK, [(x, sy * yy, z) for x in (tx - 0.14, tx) for sy in (-1, 1) for yy, z in ((tb * ks_w(1.0), ts), (tb * ks_w(1.0), KS_QRAIL + 0.10), (ks_half(tx, 1.0), 1.0), (0.20, tk + 0.4))], 3))
    for y in (-1.30, -0.45, 0.45, 1.30):
        ps.append(ks_box('ink', (tx - 0.18, y - 0.26, 2.60), (tx - 0.13, y + 0.26, 3.15), 0))
        ps.append(ks_box(TIMBER, (tx - 0.21, y - 0.34, 2.52), (tx - 0.13, y + 0.34, 2.60), 2))
        ps.append(ks_box(TIMBER, (tx - 0.21, y - 0.34, 3.15), (tx - 0.13, y + 0.34, 3.23), 2))
    ps.append(ks_box('blue', (tx - 0.20, -2.25, 3.40), (tx - 0.13, 2.25, 3.85), 3))
    ps.append(ks_box(TIMBER, (tx - 0.24, -2.40, 3.85), (tx - 0.10, 2.40, 3.97), 2))
    ps.append(hull('ink', [(x, sy * 0.14, z) for x in (tx - 0.30, tx - 0.12) for sy in (-1, 1) for z in (tk - 0.30, KS_QRAIL)], 3))
    ps.append(hull(TIMBER, [(x, y, z) for y in (-0.10, 0.10) for x, z in ((tx - 0.32, 3.70), (tx - 0.32, -2.10), (tx - 1.05, -1.95), (tx - 0.95, 0.20), (tx - 0.55, 3.70))], 2))   # the rudder
    # the stern lantern on its iron arm over the transom, lit
    ps.append(lk_stick(IRON, (tx + 0.10, 0.0, KS_QRAIL), (tx - 0.45, 0.0, KS_QRAIL + 1.05), 0.08))
    LX, LZ = tx - 0.50, KS_QRAIL + 0.70
    ps.append(ks_box(IRON, (LX - 0.20, -0.20, LZ - 0.36), (LX + 0.20, 0.20, LZ - 0.30), 0))
    ps.append(ks_box('glow', (LX - 0.15, -0.15, LZ - 0.30), (LX + 0.15, 0.15, LZ + 0.08), 0))
    ps.append(lathe(IRON, [(LZ + 0.08, 0.22), (LZ + 0.26, 0.04)], 4, c=(LX, 0, 0), rot=45, grain=0))
    # mooring cleats on the rail at bow and stern quarters, and the entry port's two stanchions
    for x in (-9.2, 7.6):
        for sy in (-1, 1):
            s = ks_st(x)[2] if x > KS_BREAK else KS_QRAIL
            ps.append(ks_box(TIMBER, (x - 0.22, sy * ks_half(x, ks_st(x)[2]) - 0.06, s + 0.09), (x + 0.22, sy * ks_half(x, ks_st(x)[2]) + 0.04, s + 0.20), 1))
    for x in KS_PORT:
        hb = ks_half(x, KS_MAIN)
        ps.append(ks_box(TIMBER, (x - 0.08, hb - 0.20, KS_MAIN), (x + 0.08, hb + 0.04, ks_st(x)[2] + 0.30), 3))
    return ps

def ship_rig():
    """Two masts with tops, a course and a topsail yard each with its sail furled on it (still air), shrouds with
    ratlines down to the chains, the stays forward to the bowsprit, a pennant-less truck on each."""
    ps = []
    for name, (mx, top) in KS_MASTS.items():
        tz = top * 0.64          # the top (platform) on the lower mast's head
        ps.append(lathe(TIMBER, [(KS_MAIN - 0.2, 0.25), (tz + 0.6, 0.20)], 8, c=(mx, 0, 0), grain=3))
        ps.append(lathe(TIMBER, [(tz - 0.2, 0.15), (top - 0.15, 0.10)], 8, c=(mx + 0.32, 0, 0), grain=3))   # topmast, doubling forward of the lower mast's head
        ps.append(ks_box(TIMBER, (mx - 0.10, -0.24, tz + 0.40), (mx + 0.55, 0.24, tz + 0.62), 1))             # the cap
        ps.append(lathe(TIMBER, [(top - 0.15, 0.13), (top, 0.13)], 8, c=(mx + 0.32, 0, 0), grain=0))        # truck
        ps.append(ks_box(PLANK, (mx - 0.60, -0.80, tz - 0.12), (mx + 0.55, 0.80, tz), 1))                  # the top
        ps.append(ks_box(TIMBER, (mx - 0.62, -0.82, tz), (mx + 0.57, 0.82, tz + 0.06), 1))
        # yards: the course on the lower mast, the topsail on the topmast; each a sail furled on it, gaskets round it
        for yz, half, xm in ((tz - 1.4, 4.0 if name == 'main' else 3.6, mx + 0.30), (tz + (top - tz) * 0.62, 2.8 if name == 'main' else 2.5, mx + 0.47)):
            ps.append(lathe(TIMBER, [(-half, 0.07), (-half * 0.5, 0.11), (half * 0.5, 0.11), (half, 0.07)], 8, axis='y', c=(xm, 0, yz), grain=2))
            furl = [(-half + 0.35, 0.10), (-half * 0.6, 0.20), (0.0, 0.25), (half * 0.6, 0.20), (half - 0.35, 0.10)]
            for (ya, ra), (yb, rb) in zip(furl, furl[1:]):
                ps.append(hull(SAIL, [(xm + r * math.cos(a) * 0.9, y, yz - 0.06 + r * math.sin(a) - r * 0.4) for y, r in ((ya, ra), (yb, rb)) for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]], 2))
            for y in [half * f for f in (-0.70, -0.35, 0.0, 0.35, 0.70)]:
                r = 0.25 * (1 - abs(y) / half) + 0.12
                ps.append(hull(TAR, [(xm + rr * math.cos(a) * 0.9, y + d, yz - 0.06 + rr * math.sin(a) - rr * 0.4) for d in (-0.035, 0.035) for rr in (r * 0.92,) for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]], 0))
            ps.append(ks_rope((xm, 0.0, top - 0.3 if yz > tz else tz + 0.5), (xm, -half + 0.2, yz + 0.05), 0.065))   # lifts
            ps.append(ks_rope((xm, 0.0, top - 0.3 if yz > tz else tz + 0.5), (xm, half - 0.2, yz + 0.05), 0.065))
        # shrouds from below the top to the chains, three a side, ratlines across them
        s = ks_st(mx)[2]; ho = ks_half(mx, s - 0.25) + 0.25
        for sy in (-1, 1):
            feet = [(mx - 1.70 + 0.70 * i, sy * ho, s - 0.25) for i in range(3)]
            heads = [(mx - 0.25 + 0.12 * i, sy * 0.30, tz - 0.15) for i in range(3)]
            for f, h in zip(feet, heads): ps.append(ks_rope(f, h, 0.075))
            for k in range(1, int((tz - 0.5 - s) / 0.55)):
                f = k * 0.55 / (tz - 0.15 - (s - 0.25))
                a = tuple(p + (q - p) * f for p, q in zip(feet[0], heads[0])); b = tuple(p + (q - p) * f for p, q in zip(feet[2], heads[2]))
                ps.append(ks_rope(a, b, 0.065, TIMBER))
            # topmast shrouds from the top's rim to the topmast head
            for dx in (-0.45, 0.25):
                ps.append(ks_rope((mx + dx, sy * 0.78, tz + 0.06), (mx + 0.32, sy * 0.10, top - 0.8), 0.065))
    # stays: the fore stay and fore topmast stay down to the bowsprit, the main stays forward to the foremast
    (fx, ft), (mx, mt) = KS_MASTS['fore'], KS_MASTS['main']
    ps.append(ks_rope((fx + 0.1, 0.0, ft * 0.64 - 0.1), (11.0, 0.0, 4.35), 0.08))
    ps.append(ks_rope((fx + 0.4, 0.0, ft - 0.6), (14.0, 0.0, 5.0), 0.07))
    ps.append(ks_rope((mx + 0.1, 0.0, mt * 0.64 - 0.1), (fx - 0.2, 0.0, KS_MAIN + 1.2), 0.08))
    ps.append(ks_rope((mx + 0.4, 0.0, mt - 0.6), (fx + 0.2, 0.0, ft * 0.64 + 0.5), 0.07))
    # a slack line (the main brace) from the course yard's arm aft to the stern rail, both sides
    for sy in (-1, 1):
        ps.append(ks_rope((mx + 0.3, sy * 3.9, mt * 0.64 - 1.4), (-9.6, sy * 2.7, KS_QRAIL + 0.1), 0.065))
    return ps

# the deck cargo: two oxen in a pen, netted cargo, luggage heaps, barrels and rope
OX_BROWN, OX_BLACK, HOOF, CANVAS, STAVE_ = 'dirt.302', 'ink.301', 'ink.301', 'bone.301', PLANK
MATS.update({'dirt.302': 'props/fur_brown', 'ink.301': 'props/fur_black', 'bone.301': 'props/canvas_cream'})   # the props family's drawings, reused under its numbers
def ks_ox(x, y, z, rot, m, head_down=False):
    """A draught ox 2.5 long, head toward +X: a long deep body, a hump of withers, a dewlap, short legs, wide
    horns curving forward. Placed at (x, y, z), turned rot degrees."""
    ps = [lathe(m, [(-1.00, 0.24), (-0.88, 0.42), (-0.30, 0.50), (0.35, 0.52), (0.70, 0.40)], 10, axis='x', c=(0, 0, 1.12), sy=0.88, grain=1),
          hull(m, [(0.15, -0.22, 1.50), (0.15, 0.22, 1.50), (0.55, -0.16, 1.58), (0.55, 0.16, 1.58), (0.30, 0, 1.66), (0.70, 0, 1.40)]),   # the withers' hump
          hull(m, [(-0.92, -0.24, 1.42), (-0.92, 0.24, 1.42), (-0.70, -0.14, 1.58), (-0.70, 0.14, 1.58), (-0.45, 0, 1.44)])]                  # the hips
    for lx in (-0.68, 0.45):
        for ly in (-0.24, 0.24):
            ps += [hull(m, [(lx + dx, ly + dy, 0.90) for dx in (-0.13, 0.13) for dy in (-0.10, 0.10)] + [(lx + dx, ly + dy, 0.12) for dx in (-0.07, 0.07) for dy in (-0.065, 0.065)]),
                   hull(HOOF, [(lx + dx, ly + dy, zz) for dx in (-0.08, 0.08) for dy in (-0.07, 0.07) for zz in (0.0, 0.12)])]
    hz = -0.55 if head_down else 0.0
    ps += [hull(m, [(0.60, -0.26, 0.90), (0.60, 0.26, 0.90), (0.60, -0.28, 1.45), (0.60, 0.28, 1.45), (1.00, -0.17, 1.05 + hz), (1.00, 0.17, 1.05 + hz),
                    (1.02, -0.17, 1.32 + hz), (1.02, 0.17, 1.32 + hz), (0.72, 0.0, 0.70)]),                                                        # neck, dewlap
           hull(m, [(0.96, -0.20, 1.40 + hz), (0.96, 0.20, 1.40 + hz), (0.96, -0.19, 1.10 + hz), (0.96, 0.19, 1.10 + hz), (1.36, -0.13, 1.00 + hz),
                    (1.36, 0.13, 1.00 + hz), (1.32, -0.13, 0.86 + hz), (1.32, 0.13, 0.86 + hz)]),                                                 # head, broad brow
           hull(HOOF, [(1.31, -0.13, 0.85 + hz), (1.31, 0.13, 0.85 + hz), (1.39, -0.12, 0.92 + hz), (1.39, 0.12, 0.92 + hz), (1.38, -0.10, 1.02 + hz), (1.38, 0.10, 1.02 + hz)])]   # muzzle
    for sy in (-1, 1):
        ps += [hull('bone', [(0.95, sy * 0.14, 1.36 + hz), (1.05, sy * 0.14, 1.36 + hz), (0.95, sy * 0.14, 1.45 + hz), (1.05, sy * 0.14, 1.45 + hz),
                             (1.02, sy * 0.40, 1.48 + hz), (1.08, sy * 0.40, 1.50 + hz)]),
               hull('bone', [(1.02, sy * 0.38, 1.46 + hz), (1.09, sy * 0.38, 1.52 + hz), (1.22, sy * 0.46, 1.64 + hz), (1.18, sy * 0.44, 1.66 + hz)]),   # horn, curving up and forward
               hull(m, [(0.96, sy * 0.18, 1.22 + hz), (1.04, sy * 0.18, 1.22 + hz), (0.96, sy * 0.18, 1.30 + hz), (1.04, sy * 0.18, 1.30 + hz), (0.98, sy * 0.36, 1.20 + hz), (1.01, sy * 0.36, 1.26 + hz)])]
    ps += [hull(m, [(-0.98, -0.04, 1.40), (-0.98, 0.04, 1.40), (-0.95, -0.04, 1.46), (-0.95, 0.04, 1.46), (-1.06, -0.04, 0.62), (-1.06, 0.04, 0.62)]),
           hull(HOOF, [(-1.09, -0.06, 0.64), (-1.02, -0.06, 0.64), (-1.09, 0.06, 0.64), (-1.02, 0.06, 0.64), (-1.06, 0.0, 0.42)])]
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [('hull', p[1], [(x + px * ca - py * sa, y + px * sa + py * ca, z + pz) for px, py, pz in p[2]], p[3]) for p in ps]

def ks_barrel(x, y, z, k=1.0):
    pr = [(0.0, 0.27 * k), (0.42 * k, 0.33 * k), (0.84 * k, 0.27 * k)]
    ps = [lathe(STAVE_, pr, 10, c=(x, y, z), grain=3)]
    for h in (0.16, 0.66):
        r = 0.33 * k - abs(h - 0.42) * 0.14 * k / 0.42 + 0.02
        ps.append(lathe(IRON, [(h * k, r), (h * k + 0.08, r)], 10, c=(x, y, z), grain=0))
    ps.append(lathe(TIMBER, [(0.84 * k, 0.24 * k), (0.86 * k, 0.24 * k)], 10, c=(x, y, z), grain=2))
    return ps
def ks_crate(x0, y0, z0, x1, y1, z1):
    ps = [ks_box(STAVE_, (x0 + 0.02, y0 + 0.02, z0), (x1 - 0.02, y1 - 0.02, z1 - 0.02), 3)]
    for xx in (x0, x1 - 0.09):
        for yy in (y0, y1 - 0.09):
            ps.append(ks_box(TIMBER, (xx, yy, z0), (xx + 0.09, yy + 0.09, z1), 3))
    for zz in (z0, z1 - 0.08):
        ps += [ks_box(TIMBER, (x0, y0, zz), (x1, y0 + 0.05, zz + 0.08), 1), ks_box(TIMBER, (x0, y1 - 0.05, zz), (x1, y1, zz + 0.08), 1),
               ks_box(TIMBER, (x0, y0, zz), (x0 + 0.05, y1, zz + 0.08), 2), ks_box(TIMBER, (x1 - 0.05, y0, zz), (x1, y1, zz + 0.08), 2)]
    return ps
def ks_sack(x, y, z, rot=0.0, lying=True):
    if lying:
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        prof = [(-0.34, 0.12), (-0.28, 0.22), (0.10, 0.24), (0.26, 0.18), (0.32, 0.08)]
        pts = [(h, r * math.cos(a), 0.16 + r * 0.62 * math.sin(a)) for h, r in prof for a in [2 * math.pi * (j + 0.5) / 8 for j in range(8)]]
        return [hull(BURLAP_, [(x + px * ca - py * sa, y + px * sa + py * ca, z + max(pz, 0.0)) for px, py, pz in pts], 1)]
    return [lathe(BURLAP_, [(0.0, 0.18), (0.06, 0.24), (0.24, 0.25), (0.40, 0.18), (0.48, 0.08)], 8, c=(x, y, z), sy=0.85),
            lathe(TIMBER, [(0.46, 0.07), (0.51, 0.07)], 6, c=(x, y, z), grain=0)]
def ks_net(x0, y0, x1, y1, z0, z1, step=0.32):
    """A cargo net over a box-shaped load: a grid of rope over its top and down its four sides, lashed to deck rings."""
    ps, o = [], 0.03
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step))
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        ps += [ks_rope((x, y0 - o, z0 + 0.05), (x, y0 - o, z1 + o), 0.065), ks_rope((x, y0 - o, z1 + o), (x, y1 + o, z1 + o), 0.065), ks_rope((x, y1 + o, z1 + o), (x, y1 + o, z0 + 0.05), 0.065)]
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        ps += [ks_rope((x0 - o, y, z0 + 0.05), (x0 - o, y, z1 + o), 0.065), ks_rope((x0 - o, y, z1 + o), (x1 + o, y, z1 + o), 0.065), ks_rope((x1 + o, y, z1 + o), (x1 + o, y, z0 + 0.05), 0.065)]
    for k in range(1, 3):
        zz = z0 + (z1 - z0) * k / 3
        ps += [ks_rope((x0 - o, y0 - o, zz), (x1 + o, y0 - o, zz), 0.065), ks_rope((x0 - o, y1 + o, zz), (x1 + o, y1 + o, zz), 0.065),
               ks_rope((x0 - o, y0 - o, zz), (x0 - o, y1 + o, zz), 0.065), ks_rope((x1 + o, y0 - o, zz), (x1 + o, y1 + o, zz), 0.065)]
    return ps
def ks_coil(x, y, z, r=0.34):
    ps = []
    for i, (dz, rr) in enumerate(((0.0, r), (0.07, r * 0.93), (0.14, r * 0.82))):
        ps += ring(BURLAP_, [(z + dz, rr), (z + dz + 0.07, rr)], 0.10, 12, c=(x, y, 0), grain=0)
    return ps
def ks_trunk(x, y, z, l, w, h, mat, rot=0.0):
    """A traveller's trunk: a box with a domed lid, two dark straps and iron corners."""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = lambda pts: [(x + px * ca - py * sa, y + px * sa + py * ca, z + pz) for px, py, pz in pts]
    ps = [hull(mat, R([(sx * l / 2, sy * w / 2, zz) for sx in (-1, 1) for sy in (-1, 1) for zz in (0.0, h * 0.72)]), 1),
          hull(mat, R([(sx * l / 2, sy * w / 2 * f, h * 0.72 + h * 0.28 * g_) for sx in (-1, 1) for sy in (-1, 1) for f, g_ in ((1.0, 0.0), (0.7, 0.75), (0.3, 1.0))]), 1)]
    for px in (-l * 0.28, l * 0.28):
        ps.append(hull(TAR, R([(px + d, sy * (w / 2 + 0.02) * f, zz) for d in (-0.05, 0.05) for sy in (-1, 1) for f, zz in ((1.0, 0.0), (1.0, h * 0.72), (0.7, h * 0.93), (0.3, h + 0.02))]), 0))
    return ps
def ks_bundle(x, y, z, r, mat):
    return [lathe(mat, [(0.0, r * 0.75), (r * 0.35, r), (r * 0.85, r * 0.8), (r * 1.15, r * 0.35)], 8, c=(x, y, z), sx=1.25, grain=0),
            lathe(TAR, [(r * 0.40, r * 1.02), (r * 0.48, r * 1.02)], 8, c=(x, y, z), sx=1.25, grain=0)]

BURLAP_ = 'dirt.301'
def ship_deck_cargo():
    """The deck cargo: a hurdle pen forward of the hatch with two oxen (a black and a brown), cargo stacks
    under nets either side of the mainmast, the passengers' luggage heaped by the stair (trunks, bundles, a chest),
    barrels lashed at the foremast, coils of rope, a few sacks."""
    ps, M = [], KS_MAIN
    # the pen: posts and three rails
    px0, px1, pw = KS_PEN
    for x in (px0, (px0 + px1) / 2, px1):
        for y in (-pw, 0.0, pw) if x != (px0 + px1) / 2 else (-pw, pw):
            ps.append(ks_box(TIMBER, (x - 0.07, y - 0.07, M), (x + 0.07, y + 0.07, M + 1.25), 3))
    for zz in (0.40, 0.80, 1.15):
        for y in (-pw, pw):
            ps.append(ks_box(TIMBER, (px0, y - 0.04, M + zz), (px1, y + 0.04, M + zz + 0.10), 1))
        for x in (px0, px1):
            ps.append(ks_box(TIMBER, (x - 0.04, -pw, M + zz), (x + 0.04, pw, M + zz + 0.10), 2))
    ps += ks_ox(4.25, 0.66, M, 4, OX_BLACK)
    ps += ks_ox(4.40, -0.64, M, -6, OX_BROWN, head_down=True)
    # cargo under nets: starboard of the mainmast (crates two high), port of the hatch (crates and bales)
    for (x0, y0, x1, y1, h) in ((-3.0, -2.75, -0.6, -1.45, 1.15), (0.5, -2.75, 2.4, -1.55, 0.95)):
        n = 3 if x1 - x0 > 2 else 2
        for i in range(n):
            xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            ps += ks_crate(xa, y0, M, xb, (y0 + y1) / 2, M + h)
            ps += ks_crate(xa, (y0 + y1) / 2, M, xb, y1, M + h)
        ps += ks_net(x0, y0, x1, y1, M, M + h)
    ps += ks_crate(-1.35, 1.55, M, -0.55, 2.35, M + 0.75)   # (port, beside the entry port: the first crate to go ashore)
    # the luggage by the stair foot, port side: trunks, a chest, bundles in cloth, a carpet bag
    L = [(-3.95, 2.05, 0.0, 0.90, 0.55, 0.55, PLANK, 8), (-2.95, 2.15, 0.0, 0.80, 0.50, 0.50, 'red', -12), (-3.85, 2.10, 0.55, 0.70, 0.45, 0.40, 'blue', 15),
         (-3.40, 1.45, 0.0, 0.70, 0.45, 0.42, TIMBER, 80)]
    for x, y, z, l, w, h, m, r in L: ps += ks_trunk(x, y, M + z, l, w, h, m, r)
    ps += ks_bundle(-2.30, 1.60, M, 0.30, CANVAS) + ks_bundle(-2.55, 2.40, M, 0.26, BURLAP_) + ks_bundle(-2.95, 2.15, M + 0.50, 0.22, CANVAS)
    ps += ks_sack(-4.55, -1.95, M, 80) + ks_sack(-4.55, -1.95, M + 0.27, 95) + ks_sack(-4.1, -2.35, M, 10, lying=False)
    # barrels lashed at the foremast, port and starboard, and two on the stern deck
    for x, y in ((7.55, 1.55), (7.60, 0.95), (8.25, 1.25), (7.65, -1.40), (8.30, -1.05)):
        ps += ks_barrel(x, y, M)
    for x, y in ((-10.2, 1.55), (-10.2, -1.55)):
        ps += ks_barrel(x, y, KS_QTR, 0.8)
    # coils of rope at the masts' feet and on the stern deck, sacks by the hatch
    for x, y, z in ((-1.0, 1.05, M), (-2.4, -1.05, M), (6.0, 1.75, M), (6.0, -1.85, M), (-7.2, 2.2, KS_QTR), (2.1, 1.6, M)):
        ps += ks_coil(x, y, z)
    ps += ks_sack(2.1, 1.6, M + 0.21, 40) + ks_sack(1.35, 1.65, M, 5, lying=False)
    return ps

def ship_deck_meta():
    """Walk data for the Kestrel's decks, in the glTF frame (x, z on the deck; y up)."""
    def outline(x0, x1, z):
        xs = [x0] + [st[0] for st in KS_ST if x0 < st[0] < x1] + [x1]
        side = lambda sy: [g(x, sy * round(ks_half(x, z, KS_TH + 0.15), 2), z) for x in xs]
        return [[p[0], p[2]] for p in side(1)] + [[p[0], p[2]] for p in reversed(side(-1))]
    rect = lambda x0, y0, x1, y1: [round(x0, 2), round(-y1, 2), round(x1, 2), round(-y0, 2)]   # Blender x, y box -> glTF [x0, z0, x1, z1]
    sx0, sx1, sw = KS_STAIR
    blocked_hull = [rect(KS_HATCH[0], -KS_HATCH[2], KS_HATCH[1], KS_HATCH[2])] + [rect(mx - 0.6, -0.65, mx + 0.6, 0.65) for mx, _ in KS_MASTS.values()] + \
                   [rect(KS_WHEEL - 0.45, -0.9, KS_WHEEL + 1.2, 0.9), rect(sx0, -sw - 0.12, sx1 + 0.06, -sw), rect(sx0, sw, sx1 + 0.06, sw + 0.12)]
    deck = {
        'walkable': True, 'water_surface': KS_WL,
        'walk': KS_MAIN,
        'decks': [{'name': 'main', 'y': KS_MAIN, 'outline': outline(KS_BREAK, 9.6, KS_MAIN)},
                  {'name': 'stern', 'y': KS_QTR, 'outline': outline(KS_ST[0][0] + 0.2, KS_BREAK - 0.1, KS_QTR)}],
        'stairs': [{'from': 'main', 'to': 'stern', 'box': rect(sx0, -sw, sx1, sw), 'up': [-1, 0], 'steps': 6, 'rise': 0.25, 'tread': 0.30}],
        'blocked': blocked_hull,
        'decor': [{'name': 'gangway', 'at': g((KS_PORT[0] + KS_PORT[1]) / 2, round(ks_half(0.4, KS_MAIN), 2), KS_MAIN), 'facing': [0, 0, -1]},
                  {'name': 'helm', 'at': g(KS_WHEEL - 0.85, 0, KS_QTR), 'facing': [1, 0, 0]},
                  {'name': 'mooring', 'at': g(7.6, 0, ks_st(7.6)[2] + 0.2), 'facing': [1, 0, 0]}, {'name': 'mooring', 'at': g(-9.2, 0, KS_QRAIL + 0.2), 'facing': [-1, 0, 0]}],
        'lights': [{'at': g(KS_ST[0][0] - 0.50, 0, KS_QRAIL + 0.59), 'color': '#ffc070', 'intensity': 10, 'distance': 8}],
    }
    cargo_blocked = [rect(KS_PEN[0], -KS_PEN[2], KS_PEN[1], KS_PEN[2]), rect(-3.0, -2.8, -0.6, -1.45), rect(0.5, -2.8, 2.4, -1.55), rect(-4.4, 1.0, -2.0, 2.7),
                     rect(-1.35, 1.55, -0.55, 2.35), rect(-4.9, -2.6, -3.8, -1.6), rect(7.2, 0.6, 8.6, 1.9), rect(7.3, -1.75, 8.65, -0.7), rect(1.1, 1.25, 2.45, 1.95)]
    return deck, cargo_blocked

# ---------------------------------------------------------------- the quay's derrick crane (request crane_derrick_a)
# A four-legged timber tower, battered in from 2.3 square at the foot to 1.1 at its head (5.2), on a granite plinth, X-braced
# and girted, rope-bound at the joints; a post rising through the head carries a jib slanting up and out 4.3 past the
# tower's face (+Y here, -Z in glTF: over the water) and a short tail beam with a box of stones behind. A rope runs from the
# winch at the back, over the head, out along the jib to a block over a cargo net of sacks. b: the jib swung along the quay (+X).
CR_H, CR_FOOT, CR_HEAD, CR_PL = 5.2, 1.15, 0.55, 0.50
CR_TIP = (0.0, 4.55, 6.85)
def cr_leg(t, sx, sy):
    """A point up a leg at height fraction t (0 the plinth top, 1 the head)."""
    r = CR_FOOT + (CR_HEAD - CR_FOOT) * t
    return (sx * r, sy * r, CR_PL + t * (CR_H - CR_PL))
def cr_bind(p, r=0.17):
    return lathe('dirt.301', [(p[2] - 0.07, r), (p[2] + 0.07, r)], 8, c=(p[0], p[1], 0), grain=0)
def crane_jib(turn=0.0):
    """The post, jib, tail, counterweight, rope, block, hook and the hung net: everything that slews, turned `turn` degrees."""
    ps = []
    ps.append(lk_stick(TIMBER, (0, 0, CR_H - 0.6), (0, 0, 7.05), 0.30))                                  # the post through the head
    ps.append(lathe(TIMBER, [(7.05, 0.20), (7.15, 0.12)], 8, grain=0))
    ps.append(lk_stick(TIMBER, (0, -0.35, CR_H + 0.25), CR_TIP, 0.26))                                   # the jib
    ps.append(lk_stick(TIMBER, (0, 0.15, CR_H - 0.35), (0, 2.45, 6.03), 0.18))                           # its strut
    ps.append(lk_stick(TAR, (0, 0, 7.0), (CR_TIP[0], CR_TIP[1] - 0.1, CR_TIP[2] + 0.05), 0.07))           # the tie from the post head
    ps.append(lk_stick(TIMBER, (0, 0.30, CR_H + 0.55), (0, -1.75, CR_H + 0.55), 0.22))                   # the tail beam
    ps.append(lk_stick(TAR, (0, 0, 6.95), (0, -1.65, CR_H + 0.62), 0.07))
    ps.append(hull(TIMBER, [(x, y, z) for x in (-0.38, 0.38) for y in (-1.95, -1.25) for z in (CR_H - 0.35, CR_H + 0.44)], 1))   # the counterweight box
    ps += bumps(STONE, [(-0.18, -1.75, CR_H + 0.44), (0.15, -1.45, CR_H + 0.44), (0.05, -1.80, CR_H + 0.46), (-0.15, -1.40, CR_H + 0.45)], 0.12)
    for z in (CR_H - 0.25, CR_H + 0.30):
        ps.append(hull(IRON, [(x, y, zz) for x in (-0.40, 0.40) for y in (-1.97, -1.23) for zz in (z, z + 0.06)]))
    # the sheave at the tip, the fall, the block and hook, the net of sacks hanging from it
    tx, ty, tz = CR_TIP
    ps.append(lathe(IRON, [(-0.08, 0.20), (0.08, 0.20)], 8, axis='x', c=(tx, ty + 0.05, tz - 0.10), grain=0))
    BZ = 4.05
    ps.append(lk_stick(TAR, (tx, ty + 0.12, tz - 0.25), (tx, ty + 0.12, BZ + 0.25), 0.07))
    ps.append(hull(TIMBER, [(tx + dx, ty + 0.12 + dy, z) for dx in (-0.12, 0.12) for dy in (-0.15, 0.15) for z in (BZ, BZ + 0.32)], 1))
    ps.append(hull(IRON, [(tx + dx, ty + 0.12 + dy, z) for dx in (-0.04, 0.04) for dy in (-0.05, 0.05) for z in (BZ - 0.30, BZ)]))
    NZ, NR = BZ - 0.32, 0.62     # the net's gather under the hook; its belly
    ps.append(lathe('dirt.301', [(NZ - 1.25, 0.30), (NZ - 1.05, NR), (NZ - 0.65, NR * 0.95), (NZ - 0.30, 0.38), (NZ - 0.05, 0.08)], 10, c=(tx, ty + 0.12, 0), grain=0))
    for i in range(6):   # the net's ropes from the gather down round the bundle
        a = 2 * math.pi * i / 6; ca, sa = math.cos(a), math.sin(a)
        pts = [(NZ - 0.05, 0.10), (NZ - 0.30, 0.41), (NZ - 0.65, NR * 0.98 + 0.03), (NZ - 1.05, NR + 0.03), (NZ - 1.27, 0.30)]
        for (za, ra), (zb, rb) in zip(pts, pts[1:]):
            ps.append(lk_stick(TAR, (tx + ra * ca, ty + 0.12 + ra * sa, za), (tx + rb * ca, ty + 0.12 + rb * sa, zb), 0.065))
    for z, r in ((NZ - 0.65, NR * 0.98 + 0.03), (NZ - 1.05, NR + 0.03)):
        ps += ring(TAR, [(z - 0.03, r), (z + 0.03, r)], 0.05, 12, c=(tx, ty + 0.12, 0), grain=0)
    ps += bumps('dirt.301', [(tx + 0.25, ty + 0.10, NZ - 0.45), (tx - 0.22, ty + 0.30, NZ - 0.40), (tx + 0.05, ty - 0.20, NZ - 0.35)], 0.14)
    if turn:
        ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        ps = [('hull', p[1], [(x * ca - y * sa, x * sa + y * ca, z) for x, y, z in p[2]], p[3]) for p in ps]
    return ps
def crane_derrick(turn=0.0):
    ps = []
    # the granite plinth: two courses of big blocks
    ps.append(hull(ASHLAR, [(x, y, z) for x in (-1.40, 1.40) for y in (-1.40, 1.40) for z in (0.0, 0.26)], 1))
    ps.append(hull(ASHLAR, [(x, y, z) for x in (-1.30, 1.30) for y in (-1.30, 1.30) for z in (0.26, CR_PL)], 1))
    # the legs, the girts and braces on each face, rope bound at the joints
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append(lk_stick(TIMBER, cr_leg(-0.02, sx, sy), cr_leg(1.04, sx, sy), 0.24))
            ps.append(hull(ASHLAR, [(sx * CR_FOOT + dx, sy * CR_FOOT + dy, z) for dx in (-0.22, 0.22) for dy in (-0.22, 0.22) for z in (CR_PL, CR_PL + 0.12)], 1))
    girts = (0.0, 0.36, 0.70, 1.0)
    for i, t in enumerate(girts):
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            if t > 0: ps.append(lk_stick(TIMBER, cr_leg(t, *a), cr_leg(t, *b), 0.17))
            if i < 3:   # an X brace in each panel below the head
                t1 = girts[i + 1]
                ps.append(lk_stick(TIMBER, cr_leg(t + 0.02, *a), cr_leg(t1 - 0.02, *b), 0.12))
                ps.append(lk_stick(TIMBER, cr_leg(t + 0.02, *b), cr_leg(t1 - 0.02, *a), 0.12))
        if t > 0:
            for sx in (-1, 1):
                for sy in (-1, 1): ps.append(cr_bind(cr_leg(t, sx, sy), 0.17))
    # the head: a planked deck over the top girts
    h = CR_HEAD + 0.12
    ps.append(hull(PLANK, [(x, y, z) for x in (-h, h) for y in (-h, h) for z in (CR_H + 0.02, CR_H + 0.12)], 2))
    # the winch on the back face (-Y): two cheeks, a drum, a crank each end; the rope up to the head
    WZ, WY = 1.45, -cr_leg(0.2, 1, 1)[1] - 0.25
    for sx in (-1, 1):
        ps.append(lk_stick(TIMBER, (sx * 0.65, WY + 0.10, CR_PL), (sx * 0.65, WY + 0.05, WZ + 0.25), 0.14))
        ps.append(lk_stick(IRON, (sx * 0.80, WY, WZ), (sx * 0.80, WY - 0.35, WZ - 0.05), 0.07))
        ps.append(lk_stick(TIMBER, (sx * 0.80, WY - 0.35, WZ - 0.05), (sx * 0.98, WY - 0.35, WZ - 0.05), 0.07))
    ps.append(lathe(TIMBER, [(-0.60, 0.16), (-0.55, 0.20), (0.55, 0.20), (0.60, 0.16)], 8, axis='x', c=(0, WY, WZ), grain=1))
    ps.append(lathe(TAR, [(-0.45, 0.23), (0.45, 0.23)], 8, axis='x', c=(0, WY, WZ), grain=0))
    ps.append(lk_stick(TAR, (0, WY + 0.10, WZ + 0.20), (0, -0.25, CR_H + 0.30), 0.07))
    return ps + crane_jib(turn)

# ---------------------------------------------------------------- the first batch's ship, half stripped for timber (request ship_hull_stripped_a)
# ship_cargo_a's hull (its stations, SC_ST) aground in the shallows at the bay's edge: lifted so the keel sits on the
# bed (-0.60) and listing a little toward -Y, so the stripped side (+Y, the front: -Z in glTF) lifts toward the eye.
# Its planking is gone along that side above the turn of the bilge, the ribs showing; the masts are cut to stumps, the
# deck is torn up to its beams but at the ends; a pile of salvaged planks lies on the shore beside it (+Y).
HS_LIST, HS_LIFT = 5.0, 0.65
HS_GONE = {3: (-4.4, 3.9), 4: (-5.6, 5.0), 5: (-6.6, 5.6), 6: (-7.7, 6.2), 7: (-7.9, 6.4)}   # strake: x span stripped on +Y
HS_RIBS = [x / 100 for x in range(-760, 640, 56)]
def ship_hull_stripped():
    """The first batch's ship, half broken up for its timber: one side stripped to the ribs, masts down to stumps,
    the deck torn up to its beams, aground in the shallows with a pile of salvaged planks on the shore beside it."""
    ps = []
    H = lambda mat, pts, gr=1: ps.append(hull(mat, pts, gr))
    def pt(st, t, inset=0.0):
        x, b, s, k = st
        return (x, sc_w(t) * b - inset, k + t * (s - k))
    # ---- planking: the -Y side whole, the +Y side gone above the bilge over the HS_GONE spans
    for A, B in zip(SC_ST, SC_ST[1:]):
        for sy in (-1, 1):
            for k, (ta, tb) in enumerate(zip(SC_STRAKES, SC_STRAKES[1:])):
                g = HS_GONE.get(k) if sy > 0 else None
                cuts = sorted({A[0], B[0]} | ({x for x in g if A[0] < x < B[0]} if g else set()))
                for xa, xb in zip(cuts, cuts[1:]):
                    if g and g[0] <= (xa + xb) / 2 <= g[1]: continue
                    pts = [(x, sy * y, z) for xx in (xa, xb) for t in (ta, tb) for ins in (0.0, SC_TH) for x, y, z in [pt(sc_st(xx), t, ins)]]
                    zmid = sum(p[2] for p in pts) / len(pts)
                    H(TAR if zmid < SC_WATER - 0.05 else PLANK, pts)
            if sy < 0:
                for ta, tb in SC_WALES:
                    H('ink', [(x, sy * (y + o), z) for st in (A, B) for t in (ta, tb) for o in (-0.02, 0.12) for x, y, z in [pt(st, t)]])
                H(TIMBER, [(st[0], sy * yy, st[2] + dz) for st in (A, B) for yy in (sc_w(1.0) * st[1] + 0.05, max(sc_w(1.0) * st[1] - SC_TH - 0.06, 0.0)) for dz in (0.0, 0.10)])
            elif A[0] >= 6.0 or B[0] <= -7.8:   # the cap rail stays only at the ends of the stripped side
                H(TIMBER, [(st[0], sy * yy, st[2] + dz) for st in (A, B) for yy in (sc_w(1.0) * st[1] + 0.05, max(sc_w(1.0) * st[1] - SC_TH - 0.06, 0.0)) for dz in (0.0, 0.10)])
        H('ink', [(st[0], sy * 0.13, st[3] + dz) for st in (A, B) for sy in (-1, 1) for dz in (-0.12, 0.30)])   # keel
        # the flooded hold: dark water inside, a hand over the keel
        if -9.6 <= A[0] and B[0] <= 9.6:
            H('ink', [(st[0], sy * (sc_half(st[0], st[3] + 0.75) - 0.12), st[3] + 0.70 + dz) for st in (A, B) for sy in (-1, 1) for dz in (0.0, 0.05)], 0)
    # ---- ribs on the stripped side: frames from the bilge to the sheer, a few broken short; a clamp along inside them
    for i, x in enumerate(HS_RIBS):
        st = sc_st(x); top = 0.78 if i % 5 == 3 else (0.92 if i % 7 == 2 else 1.0)
        ts = [t for t in (0.26, 0.40, 0.55, 0.70, 0.85, 1.0) if t <= top + 1e-6]
        seg = [pt(st, t, SC_TH * 0.5) for t in ts]
        for (_, ya, za), (_, yb, zb) in zip(seg, seg[1:]):
            ps.append(lk_stick(TIMBER, (x, ya, za), (x, yb, zb), 0.16, 3))
        if top < 1.0:   # a splintered head
            _, y, z = seg[-1]; ps.append(hull(TIMBER, [(x - 0.06, y, z), (x + 0.07, y - 0.03, z), (x, y - 0.06, z + 0.22), (x + 0.02, y, z + 0.12)], 3))
    for t, x0, x1 in ((0.62, -7.6, 6.1), (0.86, -7.6, 6.1)):   # clamp and shelf, inside the frames
        sts = [sc_st(x) for x in (x0, -4.5, -0.5, 3.2, x1)]
        for a, b in zip(sts, sts[1:]):
            H(TIMBER, [(st[0], y - SC_TH - o, z + dz) for st in (a, b) for x_, y, z in [pt(st, t, 0.0)] for o in (0.10, 0.22) for dz in (-0.07, 0.07)])
    # two planks left hanging from their last nails at the edge of the gap
    for x0, t, L, droop in ((-4.4, 0.40, 2.2, 0.85), (5.0, 0.48, 1.8, 0.65)):
        st = sc_st(x0); _, y, z = pt(st, t); d = 1 if x0 < 0 else -1
        a = (x0, y + 0.06, z); b = (x0 + d * L * 0.85, y + 0.30, z - droop)
        ps.append(lk_stick(PLANK, a, b, 0.10, 1)); ps.append(lk_stick(PLANK, (a[0], a[1], a[2] - 0.20), (b[0], b[1], b[2] - 0.22), 0.10, 1))
    # ---- the deck: beams across all along, planking left only at the ends, ragged; a few loose planks askew
    for x in [x / 100 for x in range(-900, 920, 90)]:
        z = sc_deck(x); hw = sc_half(x, z) - SC_TH
        if hw > 0.3: H(TIMBER, [(x + dx, sy * hw, z + dz) for dx in (-0.09, 0.09) for sy in (-1, 1) for dz in (-0.18, 0.0)], 2)
    for x0, x1, ragged in ((-10.2, -5.6, (0.0, 0.9, 0.4, 1.4, 0.2, 0.7, 1.1)), (3.9, 9.4, (1.2, 0.0, 0.5, 0.0, 0.9, 0.3, 1.5))):
        n = len(ragged); 
        for j, r in enumerate(ragged):
            ya, yb = -3.0 + j * 6.0 / n, -3.0 + (j + 1) * 6.0 / n - 0.03
            xa, xb = (x0, x1 - r) if x0 < 0 else (x0 + r, x1)
            pts = []
            for x in (xa, xb):
                z = sc_deck(x); hw = sc_half(x, z) - SC_TH
                if hw < 0.2: continue
                y0, y1 = max(ya, -hw), min(yb, hw)
                if y1 <= y0: continue
                pts += [(x, y, z + dz) for y in (y0, y1) for dz in (0.0, 0.06)]
            if len(pts) == 8: H(PLANK, pts, 1)
    for (xa, ya), (xb, yb), lift in (((-3.4, -1.6), (-0.6, -0.7), 0.06), ((1.2, 0.9), (3.6, 2.0), 0.20)):
        za, zb = sc_deck(xa) + 0.06, sc_deck(xb) + lift
        ps.append(lk_stick(PLANK, (xa, ya, za), (xb, yb, zb), 0.30, 1)) if False else H(PLANK, [(x, y + dy, z + dz) for (x, y, z) in ((xa, ya, za), (xb, yb, zb)) for dy in (-0.15, 0.15) for dz in (0.0, 0.06)], 1)
    # ---- the masts cut down to stumps, the main topmast lying along the deck beams
    for name, h in (('main', 0.95), ('fore', 1.55)):
        mx = SC_MASTS[name][0]; z = sc_deck(mx)
        ps.append(lathe(TIMBER, [(z - 0.4, 0.30), (z + h, 0.27)], 8, c=(mx, 0, 0)))
        ps.append(hull(TIMBER, [(mx + u, v, z + h + w) for u, v, w in ((-0.2, -0.15, 0.0), (0.22, -0.12, 0.0), (0.0, 0.25, 0.0), (0.05, -0.05, 0.30), (-0.08, 0.06, 0.18))], 3))
        ps.append(hull(TIMBER, [(mx + u, v, z + w) for u in (-0.45, 0.45) for v in (-0.45, 0.45) for w in (0.0, 0.16)], 0))
    ps.append(lathe(TIMBER, [(-6.8, 0.17), (2.4, 0.12)], 8, axis='x', c=(0, -1.05, sc_deck(-1.2) + 0.30)))
    # ---- stem post, the transom (raked, as ship_cargo_a), the stern castle's frame with a scrap of its deck
    H(TIMBER, [(x, sy * 0.12, z) for sy in (-1, 1) for x, z in ((10.10, -0.05), (10.50, 0.30), (10.75, 3.75), (10.45, 3.85), (10.25, 3.20))], 3)
    T = SC_ST[0]; TX = T[0]
    rake = lambda z: TX - 0.10 * (z - T[3])
    tr = [(rake(z) + dx, sy * (y - 0.02), z) for t in SC_STRAKES for x, y, z in [pt(T, t)] for sy in (-1, 1) for dx in (0.0, 0.15)]
    H(PLANK, tr, 2)
    QT = SC_QD_Z + SC_QD_RAIL
    for sy in (-1, 1):
        for i, x in enumerate((-10.15, -9.45, -8.75, -8.05, -7.35, -6.65, -5.95, -5.25)):
            st = sc_st(x); y = sy * (sc_w(1.0) * st[1] - 0.12)
            top = QT if (sy < 0 or i % 3 == 0) else st[2] + 0.55 + 0.25 * (i % 2)
            H(TIMBER, [(x + dx, y + dy, z) for dx in (-0.08, 0.08) for dy in (-0.08, 0.08) for z in (st[2] - 0.05, top)], 3)
        if sy < 0:
            H(TIMBER, [(x, sy * (sc_w(1.0) * sc_st(x)[1] - 0.12) + dy, QT + dz) for x in (-10.15, -5.25) for dy in (-0.07, 0.07) for dz in (-0.12, 0.0)], 1)
    for x in (-9.80, -9.10, -8.40, -7.70, -7.00, -6.30, -5.60):
        hw = sc_w(1.0) * sc_st(x)[1] - 0.16
        H(TIMBER, [(x + dx, sy * hw, SC_QD_Z + dz) for dx in (-0.08, 0.08) for sy in (-1, 1) for dz in (-0.18, 0.0)], 2)
    H(PLANK, [(x, sy * (sc_w(1.0) * sc_st(x)[1] - 0.16) * f, SC_QD_Z + dz) for x, f in ((-10.10, 1.0), (-8.60, 1.0)) for sy in (-1, 1) for dz in (0.0, 0.07)], 1)
    # ---- aground: lift the keel onto the bed and list toward -Y
    ph = math.radians(HS_LIST); ch, sh = math.cos(ph), math.sin(ph)
    out = []
    for p in ps:
        out.append((p[0], p[1], [(x, y * ch - z * sh, y * sh + z * ch + HS_LIFT) for x, y, z in p[2]], p[3]))
    # ---- the salvaged timber on the shore beside it (+Y): planks stacked on two bearers, two frames leaned on the pile
    Y0 = 4.70
    for x in (-2.6, 0.2, 2.8):
        out.append(hull(TIMBER, [(x + dx, Y0 + dy, z) for dx in (-0.10, 0.10) for dy in (-0.75, 0.75) for z in (0.0, 0.14)], 2))
    for layer, (n, z0) in enumerate(((5, 0.14), (4, 0.22), (4, 0.30), (2, 0.38))):
        for j in range(n):
            y = Y0 - 0.62 + j * 0.31 + (0.15 if layer % 2 else 0.0)
            L = (6.2, 5.4, 4.8, 5.8, 4.4)[(j + layer) % 5]; xo = (-0.3, 0.4, 0.1, -0.5)[(j + layer) % 4]
            out.append(hull(PLANK if (j + layer) % 3 else TAR, [(x, y + dy, z) for x in (xo - L / 2, xo + L / 2) for dy in (-0.14, 0.14) for z in (z0, z0 + 0.08)], 1))
    for x, lean in ((1.4, 0.0), (2.3, 0.08)):   # two curved frames leaning on the pile's shore side
        pts = [(x, Y0 + 1.55, 0.0), (x + 0.05, Y0 + 1.15, 0.38 + lean), (x + 0.10, Y0 + 0.70, 0.52 + lean)]
        out += [lk_stick(TIMBER, a, b, 0.15, 3) for a, b in zip(pts, pts[1:])]
    return out

# ---------------------------------------------------------------- a ship broken on the reef (request ship_wreck_reef_a)
# A merchant ship of the Kestrel's lines (KS_ST at 0.8 scale, so it reads as one of the same fleet), broken in two on the
# offshore reef: the bow section pitched up with its forefoot on wet rocks, the stern section heeled over and settling at
# the break, a gap of water between them. The strakes end ragged at the split; planks are gone in places over the ribs and
# the dark hold; the mainmast is snapped with its top lying in the water, the foremast leans with its yard hanging across
# it, a mizzen stub aft; planks float round it. Harbour frame: y 0 is ground level, the water at -0.30 (as the boats).
WR_S = 0.80
def wr_part(x0, x1, jag, gaps, deck_gaps, pivot, roll, pitch, move):
    """One section of the hull between x0 and x1 (Kestrel coordinates), ragged by jag (band -> (dx at x0, dx at x1)),
    planks missing in gaps ((side, band) -> (xa, xb)), deck missing over deck_gaps; then rolled, pitched about pivot,
    scaled by WR_S and moved. Returns (parts, transform)."""
    cr, sr, cp, sp = math.cos(math.radians(roll)), math.sin(math.radians(roll)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def T(p):
        x, y, z = p[0] - pivot[0], p[1] - pivot[1], p[2] - pivot[2]
        y, z = y * cr - z * sr, y * sr + z * cr
        x, z = x * cp - z * sp, x * sp + z * cp
        return (x * WR_S + move[0], y * WR_S + move[1], z * WR_S + move[2])
    ps = []
    cuts = {x0, x1} | {st[0] for st in KS_ST if x0 < st[0] < x1} | {v for g_ in gaps.values() for v in g_ if x0 < v < x1}
    for a, b in jag.values(): cuts |= {x0 + a, x1 - b}
    xs = sorted(cuts)
    bands = [(z0, z1, TAR if m == 'blue' else m) for (z0, m), (z1, _) in zip(KS_BANDS, KS_BANDS[1:]) if m]   # the blue strake's paint long gone
    for xa, xb in zip(xs, xs[1:]):
        mid = (xa + xb) / 2
        for sy in (-1, 1):
            for k, (z0, z1, mat) in enumerate(bands):
                ja, jb = jag.get(k, (0.0, 0.0))
                if not (x0 + ja <= mid <= x1 - jb): continue
                g_ = gaps.get((sy, k))
                if g_ and g_[0] <= mid <= g_[1]: continue
                pts = []
                for x in (xa, xb):
                    _, bb, s, kk = ks_st(x)
                    lo, hi = min(max(z0, kk), s), min(max(z1, kk), s)
                    zz = [lo, hi] + [kk + t * (s - kk) for t, _ in KS_W if lo < kk + t * (s - kk) < hi]
                    for z in zz:
                        for ins in (0.0, KS_TH): pts.append((x, sy * ks_half(x, z, ins), z))
                ps.append(hull(mat, pts, 1))
            if x0 + 0.5 <= mid <= x1 - 0.7 and not any(g_[0] <= mid <= g_[1] for (s_, k), g_ in gaps.items() if s_ == sy and k >= len(bands) - 2):
                ps.append(hull(TIMBER, [(x, sy * (ks_half(x, ks_st(x)[2]) + o), ks_st(x)[2] + dz) for x in (xa, xb) for o in (0.04, -KS_TH - 0.05) for dz in (0.0, 0.09)], 1))
        # the dark hold inside the planking, up to the deck
        dz = KS_QTR if mid <= KS_BREAK else KS_MAIN
        sec = lambda x: [(x, sy * ks_half(x, z, 0.16), z) for sy in (-1, 1) for z in [ks_st(x)[3] + 0.15 + (dz - 0.12 - ks_st(x)[3] - 0.15) * f for f in (0.0, 0.25, 0.5, 0.75, 1.0)]]
        if x0 + 0.15 <= mid <= x1 - 0.15: ps.append(hull('ink', sec(xa) + sec(xb), 0))
        if x0 + 0.6 <= mid <= x1 - 0.9 and not any(a <= mid <= b for a, b in deck_gaps):
            ps.append(hull(PLANK, [(x, sy * ks_half(x, dz, KS_TH - 0.01), dz + d) for x in (xa, xb) for sy in (-1, 1) for d in (-0.10, 0.0)], 1))
        ps.append(hull('ink', [(x, sy * 0.14, ks_st(x)[3] + d) for x in (xa, xb) for sy in (-1, 1) for d in (-0.20, 0.10)], 1))
    # ribs where the planks are gone
    for (sy, k), (ga, gb) in gaps.items():
        x = ga + 0.20
        while x < gb:
            _, _, s, kk = ks_st(x)
            prof = [kk + (s - kk) * f for f in (0.15, 0.40, 0.65, 0.85, 1.0)]
            for za, zb in zip(prof, prof[1:]):
                ps.append(lk_stick(TIMBER, (x, sy * ks_half(x, za, 0.10), za), (x, sy * ks_half(x, zb, 0.10), zb), 0.13, 3))
            x += 0.55
    return ps, T

def wr_tf(parts, T): return [('hull', p[1], [T(q) for q in p[2]], p[3]) for p in parts]

def ship_wreck():
    ps = []
    # the bow section: from the break (x -0.5) to the stem, pitched up 13 degrees and rolled 9 onto its port bilge
    jag_b = {0: (0.0, 0.0), 1: (0.4, 0.0), 2: (1.1, 0.0), 3: (0.2, 0.0), 4: (0.8, 0.0), 5: (1.5, 0.0), 6: (0.5, 0.0), 7: (1.2, 0.0)}
    bow, TB = wr_part(-0.5, KS_ST[-1][0], jag_b, {(1, 4): (2.2, 4.8), (1, 5): (2.2, 5.6), (1, 6): (3.0, 5.6), (-1, 6): (6.5, 7.8)}, [(1.0, 2.6), (4.2, 5.4)],
                      (-0.5, 0.0, -2.38), 9.0, 13.0, (0.75, 0.0, -2.10))
    s, sx, ss, sk = KS_ST[-1]
    bow.append(hull(TIMBER, [(x, sy * 0.14, z) for sy in (-1, 1) for x, z in ((10.70, -0.20), (10.95, 0.20), (11.15, 2.0), (11.10, 4.55), (10.80, 4.55), (10.60, 1.0))], 3))
    bow.append(lk_stick(TIMBER, (8.8, 0.0, 3.8), (12.1, 0.0, 4.55), 0.30))                     # the bowsprit, broken off short
    bow.append(hull(TIMBER, [(12.1 + u, v, 4.55 + w) for u, v, w in ((0, -0.15, -0.15), (0, 0.15, 0.15), (0.45, 0.05, 0.12), (0.30, -0.10, 0.0), (0.0, 0.15, -0.15))], 3))
    # the foremast leaning to port, snapped at 9; its course yard fallen across it, one arm in the water
    FX = 6.6
    top = (FX + 1.3, 1.9, KS_MAIN + 8.2)
    bow.append(lk_stick(TIMBER, (FX, 0, KS_MAIN - 0.3), top, 0.34))
    bow.append(hull(TIMBER, [(top[0] + u, top[1] + v, top[2] + w) for u, v, w in ((-0.18, -0.15, 0), (0.15, 0.15, 0), (0.10, -0.12, 0.0), (0.02, 0.05, 0.80), (-0.10, 0.10, 0.45), (0.12, -0.05, 0.30))], 3))
    bow.append(lk_stick(TIMBER, (FX + 0.9, -3.4, KS_MAIN + 6.0), (FX + 0.2, 3.9, KS_MAIN + 1.0), 0.20))
    bow.append(hull(SAIL, [(FX + 0.55 + u * 0.3, -1.0 + 4.0 * f, KS_MAIN + 4.2 - 3.4 * f + w) for f in (0.0, 0.5, 1.0) for u in (-1, 1) for w in (-0.2, 0.25)], 2))   # its sail, torn, hanging off it
    for a, b in (((FX, 0.0, KS_MAIN + 6.8), (FX - 1.6, -3.1, ks_st(FX - 1.6)[2])), ((FX + 0.6, 0.9, KS_MAIN + 7.4), (11.0, 0.0, 4.4)), ((FX + 0.3, 0.4, KS_MAIN + 6.5), (FX - 1.0, 3.6, 2.2))):
        bow.append(lk_stick(TAR, a, b, 0.075))
    # the mainmast's stump at the break, snapped at 4 above the deck
    MX = 0.4
    bow.append(lk_stick(TIMBER, (MX, 0, KS_MAIN - 0.3), (MX - 0.25, 0.1, KS_MAIN + 3.9), 0.40))
    bow.append(hull(TIMBER, [(MX - 0.25 + u, 0.1 + v, KS_MAIN + 3.9 + w) for u, v, w in ((-0.2, -0.2, 0), (0.2, 0.2, 0), (0.2, -0.2, 0), (-0.2, 0.2, 0.0), (0.05, -0.05, 0.9), (-0.1, 0.1, 0.5), (0.15, 0.1, 0.35))], 3))
    ps += wr_tf(bow, TB)
    # the stern section: from the transom to the break (x -1.6), heeled 24 degrees to starboard and settling at the break
    jag_s = {0: (0.0, 0.3), 1: (0.0, 1.0), 2: (0.0, 0.2), 3: (0.0, 1.3), 4: (0.0, 0.5), 5: (0.0, 1.6), 6: (0.0, 0.3), 7: (0.0, 0.9)}
    stern, TS = wr_part(KS_ST[0][0], -1.6, jag_s, {(1, 5): (-9.2, -6.0), (1, 6): (-8.6, -6.0), (1, 4): (-4.0, -2.4)}, [(-8.0, -6.6), (-4.2, -2.8)],
                        (-1.6, 0.0, -2.38), -24.0, -5.0, (-1.10, 0.25, -2.20))
    for sy in (-1, 1):   # the stern deck's bulwark, part of it gone
        for xa, xb in ((-11.0, -10.0), (-10.0, -8.0)) + (((-8.0, -5.0),) if sy < 0 else ()):
            stern.append(hull(PLANK, [(x, sy * (ks_st(x)[1] * ks_w(1.0) - ins), z) for x in (xa, xb) for ins in (0.0, KS_TH) for z in (ks_st(x)[2] - 0.05, KS_QRAIL)], 1))
    hq = ks_half(KS_BREAK, KS_MAIN, KS_TH)
    stern.append(hull(PLANK, [(x, y, z) for x in (KS_BREAK - 0.12, KS_BREAK) for y in (-hq, hq * 0.2) for z in (KS_MAIN - 0.05, KS_QTR - 0.10)], 3))   # the cabin front, half stove in
    tx, tb, ts, tk = KS_ST[0]
    stern.append(hull(PLANK, [(x, sy * yy, z) for x in (tx - 0.14, tx) for sy in (-1, 1) for yy, z in ((tb * ks_w(1.0), ts), (tb * ks_w(1.0), KS_QRAIL), (ks_half(tx, 1.0), 1.0), (0.20, tk + 0.4))], 3))
    for y in (-1.30, -0.45, 0.45):
        stern.append(hull('ink', [(x, y + dy, z) for x in (tx - 0.18, tx - 0.13) for dy in (-0.26, 0.26) for z in (2.60, 3.15)], 0))
    stern.append(lk_stick(TIMBER, (-7.6, 0, KS_QTR - 0.2), (-7.5, 0.2, KS_QTR + 2.6), 0.32))        # the mizzen stub
    stern.append(hull(TIMBER, [(-7.5 + u, 0.2 + v, KS_QTR + 2.6 + w) for u, v, w in ((-0.16, -0.16, 0), (0.16, 0.16, 0), (0.16, -0.16, 0), (-0.16, 0.16, 0), (0.0, 0.05, 0.6), (0.1, -0.1, 0.3))], 3))
    stern.append(lk_stick(TIMBER, (-10.0, -2.2, KS_QTR + 0.4), (-2.6, 2.9, KS_MAIN + 1.3), 0.22))   # a spar fallen across the stern deck
    stern.append(hull(TIMBER, [(x, y, z) for y in (-0.10, 0.10) for x, z in ((tx - 0.32, 3.70), (tx - 0.32, -1.0), (tx - 1.05, -0.9), (tx - 0.75, 2.0))], 2))   # the rudder, hanging
    ps += wr_tf(stern, TS)
    # the mainmast's broken top lying from the stump out into the water, its top and yard awash
    p0 = TB((MX - 0.4, 0.3, KS_MAIN + 3.7))
    ps.append(lk_stick(TIMBER, p0, (p0[0] - 3.4, p0[1] + 4.6, -0.45), 0.30))
    ps.append(lk_stick(TIMBER, (p0[0] - 4.6, p0[1] + 3.2, -0.30), (p0[0] - 1.6, p0[1] + 5.4, -0.10), 0.18))
    # the rocks the bow rests on (wet granite, weed at the water): enough to stand alone; rock_reef_a carries the rest of the reef
    j = _rnd(181)
    fx = TB((10.6, 0, -0.5))
    for cx, cy, r, h in ((fx[0] - 0.4, 0.2, 1.15, 0.85), (fx[0] - 1.9, -0.9, 0.95, 0.55), (fx[0] + 0.8, -0.6, 0.80, 0.45), (fx[0] - 1.2, 1.1, 0.75, 0.40), (fx[0] - 3.2, -0.2, 0.70, 0.25)):
        pts = []
        for f, z in ((1.0, -0.62), (1.0, -0.30), (0.85, h * 0.55), (0.45, h)):
            for k in range(8):
                a = 2 * math.pi * (k + 0.3 * j()) / 8; rr = r * f * (0.8 + 0.35 * j())
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
        ps.append(hull('stone.502', pts, 0))
        ps.append(lathe('pine.505', [(-0.36, r * 1.02), (-0.20, r * 0.98)], 8, c=(cx, cy, 0), grain=0))
    # planks and a cask adrift round the wreck
    for x, y, a, l, m in ((-3.0, 4.1, 20, 2.2, PLANK), (2.2, -4.0, -35, 1.8, TAR), (-6.5, -4.2, 70, 1.5, PLANK), (5.0, 3.9, 10, 2.6, TAR), (-9.6, 2.6, -50, 1.4, PLANK), (0.6, 3.4, 95, 1.2, PLANK)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(hull(m, [(x + u * ca - v * sa, y + u * sa + v * ca, z) for u in (-l / 2, l / 2) for v in (-0.14, 0.14) for z in (-0.34, -0.24)], 1))
    ps.append(lathe(PLANK, [(-0.35, 0.24), (0.0, 0.29), (0.35, 0.24)], 8, axis='y', c=(-4.6, -3.6, -0.22), grain=2))
    return ps

# ---------------------------------------------------------------- standing stones (requests standing_stone_a, sandbox ruins road;
# standing_stone_race_a). Weathered menhirs on the vegetation family's rock and moss drawings. The front (+Y here,
# -Z in glTF) is one flat face, so the Race-Mark's tally cuts lie on it; the back and sides are knobbly.
ROCK, MOSS, BLADE = 'stone.501', 'pine.503', 'grass.502'
MATS.update({'stone.501': 'vegetation/rock', 'pine.503': 'vegetation/moss', 'grass.502': 'vegetation/leaves_light'})
def _rnd(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return s[0] / 0x7fffffff
    return r

class Menhir:
    """A tapering slab w x d at the foot, h tall: rings of ten points, the front points on one plane
    (y = d/2 tapering to 0.7 of that at the top), the rest jittered; the top cut on a slant (top: the rise
    from -x to +x), the whole leaning lean (x per unit of height)."""
    def __init__(s, w, d, h, seed, top=0.0, lean=0.0, taper=0.72, flat=False):
        s.w, s.d, s.h, s.top, s.lean = w, d, h, top, lean
        j = _rnd(seed); s.pts = []
        shape = [(-0.80, 1.0), (0.80, 1.0), (1.0, 0.55), (1.0, -0.15), (0.75, -0.85), (0.25, -1.0), (-0.30, -1.0), (-0.80, -0.80), (-1.0, -0.20), (-1.0, 0.50)]
        if not flat: shape[1:1] = [(0.0, 1.0)]
        # a belly a third of the way up, the shoulders drawn in to taper under a broken top
        for f, wf in ((0.0, 0.88), (0.12, 0.97), (0.38, 1.0), (0.62, 0.92), (0.82, (1 + taper) / 2 - 0.04), (0.93, taper), (1.0, taper * 0.88)):
            hw = w / 2 * wf; cx = 0.0 if f == 0.0 else (j() - 0.5) * 0.06 * w
            for u, v in shape:
                k = 0.86 + 0.24 * j()
                x = cx + u * hw * (1.0 if v == 1.0 and flat else k)
                z = -0.06 if f == 0.0 else (f * h if f < 0.9 else min(f * h, h + s.top * u / 2 - (0.06 * j() if f == 1.0 else 0.14)))
                y = (s.face_y(z) * (1.0 if flat else 0.85 + 0.2 * j()) * (1.0 if u == 0.0 and not flat and f not in (0.38, 0.62) else 1.0)) * (wf if not flat else 1.0) if v == 1.0 else v * s.face_y(z) * k * wf
                s.pts.append((x + s.lean * max(z, 0.0), y, z))
    def face_y(s, z): return s.d / 2 * (1 - 0.30 * max(z, 0.0) / s.h)
    def on_face(s, x, z, out=0.012): return (x + s.lean * z, s.face_y(z) + out, z)
    def body(s): return [hull(ROCK, s.pts)]
    def moss(s, below, grow=1.04, back=True):
        """A moss cap over the top, run down the back (-Y, the shaded side) when back."""
        q = [p for p in s.pts if p[2] >= below and (p[1] < s.face_y(p[2]) - 0.001)] if back else [p for p in s.pts if p[2] >= below]
        cx = sum(p[0] for p in q) / len(q); cy = sum(p[1] for p in q) / len(q)
        return [hull(MOSS, [(cx + (p[0] - cx) * grow, cy + (p[1] - cy) * grow, p[2] + 0.02) for p in q])]
    def cut(s, a, b, w=0.065, mat='stone.001'):
        """A groove cut in the front face from (x, z) a to b: a strip of pale fresh stone, w wide."""
        (ax, az), (bx, bz) = a, b; L = math.hypot(bx - ax, bz - az); nx, nz = -(bz - az) / L * w / 2, (bx - ax) / L * w / 2
        return hull(mat, [s.on_face(x + sx * nx, z + sx * nz, o) for x, z in (a, b) for sx in (-1, 1) for o in (0.012, -0.03)])

def foot(seed, spots):
    """What grows and lies round a stone's foot: chock stones (r > 0.1) and grass tufts, (x, y, r)."""
    j = _rnd(seed); ps = []
    for x, y, r in spots:
        if r > 0.1:
            ps.append(hull(ROCK, [(x + r * math.cos(a) * (0.8 + 0.3 * j()), y + r * 0.8 * math.sin(a) * (0.8 + 0.3 * j()), z)
                                  for a in [2 * math.pi * k / 7 for k in range(7)] for z in (-0.04, r * (0.5 + 0.3 * j()))]))
        else:
            for i in range(6):
                a = math.radians(i * 60 + 25 * j()); ca, sa = math.cos(a), math.sin(a); hh = 0.26 + 0.14 * j(); lean = 0.10 + 0.08 * j()
                bx, by = x + 0.05 * ca, y + 0.05 * sa; tx, ty = bx + lean * ca, by + lean * sa; px, py = -sa * 0.035, ca * 0.035
                ps.append(hull(BLADE, [(bx + px, by + py, -0.02), (bx - px, by - py, -0.02), (bx + ca * 0.03, by + sa * 0.03, -0.02), (tx, ty, hh), (tx + ca * 0.025, ty + sa * 0.025, hh - 0.06)]))
    return ps

def standing_stone(kind):
    if kind == 'a':     # tall, near upright, its top broken on a slant
        m = Menhir(0.70, 0.50, 2.36, 3, top=0.22, lean=0.025)
        return m.body() + m.moss(2.05) + foot(4, [(0.40, 0.10, 0.16), (-0.34, -0.18, 0.06), (0.22, -0.30, 0.06), (-0.30, 0.28, 0.06)])
    if kind == 'b':     # shorter, leaning hard, for a group of three with two of a
        m = Menhir(0.62, 0.46, 1.72, 7, top=-0.18, lean=0.14, taper=0.66)
        return m.body() + m.moss(1.45) + foot(8, [(-0.36, 0.06, 0.13), (0.42, -0.14, 0.06), (-0.10, -0.32, 0.06)])
    # the Race-Mark: broad, upright, eleven tallies on its seaward face in two gates of five and one
    m = Menhir(0.80, 0.58, 2.20, 11, top=0.14, lean=0.0, taper=0.78, flat=True)
    ps = m.body() + m.moss(1.95) + foot(12, [(0.44, -0.10, 0.15), (-0.40, -0.22, 0.06), (0.10, -0.38, 0.06)])
    for z0 in (1.30, 0.80):
        for k in range(4): ps.append(m.cut((-0.165 + 0.11 * k, z0), (-0.155 + 0.11 * k, z0 + 0.36)))
        ps.append(m.cut((-0.24, z0 + 0.04), (0.24, z0 + 0.32)))
    ps.append(m.cut((-0.165, 0.30), (-0.155, 0.66)))
    return ps

# ---------------------------------------------------------------- waymark cairns (request cairn_a)
# A dry pile of rounded granite field stones on the vegetation family's rock drawing, in courses that draw in to a
# pointed top stone; a core hull fills the gaps, so nothing shows through. A few stones are a step paler (ashlar),
# grass and a chock stone at the foot.
def cr_stone(j, mat, c, r, yaw=0.0):
    """One rounded field stone: a squashed, jittered ellipsoid, r = (rx, ry, rz) half sizes, its centre c."""
    ca, sa = math.cos(yaw), math.sin(yaw); pts = []
    for zf in (-0.85, -0.3, 0.35, 0.85):
        ring = math.sqrt(1 - zf * zf)
        for k in range(6):
            a = 2 * math.pi * (k + 0.5 * (zf > 0) + 0.25 * j()) / 6; f = ring * (0.85 + 0.25 * j())
            u, v = r[0] * f * math.cos(a), r[1] * f * math.sin(a)
            pts.append((c[0] + u * ca - v * sa, c[1] + u * sa + v * ca, c[2] + r[2] * zf * (0.9 + 0.15 * j())))
    return hull(mat, pts)

def cairn(seed, courses, top, tufts):
    """courses: (ring radius, z of the stones' centres, count, stone size); top: (h, w) of the top stone."""
    j = _rnd(seed); ps = []; core = []
    for i, (R, z, n, s) in enumerate(courses):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2) + 0.3 * (j() - 0.5)) / n; rr = R * (0.92 + 0.14 * j())
            sz = s * (0.85 + 0.3 * j())
            mat = 'stone.001' if j() < 0.08 else ROCK
            ps.append(cr_stone(j, mat, (rr * math.cos(a), rr * math.sin(a), z), (sz, sz * (0.7 + 0.2 * j()), sz * (0.62 + 0.15 * j())), a + 1.2 * (j() - 0.5)))
        core += [(R * 0.85 * math.cos(2 * math.pi * k / 8), R * 0.85 * math.sin(2 * math.pi * k / 8), z + (s * 0.4 if i else -0.05)) for k in range(8)]
    zt = courses[-1][1] + courses[-1][3] * 0.4; h, w = top
    core.append((0, 0, zt + 0.02))
    ps.append(hull(ROCK, core))
    # the top stone: a pointed slab set on end
    ps.append(hull(ROCK, [(x * w / 2, y * w * 0.32, zt - 0.08) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    + [(-w * 0.42, -w * 0.12, zt + h * 0.55), (w * 0.38, w * 0.12, zt + h * 0.62), (w * 0.08, -w * 0.08, zt + h), (-w * 0.12, w * 0.1, zt + h * 0.94)]))
    return ps + foot(seed + 1, tufts)

def cairn_big():     # the waymark at the fork: 1.2 across, 1.4 tall
    return cairn(21, [(0.38, 0.13, 7, 0.23), (0.30, 0.40, 6, 0.21), (0.20, 0.65, 5, 0.18), (0.09, 0.86, 3, 0.15)], (0.42, 0.30),
                 [(0.55, 0.20, 0.13), (-0.52, -0.28, 0.06), (0.32, -0.52, 0.06)])

def cairn_small():   # a small one on a rise: 0.7 across, 0.65 tall
    return cairn(33, [(0.21, 0.09, 5, 0.15), (0.12, 0.27, 4, 0.13)], (0.22, 0.18),
                 [(0.32, -0.18, 0.06)])

# ---------------------------------------------------------------- a granite sea arch (request sea_arch_a)
# Two jointed granite piers standing in the sea with a span of rock between them, the channel (along Y here, Z in glTF)
# open under it for the sea and small boats. Built as stacked blocky hulls, so the joints read as granite, on the vegetation
# family's rock; the foot to the tide line is wet rock with a fringe of weed, the top a skin of turf with thrift-ish tufts.
# Origin: the water line at the middle of the channel; the feet go 0.6 below it.
ROCK_WET, SEAWEED = 'stone.502', 'pine.505'
MATS.update({'stone.502': 'vegetation/rock_wet', 'pine.505': 'vegetation/seaweed'})

def sa_block(j, mat, x0, x1, y0, y1, z0, z1, ch=0.34, jit=0.20, inset=(0.0, 0.0)):
    """A rough granite block: a box with chamfered edges, every corner jittered; inset (x, y) draws the top in."""
    pts = []
    for z, ix, iy in ((z0, 0.0, 0.0), (z0 + ch, 0.0, 0.0), (z1 - ch, inset[0], inset[1]), (z1, inset[0] + ch, inset[1] + ch)):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for ex, ey in (((ch if z in (z0, z1) else 0.0), 0.0), (0.0, (ch if z in (z0, z1) else 0.0))):
                x = (x0 + ix + ex if sx < 0 else x1 - ix - ex) + (j() - 0.5) * 2 * jit
                y = (y0 + iy + ey if sy < 0 else y1 - iy - ey) + (j() - 0.5) * 2 * jit
                pts.append((x, y, z + (j() - 0.5) * jit * (0.0 if z == z0 else 1.6)))
    return hull(mat, pts)

def sa_weed(j, x0, x1, y, side, z, n):
    """Weed hung on a face at the tide line: n ragged hulls from z down, proud of the face at y (side +-1 along Y)."""
    ps = []
    for k in range(n):
        u0 = x0 + (x1 - x0) * (k + 0.1 * j()) / n; u1 = u0 + (x1 - x0) / n * (0.7 + 0.5 * j()); dz = 0.12 + 0.22 * j()
        ps.append(hull(SEAWEED, [(u0, y, z + 0.04), (u1, y, z + 0.04), (u0, y + side * 0.07, z), (u1, y + side * 0.07, z),
                                 ((u0 + u1) / 2, y + side * 0.06, z - dz), (u0 + 0.05, y + side * 0.05, z - dz * 0.6)]))
    return ps

def sea_arch():
    j = _rnd(152); ps = []
    W, CH = 1.75, 3.3              # the channel's half width at the water, the soffit's crown height
    SP = 2.55                      # where the soffit springs from the piers' inner faces
    TIDE = 0.85                    # the wet foot's top
    # (x0, x1, y half, z0, z1, mat, top inset) per pier, its outer face battered in as it climbs; the +X pier is the
    # bigger, so the two sides differ
    piers = {
        -1: [(-3.95, -1.60, 1.45, -0.60, TIDE, ROCK_WET, (0.10, 0.08)), (-3.75, -1.72, 1.30, TIDE - 0.05, 2.0, ROCK, (0.12, 0.10)),
             (-3.45, -1.80, 1.20, 1.95, 3.20, ROCK, (0.10, 0.08)), (-3.20, -1.55, 1.10, 3.15, 4.45, ROCK, (0.08, 0.06))],
        1: [(1.55, 4.05, 1.50, -0.60, TIDE + 0.1, ROCK_WET, (0.10, 0.08)), (1.68, 3.85, 1.38, TIDE + 0.05, 2.25, ROCK, (0.12, 0.10)),
            (1.78, 3.60, 1.25, 2.20, 3.45, ROCK, (0.12, 0.08)), (1.55, 3.30, 1.15, 3.40, 4.75, ROCK, (0.08, 0.06))],
    }
    for side, blocks in piers.items():
        for i, (x0, x1, yh, z0, z1, mat, ins) in enumerate(blocks):
            off = (j() - 0.5) * 0.16
            ps.append(sa_block(j, mat, x0, x1, -yh + off, yh + off, z0, z1, inset=(ins[0], ins[1])))
            if i == 0:   # weed at the tide line on the long faces
                ps += sa_weed(j, x0 + 0.3, x1 - 0.3, yh + off - 0.12, 1, z1 - 0.10, 8)
                ps += sa_weed(j, x0 + 0.3, x1 - 0.3, -yh + off + 0.12, -1, z1 - 0.10, 8)
        # weathered knuckles of rock on the faces, so the outline isn't a stack of boxes
        for zc, yc, xc in ((1.3, 1.0, 0.25), (2.7, -0.95, 0.55), (3.8, 0.85, 0.35), (2.2, 0.2, 0.92), (3.6, -0.3, 0.80)):
            x_a, x_b = blocks[1][0], blocks[1][1]; xx = x_a + (x_b - x_a) * (xc if side < 0 else 1 - xc)
            r = 0.45 + 0.2 * j()
            ps.append(cr_stone(j, ROCK, (xx, yc * (blocks[1][2] - 0.05), zc), (r * 1.2, r, r * 0.8), j() * 3))
        # a joint ledge stepping out on the outer face
        xo = blocks[1][0] if side < 0 else blocks[1][1]
        ps.append(sa_block(j, ROCK, xo - 0.35 if side < 0 else xo - 0.25, xo + 0.25 if side < 0 else xo + 0.35, -0.9, 0.6, 1.55, 2.30, ch=0.14))
    # the span: blocks across the channel, the soffit an elliptical arch from SP at x = +-W to CH at the crown
    n = 6; x0, x1 = -1.95, 1.95
    def soffit(x): return SP + (CH - SP) * math.sqrt(max(0.0, 1 - (x / W) ** 2)) if abs(x) < W else SP
    def top(x): return 5.05 + 0.20 * x / 2.0            # the +X end a little higher, over the bigger pier
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n - 0.04, x0 + (x1 - x0) * (k + 1) / n + 0.04
        yh0, yh1 = 1.00 + 0.10 * j(), 1.00 + 0.10 * j(); t0, t1 = top(a) + (j() - 0.5) * 0.14, top(b) + (j() - 0.5) * 0.14
        pts = []
        for x, yh, t in ((a, yh0, t0), (b, yh1, t1)):
            sz = soffit(x)
            pts += [(x, -yh * 0.85, sz), (x, yh * 0.85, sz), (x, -yh, sz + 0.25), (x, yh, sz + 0.25),
                    (x, -yh, t - 0.15), (x, yh, t - 0.15), (x, -yh * 0.85, t), (x, yh * 0.85, t)]
        ps.append(hull(ROCK, pts))
    # a broken block hanging from the soffit's -Y edge, and a pale fresh scar where one fell
    ps.append(sa_block(j, ROCK, -0.65, 0.15, -1.12, -0.45, CH - 0.25, CH + 0.35, ch=0.10, jit=0.05))
    # the top: a skin of turf over the span and the pier heads, sagging over the edges, with tufts
    def turf(xa, xb, yh, za, zb):
        pts = []
        for x, z in ((xa, za), (xb, zb)):
            for sy in (-1, 1):
                pts += [(x, sy * (yh + 0.06), z - 0.18), (x, sy * (yh - 0.10), z + 0.10 + 0.06 * j())]
        pts += [((xa + xb) / 2, (j() - 0.5) * 0.4, (za + zb) / 2 + 0.22 + 0.1 * j())]
        return hull(TURF, pts)
    for xa, xb, yh, za, zb in ((-3.0, -2.1, 0.85, 4.35, 4.62), (-2.25, -1.30, 0.98, 4.60, 4.92), (-1.45, -0.20, 1.0, 4.90, 5.02),
                               (-0.30, 0.95, 0.95, 5.00, 5.12), (0.85, 2.05, 1.02, 5.12, 5.22), (1.95, 3.15, 0.95, 5.20, 4.70)):
        ps.append(turf(xa, xb, yh * (0.9 + 0.12 * j()), za, zb))
    # a bare rock rib breaking through the turf, and a few loose stones on top
    ps.append(cr_stone(j, ROCK, (-0.25, -0.55, 5.08), (0.45, 0.30, 0.20), 0.4))
    ps.append(cr_stone(j, ROCK, (2.45, 0.6, 5.0), (0.35, 0.28, 0.20), 1.3))
    for x, y in ((-2.5, 0.35), (-0.7, -0.45), (0.6, 0.45), (2.25, -0.30), (2.75, 0.55), (-1.9, -0.55)):
        z = 5.15 if abs(x) < 1.5 else (4.80 if x < 0 else 5.05)
        ps += [hull(m, [(px + x, py + y, pz + z) for px, py, pz in pts]) for _, m, pts, _ in foot(int(100 + 10 * x), [(0, 0, 0.06)])]
    # boulders fallen at the feet, in the water
    for cx, cy, r, h in ((-4.05, 0.7, 0.45, 0.55), (-3.3, -1.45, 0.38, 0.35), (4.10, -0.5, 0.50, 0.75), (3.2, 1.45, 0.36, 0.30), (0.9, -1.2, 0.30, 0.18)):
        ps.append(cr_stone(j, ROCK_WET, (cx, cy, h * 0.25 - 0.15), (r, r * 0.8, h * 0.6), j() * 3))
    return ps

# ---------------------------------------------------------------- the harbour lighthouse (request lighthouse_a, town-reference)
# A tapering round tower, lime-washed (bone) with a red band (red.001: colourways), on a rubble plinth set into rocks at the
# water. The door and its steps face +Y here (-Z in glTF); small windows climb the tower in a spiral, so each face differs.
# A corbelled gallery with an iron rail at 10.0, a glazed lantern room on `glow` with its light point, a cap, ball and vane to 14.0.
LH_FOOT, LH_TOP = 1.05, 10.0           # the tower's foot (on the plinth) and its top (under the gallery)
LH_R0, LH_R1 = 1.80, 1.25              # its radius there: 3.6 across at the foot
LH_N, LH_LAMP = 16, 11.35              # sides of the turned parts; the lamp's height
def lh_r(z): return LH_R0 + (LH_R1 - LH_R0) * (z - LH_FOOT) / (LH_TOP - LH_FOOT)

def lh_face(a_deg, z, w, h, d, mat, out=0.02, outline=None):
    """A hull on the tower's sloped face at bearing a (0 = +Y), centred at height z: w wide, h tall, from d back to `out` proud.
    outline: [(u, v), ...] about that centre instead of the rectangle (an arched head)."""
    a = math.radians(a_deg); ca, sa = math.cos(a), math.sin(a)
    pts = []
    for u, v in (outline or [(u, v) for u in (-w / 2, w / 2) for v in (-h / 2, h / 2)]):
        for dd in (-d, 0.0):
            rr = lh_r(z + v) + out + dd
            pts.append((sa * rr + ca * u, ca * rr - sa * u, z + v))
    return hull(mat, pts)

def lh_rocks():
    """The rocks the plinth is set into: a ring of weathered boulders, larger at the back (-Y, the water)."""
    j = _rnd(23); ps = []
    for k, (a, d, r, h) in enumerate(((20, 1.95, 0.55, 0.55), (70, 1.85, 0.62, 0.80), (115, 1.90, 0.58, 0.95), (150, 1.75, 0.70, 1.10),
                                     (190, 1.70, 0.72, 1.25), (230, 1.80, 0.66, 0.95), (275, 1.85, 0.60, 0.85), (315, 1.90, 0.52, 0.60),
                                     (100, 2.05, 0.38, 0.40), (250, 2.05, 0.36, 0.35), (170, 2.00, 0.40, 0.45))):
        ar = math.radians(a); cx, cy = d * math.sin(ar), d * math.cos(ar); pts = []
        for i in range(8):
            t = 2 * math.pi * i / 8 + j()
            for z, f in ((-0.08, 1.0), (h * (0.55 + 0.15 * j()), 0.85), (h * (0.9 + 0.1 * j()), 0.45)):
                rr = r * f * (0.8 + 0.35 * j())
                pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t) * 0.85, z))
        ps.append(hull(ROCK, pts))
    return ps

def lighthouse():
    ps = lh_rocks()
    ps += [lathe(STONE, [(0.0, 2.08), (0.90, 1.98)], LH_N, rot=0, grain=0),                       # the rubble plinth, battered
           lathe(ASHLAR, [(0.88, 2.04), (LH_FOOT, 2.04)], LH_N, rot=0, grain=0),                  # its dressed coping: the landing round the door
           lathe('bone', [(LH_FOOT, LH_R0), (LH_TOP, LH_R1)], LH_N, rot=0, grain=0),             # the lime-washed tower
           lathe(ASHLAR, [(LH_FOOT, LH_R0 + 0.06), (LH_FOOT + 0.30, LH_R0 + 0.04)], LH_N, rot=0, grain=0)]   # a dressed foot course
    zb0, zb1 = 5.20, 6.60                                                                           # the coloured band
    ps.append(lathe('red.001', [(zb0, lh_r(zb0) + 0.025), (zb1, lh_r(zb1) + 0.025)], LH_N, rot=0, grain=0))
    # the door (+Y): a dressed arched surround, the leaf, a lintel step; the steps climb the plinth from +X
    dz = LH_FOOT + 1.0
    arch = lambda w, h, r: [(x, z - h / 2) for x, _, z in arch_pts(w, h, r, 0, 0, 8)]
    ps += [lh_face(0, dz, 0, 0, 0.30, ASHLAR, 0.05, outline=arch(1.30, 2.20, 0.65)),
           lh_face(0, dz - 0.05, 0, 0, 0.30, 'ink', 0.07, outline=arch(0.96, 2.04, 0.48)),
           lh_face(0, dz - 0.07, 0, 0, 0.30, PLANK, 0.10, outline=arch(0.82, 1.92, 0.41))]
    for z in (0.45, 1.45): ps.append(lh_face(0, LH_FOOT + z, 0.62, 0.08, 0.10, IRON, 0.13))        # strap hinges
    for k in range(4):                                                                               # four steps up to the coping
        x0 = 1.92 - 0.34 * k
        ps.append((ASHLAR, (x0 - 0.34, 1.05, 0.0), (x0, 2.30, 0.21 * (k + 1)), None))
    ps.append((ASHLAR, (-0.70, 1.40, 0.0), (0.58, 2.30, LH_FOOT), None))                             # the landing before the door
    ps.append((IRON, (1.96, 2.18, 0.0), (2.04, 2.26, 1.00), None))                                    # a hand-rail post and rail
    ps.append(rod(IRON, (2.00, 1.00), (0.62, 1.90), 0.07, (2.18, 2.26)))
    # windows climbing in a spiral: no two on the same bearing, so each face differs
    for a, z in ((55, 3.10), (130, 4.30), (205, 5.90), (280, 7.10), (355, 8.30), (70, 9.20), (180, 2.60)):
        ps += [lh_face(a, z, 0.56, 0.78, 0.30, ASHLAR, 0.04), lh_face(a, z + 0.02, 0.32, 0.54, 0.30, 'ink', 0.06),
               lh_face(a, z - 0.42, 0.66, 0.08, 0.30, ASHLAR, 0.10)]
    # the corbelled gallery and its iron rail
    G = 1.95
    for k in range(LH_N):
        a = 2 * math.pi * (k + 0.5) / LH_N; ca, sa = math.cos(a), math.sin(a); n = (-sa, ca)
        pts = []
        for r, z in ((lh_r(9.25) - 0.05, 9.25), (lh_r(LH_TOP) - 0.05, LH_TOP - 0.02), (G - 0.12, LH_TOP - 0.02), (lh_r(9.6) + 0.12, 9.6)):
            for u in (-0.13, 0.13): pts.append((ca * r + n[0] * u, sa * r + n[1] * u, z))
        ps.append(hull(ASHLAR, pts))
    ps += [lathe(ASHLAR, [(LH_TOP - 0.18, G), (LH_TOP + 0.14, G)], LH_N, rot=0, grain=0)]               # the gallery floor
    ps += ring(IRON, [(LH_TOP + 0.86, G - 0.04), (LH_TOP + 0.94, G - 0.04)], 0.07, LH_N, rot=0, grain=0)  # top rail
    ps += ring(IRON, [(LH_TOP + 0.48, G - 0.04), (LH_TOP + 0.54, G - 0.04)], 0.07, LH_N, rot=0, grain=0)  # mid rail
    for k in range(LH_N):
        a = 2 * math.pi * k / LH_N; x, y = (G - 0.08) * math.cos(a), (G - 0.08) * math.sin(a)
        ps.append((IRON, (x - 0.04, y - 0.04, LH_TOP + 0.14), (x + 0.04, y + 0.04, LH_TOP + 0.94), None))
    # the lantern room: a low wall, eight glazed lights between iron mullions, a cornice, a domed cap, ball and vane
    L, GZ0, GZ1 = 1.05, LH_TOP + 0.64, LH_TOP + 2.0
    ps += [oct_lathe(ASHLAR, [(LH_TOP + 0.14, L + 0.05), (GZ0, L + 0.05)]),
           oct_lathe('glow', [(GZ0, L - 0.06), (GZ1, L - 0.06)])]
    for k in range(8):
        a = math.radians(22.5 + 45 * k); r = (L - 0.02) * OCT; x, y = r * math.sin(a), r * math.cos(a)
        ps.append((IRON, (x - 0.05, y - 0.05, GZ0), (x + 0.05, y + 0.05, GZ1), None))
    ps += [oct_lathe(IRON, [(GZ0 - 0.02, L + 0.02), (GZ0 + 0.06, L + 0.02)]),                     # the sill bar
           oct_lathe(IRON, [(GZ1, L + 0.12), (GZ1 + 0.16, L + 0.12)]),                             # the cornice
           lathe(IRON, [(GZ1 + 0.16, 1.12 * OCT), (GZ1 + 0.42, 0.98), (GZ1 + 0.78, 0.70), (GZ1 + 1.08, 0.34), (GZ1 + 1.22, 0.10)], 8, rot=22.5, grain=0),   # the cap
           lathe('gold', [(GZ1 + 1.20, 0.08), (GZ1 + 1.28, 0.17), (GZ1 + 1.38, 0.20), (GZ1 + 1.48, 0.17), (GZ1 + 1.56, 0.08)], 8, grain=0),
           (IRON, (-0.04, -0.04, GZ1 + 1.50), (0.04, 0.04, 14.0), None),
           hull('gold', [(-0.42, -0.03, 13.58), (0.32, -0.03, 13.58), (-0.42, 0.03, 13.58), (0.32, 0.03, 13.58), (-0.42, 0.0, 13.82), (0.44, 0.0, 13.66)])]   # the vane
    return ps

# ---------------------------------------------------------------- water tower (request water_tower_a, town-reference)
# A staved, hooped timber tank (2.4 across, 2.0 tall) under a conical board lid, on a braced four-post trestle 3.5
# tall whose posts lean in (battered). The faces differ: a ladder up the +X face to the deck, a down-pipe and spout
# over a plank trough at the front (+Y, -Z in glTF), the -X and back faces braced only.
MATS['blue.301'] = 'props/water'
WATER = 'blue.301'
WT_DECK, WT_FOOT, WT_TOP = 3.50, 1.25, 0.98   # deck height; post centre line (x and y) at the foot and under the deck
def wt_c(z): return WT_FOOT + (WT_TOP - WT_FOOT) * z / WT_DECK

def member(mat, a, b, w, up=(0, 0, 1), grain=0):
    """A square-section timber w across from 3D point a to b, its sides turned to `up` as far as it can."""
    d = [b[k] - a[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in d)); d = [x / L for x in d]
    u = [up[1] * d[2] - up[2] * d[1], up[2] * d[0] - up[0] * d[2], up[0] * d[1] - up[1] * d[0]]
    lu = math.sqrt(sum(x * x for x in u)) or 1.0; u = [x / lu for x in u]
    v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    h = w / 2
    return hull(mat, [tuple(p[k] + s * h * u[k] + t * h * v[k] for k in range(3)) for p in (a, b) for s in (-1, 1) for t in (-1, 1)], grain)

def water_tower():
    ps = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append((ASHLAR, (sx * WT_FOOT - 0.22, sy * WT_FOOT - 0.22, 0.0), (sx * WT_FOOT + 0.22, sy * WT_FOOT + 0.22, 0.20), None))   # stone pads
            ps.append(member(TIMBER, (sx * WT_FOOT, sy * WT_FOOT, 0.10), (sx * WT_TOP, sy * WT_TOP, WT_DECK - 0.20), 0.20, (1, 0, 0), 3))   # posts
    # on each face: girts at 1.2 and 2.35, the cap beam under the deck, and an X brace in each of the lower two panels
    for face in range(4):
        a = math.radians(90 * face); ca, sa = math.cos(a), math.sin(a)
        P3 = lambda t, z, out=0.0: (ca * t - sa * (wt_c(z) + out), sa * t + ca * (wt_c(z) + out), z)   # t along the face, at height z
        for z, w in ((1.20, 0.16), (2.35, 0.16), (WT_DECK - 0.20, 0.22)):
            ps.append(member(TIMBER, P3(-wt_c(z) - 0.10, z, 0.03), P3(wt_c(z) + 0.10, z, 0.03), w, (0, 0, 1), 1))
        for z0, z1 in ((0.22, 1.20), (1.20, 2.35)):
            for s in (-1, 1):
                ps.append(member(TIMBER, P3(s * (wt_c(z0) - 0.08), z0, 0.05), P3(-s * (wt_c(z1) - 0.08), z1, 0.05), 0.12, (0, 0, 1)))
    # the deck: joists both ways and a plank floor 2.70 square, edge boards round it
    ps.append((PLANK, (-1.35, -1.35, WT_DECK - 0.10), (1.35, 1.35, WT_DECK), 'x'))
    for s in (-1, 1):
        ps.append((TIMBER, (-1.38, s * 1.35 - 0.04, WT_DECK - 0.18), (1.38, s * 1.35 + 0.04, WT_DECK + 0.02), 'x'))
        ps.append((TIMBER, (s * 1.35 - 0.04, -1.31, WT_DECK - 0.18), (s * 1.35 + 0.04, 1.31, WT_DECK + 0.02), 'y'))
    # the tank: a staved drum, slightly swelled at its foot, with three iron hoops; the lid a low tarred cone with a knob
    R, T0, T1 = 1.20, WT_DECK, WT_DECK + 2.0
    ps.append(lathe(PLANK, [(T0, R + 0.03), (T0 + 0.30, R + 0.02), (T1, R - 0.04)], 16, grain=3))
    for z in (T0 + 0.28, T0 + 1.00, T1 - 0.28):
        r = R + 0.02 - 0.06 * (z - T0) / 2.0 + 0.035
        ps.append(lathe(IRON, [(z - 0.05, r), (z + 0.05, r)], 16, grain=0))
    ps += [lathe(TAR, [(T1 - 0.02, R + 0.16), (T1 + 0.08, R + 0.16), (T1 + 0.80, 0.20), (T1 + 0.84, 0.10)], 16, grain=0),
           lathe(TIMBER, [(T1 + 0.80, 0.12), (T1 + 0.94, 0.10), (T1 + 0.98, 0.0)], 8, grain=0),
           hull(PLANK, [(x, y, T1 + 0.08 + 0.72 * (R + 0.16 - x) / (R - 0.04) + dz) for x in (0.55, 0.95) for y in (-0.28, 0.28) for dz in (0.01, 0.06)], 2)]   # a hatch board on the lid's +X slope
    # the ladder up the +X face: two rails from the ground just outside the pads to the deck edge, and on up the tank
    xa, xb = 1.62, 1.40
    for y in (-0.24, 0.24):
        ps.append(member(TIMBER, (xa, y, 0.0), (xb, y, WT_DECK + 0.70), 0.09, (0, 1, 0), 3))
    for k in range(11):
        z = 0.32 + 0.32 * k; x = xa + (xb - xa) * z / (WT_DECK + 0.70)
        ps.append(member(TIMBER, (x, -0.26, z), (x, 0.26, z), 0.07, (0, 0, 1), 2))
    for y in (-0.24, 0.24):   # a short iron ladder on up the tank's side to the lid
        ps.append((IRON, (R + 0.03, y - 0.025, T0 + 0.70), (R + 0.09, y + 0.025, T1 + 0.20), None))
    for z in (T0 + 0.95, T0 + 1.30, T0 + 1.65):
        ps.append((IRON, (R + 0.03, -0.25, z - 0.025), (R + 0.11, 0.25, z + 0.025), None))
    # the front (+Y): a down-pipe from the tank's floor to a spout and tap over a plank trough on the ground
    yp = 1.02
    ps += [lathe(IRON, [(1.05, 0.08), (WT_DECK + 0.30, 0.08)], 8, c=(0.35, yp, 0), grain=0),
           (IRON, (0.27, 0.0, WT_DECK + 0.05), (0.43, yp - 0.05, WT_DECK + 0.25), None),            # through the deck into the tank
           (IRON, (0.28, yp - 0.08, 0.98), (0.42, 1.62, 1.12), None),                                 # the spout
           (IRON, (0.30, 1.56, 0.86), (0.40, 1.66, 0.99), None),                                      # its nozzle
           (TIMBER, (0.30, yp + 0.08, 1.20), (0.40, yp + 0.30, 1.28), None),                          # the tap handle
           (IRON, (0.25, yp - 0.12, 2.40), (0.45, yp + 0.12, 2.48), None)]                            # a strap to the girt
    hx, hy, cy, h = 0.72, 0.26, 1.70, 0.46
    ps += [(PLANK, (-hx + 0.35, cy - hy, 0.06), (hx + 0.35, cy - hy + 0.06, h), 'x'), (PLANK, (-hx + 0.35, cy + hy - 0.06, 0.06), (hx + 0.35, cy + hy, h), 'x'),
           (PLANK, (-hx + 0.35, cy - hy + 0.06, 0.06), (-hx + 0.41, cy + hy - 0.06, h - 0.01), 'y'), (PLANK, (hx + 0.29, cy - hy + 0.06, 0.06), (hx + 0.35, cy + hy - 0.06, h - 0.01), 'y'),
           (PLANK, (-hx + 0.41, cy - hy + 0.06, 0.06), (hx + 0.29, cy + hy - 0.06, 0.12), 'x'),
           (WATER, (-hx + 0.41, cy - hy + 0.06, 0.34), (hx + 0.29, cy + hy - 0.06, 0.38), None)]
    for x in (-0.30, 1.00):
        ps.append((TIMBER, (x - 0.07, cy - hy - 0.05, 0.0), (x + 0.07, cy + hy + 0.05, 0.08), 'y'))
        for s in (-1, 1): ps.append((IRON, (x - 0.03, cy + s * hy - 0.012, 0.08), (x + 0.03, cy + s * hy + 0.012, h + 0.012), None))
    return ps

# ---------------------------------------------------------------- the abandoned hamlet's ruins (request cottage_ruin_a)
# A roofless granite croft 7.5 x 5.0: long walls along X (the front, with the doorway and two windows, faces +Y here,
# -Z in glTF), gables at +-X. The -X gable carries the empty chimney and, inside, the old hearth; the front-right
# (+X, +Y) corner has fallen into a rubble spill. Walls are the rubble drawing ('stone'), dressed stones (lintels,
# coping, the hearth) ashlar, the spill on the vegetation family's rock, the weeds on its leaf drawings.
MATS.update({'grass.501': 'vegetation/leaves', 'grass.202': 'ground/verge_grass'})
LEAF_D, LEAF_L, TURF = 'grass.501', BLADE, 'grass.202'
CR_W, CR_D, CR_T = 7.5, 5.0, 0.55        # outside length, depth, wall thickness
CR_E, CR_A = 2.45, 4.75                  # wall head (the gables' eave line) and the gable apex
CR_X, CR_Y = CR_W / 2, CR_D / 2

def cr_jag(seed, n, steps=(-2, -1, -1, 0, 0, 0, 1), q=0.125):
    """Per-column top offsets, in whole courses, held for runs of 1-3 columns: a broken wall head."""
    j = _rnd(seed); out = []
    while len(out) < n:
        d = steps[int(j() * len(steps)) % len(steps)] * q
        out += [d] * (1 + int(j() * 3))
    return out[:n]

def cr_wall(axis, a0, a1, b0, b1, top, holes=(), seed=1, step=0.25, jag=True, mat=STONE, z0=0.0):
    """A rubble wall as columns: along X (axis 'x', depth y in [b0, b1]) or along Y (axis 'y', depth x in [b0, b1]),
    from a0 to a1. top(u) is the head at column centre u; holes: (u0, u1, lo, hi) openings cut from the columns."""
    n = max(1, int(round((a1 - a0) / step))); jg = cr_jag(seed, n) if jag else [0.0] * n; ps = []
    for i in range(n):
        c0, c1 = a0 + i * (a1 - a0) / n, a0 + (i + 1) * (a1 - a0) / n; uc = (c0 + c1) / 2
        t = max(z0 + 0.25, top(uc) + jg[i]); spans = [(z0, t)]
        for u0, u1, lo, hi in holes:
            if u0 < uc < u1: spans = [s for (s0, s1) in spans for s in ((s0, min(s1, lo)), (max(s0, hi), s1)) if s[1] - s[0] > 0.01]
        for s0, s1 in spans:
            ps.append((mat, (c0, b0, s0), (c1, b1, s1), None) if axis == 'x' else (mat, (b0, c0, s0), (b1, c1, s1), None))
    return ps

def cr_block(mat, c, s, yaw=0.0, tilt=0.0):
    """A loose squared stone (a hull, so it can lie turned and tipped): centre c, size s, yaw about Z, tilt about X."""
    cy_, sy_, ct, st = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt); pts = []
    for dx in (-1, 1):
        for dy in (-1, 1):
            for dz in (-1, 1):
                x, y, z = dx * s[0] / 2, dy * s[1] / 2, dz * s[2] / 2
                y, z = y * ct - z * st, y * st + z * ct
                pts.append((c[0] + x * cy_ - y * sy_, c[1] + x * sy_ + y * cy_, c[2] + z))
    return hull(mat, pts)

def cr_spill(seed, cx, cy, rx, ry, h, n, yaw=0.0):
    """A rubble spill: a low mound on the rock drawing with fallen wall stones lying over it."""
    j = _rnd(seed); ca, sa = math.cos(yaw), math.sin(yaw); pts = []
    for f, z in ((1.0, -0.03), (0.72, h * 0.55), (0.35, h * 0.9), (0.08, h)):
        for k in range(9):
            a = 2 * math.pi * (k + 0.3 * j()) / 9; u, v = rx * f * math.cos(a) * (0.85 + 0.3 * j()), ry * f * math.sin(a) * (0.85 + 0.3 * j())
            pts.append((cx + u * ca - v * sa, cy + u * sa + v * ca, z))
    ps = [hull(ROCK, pts)]
    for i in range(n):
        a = 2 * math.pi * j(); d = math.sqrt(j()) * 0.95
        u, v = rx * d * math.cos(a), ry * d * math.sin(a); x, y = cx + u * ca - v * sa, cy + u * sa + v * ca
        sx, sy, sz = 0.30 + 0.25 * j(), 0.22 + 0.15 * j(), 0.16 + 0.10 * j()
        ps.append(cr_block(STONE, (x, y, h * (1 - d * d) * 0.85 + sz * 0.3), (sx, sy, sz), 3.0 * j(), 0.5 * (j() - 0.5)))
    return ps

def cr_weed(mat, seed, x, y, r, h, lean=(0.0, 0.0)):
    """A clump of weeds: one lumpy convex blob r across at its widest, h tall."""
    j = _rnd(seed); pts = []
    for f, z in ((0.65, -0.02), (1.0, h * 0.45), (0.75, h * 0.8), (0.3, h)):
        for k in range(7):
            a = 2 * math.pi * (k + 0.4 * j()) / 7; rr = r * f * (0.75 + 0.4 * j())
            pts.append((x + rr * math.cos(a) + lean[0] * z, y + rr * math.sin(a) + lean[1] * z, z * (0.9 + 0.15 * j()) if z > 0 else z))
    return hull(mat, pts)

def nettles(seed, x, y, s=1.0):
    """Nettles: three tall narrow clumps leaning apart, on the light leaf drawing."""
    j = _rnd(seed)
    return [cr_weed(LEAF_L, seed * 7 + k, x + 0.22 * s * math.cos(a), y + 0.22 * s * math.sin(a), 0.20 * s, (0.70 + 0.25 * j()) * s, (0.10 * math.cos(a), 0.10 * math.sin(a)))
            for k, a in enumerate(2 * math.pi * (i / 3 + 0.2 * j()) for i in range(3))]

def bramble(seed, x, y, rx, h):
    """Bramble: a wide low dark mound and two arching runners off it."""
    j = _rnd(seed); ps = [cr_weed(LEAF_D, seed, x, y, rx, h)]
    for k in range(2):
        a = 2 * math.pi * (k / 2 + 0.3 * j()); ps.append(cr_weed(LEAF_D, seed * 3 + k, x + rx * 0.95 * math.cos(a), y + rx * 0.95 * math.sin(a), rx * 0.45, h * 0.6))
    return ps

def gable_ext(x0, x1, y_cut=None):
    """The gable triangle over the eave line, between x0 and x1; y_cut: where a broken gable's front stops."""
    s = lambda y: CR_A - (CR_A - CR_E) * abs(y) / CR_Y
    poly = [(-CR_Y, CR_E - 0.05), (CR_Y, CR_E - 0.05), (0.0, CR_A)] if y_cut is None else \
           [(-CR_Y, CR_E - 0.05), (y_cut, CR_E - 0.05), (y_cut, s(y_cut)), (0.0, CR_A)]
    ps = [('ext', STONE, poly, x0, x1, 4)]
    for sg in (-1, 1):   # coping stones along each slope, standing 0.05 proud of both faces
        y_end = sg * CR_Y if (y_cut is None or sg < 0) else y_cut
        ps.append(rod(ASHLAR, (y_end + sg * 0.06, s(y_end) + 0.02), (0.0, CR_A + 0.08), 0.16, (x0 - 0.05, x1 + 0.05), plane='y', grain=0))
    return ps

def hearth(x_in, h=1.15):
    """The old hearth on a gable's inner face (x_in, the room on +X): ashlar jambs and lintel round a black firebox."""
    return [('ink', (x_in - 0.05, -0.55, 0.0), (x_in + 0.02, 0.55, h), None),
            (ASHLAR, (x_in - 0.02, -0.80, 0.0), (x_in + 0.24, -0.55, h), None), (ASHLAR, (x_in - 0.02, 0.55, 0.0), (x_in + 0.24, 0.80, h), None),
            (ASHLAR, (x_in - 0.02, -0.90, h), (x_in + 0.30, 0.90, h + 0.26), None),
            (ASHLAR, (x_in, -0.95, 0.0), (x_in + 0.75, 0.95, 0.06), None)]

def lintel(axis, u0, u1, z, face0, face1):
    """A dressed lintel over an opening, 0.2 tall, 0.02 proud of both wall faces."""
    return (ASHLAR, (u0 - 0.12, face0 - 0.02, z), (u1 + 0.12, face1 + 0.02, z + 0.20), None) if axis == 'x' else \
           (ASHLAR, (face0 - 0.02, u0 - 0.12, z), (face1 + 0.02, u1 + 0.12, z + 0.20), None)

FRONT_HOLES = [(-0.50, 0.50, 0.0, 2.15), (-2.50, -1.75, 1.00, 2.00), (1.25, 2.00, 1.00, 2.00)]
def cottage_ruin():
    X, Y, T, E = CR_X, CR_Y, CR_T, CR_E
    fall = lambda u, u0, u1, z1: E if u < u0 else E + (z1 - E) * min(1.0, (u - u0) / (u1 - u0))   # a head falling away to z1
    ps = []
    # front: doorway and two windows; past the right window the corner is down to 0.45
    ps += cr_wall('x', -X, X, Y - T, Y, lambda u: fall(u, 2.0, X, 0.45), FRONT_HOLES, seed=21)
    ps += [lintel('x', u0, u1, hi - 0.20, Y - T, Y) for u0, u1, lo, hi in FRONT_HOLES]
    ps += [(ASHLAR, (-0.62, Y - T - 0.10, 0.0), (0.62, Y + 0.12, 0.08), None)]                     # door sill stone
    # back: one small window
    ps += cr_wall('x', -X, X, -Y, -Y + T, lambda u: E - (0.375 if -1.6 < u < -0.4 else 0.0), [(0.75, 1.25, 1.10, 1.70)], seed=22)
    ps.append(lintel('x', 0.75, 1.25, 1.55, -Y, -Y + T))
    # gables between the long walls; the +X gable's front end has fallen with the corner
    ps += cr_wall('y', -Y + T, Y - T, -X, -X + T, lambda u: E, seed=23, jag=False)
    ps += cr_wall('y', -Y + T, Y - T, X - T, X, lambda u: fall(u, 0.9, Y - T, 0.55), seed=24, jag=False)
    ps += gable_ext(-X, -X + T) + gable_ext(X - T, X, y_cut=0.6)
    # the empty chimney on the -X gable's apex, and the hearth below it inside
    ps += [(STONE, (-X - 0.03, -0.42, CR_A - 0.70), (-X + 0.72, 0.42, 5.38), None),
           (ASHLAR, (-X - 0.09, -0.48, 5.38), (-X + 0.78, 0.48, 5.50), None),
           ('ink', (-X + 0.14, -0.20, 5.50), (-X + 0.55, 0.20, 5.515), None)]
    ps += hearth(-X + T)
    # the fallen corner: a spill out over the ground and in onto the floor
    ps += cr_spill(31, X - 0.55, Y - 0.35, 1.45, 1.05, 0.62, 12, yaw=-0.6)
    ps += cr_spill(32, X - 1.70, Y - 1.30, 0.80, 0.60, 0.30, 4)
    # nettles and bramble inside, a little outside the walls
    ps += nettles(41, -2.40, 1.10) + nettles(42, 1.20, -1.30, 0.9) + nettles(43, -0.30, 0.30, 0.8)
    ps += bramble(44, 2.10, 0.20, 0.60, 0.55) + bramble(45, -1.40, -1.40, 0.50, 0.45) + bramble(46, -X - 0.30, -1.70, 0.45, 0.40)
    ps += nettles(47, X + 0.35, -1.20, 0.8)
    return ps

def cottage_ruin_three():
    """b: the back and both end walls only, broken lower; no gables. The front is a footing course in the grass."""
    X, Y, T, E = CR_X, CR_Y, CR_T, CR_E
    ps = cr_wall('x', -X, X, -Y, -Y + T, lambda u: 1.95 - (0.6 if 0.6 < u < 2.1 else 0.0) - 0.4 * max(0.0, u - 2.4), [(-1.25, -0.75, 1.05, 1.65)], seed=51)
    ps.append(lintel('x', -1.25, -0.75, 1.50, -Y, -Y + T))
    ps += cr_wall('y', -Y + T, Y, -X, -X + T, lambda u: 2.05 - 0.9 * max(0.0, u - 0.8), seed=52)                 # -X end, with the hearth
    ps += cr_wall('y', -Y + T, Y, X - T, X, lambda u: 1.60 - 0.75 * max(0.0, u + 0.4), seed=53)                   # +X end, falling to the front
    ps += hearth(-X + T, 1.05)
    ps += cr_wall('x', -X + T, X - T, Y - T, Y, lambda u: 0.30, [(-0.5, 0.5, 0.0, 0.5), (1.8, 2.6, 0.0, 0.5)], seed=54)   # the front's footing
    ps += cr_spill(61, 1.30, Y + 0.10, 1.40, 0.70, 0.40, 9, yaw=0.1) + cr_spill(62, -2.30, Y + 0.20, 0.90, 0.55, 0.30, 5)
    ps += nettles(71, -2.20, 0.40) + nettles(72, 1.60, -1.20, 0.9) + bramble(73, 0.40, -0.60, 0.65, 0.55) + bramble(74, X - 1.10, 1.40, 0.50, 0.45)
    ps += nettles(75, -X - 0.30, 1.40, 0.8)
    return ps

def cottage_ruin_low():
    """c: the footprint only, walls knee-high and grassed over, turf inside."""
    X, Y, T = CR_X, CR_Y, CR_T
    ps = cr_wall('x', -X, X, Y - T, Y, lambda u: 0.50, [(-0.5, 0.5, 0.0, 0.5)], seed=81)
    ps += cr_wall('x', -X, X, -Y, -Y + T, lambda u: 0.55, seed=82)
    ps += cr_wall('y', -Y + T, Y - T, -X, -X + T, lambda u: 0.60, seed=83) + cr_wall('y', -Y + T, Y - T, X - T, X, lambda u: 0.45, seed=84)
    # turf over the wall heads (a rounded cap per run, left open at the doorway) and over the floor
    for x0, x1, y0, y1, z in ((-X - 0.04, -0.55, Y - T - 0.04, Y + 0.04, 0.42), (0.55, X + 0.04, Y - T - 0.04, Y + 0.04, 0.38),
                              (-X - 0.04, X + 0.04, -Y - 0.04, -Y + T + 0.04, 0.46), (-X - 0.04, -X + T + 0.04, -Y, Y, 0.50), (X - T - 0.04, X + 0.04, -Y, Y, 0.36)):
        ps.append(hull(TURF, [(x, y, zz) for x in (x0, x1) for y in (y0, y1) for zz in (z - 0.10,)] +
                             [(x, y, z + 0.14) for x in (x0 + 0.10, x1 - 0.10) for y in (y0 + 0.12, y1 - 0.12)]))
    ps.append(hull(TURF, [(x, y, -0.02) for x in (-X + T, X - T) for y in (-Y + T, Y - T)] + [(x, y, 0.10) for x in (-X + T + 0.3, X - T - 0.3) for y in (-Y + T + 0.3, Y - T - 0.3)]))
    ps += cr_spill(91, 2.80, -Y - 0.25, 0.70, 0.45, 0.28, 4) + cr_spill(92, -X - 0.20, 0.8, 0.45, 0.70, 0.25, 3)
    ps += nettles(93, 2.60, 1.20, 0.7) + bramble(94, -2.40, -1.20, 0.55, 0.45) + nettles(95, -X - 0.35, -1.60, 0.7)
    return ps

# ---------------------------------------------------------------- the hamlet's standing gable ends (request cottage_ruin_gable_a)
# A freestanding ruined gable wall along X, 0.6 thick (faces at y -0.30 and +0.30; the front, +Y, is -Z in glTF), built as
# cottage_ruin_a's walls are: rubble columns 0.125 wide with a broken head. Round-arched openings are cut column by
# column and ringed with dressed voussoirs through the wall; grass and heather grow along the wall head.
MATS.update({'purple.502': 'vegetation/heather'})   # the vegetation family's drawing, under its own key
HEATHER = 'purple.502'
GR_T = 0.30   # half the wall's thickness

def gr_heads(a0, a1, top, seed, step=0.125, jag=True):
    """The wall head per column, as cr_wall makes it (same jag), so weeds can sit on it: [(c0, c1, z)]."""
    n = max(1, int(round((a1 - a0) / step))); jg = cr_jag(seed, n) if jag else [0.0] * n
    return [(a0 + i * (a1 - a0) / n, a0 + (i + 1) * (a1 - a0) / n, max(0.25, top(a0 + (i + 0.5) * (a1 - a0) / n) + jg[i])) for i in range(n)]

def gr_arch_holes(axis, cx, w, sill, h, a0, a1, step=0.125):
    """A round-headed opening w wide, its crown h over the sill, as per-column holes for cr_wall: each column is cut
    up to the arc's highest point over it, so no stone hangs into the opening (the voussoirs cover the steps)."""
    r = w / 2; holes = []
    n = int(round((a1 - a0) / step))
    for i in range(n):
        c0, c1 = a0 + i * step, a0 + (i + 1) * step
        if c1 <= cx - r + 1e-6 or c0 >= cx + r - 1e-6: continue
        d = 0.0 if c0 < cx < c1 else min(abs(c0 - cx), abs(c1 - cx))
        holes.append((c0, c1, sill, sill + h - r + math.sqrt(max(0.0, r * r - d * d))))
    return holes

def gr_voussoirs(axis, cx, w, sill, h, f0, f1, n=7, ring=0.22):
    """The arch ring: n wedge stones from springing to springing, 0.02 proud of both faces (f0, f1). On the rubble
    drawing, not ashlar: the ashlar drawing is a step darker and ringed the hole in a dark band that read as a bigger hole."""
    r = w / 2; zc = sill + h - r; ps = []
    for k in range(n):
        a0, a1 = math.pi * (k + 0.04) / n, math.pi * (k + 0.96) / n; pts = []
        for a in (a0, a1):
            for rr in (r, r + ring):
                u, z = cx + rr * math.cos(a), zc + rr * math.sin(a)
                for f in (f0 - 0.02, f1 + 0.02):
                    pts.append((u, f, z) if axis == 'x' else (f, u, z))
        ps.append(hull(STONE, pts))
    for sg in (-1, 1):   # impost stones at the springing
        u0, u1 = (cx + sg * r, cx + sg * (r + ring + 0.04)); u0, u1 = min(u0, u1), max(u0, u1)
        ps.append((STONE, (u0, f0 - 0.03, zc - 0.16), (u1, f1 + 0.03, zc), None) if axis == 'x' else (STONE, (f0 - 0.03, u0, zc - 0.16), (f1 + 0.03, u1, zc), None))
    return ps

def gr_lift(h, z):
    """A hull raised by z (cr_weed builds from the ground)."""
    return (h[0], h[1], [(x, y, zz + z) for x, y, zz in h[2]], h[3])

def gr_head_growth(heads, axis, f0, f1, seed, every=3, heather=0.45):
    """Grass and heather along a wall head: a tuft on every few columns, sat on that column's top."""
    j = _rnd(seed); ps = []; fm = (f0 + f1) / 2
    for i in range(0, len(heads), every):
        c0, c1, z = heads[min(len(heads) - 1, i + int(j() * every))]
        u = (c0 + c1) / 2; v = fm + (j() - 0.5) * 0.25
        x, y = (u, v) if axis == 'x' else (v, u)
        if j() < heather:
            ps.append(gr_lift(cr_weed(HEATHER, seed * 11 + i, x, y, 0.24 + 0.08 * j(), 0.24 + 0.10 * j()), z - 0.06))
        else:
            ps.append(gr_lift(cr_weed(TURF if j() < 0.5 else BLADE, seed * 13 + i, x, y, 0.20 + 0.06 * j(), 0.28 + 0.14 * j()), z - 0.06))
    return ps

def gable_end_ruin():
    """a: the gable end, 5.0 long, eaves at 2.4 and the apex to 4.45, its right slope broken away."""
    X, E, A = 2.5, 2.4, 4.45
    slope = lambda u: E + (A - E) * max(0.0, 1.0 - abs(u) / X)
    # the head: the left slope stands near whole; right of the apex a V-shaped bite, then the slope ragged
    top = lambda u: slope(u) - (0.0 if u < 0.25 else 0.85 * max(0.0, 1.0 - abs(u - 0.95) / 0.75) + 0.20)
    door = gr_arch_holes('x', -0.75, 1.0, 0.0, 2.05, -X, X)
    win = gr_arch_holes('x', 1.25, 0.5, 2.25, 0.75, -X, X)
    ps = cr_wall('x', -X, X, -GR_T, GR_T, top, door + win, seed=301, step=0.125)
    ps += gr_voussoirs('x', -0.75, 1.0, 0.0, 2.05, -GR_T, GR_T) + gr_voussoirs('x', 1.25, 0.5, 2.25, 0.75, -GR_T, GR_T, n=5, ring=0.16)
    ps += [(ASHLAR, (1.0 - 0.04, -GR_T - 0.04, 2.17), (1.5 + 0.04, GR_T + 0.04, 2.25), None)]   # the window's sill
    ps += [(ASHLAR, (-1.37, -GR_T - 0.10, 0.0), (-0.13, GR_T + 0.10, 0.07), None)]                # the door's step stone
    # a kneeler and two coping stones left on the left slope; the side walls' tie-ins as ragged stubs at the ends
    s = lambda u: slope(u) + 0.02
    ps.append((ASHLAR, (-X - 0.05, -GR_T - 0.05, E - 0.18), (-X + 0.55, GR_T + 0.05, E + 0.05), None))
    ps.append(rod(ASHLAR, (-X + 0.45, s(-X + 0.45) - 0.02), (-1.20, s(-1.20)), 0.16, (-GR_T - 0.05, GR_T + 0.05), plane='x', grain=0))
    ps += cr_wall('y', GR_T, GR_T + 0.35, -X, -X + 0.55, lambda u: 1.35, seed=302, step=0.125) + cr_wall('y', -GR_T - 0.30, -GR_T, X - 0.55, X, lambda u: 0.95, seed=303, step=0.125)
    # rubble fallen off the broken slope, front and back, and a few stones in the grass
    ps += cr_spill(311, 1.55, GR_T + 0.30, 0.95, 0.38, 0.34, 6, yaw=0.1) + cr_spill(312, -1.70, -GR_T - 0.25, 0.70, 0.30, 0.24, 4)
    ps += [cr_block(STONE, (2.10, -GR_T - 0.55, 0.08), (0.34, 0.24, 0.18), 0.6, 0.2), cr_block(STONE, (0.35, GR_T + 0.45, 0.07), (0.30, 0.22, 0.16), 2.1, -0.15)]
    # grass and heather on the wall head and at the foot
    ps += gr_head_growth(gr_heads(-X, X, top, 301), 'x', -GR_T, GR_T, 321, every=2)
    ps += [cr_weed(HEATHER, 331, -2.15, GR_T + 0.35, 0.40, 0.45), cr_weed(HEATHER, 332, 0.75, -GR_T - 0.40, 0.45, 0.42),
           cr_weed(TURF, 333, 2.55, GR_T + 0.10, 0.30, 0.35)] + nettles(334, -0.10, -GR_T - 0.40, 0.7)
    return ps

def gable_arch_ruin():
    """b: lower, only the arched doorway standing: 2.5 of wall to about 2.9, falling away either side."""
    X = 1.25
    top = lambda u: 2.85 - 0.9 * max(0.0, abs(u + 0.1) - 0.55)
    door = gr_arch_holes('x', 0.0, 1.0, 0.0, 2.05, -X, X)
    ps = cr_wall('x', -X, X, -GR_T, GR_T, top, door, seed=341, step=0.125)
    ps += gr_voussoirs('x', 0.0, 1.0, 0.0, 2.05, -GR_T, GR_T)
    ps += [(ASHLAR, (-0.62, -GR_T - 0.10, 0.0), (0.62, GR_T + 0.10, 0.07), None)]
    ps += cr_wall('x', X, X + 0.75, -GR_T, GR_T - 0.05, lambda u: 0.45, seed=342, step=0.125)   # the wall's footing running on, broken low
    ps += cr_spill(351, 1.05, GR_T + 0.30, 0.80, 0.35, 0.30, 5) + cr_spill(352, -1.15, -GR_T - 0.25, 0.60, 0.30, 0.22, 3)
    ps += gr_head_growth(gr_heads(-X, X, top, 341), 'x', -GR_T, GR_T, 361, every=2)
    ps += [cr_weed(HEATHER, 371, -1.35, GR_T + 0.30, 0.40, 0.42), cr_weed(TURF, 372, 1.70, -GR_T - 0.10, 0.28, 0.30)]
    return ps

def gable_corner_ruin():
    """c: a corner: a front wall along X (with an arched window) meeting a side wall along Y at the -X end."""
    T2 = 2 * GR_T
    # front wall, its outer face at y = +0.30 (as a and b); 3.0 long from the corner at x -1.5
    topf = lambda u: 3.25 - 0.95 * max(0.0, u - 0.1)
    win = gr_arch_holes('x', -0.25, 0.625, 1.10, 1.05, -1.5, 1.5)
    ps = cr_wall('x', -1.5, 1.5, -GR_T, GR_T, topf, win, seed=381, step=0.125)
    ps += gr_voussoirs('x', -0.25, 0.625, 1.10, 1.05, -GR_T, GR_T, n=5, ring=0.18)
    ps += [(ASHLAR, (-0.62, -GR_T - 0.05, 1.02), (0.12, GR_T + 0.05, 1.10), None)]
    # the side wall back from the corner along -Y, 2.2 long, stepping down
    tops = lambda u: 3.0 - 0.8 * max(0.0, -u - 0.9)
    ps += cr_wall('y', -2.5, -GR_T, -1.5, -1.5 + T2, tops, seed=382, step=0.125)
    # quoins: big stones up the corner, long and short in turn, proud of both faces (rubble: ashlar made a dark ladder)
    for k in range(9):
        z = 0.1 + k * 0.34; lx, ly = (0.45, 0.25) if k % 2 == 0 else (0.25, 0.45)
        ps.append((STONE, (-1.54, GR_T - ly, z), (-1.5 + lx, GR_T + 0.04, z + 0.26), None))
    ps += cr_spill(391, 1.20, GR_T + 0.35, 0.80, 0.40, 0.30, 5) + cr_spill(392, -1.0, -2.30, 0.55, 0.50, 0.25, 3)
    ps += gr_head_growth(gr_heads(-1.5, 1.5, topf, 381), 'x', -GR_T, GR_T, 401)
    ps += gr_head_growth(gr_heads(-2.5, -GR_T, tops, 382), 'y', -1.5, -1.5 + T2, 402)
    ps += [cr_weed(HEATHER, 411, -0.6, -0.9, 0.55, 0.45), cr_weed(HEATHER, 412, 1.1, -GR_T - 0.35, 0.40, 0.40)] + nettles(413, -1.95, 0.6, 0.7)
    return ps

# The net loft beside it: a two-storey timber frame 5.0 x 3.5 on stone pads, its boards mostly gone. Long sides along X;
# the front (+Y) has the loading door's frame upstairs.
NL_X, NL_Y, NL_F, NL_P = 2.40, 1.65, 2.40, 4.50   # post lines, floor beam, wall plate
def net_loft_ruin():
    ps = []
    posts = [(x, y) for x in (-NL_X, 0.0, NL_X) for y in (-NL_Y, NL_Y)]
    for x, y in posts:
        ps.append((ASHLAR, (x - 0.22, y - 0.22, 0.0), (x + 0.22, y + 0.22, 0.16), None))
        top = 3.10 if (x, y) == (0.0, NL_Y) else NL_P                                                 # the front middle post broken off
        ps.append((TIMBER, (x - 0.10, y - 0.10, 0.16), (x + 0.10, y + 0.10, top), 'z'))
    ps.append(hull(TIMBER, [(-0.10, NL_Y - 0.10, 3.10), (0.10, NL_Y - 0.10, 3.22), (-0.10, NL_Y + 0.10, 3.10), (0.10, NL_Y + 0.10, 3.22)] +
                           [(x, y, 3.0) for x in (-0.10, 0.10) for y in (NL_Y - 0.10, NL_Y + 0.10)]))   # its splintered head
    for y in (-NL_Y, NL_Y):    # floor beams and wall plates along both sides
        ps += [(TIMBER, (-NL_X - 0.20, y - 0.11, NL_F - 0.10), (NL_X + 0.20, y + 0.11, NL_F + 0.12), 'x'),
               (TIMBER, (-NL_X - 0.20, y - 0.11, NL_P - 0.02), (NL_X + 0.20, y + 0.11, NL_P + 0.16), 'x')]
    for x in (-NL_X, NL_X):    # cross beams at the ends
        ps += [(TIMBER, (x - 0.11, -NL_Y - 0.20, NL_F - 0.10), (x + 0.11, NL_Y + 0.20, NL_F + 0.10), 'y'),
               (TIMBER, (x - 0.11, -NL_Y - 0.20, NL_P - 0.02), (x + 0.11, NL_Y + 0.20, NL_P + 0.14), 'y')]
    for x in (-1.60, -0.80, 0.0, 1.60):    # joists (two missing), and floor boards left only at the -X end
        ps.append((TIMBER, (x - 0.07, -NL_Y, NL_F + 0.12), (x + 0.07, NL_Y, NL_F + 0.26), 'y'))
    ps.append((PLANK, (-NL_X - 0.10, -NL_Y + 0.12, NL_F + 0.26), (-1.05, NL_Y - 0.12, NL_F + 0.32), 'x'))
    ps.append(cr_block(PLANK, (-0.60, 0.40, NL_F + 0.30), (0.95, 0.22, 0.04), 0.25, 0.0))
    # knee braces under the floor beams, and a raking brace on each end
    for x, y in posts:
        if x == 0.0: continue
        sx = -1 if x > 0 else 1
        ps.append(member(TIMBER, (x + sx * 0.08, y, NL_F - 0.75), (x + sx * 0.75, y, NL_F - 0.08), 0.12, (0, 1, 0)))
    for x in (-NL_X, NL_X):
        ps.append(member(TIMBER, (x, -NL_Y + 0.10, 0.25), (x, NL_Y - 0.10, NL_F - 0.12), 0.12, (1, 0, 0)))
    # the roof: two rafter pairs and a broken ridge
    RZ = NL_P + 0.14 + (NL_Y + 0.25) * math.tan(math.radians(40))
    for x in (-NL_X, -0.80):
        for sy in (-1, 1): ps.append(member(TIMBER, (x, sy * (NL_Y + 0.25), NL_P + 0.10), (x, 0.0, RZ), 0.13, (1, 0, 0)))
        ps.append(member(TIMBER, (x, -0.95, NL_P + 0.10 + 0.70 * math.tan(math.radians(40))), (x, 0.95, NL_P + 0.10 + 0.70 * math.tan(math.radians(40))), 0.10, (1, 0, 0)))   # collar
    ps.append(member(TIMBER, (-NL_X - 0.15, 0.0, RZ - 0.06), (0.10, 0.0, RZ - 0.20), 0.14, (0, 1, 0)))
    ps.append(member(TIMBER, (NL_X, NL_Y + 0.25, NL_P + 0.10), (NL_X - 0.35, 0.45, NL_P + 0.95), 0.13, (1, 0, 0)))   # a rafter stub on the +X end
    # boards: a few still nailed up on the upper back wall, the rest hanging off their top nail or leaning below
    for x0 in (-2.30, -2.06, -1.82, 0.55, 0.79):
        ps.append((TAR, (x0, -NL_Y - 0.15, NL_F + 0.20), (x0 + 0.22, -NL_Y - 0.11, NL_P - 0.05), 'z'))
    def hang(x, y, z, L, a, face):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        return rod(TAR, (x, z), (x + sa * L, z - ca * L), 0.22, (y, y + face * 0.04), plane='x', grain=3)
    ps += [hang(-1.20, NL_Y + 0.11, NL_P - 0.05, 1.90, 14, 1), hang(1.45, NL_Y + 0.11, NL_P - 0.05, 1.60, -20, 1), hang(1.85, NL_Y + 0.11, NL_P - 0.05, 2.00, 6, 1),
           hang(-0.20, -NL_Y - 0.15, NL_P - 0.05, 1.70, -12, -1), hang(1.70, -NL_Y - 0.15, NL_F - 0.15, 1.50, 18, -1)]
    ps += [cr_block(TAR, (2.75, 0.30, 0.80), (0.22, 0.04, 1.70), 0.0, 0.0)]
    ps[-1] = hull(TAR, [(2.62 + dx, 0.20 + dy, 0.0) for dx in (0.0, 0.22) for dy in (0.0, 0.04)] + [(2.95 + dx, 0.20 + dy, 1.75) for dx in (0.0, 0.22) for dy in (0.0, 0.04)])   # leaning on the +X end
    ps += [cr_block(TAR, (-0.90, 2.25, 0.03), (1.80, 0.22, 0.04), 0.35, 0.0), cr_block(TAR, (-0.70, 2.40, 0.07), (1.60, 0.22, 0.04), 0.15, 0.0)]   # fallen on the ground
    # a scrap of net hung over the floor beam at the front
    for x0, x1, d0, d1 in ((0.45, 0.95, 0.95, 0.75), (0.95, 1.45, 0.60, 1.05)):
        ps.append(hull(SACK_NET, [(x, NL_Y + 0.12 + dy, NL_F + 0.12) for x in (x0, x1) for dy in (0.0, 0.03)] +
                                 [(x, NL_Y + 0.14 + dy, NL_F - d) for x, d in ((x0 + 0.04, d0), (x1 - 0.04, d1)) for dy in (0.0, 0.03)]))
    ps += nettles(101, -1.60, -0.60, 0.8) + nettles(102, 1.80, 1.00, 0.7) + bramble(103, NL_X + 0.40, -1.20, 0.45, 0.40)
    return ps
SACK_NET = 'dirt.301'

# ---------------------------------------------------------------- churchyard variety (request grave_variety_a)
# For an old island chapel's yard, beside headstone_a..c: a slate headstone sunk and tipped, a weathered timber
# cross, a turfed grave mound in a kerb of stones, and the yard's yew. Fronts (the inscribed face) face +Y here.
MATS.update({'pine.601': 'vegetation/ivy', 'wood.602': 'vegetation/bark'})
SLATE, YEW, YEW_BARK, SOD = 'steel.602', 'pine.601', 'wood.602', MOSS

def tip(pts, back, side, sink=0.0):
    """Turn points about the origin: back (degrees) tips the top toward -Y, side toward +X; then sink them."""
    b, s = math.radians(back), math.radians(side); out = []
    for x, y, z in pts:
        y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)
        x, z = x * math.cos(s) + z * math.sin(s), -x * math.sin(s) + z * math.cos(s)
        out.append((x, y, z - sink))
    return out

def grave_slate():
    """a: a thin slate headstone with a shouldered top, sunk 0.25 and tipped back and over, grass at its foot."""
    W, T, H = 0.30, 0.045, 1.05
    outline = [(-W, 0.0), (W, 0.0), (W, H - 0.16), (W - 0.06, H - 0.10), (0.12, H - 0.02), (0.0, H), (-0.12, H - 0.02), (-W + 0.06, H - 0.10), (-W, H - 0.16)]
    ps = [hull(SLATE, tip([(x, y, z) for x, z in outline for y in (-T, T)], 12, 7, 0.25), 3)]
    ps.append(hull(SLATE, tip([(x * 0.78, y, z * 0.85 + 0.12) for x, z in outline[:3] for y in (T, T + 0.012)] +
                              [(x * 0.78, y, H - 0.30) for x in (-W, W) for y in (T, T + 0.012)], 12, 7, 0.25), 3))   # a sunk panel's raised border
    ps += [hull(SOD, [(x * 0.42, y * 0.26, -0.03) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, 1.3), (1.3, 0))] +
                      [(x * 0.30, y * 0.16, 0.05) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])]   # the sod heaved round its foot
    ps += foot(151, [(-0.28, 0.12, 0.05), (0.30, -0.05, 0.05), (0.10, 0.22, 0.12)])
    return ps

def grave_cross():
    """b: a weathered timber cross, leaning, its arm sagged on one side, in a little heap of stones."""
    T = 0.055
    def stick(a, b, w=T):
        (ax, az), (bx, bz) = a, b; L = math.hypot(bx - ax, bz - az); nx, nz = -(bz - az) / L * w, (bx - ax) / L * w
        return [(x + sx * nx, y, z + sx * nz) for x, z in (a, b) for sx in (-1, 1) for y in (-w, w)]
    ps = [hull(TIMBER, tip(stick((0.0, -0.10), (0.0, 1.20)), 5, -6), 3),
          hull(TIMBER, tip([(x, y + 0.06, z) for x, y, z in stick((-0.34, 0.86), (0.34, 0.80), 0.050)], 5, -6), 1),
          hull(TIMBER, tip(stick((0.0, 0.98), (0.0, 1.12), 0.07), 5, -6), 3)]   # a cap over the joint
    ps += [cr_block(STONE, (x, y, 0.06), (sx, sy, 0.14), yaw, tl) for x, y, sx, sy, yaw, tl in
           ((0.18, 0.08, 0.20, 0.16, 0.4, 0.1), (-0.16, 0.10, 0.18, 0.15, -0.3, 0.0), (0.04, -0.17, 0.22, 0.14, 0.9, -0.1), (-0.10, -0.10, 0.14, 0.12, 0.2, 0.2))]
    ps += foot(152, [(0.26, -0.14, 0.05), (-0.25, 0.22, 0.05)])
    return ps

def grave_mound():
    """c: a turfed mound 0.8 x 1.8 in a kerb of rough stones, a rough head-stone at its head (+Y)."""
    j = _rnd(153)
    ps = [hull(SOD, [(sx * 0.32, sy * 0.78, -0.02) for sx in (-1, 1) for sy in (-1, 1)] +
                     [(sx * 0.22, sy * 0.62, 0.20) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, sy * 0.55, 0.26) for sy in (-1, 1)])]
    for k in range(18):   # the kerb: rough stones round the edge, a gap where one has sunk
        t = k / 18
        if k == 11: continue
        per = t * 5.0
        if per < 0.8: x, y, yaw = -0.40 + per, -0.86, 0.0
        elif per < 2.5: x, y, yaw = 0.40, -0.86 + (per - 0.8) / 1.7 * 1.72, math.pi / 2
        elif per < 3.3: x, y, yaw = 0.40 - (per - 2.5), 0.86, 0.0
        else: x, y, yaw = -0.40, 0.86 - (per - 3.3) / 1.7 * 1.72, math.pi / 2
        ps.append(cr_block(ROCK, (x, y, 0.03 + 0.03 * j()), (0.22 + 0.06 * j(), 0.13, 0.10 + 0.05 * j()), yaw + 0.3 * (j() - 0.5), 0.2 * (j() - 0.5)))
    m = Menhir(0.34, 0.16, 0.62, 154, top=0.06, lean=0.04, taper=0.85)
    ps.append(hull(ROCK, [(x, y + 0.98, z) for x, y, z in m.pts]))
    ps += foot(155, [(0.30, 1.04, 0.05), (-0.46, -0.50, 0.05), (0.48, 0.30, 0.05)])
    return ps

def grave_yew():
    """d: the churchyard yew: a short, thick, fluted bole that splits into three limbs, under a broad dark crown
    of heaped clumps that hangs low on the back and sides and lifts at the front (+Y) to show the trunk."""
    j = _rnd(156); ps = []
    for k in range(5):   # the bole: five fused stems, flaring into roots
        a = 2 * math.pi * (k + 0.2 * j()) / 5; ox, oy = 0.14 * math.cos(a), 0.14 * math.sin(a)
        ps.append(lathe(YEW_BARK, [(-0.05, 0.24), (0.25, 0.18), (0.9, 0.15), (1.5, 0.13)], 7, c=(ox, oy, 0), lean=(0.10 * math.cos(a), 0.10 * math.sin(a)), grain=3))
    for a, out, top in ((0.6, 1.20, 2.60), (2.6, 1.10, 2.80), (4.5, 1.30, 2.40)):
        bx, by = 0.25 * math.cos(a), 0.25 * math.sin(a); tx, ty = out * math.cos(a), out * math.sin(a)
        ps.append(hull(YEW_BARK, [(bx + dx, by + dy, 1.30) for dx, dy in ((0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15))] +
                                 [(tx + dx, ty + dy, top) for dx, dy in ((0.09, 0), (-0.09, 0), (0, 0.09), (0, -0.09))]))
    # the crown: heaped lumpy clumps. Low skirt round the back and sides, lifted at the front (+Y)
    clumps = [(0.0, -0.10, 2.95, 1.60, 0.95), (-1.25, -0.50, 2.40, 1.15, 0.85), (1.20, -0.65, 2.35, 1.20, 0.85), (0.20, -1.35, 2.15, 1.15, 0.85),
              (-1.45, 0.60, 2.25, 0.95, 0.75), (1.50, 0.45, 2.30, 0.95, 0.75), (0.05, 1.00, 2.85, 1.05, 0.70), (-0.30, 0.05, 3.55, 1.05, 0.50),
              (-1.70, -1.00, 1.55, 0.75, 0.70), (1.65, -1.10, 1.50, 0.75, 0.65), (-0.40, -1.65, 1.45, 0.85, 0.60), (0.85, -0.35, 3.40, 0.85, 0.45)]
    for i, (cx, cy, cz, r, hh) in enumerate(clumps):
        pts = []
        for f, z in ((0.55, -0.85), (0.92, -0.45), (1.0, 0.0), (0.85, 0.45), (0.45, 0.85)):
            for k in range(9):
                a = 2 * math.pi * (k + 0.4 * j()) / 9; rr = r * f * (0.82 + 0.3 * j())
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + z * hh * (0.9 + 0.2 * j())))
        ps.append(hull(YEW, pts))   # each clump's underside is flat-ish: a yew's layered, hanging sprays
    ps += foot(157, [(0.55, 0.62, 0.14), (-0.40, 0.70, 0.05), (0.75, 0.30, 0.05), (-0.62, 0.35, 0.05)])
    return ps

# ---------------------------------------------------------------- the island chapel's end caps (requests chapel_gable_front_rubble_a, chapel_gable_back_rubble_a)
# A chapel end wall for the 7.5-span rubble nave (houses wall_rubble_* under roof_gable40_s75_strip, 40° slate), from the
# ground: the 5.0 of wall between the two wall_corner_out_rubble_a pieces (the two bays the end had), and over the wall
# top the full 7.5 gable carried up past the slates as a parapet, granite kneelers at its feet and coping stones laid up
# both rakes. Behind the parapet the last 1.25 of the slate roof, as roof_gable40_s75_end carried it, so the piece
# replaces gable_rubble_s75_a plus the bays under it and the strips run on as before. The wall runs along X, its outer
# face at y = 0 facing +Y (-Z in glTF), the body 0.30 behind it; the nave is behind, in -Y. Roles as the houses' rubble
# set: body and face stones 'stone' (rubble in stone_slate), slates 'roof', the door 'wood.001'; dressed stones are the
# houses' granite ('stone.216', ground's own key and drawing), outlined by an ink joint as the houses do it.
MATS['stone.216'] = 'ground/granite_block'; TILE_FOR['stone.216'] = 2.5
CG_GR = 'stone.216'
CG_GT = STOREY_GROUND - 0.01                      # the wall top, 1 cm under the wall-top plane (as the rubble bays)
CG_TP = math.tan(math.radians(ROOF_PITCH))
CG_TS = 0.16 / math.cos(math.radians(ROOF_PITCH))  # the slate slab, measured vertically
CG_D2, CG_OV, CG_LIFT = 3.75, 0.45, ROOF_LIFT
CG_T = 0.30                                       # wall thickness
def cg_under(x): return STOREY_GROUND + CG_LIFT + (CG_D2 - abs(x)) * CG_TP     # slate underside over the span (houses' roof())
def cg_roof(x): return cg_under(x) + CG_TS                                      # slate top
CG_PAR = 0.18                                     # parapet: its rubble head stands this far over the slates
def cg_head(x): return cg_roof(x) + CG_PAR

def cg_rim(p, face=0.0):
    """A dressed granite stone on the outer face with its ink joint a texel round it (houses rim())."""
    a, b = p[1], p[2]
    return [(p[0], (a[0], a[1], a[2] + (0.012 if a[2] > 0 else 0.0)), (b[0], b[1], b[2] - 0.012), None),
            ('ink', (a[0] - 0.03, face - 0.02, max(0.0, a[2] - 0.03)), (b[0] + 0.03, face + 0.01, b[2] + 0.03), None)]

def cg_inside(x, z, m=0.12):
    """Is (x, z) on the end wall's face: the 5.0 between the corners below the wall top, the gable over it."""
    if z < CG_GT: return abs(x) < 2.5 - m
    return abs(x) < CG_D2 - m and z < cg_head(x) - m - 0.10

def cg_face(seed, holes):
    """Fieldstones on the outer face, as the rubble bays' rub_face: a footing of big flat stones 0.05 proud along the
    5.0, then staggered rows of single stones 0.03 proud up the wall and into the gable, clear of the holes
    [(x0, x1, z0, z1)] and of the edges, and a long granite through-stone here and there."""
    rng = random.Random(seed); P = []
    x = -2.5
    while x < 2.45:
        w = rng.uniform(0.34, 0.62); xb = 2.5 if 2.5 - (x + w) < 0.25 else x + w
        if not any(hx0 - 0.02 < (x + xb) / 2 < hx1 + 0.02 and hz0 < 0.30 for hx0, hx1, hz0, hz1 in holes):
            P.append((STONE, (x + 0.01, -CG_T, 0.0), (xb - 0.01, 0.05, rng.choice((0.24, 0.28, 0.30, 0.34))), None))
        x = xb
    z, row = 0.62, 0
    while z < 7.0:
        x = -3.7 + rng.uniform(0.0, 0.9) + (0.45 if row % 2 else 0.0)
        while x < 3.7:
            w, h = rng.uniform(0.26, 0.46), rng.choice((0.16, 0.19, 0.22)); zz = z + rng.uniform(-0.08, 0.08)
            ok = all(cg_inside(xx, zv) for xx in (x, x + w) for zv in (zz, zz + h))
            ok = ok and not any(x < hx1 + 0.14 and x + w > hx0 - 0.14 and zz < hz1 + 0.30 and zz + h > hz0 - 0.14 for hx0, hx1, hz0, hz1 in holes)
            ok = ok and not (zz < CG_GT + 0.06 and zz + h > CG_GT - 0.06)      # none astride the wall-top joint
            if ok: P.append((STONE, (x, -0.26, zz), (x + w, 0.03, zz + h), None))
            x += w + rng.uniform(0.75, 1.40)
        z += 0.52; row += 1
    return P

def cg_arch(cx, w, sill, h, x0, x1, top, ring, n, mat=None, step=0.125):
    """A round-headed opening w wide (crown h over the sill) cut through rubble columns from x0 to x1 that stand to
    top (a number), with its ring of n dressed wedge stones 0.04 proud of the outer face and 0.02 of the inner."""
    mat = mat or CG_GR
    ps = cr_wall('x', x0, x1, -CG_T, 0.0, lambda u: top, gr_arch_holes('x', cx, w, sill, h, x0, x1, step), step=step, jag=False)
    r = w / 2; zc = sill + h - r
    for k in range(n):
        a0, a1 = math.pi * (k + 0.05) / n, math.pi * (k + 0.95) / n; pts = []
        for a in (a0, a1):
            for rr in (r, r + ring):
                for f in (-CG_T - 0.02, 0.04): pts.append((cx + rr * math.cos(a), f, zc + rr * math.sin(a)))
        ps.append(hull(mat, pts))
        # its joint: a dark wedge a little larger set just behind the stone's face, so the joints and the ring's edge read
        pts = []
        for a in (math.pi * (k - 0.03) / n, math.pi * (k + 1.03) / n):
            for rr in (r + 0.01, r + ring + 0.035):
                for f in (-0.01, 0.015): pts.append((cx + rr * math.cos(a), f, zc + rr * math.sin(a)))
        ps.append(hull('ink', pts))
    return ps, zc

def cg_jambs(cx, w, sill, zc, courses, face=0.04):
    """Dressed jamb stones up both sides of an opening to its springing, long and short in turn."""
    ps, r = [], w / 2
    for sg in (-1, 1):
        for i, (z0, z1) in enumerate(courses):
            l = 0.34 if (i % 2 == 0) == (sg < 0) else 0.22
            a, b = (cx + r - 0.01, cx + r + l) if sg > 0 else (cx - r - l, cx - r + 0.01)
            ps += cg_rim((CG_GR, (a, -CG_T, z0), (b, face, z1), None))
    return ps

def cg_parapet(apex_x=0.0):
    """The gable over the wall top, carried past the slates as a parapet; the kneelers; the coping stones laid up both
    rakes from the kneeler to apex_x either side of the centre (the bell-cote's flank, or the apex)."""
    poly = [(-CG_D2, CG_GT), (CG_D2, CG_GT), (CG_D2, cg_head(CG_D2)), (0.0, cg_head(0.0)), (-CG_D2, cg_head(CG_D2))]
    ps = [('pxz', STONE, poly, -CG_T, 0.0)]
    rng = random.Random(7)
    for sg in (-1, 1):
        # kneeler: a big granite block over the corner, oversailing the side wall to stop the eave and the coping
        k0, k1 = CG_D2 - 0.42, CG_D2 + 0.12; kz = cg_head(CG_D2) + 0.16
        a, b = (k0, k1) if sg > 0 else (-k1, -k0)
        ps += cg_rim((CG_GR, (a, -CG_T - 0.06, cg_under(CG_D2) - 0.10), (b, 0.06, kz), None))
        # coping stones up the rake, each a slab along the slope 0.18-0.24 thick, oversailing both faces, with joints
        x = k0 - 0.02
        while x > apex_x + 0.05:
            L = rng.uniform(0.42, 0.62); xe = max(apex_x, x - L)
            if xe - apex_x < 0.25: xe = apex_x
            # each stone's top is laid flatter than the rake, so its foot stands 0.08 over the stone below: the coping
            # steps up the rake as the concept's does
            th = rng.choice((0.24, 0.27, 0.30)); pts = []
            for u, dt in ((x, 0.0), (xe + 0.035, -0.08)):
                for dz in (-0.04, th + dt):
                    for f in (-CG_T - 0.08, 0.10): pts.append((sg * u, f, cg_head(u) + dz))
            ps.append(hull(CG_GR, pts)); x = xe
    return ps

def cg_roof_end():
    """The last 1.25 of the slate roof behind the parapet, as roof_gable40_s75_end's slabs, eave courses and ridge."""
    ye = CG_D2 + CG_OV; top = cg_under(0) + CG_TS; y0, y1 = -1.25, -CG_T
    ps = []
    for sg in (-1, 1):
        poly = [(sg * ye, cg_under(ye)), (0.0, cg_under(0)), (0.0, top), (sg * ye, cg_under(ye) + CG_TS)]
        ps.append(('pxz', 'roof', poly, y0, y1, 4))
        e = cg_under(ye) + CG_TS; e3 = cg_under(ye - 0.30) + CG_TS     # the raised eave course
        ps.append(('pxz', 'roof', [(sg * (ye + 0.02), e + 0.04), (sg * ye, e), (sg * (ye - 0.30), e3), (sg * (ye - 0.30), e3 + 0.04)], y0, y1, 4))
    ps.append(('pxz', 'roof', [(0.0, top + 0.12), (0.17, top - 0.05), (0.0, top - 0.20), (-0.17, top - 0.05)], y0, y1, 4))
    return ps

def cg_cross(z0, h, arm, t=0.12, y=-0.15):
    """A granite cross finial: shaft t square, h tall from z0, its arm at two-thirds."""
    za = z0 + h * 0.62
    return [(CG_GR, (-t / 2, y - t / 2, z0), (t / 2, y + t / 2, z0 + h), None),
            (CG_GR, (-arm / 2, y - t / 2, za), (arm / 2, y + t / 2, za + t), None)]

# the west front's doorway: 1.20 x 2.70 to the crown over a step at 0.12 (chapel_door_a's opening, so its leaf fits too)
CG_DW, CG_DS, CG_DH = 1.20, 0.12, 2.70
def chapel_gable_front():
    BX = 0.75                                   # the bell-cote's half width
    hole = (-CG_DW / 2, CG_DW / 2, 0.0, CG_DS + CG_DH)
    ps = [(STONE, (-2.5, -CG_T, 0.0), (-0.875, 0.0, CG_GT), None), (STONE, (0.875, -CG_T, 0.0), (2.5, 0.0, CG_GT), None)]
    arch, zc = cg_arch(0.0, CG_DW, CG_DS, CG_DH, -0.875, 0.875, CG_GT, 0.30, 9)
    ps += arch
    ps += cg_jambs(0.0, CG_DW, CG_DS, zc, ((CG_DS, 0.62), (0.64, 1.10), (1.12, 1.62), (1.64, zc)))
    ps += cg_rim((CG_GR, (-0.85, -CG_T, 0.0), (0.85, 0.34, CG_DS), None))                 # the step, out over the grass
    # the plank door set back in the opening (as chapel_door_a): boards, two strap hinges, a ring
    ps += [hull(PLANK, [(x, y, z + CG_DS) for x, y, z in arch_pts(CG_DW - 0.04, CG_DH - 0.02, CG_DW / 2 - 0.02, -0.18, -0.12)], 3),
           ('ink', (-CG_DW / 2, -CG_T + 0.02, CG_DS), (CG_DW / 2, -0.18, CG_DS + 0.4), None)]
    for z in (0.55, 1.75):
        ps.append((IRON, (-0.56, -0.12, CG_DS + z), (0.30, -0.10, CG_DS + z + 0.08), None))
    ps.append(lathe(IRON, [(-0.12, 0.05), (-0.10, 0.05)], 8, axis='y', c=(0.38, 0, CG_DS + 1.25), grain=0))
    ps += cg_face(2051, [hole[:2] + (0.0, CG_GT)])
    ps += cg_parapet(BX)
    ps += cg_roof_end()
    # the bell-cote: a rubble stack rising from the apex, a granite sill course, one round-arched opening through it with
    # the bronze bell hung on a timber headstock, a granite gabled cap and the cross
    yb0, yb1 = -0.40, 0.10
    zb0 = cg_head(BX) - 0.30; zs = cg_head(0.0) + 0.30; OW, OH = 0.66, 1.00; zt = zs + OH + 0.42
    ps += [(STONE, (-BX, yb0, zb0), (BX, yb1, zs), None)]
    for sg in (-1, 1):
        a, b = (OW / 2, BX) if sg > 0 else (-BX, -OW / 2)
        ps.append((STONE, (a, yb0, zs), (b, yb1, zt), None))
    ocol = cr_wall('x', -OW / 2, OW / 2, yb0, yb1, lambda u: zt, gr_arch_holes('x', 0.0, OW, zs, OH, -OW / 2, OW / 2, 0.11), step=0.11, jag=False)
    ps += [(STONE, (lo[0], lo[1], max(lo[2], zs)), hi, None) for _, lo, hi, _ in ocol if hi[2] > zs + 0.01]
    r = OW / 2; zo = zs + OH - r
    for k in range(5):
        a0, a1 = math.pi * (k + 0.05) / 5, math.pi * (k + 0.95) / 5; pts = []
        for a in (a0, a1):
            for rr in (r, r + 0.18):
                for f in (yb0 - 0.02, yb1 + 0.03): pts.append((rr * math.cos(a), f, zo + rr * math.sin(a)))
        ps.append(hull(CG_GR, pts))
    ps += cg_rim((CG_GR, (-BX - 0.05, yb0 - 0.05, zs - 0.14), (BX + 0.05, yb1 + 0.05, zs), None), face=yb1)   # sill course
    ps += cg_rim((CG_GR, (-BX - 0.06, yb0 - 0.06, zt), (BX + 0.06, yb1 + 0.06, zt + 0.12), None), face=yb1)   # cap course
    ps.append(hull(CG_GR, [(sx * (BX + 0.08), y, zt + 0.12) for sx in (-1, 1) for y in (yb0 - 0.08, yb1 + 0.08)] +
                          [(0.0, y, zt + 0.12 + (BX + 0.08) * 0.75) for y in (yb0 - 0.08, yb1 + 0.08)] +
                          [(sx * (BX + 0.08), y, zt + 0.22) for sx in (-1, 1) for y in (yb0 - 0.08, yb1 + 0.08)]))
    zc_top = zt + 0.12 + (BX + 0.08) * 0.75
    ps += cg_cross(zc_top - 0.10, 0.80, 0.50, y=(yb0 + yb1) / 2)
    yc = (yb0 + yb1) / 2
    ps += [(TIMBER, (-r - 0.02, yc - 0.06, zo - 0.04), (r + 0.02, yc + 0.06, zo + 0.06), 'x'),
           lathe('gold', [(0.56, 0.24), (0.66, 0.22), (0.86, 0.15), (0.98, 0.10), (1.04, 0.04)], 10, c=(0, yc, zo - 1.10), grain=0)]
    return ps

def chapel_gable_back():
    """The east end: the same wall and parapet, no doorway and no bell-cote; a tall narrow round-headed lancet centred in
    the gable, deep set, and a small cross on an apex stone."""
    LW, LS, LH = 0.46, 2.55, 1.95
    ps = [(STONE, (-2.5, -CG_T, 0.0), (-0.375, 0.0, CG_GT), None), (STONE, (0.375, -CG_T, 0.0), (2.5, 0.0, CG_GT), None),
          (STONE, (-0.375, -CG_T, 0.0), (0.375, 0.0, LS - 0.12), None)]
    par = cg_parapet(0.0)
    # the lancet runs up through the wall top into the gable: cut it from the gable's prism by building the gable's middle as columns
    tri = par[0]; par = par[1:]
    left = [(-CG_D2, CG_GT), (-0.375, CG_GT), (-0.375, cg_head(0.375)), (-CG_D2, cg_head(CG_D2))]
    right = [(0.375, CG_GT), (CG_D2, CG_GT), (CG_D2, cg_head(CG_D2)), (0.375, cg_head(0.375))]
    ps += [('pxz', STONE, left, -CG_T, 0.0), ('pxz', STONE, right, -CG_T, 0.0)]
    mid = cr_wall('x', -0.375, 0.375, -CG_T, 0.0, lambda u: cg_head(u), gr_arch_holes('x', 0.0, LW, LS, LH, -0.375, 0.375), step=0.125, jag=False)
    ps += [(STONE, (lo[0], lo[1], max(lo[2], LS - 0.12)), hi, None) for _, lo, hi, _ in mid if hi[2] > LS - 0.11]
    r = LW / 2; zl = LS + LH - r
    for k in range(5):
        a0, a1 = math.pi * (k + 0.05) / 5, math.pi * (k + 0.95) / 5; pts = []
        for a in (a0, a1):
            for rr in (r, r + 0.18):
                for f in (-CG_T - 0.02, 0.04): pts.append((rr * math.cos(a), f, zl + rr * math.sin(a)))
        ps.append(hull(CG_GR, pts))
    ps += cg_jambs(0.0, LW, LS, zl, ((LS, LS + 0.42), (LS + 0.44, LS + 0.86), (LS + 0.88, LS + 1.30), (LS + 1.32, zl)))
    ps += cg_rim((CG_GR, (-0.40, -CG_T, LS - 0.12), (0.40, 0.08, LS), None))                 # sill
    ps += [('ink', (-r, -0.22, LS), (r, -0.20, zl + r), None)]                               # dark glass, deep set
    ps += cg_face(2061, [(-r, r, LS - 0.12, zl + r + 0.18)])
    ps += par + cg_roof_end()
    za = cg_head(0.0) + 0.16
    ps += cg_rim((CG_GR, (-0.24, -CG_T - 0.06, za - 0.04), (0.24, 0.06, za + 0.22), None))  # the apex stone
    ps += cg_cross(za + 0.22, 0.62, 0.40)
    return ps

# ---------------------------------------------------------------- pale granite headstones (request headstone_granite_a)
# Old island headstones in the quay's pale granite ('stone.216', registered above for the chapel), thick and soft-edged
# as granite is cut, so they read light against the churchyard turf where headstone_a/b (ashlar) go nearly black. Each
# sunk a little and leaning its own way, with lichen in yellow-ochre crusts on the face and over the top (ground's bleached
# barnacle drawing on the ochre ramp: a speckled crust; the moss drawing read as dark holes, bone vanished on the granite) and a worn inscription: two or three
# short cuts a step darker (the wet granite 'stone.217'). Fronts face +Y here (-Z in glTF), as grave_variety_*.
MATS.update({'stone.217': 'ground/granite_block_wet', 'ochre.601': 'ground/barnacles'}); TILE_FOR['stone.217'] = 2.5; TILE_FOR['ochre.601'] = 1.0
HG_GR, HG_DK, HG_LI = 'stone.216', 'stone.217', 'ochre.601'
def hg_round_outline(W, H, r_top, n=7):
    """A round-headed outline (x, z): straight sides to H - r_top, a segmental head of radius r_top over them."""
    pts = [(-W, 0.0), (W, 0.0)]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((W * math.cos(a), H - r_top + r_top * math.sin(a) * (1.0 if W >= r_top else 1.0)))
    return pts
def hg_slab(outline, T, back, side, sink, chamfer=0.025):
    """A granite slab T thick on the outline, its edges chamfered (front and back faces inset by `chamfer`)."""
    cx = 0.0; cz = sum(z for _, z in outline) / len(outline)
    inset = lambda x, z, c: (x - c * (1 if x > cx else -1 if x < cx else 0), z - (c if z > cz else -c * 0 if z > 0.01 else 0))
    pts = [(x, y, z) for x, z in outline for y in (-T + chamfer, T - chamfer)]
    pts += [(*inset(x, z, chamfer)[:1], y, inset(x, z, chamfer)[1]) for x, z in outline for y in (-T, T)]
    return hull(HG_GR, tip(pts, back, side, sink), 3)
def hg_patch(x, z, rx, rz, face_y, back, side, sink, out=0.010, seed=0):
    """A lichen crust on a face at y = face_y (front +, back -): a ragged disc a centimetre proud."""
    j = _rnd(seed); sg = 1 if face_y > 0 else -1
    ring = [(x + rx * (0.7 + 0.3 * j()) * math.cos(2 * math.pi * k / 7), z + rz * (0.7 + 0.3 * j()) * math.sin(2 * math.pi * k / 7)) for k in range(7)]
    return hull(HG_LI, tip([(px, face_y + sg * o, pz) for px, pz in ring for o in (-0.01, out)], back, side, sink), 3)
def hg_cut(x0, x1, z, face_y, back, side, sink, h=0.035):
    """An inscription line: a strip of darker granite on the face."""
    return hull(HG_DK, tip([(x, face_y + o, zz) for x in (x0, x1) for zz in (z, z + h) for o in (-0.01, 0.006)], back, side, sink), 3)
def hg_sod(seed, rx, ry):
    """Heaved turf round a stone's foot, and a few grass tufts."""
    return [hull(MOSS, [(x * rx, y * ry, -0.03) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, 1.25), (1.25, 0), (-1.2, 0.1))] +
                       [(x * rx * 0.72, y * ry * 0.6, 0.045) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])] + \
           foot(seed, [(rx * 0.85, ry * 0.5, 0.05), (-rx * 0.80, -ry * 0.3, 0.05)])
def headstone_granite(kind):
    if kind == 'a':     # round-headed, 0.56 wide, tipped back and over to the left
        W, T, H, bk, sd, sk = 0.28, 0.065, 0.98, 9, -6, 0.14
        ps = [hg_slab(hg_round_outline(W, H, W), T, bk, sd, sk)]
        ps += [hg_cut(-0.14, 0.14, 0.62, T, bk, sd, sk), hg_cut(-0.18, 0.18, 0.52, T, bk, sd, sk), hg_cut(-0.10, 0.10, 0.42, T, bk, sd, sk)]
        ps += [hg_patch(0.10, 0.84, 0.10, 0.07, T, bk, sd, sk, seed=11), hg_patch(-0.17, 0.25, 0.08, 0.10, T, bk, sd, sk, seed=12),
               hg_patch(-0.05, 0.80, 0.13, 0.09, -T, bk, sd, sk, seed=13)]
        return ps + hg_sod(161, 0.40, 0.22)
    if kind == 'b':     # a broad slab with a flat, shouldered top, leaning forward
        W, T, H, bk, sd, sk = 0.30, 0.075, 0.86, -7, 4, 0.10
        out = [(-W, 0.0), (W, 0.0), (W, H - 0.10), (W - 0.08, H - 0.04), (W - 0.16, H), (-W + 0.16, H), (-W + 0.08, H - 0.04), (-W, H - 0.10)]
        ps = [hg_slab(out, T, bk, sd, sk, 0.03)]
        ps += [hg_cut(-0.20, 0.20, 0.60, T, bk, sd, sk), hg_cut(-0.16, 0.12, 0.50, T, bk, sd, sk)]
        ps += [hg_patch(-0.18, 0.72, 0.11, 0.08, T, bk, sd, sk, seed=21), hg_patch(0.16, 0.30, 0.09, 0.07, T, bk, sd, sk, seed=22),
               hg_patch(0.12, 0.70, 0.14, 0.10, -T, bk, sd, sk, seed=23)]
        return ps + hg_sod(162, 0.42, 0.24)
    if kind == 'c':     # a small plain cross, short and thick, on a base block, leaning to the right
        T, bk, sd, sk = 0.07, 5, 8, 0.08
        sh = [(-0.085, 0.0), (0.085, 0.0), (0.075, 0.84), (-0.075, 0.84)]
        arm = [(-0.26, 0.54), (0.26, 0.54), (0.25, 0.68), (-0.25, 0.68)]
        ps = [hg_slab(sh, T, bk, sd, sk, 0.02), hg_slab(arm, T, bk, sd, sk, 0.02)]
        ps.append(hull(HG_GR, tip([(x, y, z) for x in (-0.15, 0.15) for y in (-0.13, 0.13) for z in (-0.04, 0.10)], bk, sd, sk), 3))   # its base block
        ps += [hg_patch(0.0, 0.40, 0.05, 0.09, T, bk, sd, sk, seed=31), hg_patch(0.17, 0.61, 0.07, 0.05, T, bk, sd, sk, seed=32)]
        return ps + hg_sod(163, 0.30, 0.22)
    # d: a low marker, a squat rough-dressed block 0.30 tall with a rounded top, sunk and tipped, one initial cut on it
    W, T, H, bk, sd, sk = 0.20, 0.09, 0.36, 14, -4, 0.05
    ps = [hg_slab(hg_round_outline(W, H, 0.12, 5), T, bk, sd, sk, 0.03), hg_cut(-0.06, 0.06, 0.18, T, bk, sd, sk, 0.04),
          hg_patch(0.08, 0.28, 0.08, 0.05, T, bk, sd, sk, seed=41), hg_patch(-0.06, 0.26, 0.10, 0.06, -T, bk, sd, sk, seed=42)]
    return ps + hg_sod(164, 0.30, 0.20)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trades.py')).read())   # the trade buildings' pieces (trades.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fountains.py')).read())   # a square's big fountains (fountains.py)
exec(open(os.path.join(HERE, 'market.py')).read())   # the market district's hall, turret and weighhouse (market.py)
exec(open(os.path.join(HERE, 'ropewalk.py')).read())   # the covered ropewalk's slices (ropewalk.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cottages.py')).read())   # the village cottages' privies (cottages.py)
exec(open(os.path.join(HERE, 'fishery.py')).read())   # the Strand fishery's smokehouse (fishery.py)

def build():
    ps = []
    B = lambda name, parts: ps.append(P(name, parts))
    B('waterwheel_a', waterwheel()); B('millstone_a', millstone())
    B('chapel_door_a', chapel_door()); B('bellcote_a', bellcote()); B('cross_ridge_a', ridge_cross())
    B('headstone_a', headstone('round')); B('headstone_b', headstone('cross')); B('headstone_c', headstone('slab')); B('lychgate_a', lychgate())
    B('barn_doors_a', barn_doors(False)); B('barn_doors_open_a', barn_doors(True)); B('stable_door_a', stable_door())
    B('tower_church_a', tower_church()); B('spire_a', spire()); B('tower_cap_a', tower_cap()); B('inn_gallery_a', inn_gallery())
    B('tower_mage_base_a', tower_mage_base()); B('tower_mage_shaft_a', tower_mage_shaft()); B('tower_mage_top_a', tower_mage_top())
    B('shed_open_bay_a', shed_bay()); B('shed_open_end_a', shed_bay(end=True)); B('shed_open_bay_b', shed_rope())
    B('hull_beached_a', beached_hull()); B('hull_small_beached_a', small_beached_hull()); B('ship_cog_a', ship_cog())
    B('ship_cargo_a', ship_cargo()); B('ship_hull_stripped_a', ship_hull_stripped())
    B('ship_deck_hull_a', ship_hull()); B('ship_deck_rig_a', ship_rig()); B('ship_deck_cargo_a', ship_deck_cargo())
    B('ship_deck_a', ship_hull() + ship_rig() + ship_deck_cargo())
    B('tower_bell_slender_a', bell_tower(False)); B('tower_bell_slender_b', bell_tower(True))
    B('tower_bell_slender_base_a', bell_base()); B('tower_bell_slender_shaft_a', bell_shaft()); B('tower_bell_slender_shaft_b', bell_shaft(clock=True))
    B('tower_bell_slender_top_a', bell_top())
    B('lighthouse_a', lighthouse())
    B('ship_wreck_reef_a', ship_wreck())
    B('crane_derrick_a', crane_derrick()); B('crane_derrick_b', crane_derrick(-90.0))
    B('water_tower_a', water_tower())
    B('cottage_ruin_a', cottage_ruin()); B('cottage_ruin_b', cottage_ruin_three()); B('cottage_ruin_c', cottage_ruin_low()); B('net_loft_ruin_a', net_loft_ruin())
    B('chapel_gable_front_rubble_a', chapel_gable_front()); B('chapel_gable_back_rubble_a', chapel_gable_back())
    B('cottage_ruin_gable_a', gable_end_ruin()); B('cottage_ruin_gable_b', gable_arch_ruin()); B('cottage_ruin_gable_c', gable_corner_ruin())
    B('standing_stone_a', standing_stone('a')); B('standing_stone_b', standing_stone('b')); B('standing_stone_race_a', standing_stone('race'))
    B('cairn_a', cairn_big()); B('cairn_b', cairn_small())
    B('sea_arch_a', sea_arch())
    B('hall_post_a', hall_post()); B('hall_bay_a', hall_bay()); B('hall_tie_a', hall_tie())
    for k_ in 'abcd': B(f'headstone_granite_{k_}', headstone_granite(k_))
    B('grave_variety_a', grave_slate()); B('grave_variety_b', grave_cross()); B('grave_variety_c', grave_mound()); B('grave_variety_d', grave_yew())
    B('windmill_tower_a', windmill_tower()); B('windmill_cap_a', windmill_cap()); B('windmill_sails_a', windmill_sails()); B('windmill_gallery_a', windmill_gallery())
    castle_pieces(B)
    trades_build(B)
    fountains_build(B)
    market_build(B)
    ropewalk_build(B)
    cottage_land_build(B)
    fishery_land_build(B)
    return ps

def meta():
    W = ['windmill_tower_a', 'windmill_cap_a', 'windmill_sails_a', 'windmill_gallery_a']
    common = {'slot': 'landmark', 'landmark': 'windmill', 'origin': 'bottom centre of the tower; all windmill parts share it',
              'place': ['near_fields', 'town_edge', 'rise'], 'set': W}
    M = {n: dict(common) for n in W}
    M['windmill_tower_a'].update(front=True, note='A stone tower mill, 6.0 tall, 4.6 across at the foot; its door faces out (-Z in glTF). Needs a clear 8 x 8 (the sails sweep 5.3).')
    M['windmill_cap_a'].update(note='Boarded boat cap on the curb (to 7.45), windshaft at the front, tail pole to the ground at the back.')
    M['windmill_sails_a'].update(rotor={'axis': [0, 0, -1], 'centre': g(SHAFT[0], 2.78, SHAFT[2]), 'rpm': 6},
                                 note='Four lattice sails, 10.6 across, turning about the windshaft.')
    M['windmill_gallery_a'].update(note='Optional: a reefing stage round the tower at 2.6.')
    M['waterwheel_a'] = {'slot': 'landmark', 'landmark': 'watermill', 'fits': 'edge_millrace_a',
                         'origin': "the water_edge point on edge_millrace_a (race centre line, water surface); the axle is 1.0 above it, across the race",
                         'rotor': {'axis': [0, 0, 1], 'centre': [0, WAX, 0], 'rpm': 5},
                         'note': 'An undershot wheel 3.2 across, 0.6 wide; its floats dip 0.6 below the surface. Water flows +X; the wheel turns with it.'}
    M['millstone_a'] = {'slot': 'prop_ground', 'landmark': 'watermill', 'origin': 'bottom centre', 'place': ['mill_yard', 'windmill_yard'],
                        'note': 'A spare millstone leaning on a block: at a watermill or windmill door.'}
    BELL = ['tower_bell_slender_base_a', 'tower_bell_slender_shaft_a', 'tower_bell_slender_shaft_b', 'tower_bell_slender_top_a']
    MAGE = ['tower_mage_base_a', 'tower_mage_shaft_a', 'tower_mage_top_a']
    L = lambda lm, **kw: dict({'slot': 'landmark', 'landmark': lm}, **kw)
    M.update({
        'chapel_door_a': L('chapel', fits='door_arched', origin='the door_arched hole bottom centre (bay origin + 0.15 sill)', note='Oak leaf with strap hinges, set back in the arch.'),
        'bellcote_a': L('chapel', origin="the top of the ridge cap at a gable end (end piece's ridge line)", note='Stone bell-cote with a bronze bell and a cross, 2.1 tall.'),
        'cross_ridge_a': L('chapel', origin='the top of the ridge cap at a gable end', note='A stone cross for the other gable.'),
        'headstone_a': L('chapel', slot='prop_ground', origin='bottom centre', note='Round-headed headstone; faces -Z.', place=['chapel_close', 'churchyard']),
        'headstone_b': L('chapel', slot='prop_ground', origin='bottom centre', note='A stone cross.', place=['chapel_close', 'churchyard']),
        'headstone_c': L('chapel', slot='prop_ground', origin='bottom centre', note='A low tomb slab, long axis Y.', place=['chapel_close', 'churchyard']),
        'lychgate_a': L('chapel', slot='prop_ground', origin='bottom centre', note='A roofed churchyard gate; its path runs along Y (glTF -Z) through it.'),
        'barn_doors_a': L('barn', fits='barn_door', origin='the barn_door hole bottom centre (wall_barn_doorway_a origin)', note='Two braced leaves, shut.'),
        'barn_doors_open_a': L('barn', fits='barn_door', origin='the barn_door hole bottom centre', note='Both leaves folded back flat against the wall, 1.5 either side of the opening.', variant_of='barn_doors_a'),
        'stable_door_a': L('stable', fits='stable_door', origin="the stable_door hole bottom centre: leanto_bay_door_a origin + (0, 0, -2.40) in glTF", note='Split door: the lower leaf shut, the upper open.'),
        'tower_church_a': L('church', front=True, origin='bottom centre of the tower', note='A stone tower 4.2 square, 12.0 to the parapet (12.85 to the merlons): west door, clock, belfry. Its door faces -Z (glTF).'),
        'spire_a': L('church', origin='the tower origin (same point)', note='A slated octagonal spire to 20.3 with a gilt cock. Goes on tower_church_a.'),
        'tower_cap_a': L('church', origin='the tower origin', note='A low pyramid cap instead of the spire, to 15.0.', variant_of='spire_a'),
        'inn_gallery_a': L('inn', origin='the wall face at ground, bay centre; the gallery reaches 1.66 out', note='One 2.5 bay of an open first-floor gallery (deck at the upper floor, 3.54) with a pent roof under the eaves: along an inn-yard wall.'),
        'tower_mage_base_a': L('mage_tower', front=True, origin='bottom centre of the tower; every part stacks on it', stack_top=6.0, set=MAGE,
                               note='The mage tower\'s foot: octagonal, 6.0 across on a dressed plinth, an arched door 1.43 x 2.6 facing -Z (glTF), slits on the other faces. Stack 1-4 tower_mage_shaft_a from stack_top (6.0), then tower_mage_top_a.'),
        'tower_mage_shaft_a': L('mage_tower', origin='bottom centre; put it at the stack_top of the part below', stack_top=8.0, set=MAGE,
                                note='One 8.0 stage, 5.0 across, a lancet on each axis face; a string course marks its foot. Repeat 2-4 (35-47 tall with the base and top); turn alternate stages 45 degrees to stagger the windows.'),
        'tower_mage_top_a': L('mage_tower', origin='bottom centre; put it at the stack_top of the last shaft', stack_top=9.0, set=MAGE,
                              note='A corbelled gallery 6.0 across with a parapet, a drum, and a steep octagonal slate roof to 9.0 with a gilt orb.'),
        'tower_bell_slender_a': L('bell_tower', front=True, origin='bottom centre of the tower', place=['square', 'town_centre', 'harbour', 'rise'],
                                  note="A bell tower: a slender square stone tower 20.8 tall to its vane, 4.1 across the plinth and 3.2 across the shaft, with an open belfry and its big bronze bell under a saddleback roof: the ridge runs across the tower (along X), with stone gables over the side faces and quiet slate slopes over the door and back. "
                                       'Each face differs: the arched door faces -Z (glTF), stair slits +X, a small window and a two-light lancet +Z, a plain face -X. One piece; build it taller from the stacking parts (tower_bell_slender_base_a).'),
        'tower_bell_slender_b': L('bell_tower', front=True, origin='bottom centre of the tower', variant_of='tower_bell_slender_a', place=['square', 'town_centre', 'harbour', 'rise'],
                                  note='The same tower with a clock face 1.7 across high on its plain face (-X in glTF), so one side view reads "clock".'),
        'tower_bell_slender_base_a': L('bell_tower', front=True, origin='bottom centre of the tower; every part stacks on it', stack_top=BELL_BASE, set=BELL,
                                       note='The bell tower\'s foot stage, 7.0 tall: a plinth 4.1 across, the arched door facing -Z (glTF), stair slits, a small window. Stack 1-2 tower_bell_slender_shaft_a (or _b) from stack_top (7.0), then tower_bell_slender_top_a.'),
        'tower_bell_slender_shaft_a': L('bell_tower', origin='bottom centre; put it at the stack_top of the part below', stack_top=BELL_SHAFT, set=BELL,
                                        note='One 6.0 shaft stage, 3.2 across: a lancet -Z, stair slits +X, a two-light lancet +Z, plain -X; a string course at its foot. One makes 20.8 with the base and top, two 26.8. Keep the faces turned the same, so the stair slits climb one side.'),
        'tower_bell_slender_shaft_b': L('bell_tower', origin='bottom centre; put it at the stack_top of the part below', stack_top=BELL_SHAFT, set=BELL, variant_of='tower_bell_slender_shaft_a',
                                        note='The shaft stage with a clock face 1.7 across on its plain face (-X in glTF). Use it as the top shaft.'),
        'tower_bell_slender_top_a': L('bell_tower', origin='bottom centre; put it at the stack_top of the last shaft', stack_top=BELL_TOP, set=BELL,
                                      note='The open belfry (round arches 2.2 wide on all four faces, the Ebb Bell 1.8 across hung inside) under a cornice and a saddleback roof: coped stone gables on +-X, quiet slate slopes toward -Z and +Z with eaves 0.35 out, the ridge at 7.1; an iron vane on the -X gable to 7.8.'),
        'shed_open_bay_a': L('shed', origin='bottom centre of the bay, between its two post lines (x +-1.25)', place=['ropewalk', 'cart_shed', 'net_loft', 'yard'],
                             note='One 2.5 bay of a long open-sided shed, 2.5 deep: posts on stone pads, top plates at 2.05, a low tiled gable to 2.9 with its ridge along X. '
                                  'Repeat along X every 2.5: each bay carries half of each post line, so neighbours make whole posts. Close a run with shed_open_end_a at each end '
                                  '(the -X end turned 180 degrees). A ropewalk of 14.5: an end, four bays, an end.'),
        'shed_open_end_a': L('shed', origin='bottom centre of the bay (same as shed_open_bay_a)', variant_of='shed_open_bay_a', place=['ropewalk', 'cart_shed', 'net_loft', 'yard'],
                             note='The last bay of a run: its +X post line is whole, with a boarded gable, barge boards and the roof run out 0.21 past it. Turn it 180 degrees for the -X end.'),
        'shed_open_bay_b': L('shed', origin='bottom centre of the bay (same as shed_open_bay_a)', variant_of='shed_open_bay_a', place=['ropewalk'],
                             note="The ropewalk's working bay: a spinner's wheel and jack at -X, three yarns at waist height running out through +X over a stake head, "
                                  'and coils of rope on the floor. Put it next to an end; the yarns stop at the bay line.'),
        'hull_beached_a': L('beached_hull', slot='landmark', front=True, place=['strand', 'dry_harbour', 'beach', 'mud_flat'],
                            origin='bottom centre (the mud line under the hull); the low bilge lies 0.3 into the mud',
                            note='The Gannet: a ship\'s hull 11 long lying over 30 degrees in the dry harbour. Its keel and bottom planking face -Z (glTF, toward the town), the deck and the broken mast lean +Z; the bow is +X. A few planks gone near the bow show ribs over the dark hold. Walk-around, not walk-on: 11.6 long, 3.7 across, 4.4 to the mast stub.'),
        'hull_small_beached_a': L('beached_hull', slot='landmark', front=True, place=['strand', 'beach', 'mud_flat', 'slipway', 'dry_harbour'],
                                  origin='bottom centre (the mud line under the keel); the keel sits 0.06 into the mud',
                                  note='The Lark: a small clinker fishing boat 5.2 long, upright on its keel in the mud, held by three timber shores a side (staggered, so the sides differ). A red sheer strake over a bare one and three tarred, a stem post to 1.95 at the bow (+X) and the rudder shipped on the transom; open inside, with floorboards, thwarts, the unstepped mast and two oars laid fore and aft, and a heap of net aft. 5.6 long with the rudder and mast heel, 2.8 across the shore pads, 2.0 tall. Walk-around, not walk-on; the smaller neighbour of hull_beached_a.'),
        'ship_cog_a': L('ship', slot='landmark', front=True, place=['harbour', 'bay', 'anchorage', 'pier'], attach=['water'], walkable=False, water_surface=CG_WATER,
                        origin='the hull\'s centre at ground (it floats: the water at -0.30, the keel on the bed at -0.60), as ship_cargo_a; long axis along X, the bow at +X',
                        note='An old cog moored for good: a broad round clinker hull 13 between the posts (14.7 from the rudder to the bowsprit), 6.0 across the rails, its bow +X (glTF). '
                             'Weathered unpainted planking with a tarred wale and weed along the waterline; railed castles fore (deck 3.70) and aft (deck 3.85) with ladders from the waist and doors in their bulkheads; '
                             'the waist (deck 1.75) has a hatch, barrels, a crate and a coil of rope. One mast to 12.45, its square sail furled on a cocked yard with two torn cloths hanging; three shrouds a side with ratlines, slack stays and braces, one parted and hanging. '
                             'Smaller and older than ship_cargo_a: with its two- and three-masted ships the bay holds three different rigs. Not walk-on (ship_deck_a is the walkable ship).'),
        'ship_hull_stripped_a': L('ship', slot='landmark', front=True, place=['harbour', 'bay_edge', 'shallows', 'strand', 'shore'], attach=['water'], walkable=False, water_surface=-0.30,
                          origin="the hull's centre at ground (the water at -0.30); its keel sits on the bed at -0.60. Long axis along X, the bow +X; the stripped side and the timber pile face -Z (glTF): put the pile on the shore",
                          note="The first batch's ship, half broken up for its timber: ship_cargo_a's hull (21 long, 6.6 across) aground in the shallows at the bay's edge, listing 5 degrees away from its stripped side. "
                               'That side (-Z in glTF) has lost its planking above the bilge over most of its length, so the ribs show, a few broken short, with a clamp inside them, the dark flooded hold below and two planks hanging from their last nails; the far side is whole. '
                               'The masts are cut to stumps and the main topmast lies along the deck beams; the deck is torn up to its beams but at the ends; the stern castle is a frame of posts with a scrap of its deck. '
                               'On the shore beside it (4.0-5.6 out on -Z) lies a pile of salvaged planks on three bearers, two curved frames leaning on it. 21.5 x 9.6 overall, 5.3 tall.'),
        'ship_cargo_a': L('ship', slot='landmark', place=['harbour', 'dock', 'jetty', 'anchorage', 'sea'], attach=['water'], walkable=False, water_surface=-0.30,
                          origin='the ship\'s centre at ground (it floats: the water at -0.30, the keel 1.25 under it); long axis along X, the bow at +X',
                          decor=[{'name': 'mooring', 'at': g(10.55, 0, 3.75), 'facing': [1, 0, 0]}, {'name': 'mooring', 'at': g(-10.55, 0, 4.40), 'facing': [-1, 0, 0]},
                                 {'name': 'mooring', 'at': g(-0.20, 3.40, 2.45), 'facing': [0, 0, -1]}, {'name': 'mooring', 'at': g(-0.20, -3.40, 2.45), 'facing': [0, 0, 1]},
                                 {'name': 'gangway', 'at': g(-2.6, 3.36, 2.40), 'facing': [0, 0, -1]}, {'name': 'gangway', 'at': g(-2.6, -3.36, 2.40), 'facing': [0, 0, 1]}],
                          note='A big old two-masted merchantman moored for good: 21 long on the water (24 from the rudder to the jib-boom), 7 across the yards and channels, 18 from the keel to the main truck. '
                               'Weathered brown carvel planking with two tarred wales, tarred below the water and mossy along the waterline; a high square stern castle (the quarterdeck at 3.55, its rail at 4.4) with four cabin windows in the transom and two a side, ladders up from the main deck, the wheel and a stern lantern; a low forecastle with the bowsprit, jib-boom and an anchor at the cathead (+Z in glTF). '
                               'Two masts with tops (fore to 14.6, main to 16.7), the sails furled on the yards except the main topsail, hanging loose and torn; shrouds with ratlines, stays to the bow, braces aft with a few hanging slack. The main deck (at about 1.5, 0.9 under the bulwark rail) carries a half-covered hatch, a capstan, barrels and two pairs of bitts. '
                               'Its deck is not walkable (ship_deck_a is the one you walk). Moor it 0.3 off a jetty (dock_span_*), the rail 2.4 up, with gangway_a from a gangway point to the jetty and mooring lines from the bow, stern and midship points to bollards or piles. Keep it on the far side of the jetty from the camera: the masts hide a lot behind them.'),
        'lighthouse_a': L('lighthouse', front=True, origin='bottom centre (the foot of the rocks, at the water line; the rocks sit 0.08 into it)', place=['harbour_mouth', 'pier_head', 'headland', 'shore_rocks'],
                          lights=[{'at': g(0, 0, LH_LAMP), 'color': '#ffd07a', 'intensity': 40, 'distance': 18}],
                          note="The harbour mouth's lighthouse: a tapering round tower, lime-washed with a red band (colourways: blue-band, ochre-band, black-band, plain), 3.6 across at the foot and 2.5 under the gallery, on a rubble plinth set into rocks, 4.5 across, 14.0 to the vane. "
                               'The arched door and its steps (climbing from +X) face -Z (glTF); seven small windows climb the tower in a spiral, so each yaw differs. A corbelled gallery with an iron rail at 10.0, and a glazed lantern room on glow (its light point at 11.35) under a domed iron cap, a gilt ball and a vane. Visibility rule 8: one per place.'),
        'water_tower_a': L('water_tower', front=True, origin='bottom centre (the middle of the trestle at the ground)', place=['yard', 'square', 'small_square', 'station_yard', 'farm_yard'],
                           note='A timber water tank on a trestle, 6.3 tall: a staved drum 2.4 across and 2.0 tall with three iron hoops under a low tarred cone lid, on a deck 2.7 square at 3.5 carried by four battered posts on stone pads, girted and X-braced on every face. '
                                'The faces differ: a ladder climbs the +X face to the deck (and an iron one on up the tank to a hatch); at the front (-Z in glTF) a down-pipe ends in a spout and tap over a plank trough (trough_a scale) on the ground; -X and the back are braced only. Tall and open below, so it orients a view without hiding the square.'),
        'standing_stone_a': L('standing_stone', slot='prop_ground', origin='bottom centre (the stone sits 0.06 into the ground)', place=['old_road', 'ruins', 'moor', 'hilltop'],
                              note='A tall weathered standing stone, 0.7 x 0.5 and 2.4 high, near upright, its top broken on a slant, moss over the top and down its back, a chock stone and grass at its foot. Alone, or with standing_stone_b in a group of three (two a, one b, turned apart).'),
        'standing_stone_b': L('standing_stone', slot='prop_ground', origin='bottom centre', variant_of='standing_stone_a', place=['old_road', 'ruins', 'moor', 'hilltop'],
                              note='A shorter standing stone, 1.75 high, leaning hard toward +X (glTF): the odd one out in a group of three.'),
        'standing_stone_race_a': L('standing_stone', slot='prop_ground', front=True, origin='bottom centre', variant_of='standing_stone_a', place=['landing', 'shore'],
                                   note="The Race-Mark: a broad weathered standing stone, 0.8 x 0.6 and 2.2 high, by the landing. Its front (-Z in glTF; face it to the sea) is cut with eleven tallies, two gates of five and one, in pale fresh stone between 0.3 and 1.7 up. Turn it so the cuts face away from the path, so they're found, not seen."),
        'cairn_a': L('cairn', slot='prop_ground', origin='bottom centre (the bottom course sits a little into the ground)', place=['old_road', 'fork', 'moor', 'hilltop', 'pass'],
                     note='A waymark cairn of rounded granite field stones, 1.2 across and 1.4 high: five courses drawing in to a pointed top stone set on end, a few stones a step paler, grass and a chock stone at its foot. Round, so it reads the same from every side; put one at a fork of the old road.'),
        'cairn_b': L('cairn', slot='prop_ground', origin='bottom centre', variant_of='cairn_a', place=['rise', 'hilltop', 'moor', 'headland'],
                     note='A small cairn, 0.7 across and 0.65 high: three courses and a top stone. Set it on a rise or knoll, where it marks the skyline.'),
        'sea_arch_a': L('sea_arch', origin='the water line at the middle of the channel; the feet and fallen boulders go 0.6 below it', place=['coast', 'headland', 'sea', 'shore_rocks'],
                        note='A natural granite sea arch standing in the water off a headland, 8.0 x 3.0 (8.9 x 3.6 with the fallen boulders) and about 5.3 high to the turf (5.5 to the tufts). Two jointed piers, the +X one a little bigger and higher, carry a span of rock over a channel 3.4 wide at the water, the soffit 3.3 up at the crown: '
                             'the sea and small boats pass through it along Z (glTF). The feet are wet dark rock to the tide line (0.85-0.95) with a fringe of weed, a few boulders fallen round them; turf over the top. Natural terrain is a heightfield and can\'t overhang, so set this in the sea off a headland, its channel square to the shore. Not walkable on top.'),
        'hall_post_a': L('market_hall', origin='bottom centre', note='A timber post on a stone pad, to 3.70.'),
        'hall_bay_a': L('market_hall', origin='bottom centre, between two posts 2.5 apart (at x +-1.25)', note='Top plate up to the ground storey wall top (3.30) and two knee braces; the roof strips sit at wall_top(1).'),
        'hall_tie_a': L('market_hall', origin='bottom centre, on a post line across the 10.0 span (posts at y +-5.0)', note='Tie beam and braces.'),
    })
    SHIP = ['ship_deck_hull_a', 'ship_deck_rig_a', 'ship_deck_cargo_a']
    deck, cargo_blocked = ship_deck_meta()
    SH = dict(set=SHIP, place=['sea', 'harbour', 'pier', 'quay'], attach=['water'], loop=dict(kind='bob', amp=1, freq=0.12),
              origin='the harbour frame, as the boats: y 0 is ground level and the water surface is at -0.30 (the waterline); the keel goes to -2.6. '
                     'All four ship_deck pieces share this origin and turn. Bow +X, port -Z (glTF: the side with the entry port)')
    M.update({
        'ship_deck_a': L('ship', front=True, **dict(SH, set=SHIP), **deck,
                         note='The Kestrel, the ship the game starts on: a two-masted merchant ship, 21.9 on deck, 26.3 with the bowsprit and rudder, 7.2 across the chains (the course yards 8.0), the main truck 16.0 over the origin. '
                              'Carvel hull tarred to a hand above the water, natural planking above with one blue strake under a wale; a flat main deck at 2.30 (2.6 over the water) inside bulwarks 1.0 high, '
                              'a stern deck at 3.80 over a planked cabin front, reached by a six-step stair up its middle, with the wheel, a binnacle and a lit stern lantern; the hatch amidships, fife rails at the masts, '
                              'an entry port in the port bulwark (decor gangway) for gangway_a. Sails furled on the yards (still air). Deck cargo: two oxen in a hurdle pen forward of the hatch, crates under nets, '
                              'the passengers\' luggage by the stair, barrels, rope. Walk data in the glTF frame: decks (outline polygons at height y), stairs, blocked boxes (this piece lists the hull\'s and the cargo\'s). '
                              'One piece; the same ship as parts: ship_deck_hull_a (walk on it), ship_deck_rig_a (cut it when the camera is aboard), ship_deck_cargo_a (take it away when the ship is unloaded).'),
        'ship_deck_hull_a': L('ship', front=True, **SH, **deck,
                              note='The Kestrel\'s hull and decks without rig or cargo: the walkable piece. walk is the main deck\'s height (2.30); decks gives both decks\' outlines inside the bulwarks, '
                                   'stairs the stair to the stern deck (6 steps of 0.25 up toward -X), blocked the hatch, the masts\' fife rails, the wheel and the stair\'s side rails. '
                                   'Decor: gangway (the entry port, port side, on the main deck), helm (where the helmsman stands, facing the bow), two mooring points.'),
        'ship_deck_rig_a': L('ship', **SH,
                             note='The Kestrel\'s masts and rigging, on the hull\'s origin: mainmast at x -1.6 to 16.0, foremast at x 6.6 to 14.2, each with a top, a course and a topsail yard with its sail furled, '
                                  'three shrouds a side with ratlines, lifts, and stays forward to the bowsprit. Its own layer (roof), so a renderer can cut it while the camera follows someone on deck.'),
        'ship_deck_cargo_a': L('ship', **SH, blocked=cargo_blocked,
                               note='The Kestrel\'s deck cargo, on the hull\'s origin: a hurdle pen forward of the hatch with two oxen (a black one, a brown one with its head down), crates two high under rope nets either side, '
                                    'a crate by the entry port, the luggage heaped at the stair foot (trunks, a chest, cloth bundles), sacks, barrels at the foremast and two on the stern deck, coils of rope. '
                                    'blocked lists their footprints on the deck (glTF [x0, z0, x1, z1]). Take it away (or swap in ox_a, cargo_luggage_a) as the ship unloads.'),
    })
    M['ship_deck_a']['blocked'] = deck['blocked'] + cargo_blocked
    # the rig and the cargo stand on the hull, not in the water: alone they're staged dry (CONVENTIONS "Pieces in water")
    M['ship_deck_rig_a']['in_water'] = False; M['ship_deck_cargo_a']['in_water'] = False
    tx, ty, tz = CR_TIP
    CR_SWAY = lambda turn: dict(kind='sway', pivot=g(*(lambda c, s_: (tx * c - (ty + 0.12) * s_, tx * s_ + (ty + 0.12) * c, 4.05))(math.cos(math.radians(turn)), math.sin(math.radians(turn)))),
                                axis=[0, 0, 1] if not turn else [1, 0, 0], amp=3, freq=0.12,
                                box=(lambda p: [round(p[0] - 0.75, 2), 1.0, round(p[2] - 0.75, 2), round(p[0] + 0.75, 2), 4.42, round(p[2] + 0.75, 2)])(
                                    g(*(lambda c, s_: (tx * c - (ty + 0.12) * s_, tx * s_ + (ty + 0.12) * c, 0))(math.cos(math.radians(turn)), math.sin(math.radians(turn))))))
    CRN = ['quay', 'quay_corner', 'pier_head', 'harbour', 'dock']
    M.update({
        'crane_derrick_a': L('crane', front=True, place=CRN, origin='bottom centre of the plinth (the tower stands on it); the jib reaches toward -Z (glTF)', sway=CR_SWAY(0.0),
                             note="The quay's timber derrick crane, 7.15 tall: a four-legged tower battered in from 2.3 at the foot to 1.1 at its head (5.2), girted and X-braced on every face, rope-bound at the joints, on a granite plinth 2.8 square. "
                                  'A post through the head carries the jib, slanting up to 6.85 and reaching 4.55 out toward -Z (glTF), on a strut and a tie, and a tail beam with a box of stones behind (+Z). '
                                  'A rope runs from the winch on the back face over the head and down from the jib\'s sheave to a block and hook hanging a net of sacks 1.3 tall (it sways a little). '
                                  'Stand it at the quay\'s seaward corner, the jib over the water: it is the quay\'s silhouette. Hides about 11 cells, mostly water.'),
        'crane_derrick_b': L('crane', front=True, place=CRN, variant_of='crane_derrick_a', origin='bottom centre of the plinth', sway=CR_SWAY(-90.0),
                             note='The same crane with the jib swung along the quay, toward +X (glTF), the net hung over the quay top: a load just lifted out of a ship or about to go in.'),
    })
    M['ship_wreck_reef_a'] = L('wreck', front=True, place=['reef', 'sea', 'offshore', 'headland', 'shore_rocks'], attach=['water'],
                               origin='the harbour frame, as the boats: y 0 is ground level, the water at -0.30; the hull goes 1.9 under it. Long axis along X, the bow +X',
                               note='A merchant ship of the Kestrel\'s lines broken in two on the reef, 18 long and 8 across with the wreckage, the foremast\'s broken head 9.6 up. '
                                    'The bow section is pitched up with its forefoot on a few wet rocks, the stern section heeled over and settling at the break, water between them; '
                                    'the strakes end ragged at the split, planks are gone over the ribs and the dark hold, the deck is holed. The mainmast is snapped at its stump with its top '
                                    'lying out into the water, the foremast leans to the side with its yard fallen across it and a torn sail hanging, a mizzen stub aft; planks and a cask adrift. '
                                    'Seen from the deck sailing past and from the headland. The few rocks are enough to stand alone; lay it along rock_reef_a for the rest of the reef. Not walkable. Still: it doesn\'t bob.')
    GRAVES = ['grave_variety_a', 'grave_variety_b', 'grave_variety_c', 'grave_variety_d']
    YARD = ['churchyard', 'chapel_close']
    HG_SET = ['headstone_granite_a', 'headstone_granite_b', 'headstone_granite_c', 'headstone_granite_d']
    for k_, note in (('a', 'An old pale granite headstone, round-headed, 0.56 wide and 0.85 out of the turf, 0.13 thick with soft cut edges, tipped back and over to the left. Yellow-ochre lichen crusts on the face and over the back of the head, a worn three-line inscription. Its face is -Z (glTF); heaved sod and tufts round its foot. Reads light against the turf, where headstone_a/b go dark.'),
                     ('b', 'A broad granite slab with a flat, shouldered top, 0.60 wide and 0.76 out of the turf, leaning forward: lichen at a top corner and low on the face, a two-line inscription.'),
                     ('c', 'A small plain granite cross 0.80 tall, its shaft and arms thick, on a sunk base block, leaning to the right; lichen on the shaft and an arm.'),
                     ('d', 'A low granite marker, a squat block 0.31 out of the turf with a rounded top, tipped back, one initial cut on it, lichen over the top.')):
        M[f'headstone_granite_{k_}'] = L('chapel', slot='prop_ground', set=HG_SET, origin='bottom centre (where the stone meets the turf)', place=YARD + ['island'],
                                         note=note, **({'variant_of': 'headstone_granite_a'} if k_ != 'a' else {}))
    M.update({
        'grave_variety_a': L('chapel', slot='prop_ground', set=GRAVES, origin='bottom centre (where the stone meets the turf)', place=YARD,
                             note='An old slate headstone, 0.6 wide, sunk to 0.8 and tipped back and over to the right, with a shouldered top and a raised border round its panel. Its face is -Z (glTF). Heaved sod and grass round its foot.'),
        'grave_variety_b': L('chapel', slot='prop_ground', set=GRAVES, variant_of='grave_variety_a', origin='bottom centre', place=YARD,
                             note='A weathered timber cross 1.2 tall, leaning, its arm sagged to one side, in a little heap of stones. Face -Z (glTF).'),
        'grave_variety_c': L('chapel', slot='prop_ground', set=GRAVES, variant_of='grave_variety_a', origin='bottom centre of the mound', place=YARD,
                             note='A turfed grave mound 0.8 x 1.8 (long axis along the glTF Z) in a kerb of rough stones with one missing, and a rough moorstone 0.6 tall at its head (-Z in glTF).'),
        'grave_variety_d': L('chapel', slot='prop_ground', set=GRAVES, front=True, origin='bottom centre of the bole', place=YARD + ['old_road'], attach=['yard'],
                             fade_box=[-2.5, 1.2, -2.5, 2.5, 4.6, 2.5],
                             note='The churchyard yew: old, dark and spreading, 4.9 across and 4.1 tall. A short fluted bole splits at 1.3 into three limbs under a heaped crown that hangs to 0.8 at the back and sides and lifts at the front (-Z in glTF) to show the trunk. Stand it at a corner of the yard, its front to the path.'),
    })
    RUIN = ['cottage_ruin_a', 'cottage_ruin_b', 'cottage_ruin_c', 'net_loft_ruin_a']
    M.update({
        'cottage_ruin_a': L('hamlet_ruin', front=True, set=RUIN, origin='bottom centre of the footprint', place=['abandoned_hamlet', 'ruins', 'moor', 'shore'],
                            note='A roofless granite croft 7.5 x 5.0: rubble walls 0.55 thick to 2.45, both gables standing to 4.75 with ashlar coping, an empty chimney on the -X gable (to 5.5) over the old hearth inside it. '
                                 'The front (-Z in glTF) has the doorway (1.0 x 1.95 under its lintel, sill stone) between two window holes under lintels; the back one small window. The front +X corner has fallen into a rubble spill, out over the ground and in onto the floor, and that gable stands broken at the front. Nettles and bramble inside and round the walls. Walk in through the doorway or over the spill.'),
        'cottage_ruin_b': L('hamlet_ruin', front=True, set=RUIN, variant_of='cottage_ruin_a', origin='bottom centre of the footprint', place=['abandoned_hamlet', 'ruins', 'moor', 'shore'],
                            note='The same croft further gone: only the back and the two end walls stand, 1.0-2.05 high and falling toward the front, no gables; the hearth on the -X end. The front wall is a footing course in the grass with two gaps, its stones spilled out in front (-Z). Nettles and bramble inside.'),
        'cottage_ruin_c': L('hamlet_ruin', set=RUIN, variant_of='cottage_ruin_a', origin='bottom centre of the footprint', place=['abandoned_hamlet', 'ruins', 'moor', 'machair'],
                            note='The croft as a footprint: walls knee-high (0.45-0.6), turfed over, a doorway gap at the front (-Z), grass inside, a few stones and weeds round it.'),
        'net_loft_ruin_a': L('hamlet_ruin', front=True, set=RUIN, origin='bottom centre (between the posts, at the ground)', place=['abandoned_hamlet', 'shore', 'landing', 'ruins'],
                             note='The bare timber frame of a two-storey net loft, 5.0 x 3.5 on stone pads: six posts (the front middle one broken off at 3.1), floor beams at 2.4 with a few joists and boards left at the -X end, wall plates at 4.5, two rafter pairs and a broken ridge to 6.3. '
                                  'A few tarred boards still nailed on the upper back wall, others hanging askew off their top nail at the front and back, one leaning on the +X end and two fallen in front; a scrap of net over the front floor beam.'),
    })
    CG = ['chapel_gable_front_rubble_a', 'chapel_gable_back_rubble_a']
    CGO = ("the end wall's outer face at ground, on the ridge line: the nave (7.5 span, wall_rubble_* bays, "
           "roof_gable40_s75_strip in 40-degree slate) runs back from it along +Z in glTF; its corners are wall_corner_out_rubble_a")
    M.update({
        'chapel_gable_front_rubble_a': L('chapel', front=True, set=CG, origin=CGO, replaces=['gable_rubble_s75_a', 'wall_rubble_a', 'wall_rubble_door_l', 'wall_rubble_door_r'],
                                         fits='roof_gable40_s75_strip', covers_inward=1.25, place=['chapel_west_end'],
                                         note='The island chapel\'s west front, 7.5 wide (8.4 with the kneelers and eaves) and 10.2 to the cross: the 5.0 of rubble wall between the corners, a round-arched doorway 1.2 x 2.7 '
                                              'in the middle (dressed granite voussoirs and jambs, a granite step, a plank door set back with strap hinges), and over the wall top '
                                              'the gable carried up past the slates as a parapet, granite kneelers at its feet and coping stones up both rakes. A rubble bell-cote '
                                              'rises from the apex: one round-arched opening with the bronze bell, a granite gabled cap and a cross. Behind the parapet the last 1.25 '
                                              'of the slate roof, so it replaces gable_rubble_s75_a and the two bays under it; use with #stone_slate like the walls.'),
        'chapel_gable_back_rubble_a': L('chapel', front=True, set=CG, variant_of='chapel_gable_front_rubble_a', origin=CGO, replaces=['gable_rubble_s75_a', 'wall_rubble_a', 'wall_rubble_b'],
                                        fits='roof_gable40_s75_strip', covers_inward=1.25, place=['chapel_east_end'],
                                        note='The chapel\'s east end to match: the same wall and coped parapet gable, no doorway or bell-cote, 8.1 to its cross; a tall narrow round-headed '
                                             'lancet (0.46 x 1.95, sill at 2.55) centred, deep set in a granite surround, and a small cross on an apex stone. Replaces '
                                             'gable_rubble_s75_a and the two bays under it.'),
    })
    GABLE = ['cottage_ruin_gable_a', 'cottage_ruin_gable_b', 'cottage_ruin_gable_c']
    GP = ['abandoned_hamlet', 'ruins', 'moor', 'heath']
    M.update({
        'cottage_ruin_gable_a': L('hamlet_ruin', front=True, set=GABLE, origin='bottom centre of the wall', place=GP,
                                  note='A freestanding ruined gable end of a granite cottage, 5.0 long and 0.6 thick (about 5.6 x 1.6 with the rubble), the left slope standing to 4.45 with a kneeler and two coping stones, the apex and right slope broken away. '
                                       'A round-arched doorway 1.0 x 2.05 with a dressed voussoir ring and step stone, and a small round-headed window high on the right; ragged stubs of the side walls at both ends. Grass and heather along the broken wall head, rubble and heather at the foot. '
                                       'Its front is -Z (glTF) but both faces are finished: walk through the doorway.'),
        'cottage_ruin_gable_b': L('hamlet_ruin', front=True, set=GABLE, variant_of='cottage_ruin_gable_a', origin='bottom centre of the arch', place=GP,
                                  note='Lower: only the arched doorway standing, 2.5 of wall to 2.85 falling away either side, a knee-high footing running on to +X; rubble, grass and heather.'),
        'cottage_ruin_gable_c': L('hamlet_ruin', set=GABLE, variant_of='cottage_ruin_gable_a', origin='bottom centre of the front wall (the corner is at -1.5 along X)', place=GP,
                                  note='A corner: a front wall 3.0 long to 3.25 with a round-arched window (0.63 wide, sill at 1.1), meeting a side wall running 2.2 back (+Z in glTF) at its -X end, dressed quoins up the corner; both heads broken and grassed, heather inside the angle.'),
    })
    M.update(castle_meta(L))
    return M
exec(open(os.path.join(HERE, 'castle.py')).read())   # the castle's keep and yard buildings, in their own file
META['pieces'] = meta()
trades_meta(META['pieces'])
fountains_meta(META['pieces'])
market_meta(META['pieces'])
weighhouse_meta(META['pieces'])
ropewalk_meta(META['pieces'])
cottage_land_meta(META['pieces'])
fishery_land_meta(META['pieces'])

LAYER = {
    # on a roof: the bell-cote and cross on a ridge, the church's spire or cap on its tower, the windmill's cap and sails
    'bellcote_a': 'roof', 'cross_ridge_a': 'roof', 'spire_a': 'roof', 'tower_cap_a': 'roof', 'windmill_cap_a': 'roof', 'windmill_sails_a': 'roof',
    # one structure from the ground up: the church tower, the windmill's tower and its stage, the inn's two-storey
    # gallery, the roofed lychgate
    'tower_church_a': 'whole', 'tower_mage_base_a': 'whole', 'tower_mage_shaft_a': 'whole', 'tower_mage_top_a': 'roof', 'windmill_tower_a': 'whole', 'windmill_gallery_a': 'whole', 'inn_gallery_a': 'whole', 'lychgate_a': 'whole',
    'tower_bell_slender_a': 'whole', 'tower_bell_slender_b': 'whole', 'tower_bell_slender_base_a': 'whole', 'tower_bell_slender_shaft_a': 'whole',
    'tower_bell_slender_shaft_b': 'whole', 'tower_bell_slender_top_a': 'roof',
    'shed_open_bay_a': 'whole', 'shed_open_end_a': 'whole', 'shed_open_bay_b': 'whole', 'hull_beached_a': 'whole', 'ship_cog_a': 'whole', 'ship_cargo_a': 'whole', 'ship_hull_stripped_a': 'whole', 'lighthouse_a': 'whole', 'water_tower_a': 'whole',
    'cottage_ruin_a': 'whole', 'cottage_ruin_b': 'whole', 'net_loft_ruin_a': 'whole', 'sea_arch_a': 'whole',
    'chapel_gable_front_rubble_a': 'whole', 'chapel_gable_back_rubble_a': 'whole',
    'cottage_ruin_gable_a': 'whole', 'cottage_ruin_gable_b': 'whole', 'cottage_ruin_gable_c': 'whole',
    'grave_variety_d': 'whole',   # a tree: faded with its fade_box
    'ship_wreck_reef_a': 'whole',
    'crane_derrick_a': 'whole', 'crane_derrick_b': 'whole',
    'mine_adit_a': 'whole', 'granary_staddles_a': 'ground', 'granary_steps_a': 'ground', 'barn_buttress_a': 'ground',
    'ship_deck_a': 'whole', 'ship_deck_hull_a': 'whole', 'ship_deck_rig_a': 'roof',   # the cargo stands on the deck: ground
}
LAYER.update(CASTLE_LAYER)
LAYER.update(FOUNTAIN_LAYER)
LAYER.update(MARKET_LAYER)
LAYER.update(ROPEWALK_LAYER)
LAYER.update({'privy_a': 'whole', 'privy_b': 'whole', 'smokehouse_a': 'whole'})
def layer(name, m, lo, hi):
    """kit.json `layer`: doors, the market hall's posts and plates (the ground storey's frame), the wheel, stones: `ground`."""
    return LAYER.get(name, 'ground')

if __name__ == '__main__':
    run('landmarks', build, META, layer=layer, occluders=True)
