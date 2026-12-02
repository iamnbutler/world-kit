"""Family: ground. Path and cobble surfaces, kerbs, edges, transitions, steps,
doorstep aprons. See docs/brief-lines-ground.md and families/ground/README.md.

  blender -b -P families/ground/build.py     (or: make build FAMILY=ground)

Frames (Blender, Z up; glTF turns +Y into -Z):
- Tiles: 2.5 x 2.5, top face at z = 0, 0.06 thick below it. Origin: the centre of the top face.
- Edges, kerbs, retaining walls, steps: run along X, 2.5 long. Origin: the middle of the tile
  edge they sit on, at ground (z = 0). The surface they border lies on -Y (glTF +Z); the other
  side, +Y (glTF -Z), is "outside", like a line piece's outer face.
- Corners: origin on the corner of the two edge lines; outward faces +X and +Y (glTF +X, -Z).
  corner_out legs leave along -X and -Y (glTF -X, +Z); corner_in legs along +X and +Y.
- Aprons: the house door slice's origin (bottom centre of the slice's outer wall face), so an
  apron takes its slice's position and turn. It lies in front of the house's 0.15 step (which
  stands 0.30 out from the wall).
"""
import sys, os, random
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
from kitlib import *
import kitlib
sys.path.insert(0, os.path.join(HERE, '..', 'props'))
from parts import hull, add_hulls                # convex hulls (the props family's parts): the outcrops' rounded boulders
DRAW = {'__file__': os.path.join(HERE, 'draw.py'), '__name__': 'ground_draw'}
exec(open(os.path.join(HERE, 'draw.py')).read(), DRAW)

# drawings: 80 px = one 2.5 tile, so they tile seamlessly tile to tile
for k, f in {'stone.201': 'cobble_a', 'stone.202': 'cobble_b', 'stone.203': 'cobble_c', 'stone.204': 'flag_a',
             'dirt.201': 'path_a', 'dirt.202': 'path_b', 'dirt.203': 'path_c'}.items():
    MATS[k] = 'ground/' + f; kitlib.TILE_FOR[k] = 2.5
MATS['stone.209'] = None      # loose stones, flat
MATS['stone.208'] = 'ground/cobble_worn'; kitlib.TILE_FOR['stone.208'] = 2.5   # setts worn a step lighter
MATS['stone.205'] = 'ground/square_setts'; kitlib.TILE_FOR['stone.205'] = 2.5       # banded setts, one per tile
MATS['stone.206'] = 'ground/square_radial_5'; kitlib.TILE_FOR['stone.206'] = 5.0    # radial setts round a 5.0 centre
MATS['stone.207'] = 'ground/square_radial_10'; kitlib.TILE_FOR['stone.207'] = 10.0  # radial setts round a 10.0 centre
MATS['stone.210'] = 'ground/square_flags'; kitlib.TILE_FOR['stone.210'] = 2.5        # quiet flags in random bond, one per tile
MATS['stone.211'] = 'ground/square_strip'; kitlib.TILE_FOR['stone.211'] = 2.5        # pale dressed stone for the strips
MATS['dirt.230'] = 'ground/square_herringbone'; kitlib.TILE_FOR['dirt.230'] = 2.5    # herringbone brick, one per tile: old brick weathered brown (red is a colourway)
MATS['dirt.204'] = 'ground/tilled'; kitlib.TILE_FOR['dirt.204'] = 2.5   # ploughed soil, one drawing per field tile
MATS['dirt.205'] = 'ground/sand_dry'; kitlib.TILE_FOR['dirt.205'] = 2.5   # dry sea sand
MATS['dirt.206'] = 'ground/sand_wet'; kitlib.TILE_FOR['dirt.206'] = 2.5   # wet sand, ripple marks
MATS['bone.201'] = 'ground/foam'; kitlib.TILE_FOR['bone.201'] = 2.5       # surf: the bone ramp's light end
MATS['steel.201'] = 'ground/shallows'; kitlib.TILE_FOR['steel.201'] = 2.5 # shallow water over sand, lighter than the sea
MATS['stone.212'] = 'ground/rock_wet'                                     # sea rock below the tide line, dark
MATS['gold.201'] = 'ground/wheat'                                        # ripe wheat
for k_ in ('gold', 'purple', 'bone.209'): MATS[k_] = None                # ears, grapes, wildflowers: flat
MATS['grass.201'] = 'ground/tuft_grass'   # tufts
MATS['grass.202'] = 'ground/verge_grass'  # verge turf, matched to the lawn
MATS['pine'] = None           # moss, flat
MATS['ink.201'] = None        # the dark down a cellar stair: flat, no glass glints
MATS['stone.214'] = 'ground/granite'; kitlib.TILE_FOR['stone.214'] = 2.5       # jointed granite, a sea cliff's face
MATS['stone.215'] = 'ground/granite_wet'; kitlib.TILE_FOR['stone.215'] = 2.5   # the same, wet: a step darker
MATS['red.201'] = 'ground/thrift'; kitlib.TILE_FOR['red.201'] = 1.0             # sea pinks' heads
for k_ in ('purple', 'autumn.201', 'grass.203'): MATS[k_] = None          # flower beds: petals, autumn leaves, bed foliage (flat)
MATS['bone.202'] = 'ground/barnacles'; kitlib.TILE_FOR['bone.202'] = 2.5       # dead barnacles, bleached: the Stilling's mark
MATS['dirt.207'] = 'ground/kelp'; kitlib.TILE_FOR['dirt.207'] = 1.0             # brown wrack: dark olive-brown blades
MATS['dirt.208'] = 'ground/kelp_bed'; kitlib.TILE_FOR['dirt.208'] = 1.0         # kelp on the sea bed: the wrack, quiet (tide_weed_bed_a)
MATS['purple.201'] = 'vegetation/heather'                                    # heather in flower, the vegetation family's drawing (path steps)
MATS['stone.216'] = 'ground/granite_block'; kitlib.TILE_FOR['stone.216'] = 2.5       # dressed granite, the blocks' own stone (joints are the model's)
MATS['stone.217'] = 'ground/granite_block_wet'; kitlib.TILE_FOR['stone.217'] = 2.5   # the same, wet: a step darker
MATS['sage.201'] = 'vegetation/moss'             # lichen on the outcrops' granite (the tors' lichen)
MATS['heath.201'] = 'vegetation/heather_heath'   # heather's quiet mat (rule 9), the vegetation family's drawing
H = 1.25
TH = 0.06                     # tile thickness

def tile(mat): return [(mat, (-H, -H, -TH), (H, H, 0.0), None)]

def hexa(x, y, w, d):
    """A small rounded blob in plan (a stone or a tuft)."""
    return [(x - w / 2, y), (x - w / 4, y - d / 2), (x + w / 4, y - d / 2), (x + w / 2, y), (x + w / 4, y + d / 2), (x - w / 4, y + d / 2)]

def octo_(cx, cy, r):
    return [(cx + r * math.cos(math.radians(22.5 + 45 * i)), cy + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]

def stones(lst, z0=-0.03):
    """Loose stones: (x, y, w, d, top)."""
    return [('pxy', 'stone.209', hexa(x, y, w, d), z0, top) for x, y, w, d, top in lst]

def tufts(lst):
    """Grass tufts: (x, y, w, d, top). Two tiers so a tuft has a lit crown."""
    out = []
    for x, y, w, d, top in lst:
        out += [('pxy', 'grass.201', hexa(x, y, w, d), -0.03, top - 0.03), ('pxy', 'grass.201', hexa(x, y - 0.01, w * 0.6, d * 0.6), top - 0.035, top)]
    return out

# ---------------------------------------------------------------- kerbs
def kerb(L, lens, tops, tilt=(), chip=()):
    """Dressed kerb stones straddling the edge (y -0.16..0.12), joints 1.2 cm, tops 4.5-6 cm."""
    p, x = [], -L / 2
    for i, (l, t) in enumerate(zip(lens, tops)):
        x0, x1 = x + 0.006, x + l - 0.006
        if i in tilt:   # one end sunk: a sloped top
            p.append(('pxz', 'stone.001', [(x0, -0.10), (x1, -0.10), (x1, t), (x0, t - 0.035)], -0.16, 0.12, 1))
        elif i in chip:
            p += [('stone.001', (x0, -0.16, -0.10), (x1, 0.04, t), 'x'), ('stone.001', (x0, 0.04, -0.10), (x1, 0.12, t - 0.03), 'x')]
        else:
            p.append(('stone.001', (x0, -0.16, -0.10), (x1, 0.12, t), 'x'))
        x += l
    return p

# ---------------------------------------------------------------- retaining edge for a terrace
# A terrace is tiles placed 0.45 up (three 0.15 risers). Its edge: a rubble face 0.30 thick under
# a dressed coping that rises 2 cm over the terrace tiles, so the tile edge is hidden.
RT = 0.45
def retain(L):
    h = L / 2
    return [('stone', (-h, -0.30, -0.10), (h, 0.0, RT - 0.06), None),
            ('stone.001', (-h, -0.26, RT - 0.06), (h, 0.04, RT + 0.02), 'x')]

exec(open(os.path.join(HERE, 'farm.py')).read())   # more crops and the threshing floor (farm.py)

def build():
    P = []
    # ------------------------------------------------------------ tiles
    for v, m in (('a', 'stone.201'), ('b', 'stone.202'), ('c', 'stone.203')):
        P.append(piece(f'cobble_tile_{v}', tile(m)))
    for v, m in (('a', 'dirt.201'), ('b', 'dirt.202'), ('c', 'dirt.203')):
        P.append(piece(f'path_tile_{v}', tile(m)))
    P.append(piece('ground_flag_tile_a', tile('stone.204')))
    # Transition: cobbles on the outside half (+Y, glTF -Z), packed earth on the other, the
    # boundary broken by loose setts strayed onto the path. The halves meet at y = 0.10 without
    # overlapping (no shared face); strays stand 1 cm proud.
    tr = [('stone.201', (-H, 0.10, -TH), (H, H, 0.0), None), ('dirt.201', (-H, -H, -TH), (H, 0.10, 0.0), None)]
    # Lane surfaces (rows along X, so turn a tile along its lane): earth with a single run of setts
    # down the middle and a drain in it (the market's narrow lanes); flags with dressed edges (the
    # rich district's). Ruts are path_track_a/b (the poor district's).
    P.append(piece('path_lane_setts_a', [('dirt.202', (-H, -H, -TH), (H, -0.70, 0.0), None), ('stone.201', (-H, -0.70, -TH), (H, 0.70, 0.0), None),
                                         ('dirt.202', (-H, 0.70, -TH), (H, H, 0.0), None),
                                         ('stone.001', (-H, -0.10, -0.03), (H, 0.10, 0.004), 'x'), ('stone.209', (-H, -0.04, -0.02), (H, 0.04, 0.007), 'x')]
                   + tufts([(-0.90, -0.80, 0.24, 0.14, 0.04), (0.60, 0.82, 0.22, 0.12, 0.04)])))
    P.append(piece('path_lane_setts_b', [('dirt.202', (-H, -H, -TH), (H, -0.70, 0.0), None), ('stone.201', (-H, -0.70, -TH), (H, 0.70, 0.0), None),
                                         ('dirt.202', (-H, 0.70, -TH), (H, H, 0.0), None),
                                         ('stone.001', (-H, -0.10, -0.03), (H, 0.10, 0.004), 'x'), ('stone.209', (-H, -0.04, -0.02), (H, 0.04, 0.007), 'x'),
                                         ('stone.001', (-0.30, -0.30, -0.03), (0.30, 0.30, 0.008), None), ('steel', (-0.22, -0.22, -0.02), (0.22, 0.22, 0.010), None)]
                   + [('ink', (-0.18 + 0.09 * k, -0.20, -0.01), (-0.15 + 0.09 * k, 0.20, 0.011), None) for k in range(5)]))   # with a drain grate
    P.append(piece('path_lane_flags_a', [('stone.204', (-H, -1.05, -TH), (H, 1.05, 0.0), None), ('stone.001', (-H, -H, -TH), (H, -1.05, 0.006), 'x'),
                                         ('stone.001', (-H, 1.05, -TH), (H, H, 0.006), 'x')]))
    P.append(piece('ground_cobble_path_a', tr + stones([
        (-1.02, 0.00, 0.20, 0.16, 0.012), (-0.70, -0.08, 0.22, 0.18, 0.010), (-0.31, 0.02, 0.18, 0.15, 0.012), (-0.48, -0.30, 0.16, 0.13, 0.008),
        (0.05, -0.04, 0.22, 0.17, 0.010), (0.38, -0.12, 0.18, 0.15, 0.012), (0.72, 0.00, 0.20, 0.16, 0.010), (0.60, -0.42, 0.15, 0.12, 0.008),
        (1.05, -0.10, 0.20, 0.17, 0.012), (-0.95, -0.55, 0.14, 0.11, 0.008), (0.20, -0.70, 0.13, 0.10, 0.008)])))
    P.append(piece('ground_cobble_path_b', tr + stones([
        (-1.10, -0.06, 0.20, 0.16, 0.010), (-0.80, 0.02, 0.18, 0.15, 0.012), (-0.52, -0.14, 0.22, 0.17, 0.010), (-0.15, 0.00, 0.20, 0.16, 0.012),
        (-0.20, -0.48, 0.15, 0.12, 0.008), (0.25, -0.06, 0.20, 0.16, 0.010), (0.55, 0.02, 0.18, 0.15, 0.012), (0.90, -0.16, 0.22, 0.18, 0.010),
        (1.10, -0.60, 0.14, 0.11, 0.008), (-0.70, -0.85, 0.13, 0.10, 0.008)])))
    # ------------------------------------------------------------ kerbs
    P.append(piece('kerb_a', kerb(2.5, [0.55, 0.48, 0.62, 0.40, 0.45], [0.050, 0.060, 0.045, 0.058, 0.050])))
    P.append(piece('kerb_b', kerb(2.5, [0.42, 0.58, 0.50, 0.38, 0.62], [0.055, 0.045, 0.060, 0.050, 0.048], tilt=(1,), chip=(3,))))
    P.append(piece('kerb_short_a', kerb(1.25, [0.40, 0.45, 0.40], [0.052, 0.046, 0.058])))
    kc = [('stone.001', (-0.18, -0.18, -0.10), (0.14, 0.14, 0.068), None)]   # one square corner stone over the meeting square
    P.append(piece('kerb_corner_a', kc))
    # ------------------------------------------------------------ edges onto grass
    # Laid where a surface stops at the lawn: setts or earth thinning out past the edge, grass
    # tufts lapping over it. Use with the procedural ground dropped to groundY -0.08 (or real grass
    # tiles), so the tile's 6 cm edge reads as a lip.
    # The boundary wanders (CRITIQUE.md 4.1): each piece follows a profile b(x), sampled every 0.25,
    # up to 0.3 either side of the tile line and back to 0 at both ends so any piece meets any other.
    # Where b > 0 the surface runs out onto the lawn (a slab of the surface's drawing, its lip into
    # the lawn at -0.08); where b < 0 the lawn's turf laps over the tile. A few tufts sit on the line,
    # and cobbles drop a stray sett or two where they bulge. Placement mirrors them (scale x -1), so
    # four profiles give eight edges and neighbours never match (gen/edges.ts).
    EDGE_B = {'a': [0, .10, .22, .28, .18, .02, -.12, -.22, -.18, -.08, 0], 'b': [0, -.10, -.20, -.27, -.14, .04, .16, .24, .20, .08, 0],
              'c': [0, .06, .14, .07, -.08, -.20, -.28, -.16, .02, .12, 0], 'd': [0, -.06, .03, .16, .28, .22, .08, -.06, -.18, -.12, 0]}
    EX = [-1.25 + 0.25 * i for i in range(11)]
    def bx(prof, x):
        i = min(9, int((x + 1.25) / 0.25)); t = (x - EX[i]) / 0.25
        return prof[i] * (1 - t) + prof[i + 1] * t
    def wander(prof, surf_mat, strays=True, earth=None):
        out = []
        for i in range(10):
            x0, x1, b0, b1 = EX[i], EX[i + 1], prof[i], prof[i + 1]
            cuts = [(x0, b0)]
            if b0 * b1 < 0: xc = x0 + (x1 - x0) * b0 / (b0 - b1); cuts.append((xc, 0.0))
            cuts.append((x1, b1))
            for (xa, ba), (xb, bb) in zip(cuts, cuts[1:]):
                if ba > 0.001 or bb > 0.001:      # the surface out onto the lawn
                    out.append(('pxy', surf_mat, [(xa, 0.0), (xb, 0.0), (xb, max(bb, 0)), (xa, max(ba, 0))], -0.09, 0.0))
                if ba < -0.001 or bb < -0.001:    # turf over the tile
                    out.append(('pxy', 'grass.202', [(xa, min(ba, 0)), (xb, min(bb, 0)), (xb, 0.02), (xa, 0.02)], -0.10, 0.008))
        if earth:                                 # a strip of bare earth between stone and grass
            for i in range(10):
                x0, x1 = EX[i], EX[i + 1]
                out.append(('pxy', 'dirt.202', [(x0, prof[i]), (x1, prof[i + 1]), (x1, prof[i + 1] + earth[i + 1]), (x0, prof[i] + earth[i])], -0.095, 0.004))
        # tufts on the line, where the turf meets the surface
        tx = [-0.95, -0.30, 0.40, 1.00]
        out += tufts([(x, bx(prof, x) + (earth[int((x + 1.25) / 0.25)] if earth else 0) + 0.04, 0.22 + 0.06 * (k % 2), 0.14, 0.05) for k, x in enumerate(tx)])
        if strays:
            big = max(range(11), key=lambda i: prof[i])
            if prof[big] > 0.1:
                out += stones([(EX[big] - 0.12, prof[big] + 0.16, 0.15, 0.12, -0.012), (EX[big] + 0.20, prof[big] + 0.30, 0.12, 0.10, -0.016)], z0=-0.09)
        return out
    for v, prof in EDGE_B.items():
        P.append(piece(f'edge_cobble_grass_{v}', wander(prof, 'stone.201')))
        P.append(piece(f'edge_path_grass_{v}', wander(prof, 'dirt.201', strays=False)))
    # Grass giving way to sand above a beach (request edge_sand_grass_a): the path edge's
    # wander with dry sand (ground_sand_tile_a's drawing) as the surface, so it meets a sand tile
    # flush on -Y and the lawn on +Y. Tufts of dune grass straggle out onto the sand, thinning
    # and shrinking to a lone one about 0.9 out; a few scrapes of blown sand lie in the turf.
    def sand_edge(prof, seed, scrapes):
        rnd, out = random.Random(seed), wander(prof, 'dirt.205', strays=False)
        for k in range(5):                        # low turf lobes just past the line: the lawn breaking up
            x = -1.0 + 0.5 * k + 0.15 * (rnd.random() - 0.5)
            out.append(('pxy', 'grass.202', hexa(x, min(bx(prof, x), 0.0) - 0.08, 0.30 + 0.12 * rnd.random(), 0.22), -0.03, 0.006))
        for band, n, w, top in ((0.16, 6, 0.26, 0.065), (0.40, 4, 0.20, 0.05), (0.64, 2, 0.15, 0.04), (0.90, 1, 0.12, 0.035)):
            for k in range(n):
                x = -1.05 + 2.1 * (k + 0.2 + 0.6 * rnd.random()) / n
                y = min(bx(prof, x), 0.0) - band - 0.08 * rnd.random()
                out += tufts([(x, y, w * (0.85 + 0.3 * rnd.random()), w * 0.6, top)])
        out += [('pxy', 'dirt.205', hexa(x, y, w, d), -0.10, -0.072) for x, y, w, d in scrapes]
        return out
    P.append(piece('edge_sand_grass_a', sand_edge(EDGE_B['a'], 54, [(-0.70, 0.42, 0.34, 0.16), (0.55, 0.30, 0.26, 0.14), (0.20, 0.62, 0.18, 0.10)])))
    P.append(piece('edge_sand_grass_b', sand_edge(EDGE_B['c'], 55, [(-0.25, 0.48, 0.30, 0.15), (0.90, 0.40, 0.22, 0.12)])))
    # bare earth 0.3-0.6 wide between the setts and the grass, thinning to nothing at the ends
    P.append(piece('edge_cobble_grass_earth_a', wander([0, .04, .08, .06, -.02, -.06, -.02, .04, .06, .02, 0], 'stone.201', strays=False,
                                                       earth=[0.0, 0.22, 0.38, 0.52, 0.60, 0.55, 0.45, 0.48, 0.40, 0.22, 0.0])))
    # Corners for the grass edges, in the corner frame (outward faces +X and +Y here, glTF +X, -Z).
    # Outer (the road turns a convex corner, the lawn wraps round it): the surface is the quadrant
    # x < 0, y < 0; a big tuft on the point, smaller ones and stray stones out in the lawn.
    # Inner (two lanes meet, the lawn is a notch): the lawn is the quadrant x > 0, y > 0; tufts
    # fill the notch's point and lap onto both lanes.
    P.append(piece('edge_path_grass_corner_out_a', tufts([(0.0, 0.0, 0.44, 0.30, 0.09), (0.22, -0.18, 0.26, 0.16, 0.06), (-0.20, 0.20, 0.28, 0.16, 0.06), (0.30, 0.28, 0.18, 0.12, 0.05)])
                   + stones([(0.42, 0.10, 0.12, 0.10, -0.02), (0.12, 0.45, 0.13, 0.10, -0.02)], z0=-0.09)))
    P.append(piece('edge_path_grass_corner_in_a', tufts([(0.06, 0.06, 0.40, 0.28, 0.08), (-0.12, 0.20, 0.30, 0.18, 0.07), (0.22, -0.12, 0.30, 0.18, 0.07), (-0.16, -0.10, 0.20, 0.12, 0.05),
                                                         (0.36, 0.30, 0.24, 0.14, 0.06)])))
    P.append(piece('edge_cobble_grass_corner_out_a', stones([(0.14, 0.10, 0.20, 0.16, 0.004), (0.40, 0.22, 0.16, 0.13, -0.006), (0.10, 0.42, 0.18, 0.14, -0.004),
                                                               (0.48, -0.20, 0.15, 0.12, -0.008), (-0.22, 0.46, 0.14, 0.11, -0.010)], z0=-0.09)
                   + tufts([(0.02, 0.02, 0.34, 0.22, 0.07), (0.30, -0.06, 0.22, 0.14, 0.05), (-0.08, 0.28, 0.24, 0.14, 0.05)])))
    P.append(piece('edge_cobble_grass_corner_in_a', stones([(0.22, 0.20, 0.18, 0.15, 0.002), (0.45, 0.10, 0.15, 0.12, -0.008), (0.10, 0.46, 0.16, 0.13, -0.008)], z0=-0.09)
                   + tufts([(0.04, 0.04, 0.32, 0.22, 0.07), (-0.10, 0.18, 0.24, 0.14, 0.05), (0.18, -0.10, 0.24, 0.14, 0.05)])))
    # Seam: where a lane meets a square side-on with no transition tile. A line of larger dressed
    # setts along the seam, flush (1 cm proud), and loose setts strayed onto the path. Cobbles
    # on the outside (-Z), the path on +Z, like the transition tile.
    def seam(lens, strays, gaps=()):
        p, x = [], -sum(lens) / 2
        for i, l in enumerate(lens):
            if i not in gaps: p.append(('stone.001', (x + 0.008, -0.10, -0.03), (x + l - 0.008, 0.12, 0.010), 'x'))
            x += l
        return p + stones(strays)
    P.append(piece('edge_cobble_path_a', seam([0.30, 0.26, 0.34, 0.28, 0.32, 0.24, 0.30, 0.26, 0.20],
        [(-0.90, -0.30, 0.18, 0.15, 0.012), (-0.30, -0.22, 0.20, 0.16, 0.010), (0.25, -0.40, 0.15, 0.12, 0.008), (0.80, -0.25, 0.18, 0.15, 0.012), (1.10, -0.55, 0.13, 0.10, 0.008)])))
    P.append(piece('edge_cobble_path_b', seam([0.24, 0.32, 0.28, 0.30, 0.26, 0.34, 0.22, 0.30, 0.24],
        [(-1.05, -0.24, 0.20, 0.16, 0.010), (-0.55, -0.45, 0.14, 0.11, 0.008), (0.05, -0.26, 0.18, 0.15, 0.012), (0.60, -0.20, 0.20, 0.16, 0.010)], gaps=(3,))
        + tufts([(-0.35, 0.02, 0.18, 0.10, 0.04)])))
    P.append(piece('edge_cobble_path_short_a', seam([0.3125] * 4, [(-0.20, -0.28, 0.18, 0.15, 0.012), (0.35, -0.42, 0.14, 0.11, 0.008)])))

    # Passage floors through the town-wall gatehouse (gate_townwall_a, passage 2.6 wide, 3.1
    # through): same origin and turn as the gate. Setts or earth 6 mm proud, so a lane's tiles can
    # run under it, with a worn threshold of dressed stones at both mouths.
    for kind, mat in (('cobble', 'stone.201'), ('path', 'dirt.202')):
        P.append(piece(f'ground_passage_{kind}_a', [(mat, (-1.30, -2.25, -0.03), (1.30, 0.85, 0.006), None),
            ('stone.001', (-1.30, 0.62, -0.03), (1.30, 0.85, 0.018), 'x'), ('stone.001', (-1.30, -2.25, -0.03), (1.30, -2.02, 0.018), 'x')]))

    # ------------------------------------------------------------ grass verges
    # Turf laid along a paving edge to break the straight line where paving meets the lawn shader:
    # a strip that starts on the paving (just above it, y 0.008) and slopes down into the lawn
    # (to -0.075 at 0.45 out, just above the shader at -0.08), with lobes of turf reaching
    # 0.05-0.22 onto the paving and a few lighter tufts on the lip. Paving on +Z, lawn on -Z.
    def verge(lobes, tf, L=2.5):
        h = L / 2
        p = [('ext', 'grass.202', [(-0.02, -0.14), (0.45, -0.14), (0.45, -0.115), (-0.02, 0.008)], -h, h, 4)]   # dips under the lawn (-0.08) about 0.3 out: no outer edge to outline
        p += [('pxy', 'grass.202', hexa(x, -dd * 0.8 + 0.02, w * 1.3, dd * 1.6), -0.10, 0.008 + 0.002 * (i % 3)) for i, (x, w, dd) in enumerate(lobes)]   # lobes reach 0.2-0.7 onto the paving
        return p + tufts(tf)
    P.append(piece('edge_verge_a', verge([(-1.05, 0.40, 0.30), (-0.45, 0.30, 0.18), (0.15, 0.50, 0.40), (0.80, 0.34, 0.22), (1.18, 0.20, 0.14)],
                                         [(-0.70, -0.04, 0.26, 0.16, 0.05), (0.45, -0.10, 0.30, 0.18, 0.06), (1.00, 0.00, 0.20, 0.12, 0.04)])))
    P.append(piece('edge_verge_b', verge([(-1.15, 0.24, 0.16), (-0.70, 0.46, 0.36), (-0.05, 0.30, 0.20), (0.50, 0.52, 0.44), (1.05, 0.30, 0.20)],
                                         [(-0.35, -0.02, 0.22, 0.14, 0.05), (0.25, -0.16, 0.28, 0.16, 0.06), (0.95, -0.06, 0.24, 0.14, 0.05)])))
    P.append(piece('edge_verge_c', verge([(-0.95, 0.56, 0.44), (-0.25, 0.28, 0.16), (0.30, 0.36, 0.26), (0.95, 0.46, 0.34)],
                                         [(-1.05, -0.12, 0.28, 0.18, 0.06), (0.05, -0.02, 0.22, 0.14, 0.04), (0.70, -0.10, 0.26, 0.16, 0.05)])))
    P.append(piece('edge_verge_short_a', verge([(-0.40, 0.36, 0.26), (0.25, 0.42, 0.30)], [(-0.05, -0.06, 0.24, 0.14, 0.05)], L=1.25)))
    # Corner: a round of turf over the corner point that closes either turn
    P.append(piece('edge_verge_corner_a', [('pxy', 'grass.202', octo_(-0.02, -0.02, 0.36), -0.10, 0.010), ('pxy', 'grass.202', octo_(0.10, 0.10, 0.40), -0.10, -0.03)]
                                          + tufts([(-0.10, -0.08, 0.24, 0.16, 0.05)])))

    # ------------------------------------------------------------ terrace edge, steps
    P.append(piece('edge_retain_a', retain(2.5)))
    P.append(piece('edge_retain_short_a', retain(1.25)))
    rc = [('stone', (-0.30, -0.30, -0.10), (0.0, 0.0, RT - 0.06), None), ('stone.001', (-0.28, -0.28, RT - 0.06), (0.06, 0.06, RT + 0.03), None)]
    P.append(piece('edge_retain_corner_a', rc))
    # A single 0.15 step, 0.35 deep, standing out from a 0.15 raise (or free, as a mounting step).
    P.append(piece('step_stone_a', [('stone.001', (-H, -0.02, -0.06), (H, 0.35, 0.15), 'x')]))
    # b: worn hollow in the middle of the tread, a chipped nosing at one end
    P.append(piece('step_stone_b', [('stone.001', (-H, -0.02, -0.06), (-0.45, 0.35, 0.15), 'x'), ('stone.001', (-0.45, -0.02, -0.06), (0.45, 0.35, 0.138), 'x'),
                                    ('stone.001', (0.45, -0.02, -0.06), (0.95, 0.35, 0.15), 'x'), ('stone.001', (0.95, -0.02, -0.06), (H, 0.27, 0.15), 'x'),
                                    ('stone.001', (0.95, 0.27, -0.06), (H, 0.35, 0.12), 'x')]))
    # Flight of three risers from the ground to a 0.45 terrace, replacing one retaining edge span:
    # treads 0.30 deep stepping out from the terrace edge, stepped cheek walls either side.
    fl = []
    for k in range(3):
        y0, y1, top = -0.02 + 0.30 * k, 0.32 + 0.30 * k, RT - 0.15 * k
        fl += [('stone.001', (-1.10, y0, -0.06), (1.10, y1, top), 'x'),
               ('stone', (-H, y0, -0.10), (-1.10, y1, top + 0.08), None), ('stone', (1.10, y0, -0.10), (H, y1, top + 0.08), None),
               ('stone.001', (-H - 0.02, y0, top + 0.08), (-1.08, y1, top + 0.13), 'y'), ('stone.001', (1.08, y0, top + 0.08), (H + 0.02, y1, top + 0.13), 'y')]
    P.append(piece('step_flight3_a', fl))
    # ------------------------------------------------------------ doorstep aprons
    # Flagstones on the ground in front of the house's step (which reaches 0.30 out from the wall),
    # 2 cm proud of the street. Per door slice: the middle runs a full 1.0 out; the left and right
    # slices step back away from the door, so the apron fans out from the threshold.
    # Left/right as seen from outside (+Y): the left slice's door side is -X.
    Y0 = 0.28
    def apron(mat, cuts, top=0.02):
        return [(mat, (x0, Y0, -0.03), (x1, y1, top), None) for x0, x1, y1 in cuts]
    AP_L = [(-0.625, -0.10, 1.30), (-0.10, 0.36, 0.98), (0.36, 0.625, 0.66)]
    AP_M = [(-0.625, 0.625, 1.30)]
    AP_R = [(-x1, -x0, y1) for x0, x1, y1 in AP_L]
    P.append(piece('apron_flag_l', apron('stone.204', AP_L)))
    P.append(piece('apron_flag_m', apron('stone.204', AP_M)))
    P.append(piece('apron_flag_r', apron('stone.204', AP_R)))
    # Worn earth fan for doors onto grass: one cm proud, a stone set by the step
    P.append(piece('apron_path_l', apron('dirt.202', AP_L, 0.01) + stones([(0.30, 0.45, 0.20, 0.15, 0.025)])))
    P.append(piece('apron_path_m', apron('dirt.202', AP_M, 0.01)))
    # Farm track: a tile of packed earth with two wheel ruts along X (2 cm sunk, wet and dark) and
    # a grassy crown between them. Strips meet without overlapping. Continues tile to tile along X.
    def track(tf):
        return [('dirt.202', (-H, -H, -TH), (H, -0.62, 0.0), None), ('dirt.204', (-H, -0.62, -TH), (H, -0.30, -0.02), None),
                ('dirt.202', (-H, -0.30, -TH), (H, 0.30, 0.0), None), ('dirt.204', (-H, 0.30, -TH), (H, 0.62, -0.02), None),
                ('dirt.202', (-H, 0.62, -TH), (H, H, 0.0), None)] + tufts(tf)
    P.append(piece('path_track_a', track([(-0.90, 0.0, 0.40, 0.22, 0.06), (-0.20, 0.04, 0.30, 0.18, 0.05), (0.50, -0.03, 0.44, 0.24, 0.07), (1.10, 0.02, 0.24, 0.16, 0.05)])))
    P.append(piece('path_track_b', track([(-0.60, 0.02, 0.30, 0.18, 0.05), (0.20, -0.02, 0.46, 0.24, 0.07), (0.95, 0.04, 0.30, 0.18, 0.05)])))
    # Puddle: laid on a path or track (a field gateway, a yard): standing water on the steel ramp
    # (grey-blue, it takes the sky), a dark wet rim of mud round it.
    P.append(piece('path_puddle_a', [('pxy', 'dirt.204', [(-0.62, -0.10), (-0.40, -0.42), (0.10, -0.50), (0.55, -0.30), (0.66, 0.08), (0.35, 0.40), (-0.20, 0.44), (-0.55, 0.22)], -0.02, 0.004),
                                     ('pxy', 'steel', [(-0.50, -0.08), (-0.32, -0.34), (0.08, -0.40), (0.45, -0.24), (0.54, 0.06), (0.28, 0.30), (-0.16, 0.34), (-0.44, 0.18)], -0.01, 0.007)]))
    P += squares()
    P += terraces()
    P += rockbanks()
    P += seacliffs()
    P += wear()
    P += terrain()
    P += rubble()
    P += farm()
    crops_build(P)
    P += flower_beds()
    P += water()
    P += pier()
    P += quay_h18()
    P += slipway()
    P += gangways()
    P += curved_banks()
    P += shore()
    P += tide_pools()
    P += pool_drystone()
    P += wrack_lines()
    P += tide_weed()
    P += bridge_arch()
    P += footpaths()
    P += pens()
    P += frays()
    P += overgrowth()
    P += footpaths_curved()
    P += path_steps()
    P += step_path_stone()
    P += outcrops()
    P += inland_water()
    P += land()
    land_meta()
    P += square_pieces()
    square_meta()
    P.append(piece('bridge_lane_footbridge_a', lane_footbridge()))
    P.append(piece('bridge_skyway_a', skyway(5.0)))
    P.append(piece('bridge_skyway_s25_a', skyway(2.5)))
    sl = skyway_l()
    P += [piece('bridge_skyway_l', sl), piece('bridge_skyway_r', mirror_x(sl)),
          piece('bridge_skyway_mid_a', sky_body(-1.25, 1.25, 'half', 'half', 'window')),
          piece('bridge_skyway_mid_b', sky_body(-1.25, 1.25, 'half', 'half', 'brace_r'))]
    P.append(piece('step_perron_a', perron()))
    P.append(piece('cellar_hatch_a', cellar_hatch()))
    P.append(piece('cellar_hatch_open_a', cellar_hatch_open()))
    P.append(piece('apron_path_r', apron('dirt.202', AP_R, 0.01) + stones([(-0.25, 0.80, 0.16, 0.12, 0.022)])))
    return P

# ---------------------------------------------------------------- perron (request step_perron_a, guild-district)
# Broad stone steps up to a raised hall door: a landing 1.25 deep at 0.90 against the wall, five
# risers of 0.18 on a 0.3125 going down to the square, 4.4 wide between rubble cheek walls with a
# dressed coping that runs level along the landing and rakes down with the flight, 0.40 over the
# nosing line. A pier at each cheek's foot carries a ball finial. Origin: the door slice's origin
# (bottom centre of the wall's outer face), the perron standing out on +Y, as an apron does.
PR_TOP, PR_RISE, PR_GO, PR_LAND, PR_W = 0.90, 0.18, 0.3125, 1.25, 2.20     # landing top, riser, going, landing depth, half width inside the cheeks
def pr_nose(y): return PR_TOP - (y - PR_LAND) * PR_RISE / PR_GO            # the nosing line, from the landing's edge down
def perron():
    out = [('stone.001', (-PR_W, -0.02, -0.06), (PR_W, PR_LAND, PR_TOP), 'x'),                               # landing block, a dressed nosing all round
           ('stone.204', (-PR_W + 0.22, 0.0, PR_TOP - 0.06), (PR_W - 0.22, PR_LAND - 0.22, PR_TOP - 0.01), None)]   # flags inside it
    for k in range(1, 5):
        y0, y1 = PR_LAND + PR_GO * (k - 1) - 0.02, PR_LAND + PR_GO * k
        out.append(('stone.001', (-PR_W, y0, -0.06), (PR_W, y1, PR_TOP - PR_RISE * k), 'x'))
    YP = 2.12                                                                  # the foot pier's back face
    CT = 0.40                                                                  # cheek top over the nosing line
    for sx in (-1, 1):
        a, b = sorted((sx * PR_W, sx * 2.50))
        ca, cb = sorted((sx * (PR_W - 0.03), sx * 2.53))
        out += [('ext', 'stone', [(-0.02, -0.06), (YP, -0.06), (YP, pr_nose(YP) + CT - 0.08), (PR_LAND, PR_TOP + CT - 0.08), (-0.02, PR_TOP + CT - 0.08)], a, b, 4),
                ('ext', 'stone.001', [(-0.02, PR_TOP + CT - 0.08), (PR_LAND, PR_TOP + CT - 0.08), (YP, pr_nose(YP) + CT - 0.08),
                                      (YP, pr_nose(YP) + CT), (PR_LAND, PR_TOP + CT), (-0.02, PR_TOP + CT)], ca, cb, 4)]   # coping
        pa, pb = sorted((sx * (PR_W - 0.04), sx * 2.52))
        cx, top = (pa + pb) / 2, 0.92
        out += [('stone.001', (pa, YP, -0.06), (pb, 2.50, top), 'z'),                                          # foot pier
                ('stone.001', (pa - 0.04, YP - 0.04, top), (pb + 0.04, 2.54, top + 0.08), None),                  # its cap
                ('pxy', 'stone.001', octo_(cx, 2.31, 0.10), top + 0.08, top + 0.12),                              # ball: neck, ball, crown
                ('pxy', 'stone.001', octo_(cx, 2.31, 0.18), top + 0.12, top + 0.42),
                ('pxy', 'stone.001', octo_(cx, 2.31, 0.10), top + 0.42, top + 0.48)]
    return out

# ---------------------------------------------------------------- cellar hatch (request cellar_hatch_a, guild-district)
# A pair of plank leaves over a cellar stair, in a dressed stone frame flush with the pavement (top
# at 0.02), in front of a house: an inn's barrel drop, a rogue's way in. 1.6 along the wall, 1.2
# out, from 0.28 (clear of the plinth's cap, as an apron starts) to 1.48. The leaves meet on the
# centre line and hinge on the frame's long sides, each with two iron straps and a ring by the
# meeting edge. _open: the leaves thrown up past upright, leaning out, and the stair going down
# from the street side toward the wall into the dark (a lit top tread, a dim second, then ink).
CH_X, CH_Y0, CH_Y1, CH_F = 0.80, 0.28, 1.48, 0.12     # half width, wall side, street side, frame width
CH_IX, CH_IY0, CH_IY1 = CH_X - CH_F, CH_Y0 + CH_F, CH_Y1 - CH_F   # the opening
CH_STRAPS = (CH_IY0 + 0.16, CH_IY1 - 0.16)             # strap centre lines (y)
def ch_frame():
    return [('stone.001', (-CH_X, CH_Y0, -0.06), (CH_X, CH_IY0, 0.02), 'x'), ('stone.001', (-CH_X, CH_IY1, -0.06), (CH_X, CH_Y1, 0.02), 'x'),
            ('stone.001', (-CH_X, CH_IY0, -0.06), (-CH_IX, CH_IY1, 0.02), 'y'), ('stone.001', (CH_IX, CH_IY0, -0.06), (CH_X, CH_IY1, 0.02), 'y')]
def cellar_hatch():
    out = ch_frame() + [('ink.201', (-0.03, CH_IY0, -0.04), (0.03, CH_IY1, 0.002), None)]      # the dark meeting joint
    for sx in (-1, 1):
        a, b = sorted((sx * 0.03, sx * CH_IX))
        out.append(('wood.001', (a, CH_IY0, -0.04), (b, CH_IY1, 0.014), 'y'))               # leaf, boards along y
        for yc in CH_STRAPS:
            a, b = sorted((sx * 0.16, sx * (CH_IX + 0.04)))
            out.append(('steel', (a, yc - 0.04, 0.010), (b, yc + 0.04, 0.022), 'x'))        # strap hinge, over the frame
        a, b = sorted((sx * 0.07, sx * 0.17))
        out.append(('steel', (a, (CH_IY0 + CH_IY1) / 2 - 0.06, 0.010), (b, (CH_IY0 + CH_IY1) / 2 + 0.06, 0.020), None))   # ring
    return out
def cellar_hatch_open(lean=14):
    out = ch_frame() + [('ink.201', (-CH_IX, CH_IY0, -0.04), (CH_IX, CH_IY1 - 0.52, 0.004), None),       # the dark below
                        ('ink.201', (-CH_IX, CH_IY0, -0.04), (-CH_IX + 0.06, CH_IY1, 0.004), None), ('ink.201', (CH_IX - 0.06, CH_IY0, -0.04), (CH_IX, CH_IY1, 0.004), None),   # cheeks in shadow
                        ('stone.212', (-CH_IX + 0.06, CH_IY1 - 0.24, -0.04), (CH_IX - 0.06, CH_IY1, 0.012), 'x'),   # top tread, damp stone
                        ('ink.201', (-CH_IX + 0.06, CH_IY1 - 0.30, -0.04), (CH_IX - 0.06, CH_IY1 - 0.24, 0.006), None), # its riser's shadow
                        ('dirt.204', (-CH_IX + 0.06, CH_IY1 - 0.52, -0.04), (CH_IX - 0.06, CH_IY1 - 0.30, 0.008), 'x')] # second tread, in shadow
    a = math.radians(lean); L, T = CH_IX - 0.03, 0.05
    for sx in (-1, 1):
        hx = sx * (CH_IX + 0.01)
        u = (sx * math.sin(a), math.cos(a)); n = (sx * math.cos(a), -math.sin(a))     # up the leaf; its board face, outward
        def P(du, dt): return (hx + u[0] * du - n[0] * dt, 0.0 + u[1] * du - n[1] * dt)
        out.append(('pxz', 'wood.001', [P(0, 0), P(L, 0), P(L, T), P(0, T)], CH_IY0 + 0.01, CH_IY1 - 0.01, 2))     # leaf standing up
        for yc in CH_STRAPS:
            out.append(('pxz', 'steel', [P(-0.03, -0.012), P(L - 0.12, -0.012), P(L - 0.12, 0), P(-0.03, 0)], yc - 0.04, yc + 0.04, 1))   # straps on its face
        out.append(('pxz', 'wood', [P(0.06, T), P(L - 0.06, T), P(L - 0.06, T + 0.03), P(0.06, T + 0.03)], CH_IY0 + 0.10, CH_IY0 + 0.18, 1))   # a ledge on its back
    return out

# ================================================================ farm plots
# A field is a block of 2.5 cells. Each cell gets a furrow tile (rows along its local X, five
# ridges on a 0.5 pitch, ridge tops 0.10) and, optionally, a crop piece with the same origin and
# turn. Crops come in three stages. Plot edges are a turf margin along the cell edge that a rail
# fence, low wall or hedge can stand on. Garden beds are free-standing for cottage yards.
RIDGES = [-1.0, -0.5, 0.0, 0.5, 1.0]
RIDGE_TOP = 0.10
JIT = [1.0, 0.9, 1.08, 0.95, 1.04, 0.92, 1.06]      # per-plant size, by hand: no two neighbours alike

def ridge(yc, x0=-H, x1=H):
    return ('ext', 'dirt.204', [(yc - 0.21, -0.02), (yc + 0.21, -0.02), (yc + 0.08, RIDGE_TOP), (yc - 0.08, RIDGE_TOP)], x0, x1, 4)

def cabbage(x, y, k, stage):
    j = JIT[k % len(JIT)]; z = RIDGE_TOP - 0.02
    if stage == 1:
        return [('pxy', 'grass', hexa(x - 0.04, y, 0.10 * j, 0.07), z, z + 0.05), ('pxy', 'grass', hexa(x + 0.04, y + 0.01, 0.09 * j, 0.06), z, z + 0.04)]
    if stage == 2:
        return [('pxy', 'pine', octo_(x, y, 0.15 * j), z, z + 0.10), ('pxy', 'grass', octo_(x, y, 0.09 * j), z + 0.09, z + 0.16)]
    return [('pxy', 'pine', octo_(x, y, 0.24 * j), z, z + 0.10), ('pxy', 'grass', octo_(x, y - 0.01, 0.17 * j), z + 0.08, z + 0.22 * j),
            ('pxy', 'grass', octo_(x, y - 0.01, 0.11 * j), z + 0.21 * j, z + 0.26 * j)]

EAR_OFF = [0.00, 0.07, -0.05, 0.03, -0.08, 0.05, -0.02]     # by hand: clumps never line up row to row
EAR_W = [0.30, 0.22, 0.36, 0.26, 0.40, 0.24, 0.32]
EAR_DZ = [0.06, 0.11, 0.03, 0.09, 0.05, 0.12, 0.07]
def wheat_row(y, stage, r=0):
    z = RIDGE_TOP - 0.02; out = []
    if stage == 1:   # green shoots in clumps along the ridge
        for k in range(10):
            x = -H + 0.125 + 0.25 * k
            out.append(('pxy', 'grass', hexa(x, y + 0.02 * ((k % 3) - 1), 0.22, 0.14), z, z + 0.10 + 0.03 * (k % 3)))
        return out
    mat, top, ear = ('grass', 0.52, 'grass') if stage == 2 else ('gold.201', 0.78, 'gold')
    out.append((mat, (-H, y - 0.22, z), (H, y + 0.22, top), 'z'))          # the standing crop, a row wide
    for k in range(8):                                                    # an uneven top: clumps of ears
        q = (k + r * 3) % 7
        x = -H + 0.16 + 0.31 * k + EAR_OFF[q]
        out.append(('pxy', ear, hexa(x, y + 0.05 * ((k + r) % 3 - 1), EAR_W[q], 0.30 + 0.04 * (q % 3)), top - 0.02, top + EAR_DZ[q]))
    return out

def vine_row(y, stage):
    out = []
    for x in (-0.625, 0.625):                                           # stakes, 1.25 apart across tiles
        out.append(('wood', (x - 0.03, y - 0.03, 0.0), (x + 0.03, y + 0.03, 1.20), 'z'))
    out += [('steel', (-H, y - 0.008, 1.04), (H, y + 0.008, 1.056), 'x'), ('steel', (-H, y - 0.008, 0.66), (H, y + 0.008, 0.676), 'x')]   # wires
    for k, x in enumerate((-0.95, -0.30, 0.30, 0.95)):                  # trunks, between the stakes
        out.append(('wood', (x - 0.025, y - 0.025, 0.0), (x + 0.025, y + 0.025, 0.66 if stage > 1 else 0.40), 'z'))
        if stage == 1: out.append(('pxy', 'grass', hexa(x, y, 0.16, 0.12), 0.38, 0.46))
    if stage >= 2:
        for k in range(6):                                              # foliage along the wires
            x = -H + 0.21 + 0.416 * k; j = JIT[k % len(JIT)]
            out.append(('pxy', 'grass', hexa(x, y, 0.46 * j, 0.30), 0.62, 1.02 + 0.05 * (k % 2)))
            out.append(('pxy', 'pine', hexa(x + 0.05, y, 0.36 * j, 0.36), 0.58, 0.80))
    if stage == 3:                                                      # grapes hanging under the leaves
        for k in range(8):
            x = -H + 0.16 + 0.31 * k
            out.append(('pxy', 'purple', octo_(x, y + (0.13 if k % 2 else -0.13), 0.06), 0.46 + 0.03 * (k % 3), 0.62))
    return out

def margin(lobes, tf, flowers, L=2.5):
    """A turf margin along a plot edge: a mound 0.55 deep on the field side (top 0.13, over the
    ridge ends), sloping under the lawn shader on the outside. Lines stand on it."""
    h = L / 2
    p = [('ext', 'grass.202', [(-0.55, -0.06), (0.30, -0.14), (0.30, -0.115), (0.05, 0.12), (-0.45, 0.13), (-0.55, 0.08)], -h, h, 4)]
    p += [('pxy', 'grass.202', hexa(x, -0.55 - d / 2 + 0.06, w, d), -0.04, 0.10) for x, w, d in lobes]
    p += tufts([(x, y, w, d, 0.13 + t) for x, y, w, d, t in tf])
    p += [('pxy', 'bone.209', octo_(x, y, 0.035), 0.10, 0.20) for x, y in flowers]
    return p

def bed(L, plants):
    """A raised cottage bed L x 1.25: plank sides 0.22 high, soil at 0.18, then its plants."""
    h, d = L / 2, 0.625
    p = [('wood.001', (-h, -d, 0.0), (h, -d + 0.05, 0.22), 'x'), ('wood.001', (-h, d - 0.05, 0.0), (h, d, 0.22), 'x'),
         ('wood.001', (-h, -d + 0.05, 0.0), (-h + 0.05, d - 0.05, 0.22), 'y'), ('wood.001', (h - 0.05, -d + 0.05, 0.0), (h, d - 0.05, 0.22), 'y'),
         ('wood', (-h - 0.02, -d - 0.02, 0.0), (-h + 0.07, -d + 0.07, 0.26), 'z'), ('wood', (h - 0.07, -d - 0.02, 0.0), (h + 0.02, -d + 0.07, 0.26), 'z'),
         ('wood', (-h - 0.02, d - 0.07, 0.0), (-h + 0.07, d + 0.02, 0.26), 'z'), ('wood', (h - 0.07, d - 0.07, 0.0), (h + 0.02, d + 0.02, 0.26), 'z'),
         ('dirt.204', (-h + 0.05, -d + 0.05, 0.0), (h - 0.05, d - 0.05, 0.18), None)]
    return p + plants

def lifted(parts, dz):
    """Raise prism parts (pxy) by dz: crops planted in a bed's soil instead of on a ridge."""
    out = []
    for q in parts:
        if q[0] == 'pxy': out.append((q[0], q[1], q[2], q[3] + dz, q[4] + dz))
        else: out.append(q)
    return out

def farm():
    P = []
    P.append(piece('field_furrow_a', tile('dirt.204') + [ridge(y) for y in RIDGES]))
    P.append(piece('field_furrow_b', tile('dirt.204') + [ridge(y) for y in RIDGES]
                   + tufts([(-0.80, -0.75, 0.22, 0.12, 0.06), (0.35, 0.25, 0.18, 0.10, 0.05), (0.95, -0.25, 0.20, 0.12, 0.05), (-0.20, 0.75, 0.16, 0.10, 0.05)])
                   + stones([(0.55, -0.74, 0.12, 0.09, 0.03), (-0.95, 0.27, 0.10, 0.08, 0.02)])))
    for st in (1, 2, 3):
        cab = []
        for r, y in enumerate(RIDGES):
            for k in range(5):
                cab += cabbage(-1.0 + 0.5 * k + (0.12 if r % 2 else -0.12), y, r * 5 + k, st)
        P.append(piece(f'crop_cabbage_{st}', cab))
        P.append(piece(f'crop_wheat_{st}', sum((wheat_row(y, st, r) for r, y in enumerate(RIDGES)), [])))
        P.append(piece(f'crop_vine_{st}', vine_row(-0.625, st) + vine_row(0.625, st)))
    P.append(piece('field_edge_a', margin([(-0.80, 0.50, 0.16), (0.35, 0.60, 0.20)],
        [(-1.05, -0.20, 0.26, 0.16, 0.02), (-0.25, -0.30, 0.22, 0.14, 0.03), (0.55, -0.15, 0.28, 0.16, 0.02), (1.10, -0.35, 0.20, 0.12, 0.03)],
        [(-0.60, -0.10), (0.15, -0.35), (0.90, -0.05)])))
    P.append(piece('field_edge_b', margin([(-0.30, 0.70, 0.22), (0.85, 0.40, 0.14)],
        [(-0.85, -0.30, 0.30, 0.18, 0.03), (0.05, -0.12, 0.22, 0.14, 0.02), (0.70, -0.32, 0.24, 0.14, 0.03)],
        [(-1.10, -0.25), (-0.40, -0.05), (0.40, -0.40), (1.00, -0.15)])))
    P.append(piece('field_edge_short_a', margin([(0.10, 0.50, 0.18)], [(-0.30, -0.20, 0.24, 0.14, 0.02), (0.35, -0.30, 0.20, 0.12, 0.03)], [(0.0, -0.10)], L=1.25)))
    P.append(piece('field_edge_corner_a', [('pxy', 'grass.202', octo_(-0.28, -0.28, 0.42), -0.10, 0.13), ('pxy', 'grass.202', octo_(-0.02, -0.02, 0.26), -0.14, 0.05)]
                   + tufts([(-0.25, -0.30, 0.26, 0.16, 0.16)]) + [('pxy', 'bone.209', octo_(-0.45, -0.10, 0.035), 0.10, 0.20)]))
    # garden beds: 2.5 x 1.25, raised; a, b, c are different plantings
    BZ = 0.18 - RIDGE_TOP + 0.02
    ba = []
    for k in range(4): ba += lifted(cabbage(-0.90 + 0.6 * k, -0.30, k, 3), BZ)
    for k in range(6): ba.append(('pxy', 'pine', hexa(-1.0 + 0.4 * k, 0.28, 0.24, 0.18), 0.17, 0.30 + 0.04 * (k % 2)))   # herbs
    for x, y in ((-0.95, 0.42), (-0.15, 0.40), (0.62, 0.44), (1.0, 0.18)): ba.append(('pxy', 'bone.209', octo_(x, y, 0.04), 0.28, 0.38))
    P.append(piece('field_bed_a', bed(2.5, ba)))
    bb = []
    for k in range(9):   # leeks: upright pairs of blades
        x = -1.0 + 0.25 * k
        bb += [('grass', (x - 0.03, -0.32, 0.17), (x + 0.0, -0.28, 0.42 + 0.03 * (k % 3)), 'z'), ('grass', (x + 0.01, -0.30, 0.17), (x + 0.04, -0.26, 0.38 + 0.03 * ((k + 1) % 3)), 'z')]
    for k in range(4): bb += lifted(cabbage(-0.85 + 0.57 * k, 0.28, k + 2, 2), BZ)
    P.append(piece('field_bed_b', bed(2.5, bb)))
    bc = []
    for k in range(8): bc += lifted(cabbage(-1.0 + 0.29 * k, -0.25 + 0.5 * (k % 2), k, 1), BZ)
    P.append(piece('field_bed_c', bed(2.5, bc)))
    return P

# ---------------------------------------------------------------- flower beds (request field_bed_flowers_a, town-reference)
# A kerbed bed along a house front or a street edge: dressed kerb stones 0.08 thick and 0.15 high
# all round, earth inside at 0.10, mixed flowers in clumps 0.2-0.4 tall, a leafy mound under a
# crown of heads, three colours, the odd gap. Runs along X, 0.8 deep; origin the bed's centre at
# ground. Each piece is closed by its own end kerbs, so runs, shorts and corners butt in any order.
# Seasons: `_spring` (low bulbs), `_autumn` (bronze leaves, seed heads), `_winter` (cut back).
FB_D, FB_K, FB_T, FB_SOIL = 0.40, 0.08, 0.15, 0.10
def fb_kerb(x0, x1, y0, y1, along, seed):
    """One kerb side cut into stones 0.30-0.55 long, joints 1.2 cm, tops 0.14-0.155."""
    rnd = random.Random(seed)
    a0, a1 = (x0, x1) if along == 'x' else (y0, y1)
    out, a = [], a0
    while a < a1 - 0.01:
        l = min(a1 - a, 0.30 + 0.25 * rnd.random())
        if a1 - (a + l) < 0.18: l = a1 - a
        t = FB_T - 0.015 * rnd.random()
        b0, b1 = a + 0.006, a + l - 0.006
        lo, hi = ((b0, y0, -0.04), (b1, y1, t)) if along == 'x' else ((x0, b0, -0.04), (x1, b1, t))
        out.append(('stone.001', lo, hi, along))
        a += l
    return out
def fb_box(Lx, Ly, seed):
    hx, hy, k = Lx / 2, Ly / 2, FB_K
    return (fb_kerb(-hx, hx, -hy, -hy + k, 'x', seed) + fb_kerb(-hx, hx, hy - k, hy, 'x', seed + 1)
            + fb_kerb(-hx, -hx + k, -hy + k, hy - k, 'y', seed + 2) + fb_kerb(hx - k, hx, -hy + k, hy - k, 'y', seed + 3)
            + [('dirt.204', (-hx + k, -hy + k, -0.04), (hx - k, hy - k, FB_SOIL), None)])
def fb_clump(x, y, h, w, head, seed, leaf='grass.203', heads=7):
    """A leafy mound to h - 0.06, a crown of flower heads (0.09 across) over its top to h."""
    rnd = random.Random(seed)
    p = [('pxy', leaf, hexa(x, y, w, w * 0.85), FB_SOIL - 0.01, h - 0.06),
         ('pxy', leaf, hexa(x + 0.01, y - 0.01, w * 0.7, w * 0.6), h - 0.08, h - 0.04)]
    for i in range(heads):
        a = math.radians(rnd.random() * 360 / heads + i * 360 / heads)
        r = 0.0 if i == 0 else w * (0.18 + 0.16 * rnd.random())
        hz = h - 0.025 * rnd.random()
        p.append(('pxy', head, octo_(x + r * math.cos(a), y + r * math.sin(a) * 0.8, 0.046), hz - 0.07, hz))
    return p
def fb_stalks(x, y, h, mat, seed, n=3, cap=None):
    """Cut-back or seeding stalks, 2 texels square; cap: a seed head on each."""
    rnd = random.Random(seed); p = []
    for i in range(n):
        sx, sy = x + 0.09 * (rnd.random() - 0.5), y + 0.08 * (rnd.random() - 0.5)
        t = h * (0.75 + 0.25 * rnd.random())
        p.append((mat, (sx - 0.032, sy - 0.032, FB_SOIL - 0.01), (sx + 0.032, sy + 0.032, t), 'z'))
        if cap: p.append(('pxy', cap, octo_(sx, sy, 0.05), t - 0.03, t + 0.04))
    return p
FB_COLS = ('red.001', 'gold', 'bone.209')
def fb_plants(spots, season, seed):
    """spots: (x, y, h, w, colour index); None in the list leaves a gap."""
    p = []
    for k, sp in enumerate(spots):
        x, y, h, w, c = sp
        s = seed * 31 + k
        if season == 'summer':
            p += fb_clump(x, y, h, w, FB_COLS[c], s)
        elif season == 'spring':     # bulbs: low leaf tufts, a few heads in yellow, white and purple
            if k % 4 == 3: continue
            p += fb_clump(x, y, min(h, 0.26) - 0.03, w * 0.8, ('gold', 'bone.209', 'purple')[c], s, heads=5)
        elif season == 'autumn':     # leaves gone bronze, dark seed heads, the odd late flower
            if c == 1: p += fb_clump(x, y, h - 0.04, w * 0.85, 'gold', s, heads=4)
            elif c == 0: p += [('pxy', 'autumn.201', hexa(x, y, w * 0.8, w * 0.65), FB_SOIL - 0.01, h * 0.45)] + fb_stalks(x, y, h, 'wood', s, cap='wood')
            else: p += [('pxy', 'gold', hexa(x, y, w * 0.75, w * 0.6), FB_SOIL - 0.01, h * 0.5)] + fb_stalks(x, y, h * 0.9, 'wood', s, n=2, cap='wood')
        else:                        # winter: cut back to stubs, an evergreen mound here and there
            if k % 4 == 0: p.append(('pxy', 'pine', hexa(x, y, w * 0.8, w * 0.65), FB_SOIL - 0.01, 0.20))
            else: p += fb_stalks(x, y, 0.20, 'wood', s, n=2)
    return p
FB_RUN = [(-0.98, -0.12, 0.34, 0.34, 0), (-0.92, 0.15, 0.26, 0.28, 2), (-0.68, 0.10, 0.30, 0.32, 1), (-0.44, -0.12, 0.40, 0.36, 2),
          (-0.20, 0.13, 0.30, 0.30, 0), (-0.06, -0.14, 0.24, 0.26, 1),
          (0.42, -0.10, 0.36, 0.34, 1), (0.48, 0.16, 0.26, 0.26, 0), (0.70, 0.08, 0.28, 0.32, 2), (0.96, -0.10, 0.38, 0.34, 0), (1.00, 0.16, 0.24, 0.24, 1)]   # a gap at x 0.1-0.3
FB_SHORT = [(-0.36, -0.10, 0.36, 0.34, 2), (-0.30, 0.16, 0.26, 0.26, 1), (-0.06, 0.12, 0.28, 0.30, 0), (0.34, -0.06, 0.34, 0.34, 1), (0.38, 0.17, 0.24, 0.24, 2)]
FB_CORNER = [(-0.08, -0.06, 0.38, 0.36, 1), (0.14, 0.14, 0.26, 0.24, 0)]
def flower_beds():
    P = []
    P.append(piece('field_bed_flowers_a', fb_box(2.5, 2 * FB_D, 11) + fb_plants(FB_RUN, 'summer', 1)))
    P.append(piece('field_bed_flowers_short_a', fb_box(1.25, 2 * FB_D, 21) + fb_plants(FB_SHORT, 'summer', 2)))
    P.append(piece('field_bed_flowers_corner_a', fb_box(2 * FB_D, 2 * FB_D, 31) + fb_plants(FB_CORNER, 'summer', 3)))
    for season in ('spring', 'autumn', 'winter'):
        P.append(piece(f'field_bed_flowers_a_{season}', fb_box(2.5, 2 * FB_D, 11) + fb_plants(FB_RUN, season, 1)))
    return P

# ================================================================ island footpaths
# A footpath worn through the turf (requests path_foot_a, path_foot_end_a): a decal
# that lies over the lawn or a grass tile, one person wide, running along X. Pale dry sand (the
# beach's drawing) in quads every 0.125 whose edges wander up to 0.1 and come back at the tile edge
# to a fixed mouth, the centre line at y = 0 and the sand 0.48 either side, so any footpath piece
# meets any other edge-centre to edge-centre. Turf lobes lap over the sand's edges and sand scraps
# lie out in the turf, so the edge is soft; a broken grass line runs down the middle; small stones.
FP_HW = 0.48                                      # half width at the tile edge
def fp_noise(rnd, n=3):
    ks = [(rnd.uniform(0.6, 1.0) / (k + 1), rnd.uniform(0, 2 * math.pi), k + 2) for k in range(n)]
    return lambda u: sum(a * math.sin(2 * math.pi * f * u + p) for a, p, f in ks)
def footpath(L=2.5, seed=1, centre=lambda u: 0.0, x_end=None, wobble=0.15):
    """The sand body from x = -L/2 to x_end (default the far edge): quads, each edge at
    centre +- (half width + noise), the noise faded to 0 at the tile edges (u = 0 and 1)."""
    rnd = random.Random(seed); nl, nr = fp_noise(rnd), fp_noise(rnd); bulge = rnd.uniform(0.05, 0.10)
    x_end = L / 2 if x_end is None else x_end
    n = int(round((x_end + L / 2) / 0.125))
    out, edges = [], []
    for i in range(n + 1):
        x = -L / 2 + 0.125 * i; u = (x + L / 2) / L
        fade = math.sin(math.pi * u) ** 0.7
        c = centre(u); dc = (centre(u + 1e-3) - centre(u - 1e-3)) / (2e-3 * L)
        sc = math.sqrt(1 + dc * dc)                 # keep the width square to the path on a slope
        hw = FP_HW + bulge * fade
        edges.append((x, c - (hw + wobble * fade * nr(u) / 1.4) * sc, c + (hw + wobble * fade * nl(u) / 1.4) * sc, c))
    for (x0, r0, l0, _), (x1, r1, l1, _) in zip(edges, edges[1:]):
        out.append(('pxy', 'dirt.205', [(x0, r0), (x1, r1), (x1, l1), (x0, l0)], -0.02, 0.004))
    return out, edges, rnd
def fp_soft(edges, rnd, L=2.5, every=0.30):
    """Turf lobes over both edges and sand scraps out in the turf, kept 0.12 off the tile edges so
    the mouths stay clean to meet the next piece."""
    out, k, X = [], 0, -L / 2 + 0.12 + rnd.uniform(0, every)
    xe = edges[-1][0] - 0.12
    while X < xe:
        i = min(len(edges) - 1, max(0, int(round((X + L / 2) / 0.125))))
        _, r, l, c = edges[i]
        for side, y in ((-1, r), (1, l)):
            if rnd.random() < 0.75:                 # turf lapping in
                w, d = rnd.uniform(0.18, 0.36), rnd.uniform(0.10, 0.18)
                out.append(('pxy', 'grass.202', hexa(X + rnd.uniform(-0.06, 0.06), y - side * d * rnd.uniform(0.15, 0.45), w, d), -0.02, 0.006 + 0.001 * (k % 3)))
            if rnd.random() < 0.40:                 # sand scuffed out into the turf
                w, d = rnd.uniform(0.10, 0.22), rnd.uniform(0.06, 0.12)
                out.append(('pxy', 'dirt.205', hexa(X + rnd.uniform(-0.1, 0.1), y + side * rnd.uniform(0.05, 0.14), w, d), -0.02, 0.003))
            k += 1
        X += every * rnd.uniform(0.7, 1.3)
    return out
def fp_midline(edges, rnd, L=2.5, x1=None):
    """The faint grass line down the middle: short dashes of turf, gaps between."""
    out, X = [], -L / 2 + rnd.uniform(0.0, 0.25)
    x1 = edges[-1][0] if x1 is None else x1
    while X < x1 - 0.15:
        ln = rnd.uniform(0.10, 0.26); xa, xb = X, min(X + ln, x1 - 0.02)
        ia, ib = [min(len(edges) - 1, int(round((x + L / 2) / 0.125))) for x in (xa, xb)]
        ca, cb = edges[ia][3] + rnd.uniform(-0.03, 0.03), edges[ib][3] + rnd.uniform(-0.03, 0.03)
        w = rnd.uniform(0.065, 0.085)
        out.append(('pxy', 'grass.202', [(xa, ca - w * 0.4), (xb, cb - w * 0.4), (xb + 0.04, cb), (xb, cb + w * 0.4), (xa, ca + w * 0.4), (xa - 0.04, ca)], -0.02, 0.006))
        X = xb + rnd.uniform(0.20, 0.45)
    return out
def fp_stones(edges, rnd, n, L=2.5):
    lst = []
    for _ in range(n):
        x = rnd.uniform(edges[0][0] + 0.15, edges[-1][0] - 0.15)
        i = min(len(edges) - 1, int(round((x + L / 2) / 0.125))); _, r, l, c = edges[i]
        y = c + rnd.choice((-1, 1)) * rnd.uniform(0.12, 0.85) * (l - c)
        w = rnd.uniform(0.07, 0.12); lst.append((x, y, w, w * 0.8, 0.010 + 0.004 * rnd.random()))
    return stones(lst, z0=-0.02)
def fp_piece(L=2.5, seed=1, centre=lambda u: 0.0, stones_n=7):
    body, edges, rnd = footpath(L, seed, centre)
    return body + fp_midline(edges, rnd, L) + fp_soft(edges, rnd, L) + fp_stones(edges, rnd, stones_n, L)
def fp_end(seed=5):
    """The path giving out: the sand runs whole from the -X edge to about x = -0.15, ragged turf
    lobes eat into its end, then patches of sand, smaller and sparser, out to about x = 0.9."""
    body, edges, rnd = footpath(2.5, seed, x_end=0.0)
    out = body + fp_midline(edges, rnd, 2.5, x1=-0.30) + fp_soft(edges, rnd, 2.5, every=0.28)
    _, r, l, c = edges[-1]
    out += [('pxy', 'grass.202', hexa(x, y, w, d), -0.02, 0.006 + 0.001 * k) for k, (x, y, w, d) in
            enumerate([(0.02, 0.30, 0.34, 0.26), (-0.06, -0.02, 0.24, 0.30), (0.04, -0.34, 0.32, 0.24), (-0.18, 0.12, 0.16, 0.12)])]
    for band, nn, w0 in ((0.18, 4, 0.30), (0.42, 3, 0.22), (0.64, 3, 0.15), (0.86, 2, 0.10)):
        for k in range(nn):
            y = (l - 0.06 - band * 0.30) - (l - r - 0.12 - band * 0.60) * (k + 0.5 + rnd.uniform(-0.25, 0.25)) / nn
            w = w0 * rnd.uniform(0.8, 1.2)
            out.append(('pxy', 'dirt.205', hexa(band + rnd.uniform(-0.06, 0.06), y, w, w * 0.65), -0.02, 0.004))
    out += fp_stones(edges, rnd, 4) + stones([(0.30, 0.05, 0.10, 0.08, 0.012), (0.70, -0.18, 0.08, 0.06, 0.010)], z0=-0.02)
    return out
def fp_mouth(seed=41):
    """Path to paving (request path_foot_mouth_a): the footpath comes in at the -X edge like any
    other, then flares into a worn apron that fills the tile's full width at the +X edge, where the
    quay's setts or edge_cobble_fray_a take over. The flare is a trumpet (the half width eases from
    0.48 to 1.25), its edges wobbling except at both tile edges; the grass line down the middle gives
    out where feet spread; trodden earth (the track's drawing) in the apron where the most feet go,
    turf lobes nibbling the flare, a few setts kicked loose onto the sand by the paving edge."""
    L = 2.5; rnd = random.Random(seed); nl, nr = fp_noise(rnd), fp_noise(rnd)
    edges, out = [], []
    for i in range(21):
        x = -L / 2 + 0.125 * i; u = i / 20
        fade = math.sin(math.pi * u) ** 0.7
        hw = FP_HW + (L / 2 - FP_HW) * (u ** 1.5) + 0.06 * fade
        edges.append((x, -min(L / 2, hw + 0.15 * fade * nr(u) / 1.4), min(L / 2, hw + 0.15 * fade * nl(u) / 1.4), 0.0))
    for (x0, r0, l0, _), (x1, r1, l1, _) in zip(edges, edges[1:]):
        out.append(('pxy', 'dirt.205', [(x0, r0), (x1, r1), (x1, l1), (x0, l0)], -0.02, 0.004))
    out += fp_midline(edges, rnd, L, x1=-0.05)
    k = 0                                                # turf lapping the flare, kept inside the tile
    for X in [-1.0 + 0.25 * j + rnd.uniform(-0.05, 0.05) for j in range(9)]:
        i = min(20, max(0, int(round((X + L / 2) / 0.125)))); _, r, l, _c = edges[i]
        for side, y in ((-1, r), (1, l)):
            w, d = rnd.uniform(0.18, 0.34), rnd.uniform(0.10, 0.18)
            yy = y - side * d * rnd.uniform(0.15, 0.45)
            if abs(yy) + d / 2 < L / 2 - 0.04 and rnd.random() < 0.8:
                out.append(('pxy', 'grass.202', hexa(X + rnd.uniform(-0.06, 0.06), yy, w, d), -0.02, 0.006 + 0.001 * (k % 3)))
            ys = y + side * rnd.uniform(0.05, 0.14)
            if abs(ys) < L / 2 - 0.12 and rnd.random() < 0.4:   # sand scuffed out into the turf
                w, d = rnd.uniform(0.10, 0.22), rnd.uniform(0.06, 0.12)
                out.append(('pxy', 'dirt.205', hexa(X + rnd.uniform(-0.1, 0.1), ys, w, d), -0.02, 0.003))
            k += 1
    out += lobes('dirt.202', [(0.92, 0.05, 0.50, 0.70), (0.70, -0.25, 0.46, 0.44), (0.78, 0.40, 0.40, 0.36), (0.45, 0.02, 0.40, 0.34),
                              (1.00, -0.62, 0.36, 0.34), (0.98, 0.72, 0.30, 0.28), (0.20, -0.05, 0.26, 0.20)], top=0.005)
    out += stones([(1.08, 0.40, 0.13, 0.11, 0.013), (0.92, -0.25, 0.12, 0.10, 0.012), (1.12, -0.70, 0.11, 0.10, 0.013),
                   (0.70, 0.80, 0.10, 0.08, 0.011), (0.55, -0.70, 0.09, 0.08, 0.011), (0.25, 0.35, 0.08, 0.06, 0.010),
                   (-0.40, -0.20, 0.08, 0.06, 0.010), (-0.75, 0.25, 0.07, 0.06, 0.010)], z0=-0.02)
    return out
def footpaths():
    wob = lambda u: (0.30 / 1.299) * (math.sin(2 * math.pi * u) - 0.5 * math.sin(4 * math.pi * u))   # 0 with no slope at both ends, 0.3 either side
    return [piece('path_foot_a', fp_piece(seed=11)), piece('path_foot_b', fp_piece(seed=23, centre=wob)),
            piece('path_foot_short_a', fp_piece(L=1.25, seed=37, stones_n=3)), piece('path_foot_end_a', fp_end(5)), piece('path_foot_mouth_a', fp_mouth())]

# ================================================================ pen floor
# (request ground_pen_trampled_a). The cattle pen's floor, a decal over the lawn:
# packed earth (path_b's drawing) the full cell, so pen cells join seamlessly; darker mud wallows
# (the tilled drawing, the stand-in ground_mud_a's) with hoof pocks round them and a little standing
# water; dung pats (the wrack's dark olive-brown); wisps of hay; a few scraps of turf the hooves
# missed. The edge piece is the same floor worn ragged into the turf along +Y, under the rails: the
# earth's front is a sum of whole-period sines, so it comes back to the same depth at both ends.
PEN_EARTH, PEN_MUD, PEN_DUNG = 'dirt.202', 'dirt.204', 'dirt.207'
def pen_floor(seed, y1=H, wallows=3, pats=5, hay=5, turf=4):
    rnd = random.Random(seed); out = []
    def inside(x, y, m=0.10): return -H + m < x < H - m and -H + m < y < y1 - m
    if y1 >= H: out.append(('pxy', PEN_EARTH, [(-H, -H), (H, -H), (H, H), (-H, H)], -0.02, 0.003))
    k = 0
    for _ in range(wallows):                           # mud wallows, lobed, hoof pocks round the rim
        for _t in range(40):
            cx, cy = rnd.uniform(-0.85, 0.85), rnd.uniform(-0.85, y1 - 0.45)
            if inside(cx, cy, 0.40): break
        w, d = rnd.uniform(0.55, 0.80), rnd.uniform(0.35, 0.50)
        out += lobes(PEN_MUD, [(cx, cy, w, d), (cx + w * 0.30, cy + d * 0.20, w * 0.60, d * 0.70), (cx - w * 0.30, cy - d * 0.15, w * 0.55, d * 0.65)], z0=-0.015, top=0.005)
        if rnd.random() < 0.7:
            out.append(('pxy', 'steel', hexa(cx + rnd.uniform(-0.08, 0.08), cy, w * 0.35, d * 0.35), -0.01, 0.009))
        for j in range(7):                             # hoof pocks: small dark dents just past the rim
            a = 2 * math.pi * (j + rnd.uniform(0, 0.6)) / 7
            px, py = cx + math.cos(a) * w * rnd.uniform(0.55, 0.75), cy + math.sin(a) * d * rnd.uniform(0.60, 0.85)
            if inside(px, py, 0.05):
                out.append(('pxy', PEN_MUD, hexa(px, py, 0.08, 0.065), -0.012, 0.006 + 0.001 * (k % 2))); k += 1
    for _ in range(pats):                              # dung pats
        for _t in range(40):
            x, y = rnd.uniform(-1.05, 1.05), rnd.uniform(-1.05, y1 - 0.20)
            if inside(x, y, 0.12): break
        w = rnd.uniform(0.12, 0.17)
        out += [('pxy', PEN_DUNG, hexa(x, y, w, w * 0.8), -0.01, 0.009), ('pxy', PEN_DUNG, hexa(x, y + 0.01, w * 0.55, w * 0.45), 0.0, 0.013)]
    lst = []
    for _ in range(hay):                               # hay wisps, in twos and threes
        x, y = rnd.uniform(-1.0, 1.0), rnd.uniform(-1.0, y1 - 0.25)
        for _j in range(rnd.choice((1, 2, 2))):
            xx, yy = x + rnd.uniform(-0.08, 0.08), y + rnd.uniform(-0.06, 0.06)
            if inside(xx, yy, 0.18): lst.append((xx, yy, rnd.uniform(0, 180), rnd.uniform(0.14, 0.22)))
    out += straw(lst)
    for j in range(turf):                              # scraps of turf the hooves missed
        x, y = rnd.uniform(-1.0, 1.0), rnd.uniform(-1.0, y1 - 0.30)
        if inside(x, y, 0.20):
            w = rnd.uniform(0.16, 0.30)
            out.append(('pxy', 'grass.202', hexa(x, y, w, w * 0.6), -0.02, 0.006 + 0.001 * (j % 2)))
    out += stones([(rnd.uniform(-1.0, 1.0), rnd.uniform(-1.0, y1 - 0.3), 0.08, 0.06, 0.010) for _ in range(3)], z0=-0.02)
    return out
def pen_edge(seed=97):
    """The floor along the fence: earth whole to a front at about y = 0.45, its line wandering
    (whole-period sines, so edges meet piece to piece); turf lobes biting in over the front, earth
    scuffed out in patches thinning to about 1.05; tufts left standing under the rails."""
    rnd = random.Random(seed)
    ks = [(rnd.uniform(0.09, 0.15) / (f ** 0.6), rnd.uniform(0, 2 * math.pi), f) for f in (1, 2, 3, 5)]
    front = lambda x: 0.45 + sum(a * math.sin(2 * math.pi * f * (x + H) / 2.5 + p) for a, p, f in ks)
    fp = lambda x: front(x) - front(-H)                # no step at the ends
    out = []
    for i in range(20):
        x0, x1 = -H + 0.125 * i, -H + 0.125 * (i + 1)
        out.append(('pxy', PEN_EARTH, [(x0, -H), (x1, -H), (x1, 0.45 + fp(x1)), (x0, 0.45 + fp(x0))], -0.02, 0.003))
    out += pen_floor(seed + 1, y1=0.30, wallows=1, pats=3, hay=3, turf=2)
    k = 0
    for X in [-1.05 + 0.24 * j + rnd.uniform(-0.05, 0.05) for j in range(9)]:
        yf = 0.45 + fp(X)
        w, d = rnd.uniform(0.20, 0.36), rnd.uniform(0.10, 0.18)
        if rnd.random() < 0.8:                         # turf lapping in over the front
            out.append(('pxy', 'grass.202', hexa(X, yf - d * rnd.uniform(0.15, 0.40), w, d), -0.02, 0.006 + 0.001 * (k % 3)))
        for band, w0 in ((0.18, 0.26), (0.38, 0.18), (0.58, 0.11)):   # earth scuffed out into the turf
            if rnd.random() < 0.65 - band * 0.6:
                ww = w0 * rnd.uniform(0.8, 1.2)
                out.append(('pxy', PEN_EARTH, hexa(X + rnd.uniform(-0.10, 0.10), yf + band, ww, ww * 0.6), -0.02, 0.003))
        k += 1
    out += tufts([(x, 1.02 + rnd.uniform(-0.06, 0.06), rnd.uniform(0.16, 0.24), 0.12, 0.05) for x in (-0.85, -0.30, 0.25, 0.80)])
    out += straw([(rnd.uniform(-0.9, 0.9), 0.58 + rnd.uniform(-0.04, 0.08), rnd.uniform(0, 180), 0.22) for _ in range(2)])
    return out
def pens():
    return [piece('ground_pen_trampled_a', pen_floor(131)), piece('ground_pen_trampled_b', pen_floor(149, wallows=2, pats=7, hay=4, turf=5)),
            piece('ground_pen_trampled_edge_a', pen_edge())]

# ================================================================ paving fraying into turf
# (request edge_cobble_fray_a). The quay apron and the chapel gate don't end on a
# kerb: the setts come loose. Edge frame: the cobble tile on -Y meets the piece flush at y = 0
# with the same drawing (stone.201), so the join is seamless. Out on +Y, a band of setts gapped
# with earth (to b1, about 0.3), then bare earth with loose setts and a few flags lying in it,
# sparser outward (to b2, about 0.8), then turf lobes lapping in and lone stones out to about 1.15.
# b1 and b2 wander but come back to 0.32 and 0.82 at both ends, so any run meets any other.
# The slabs sit over the lawn shader (groundY -0.08) like edge_cobble_grass's: setts top 0,
# the earth a few mm under them so the setts win where two runs cross.
FR_B1, FR_B2 = 0.50, 0.88
def fr_sett(x, y, w, d, a, top, mat='stone.001', z0=-0.09):
    """One loose sett: a rounded oblong turned by a degrees."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    pts = [(-w / 2, -d * 0.3), (-w * 0.38, -d / 2), (w * 0.38, -d / 2), (w / 2, -d * 0.3), (w / 2, d * 0.3), (w * 0.38, d / 2), (-w * 0.38, d / 2), (-w / 2, d * 0.3)]
    return ('pxy', mat, [(x + px * c - py * s, y + px * s + py * c) for px, py in pts], z0, top)
def fr_fill(rnd, pts_d, d0, d1, gaps, loose, flags, turf, tufts_n, frame, smin, smax, top_base=0.0, keep=lambda s: True):
    """The scatter over a fray, in (s, d) coordinates: s along the edge, d out from it; frame maps
    (s, d) to the piece's x, y. pts_d(s) gives (b1, b2) at s. keep(s) drops features near the ends."""
    out, z = [], top_base
    def at(s, d): return frame(s, d)
    for _ in range(gaps):                         # missing setts: earth showing through the band, more of them outward
        s = rnd.uniform(smin, smax)
        if not keep(s): continue
        b1, b2 = pts_d(s); d = b1 * (1 - rnd.random() ** 2.2) - 0.04
        x, y = at(s, d); w = rnd.uniform(0.09, 0.20) * (0.7 + 0.5 * d / b1 if d > 0 else 0.6)
        out.append(('pxy', 'dirt.202', hexa(x, y, w, w * rnd.uniform(0.6, 0.9)), -0.02, z + 0.002 + 0.0005 * (len(out) % 3)))
    for _ in range(loose):                        # loose setts in the earth, thinning outward
        s = rnd.uniform(smin, smax)
        if not keep(s): continue
        b1, b2 = pts_d(s); d = b1 - 0.03 + (b2 + 0.30 - b1) * rnd.random() ** 1.7
        x, y = at(s, d); w = rnd.uniform(0.10, 0.15)
        out.append(fr_sett(x, y, w, w * rnd.uniform(0.70, 0.90), rnd.uniform(0, 180), z + rnd.uniform(0.008, 0.013)))
    for _ in range(flags):                        # a few flags tipped out of the paving's edge
        s = rnd.uniform(smin, smax)
        if not keep(s): continue
        b1, b2 = pts_d(s); x, y = at(s, b1 + rnd.uniform(0.04, 0.20)); w = rnd.uniform(0.24, 0.32)
        out.append(fr_sett(x, y, w, w * rnd.uniform(0.65, 0.80), rnd.uniform(-25, 25), z + 0.014, 'stone.204'))
    for k in range(turf):                         # turf lobes over the earth's outer edge and islands in it
        s = rnd.uniform(smin, smax)
        if not keep(s): continue
        b1, b2 = pts_d(s); d = b2 + rnd.uniform(-0.28, 0.06) if k % 3 else rnd.uniform(b1 + 0.12, b2 - 0.10)
        x, y = at(s, d); w = rnd.uniform(0.20, 0.38)
        out.append(('pxy', 'grass.202', hexa(x, y, w, w * rnd.uniform(0.55, 0.75)), -0.03, z + 0.006 + 0.001 * (k % 3)))
    for _ in range(4):                            # earth scuffed out into the turf
        s = rnd.uniform(smin, smax)
        if not keep(s): continue
        b1, b2 = pts_d(s); x, y = at(s, b2 + rnd.uniform(0.08, 0.28)); w = rnd.uniform(0.10, 0.20)
        out.append(('pxy', 'dirt.202', hexa(x, y, w, w * 0.6), -0.09, z + 0.003))
    tl = []
    for _ in range(tufts_n):                      # a few tufts where the turf takes over
        s = rnd.uniform(smin, smax)
        if not keep(s, True): continue
        b1, b2 = pts_d(s); x, y = at(s, b2 + rnd.uniform(-0.12, 0.10))
        tl.append((x, y, rnd.uniform(0.18, 0.26), 0.13, z + rnd.uniform(0.04, 0.055)))
    return out + tufts(tl)
def fr_run(L=2.5, seed=1, gaps=40, loose=20, flags=2, turf=14, tufts_n=3):
    rnd = random.Random(seed); n1, n2 = fp_noise(rnd), fp_noise(rnd)
    def pts_d(x):
        u = min(1.0, max(0.0, (x + L / 2) / L)); f = math.sin(math.pi * u) ** 0.7
        return FR_B1 + 0.14 * f * n1(u), FR_B2 + 0.12 * f * n2(u)
    out, n = [], int(round(L / 0.125))
    for i in range(n):
        xa, xb = -L / 2 + 0.125 * i, -L / 2 + 0.125 * (i + 1)
        (a1, a2), (c1, c2) = pts_d(xa), pts_d(xb)
        out.append(('pxy', 'stone.201', [(xa, 0.0), (xb, 0.0), (xb, c1), (xa, a1)], -0.09, 0.0))
        out.append(('pxy', 'dirt.202', [(xa, a1 - 0.02), (xb, c1 - 0.02), (xb, c2), (xa, a2)], -0.095, -0.003))
    m = 0.14 if L < 2.5 else 0.16
    keep = lambda s, tall=False: abs(s) < L / 2 - (0.75 if tall else m)
    return out + fr_fill(rnd, pts_d, 0, 0, gaps, loose, flags, turf, tufts_n, lambda s, d: (s, d), -L / 2, L / 2, keep=keep)
def fr_corner_out(seed=7):
    """The paving's convex corner: the quadrant x > 0, y > 0 (the legs' runs lie along -X and -Y),
    the bands swung round the point at radius b1, b2."""
    rnd = random.Random(seed); n1, n2 = fp_noise(rnd), fp_noise(rnd)
    R = 0.55                                      # arc length per radian for s
    def pts_d(s):
        u = min(1.0, max(0.0, s / (R * math.pi / 2))); f = math.sin(math.pi * u) ** 0.7
        return FR_B1 + 0.07 * f * n1(u), FR_B2 + 0.10 * f * n2(u)
    def frame(s, d):
        t = s / R; return (max(d, 0.0) * math.cos(t) + min(d, 0.0) * 0.7, max(d, 0.0) * math.sin(t) + min(d, 0.0) * 0.7)
    out, n = [], 8
    for i in range(n):
        ta, tb = (math.pi / 2) * i / n, (math.pi / 2) * (i + 1) / n
        (a1, a2), (c1, c2) = pts_d(ta * R), pts_d(tb * R)
        out.append(('pxy', 'stone.201', [(0.0, 0.0), (a1 * math.cos(ta), a1 * math.sin(ta)), (c1 * math.cos(tb), c1 * math.sin(tb))], -0.09, 0.0))
        out.append(('pxy', 'dirt.202', [((a1 - 0.02) * math.cos(ta), (a1 - 0.02) * math.sin(ta)), ((c1 - 0.02) * math.cos(tb), (c1 - 0.02) * math.sin(tb)),
                                        (c2 * math.cos(tb), c2 * math.sin(tb)), (a2 * math.cos(ta), a2 * math.sin(ta))], -0.095, -0.003))
    keep = lambda s, tall=False: 0.10 < s < R * math.pi / 2 - 0.10
    return out + fr_fill(rnd, pts_d, 0, 0, 16, 11, 1, 8, 2, frame, 0.0, R * math.pi / 2, keep=keep)
def fr_corner_in(seed=9):
    """The paving's concave corner: the lawn is the notch x > 0, y > 0, the legs' runs along +X and +Y
    cross over the square [0, 0.95]. A pad laid 1.8 cm over that square re-draws it as one: the setts
    an L round the notch's point (distance to the paving = min(x, y)), the earth, the turf in the
    notch's far corner, with its own gaps and loose setts."""
    rnd = random.Random(seed); S, z = 1.0, 0.018
    B1, B2 = FR_B1, FR_B2                         # convex parts only (prism_xy): the L as two oblongs each
    out = [('pxy', 'stone.201', [(0, 0), (S, 0), (S, B1), (0, B1)], -0.09, z), ('pxy', 'stone.201', [(0, B1), (B1, B1), (B1, S), (0, S)], -0.09, z),
           ('pxy', 'stone.201', [(B1, B1 - 0.01), (B1 + 0.09, B1 - 0.01), (B1, B1 + 0.09)], -0.09, z),
           ('pxy', 'dirt.202', [(B1 - 0.02, B1 - 0.02), (S, B1 - 0.02), (S, B2), (B1 - 0.02, B2)], -0.095, z - 0.003),
           ('pxy', 'dirt.202', [(B1 - 0.02, B2 - 0.01), (B2, B2 - 0.01), (B2, S), (B1 - 0.02, S)], -0.095, z - 0.003),
           ('pxy', 'grass.202', [(FR_B2 + 0.02, FR_B2 - 0.10), (S, FR_B2 - 0.04), (S, S), (FR_B2 - 0.04, S), (FR_B2 - 0.10, FR_B2 + 0.02)], -0.095, z + 0.006)]
    pts_d = lambda s: (FR_B1, FR_B2)
    def frame(s, d):                              # s runs out along +X then back up +Y round the L
        return (s, d) if s < S else (d, 2 * S - s)
    keep = lambda s, tall=False: 0.06 < s < 2 * S - 0.06 and abs(s - S) > (0.20 if tall else 0.0)
    return out + fr_fill(rnd, pts_d, 0, 0, 24, 12, 1, 8, 2, frame, 0.0, 2 * S, top_base=z, keep=keep)
def frays():
    return [piece('edge_cobble_fray_a', fr_run(seed=41)), piece('edge_cobble_fray_b', fr_run(seed=52, flags=1)),
            piece('edge_cobble_fray_c', fr_run(seed=63, flags=3, gaps=52)), piece('edge_cobble_fray_short_a', fr_run(L=1.25, seed=74, gaps=20, loose=10, flags=1, turf=7, tufts_n=0)),
            piece('edge_cobble_fray_corner_out_a', fr_corner_out()), piece('edge_cobble_fray_corner_in_a', fr_corner_in())]

# ================================================================ plants over the paving's edge
# (request ground_overgrowth_a). Where the quay's paving meets turf the grass doesn't
# stop at the line: turf laps over the setts, moss creeps out in front of it, grass, thrift and
# weeds stand on the edge, and green runs on down the sett joints for about half a unit. Edge frame
# like the fray's: the paving on -Y, the turf on +Y, the origin the middle of the edge line. The
# joint weeds follow cobble_tile_a's own joints (cobble_layout), so laid on a cell centre with no
# turn at a cobble tile's +Y edge they sit in the drawing's joints; on any other paving they read
# as weedy cracks. Everything lies 6-30 mm over the paving, so it also sits over a fray or a kerb lip.
OG_U = 2.5 / 80                                   # one texel of the paving drawings
def og_leaf(x, y, a, L, w):
    """One flat leaf, a pointed oval L long, w wide, turned by a degrees, its base at (x, y)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    pts = [(0, 0), (L * 0.3, -w / 2), (L * 0.7, -w * 0.4), (L, 0), (L * 0.7, w * 0.4), (L * 0.3, w / 2)]
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in pts]
def og_rosette(x, y, r, rnd, flower=False, top=0.022):
    """A flat weed (plantain, dandelion): five or six leaves round a point, a yellow head or two."""
    n = rnd.choice((5, 6)); a0 = rnd.uniform(0, 360)
    out = [('pxy', 'grass.203', og_leaf(x, y, a0 + k * 360 / n + rnd.uniform(-12, 12), r * rnd.uniform(0.8, 1.1), r * 0.42), -0.01, top + 0.001 * (k % 3)) for k in range(n)]
    if flower: out.append(('pxy', 'gold', octo_(x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), 0.04), top, top + 0.03))
    return out
def og_thrift(x, y, w, top):
    """A sea-pink cushion: a grass bun with the pink heads crowded on its crown."""
    return [('pxy', 'grass.201', hexa(x, y, w, w * 0.7), -0.02, top - 0.03), ('pxy', 'red.201', hexa(x, y - 0.01, w * 0.72, w * 0.5), top - 0.035, top)]
def og_moss(x, y, w, d, k):
    return ('pxy', 'pine', hexa(x, y, w, d), -0.01, 0.018 + 0.002 * (k % 4))
def og_joints(rnd, depth=0.56, dens=1.0, x0=-1.25, x1=1.25, keep=lambda x, y: True):
    """Green down the sett joints: cobble_layout's joint texels in the tile's top `depth` rows, merged
    into runs, kept more often near the edge; each a strip 2 texels wide over the joint texel."""
    own, _meta = DRAW['cobble_layout'](); n = len(own); rows = int(round(depth / OG_U))
    runs = []
    for y in range(rows):                         # course joints: the sett's last row before the next one down
        x = 0
        while x < n:
            if own[y][x] != own[(y + 1) % n][x]:
                x_ = x
                while x_ + 1 < n and own[y][x_ + 1] != own[(y + 1) % n][x_ + 1]: x_ += 1
                runs.append(('h', y, x, x_)); x = x_ + 1
            else: x += 1
    for x in range(n):                            # head joints: the sett's last column before the next one along
        y = 0
        while y < rows:
            if own[y][x] != own[y][(x + 1) % n]:
                y_ = y
                while y_ + 1 < rows and own[y_ + 1][x] != own[y_ + 1][(x + 1) % n]: y_ += 1
                runs.append(('v', x, y, y_)); y = y_ + 1
            else: y += 1
    out, sprigs = [], []                          # sprigs: little tufts standing in the joints
    for k, (kind, a, b0, b1) in enumerate(runs):
        if kind == 'h':                           # row a, columns b0..b1
            Y = -(a + 0.5) * OG_U; X0, X1 = b0 * OG_U - 1.25, (b1 + 1) * OG_U - 1.25
            d = -Y
        else:                                     # column a, rows b0..b1
            X = (a + 0.5) * OG_U - 1.25; Y0, Y1 = -(b1 + 1) * OG_U, -b0 * OG_U
            d = -(Y0 + Y1) / 2
        p = dens * min(1.0, 1.3 * max(0.0, 1 - d / (depth + 0.08)) ** 0.7)
        if rnd.random() > p: continue
        mat = 'pine' if rnd.random() < 0.25 else 'grass.202'      # mostly the verge's green: dark moss alone sinks into the dark joint
        top = 0.007 + 0.001 * (k % 4); hw = OG_U * (1.5 if d < 0.2 else 1.0)   # 3 texels wide near the turf, 2 further out
        if kind == 'h':
            L = X1 - X0
            if L > 0.16 and rnd.random() < 0.5:   # long course joints: only part of it greened
                c = rnd.uniform(X0, X1); h = L * rnd.uniform(0.25, 0.45); X0, X1 = max(X0, c - h), min(X1, c + h)
            X0, X1 = max(X0, x0 + 0.04), min(X1, x1 - 0.04)
            if X1 - X0 < 0.06 or not keep((X0 + X1) / 2, Y): continue
            out.append(('pxy', mat, [(X0, Y - hw), (X1, Y - hw), (X1, Y + hw), (X0, Y + hw)], -0.01, top))
            if d < 0.35 and rnd.random() < 0.3: sprigs.append((rnd.uniform(X0, X1), Y, 0.10, 0.07, 0.035))
        else:
            if Y0 < -depth: Y0 = -depth
            if d > 0.12: Y0 = max(Y0, Y1 - (Y1 - Y0) * rnd.uniform(0.5, 1.0))   # deeper, they peter out
            if Y1 - Y0 < 0.06 or not (x0 + 0.04 < X < x1 - 0.04) or not keep(X, (Y0 + Y1) / 2): continue
            out.append(('pxy', mat, [(X - hw, Y0), (X + hw, Y0), (X + hw, Y1), (X - hw, Y1)], -0.01, top))
    return out + tufts(sprigs)
def og_strip(L=2.5, seed=1, tufts_n=8, thrift_n=3, weeds_n=3, moss_n=14, dens=1.0, flowers=1):
    rnd = random.Random(seed); n1 = fp_noise(rnd)
    def bin_(x):                                  # the turf's front over the paving, back to -0.14 at both ends
        u = min(1.0, max(0.0, (x + L / 2) / L)); return -0.16 - 0.10 * math.sin(math.pi * u) ** 0.7 * n1(u)
    out, m = [], int(round(L / 0.125))
    for i in range(m):                            # the turf band: from its front back over the edge into the lawn
        xa, xb = -L / 2 + 0.125 * i, -L / 2 + 0.125 * (i + 1)
        out.append(('pxy', 'grass.202', [(xa, bin_(xa)), (xb, bin_(xb)), (xb, 0.06), (xa, 0.06)], -0.09, 0.014))
    for k in range(int(L / 0.16)):                # the back steps down to the lawn (groundY -0.08) in ragged lobes, so there's no hard line
        w = rnd.uniform(0.22, 0.34); lim = L / 2 - w / 2 - 0.08   # kept inside the piece's length, so strips in a row don't overlap
        x = max(-lim, min(lim, -L / 2 + 0.16 * (k + 0.5) + rnd.uniform(-0.04, 0.04)))
        out.append(('pxy', 'grass.202', hexa(x, rnd.uniform(0.05, 0.12), w, w * 0.55), -0.12, -0.025 - 0.002 * (k % 3)))
        out.append(('pxy', 'grass.202', hexa(x + (0.08 if x < lim - 0.08 else -0.08), rnd.uniform(0.15, 0.24), w, w * 0.5), -0.12, -0.055 - 0.002 * (k % 3)))
    for k in range(18):                           # lobes: the band's front and back ragged, tongues spilling out over the setts
        x = rnd.uniform(-L / 2 + 0.15, L / 2 - 0.15); w = rnd.uniform(0.18, 0.32)
        y = bin_(x) - rnd.uniform(0.02, 0.14) if k % 3 else rnd.uniform(-0.04, 0.06)
        out.append(('pxy', 'grass.202', hexa(x, y, w, w * 0.6), -0.09, 0.015 + 0.001 * (k % 3)))
    for k in range(moss_n):                       # moss creeping out in front of the turf
        x = rnd.uniform(-L / 2 + 0.10, L / 2 - 0.10); w = rnd.uniform(0.12, 0.24)
        out.append(og_moss(x, bin_(x) - rnd.uniform(-0.04, 0.10), w, w * rnd.uniform(0.5, 0.7), k))
    tl = []
    for k in range(tufts_n):                      # grass standing on the edge
        x = -L / 2 + (k + 0.5 + rnd.uniform(-0.3, 0.3)) * L / tufts_n
        if abs(x) > L / 2 - 0.14: continue
        tl.append((x, rnd.uniform(-0.10, 0.10), rnd.uniform(0.20, 0.30), rnd.uniform(0.12, 0.16), rnd.uniform(0.07, 0.12)))
    out += tufts(tl)
    for k in range(thrift_n):                     # sea pinks, on the turf's front
        x = rnd.uniform(-L / 2 + 0.25, L / 2 - 0.25)
        out += og_thrift(x, bin_(x) + rnd.uniform(0.02, 0.10), rnd.uniform(0.20, 0.26), rnd.uniform(0.07, 0.09))
    for k in range(weeds_n):                      # flat weeds out on the setts
        x = rnd.uniform(-L / 2 + 0.25, L / 2 - 0.25)
        out += og_rosette(x, bin_(x) - rnd.uniform(0.06, 0.20), rnd.uniform(0.09, 0.12), rnd, flower=k < flowers)
    return out + og_joints(rnd, dens=dens, x0=-L / 2, x1=L / 2)
def og_corner(seed=11):
    """The paving's convex corner: the paving the quadrant x < 0, y < 0, the strips along -X and -Y
    ending at the point; this wraps the turf, moss and a big tuft round it."""
    rnd = random.Random(seed); out = []
    for i in range(8):                            # turf fan round the point, out to 0.22
        ta, tb = (math.pi / 2) * i / 8, (math.pi / 2) * (i + 1) / 8
        out.append(('pxy', 'grass.202', [(0.0, 0.0), (0.24 * math.cos(ta), 0.24 * math.sin(ta)), (0.24 * math.cos(tb), 0.24 * math.sin(tb))], -0.09, 0.014))
    out.append(('pxy', 'grass.202', [(-0.22, -0.22), (0.0, -0.22), (0.0, 0.0), (-0.22, 0.0)], -0.09, 0.0145))   # the legs' front, rounded off over the point
    out.append(('pxy', 'grass.202', octo_(-0.14, -0.14, 0.14), -0.09, 0.015))
    for k, (x, y, w) in enumerate(((-0.24, -0.20, 0.20), (-0.20, -0.26, 0.16), (-0.30, -0.12, 0.14), (-0.10, -0.30, 0.15), (0.05, 0.22, 0.18), (0.22, 0.04, 0.16))):
        out.append(og_moss(x, y, w, w * 0.65, k))
    out += tufts([(-0.02, -0.02, 0.32, 0.20, 0.13), (0.16, 0.10, 0.22, 0.14, 0.08), (-0.20, -0.06, 0.20, 0.13, 0.07)])
    out += og_thrift(-0.08, -0.22, 0.22, 0.08) + og_thrift(0.12, -0.08, 0.18, 0.07)
    out += og_rosette(-0.36, -0.30, 0.10, rnd, flower=True)
    return out
def og_clump_a(seed=21):
    """A free tuft of grass and thrift standing on the paving, rooted in a joint, sprigs down the joints."""
    rnd = random.Random(seed)
    out = [og_moss(0.0, 0.0, 0.40, 0.28, 0), og_moss(0.10, -0.10, 0.22, 0.14, 1)]
    out += tufts([(-0.06, 0.04, 0.30, 0.18, 0.14), (0.10, 0.08, 0.20, 0.13, 0.10), (-0.16, -0.06, 0.18, 0.12, 0.08)])
    out += og_thrift(0.10, -0.08, 0.22, 0.09)
    for k, (x, y, a, L) in enumerate(((0.18, 0.02, 0, 0.30), (-0.20, 0.02, 180, 0.22), (0.0, -0.12, -90, 0.18), (-0.02, 0.14, 90, 0.14))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(('pxy', 'grass.201' if k % 2 else 'pine', [(x - s * OG_U, y + c * OG_U), (x + c * L - s * OG_U, y + s * L + c * OG_U),
                                                              (x + c * L + s * OG_U, y + s * L - c * OG_U), (x + s * OG_U, y - c * OG_U)], -0.01, 0.008 + 0.001 * k))
    return out + og_rosette(-0.24, -0.16, 0.08, rnd)
def og_clump_b():
    """A moss cushion on the paving: a low dome in three tiers, a few grass blades through it."""
    out = [('pxy', 'pine', octo_(0.0, 0.0, 0.22), -0.01, 0.025), ('pxy', 'pine', octo_(0.03, -0.01, 0.16), 0.0, 0.040), ('pxy', 'pine', octo_(0.05, -0.02, 0.09), 0.0, 0.050),
           ('pxy', 'pine', hexa(-0.20, 0.12, 0.18, 0.12), -0.01, 0.020), ('pxy', 'pine', hexa(0.24, -0.10, 0.14, 0.10), -0.01, 0.021)]
    for k, (x, y, a, L) in enumerate(((0.20, 0.03, 0, 0.22), (-0.20, -0.04, 180, 0.24), (0.02, -0.20, -90, 0.16))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(('pxy', 'pine', [(x - s * OG_U, y + c * OG_U), (x + c * L - s * OG_U, y + s * L + c * OG_U), (x + c * L + s * OG_U, y + s * L - c * OG_U), (x + s * OG_U, y - c * OG_U)], -0.01, 0.010 + 0.001 * k))
    return out + tufts([(-0.10, 0.08, 0.14, 0.09, 0.07), (0.12, 0.10, 0.12, 0.08, 0.06)])
def overgrowth():
    return [piece('ground_overgrowth_a', og_strip(seed=31)),
            piece('ground_overgrowth_b', og_strip(seed=47, tufts_n=4, thrift_n=1, weeds_n=2, moss_n=8, dens=0.55, flowers=0)),
            piece('ground_overgrowth_corner_a', og_corner()),
            piece('ground_overgrowth_clump_a', og_clump_a()), piece('ground_overgrowth_clump_b', og_clump_b())]

# The footpath along a curve (requests path_foot_bend_a, path_foot_fork_a): the same
# sand, soft turf edges, grass midline and stones as the straight pieces, laid along a centre line
# P(u) instead of X. Stations every ~0.125 of arc; each edge is offset along the normal, so the
# sand keeps its width round a bend. The noise fades to 0 at both ends, where the sand is 0.96 wide
# square to the path: so a bend meets a straight piece at an edge centre, and a diagonal meets the
# next diagonal at a cell corner (its mouth then overhangs the two side cells by 0.34, like any decal).
def fpc_stations(curve, step=0.125):
    us = [i / 400 for i in range(401)]; pts = [curve(u) for u in us]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
    S = cum[-1]; n = max(2, int(round(S / step))); out, j = [], 0
    for i in range(n + 1):
        s = S * i / n
        while j < 399 and cum[j + 1] < s: j += 1
        t = 0.0 if cum[j + 1] == cum[j] else (s - cum[j]) / (cum[j + 1] - cum[j])
        out.append(us[j] + t * (us[j + 1] - us[j]))
    return out, S
def fpc_frame(curve, u):
    e = 1e-3; a, b = curve(max(0.0, u - e)), curve(min(1.0, u + e))
    tx, ty = b[0] - a[0], b[1] - a[1]; m = math.hypot(tx, ty)
    return curve(u), (tx / m, ty / m), (-ty / m, tx / m)
def fpc_body(curve, seed, hw=None, wobble=0.15, mat='dirt.205', top=0.004):
    """Sand quads along curve(u), u 0..1. hw(fade) gives the half width (default the straight
    footpath's: 0.48 at the ends, a little wider between). Returns parts, stations, rnd; a station
    is (point, tangent, normal, right edge, left edge, arc length)."""
    rnd = random.Random(seed); nl, nr = fp_noise(rnd), fp_noise(rnd); bulge = rnd.uniform(0.05, 0.10)
    hw = hw or (lambda f: FP_HW + bulge * f)
    us, S = fpc_stations(curve); st = []
    for k, u in enumerate(us):
        (x, y), t, nm = fpc_frame(curve, u); f = math.sin(math.pi * u) ** 0.7; h = hw(f)
        dl, dr = h + wobble * f * nl(u) / 1.4, h + wobble * f * nr(u) / 1.4
        st.append(((x, y), t, nm, (x - nm[0] * dr, y - nm[1] * dr), (x + nm[0] * dl, y + nm[1] * dl), S * k / (len(us) - 1)))
    out = [('pxy', mat, [r0, r1, l1, l0], -0.02, top) for (_, _, _, r0, l0, _), (_, _, _, r1, l1, _) in zip(st, st[1:])]
    return out, st, rnd
def fpc_at(st, s):
    S = st[-1][5]; return st[min(len(st) - 1, max(0, int(round(s / S * (len(st) - 1)))))]
def fpc_dist(st, x, y):
    return min(math.hypot(x - p[0], y - p[1]) for p, *_ in st)
def fpc_soft(st, rnd, every=0.30, keep=lambda x, y: True, lap=0.75, scuff=0.40, s0=0.12, s1=None):
    """Turf lobes over both edges and sand scraps out in the turf, 0.12 of arc off the ends."""
    out, k = [], 0; s = s0 + rnd.uniform(0, every); s1 = st[-1][5] - 0.12 if s1 is None else s1
    while s < s1:
        p, t, nm, r, l, _ = fpc_at(st, s)
        for side, e in ((-1, r), (1, l)):
            if rnd.random() < lap:
                w, d = rnd.uniform(0.18, 0.36), rnd.uniform(0.10, 0.18); a, b = rnd.uniform(-0.06, 0.06), d * rnd.uniform(0.15, 0.45)
                x, y = e[0] + t[0] * a - side * nm[0] * b, e[1] + t[1] * a - side * nm[1] * b
                if keep(x, y): out.append(('pxy', 'grass.202', hexa(x, y, w, d), -0.02, 0.006 + 0.001 * (k % 3)))
            if rnd.random() < scuff:
                w, d = rnd.uniform(0.10, 0.22), rnd.uniform(0.06, 0.12); a, b = rnd.uniform(-0.1, 0.1), rnd.uniform(0.05, 0.14)
                x, y = e[0] + t[0] * a + side * nm[0] * b, e[1] + t[1] * a + side * nm[1] * b
                if keep(x, y): out.append(('pxy', 'dirt.205', hexa(x, y, w, d), -0.02, 0.003))
            k += 1
        s += every * rnd.uniform(0.7, 1.3)
    return out
def fpc_midline(st, rnd, s0=0.0, s1=None, keep=lambda x, y: True):
    """The broken grass line down the middle, dashes square to the path."""
    out, s = [], s0 + rnd.uniform(0.0, 0.25); s1 = st[-1][5] if s1 is None else s1
    while s < s1 - 0.15:
        ln = rnd.uniform(0.10, 0.26); sa, sb = s, min(s + ln, s1 - 0.02)
        (pa, ta, na, *_), (pb, tb, nb, *_) = fpc_at(st, sa), fpc_at(st, sb)
        ja, jb, w = rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(0.065, 0.085)
        ca = (pa[0] + na[0] * ja, pa[1] + na[1] * ja); cb = (pb[0] + nb[0] * jb, pb[1] + nb[1] * jb)
        if math.dist(ca, cb) > 0.05 and keep((ca[0] + cb[0]) / 2, (ca[1] + cb[1]) / 2):
            o = lambda c, n_, k_: (c[0] + n_[0] * k_, c[1] + n_[1] * k_)
            out.append(('pxy', 'grass.202', [o(ca, na, -w * 0.4), o(cb, nb, -w * 0.4), o(cb, tb, 0.04), o(cb, nb, w * 0.4), o(ca, na, w * 0.4), o(ca, ta, -0.04)], -0.02, 0.006))
        s = sb + rnd.uniform(0.20, 0.45)
    return out
def fpc_stones(st, rnd, n, keep=lambda x, y: True):
    lst = []
    for _ in range(n):
        p, t, nm, r, l, _ = fpc_at(st, rnd.uniform(0.15, st[-1][5] - 0.15))
        side, f = rnd.choice((-1, 1)), rnd.uniform(0.12, 0.85); e = l if side > 0 else r
        x, y = p[0] + (e[0] - p[0]) * f, p[1] + (e[1] - p[1]) * f; w = rnd.uniform(0.07, 0.12)
        if keep(x, y): lst.append((x, y, w, w * 0.8, 0.010 + 0.004 * rnd.random()))
    return stones(lst, z0=-0.02)
def fpc_piece(curve, seed, stones_n=7):
    body, st, rnd = fpc_body(curve, seed)
    return body + fpc_midline(st, rnd) + fpc_soft(st, rnd) + fpc_stones(st, rnd, stones_n)
def bezier(p0, p1, p2, p3):
    return lambda u: tuple((1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
FPC_BEND = lambda u: (-1.25 + 1.25 * math.cos(math.pi / 2 * (1 - u)), -1.25 + 1.25 * math.sin(math.pi / 2 * (1 - u)))   # -X edge to -Y edge round the -X-Y corner
FPC_DIAG = lambda u: (-1.25 + 2.5 * u, -1.25 + 2.5 * u)
FPC_HALF = bezier((-1.25, 0.0), (-0.05, 0.0), (0.40, 0.40), (1.25, 1.25))                                               # -X edge centre to the +X+Y corner, leaving at 45°
def fp_fork_y(seed=41):
    """Two arms from the -X edge, together for half a metre, parting at x ~ -0.7 and running out at
    45° to curl into the -Y and +Y edge centres; where they part the sand is wide and a turf tongue
    pushes into the crotch."""
    arm = lambda sg: bezier((-1.25, 0.0), (-0.70, 0.0), (0.0, sg * 0.70), (0.0, sg * 1.25))
    b1, s1, r1 = fpc_body(arm(-1), seed); b2, s2, r2 = fpc_body(arm(1), seed + 1, top=0.0045)
    out_of = lambda st, d: (lambda x, y: fpc_dist(st, x, y) > d)
    out = b1 + b2 + [('pxy', 'dirt.205', hexa(-0.72, 0.0, 0.95, 1.20), -0.02, 0.0035)]      # the split worn wide
    out += fpc_midline(s1, r1, keep=lambda x, y: x > -0.60 or y < -0.10) + fpc_midline(s2, r2, keep=out_of(s1, 0.30))
    out += [('pxy', 'grass.202', hexa(x, y, w, d), -0.02, 0.006 + 0.001 * k) for k, (x, y, w, d) in      # the crotch's turf tongue
            enumerate([(0.05, 0.0, 0.50, 0.46), (-0.18, 0.0, 0.26, 0.22), (-0.30, 0.04, 0.12, 0.10)])]
    out += fpc_soft(s1, r1, keep=out_of(s2, 0.55)) + fpc_soft(s2, r2, keep=out_of(s1, 0.55))
    out += fpc_stones(s1, r1, 5) + fpc_stones(s2, r2, 4, keep=out_of(s1, 0.5)) + stones([(-0.40, 0.42, 0.11, 0.09, 0.013)], z0=-0.02)
    return out
def fp_fork_t(seed=53):
    """The footpath straight along X, a fainter side path leaving it for the +Y edge centre: it cuts
    the corner off the junction, narrower (0.56 across mid-way) and more broken, turf holes in its
    sand and no grass line; it still meets the +Y edge 0.96 wide, so it joins any footpath piece."""
    mb, ms, mr = fpc_body(lambda u: (-1.25 + 2.5 * u, 0.0), seed)
    br = bezier((-0.50, 0.0), (-0.12, 0.25), (0.0, 0.70), (0.0, 1.25))
    bb, bs, brn = fpc_body(br, seed + 1, hw=lambda f: FP_HW - 0.20 * f, top=0.0035)
    out = mb + bb + fpc_midline(ms, mr)
    out += fpc_soft(ms, mr, keep=lambda x, y: fpc_dist(bs, x, y) > 0.45 or y < 0)
    out += fpc_soft(bs, brn, every=0.22, lap=0.9, scuff=0.2, s0=0.55, keep=lambda x, y: y > 0.50)
    holes = [(0.02, 0.62, 0.20, 0.12), (-0.03, 0.95, 0.14, 0.10), (-0.10, 0.42, 0.12, 0.08)]   # turf through the side path's sand
    out += [('pxy', 'grass.202', hexa(x, y, w, d), -0.02, 0.006) for x, y, w, d in holes]
    out += fpc_stones(ms, mr, 6, keep=lambda x, y: y < 0.3) + stones([(0.12, 0.80, 0.08, 0.06, 0.011)], z0=-0.02)
    return out
def footpaths_curved():
    return [piece('path_foot_bend_a', fpc_piece(FPC_BEND, 61)), piece('path_foot_diag_a', fpc_piece(FPC_DIAG, 67, stones_n=9)),
            piece('path_foot_half_a', fpc_piece(FPC_HALF, 71)), piece('path_foot_half_b', fpc_piece(lambda u: (FPC_HALF(u)[0], -FPC_HALF(u)[1]), 73)),
            piece('path_foot_fork_a', fp_fork_y()), piece('path_foot_fork_b', fp_fork_t())]

# ================================================================ footpath steps up a turf slope
# (request path_steps_turf_a: the lamp path's steps). The island footpath climbing one
# terrain level (RISE 0.60) across a cell: it comes in at the -X edge centre at ground (like any
# path_foot piece, 0.96 of sand) and leaves at the +X edge centre at 0.60 onto a ground_rise_top_a.
# Rough granite risers about 1.2 across, set into the turf, sand treads between, turf and heather
# crowding the stones' ends. The turf is a heightfield over the whole cell: beside the path it rides
# up with the treads (a turf bank a few cm over them), away from it it eases into ground_slope_a's
# profile (flat at the lawn on the lower half, up to 0.60 over the upper half), so at the cell's
# side edges a ground_slope_a laid along the same rise meets it. Risers show only when the path
# climbs away from the camera; from the other views the turf banks carry the climb.
STEP_SLOPE = lambda x: -0.095 if x <= 0 else -0.095 + (RISE + 0.095) * x / 1.25     # ground_slope_a's surface, its edge line on +X
def st_level(rs, s, ramp=None):
    """The tread level at arc length s: rs is [(s, rise)], a riser's front at s; ramp (s0, s1, dz)
    adds a tread that climbs dz evenly between s0 and s1."""
    z = sum(dz for s_r, dz in rs if s >= s_r - 1e-6)
    if ramp: z += ramp[2] * min(1.0, max(0.0, (s - ramp[0]) / (ramp[1] - ramp[0])))
    return z
def st_near(st, x, y):
    """Nearest station: (index, distance from the centre line)."""
    best = min(range(len(st)), key=lambda k: (x - st[k][0][0]) ** 2 + (y - st[k][0][1]) ** 2)
    p = st[best][0]; return best, math.hypot(x - p[0], y - p[1])
def st_turf(st, lev, x, y, crowd=0.03):
    """Turf height at (x, y): on the path's line, the tread level of 0.13 earlier (so the turf under a
    riser's front stays at the lower tread and rises inside the stone); beside it a bank `crowd` over
    the tread; out from 0.70 to 1.25 it eases into the slope's surface."""
    k, d = st_near(st, x, y); s = st[k][5]
    zl = lev(max(0.0, s - 0.13)) if d < 0.62 else (lev(max(0.0, s - 0.09)) + lev(s + 0.09)) / 2   # past the stones' ends the bank rises with the riser, eased
    near = zl - 0.03 if d < 0.50 else zl - 0.03 + (crowd + 0.03) * min(1.0, (d - 0.50) / 0.25)
    if s < 0.13 or s > st[-1][5] - 0.13:            # the ends: level with the next piece's path, no bank
        near = zl - 0.03
    w = min(1.0, max(0.0, (d - 0.70) / 0.55)); w = w * w * (3 - 2 * w)
    return near * (1 - w) + STEP_SLOPE(x) * w
def st_field(fz, step=0.125, th=0.05):
    """A turf heightfield over the cell, z = fz(x, y): quads where the four corners lie in a plane,
    else two triangles; slabs th thick, and a skirt down the +X edge (under the rise's top) and the -X
    edge so the cell shows no hollow from any side."""
    n = int(round(2.5 / step)); xs = [-H + step * i for i in range(n + 1)]
    Z = {(i, j): fz(xs[i], xs[j]) for i in range(n + 1) for j in range(n + 1)}
    out = []
    for i in range(n):
        for j in range(n):
            a, b, c, d = [(xs[i_], xs[j_], Z[(i_, j_)]) for i_, j_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if abs(a[2] + c[2] - b[2] - d[2]) < 1e-4: out.append(('slab', 'grass.202', [a, b, c, d], th, 0))
            else: out += [('slab', 'grass.202', [a, b, c], th, 0), ('slab', 'grass.202', [a, c, d], th, 0)]
    for j in range(n):                               # skirts: thin walls under the +X and -X edges
        for i, x0, x1 in ((n, H - 0.03, H), (0, -H, -H + 0.03)):
            z = min(Z[(i, j)], Z[(i, j + 1)]) - 0.01
            if z > -0.10: out.append(('grass.202', (x0, xs[j], -0.12), (x1, xs[j + 1], z), None))
    return out
def st_stone(cx, cy, t, nm, depth, width, z0, z1, rnd):
    """One rough granite riser stone: a chamfered block depth along the path (t) by width across
    (nm), its front at (cx, cy); a darker body and a lit, rounded top."""
    def pts(d0, d1, w, c):
        loc = [(d0 + c, -w / 2), (d1 - c, -w / 2), (d1, -w / 2 + c), (d1, w / 2 - c), (d1 - c, w / 2), (d0 + c, w / 2), (d0, w / 2 - c), (d0, -w / 2 + c)]
        return [(cx + t[0] * u + nm[0] * v, cy + t[1] * u + nm[1] * v) for u, v in loc]
    c = min(depth, width) * 0.22
    return [('pxy', 'stone.209', pts(0.0, depth, width, c), z0, z1 - 0.035),
            ('pxy', 'stone.001', pts(0.02, depth - 0.03, width - 0.05, c * 0.9), z1 - 0.05, z1)]
def st_piece(curve, rs, seed, ramp=None, stones_n=5, heather=()):
    """The footpath along curve with risers rs [(s, rise)]: sand treads (each quad at its tread
    level, a thin plate over the turf), granite risers across the line, the turf field round it."""
    body, st, rnd = fpc_body(curve, seed)
    lev = lambda s: st_level(rs, s, ramp)
    out = []
    for i, q in enumerate(body):
        sa, sb = st[i][5], st[i + 1][5]; z = lev((sa + sb) / 2)
        if ramp and ramp[0] < (sa + sb) / 2 < ramp[1]:   # the climbing tread: a sloped sand plate per quad
            za, zb = lev(sa) + 0.004, lev(sb) + 0.004
            out.append(('slab', 'dirt.205', [(*q[2][0], za), (*q[2][1], zb), (*q[2][2], zb), (*q[2][3], za)], 0.03, 0))
        else:
            out.append(('pxy', 'dirt.205', q[2], z - 0.03, z + 0.004))
    for s_r, dz in rs:                               # the risers: two or three stones across, uneven
        k = min(range(len(st)), key=lambda k_: abs(st[k_][5] - s_r)); p, t, nm = st[k][0], st[k][1], st[k][2]
        zl, zu = lev(s_r - 0.01), lev(s_r + 0.01)
        cuts = [-0.62, -0.62 + rnd.uniform(0.36, 0.48)]; cuts.append(cuts[-1] + rnd.uniform(0.34, 0.46)); cuts.append(0.62)
        for a, b in zip(cuts, cuts[1:]):
            mid, w = (a + b) / 2, b - a - 0.025
            f = rnd.uniform(-0.05, -0.01); dep = rnd.uniform(0.22, 0.30)
            cx, cy = p[0] + nm[0] * mid + t[0] * f, p[1] + nm[1] * mid + t[1] * f
            out += st_stone(cx, cy, t, nm, dep, w, zl - 0.10, zu + rnd.uniform(0.008, 0.03), rnd)
    out += st_field(lambda x, y: st_turf(st, lev, x, y))
    # turf lapping the sand's edges, at each tread's level, and a few stones bedded in the treads
    s = 0.15 + rnd.uniform(0, 0.2); k_ = 0
    while s < st[-1][5] - 0.15:
        p, t, nm, r, l, _ = fpc_at(st, s); z = lev(s)
        if all(abs(s - s_r) > 0.10 and abs(s - s_r - 0.27) > 0.12 for s_r, _ in rs):
            for side, e in ((-1, r), (1, l)):
                if rnd.random() < 0.8:
                    w, d = rnd.uniform(0.18, 0.34), rnd.uniform(0.10, 0.16); b_ = d * rnd.uniform(0.15, 0.4)
                    out.append(('pxy', 'grass.202', hexa(e[0] - side * nm[0] * b_, e[1] - side * nm[1] * b_, w, d), z - 0.04, z + 0.008 + 0.001 * (k_ % 3))); k_ += 1
        s += 0.28 * rnd.uniform(0.7, 1.3)
    lst = []
    for _ in range(stones_n):
        s = rnd.uniform(0.2, st[-1][5] - 0.2)
        if any(-0.08 < s - s_r < 0.36 for s_r, _ in rs): continue
        p, t, nm, r, l, _ = fpc_at(st, s); f = rnd.uniform(-0.6, 0.6); w = rnd.uniform(0.07, 0.12)
        lst.append((p[0] + nm[0] * 0.48 * f, p[1] + nm[1] * 0.48 * f, w, w * 0.8, lev(s) + 0.010 + 0.004 * rnd.random()))
    out += [('pxy', 'stone.209', hexa(x, y, w, d), top - 0.05, top) for x, y, w, d, top in lst]
    # tufts and heather crowding the risers' ends, on the turf there
    for s_r, dz in rs:
        k = min(range(len(st)), key=lambda k_: abs(st[k_][5] - s_r)); p, t, nm = st[k][0], st[k][1], st[k][2]
        for side in (-1, 1):
            for j, (u, v, sz) in enumerate(((0.10, 0.70, 0.26), (-0.12, 0.74, 0.20), (0.30, 0.68, 0.18))):
                x, y = p[0] + t[0] * u + nm[0] * side * v, p[1] + t[1] * u + nm[1] * side * v
                zt = st_turf(st, lev, x, y); w = sz * rnd.uniform(0.85, 1.15)
                if j == 0 or (j == 1 and side * (s_r - 1) > 0) or (j == 2 and rnd.random() < 0.5):
                    out += st_heather(x, y, w, zt)
                else:
                    out += [('pxy', 'grass.201', hexa(x, y, w, w * 0.6), zt - 0.04, zt + 0.06), ('pxy', 'grass.201', hexa(x, y - 0.01, w * 0.6, w * 0.36), zt + 0.03, zt + 0.10)]
    for x, y, sz in heather:
        out += st_heather(x, y, sz, st_turf(st, lev, x, y))
    return out
def st_heather(x, y, w, z):
    """A low heather clump: a dark wiry mound with a flowering crown (vegetation's heather drawing)."""
    return [('pxy', 'grass.202', octo_(x, y, w * 0.5), z - 0.04, z + 0.05), ('pxy', 'purple.201', octo_(x + 0.01, y - 0.01, w * 0.40), z + 0.02, z + 0.10),
            ('pxy', 'purple.201', octo_(x - 0.01, y, w * 0.24), z + 0.07, z + 0.13)]
ST_STRAIGHT = lambda u: (-1.25 + 2.5 * u, 0.0)
ST_TURN = lambda u: (1.25 - 1.25 * math.sin(math.pi / 2 * (1 - u)) * 1.0, -1.25 + 1.25 * math.cos(math.pi / 2 * (1 - u)))   # from the -Y edge centre round to the +X edge centre
def path_steps():
    return [piece('path_steps_turf_a', st_piece(ST_STRAIGHT, [(0.85, 0.30), (1.75, 0.30)], 81, heather=[(-0.95, 1.00, 0.36), (0.85, -1.02, 0.32)])),
            piece('path_steps_turf_b', st_piece(ST_STRAIGHT, [(0.75, 0.30)], 83, ramp=(1.05, 2.40, 0.30), heather=[(-0.70, -1.00, 0.34), (1.00, 0.95, 0.30)])),
            piece('path_steps_turf_turn_a', st_piece(ST_TURN, [(0.70, 0.30), (1.35, 0.30)], 85, heather=[(-0.80, 0.90, 0.40), (-0.20, 1.00, 0.32)]))]

# ================================================================ worn granite stair path (request step_path_stone_a)
# The lantern stairs up the chapel hill: a broad path of worn
# granite steps laid straight into the hillside, not a boxy flight. 4.0 wide, treads 1.25 deep,
# risers 0.20, so a run piece (2.5) climbs 0.40 and lies on a terrain pad sloping 0.16. Risers
# stand at s 0.625 and 1.875 along the piece, so its ends are mid-tread and each tread is half cut
# into the slope, half proud of it (+-0.10). Each riser is a row of long rough granite stones
# (stone.217 bodies, a step darker, stone.216 tops); the treads behind are irregular flags in
# random bond on path earth, the middle ones sunk a little and rounder (worn), the ends ragged:
# the flag field stops on a wandering line, turf laps over it and banks down to the pad's level
# by the piece's side edges, with small rocks, tufts and heather along it. No retaining sides.
# Everything is laid in the path's own frame (s along, v across, +v left) and mapped through the
# centre line, so the 15 degree bends are the same code.
SP_W, SP_T, SP_R = 4.0, 1.25, 0.20
def sp_line(kind, L=2.5, ang=15.0):
    """The centre line's frame: (s, v) -> (x, y). Straight, or bending left/right by ang over L.
    The piece starts at x = -1.25 on y = 0, heading +X."""
    if kind == 'straight': return lambda s, v: (-1.25 + s, v), lambda s: 0.0
    sg = 1 if kind == 'left' else -1; R = L / math.radians(ang)
    def f(s, v):
        p = s / R
        return -1.25 + (R - sg * v) * math.sin(p), sg * R * (1 - math.cos(p)) + v * math.cos(p)
    return f, lambda s: sg * s / R
def sp_noise(rnd, n=4, amp=1.0):
    terms = [(rnd.uniform(0.6, 2.6), rnd.uniform(0, 6.3), rnd.uniform(0.4, 1.0)) for _ in range(n)]
    tot = sum(a for _, _, a in terms)
    return lambda s: amp * sum(a * math.sin(k * s + ph) for k, ph, a in terms) / tot
def sp_piece(kind='straight', L=2.5, seed=1, risers=(0.625, 1.875), lev0=0.0, ends='run', edge=None,
             fade=None, sill=None, rocks_n=9, big=()):
    """ends: 'run' (the stair continues both ways), 'flat' (a landing), 'bottom' (level 0 before the
    first riser), 'top' (level after the last riser). edge(s) -> half-width of the flag field;
    fade = s where the flags start (the bottom's earth apron before it); sill = s of a sill row
    across the head (the top piece); big: [(s, side, size)] rocks shouldering in at the edge."""
    rnd = random.Random(seed); F, head = sp_line(kind, L)
    def lev(s):
        z = lev0 + SP_R * sum(1 for r in risers if s >= r - 1e-6)
        if ends == 'run':
            if s < 0: z = lev(s + L) - SP_R * len(risers)
            elif s > L: z = lev(s - L) + SP_R * len(risers)
        return z
    def avg(s, w, n=12): return sum(lev(s - w + 2 * w * (i + 0.5) / n) for i in range(n)) / n
    pad = lambda s: avg(s, 0.625) if ends == 'run' else (avg(s, 0.625) if ends != 'flat' else lev0)
    wob = sp_noise(rnd, 5, 0.30)
    e = edge or (lambda s: 1.58 + wob(s))
    M = lambda pts: [F(s, v) for s, v in pts]
    out = []
    # risers: long rough stones across the line, ends buried in the bank
    rows = []
    for r in risers:
        z1 = lev(r + 0.01); z0 = lev(r - 0.01) - 0.14
        v = -e(r) - 0.12; dep_row = []
        while v < e(r) + 0.12:
            w = rnd.uniform(0.55, 1.05); v1 = min(v + w, e(r) + 0.12)
            if e(r) + 0.12 - v1 < 0.30: v1 = e(r) + 0.12
            f = rnd.uniform(-0.04, 0.03); d = rnd.uniform(0.26, 0.36); t = z1 + rnd.uniform(0.0, 0.025)
            c = 0.06; a, b = v + 0.018, v1 - 0.018
            body = [(r + f + c, a), (r + f + d - c, a), (r + f + d, a + c), (r + f + d, b - c), (r + f + d - c, b), (r + f + c, b), (r + f, b - c), (r + f, a + c)]
            top = [(r + f + c + 0.02, a + 0.03), (r + f + d - c, a + 0.03), (r + f + d - 0.02, a + c), (r + f + d - 0.02, b - c), (r + f + d - c, b - 0.03), (r + f + c + 0.02, b - 0.03), (r + f + 0.025, b - c), (r + f + 0.025, a + c)]
            out += [('pxy', 'stone.216', M(body), z0, t - 0.03), ('pxy', 'stone.216', M(top), t - 0.05, t)]
            dep_row.append(f + d); v = v1
        rows.append((r, max(dep_row)))
    # treads: spans of s between risers (after each riser's stones), flags in random bond on earth
    cuts = [0.0] + list(risers) + [L]
    spans = []
    for i in range(len(cuts) - 1):
        s0, s1 = cuts[i], cuts[i + 1]
        if i > 0: s0 = cuts[i] + dict(rows)[cuts[i]] - 0.02
        spans.append((s0, s1 - 0.02 if i < len(cuts) - 2 else s1))
    f0 = fade if fade is not None else 0.0
    for s0, s1 in spans:
        if s1 <= f0: continue
        s0 = max(s0, f0); z = lev((s0 + s1) / 2)
        n = max(1, int(round((s1 - s0) / 0.125)))
        for k in range(n):                     # the earth bed, in strips so it bends
            a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
            ea, eb = e(a) + 0.05, e(b) + 0.05
            out.append(('pxy', 'dirt.201', M([(a, -ea), (b, -eb), (b, eb), (a, ea)]), min(z - 0.16, pad((a + b) / 2) - 0.08), z - 0.018))
        s = s0 + 0.03
        while s < s1 - 0.12:
            d = min(rnd.uniform(0.36, 0.62), s1 - s - 0.02)
            if s1 - (s + d) < 0.22: d = s1 - s - 0.02
            v = -e(s + d / 2) - rnd.uniform(0.0, 0.25)
            vmax = e(s + d / 2) + 0.2
            while v < vmax:
                w = rnd.uniform(0.30, 0.85); a, b = v, v + w
                mid = (a + b) / 2; worn = abs(mid) < 0.95
                lim = e(s + d / 2)
                if abs(mid) > lim + 0.02 or (abs(mid) > lim - 0.25 and rnd.random() < 0.30):
                    if abs(mid) < lim + 0.25 and rnd.random() < 0.5:   # a loose broken flag at the ragged edge
                        cs, cv = s + d * rnd.uniform(0.3, 0.7), mid; r_ = rnd.uniform(0.10, 0.17)
                        out.append(('pxy', 'stone.216', M([(cs + r_ * math.cos(t_) * 0.9, cv + r_ * math.sin(t_)) for t_ in (0.3, 1.4, 2.5, 3.4, 4.5, 5.5)]), z - 0.08, z - 0.005 + rnd.uniform(0, 0.012)))
                    v = b; continue
                j = lambda: rnd.uniform(-0.045, 0.045)
                g_ = 0.014 if not worn else 0.020
                qs = []
                if d > 0.34 and rnd.random() < 0.45:   # split across: two shorter flags, so rows don't read as a grid
                    m_ = s + d * rnd.uniform(0.38, 0.62); qs = [(s, m_), (m_, s + d)]
                else: qs = [(s, s + d)]
                for sa_, sb_ in qs:
                  q = [(sa_ + g_ + j(), a + g_ + j()), (sb_ - g_ + j(), a + g_ + j()), (sb_ - g_ + j(), b - g_ + j()), (sa_ + g_ + j(), b - g_ + j())]
                  c = 0.05 if worn else 0.03
                  def cham(q, c):
                      o = []
                      for i_ in range(4):
                          p0, p1, p2 = q[i_ - 1], q[i_], q[(i_ + 1) % 4]
                          for pa in (p0, p2):
                              dx, dy = pa[0] - p1[0], pa[1] - p1[1]; l_ = math.hypot(dx, dy) or 1
                              o.append((p1[0] + dx / l_ * c, p1[1] + dy / l_ * c))
                      return o
                  body = cham(q, c)
                  cx_, cy_ = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
                  inner = [(cx_ + (p[0] - cx_) * 0.86, cy_ + (p[1] - cy_) * 0.86) for p in body]
                  top = z + (rnd.uniform(-0.016, -0.006) if worn else rnd.uniform(-0.004, 0.010))
                  out += [('pxy', 'stone.216', M(body), z - 0.09, top - 0.018), ('pxy', 'stone.216', M(inner), top - 0.03, top)]
                v = b
            s += d
    # the bottom's apron: path earth spreading out of the dirt path, a few flags sunk in it
    if fade:
        n = int(round(fade / 0.125)) + 1
        for k in range(n):
            a, b = fade * k / n - 0.0, fade * (k + 1) / n + 0.02
            wa, wb = 0.75 + (e(a) - 0.75) * (a / fade) ** 0.8, 0.75 + (e(min(b, fade)) - 0.75) * (min(b, fade) / fade) ** 0.8
            out.append(('pxy', 'dirt.201', M([(a, -wa), (b, -wb), (b, wb), (a, wa)]), -0.10, 0.004 + 0.001 * (k % 2)))
        for cs, cv, r_ in ((fade * 0.75, -0.45, 0.22), (fade * 0.55, 0.40, 0.18), (fade * 0.85, 0.75, 0.20), (fade * 0.25, 0.05, 0.14)):
            out.append(('pxy', 'stone.216', M([(cs + r_ * math.cos(t_) * 0.85, cv + r_ * math.sin(t_)) for t_ in (0.2, 1.2, 2.2, 3.3, 4.3, 5.3)]), -0.08, 0.012))
    # the head's sill: one row of long granite stones across where the gateway stands
    if sill is not None:
        z = lev(L); v = -e(sill) - 0.05
        while v < e(sill) + 0.05:
            w = min(rnd.uniform(0.55, 0.85), e(sill) + 0.05 - v); a, b = v + 0.02, v + w - 0.02
            out += [('pxy', 'stone.217', M([(sill + 0.02, a), (L, a), (L, b), (sill + 0.02, b)]), z - 0.12, z + 0.004),
                    ('pxy', 'stone.216', M([(sill + 0.05, a + 0.03), (L - 0.02, a + 0.03), (L - 0.02, b - 0.03), (sill + 0.05, b - 0.03)]), z - 0.02, z + 0.016)]
            v += w
    # the banks: a turf heightfield from just inside the flags' ragged edge out to the side edges,
    # lapping over the flags at tread level and easing down (or up) to the pad by |v| = 2.0
    inner = (lambda s: e(s) - 0.12) if not fade else (lambda s: (0.75 + (e(min(s, fade)) - 0.75) * (min(s, fade) / fade) ** 0.8 - 0.06) if s < fade else e(s) - 0.12)
    def bank(s, t, side):
        vi = inner(s); v = vi + (SP_W / 2 - vi) * t
        near = (lev(s - 0.10) + lev(s + 0.10)) / 2 + 0.018
        if fade and s < fade: near = 0.012
        w = t * t * (3 - 2 * t)
        return v * side, near * (1 - w) + pad(s) * w + 0.03 * math.sin(7 * s + 3 * t + side) * t * (1 - t)
    ns = int(round(L / 0.125)); nt = 5
    for side in (-1, 1):
        P_ = {(i, k): (L * i / ns, *bank(L * i / ns, k / nt, side)) for i in range(ns + 1) for k in range(nt + 1)}
        for i in range(ns):
            for k in range(nt):
                quad = [P_[(i, k)], P_[(i + 1, k)], P_[(i + 1, k + 1)], P_[(i, k + 1)]]
                pts = [(*F(s, v), z) for s, v, z in quad]
                out += [('slab', 'grass.202', [pts[0], pts[1], pts[2]], 0.05, 0), ('slab', 'grass.202', [pts[0], pts[2], pts[3]], 0.05, 0)]
            s, v, z = P_[(i, nt)]; s2, _, z2 = P_[(i + 1, nt)]
            out.append(('pxy', 'grass.202', M([(s, v), (s2, v), (s2, v - side * 0.03), (s, v - side * 0.03)]), min(z, z2) - 0.25, min(z, z2) - 0.02))
    # the ragged edge's dressing: turf lobes on the flags, small rocks, tufts, heather
    def at(s, v):
        z = lev(s) + 0.02 if abs(v) < inner(s) else bank(s, (abs(v) - inner(s)) / (SP_W / 2 - inner(s)), 1 if v > 0 else -1)[1]
        return F(s, v), z
    s = rnd.uniform(0.05, 0.2)
    while s < L - 0.1:
        for side in (-1, 1):
            if rnd.random() < 0.75:
                (x, y), z = at(s, side * (inner(s) - rnd.uniform(0.0, 0.10)))
                w, d = rnd.uniform(0.20, 0.38), rnd.uniform(0.14, 0.24)
                out.append(('pxy', 'grass.202', [F(s + dx, side * (inner(s) + dy)) for dx, dy in ((-w / 2, 0.05), (-w / 4, -d), (w / 4, -d), (w / 2, 0.05), (0, 0.10))], z - 0.06, z + 0.006))
        s += rnd.uniform(0.22, 0.40)
    def rock(s, v, r_, h):
        (x, y), z = at(s, v)
        pts = [(x + r_ * (0.75 + 0.25 * rnd.random()) * math.cos(2 * math.pi * i / 7 + 0.3), y + r_ * 0.8 * (0.75 + 0.25 * rnd.random()) * math.sin(2 * math.pi * i / 7 + 0.3)) for i in range(7)]
        inn = [(x + (px - x) * 0.7, y + (py - y) * 0.7 + 0.01) for px, py in pts]
        return [('pxy', 'stone.217', pts, z - 0.12, z + h * 0.65), ('pxy', 'stone.216', inn, z + h * 0.5, z + h)]
    for _ in range(rocks_n):
        s = rnd.uniform(0.15, L - 0.15); side = rnd.choice((-1, 1))
        if fade and s < fade: continue
        v = side * (inner(s) + rnd.uniform(0.05, 0.40)); r_ = rnd.uniform(0.10, 0.22)
        out += rock(s, v, r_, r_ * rnd.uniform(0.7, 1.1))
    for s, side, sz in big:
        out += rock(s, side * (inner(s) + sz * 0.55), sz, sz * 0.85)
    for _ in range(int(L * 6)):
        s = rnd.uniform(0.1, L - 0.1); side = rnd.choice((-1, 1)); v = side * (inner(s) + rnd.uniform(0.0, 0.45))
        (x, y), z = at(s, v); w = rnd.uniform(0.18, 0.32)
        if rnd.random() < 0.35:
            out += st_heather(x, y, w * 1.2, z)
        else:
            out += [('pxy', 'grass.201', hexa(x, y, w, w * 0.6), z - 0.04, z + 0.07), ('pxy', 'grass.201', hexa(x, y - 0.01, w * 0.6, w * 0.36), z + 0.04, z + 0.12)]
    return out
def sp_lamps(kind, L, lev, sides=((0.625 + 1.25 / 2, 1),), v=2.0):
    """Lamp decor points at the stair's edge, on the turf at the pad's level."""
    F, head = sp_line(kind, L)
    out = []
    for i, (s, side) in enumerate(sides):
        x, y = F(s, side * v); out.append({'name': 'lamp', 'at': g(x, y, lev(s)), 'facing': [0, 1, 0]})
    return out
SP_LEV = lambda s: SP_R * math.floor((s + 0.625) / 1.25)
def step_path_stone():
    gate = lambda s: 1.62 + 0.12 * math.sin(3.1 * s) if s < 1.2 else 0.85 + (1.62 + 0.12 * math.sin(3.72) - 0.85) * max(0.0, (2.2 - s) / 1.0) ** 1.3
    return [piece('step_path_stone_a', sp_piece(seed=201, big=[(1.30, -1, 0.34)])),
            piece('step_path_stone_b', sp_piece(seed=203, big=[(0.40, 1, 0.30), (2.10, -1, 0.26)])),
            piece('step_path_stone_c', sp_piece(seed=207, rocks_n=12, big=[(1.05, 1, 0.38)])),
            piece('step_path_stone_landing_a', sp_piece(L=4.0, seed=211, risers=(), ends='flat', rocks_n=12, big=[(0.6, -1, 0.30), (3.3, 1, 0.32)])),
            piece('step_path_stone_bend_l_a', sp_piece('left', seed=213, big=[(1.2, 1, 0.30)])),
            piece('step_path_stone_bend_r_a', sp_piece('right', seed=217, big=[(1.3, -1, 0.30)])),
            piece('step_path_stone_bottom_a', sp_piece(seed=219, ends='bottom', fade=0.55)),
            piece('step_path_stone_top_a', sp_piece(seed=223, risers=(0.625,), ends='top', edge=gate, sill=2.2, big=[(2.0, -1, 0.34), (2.0, 1, 0.30)]))]
# ================================================================ granite outcrops (request rock_outcrop_mass_a)
# A rocky granite hillside: rounded granite
# boulders piled into masses that build a hill's flank or a low cliff. A mass is packed in courses:
# each course a jittered hex grid of rounded boulders (convex hulls of jittered ellipsoids, never a
# flat top), shifted from the one below so every boulder rests in a hollow, placed only where the
# mass's profile (a dome, a ledge, a slope in steps) reaches it. A dark core under each course fills the
# gaps so they read as crevices, not holes, and the bottom course runs on below ground (to OC_LOW), so a
# mass can be sunk into terrain and overlap others. Two granites at the kit's 32 texels a unit, dry
# (stone.216) and the step-darker wet (stone.217), mixed so neighbours part by tone. Heather and grass
# grow in the crevices, found from the boulders' own surfaces (where the rock dips between two, or at
# the foot of a step), turf laps round the foot, and lichen lies in a few small patches on the sides of
# the big ones: never a cap.
def oc_spiral(n):
    return [(math.cos(k * 2.39996) * math.sqrt(1 - z * z), math.sin(k * 2.39996) * math.sqrt(1 - z * z), z)
            for k in range(n) for z in [1 - 2 * (k + 0.5) / n]]
OC_LOW = -0.6                                     # the bottom course's plugs reach this: sink a mass up to 0.5
def oc_rock(b, seed):
    """b = (x, y, zc, rx, ry, rz, rot, wet, foot): an ellipsoid round (x, y, zc), radii jittered 0.88-1.06;
    foot (the bottom course): below 60% of the way down, a plug at that width runs on to OC_LOW."""
    x, y, zc, rx, ry, rz, rot, wet, foot = b
    r = random.Random(7000 + seed); ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); pts = []
    for dx, dy, dz in oc_spiral(36 if max(rx, ry) < 0.6 else 56):
        k = 0.88 + 0.18 * r.random()
        px, py, pz = dx * rx * k, dy * ry * k, dz * rz * k
        if foot and dz < -0.6:
            c = math.sqrt(1 - dz * dz) or 1e-3; w = 0.8 / c
            px, py, pz = px * w, py * w, -0.6 * rz * k + (dz + 0.6) / 0.4 * (zc - 0.6 * rz - OC_LOW)
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca, max(OC_LOW, zc + pz)))
    return pts
def oc_height(bs, x, y):
    """The mass's top at (x, y): the highest boulder crown over it, or 0 (the ground) off the rock."""
    best = 0.0
    for bx, by, zc, rx, ry, rz, rot in (b_[:7] for b_ in bs):
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u, v = (x - bx) * ca + (y - by) * sa, -(x - bx) * sa + (y - by) * ca
        q = 1 - (u / rx) ** 2 - (v / ry) ** 2
        if q > 0: best = max(best, zc + rz * 0.95 * math.sqrt(q))
    return best
def oc_pack(fx, fy, prof, seed, step=1.3, dz=0.95, r0=0.72, r1=1.0, z0=0.22):
    """Boulders in courses: course k centred dz * k + z0 up, on a hex grid over the ellipse fx x fy
    (half-widths) shifted course to course so each boulder rests in the hollow of those below; a boulder
    goes where the profile prof(x, y) reaches 35% up its crown. Returns the boulders and a dark core per
    course (the hull of its centres drawn 30% in, from below ground to its middle) that fills the gaps between them."""
    j = random.Random(9000 + seed); bs, cores = [], []
    k = 0
    while True:
        zc = z0 + dz * k; ox, oy = (step / 2) * (k % 2), (step * 0.29) * (k % 3); course = []
        row = 0; y = -fy - oy
        while y <= fy + 1e-6:
            x = -fx - ox + (step / 2 if row % 2 else 0.0)
            while x <= fx + 1e-6:
                px, py = x + (j.random() - 0.5) * step * 0.4, y + (j.random() - 0.5) * step * 0.4
                rz = dz * (0.6 + 0.15 * j.random()); zc_ = zc + (j.random() - 0.5) * 0.15
                if (px / fx) ** 2 + (py / fy) ** 2 < 1.0 and prof(px, py) >= zc_ + 0.35 * rz:
                    r = (r0 + (r1 - r0) * j.random() ** 1.6) * (0.8 if k else 1.0)
                    course.append((px, py, zc_, r * (0.95 + 0.15 * j.random()), r * (0.8 + 0.15 * j.random()), rz, j.random() * 180, j.random() < 0.45, k == 0))
                x += step
            y += step * 0.866; row += 1
        if not course: break
        bs += course
        if len(course) >= 3:
            mx, my = sum(b[0] for b in course) / len(course), sum(b[1] for b in course) / len(course)
            cores.append([(mx + (b[0] - mx) * 0.7, my + (b[1] - my) * 0.7, z) for b in course for z in (OC_LOW, b[2])])   # drawn in, so it stays behind the boulders
        k += 1
    return bs, cores
def oc_lobes(x, y, z, r, h, mat, seed, n=3):
    """A low cluster of n small rounded lobes round (x, y), their feet 0.10 into what they sit on: a plant's mat."""
    j = random.Random(7500 + seed); out = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.4 * j.random()) / n; d = r * (0.25 + 0.35 * j.random()) if n > 1 else 0.0
        cx, cy, rr = x + math.cos(a) * d, y + math.sin(a) * d, r * (0.45 + 0.2 * j.random())
        hh = h * (0.7 + 0.4 * j.random()); pts = []
        for k in range(7):
            b_ = 2 * math.pi * (k + 0.3 * j.random()) / 7
            for zz, kk in ((-0.10, 1.0), (hh * 0.6, 0.8), (hh, 0.35)):
                pts.append((cx + math.cos(b_) * rr * kk, cy + math.sin(b_) * rr * kk, z + zz))
        out.append(hull(mat, pts))
    return out
def oc_plant(kind, x, y, z, r, seed):
    """h heather: a turf base under three or four lobes of the quiet heather mat; g grass: turf lobes and a tuft."""
    if kind == 'h':
        return (oc_lobes(x, y, z - 0.04, r, 0.06, 'grass.202', seed, 3) + oc_lobes(x, y, z, r * 0.85, r * 0.5, 'heath.201', seed + 1, 4)
                + (oc_lobes(x + 0.03, y - 0.03, z + 0.02, r * 0.45, r * 0.55, 'purple.201', seed + 2, 2) if seed % 3 == 0 else []))   # every third in flower
    return oc_lobes(x, y, z - 0.03, r, 0.08, 'grass.202', seed, 3) + oc_lobes(x, y, z, r * 0.6, r * 0.7, 'grass.201', seed + 1, 2)
def oc_lichen(pts, b, seed):
    """A small lichen patch on a boulder's side, 30-60% of the way up its crown: the hull points nearest a
    direction, drawn in toward their middle and lifted 0.015 off the stone."""
    x, y, zc, rx, ry, rz = b[:6]; j = random.Random(7900 + seed)
    a = j.random() * 2 * math.pi; el = 0.3 + 0.3 * j.random(); c_ = math.sqrt(1 - el * el)
    t = (x + math.cos(a) * c_ * rx, y + math.sin(a) * c_ * ry, zc + el * rz)
    near = sorted(pts, key=lambda p: (p[0] - t[0]) ** 2 + (p[1] - t[1]) ** 2 + (p[2] - t[2]) ** 2)[:5]
    m = [sum(p[k] for p in near) / 5 for k in range(3)]; q = []
    for p in near:
        p2 = [m[k] + (p[k] - m[k]) * 0.5 for k in range(3)]
        d = [p2[0] - x, p2[1] - y, p2[2] - zc]; L = math.sqrt(sum(v * v for v in d)) or 1.0
        q += [tuple(p2[k] + d[k] / L * 0.015 for k in range(3)), tuple(p2[k] - d[k] / L * 0.05 for k in range(3))]
    return [hull('sage.201', q)]
def oc_spots(bs, seed, n, step=0.2, near=0.4):
    """Up to n places for plants: crevices (the rock dips 0.10 below its neighbours 0.4 away on both
    sides) and the feet of steps (0.35 higher on one side), at least 0.6 apart, picked at random."""
    ext = [(b[0] - b[3], b[0] + b[3], b[1] - b[3], b[1] + b[3]) for b in bs]
    cand = []; x = min(e[0] for e in ext)
    while x < max(e[1] for e in ext):
        y = min(e[2] for e in ext)
        while y < max(e[3] for e in ext):
            z = oc_height(bs, x, y)
            if z > 0.25:
                nb = [oc_height(bs, x + dx, y + dy) for dx, dy in ((near, 0), (-near, 0), (0, near), (0, -near))]
                dip = max((nb[0] + nb[1]) / 2, (nb[2] + nb[3]) / 2) - z
                if min(nb) > 0.15 and (dip > 0.10 or (max(nb) - z > 0.35 and z - min(nb) < 0.25)): cand.append((x, y, z))
            y += step
        x += step
    r = random.Random(8100 + seed); r.shuffle(cand); out = []
    for c in cand:
        if len(out) >= n: break
        if all((c[0] - o[0]) ** 2 + (c[1] - o[1]) ** 2 > 0.36 for o in out): out.append(c)
    return out
def oc_foot(bs, seed, every=0.45):
    """Turf, grass and the odd heather round the foot of the mass, where a boulder meets the ground and no other covers it."""
    r = random.Random(8300 + seed); out = []
    for i, (x, y, zc, rx, ry, rz, rot, _, foot) in enumerate(bs):
        if not foot: continue
        if zc >= 0.6 * rz: gx, gy = rx * 0.82, ry * 0.82              # the plug's ring at ground
        else:
            q = 1 - (zc / rz) ** 2
            if q <= 0.05: continue
            gx, gy = rx * math.sqrt(q), ry * math.sqrt(q)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        n = max(4, int(2 * math.pi * max(gx, gy) / every))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * r.random()) / n; f = 0.97 + 0.08 * r.random()
            u, v = math.cos(a) * gx * f, math.sin(a) * gy * f
            px, py = x + u * ca - v * sa, y + u * sa + v * ca
            ox, oy = (px - x), (py - y); L = math.hypot(ox, oy) or 1.0
            if oc_height(bs, px + ox / L * 0.25, py + oy / L * 0.25) > 0.12: continue
            u_ = r.random(); s = 0.20 + 0.12 * r.random(); sd = 8400 + seed * 97 + i * 13 + k
            if u_ < 0.15: out += oc_plant('h', px, py, 0.0, s * 1.2, sd)
            elif u_ < 0.35: out += oc_plant('g', px, py, 0.0, s, sd)
            else: out += oc_lobes(px, py, 0.0, s * 1.3, 0.05, 'grass.202', sd, 3)
    return out
def outcrop(bs, seed, plants, mix='hhg', cores=()):
    p = [hull('stone.217', c) for c in cores]
    for i, b in enumerate(bs):
        pts = oc_rock(b, seed * 40 + i)
        p.append(hull('stone.217' if b[7] else 'stone.216', pts))
        if b[3] >= 0.85 and i % 3 == 0: p += oc_lichen(pts, b, seed * 40 + i)
    r = random.Random(8200 + seed)
    for k, (x, y, z) in enumerate(oc_spots(bs, seed, plants)):
        p += oc_plant(mix[r.randrange(len(mix))], x, y, z, 0.36 + 0.22 * r.random(), 8500 + seed * 60 + k * 2)
    return p + oc_foot(bs, seed)
def oc_make(name, parts):
    ob = piece(name, [q for q in parts if q[0] != 'hull'])
    add_hulls(ob, [q for q in parts if q[0] == 'hull'])
    return ob
def oc_dome(fx, fy, top, k=0.6, cx=0.0):
    return lambda x, y: top * max(0.0, 1 - ((x - cx) / fx) ** 2 - (y / fy) ** 2) ** k
def oc_ledge(fx, fy, top):
    return lambda x, y: top * max(0.0, 1 - abs(x / fx) ** 5) ** 0.5 * max(0.0, 1 - (y / fy) ** 2) ** 0.3
def oc_steps(fx, top, tiers=3):
    """The slope: crowns climbing toward -Y (away from the yaw-0 camera) in `tiers` steps, low at the +Y foot."""
    return lambda x, y: (0.45 + (top - 0.45) * min(tiers - 1, int((1.9 - y) / 1.3)) / (tiers - 1)) * max(0.0, 1 - abs(x / fx) ** 4) ** 0.4
def outcrops():
    a, ac = oc_pack(4.0, 2.4, oc_dome(4.2, 2.7, 3.7, cx=-0.4), 1, step=1.45, r0=0.6, r1=1.45)
    b, bc = oc_pack(1.9, 1.35, oc_dome(2.2, 1.6, 2.4), 2, step=1.2, dz=0.85, r0=0.55, r1=1.15)
    c, cc = oc_pack(2.9, 0.8, oc_ledge(3.1, 1.0, 1.45), 3, step=1.15, dz=0.75, r0=0.55, r1=1.1)
    d = [(0.0, 0.0, 0.45, 1.25, 1.05, 1.05, 20, False, True), (1.05, 0.85, 0.05, 0.34, 0.3, 0.26, 0, True, True), (-1.1, -0.6, 0.05, 0.3, 0.25, 0.2, 40, True, True)]
    e, ec = oc_pack(3.3, 2.6, oc_steps(3.6, 3.4), 5, step=1.35, r0=0.6, r1=1.35)
    return [oc_make('rock_outcrop_mass_a', outcrop(a, 1, 40, cores=ac)), oc_make('rock_outcrop_mass_b', outcrop(b, 2, 16, cores=bc)),
            oc_make('rock_outcrop_ledge_a', outcrop(c, 3, 14, cores=cc)), oc_make('rock_outcrop_boulder_a', outcrop(d, 4, 3)),
            oc_make('rock_outcrop_slope_a', outcrop(e, 5, 36, cores=ec))]

# ================================================================ wear decals
# Lie a few mm over any tile: big soft masses built from overlapping lobes (each lobe's top a mm
# apart, so overlaps never z-fight), for gen/wear.ts to scatter.
def lobes(mat, lst, z0=-0.02, top=0.003):
    return [('pxy', mat, hexa(x, y, w, d), z0, top + 0.001 * (k % 4)) for k, (x, y, w, d) in enumerate(lst)]
def straw(lst):
    out = []
    for x, y, a, L in lst:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); hw = 0.018
        pts = [(x - c * L / 2 - s_ * hw, y - s_ * L / 2 + c * hw), (x + c * L / 2 - s_ * hw, y + s_ * L / 2 + c * hw), (x + c * L / 2 + s_ * hw, y + s_ * L / 2 - c * hw), (x - c * L / 2 + s_ * hw, y - s_ * L / 2 - c * hw)]
        out.append(('pxy', 'gold', pts, -0.01, 0.010))
    return out
def worn_setts():
    own, _meta = DRAW['cobble_layout']()
    n = len(own); u = 2.5 / n
    cy = {}                                            # each sett's centre row (texel), and its rows
    for y in range(n):
        for x in range(n):
            cy.setdefault(own[y][x], []).append(y if y >= 0 else y)
    def centre_dy(o):                                  # distance of a sett's centre from the tile's middle row, in units
        ys = sorted(cy[o]); ys = [y if ys[-1] - ys[0] < n / 2 or y >= n / 2 else y + n for y in ys]
        return abs((sum(ys) / len(ys) + 0.5) * u - 1.25)
    pick = set()
    for o in cy:
        d, h = centre_dy(o), (o * 2654435761) % 100
        if (d < 0.16 and h < 60) or (d < 0.30 and h < 18): pick.add(o)
    parts = []
    for o in pick:                                     # one rectangle per run of columns with the same span
        cols = {}
        for y in range(n):
            for x in range(n):
                if own[y][x] == o: cols.setdefault(x, []).append(y)
        runs = []
        for x in sorted(cols):
            ys = sorted(cols[x]); lo, hi = ys[0], ys[-1]
            if hi - lo >= n / 2: continue              # wraps top to bottom: far from the middle anyway
            if runs and runs[-1][1] == x - 1 and runs[-1][2:] == [lo, hi]: runs[-1][1] = x
            else: runs.append([x, x, lo, hi])
        for x0, x1, lo, hi in runs:
            X0, X1 = x0 * u - 1.25, (x1 + 1) * u - 1.25
            Y0, Y1 = 1.25 - (hi + 1) * u, 1.25 - lo * u      # texel rows run down the drawing, +Y up
            parts.append(('pxy', 'stone.208', [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], -0.02, 0.004))
    return parts

def wear():
    P = []
    P.append(piece('ground_wear_dirt_a', lobes('dirt.202', [(0.0, 0.0, 1.10, 0.70), (-0.45, 0.18, 0.70, 0.50), (0.42, -0.15, 0.80, 0.52), (0.15, 0.30, 0.60, 0.40), (-0.20, -0.30, 0.55, 0.36)])))
    P.append(piece('ground_wear_dirt_b', lobes('dirt.202', [(0.0, 0.0, 0.90, 0.60), (0.50, 0.10, 0.60, 0.46), (-0.40, -0.05, 0.62, 0.44), (0.05, -0.32, 0.50, 0.32)])))
    # setts worn smooth: one 2.5 length of a wheel rut or a door path along X. Not a strip (a strip reads
    # as a painted line head-on): whole setts of the cobble drawing, picked along the axis, most near it,
    # fewer out to 0.30, gaps between. Both ends cut the same setts, so lengths join into one track; laid
    # on a cell centre with no turn, the worn setts lie exactly over the tile's.
    P.append(piece('ground_wear_smooth_a', worn_setts()))
    P.append(piece('ground_joint_grass_a', tufts([(x, y, w, 0.14, 0.055) for x, y, w in ((-1.15, 0.02, 0.26), (-0.85, -0.04, 0.18), (-0.55, 0.03, 0.30), (-0.20, -0.02, 0.16), (0.10, 0.04, 0.28),
                                                                                     (0.40, -0.03, 0.20), (0.70, 0.02, 0.30), (1.00, -0.04, 0.18), (1.18, 0.03, 0.14))])))
    P.append(piece('ground_joint_grass_b', tufts([(x, y, w, 0.14, 0.05) for x, y, w in ((-1.0, 0.0, 0.28), (-0.55, 0.04, 0.18), (-0.15, -0.03, 0.26), (0.40, 0.03, 0.30), (0.85, -0.03, 0.20), (1.15, 0.02, 0.14))])))
    P.append(piece('ground_mud_a', lobes('dirt.204', [(0.0, 0.0, 1.20, 0.80), (-0.50, 0.20, 0.70, 0.50), (0.45, -0.20, 0.80, 0.50)])
                   + [('pxy', 'steel', hexa(0.15, 0.05, 0.40, 0.22), -0.01, 0.009), ('pxy', 'steel', hexa(-0.40, 0.22, 0.24, 0.14), -0.01, 0.009)]))
    P.append(piece('ground_straw_a', straw([(-0.40, 0.10, 20, 0.30), (-0.25, -0.12, 75, 0.26), (0.05, 0.05, 140, 0.32), (0.30, -0.08, 35, 0.28), (0.45, 0.18, 100, 0.24),
                                            (-0.05, 0.25, 160, 0.22), (0.20, -0.30, 60, 0.26), (-0.55, -0.20, 120, 0.22), (0.60, -0.25, 10, 0.20)])))
    for v, mud, water in (('b', [(-0.75, 0.0), (-0.45, -0.32), (0.20, -0.36), (0.80, -0.12), (0.62, 0.26), (-0.10, 0.34)], [(-0.62, 0.0), (-0.38, -0.24), (0.18, -0.26), (0.66, -0.08), (0.50, 0.18), (-0.08, 0.24)]),
                          ('c', [(-0.40, -0.30), (0.25, -0.38), (0.48, 0.00), (0.22, 0.36), (-0.32, 0.30), (-0.52, 0.02)], [(-0.30, -0.20), (0.18, -0.27), (0.36, 0.0), (0.16, 0.25), (-0.24, 0.20), (-0.40, 0.02)])):
        P.append(piece(f'path_puddle_{v}', [('pxy', 'dirt.204', mud, -0.02, 0.004), ('pxy', 'steel', water, -0.01, 0.007)]))
    return P

# ================================================================ square paving
# Banded sett tiles for the body of a square, and centre pieces: a flagged disc (for a fountain,
# a well, a cross) in a dressed ring, radial setts out to a dressed border at the piece's edge.
def disc(r, n=16):
    return [(r * math.cos(2 * math.pi * (k + 0.5) / n), r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
def ring(r0, r1, z0, z1, n=16):
    out = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        pts = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)), (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]
        out.append(('pxy', 'stone.001', pts, z0, z1))
    return out
def centre_piece(size, mat, r):
    h = size / 2
    p = [(mat, (-h, -h, -TH), (h, h, 0.0), None),
         ('pxy', 'stone.204', disc(r - 0.01), -0.03, 0.008)] + ring(r - 0.02, r + 0.20, -0.03, 0.014)
    for (a, b) in (((-h, -h), (h, -h + 0.14)), ((-h, h - 0.14), (h, h)), ((-h, -h + 0.14), (-h + 0.14, h - 0.14)), ((h - 0.14, -h + 0.14), (h, h - 0.14))):
        p.append(('stone.001', (a[0], a[1], -0.03), (b[0], b[1], 0.006), None))   # dressed border
    return p
def squares():
    P = []
    P.append(piece('ground_square_setts_a', tile('stone.205')))
    P.append(piece('ground_square_setts_b', tile('stone.205') + [('stone.001', (-0.32, -0.32, -0.03), (0.32, 0.32, 0.006), None),
                                                                  ('steel', (-0.24, -0.24, -0.02), (0.24, 0.24, 0.008), None)]
                   + [('ink', (-0.20 + 0.10 * k, -0.22, -0.01), (-0.16 + 0.10 * k, 0.22, 0.009), None) for k in range(5)]))   # a drain grate
    # A border band of flagstones along a square's edge (2.5 along X, 0.6 wide, on the inner side of
    # the edge line, +Z), and its corner; 9 mm proud, over the centre pieces' own thin border.
    def border(L):
        h = L / 2; p = []; x = -h
        for k, l in enumerate([0.70, 0.55, 0.65, 0.60] if L > 2 else [0.65, 0.60]):
            p.append(('stone.204', (x + 0.01, -0.62, -0.03), (x + l - 0.01, -0.02, 0.009), None)); x += l
        return p
    P.append(piece('ground_square_border_a', border(2.5)))
    P.append(piece('ground_square_border_corner_a', [('stone.204', (-0.62, -0.62, -0.03), (-0.02, -0.02, 0.010), None)]))
    # Street gutter: a shallow channel of dressed stones down the street's centre line, a wet dark line
    # in the middle; and a drain grate on it.
    P.append(piece('ground_gutter_a', [('stone.001', (-H, -0.24, -0.03), (H, 0.24, 0.005), 'x'), ('stone.209', (-H, -0.06, -0.02), (H, 0.06, 0.007), 'x')]))
    P.append(piece('ground_drain_a', [('stone.001', (-0.36, -0.36, -0.03), (0.36, 0.36, 0.008), None), ('steel', (-0.26, -0.26, -0.02), (0.26, 0.26, 0.010), None)]
                   + [('ink', (-0.22 + 0.11 * k, -0.24, -0.01), (-0.18 + 0.11 * k, 0.24, 0.011), None) for k, _ in enumerate(range(5))]))
    # Quiet paving for the body of a big square (request ground_square_paving_a): flags in random bond
    # (a), herringbone brick (b), and a strip of dressed stones, 0.40 wide, laid over either to cut a
    # square into sections (strip_a), with its crossing (strip_cross_a). Stones 9 mm proud, as the border.
    P.append(piece('ground_square_paving_a', tile('stone.210')))
    P.append(piece('ground_square_paving_b', tile('dirt.230')))
    def strip(lens, x0=-H, w=0.20):
        p = []; x = x0
        for l in lens:
            p.append(('stone.211', (x + 0.02, -w, -0.03), (x + l - 0.02, w, 0.009), 'x')); x += l
        return p
    P.append(piece('ground_square_paving_strip_a', strip([0.75, 0.60, 0.70, 0.45])))
    P.append(piece('ground_square_paving_strip_cross_a', [('stone.211', (-0.22, -0.22, -0.03), (0.22, 0.22, 0.010), None)]
                   + strip([0.50, 0.53]) + strip([0.53, 0.50], x0=0.24)
                   + [('stone.211', (-0.20, y0 + 0.02, -0.03), (0.20, y1 - 0.02, 0.009), 'y') for y0, y1 in ((-H, -0.70), (-0.70, -0.24), (0.24, 0.75), (0.75, H))]))
    P.append(piece('ground_square_centre_a', centre_piece(5.0, 'stone.206', 2.0)))
    P.append(piece('ground_square_centre_large_a', centre_piece(10.0, 'stone.207', 3.0)))
    return P

# ================================================================ natural terrain (the outskirts)
# Grass rises 0.60 high: a turf top tile and slopes that run down from the edge line to the lawn
# (just under the shader at -0.08) over half a cell; low earth cliffs 1.20 high with rock in the
# face and a turf lip; rock outcrops; a holloway (a lane sunk between banks); a ford.
RISE, CLIFF = 0.60, 1.20
def slope(extra=(), L=2.5):
    h = L / 2
    return [('ext', 'grass.202', [(-0.05, -0.12), (1.25, -0.12), (1.25, -0.095), (0.0, RISE), (-0.05, RISE)], -h, h, 4)] + list(extra)
def rocks(lst, mat='stone.209'):
    """Rock lumps: (x, y, w, d, z0, z1), chamfered blocks with a lit, dressed-looking top."""
    out = []
    for x, y, w, d, z0, z1 in lst:
        out += [('pxy', mat, chamfer(x - w / 2, y - d / 2, x + w / 2, y + d / 2, min(w, d) * 0.25), z0, z1 - 0.04),
                ('pxy', 'stone.001', chamfer(x - w * 0.4, y - d * 0.4, x + w * 0.4, y + d * 0.4, min(w, d) * 0.2), z1 - 0.06, z1)]
    return out
def chamfer(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
def cliff(extra=(), L=2.5):
    h = L / 2
    return [('ext', 'dirt.204', [(-0.50, -0.12), (0.40, -0.12), (0.12, 0.60), (0.02, CLIFF), (-0.50, CLIFF)], -h, h, 4),
            ('ext', 'grass.202', [(-0.50, CLIFF - 0.06), (0.08, CLIFF - 0.06), (0.06, CLIFF + 0.04), (-0.50, CLIFF + 0.04)], -h, h, 4)] + list(extra)
def terrain():
    P = []
    P.append(piece('ground_rise_top_a', [('grass.202', (-H, -H, -0.10), (H, H, RISE), None)]))
    P.append(piece('ground_rise_top_h12_a', [('grass.202', (-H, -H, -0.10), (H, H, CLIFF), None)]))
    P.append(piece('ground_slope_a', slope()))
    P.append(piece('ground_slope_b', slope(tufts([(-0.80, 0.55, 0.30, 0.18, 0.30), (0.30, 0.90, 0.26, 0.16, 0.10), (0.95, 0.35, 0.24, 0.14, 0.40)]) + rocks([(-0.20, 0.80, 0.34, 0.26, -0.10, 0.20)]))))
    P.append(piece('ground_slope_short_a', slope(L=1.25)))
    # outer corner: a stepped cone round the corner point, out over the lower quadrant
    P.append(piece('ground_slope_corner_out_a', [('pxy', 'grass.202', octo_(0, 0, r), -0.12, top) for r, top in ((1.22, -0.02), (0.95, 0.16), (0.66, 0.34), (0.36, 0.50), (0.12, RISE))]))
    # inner corner: the two slopes already meet; a tuft and a stone dress the valley
    P.append(piece('ground_slope_corner_in_a', tufts([(0.40, 0.40, 0.30, 0.18, 0.25)]) + rocks([(0.75, 0.70, 0.26, 0.22, -0.10, 0.10)])))
    P.append(piece('edge_cliff_a', cliff(rocks([(-0.70, 0.10, 0.50, 0.36, 0.10, 0.70), (0.45, 0.16, 0.60, 0.40, -0.10, 0.45), (0.95, 0.04, 0.34, 0.30, 0.55, 0.95)], 'stone'))))
    P.append(piece('edge_cliff_b', cliff(rocks([(-0.30, 0.18, 0.80, 0.44, -0.10, 0.62), (0.70, 0.06, 0.40, 0.32, 0.40, 0.90)], 'stone')
                                         + tufts([(-1.0, 0.30, 0.30, 0.16, 0.05), (1.05, 0.34, 0.26, 0.14, 0.05)]))))
    P.append(piece('edge_cliff_short_a', cliff(rocks([(0.10, 0.12, 0.46, 0.34, -0.10, 0.55)], 'stone'), L=1.25)))
    P.append(piece('edge_cliff_corner_out_a', rocks([(-0.20, -0.20, 0.90, 0.90, -0.12, CLIFF + 0.02), (0.20, 0.10, 0.55, 0.45, -0.12, 0.70)], 'stone')
                   + [('pxy', 'grass.202', octo_(-0.30, -0.30, 0.42), CLIFF - 0.04, CLIFF + 0.06)]))
    P.append(piece('edge_cliff_corner_in_a', [('ext', 'dirt.204', [(-0.50, -0.12), (0.0, -0.12), (0.0, CLIFF), (-0.50, CLIFF)], -0.50, 0.0, 4),
                                              ('grass.202', (-0.50, -0.50, CLIFF - 0.06), (0.06, 0.06, CLIFF + 0.04), None)]))
    for v, lst in (('a', [(-0.30, 0.10, 1.10, 0.80, -0.10, 0.75), (0.45, -0.25, 0.70, 0.60, -0.10, 0.45), (0.30, 0.45, 0.44, 0.36, -0.10, 0.25)]),
                   ('b', [(0.0, 0.0, 0.80, 0.70, -0.10, 1.10), (-0.55, 0.30, 0.50, 0.44, -0.10, 0.40), (0.50, -0.30, 0.40, 0.36, -0.10, 0.30)]),
                   ('c', [(-0.40, -0.10, 0.60, 0.50, -0.10, 0.40), (0.25, 0.20, 0.50, 0.46, -0.10, 0.30), (0.10, -0.45, 0.36, 0.30, -0.10, 0.20)])):
        P.append(piece(f'ground_outcrop_{v}', rocks(lst, 'stone') + tufts([(x + 0.4, y - 0.3, 0.24, 0.14, 0.05) for x, y, *_ in lst[:2]])
                       + [('pine', (lst[0][0] - 0.2, lst[0][1] - 0.15, lst[0][5] - 0.03), (lst[0][0] + 0.05, lst[0][1] + 0.1, lst[0][5] + 0.01), None)]))
    # Waystone: a weathered standing stone by a crossroads, a darker base, a lit dressed top.
    P.append(piece('ground_waystone_a', [('pxy', 'stone.209', chamfer(-0.22, -0.14, 0.22, 0.14, 0.05), -0.10, 0.20), ('pxy', 'stone.001', chamfer(-0.18, -0.11, 0.18, 0.11, 0.05), 0.20, 0.95),
                                        ('pxy', 'stone.001', chamfer(-0.12, -0.08, 0.12, 0.08, 0.04), 0.95, 1.05)] + tufts([(0.25, 0.15, 0.24, 0.14, 0.05), (-0.22, -0.18, 0.20, 0.12, 0.04)])))
    # Holloway: a lane sunk between banks 0.9 high with scrub on top, along X.
    def holloway(scrub):
        p = [('dirt.202', (-H, -0.72, -TH), (H, 0.72, 0.0), None)]
        for s_ in (-1, 1):
            prof = [(0.70, -0.06), (1.30, -0.10), (1.30, 0.60), (1.15, 0.90), (0.95, 0.90)]
            p.append(('ext', 'grass.202', [(s_ * y, z) for y, z in prof], -H, H, 4))
        return p + tufts(scrub) + [('pxy', 'pine', hexa(x, y, 0.5, 0.3), 0.84, 1.10) for x, y, _w, _d, _t in scrub[:3]]
    P.append(piece('path_holloway_a', holloway([(-0.80, 1.05, 0.40, 0.20, 0.96), (0.40, 1.08, 0.36, 0.20, 0.97), (-0.20, -1.06, 0.40, 0.22, 0.97), (0.90, -1.04, 0.30, 0.18, 0.96)])))
    P.append(piece('path_holloway_b', holloway([(0.10, 1.06, 0.44, 0.22, 0.97), (-0.95, -1.05, 0.36, 0.20, 0.96), (0.70, -1.07, 0.40, 0.22, 0.97)])))
    # Ford: a road along X dipping through a stream 2.5 wide (along Z): cobbled ramps to a bed at
    # -0.38 under the water (8 cm of water over it), stepping stones along its downstream side.
    fd = [('pxz', 'stone.201', [(-2.5, 0.0), (-1.25, -0.38), (-1.25, -0.44), (-2.5, -0.06)], -1.10, 1.10, 1),
          ('stone.201', (-1.25, -1.10, -0.44), (1.25, 1.10, -0.38), None),
          ('pxz', 'stone.201', [(1.25, -0.38), (2.5, 0.0), (2.5, -0.06), (1.25, -0.44)], -1.10, 1.10, 1)]
    fd += [('pxy', 'stone.209', hexa(x, -1.30, 0.40, 0.34), BED, -0.05) for x in (-0.95, -0.32, 0.32, 0.95)]
    P.append(piece('path_ford_a', fd))
    return P

# ================================================================ rubble (request rubble_heap_a, sandbox-ruins-road)
# Fallen masonry at the foot of a broken wall or in a breach: a low core of rubble ('stone', the
# wall's core stuff) stepped up in uneven lumps, and dressed face blocks ('stone.001') tumbled over
# and round it, each turned and tipped its own way, so it reads as fallen building stone and not as
# a rock outcrop. Small loose stones and a tuft or two at the foot; moss on the oldest lumps.
def block(x, y, z, w, d, h, turn=0.0, tip=(0.0, 0.0), mat='stone.001'):
    """A block whose top centre is at (x, y, z), turned in plan by `turn` and tipped by `tip`
    (rise per unit along its own width and depth), h thick under its top."""
    c, s_ = math.cos(turn), math.sin(turn)
    top = [(x + px * c - py * s_, y + px * s_ + py * c, z + px * tip[0] + py * tip[1])
           for px, py in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    return ('slab', mat, top, h, 0)
def lump(x, y, rx, ry, z0, z1, seed, mat='stone', n=9):
    """An uneven rubble lump: a prism on a ragged ellipse."""
    r = random.Random(seed)
    pts = [(x + rx * (0.78 + 0.22 * r.random()) * math.cos(2 * math.pi * (i + 0.3 * r.random()) / n),
            y + ry * (0.78 + 0.22 * r.random()) * math.sin(2 * math.pi * (i + 0.3 * r.random()) / n)) for i in range(n)]
    return ('pxy', mat, pts, z0, z1)
def apron(cx, cy, rx, ry, n, seed, h=0.24):
    """Blocks round a core's foot, each leaning in against it (its outer edge on the ground), so the
    core's straight sides are hidden behind fallen stone."""
    r, out = random.Random(seed), []
    for i in range(n):
        a = 2 * math.pi * (i + 0.4 * r.random()) / n
        w, d = 0.34 + 0.12 * r.random(), 0.24 + 0.06 * r.random()
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        lean = 0.30 + 0.25 * r.random()   # rise per unit toward the centre
        turn = a + math.pi / 2 + 0.5 * (r.random() - 0.5)
        # tip so the inward edge rises: in the block's frame the inward direction is -y' (turn = a + 90deg)
        out.append(block(x, y, h + 0.02 * r.random(), w, d, h, turn, (0.0, -lean)))
    return out
def rubble():
    P = []
    # a: the full heap, 2.2 x 1.6, 0.8 high: three tiers of core, nine dressed blocks
    a = [lump(-0.05, 0.02, 0.78, 0.52, -0.05, 0.22, 1), lump(-0.12, 0.05, 0.56, 0.38, 0.15, 0.40, 2), lump(-0.18, 0.08, 0.34, 0.26, 0.35, 0.54, 3)] + apron(-0.02, 0.02, 0.86, 0.60, 8, 4) + [
         block(-0.20, 0.05, 0.80, 0.52, 0.32, 0.30, 0.35, (0.10, -0.25)),        # the crown: a big face block tipped up
         block(0.35, 0.18, 0.58, 0.46, 0.30, 0.28, -0.50, (-0.30, 0.10)),
         block(-0.62, -0.20, 0.46, 0.44, 0.28, 0.26, 1.20, (0.25, 0.15)),
         block(0.20, -0.32, 0.42, 0.40, 0.28, 0.26, 0.15, (0.0, -0.45)),
         block(0.78, -0.10, 0.30, 0.44, 0.30, 0.28, 0.80, (-0.20, 0.0)),
         block(-0.92, 0.25, 0.26, 0.40, 0.28, 0.26, -0.30, (0.35, 0.0)),
         block(-0.30, 0.55, 0.30, 0.42, 0.26, 0.26, 0.10, (0.0, -0.40)),
         block(0.62, 0.48, 0.20, 0.36, 0.26, 0.22, 0.60),
         block(-0.75, -0.58, 0.18, 0.34, 0.24, 0.20, -0.70)]
    a += stones([(0.98, 0.42, 0.18, 0.14, 0.07), (-1.02, -0.35, 0.16, 0.12, 0.06), (0.30, -0.78, 0.18, 0.12, 0.06), (-0.10, 0.80, 0.14, 0.10, 0.05)])
    a += tufts([(0.95, -0.45, 0.26, 0.14, 0.10), (-0.55, 0.72, 0.24, 0.14, 0.08)])
    a += [('pxy', 'pine', hexa(0.10, 0.02, 0.30, 0.20), 0.33, 0.37)]
    P.append(piece('rubble_heap_a', a))
    # b: a long low spill, 1.8 x 1.0, 0.5 high, for the foot of a wall (lies along X)
    b = [lump(0.0, 0.0, 0.66, 0.34, -0.05, 0.18, 11), lump(-0.25, 0.08, 0.40, 0.24, 0.12, 0.30, 12)] + apron(0.0, 0.0, 0.70, 0.40, 6, 14, 0.22) + [
         block(-0.30, 0.10, 0.50, 0.46, 0.30, 0.26, 0.25, (0.15, -0.30)),
         block(0.25, -0.05, 0.36, 0.42, 0.28, 0.24, -0.40, (-0.25, 0.0)),
         block(0.68, 0.12, 0.24, 0.38, 0.26, 0.22, 0.90),
         block(-0.75, -0.15, 0.24, 0.40, 0.28, 0.24, -0.20, (0.20, 0.20)),
         block(0.05, 0.38, 0.22, 0.34, 0.24, 0.20, 0.50, (0.0, -0.30))]
    b += stones([(0.95, -0.20, 0.16, 0.12, 0.06), (-0.40, -0.45, 0.18, 0.12, 0.06), (0.45, 0.45, 0.14, 0.10, 0.05)])
    b += tufts([(-0.95, 0.30, 0.24, 0.14, 0.08)])
    P.append(piece('rubble_heap_b', b))
    # c: a scatter of a few fallen blocks with little core, 1.6 x 1.2, 0.4 high, for a breach floor
    c = [lump(0.15, 0.05, 0.45, 0.32, -0.05, 0.12, 21),
         block(0.15, 0.05, 0.40, 0.50, 0.32, 0.28, -0.25, (0.30, 0.0)),
         block(-0.48, -0.20, 0.26, 0.46, 0.30, 0.26, 0.60),
         block(-0.40, 0.38, 0.22, 0.36, 0.26, 0.22, -0.90, (0.0, 0.25)),
         block(0.62, -0.38, 0.22, 0.34, 0.24, 0.20, 0.30)]
    c += stones([(0.65, 0.35, 0.18, 0.12, 0.06), (-0.10, -0.50, 0.16, 0.12, 0.06), (-0.70, 0.05, 0.14, 0.10, 0.05)])
    c += tufts([(0.30, -0.45, 0.24, 0.14, 0.08)])
    P.append(piece('rubble_heap_c', c))
    # single loose blocks: one lying flat, one tipped on a smaller stone
    P.append(piece('rubble_block_a', [block(0.0, 0.0, 0.26, 0.50, 0.32, 0.28, 0.0)] + stones([(0.30, 0.16, 0.14, 0.10, 0.05)])))
    P.append(piece('rubble_block_b', [block(0.0, 0.0, 0.34, 0.46, 0.30, 0.30, 0.0, (0.0, 0.35)), lump(-0.25, -0.15, 0.12, 0.10, -0.03, 0.10, 31),
                                      ('pxy', 'pine', hexa(0.05, 0.02, 0.18, 0.12), 0.33, 0.37)]))
    return P

# ================================================================ terraces: a level change of 1.2
# For two-level towns: the upper level's tiles sit at y = 1.20 (eight 0.15 risers). Retaining walls
# use the edge frame (upper level on +Z, the drop on -Z): a battered rubble face on a dressed base
# course, a dressed coping 4 cm over the upper tiles that hides their edge.
LV = 1.20
ALONG_W, KERB = 2.30, 0.20   # a flight or ramp along a wall: its tread, and the kerb on its open side (a full cell with it)
def retain12(L, extra=()):
    h = L / 2
    return [('ext', 'stone', [(-0.45, -0.10), (0.06, -0.10), (0.0, LV - 0.06), (-0.45, LV - 0.06)], -h, h, 4),   # rubble, battered 6 cm
            ('stone.001', (-h, -0.45, -0.10), (h, 0.12, 0.20), 'x'),                                          # base course
            ('stone.001', (-h, -0.40, LV - 0.06), (h, 0.08, LV + 0.04), 'x')] + list(extra)                   # coping
def spout(x):
    return [('stone.001', (x - 0.10, -0.10, 0.82), (x + 0.10, 0.36, 0.92), 'y'), ('ink', (x - 0.08, 0.035, 0.22), (x + 0.08, 0.05, 0.82), None)]
def terraces():
    P = []
    P.append(piece('edge_retain_h12_a', retain12(2.5)))
    P.append(piece('edge_retain_h12_b', retain12(2.5, spout(0.45) + [('ink', (-0.72, 0.03, 0.40), (-0.62, 0.05, 0.48), None)])))   # drain spout, weep hole
    P.append(piece('edge_retain_h12_c', retain12(2.5, [('pine', (-1.0, 0.02, 0.30), (-0.35, 0.05, 0.75), None), ('pine', (0.50, 0.02, 0.62), (0.95, 0.05, 1.12), None)]
                                                     + tufts([(-0.80, 0.25, 0.30, 0.16, 0.06), (0.30, 0.22, 0.26, 0.14, 0.05)]))))       # moss, a foot of grass
    P.append(piece('edge_retain_h12_short_a', retain12(1.25)))
    # Outer corner (the upper level turns a convex corner): a dressed pier a little taller, so the
    # corner reads from every yaw. Inner corner: the runs leave a notch behind them; fill it.
    P.append(piece('edge_retain_h12_corner_out_a', [('stone.001', (-0.52, -0.52, -0.10), (0.14, 0.14, LV + 0.08), 'z'),
                                                    ('stone.001', (-0.56, -0.56, LV + 0.08), (0.18, 0.18, LV + 0.16), None)]))
    P.append(piece('edge_retain_h12_corner_in_a', [('stone', (-0.45, -0.45, -0.10), (0.0, 0.0, LV - 0.06), None),
                                                   ('stone.001', (-0.40, -0.40, LV - 0.06), (0.0, 0.0, LV + 0.04), None)]))
    # Stair cut into the upper level: 8 risers of 0.15, 0.30 treads climbing into +Z (Blender -Y),
    # 1.6 wide between retaining cheeks; it takes the edge span and the upper cell behind it.
    st = []
    for k in range(8):
        st.append(('stone.001', (-0.80, -2.50, -0.06), (0.80, -0.30 * k, 0.15 * (k + 1)), 'x'))
    for sx in (-1, 1):
        a, b = sorted((sx * 0.80, sx * 1.25))
        st += [('stone', (a, -2.50, -0.10), (b, 0.0, LV - 0.06), None), ('stone.001', (a - (0.04 if sx < 0 else 0), -2.50, LV - 0.06), (b + (0.04 if sx > 0 else 0), 0.08, LV + 0.04), 'y'),
               ('stone.001', (a - 0.02, -0.10, -0.10), (b + 0.02, 0.12, 0.20), None)]
    P.append(piece('step_flight8_in_a', st))
    # Tall flight (request step_flight8_in_tall_a): two levels (2.4) in one run, 16 risers climbing
    # through two cells, for stacked terraces. The cheeks step with the terraces they cut: level with the
    # middle terrace (LV) through the first cell, then up to the upper one (2 LV) from the second edge's
    # coping line (2.42 back, where edge_retain_h12 spans in the next columns put theirs).
    st2 = []
    for k in range(16):
        st2.append(('stone.001', (-0.80, -5.00, -0.06), (0.80, -0.30 * k, 0.15 * (k + 1)), 'x'))
    for sx in (-1, 1):
        a, b = sorted((sx * 0.80, sx * 1.25))
        ea, eb = a - (0.04 if sx < 0 else 0), b + (0.04 if sx > 0 else 0)
        st2 += [('stone', (a, -2.50, -0.10), (b, 0.0, LV - 0.06), None), ('stone.001', (ea, -2.50, LV - 0.06), (eb, 0.08, LV + 0.04), 'y'),
                ('stone', (a, -5.00, -0.10), (b, -2.50, 2 * LV - 0.06), None), ('stone.001', (ea, -5.00, 2 * LV - 0.06), (eb, -2.42, 2 * LV + 0.04), 'y'),
                ('stone.001', (a - 0.02, -0.10, -0.10), (b + 0.02, 0.12, 0.20), None),
                ('stone.001', (a - 0.02, -2.52, LV - 0.10), (b + 0.02, -2.38, LV + 0.08), None)]   # a dressed course where the upper cheek rises
    P.append(piece('step_flight8_in_tall_a', st2))
    # Stair along the wall face, on the lower side: climbs 8 risers along X in one span, a full cell deep like
    # step_landing_a (treads 2.3, a kerb 0.2 high on the open side), so flights and landings line up. A kerb, not a
    # parapet: the camera looks down a flight's length from the front, and a parapet hid most of each tread.
    # At the top you step across the coping.
    def along(sign):
        out = []
        for k in range(8):
            xa, xb = sorted((sign * (-1.25 + 0.30 * k), sign * 1.25))
            out.append(('stone.001', (xa, 0.0, -0.06), (xb, ALONG_W, 0.15 * (k + 1)), 'x'))
            xa2, xb2 = sorted((sign * (-1.25 + 0.30 * k), sign * (-1.25 + 0.30 * (k + 1))))
            out.append(('stone', (xa2, ALONG_W, -0.10), (xb2, ALONG_W + 0.20, 0.15 * (k + 1) + KERB), None))
        return out
    P.append(piece('step_flight8_along_l', along(1)))
    P.append(piece('step_flight8_along_r', along(-1)))
    # Landing (request step_landing_a, town-reference): a 2.5 cell one level up, standing on the lower
    # side. Retaining faces (rubble, base course, coping) on +X and +Y, as the edge's; open on -X and -Y,
    # where a flight along the wall arrives and the next leaves (or the wall behind it stands). Flags
    # inside the coping, a dressed nosing on the two open edges, and a pier on the outer corner for a newel lamp.
    ld = [('stone', (-H, -H, -0.10), (H - 0.04, H - 0.04, LV - 0.06), None),                                   # rubble core
          ('ext', 'stone', [(-H, -0.10), (H + 0.02, -0.10), (H - 0.04, LV - 0.06), (-H, LV - 0.06)], -H, 0.80, 4),     # the +Y face, battered
          ('stone.001', (0.80, -H, -0.10), (H + 0.06, H + 0.06, 0.20), 'y'), ('stone.001', (-H, 0.80, -0.10), (0.80, H + 0.06, 0.20), 'x'),   # base course
          ('stone.001', (0.85, -H, LV - 0.06), (H + 0.04, H + 0.04, LV + 0.04), 'y'), ('stone.001', (-H, 0.85, LV - 0.06), (0.85, H + 0.04, LV + 0.04), 'x'),   # coping
          ('stone.204', (-H + 0.20, -H + 0.20, LV - 0.06), (0.85, 0.85, LV + 0.02), None),                         # flags
          ('stone.001', (-H, -H, LV - 0.06), (-H + 0.20, 0.85, LV + 0.03), 'y'), ('stone.001', (-H + 0.20, -H, LV - 0.06), (0.85, -H + 0.20, LV + 0.03), 'x'),   # nosing
          ('stone.001', (0.72, 0.72, -0.10), (H + 0.10, H + 0.10, LV + 0.08), 'z'), ('stone.001', (0.68, 0.68, LV + 0.08), (H + 0.14, H + 0.14, LV + 0.16), None)]   # corner pier
    # the +X face, battered too (a profile in X-Z, from -Y to the pier)
    ld.append(('pxz', 'stone', [(0.80, -0.10), (H + 0.02, -0.10), (H - 0.04, LV - 0.06), (0.80, LV - 0.06)], -H, 0.80))
    P.append(piece('step_landing_a', ld))
    # Cart ramp cut into the upper level: cobbles rising 1.2 over three cells (7.5, about 1 in 6),
    # 2.0 wide between retaining cheeks, kerb stones up both sides.
    rp = [('ext', 'stone.201', [(0.0, -0.06), (-7.5, -0.06), (-7.5, LV), (0.0, 0.0)], -1.0, 1.0, 4)]
    for sx in (-1, 1):
        a, b = sorted((sx * 1.0, sx * 1.25)); k0, k1 = sorted((sx * 0.92, sx * 1.0))
        rp += [('stone', (a, -7.5, -0.10), (b, 0.0, LV - 0.06), None), ('stone.001', (a, -7.5, LV - 0.06), (b, 0.08, LV + 0.04), 'y'),
               ('ext', 'stone.001', [(0.0, -0.06), (-7.5, -0.06), (-7.5, LV + 0.04), (0.0, 0.04)], k0, k1, 4)]
    P.append(piece('path_ramp_cobble_a', rp))
    # Cart ramp along the wall face, on the lower side (as step_flight8_along_*): cobbles rising 1.2 along X over
    # three cells, a full cell deep (2.3 of cobbles and the kerb), a dressed kerb on its open side following the
    # slope. At the head the cobbles meet the wall's coping and you cross onto the level.
    def ramp_along(sign):
        X = 3.75
        e = [sign * -X, sign * X]
        sl = lambda d0, d1: [(e[0], d0), (e[1], LV + d0), (e[1], LV + d1), (e[0], d1)]
        poly = lambda pts: pts if sign > 0 else [(x, z) for x, z in reversed(pts)]
        W = ALONG_W
        return [('pxz', 'stone', poly([(e[0], -0.10), (e[1], -0.10), (e[1], LV - 0.06), (e[0], -0.06)]), 0.0, W + 0.20),   # rubble body
                ('pxz', 'stone.201', poly(sl(-0.06, 0.0)), 0.0, W, 4),                                                     # cobbles
                ('pxz', 'stone.001', poly(sl(-0.06, KERB)), W, W + 0.22, 4),                                               # kerb
                ('stone.001', (-X - 0.02, W + 0.06, -0.10), (X + 0.02, W + 0.26, 0.20), 'x')]                            # base course
    P.append(piece('path_ramp_along_h12_l', ramp_along(1)))
    P.append(piece('path_ramp_along_h12_r', ramp_along(-1)))
    # A plinth for a flight along the wall one level up: a rubble block a full cell out under step_flight8_along_*
    # (its open face where step_landing_a's is), battered on a base course, a dressed course under the flight.
    # Stacked, and with step_landing_a stacked at the turns, flights along a wall climb any number of levels.
    P.append(piece('step_flight8_along_plinth_a', [('stone', (-1.25, 0.0, -0.10), (1.25, 2.40, LV - 0.17), None),
        ('ext', 'stone', [(2.30, -0.10), (2.52, -0.10), (2.46, LV - 0.17), (2.30, LV - 0.17)], -1.25, 1.25, 4),
        ('stone.001', (-1.25, 2.30, -0.10), (1.25, 2.56, 0.20), 'x'),
        ('stone.001', (-1.25, 0.0, LV - 0.17), (1.25, 2.50, LV - 0.07), 'x')]))
    # On the coping: a planter trough with greens and flowers, ivy down the face; a parapet for drops.
    pl = [('stone.001', (-1.0, -0.38, LV + 0.04), (1.0, 0.04, LV + 0.32), 'x'), ('dirt.204', (-0.94, -0.32, LV + 0.04), (0.94, -0.02, LV + 0.29), None)]
    for k, x in enumerate((-0.75, -0.35, 0.05, 0.45, 0.80)):
        pl.append(('pxy', 'grass', hexa(x, -0.17, 0.34, 0.26), LV + 0.27, LV + 0.42 + 0.04 * (k % 2)))
    pl += [('pxy', 'bone.209', octo_(x, y, 0.04), LV + 0.40, LV + 0.48) for x, y in ((-0.55, -0.10), (0.25, -0.25), (0.65, -0.08))]
    pl += [('pine', (-0.70, 0.04, 0.55), (-0.42, 0.07, LV + 0.10), 'z'), ('pine', (0.30, 0.04, 0.75), (0.62, 0.07, LV + 0.10), 'z')]
    P.append(piece('edge_retain_planter_a', pl))
    P.append(piece('edge_retain_parapet_a', [('stone', (-1.25, -0.34, LV + 0.04), (1.25, 0.0, LV + 0.62), None), ('stone.001', (-1.25, -0.38, LV + 0.62), (1.25, 0.04, LV + 0.70), 'x')]))
    P += balustrades()
    P.append(piece('edge_retain_arch_h36_a', retain_arch36()))
    ra = retain_arch36_l()
    P += [piece('edge_retain_arch_h36_l', shift(ra, 0.625)), piece('edge_retain_arch_h36_r', shift(mirror_x(ra), -0.625)),
          piece('edge_retain_arch_h36_mid_a', retain_arch36_mid()), piece('edge_retain_arch_h36_key_a', retain_arch36_mid(key=True))]
    P += cistern_rims()
    return P

# ================================================================ cistern rim (request cistern_rim_a)
# The coping of a sunk cistern's walls: dressed slabs 0.60 deep laid over edge_retain_h12's coping
# (which they hide), from z 1.13 to 1.39, so they stand 0.19 over the green's tiles. On the basin
# side (+Y) each slab rounds over in a bull-nosed lip that overhangs the face by 0.14; on the green
# side a small chamfer. Here and there the lip is worn down in a saddle where buckets were hauled
# over it. A lead spout comes out of the face just under the lip, a green
# stain down the rubble below it.
CR_Y0, CR_Z0, CR_TOP = -0.46, LV - 0.07, LV + 0.19
CR_LIP = [(CR_Y0, CR_Z0), (0.10, CR_Z0), (0.14, LV + 0.00), (0.15, LV + 0.08), (0.14, LV + 0.13), (0.11, LV + 0.17),
          (0.06, CR_TOP), (CR_Y0 + 0.03, CR_TOP), (CR_Y0, CR_TOP - 0.03)]
CR_WORN = [(CR_Y0, CR_Z0), (0.10, CR_Z0), (0.14, LV + 0.00), (0.15, LV + 0.04), (0.13, LV + 0.08), (0.08, LV + 0.11),
           (-0.12, LV + 0.17), (CR_Y0 + 0.03, CR_TOP), (CR_Y0, CR_TOP - 0.03)]
def cr_slabs(x0, lens, worn=()):
    """Slabs along X from x0, joints 2 cm; worn: {slab index: (u0, u1)} a saddle in that slab's lip."""
    out, x = [], x0
    for i, l in enumerate(lens):
        a, b = x + 0.01, x + l - 0.01
        if i in worn:
            u0, u1 = worn[i]
            out += [('ext', 'stone.001', CR_LIP, a, a + u0), ('ext', 'stone.001', CR_WORN, a + u0, a + u1), ('ext', 'stone.001', CR_LIP, a + u1, b)]
        else:
            out.append(('ext', 'stone.001', CR_LIP, a, b))
        x += l
    return out
def cr_spout(x):
    """A lead spout out of the face under the lip, its channel dark, a green stain down the rubble."""
    return [('steel', (x - 0.08, -0.06, LV - 0.20), (x + 0.08, 0.44, LV - 0.10), 'y'),
            ('ink', (x - 0.04, 0.02, LV - 0.10), (x + 0.04, 0.42, LV - 0.095), None),
            ('steel', (x - 0.08, 0.38, LV - 0.28), (x + 0.08, 0.44, LV - 0.20), None),
            ('pine', (x - 0.09, -0.02, 0.72), (x + 0.09, 0.05, LV - 0.24), None), ('pine', (x - 0.05, -0.02, 0.42), (x + 0.05, 0.055, 0.72), None)]   # a stain, fading out
def cr_corner():
    """The slab on a basin's corner: the lip turns round it (two crossing lips), filling the
    square the runs leave between their inner ends."""
    a = CR_Y0 - 0.01
    lip = [(y + (0.01 if y > 0 else 0), z + 0.012) for y, z in CR_LIP]      # 1 cm prouder and higher: it sits over the runs' ends
    return [('ext', 'stone.001', lip, a, 0.16), ('pxz', 'stone.001', lip, a, 0.16, 1)]
def cistern_rims():
    return [piece('cistern_rim_a', cr_slabs(-1.25, (0.80, 0.90, 0.80), {1: (0.30, 0.70)}) + cr_spout(-0.55)),
            piece('cistern_rim_b', cr_slabs(-1.25, (0.90, 0.75, 0.85), {0: (0.15, 0.50), 2: (0.40, 0.72)})),
            piece('cistern_rim_short_a', cr_slabs(-0.625, (0.60, 0.65))),
            piece('cistern_rim_corner_in_a', cr_corner())]

# ================================================================ balustrades (requests edge_retain_balustrade_a, step_balustrade_flight8_a)
# An open stone balustrade on the retaining edge's coping (top at CP), all dressed stone: a plinth
# rail, turned balusters (square foot and head, an octagonal bulb and neck, nowhere under 0.12
# wide, 0.30 apart so the gaps are 0.12+), a heavy top rail with an overhanging cap, and a half
# pier at each span end, so two spans meet at a full 0.28 pier.
CP = LV + 0.04                       # coping top
BY = -0.17                           # the balustrade's centre line (the coping's and the parapet's)
B_RAIL = (CP + 0.14, CP + 0.80, CP + 0.94, CP + 1.00)   # plinth top, rail bottom, cap bottom, rail top
B_PIER = CP + 1.10                   # pier cap top
def baluster(x, z0, z1, y=BY):
    """One turned baluster from z0 (plinth top) to z1 (rail underside)."""
    h = z1 - z0
    zb, zn, zh = z0 + 0.06, z0 + 0.06 + h * 0.48, z1 - 0.06
    return [('stone.001', (x - 0.08, y - 0.08, z0), (x + 0.08, y + 0.08, zb), None),
            ('pxy', 'stone.001', octo_(x, y, 0.095), zb, zn),
            ('pxy', 'stone.001', octo_(x, y, 0.066), zn, zh),
            ('stone.001', (x - 0.08, y - 0.08, zh), (x + 0.08, y + 0.08, z1), None)]
def half_pier(x0, x1, z0=CP, cap_in=0.03):
    """A half pier from x0 to x1 (one face flush with the span end); its cap overhangs inward only."""
    c0, c1 = (x0 - cap_in, x1) if x1 > 0 else (x0, x1 + cap_in)
    return [('stone.001', (x0, BY - 0.21, z0), (x1, BY + 0.21, B_PIER - 0.08), 'z'),
            ('stone.001', (c0, BY - 0.24, B_PIER - 0.08), (c1, BY + 0.24, B_PIER), None)]
def balustrade(L):
    h = L / 2
    zp, zr, zc, zt = B_RAIL
    n = int((L - 0.28 - 0.20) / 0.30) + 1                      # balusters 0.30 apart, centred
    out = [('stone.001', (-h + 0.14, BY - 0.19, CP), (h - 0.14, BY + 0.19, zp), 'x'),          # plinth rail
           ('stone.001', (-h + 0.14, BY - 0.17, zr), (h - 0.14, BY + 0.17, zc), 'x'),          # top rail
           ('stone.001', (-h + 0.14, BY - 0.20, zc), (h - 0.14, BY + 0.20, zt), 'x')]          # its cap
    for i in range(n):
        out += baluster((i - (n - 1) / 2) * 0.30, zp, zr)
    return out + half_pier(-h, -h + 0.14) + half_pier(h - 0.14, h)
def balustrade_corner():
    """A square pier on the corner of two runs, both faces dressed: it takes in their half piers."""
    a, b = BY - 0.25, BY + 0.25
    return [('stone.001', (a, a, CP), (b, b, B_PIER + 0.02), 'z'),
            ('stone.001', (a - 0.04, a - 0.04, B_PIER + 0.02), (b + 0.04, b + 0.04, B_PIER + 0.10), None),
            ('stone.001', (a + 0.08, a + 0.08, B_PIER + 0.10), (b - 0.08, b - 0.08, B_PIER + 0.14), None)]
# The raking balustrade for step_flight8_along_l/_r, on their open side (y 1.20..1.40). The flight's
# stepped parapet is its base: one turned baluster stands on each 0.30 step, plumb, and the rail runs
# parallel to the nosing line (z = 0.15 + 0.5 (u + 1.25), u climbing), its top 1.0 over it, as the
# terrace rail is 1.0 over the coping. A pier at the foot and the head; the head pier's cap is at
# the terrace balustrade's pier height, so the two meet at the same line.
SY = ALONG_W + 0.10   # the middle of the flight's kerb
def nosing(u): return 0.15 + 0.5 * (u + 1.25)
RK_U = (-1.01, 0.95)                                     # inner faces of the foot and head piers
def balustrade_rake(sign):
    out = []
    u0, u1 = RK_U
    def X(u): return sign * u
    def rake(mat, y0, y1, b0, b1):
        """A raking band between u0 and u1, from nosing+b0 to nosing+b1, plumb ends."""
        xa, xb = X(u0), X(u1)
        poly = [(xa, nosing(u0) + b0), (xb, nosing(u1) + b0), (xb, nosing(u1) + b1), (xa, nosing(u0) + b1)]
        if sign < 0: poly = poly[::-1]
        return ('pxz', mat, poly, y0, y1, 4)
    out += [rake('stone.001', SY - 0.13, SY + 0.13, 0.82, 0.95),         # top rail
            rake('stone.001', SY - 0.16, SY + 0.16, 0.95, 1.00)]         # its cap
    for k in range(1, 7):                                # on kerb steps 1..6 (step k tops 0.15 + KERB + 0.15 k)
        u = -1.10 + 0.30 * k
        out += baluster(X(u), 0.15 + KERB + 0.15 * k, nosing(u) + 0.82 + 0.06, y=SY)
    for ua, ub, top in ((-1.25, u0, nosing(u0) + 1.10), (u1, 1.25, nosing(u1) + 1.10)):
        xa, xb = sorted((X(ua), X(ub)))
        out += [('stone.001', (xa, SY - 0.19, 0.0), (xb, SY + 0.19, top - 0.08), 'z'),
                ('stone.001', (xa - 0.03, SY - 0.22, top - 0.08), (xb + 0.03, SY + 0.22, top), None)]
    return out
def balustrade_l():
    """The left end of a balustrade run (kit 1.5 slices), 1.25: a full newel pier with a ball finial at the run's
    end, three balusters, half a pier at the seam. The run is balustrade_l + n x edge_retain_balustrade_a + _r."""
    h = 0.625
    zp, zr, zc, zt = B_RAIL
    x0 = -h + 0.36
    out = [('stone.001', (x0, BY - 0.19, CP), (h - 0.14, BY + 0.19, zp), 'x'), ('stone.001', (x0, BY - 0.17, zr), (h - 0.14, BY + 0.17, zc), 'x'),
           ('stone.001', (x0, BY - 0.20, zc), (h - 0.14, BY + 0.20, zt), 'x')]
    for i in range(3): out += baluster(-0.015 + (i - 1) * 0.26 + 0.07, zp, zr)
    a, b = BY - 0.22, BY + 0.22
    out += [('stone.001', (-h, a, CP), (x0, b, B_PIER + 0.04), 'z'), ('stone.001', (-h - 0.04, a - 0.04, B_PIER + 0.04), (x0 + 0.04, b + 0.04, B_PIER + 0.12), None),
            ('pxy', 'stone.001', octo_((x0 - h) / 2, BY, 0.10), B_PIER + 0.12, B_PIER + 0.18), ('pxy', 'stone.001', octo_((x0 - h) / 2, BY, 0.14), B_PIER + 0.18, B_PIER + 0.42),
            ('pxy', 'stone.001', octo_((x0 - h) / 2, BY, 0.08), B_PIER + 0.42, B_PIER + 0.48)]
    return out + half_pier(h - 0.14, h)
def balustrades():
    bl = balustrade_l()
    return [piece('edge_retain_balustrade_l', bl), piece('edge_retain_balustrade_r', mirror_x(bl)),
            piece('edge_retain_balustrade_a', balustrade(2.5)),
            piece('edge_retain_balustrade_short_a', balustrade(1.25)),
            piece('edge_retain_balustrade_corner_a', balustrade_corner()),
            piece('step_balustrade_flight8_l', balustrade_rake(1)),
            piece('step_balustrade_flight8_r', balustrade_rake(-1))]

# ---------------------------------------------------------------- arched passage through three levels (request edge_retain_arch_h36_a, town-reference)
# Three stacked edge_retain_h12 faces (3.6) with a round arch 1.8 wide, 2.8 to the crown, and a
# barrel 2.5 deep through the upper cell to a second, mirrored face on the far edge line, so a lower
# lane runs on under the upper terrace. Dressed voussoirs with a stepped extrados and a proud
# keystone; the string courses (coping and base of each stacked tier) die into the ring. The floor
# (setts) and the vault (rubble) are drawn, nothing is dark inside. The top is flagged at 3.6.
def retain_arch36():
    R, ZS, TOP, D = 0.90, 1.90, 3 * LV - 0.06, 2.5     # intrados radius, springing, top of the rubble, depth
    def tier(x0, x1, z0, parts='rbc'):
        out = []
        if 'r' in parts: out.append(('ext', 'stone', [(-0.45, z0 - 0.10), (0.06, z0 - 0.10), (0.0, z0 + LV - 0.06), (-0.45, z0 + LV - 0.06)], x0, x1, 4))
        if 'b' in parts: out.append(('stone.001', (x0, -0.45, z0 - 0.10), (x1, 0.12, z0 + 0.20), 'x'))
        if 'c' in parts: out.append(('stone.001', (x0, -0.40, z0 + LV - 0.06), (x1, 0.08, z0 + LV + 0.04), 'x'))
        return out
    face = []
    for s in (-1, 1):                                                      # the piers: the three tiers whole; the ring stands proud of their courses
        a, b = sorted((s * R, s * 1.25))
        face += tier(a, b, 0.0) + tier(a, b, LV) + tier(a, b, 2 * LV, 'rb')
    face += tier(-1.25, 1.25, 2 * LV, 'c')
    n = 9
    for i in range(n):                                                     # voussoirs, alternately long and short; keystone proud
        a0, a1 = math.pi * i / n + 0.012, math.pi * (i + 1) / n - 0.012
        ro, y1 = (1.36, 0.16) if i == n // 2 else ((1.26, 0.13) if i % 2 == 0 else (1.16, 0.13))
        face.append(('pxz', 'stone.001', [(r * math.cos(t), ZS + r * math.sin(t)) for r, t in ((0.88, a0), (ro, a0), (ro, a1), (0.88, a1))], -0.04, y1))
    for s in (-1, 1):                                                      # imposts at the springing
        a, b = sorted((s * 0.86, s * 1.12))
        face.append(('stone.001', (a, -0.04, ZS - 0.10), (b, 0.14, ZS), 'x'))
    def mirror(p):
        if p[0] == 'ext': return p[:2] + ([(-D - y, z) for y, z in p[2]],) + p[3:]
        if p[0] == 'pxz': return p[:3] + (-D - p[4], -D - p[3]) + p[5:]
        m, lo, hi, gr = p
        return (m, (lo[0], -D - hi[1], lo[2]), (hi[0], -D - lo[1], hi[2]), gr)
    p = face + [mirror(q) for q in face]
    k = 16
    for i in range(k):                                                     # the barrel: rubble from the intrados up to the top
        t0, t1 = math.pi * i / k, math.pi * (i + 1) / k
        x0, x1 = R * math.cos(t0), R * math.cos(t1)
        p.append(('pxz', 'stone', [(x0, ZS + R * math.sin(t0)), (x0, TOP), (x1, TOP), (x1, ZS + R * math.sin(t1))], -D, 0.0))
    for s in (-1, 1):                                                      # the passage walls, through the core
        a, b = sorted((s * R, s * 1.25))
        p.append(('stone', (a, -D + 0.45, -0.10), (b, -0.45, TOP), None))
    p.append(('stone.201', (-R, -D, -TH), (R, 0.0, 0.0), None))            # setts on the passage floor (the cell takes no tile)
    p.append(('stone.204', (-1.25, -D + 0.40, TOP), (1.25, -0.40, 3 * LV), None))   # the upper terrace, flagged
    return p

# ---- the arched passage as slices (kit 1.5, CONVENTIONS "Spanning pieces: slices"): l and r carry a pier's
# three tiers, a quarter of the ring and barrel and half the keystone (l + r = edge_retain_arch_h36_a); a mid is
# 2.5 of flat crown (straight voussoirs at the crown, the rubble over them, the passage floor and the terrace),
# so a passage under a terrace can be 1.8 + n x 2.5 wide. key: the mid with a keystone.
RA_R, RA_ZS, RA_D = 0.90, 1.90, 2.5
def _ra_tier(x0, x1, z0, parts='rbc'):
    out = []
    if 'r' in parts: out.append(('ext', 'stone', [(-0.45, z0 - 0.10), (0.06, z0 - 0.10), (0.0, z0 + LV - 0.06), (-0.45, z0 + LV - 0.06)], x0, x1, 4))
    if 'b' in parts: out.append(('stone.001', (x0, -0.45, z0 - 0.10), (x1, 0.12, z0 + 0.20), 'x'))
    if 'c' in parts: out.append(('stone.001', (x0, -0.40, z0 + LV - 0.06), (x1, 0.08, z0 + LV + 0.04), 'x'))
    return out
def _ra_mirror(p, D=RA_D):
    if p[0] == 'ext': return p[:2] + ([(-D - y, z) for y, z in p[2]],) + p[3:]
    if p[0] == 'pxz': return p[:3] + (-D - p[4], -D - p[3]) + p[5:]
    m, lo, hi, gr = p
    return (m, (lo[0], -D - hi[1], lo[2]), (hi[0], -D - lo[1], hi[2]), gr)
def retain_arch36_l():
    """The left half of retain_arch36(), in its frame (x from -1.25 to 0)."""
    R, ZS, TOP, D = RA_R, RA_ZS, 3 * LV - 0.06, RA_D
    face = _ra_tier(-1.25, -R, 0.0) + _ra_tier(-1.25, -R, LV) + _ra_tier(-1.25, -R, 2 * LV, 'rb') + _ra_tier(-1.25, 0.0, 2 * LV, 'c')
    n = 9
    for i in range(n // 2, n):
        a0, a1 = (math.pi / 2 if i == n // 2 else math.pi * i / n + 0.012), math.pi * (i + 1) / n - 0.012
        ro, y1 = (1.36, 0.16) if i == n // 2 else ((1.26, 0.13) if i % 2 == 0 else (1.16, 0.13))
        face.append(('pxz', 'stone.001', [(r * math.cos(t), ZS + r * math.sin(t)) for r, t in ((0.88, a0), (ro, a0), (ro, a1), (0.88, a1))], -0.04, y1))
    face.append(('stone.001', (-1.12, -0.04, ZS - 0.10), (-0.86, 0.14, ZS), 'x'))
    p = face + [_ra_mirror(q) for q in face]
    k = 16
    for i in range(k // 2, k):
        t0, t1 = math.pi * i / k, math.pi * (i + 1) / k
        x0, x1 = R * math.cos(t0), R * math.cos(t1)
        p.append(('pxz', 'stone', [(x0, ZS + R * math.sin(t0)), (x0, TOP), (x1, TOP), (x1, ZS + R * math.sin(t1))], -D, 0.0))
    p.append(('stone', (-1.25, -D + 0.45, -0.10), (-R, -0.45, TOP), None))
    p.append(('stone.201', (-R, -D, -TH), (0.0, 0.0, 0.0), None))
    p.append(('stone.204', (-1.25, -D + 0.40, TOP), (0.0, -0.40, 3 * LV), None))
    return p
def retain_arch36_mid(L=2.5, key=False):
    R, ZS, TOP, D = RA_R, RA_ZS, 3 * LV - 0.06, RA_D
    a = L / 2
    face = _ra_tier(-a, a, 2 * LV, 'c')
    n = 8
    w = L / n
    for i in range(n):                                        # straight voussoirs, alternately long and short
        x0, x1 = -a + i * w + 0.012, -a + (i + 1) * w - 0.012
        ro, y1 = (1.26, 0.13) if i % 2 == 0 else (1.16, 0.13)
        face.append(('stone.001', (x0, -0.04, ZS + 0.88), (x1, y1, ZS + ro), None))
    if key: face.append(('stone.001', (-0.17, -0.04, ZS + 0.88), (0.17, 0.16, ZS + 1.36), None))
    p = face + [_ra_mirror(q) for q in face]
    p += [('stone', (-a, -D, ZS + R), (a, 0.0, TOP), None),                  # the flat crown's soffit and the rubble over it
          ('stone.201', (-a, -D, -TH), (a, 0.0, 0.0), None), ('stone.204', (-a, -D + 0.40, TOP), (a, -0.40, 3 * LV), None)]
    return p

# ================================================================ rock bank: a wild level edge of 1.2 (request edge_rock_h12_a)
# The retaining edge's frame and footprint (upper level on +Z, the drop on -Z), for level edges
# in open country: a turf bank, its face leaning back, with granite boulders bedded in it in
# rough rows, the big ones at the foot. A turf lip hides the upper tiles' edge as the coping does.
# Boulders are rounded: three stacked ragged lumps, the cap a step lighter where the sun hits.
def boulder(x, y, r, z0, z1, seed, ry=None, mat='stone.209'):
    """A boulder: a ragged prism body under a crown slab tipped down toward the face (+Y) and to
    one side, so the top reads as a rounded, sunlit rock and not as a drum."""
    ry = ry or r * 0.80
    h, rnd = z1 - z0, random.Random(seed)
    zb = z0 + 0.62 * h
    tx, ty = 0.25 * (rnd.random() - 0.5), -0.45 - 0.25 * rnd.random()     # rise per unit
    crown = [(x + r * 0.80 * math.cos(a_) * (0.92 + 0.08 * rnd.random()), y + ry * 0.80 * math.sin(a_) * (0.92 + 0.08 * rnd.random()))
             for a_ in (2 * math.pi * (i + 0.2 * rnd.random()) / 8 for i in range(8))]
    top = [(px, py, z1 - 0.10 * h + tx * (px - x) + ty * (py - y)) for px, py in crown]
    return [lump(x, y, r, ry, z0, zb, seed, mat, 8), ('slab', mat, top, 0.42 * h, 0)]
def lichen(x, y, z, w, d):
    return [('pxy', 'pine', hexa(x, y, w, d), z - 0.02, z + 0.012)]
def ledge_tufts(lst):
    """Tufts on a ledge of the face: (x, y, z, w, d)."""
    out = []
    for x, y, z, w, d in lst:
        out += [('pxy', 'grass.201', hexa(x, y, w, d), z - 0.04, z + 0.05), ('pxy', 'grass.201', hexa(x, y - 0.01, w * 0.6, d * 0.6), z + 0.04, z + 0.09)]
    return out
def rockbank(L, stones_, extra=()):
    h = L / 2
    face = [(-0.45, -0.10), (0.30, -0.10), (0.28, 0.04), (0.18, 0.40), (0.08, 0.80), (0.03, LV - 0.06), (-0.45, LV - 0.06)]
    p = [('ext', 'grass.202', face, -h, h, 4),
         ('ext', 'grass.202', [(-0.45, LV - 0.06), (0.09, LV - 0.06), (0.07, LV + 0.04), (-0.45, LV + 0.04)], -h, h, 4)]   # the turf lip
    for k, (x, y, r, z0, z1) in enumerate(stones_):
        p += boulder(x, y, r, z0, z1, 500 + 7 * k + int(L * 10))
    return p + list(extra)
def rockbanks():
    P = []
    a = [(-0.80, 0.18, 0.42, -0.10, 0.56), (0.05, 0.20, 0.48, -0.10, 0.62), (0.86, 0.17, 0.36, -0.10, 0.46),
         (-0.38, 0.12, 0.36, 0.30, 0.90), (0.55, 0.10, 0.34, 0.32, 0.90), (-0.95, 0.06, 0.26, 0.62, 1.08), (0.15, 0.04, 0.30, 0.72, 1.14),
         (0.98, 0.05, 0.22, 0.74, 1.08)]
    P.append(piece('edge_rock_h12_a', rockbank(2.5, a, tufts([(-0.40, 0.34, 0.28, 0.14, 0.06), (0.52, 0.34, 0.24, 0.12, 0.05)])
                                               + ledge_tufts([(-0.10, 0.20, 0.52, 0.22, 0.12), (1.00, 0.12, 0.62, 0.20, 0.10)]) + lichen(0.10, 0.14, 0.58, 0.22, 0.14))))
    b = [(-0.92, 0.16, 0.36, -0.10, 0.48), (-0.22, 0.20, 0.46, -0.10, 0.66), (0.66, 0.18, 0.42, -0.10, 0.56),
         (0.16, 0.10, 0.32, 0.40, 0.94), (-0.78, 0.08, 0.32, 0.42, 0.96), (0.94, 0.07, 0.26, 0.52, 1.00), (-0.32, 0.04, 0.26, 0.82, 1.16)]
    P.append(piece('edge_rock_h12_b', rockbank(2.5, b, tufts([(0.18, 0.34, 0.26, 0.14, 0.06), (1.05, 0.30, 0.22, 0.12, 0.05)])
                                               + ledge_tufts([(0.45, 0.16, 0.60, 0.20, 0.10), (-0.55, 0.14, 0.70, 0.18, 0.10)])
                                               + lichen(-0.30, 0.15, 0.62, 0.24, 0.16) + lichen(0.10, 0.06, 0.92, 0.16, 0.10))))
    # c: one big boulder shouldering up to the lip, the rest smaller
    c = [(-0.30, 0.16, 0.56, -0.10, LV - 0.04), (0.62, 0.18, 0.38, -0.10, 0.52), (-1.00, 0.17, 0.26, -0.10, 0.36), (0.82, 0.08, 0.28, 0.48, 0.96),
         (0.25, 0.06, 0.22, 0.70, 1.04)]
    P.append(piece('edge_rock_h12_c', rockbank(2.5, c, tufts([(0.20, 0.32, 0.30, 0.16, 0.06), (-0.95, 0.36, 0.24, 0.12, 0.05), (1.05, 0.30, 0.24, 0.12, 0.05)])
                                               + ledge_tufts([(0.30, 0.10, 0.80, 0.22, 0.12)]) + lichen(-0.30, 0.10, LV + 0.02, 0.30, 0.20))))
    s = [(-0.28, 0.18, 0.40, -0.10, 0.56), (0.38, 0.17, 0.30, -0.10, 0.42), (0.22, 0.08, 0.30, 0.42, 0.94), (-0.36, 0.05, 0.24, 0.66, 1.08)]
    P.append(piece('edge_rock_h12_short_a', rockbank(1.25, s, ledge_tufts([(-0.30, 0.10, 0.70, 0.20, 0.10)]))))
    # Outer corner: the bank turns round a boulder pile, a turf cap over it.
    co = boulder(0.10, 0.10, 0.42, -0.10, 0.70, 571, 0.42) + boulder(-0.10, -0.08, 0.36, 0.50, LV + 0.02, 577, 0.36) + boulder(0.30, -0.30, 0.24, -0.10, 0.40, 583, 0.24)
    co += [('pxy', 'grass.202', octo_(-0.18, -0.18, 0.30), LV - 0.06, LV + 0.04)] + tufts([(-0.30, 0.38, 0.26, 0.14, 0.05)])
    P.append(piece('edge_rock_h12_corner_out_a', co))
    # Inner corner: turf fills the notch behind both runs; a boulder sits in the valley.
    ci = [('grass.202', (-0.45, -0.45, -0.10), (0.0, 0.0, LV + 0.04), None)] + boulder(0.16, 0.16, 0.30, -0.10, 0.46, 591, 0.30) + tufts([(0.40, 0.10, 0.24, 0.12, 0.05)])
    P.append(piece('edge_rock_h12_corner_in_a', ci))
    return P

# ================================================================ sea cliff: two levels of granite over the sea (request cliff_sea_h24_a)
# The rock bank's frame (upper level on +Z, the drop on -Z), two levels high, its foot in the sea.
# The face is granite split by vertical joints into columns 0.3-0.55 wide; each column climbs in
# three or four tiers from the sea bed, each tier stepped back from the one below, so the face leans
# back and the tier tops are ledges. The joints between columns read as dark notches (their front
# corners are cut) and as steps where one column stands proud of the next. The foot, from the bed to
# just above the waterline, is the granite a step darker and a little proud: wet rock with weed on
# it. Ledges carry sea pinks (thrift cushions) and grass; lichen lies in patches on the face. A turf
# lip hides the upper tiles' edge, as on the rock bank.
SC = 2.40                                                     # the cliff's rise: two levels
SC_BACK = -0.50                                               # rock runs this far under the upper level
SC_WET = 0.04                                                 # the wet band's top (water at -0.30)
def sc_tiers(rnd, f0):
    """A column's tiers, (z top, front), from the wet band up to the lip; fronts step back."""
    n = 3 if rnd.random() < 0.5 else 4
    tops = [0.40 + 0.25 * rnd.random()] if n == 4 else []
    tops += [0.95 + 0.30 * rnd.random(), 1.65 + 0.25 * rnd.random(), SC - 0.04]
    out, f = [], f0
    for z in tops:
        out.append((z, f))
        f = max(0.06, f - (0.05 + 0.20 * rnd.random()))
    return out
def sc_column(x0, x1, tiers, f0, seed, pinks=True):
    rnd = random.Random(seed)
    c = min(0.07, (x1 - x0) * 0.18)
    p = [('pxy', 'stone.215', chamfer(x0, SC_BACK, x1, f0 + 0.03, c), BED, SC_WET)]
    p += [('pine', (x0 + 0.06 + 0.1 * rnd.random(), f0 + 0.03, WS - 0.04), (x1 - 0.06 - 0.1 * rnd.random(), f0 + 0.045, WS + 0.05 + 0.04 * rnd.random()), None)]   # weed at the waterline
    z = SC_WET
    for k, (top, f) in enumerate(tiers):
        p.append(('pxy', 'stone.214', chamfer(x0, SC_BACK, x1, f, c), z, top))
        nxt = tiers[k + 1][1] if k + 1 < len(tiers) else None
        if nxt is not None and f - nxt >= 0.10:          # a ledge: sea pinks and grass on it
            y = (f + nxt) / 2
            xm = x0 + (x1 - x0) * (0.3 + 0.4 * rnd.random())
            w = min(0.22, (x1 - x0) * 0.5)
            if pinks and rnd.random() < 0.75:
                p += [('pxy', 'grass.201', hexa(xm, y, w, min(0.12, f - nxt)), top - 0.02, top + 0.05),
                      ('pxy', 'red.201', hexa(xm, y, w * 0.75, min(0.09, (f - nxt) * 0.75)), top + 0.04, top + 0.09)]
            else:
                p += ledge_tufts([(xm, y, top, w, min(0.12, f - nxt))])
        if rnd.random() < 0.45 and top - z > 0.40:        # lichen on the tier's face
            lx, lz = x0 + 0.06 + (x1 - x0 - 0.20) * rnd.random(), z + 0.10 + (top - z - 0.35) * rnd.random()
            p.append(('pine', (lx, f - 0.005, lz), (lx + 0.12 + 0.06 * rnd.random(), f + 0.012, lz + 0.10 + 0.08 * rnd.random()), None))
        z = top
    return p
def sc_lip(x0, x1, front):
    return [('ext', 'grass.202', [(SC_BACK, SC - 0.06), (front + 0.05, SC - 0.06), (front + 0.03, SC + 0.04), (SC_BACK, SC + 0.04)], x0, x1, 4)]
def seacliff(L, widths, seed):
    """A run L long along X: columns of the given widths (summing to L), the lip over them."""
    rnd = random.Random(seed)
    x, p, fronts = -L / 2, [], []
    for k, w in enumerate(widths):
        f0 = 0.48 + 0.22 * rnd.random()
        tiers = sc_tiers(rnd, f0)
        p += sc_column(x, x + w, tiers, f0, seed * 31 + k)
        fronts.append(tiers[-1][1]); x += w
    p += sc_lip(-L / 2, L / 2, max(fronts))
    return p
def seacliffs():
    P = []
    P.append(piece('cliff_sea_h24_a', seacliff(2.5, [0.42, 0.55, 0.36, 0.48, 0.38, 0.31], 11)))
    P.append(piece('cliff_sea_h24_b', seacliff(2.5, [0.34, 0.50, 0.44, 0.30, 0.56, 0.36], 23)))
    P.append(piece('cliff_sea_h24_short_a', seacliff(1.25, [0.38, 0.47, 0.40], 37)))
    # Outer corner (the headland's point): the tiers turned round the corner, each rounded on the
    # outer quarter so the point reads as a weathered buttress, not a box corner.
    def point(f, n=4):
        return [(SC_BACK, SC_BACK), (f, SC_BACK)] + [(f * math.cos(math.pi / 2 * i / n), f * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)] + [(SC_BACK, f)]
    f0 = 0.62
    tiers = [(0.55, f0), (1.20, 0.50), (1.85, 0.34), (SC - 0.04, 0.16)]
    co = [('pxy', 'stone.215', point(f0 + 0.03), BED, SC_WET)]
    z = SC_WET
    for top, f in tiers:
        co.append(('pxy', 'stone.214', point(f), z, top)); z = top
    co += [('pxy', 'grass.201', hexa(0.30, 0.30, 0.20, 0.10), 1.18, 1.25), ('pxy', 'red.201', hexa(0.30, 0.30, 0.15, 0.08), 1.24, 1.29),
           ('pxy', 'grass.201', hexa(0.18, 0.18, 0.16, 0.09), 1.83, 1.90), ('pxy', 'red.201', hexa(0.18, 0.18, 0.12, 0.07), 1.89, 1.94)]
    co += [('pine', (0.495, -0.36, 0.70), (0.512, -0.20, 0.86), None), ('pine', (-0.30, 0.335, 1.40), (-0.14, 0.352, 1.55), None)]
    co += [('pxy', 'grass.202', point(0.21), SC - 0.06, SC + 0.04)]
    P.append(piece('cliff_sea_h24_corner_out_a', co))
    # Inner corner (a cove's back): rock fills the notch behind both runs, a turf top over it; the
    # runs' columns meet in the valley; a fallen block lies at the foot, wet.
    ci = [('stone.214', (SC_BACK, SC_BACK, BED), (0.0, 0.0, SC - 0.04), None), ('grass.202', (SC_BACK, SC_BACK, SC - 0.06), (0.06, 0.06, SC + 0.04), None)]
    ci += [('pxy', 'stone.215', chamfer(0.30, 0.30, 0.78, 0.74, 0.08), BED, 0.12)]
    P.append(piece('cliff_sea_h24_corner_in_a', ci))
    return P

# ================================================================ water's edge, crossings, docks
# Water is the renderer's (a region on the blue ramp): surface y = -0.30, bed -0.60, fogged below
# about -0.45. Banks are edges with the water on +Z (Blender -Y) and the lawn on -Z; they run from
# under the lawn shader (-0.08) down past -0.45, so the waterline lands on their face. Posts and
# piles run to the bed. Stepping-stone tops stand at -0.05.
WS, BED = -0.30, -0.60

def bank(extra=(), L=2.5):
    h = L / 2
    return [('ext', 'grass.202', [(-0.06, -0.14), (0.30, -0.14), (0.30, -0.115), (0.0, -0.01), (-0.06, -0.03)], -h, h, 4),   # the lawn's lip
            ('ext', 'dirt.204', [(-0.40, BED), (0.02, BED), (0.02, -0.03), (-0.06, -0.04), (-0.40, -0.48)], -h, h, 4)] + list(extra)   # the earth face

def bank_stone(L=2.5):
    h = L / 2
    return [('stone', (-h, -0.04, BED), (h, 0.30, -0.02), None),                    # a rubble revetment, plumb
            ('stone.001', (-h, -0.08, -0.04), (h, 0.32, 0.03), 'x')]                # coping, a little over the water

def reeds(lst):
    """Reeds at the waterline: (x, y, n) clumps of n blades, grass, standing from the bed."""
    out = []
    for x, y, n in lst:
        for k in range(n):
            dx, dy = [(0, 0), (0.06, 0.03), (-0.05, 0.04), (0.03, -0.05), (-0.07, -0.02)][k % 5]
            top = [0.55, 0.42, 0.62, 0.48, 0.36][k % 5]
            out.append(('grass', (x + dx - 0.015, y + dy - 0.015, BED), (x + dx + 0.015, y + dy + 0.015, top), 'z'))
    return out

# Rope rail (request dock_rail_rope_a): a post 0.15 square and 1.0 tall at each span's start, a thick
# rope swagged from its lashing to the next span's post (sag 0.25), along a deck edge. Runs along X on
# the edge line like a ground edge, the deck on -Y; the rail stands 0.10 in from the line. The end
# piece is the lone post that closes a run, with the rope's tail hanging from its lashing.
RR_P, RR_Y, RR_TIE, RR_SAG, RR_W = 0.15, -0.10, 0.86, 0.25, 0.09
RR_X0 = -1.25 + RR_P / 2                     # the span's post centre
def rr_post(x, tail=False):
    h, y = RR_P / 2, RR_Y
    p = [('wood', (x - h, y - h, 0.0), (x + h, y + h, 0.94), 'z'),
         ('pxy', 'wood', [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], 0.94, 0.96),
         ('pxy', 'wood', [(x - 0.05, y - 0.05), (x + 0.05, y - 0.05), (x + 0.05, y + 0.05), (x - 0.05, y + 0.05)], 0.96, 1.0),   # a weathered, chamfered head
         ('bone.209', (x - h - 0.02, y - h - 0.02, RR_TIE - 0.06), (x + h + 0.02, y + h + 0.02, RR_TIE + 0.04), None)]           # the lashing
    if tail:                                                              # the rope's end, hanging from the lashing
        p += [('beam', 'bone.209', (x - h - 0.03, RR_TIE - 0.04), (x - h - 0.06, RR_TIE - 0.34), RR_W, (y - RR_W / 2, y + RR_W / 2))]
    return p
def rr_swag(x0, x1, n=14):
    """The rope, a parabola from the lashing at x0 to x1, RR_SAG down at the middle: n plumb-cut quads
    (kitlib's beam widens without bound where the rope runs level), RR_W deep and about RR_W thick."""
    pts = [(x0 + (x1 - x0) * k / n, RR_TIE - 0.01 - 4 * RR_SAG * (k / n) * (1 - k / n)) for k in range(n + 1)]
    out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        t = RR_W / 2 * math.hypot(bx - ax, bz - az) / (bx - ax)            # half thickness, measured plumb
        out.append(('pxz', 'bone.209', [(ax, az - t), (bx, bz - t), (bx, bz + t), (ax, az + t)], RR_Y - RR_W / 2, RR_Y + RR_W / 2))
    return out

# Timber pier on piles (request pier_pile_a): a harbour jetty out into the bay to the big ships, sliced
# along X on the 2.5 module. The deck is 3.0 wide with its top at PP_DECK, 1.5 over the still water (WS), a step
# under edge_quay_h18_a's paving, as dock_abutment_a takes it. Planks across on four stringers over a headstock
# on a bent of three piles at each mid's centre (the outer two stand proud as posts, wrapped in rope at the
# water, X-braced). The l is the land end (a bearer where the span rests on the abutment's sill, a pair of tall
# posts); the r is the landing stage at the head, 5.0 x 5.0, with bollards, cleats, fenders and a ladder.
PP_DECK, PP_W, PP_PLANK, PP_STR, PP_HEAD = 1.20, 1.50, 0.08, 0.20, 0.20     # deck top; half width; plank, stringer, headstock depth
PP_R = 0.16                                                                 # pile radius
def pp_pile(x, y, top, rope=True, r=PP_R):
    p = [('pxy', 'wood', octo_(x, y, r), BED - 0.04, top), ('pxy', 'pine', octo_(x, y, r + 0.015), WS - 0.10, WS + 0.12)]   # weed at the water
    if top > PP_DECK + 0.05:
        p.append(('pxy', 'wood', octo_(x, y, r * 0.75), top, top + 0.04))  # a weathered, rounded head
    if rope:
        for z in (WS + 0.34, WS + 0.52):
            p.append(('pxy', 'bone.209', octo_(x, y, r + 0.03), z, z + 0.10))
    return p
def pp_deck(x0, x1, w, n, seed=7, missing=()):
    """Planks across Y between x0 and x1 on stringers along X; the plank ends a little ragged."""
    rnd = random.Random(seed); d = []
    zs, zt = PP_DECK - PP_PLANK - PP_STR, PP_DECK - PP_PLANK
    ys = [-w + 0.20 + k * (2 * w - 0.40) / 3 for k in range(4)] if w < 2 else [-w + 0.25 + k * (2 * w - 0.50) / 5 for k in range(6)]
    d += [('wood', (x0, y - 0.08, zs), (x1, y + 0.08, zt), 'x') for y in ys]
    for k in range(n):
        if k in missing: continue
        a = x0 + k * (x1 - x0) / n
        e0, e1 = rnd.choice((0.0, 0.0, 0.06, 0.10)), rnd.choice((0.0, 0.0, 0.05, 0.12))
        d.append(('wood.001', (a + 0.012, -w + e0, zt), (a + (x1 - x0) / n - 0.012, w - e1, PP_DECK - (0.015 if k % 4 == 1 else 0.0)), 'y'))
    return d
def pp_bent(x, w, posts=0.30, mid=True):
    """A row of piles across the deck at x under a headstock, X-braced between the outer two."""
    yo = w - 0.12
    b = [('wood', (x - 0.12, -w - 0.10, PP_DECK - PP_PLANK - PP_STR - PP_HEAD), (x + 0.12, w + 0.10, PP_DECK - PP_PLANK - PP_STR), 'y')]
    for sy in (-1, 1): b += pp_pile(x, sy * yo, PP_DECK + posts)
    if mid: b += pp_pile(x, 0.0, PP_DECK - PP_PLANK - PP_STR - PP_HEAD, rope=False)
    zb, zt = WS + 0.05, PP_DECK - PP_PLANK - PP_STR - PP_HEAD - 0.02
    b += [('beam_y', 'wood', (-yo, zb), (yo, zt), 0.14, (x - PP_R - 0.10, x - PP_R + 0.02)),
          ('beam_y', 'wood', (yo, zb), (-yo, zt), 0.14, (x + PP_R - 0.02, x + PP_R + 0.10))]
    return b
def pp_cleat(x, y, along='x'):
    """A timber horn cleat on the deck, its horns along the deck edge."""
    if along == 'x':
        return [('wood', (x - 0.06, y - 0.05, PP_DECK), (x + 0.06, y + 0.05, PP_DECK + 0.10), None), ('wood', (x - 0.22, y - 0.05, PP_DECK + 0.10), (x + 0.22, y + 0.05, PP_DECK + 0.16), 'x')]
    return [('wood', (x - 0.05, y - 0.06, PP_DECK), (x + 0.05, y + 0.06, PP_DECK + 0.10), None), ('wood', (x - 0.05, y - 0.22, PP_DECK + 0.10), (x + 0.05, y + 0.22, PP_DECK + 0.16), 'y')]
def pp_bollard(x, y):
    return [('pxy', 'wood', octo_(x, y, 0.20), PP_DECK - 0.02, PP_DECK + 0.50), ('pxy', 'wood', octo_(x, y, 0.26), PP_DECK + 0.50, PP_DECK + 0.60),
            ('pxy', 'steel', octo_(x, y, 0.215), PP_DECK + 0.14, PP_DECK + 0.20)]
def pier_mid(seed=7, missing=()):
    return pp_deck(-1.25, 1.25, PP_W, 12, seed, missing) + pp_bent(0.0, PP_W)
def pier_l():
    p = pp_deck(-1.25, 1.25, PP_W, 12, 3) + pp_bent(0.25, PP_W)
    zt = PP_DECK - PP_PLANK - PP_STR
    p.append(('wood', (-1.25, -PP_W - 0.08, zt - 0.24), (-1.03, PP_W + 0.08, zt), 'y'))                 # the bearer on the abutment's sill
    for sy in (-1, 1):                                                                                  # a pair of tall posts at the land end
        p += [('wood', (-1.10, sy * (PP_W + 0.02) - 0.10, zt - 0.24), (-0.90, sy * (PP_W + 0.02) + 0.10, PP_DECK + 1.10), 'z'),
              ('pxy', 'wood', [(-1.06, sy * (PP_W + 0.02) - 0.06), (-0.94, sy * (PP_W + 0.02) - 0.06), (-0.94, sy * (PP_W + 0.02) + 0.06), (-1.06, sy * (PP_W + 0.02) + 0.06)], PP_DECK + 1.10, PP_DECK + 1.15)]
    p += pp_cleat(0.80, -PP_W + 0.14) + pp_cleat(0.80, PP_W - 0.14)
    return p
PP_HW = 2.50                                                                                            # the landing stage's half width
def pier_r():
    """The landing stage, x -2.5..2.5 (run 5.0), 5.0 across: the span's 3.0 deck widens at its seam."""
    p = pp_deck(-2.5, 2.5, PP_HW, 24, 11, missing=(17,))
    zt = PP_DECK - PP_PLANK - PP_STR
    p.append(('wood', (-2.40, -0.75, zt - 0.10), (2.40, -0.55, zt), 'x'))                                # a joist under the lost plank's gap
    for x in (-1.60, 0.0, 1.60):
        p += pp_bent(x, PP_HW, posts=(0.70 if x == 1.60 else 0.30), mid=x != 1.60)
    for sy in (-1, 1):                                                                                  # side bracing along the outer pile lines
        y0, y1 = sy * (PP_HW - 0.12) - 0.05, sy * (PP_HW - 0.12) + 0.05
        y0, y1 = (y0 - 0.12, y0 - 0.02) if sy < 0 else (y1 + 0.02, y1 + 0.12)
        p += [('beam', 'wood', (-1.60, WS + 0.05), (0.0, zt - PP_HEAD - 0.02), 0.14, (y0, y1)), ('beam', 'wood', (1.60, WS + 0.05), (0.0, zt - PP_HEAD - 0.02), 0.14, (y0, y1))]
        p.append(('wood', (-2.5, sy * PP_HW - 0.07, PP_DECK - 0.28), (2.5, sy * PP_HW + 0.07, PP_DECK + 0.02), 'x'))   # fascia board along the edge
        p += pp_cleat(-0.80, sy * (PP_HW - 0.16)) + pp_cleat(0.80, sy * (PP_HW - 0.16))
    p.append(('wood', (2.43, -PP_HW, PP_DECK - 0.28), (2.57, PP_HW, PP_DECK + 0.02), 'y'))               # fascia across the head
    for y in (-1.70, -0.55, 0.55, 1.70):                                                                # fender piles on the head, rope-wrapped
        if abs(y - 0.95) < 0.3: continue
        p += pp_pile(2.70, y, PP_DECK + 0.20, r=0.12)
    p += pp_bollard(1.95, -1.85) + pp_bollard(1.95, 1.85)
    # a ladder down the head to the water, between two fenders
    for sy in (-1, 1):
        p.append(('wood', (2.60, 1.00 + sy * 0.25 - 0.04, WS - 0.20), (2.68, 1.00 + sy * 0.25 + 0.04, PP_DECK + 0.45), 'z'))
    for z in [WS + 0.05 + k * 0.30 for k in range(5)]:
        p.append(('wood', (2.60, 0.74, z), (2.67, 1.26, z + 0.05), 'y'))
    return p
def pier():
    l, m, r = pier_l(), pier_mid(), pier_r()
    return [piece('pier_pile_l', l), piece('pier_pile_mid_a', m), piece('pier_pile_r', r),
            piece('pier_pile_a', shift(l, -3.75) + shift(m, -1.25) + shift(r, 2.5))]
# ================================================================ jetty abutment (request dock_abutment_a)
# The land end of the timber jetty, let into the tall granite quay (edge_quay_h18_a) where pier_pile_l starts.
# In the pier's frame: origin on the quay's face line at ground, the water 0.30 under it, the paving 1.50 over it;
# the quay on +Y here, the water on -Y (+Z in glTF), the edge along X, 5.0 (two quay spans) for the pier's 3.0 deck.
# A notch 3.3 wide in the paving: down 0.15 onto a granite step, 0.15 more onto a short deck at the pier's height on
# a timber cross-beam; under it a granite sill runs the notch's width and stands 0.30 out of the face, so the pier's
# first span lays its bearer on it. Iron straps tie the beam down to the sill.
AB_PAVE, AB_DECK, AB_STEP = PP_DECK + 0.30, PP_DECK, PP_DECK + 0.15       # 1.50, 1.20, 1.35
AB_SILL = PP_DECK - PP_PLANK - PP_STR - 0.24                              # 0.68: under pier_pile_l's bearer
AB_HW, AB_NW, AB_OUT = 2.50, 1.65, 0.30                                   # half widths of the piece and the notch; the sill's reach
def abutment():
    p = []
    bot, top = WS - 0.45, AB_PAVE
    zs = AB_SILL - 0.38                                                   # the sill's foot
    # the quay's face: squared granite in courses with broken joints, each block a hair proud or back
    cz = [top - 0.02, top - 0.44, AB_SILL + 0.02, zs, zs - 0.42, WS + 0.12 - 0.40, bot]
    for i, (z1, z0) in enumerate(zip(cz, cz[1:])):
        cuts = [-2.5, -1.62, -0.70, 0.30, 1.25, 2.5] if i % 2 == 0 else [-2.5, -2.05, -1.10, -0.12, 0.85, 1.80, 2.5]
        for k, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            pr = (0.0, 0.025, -0.015, 0.02, 0.01)[(i + k) % 5]
            spans = ((x0, min(x1, -AB_NW)), (max(x0, AB_NW), x1)) if z0 >= zs - 0.01 else ((x0, x1),)
            for a, b in spans:
                if b - a > 0.05: p.append(('stone.217' if z1 <= 0.05 else 'stone.216', (a + 0.012, -0.02 - pr, z0 + 0.012), (b - 0.012, 0.40, z1 - 0.012), None))   # wet granite at the waterline, as edge_quay_h18_a
    p.append(('stone', (-AB_HW, 0.02, bot), (AB_HW, 1.25, zs), None))                        # the core: dark joints
    for sx in (-1, 1):
        a, b = sorted((sx * AB_NW, sx * AB_HW))
        p += [('stone', (a, 0.02, zs), (b, 1.25, top - 0.02), None),
              ('stone.216', (a, -0.08, top - 0.02), (b, 1.25, top + 0.06), 'y'),                # the coping, granite as edge_quay_h18_a's
              ('stone.216', (a + (0.0 if sx > 0 else 0.0), 0.10, AB_STEP - 0.02), (b, 1.25, top - 0.02), None)]
        # the notch's dressed side faces
        c = sx * AB_NW
        p.append(('stone.216', (min(c, c + sx * 0.10), 0.0, AB_SILL), (max(c, c + sx * 0.10), 1.25, top - 0.02), None))
    # weed and wet stone along the waterline
    p.append(('dirt.207', (-AB_HW, -0.07, WS - 0.20), (AB_HW, -0.02, WS + 0.14), 'x'))
    # the sill, one long granite block standing out of the face, and the cross-beam on it with iron straps
    p.append(('stone.216', (-AB_NW - 0.10, -AB_OUT, zs), (AB_NW + 0.10, 0.40, AB_SILL), 'x'))
    zt = AB_DECK - PP_PLANK - PP_STR
    p.append(('wood', (-AB_NW + 0.02, 0.02, AB_SILL), (AB_NW - 0.02, 0.32, zt), 'x'))
    for x in (-1.20, -0.40, 0.40, 1.20):
        p += [('steel', (x - 0.06, -0.02, AB_SILL + 0.02), (x + 0.06, 0.02, zt - 0.03), None),             # up the beam's face
              ('steel', (x - 0.06, -AB_OUT - 0.03, zs + 0.08), (x + 0.06, -AB_OUT, AB_SILL + 0.01), None),  # down the sill's face
              ('steel', (x - 0.06, -AB_OUT - 0.03, AB_SILL), (x + 0.06, 0.0, AB_SILL + 0.025), None),       # across its top
              ('steel', (x - 0.035, -AB_OUT - 0.06, zs + 0.15), (x + 0.035, -AB_OUT - 0.03, zs + 0.22), None)]   # a bolt head
    # the short deck in the notch, on stringers as the pier's, planks across; the step; the paving's lip
    for x in (-1.10, -0.37, 0.37, 1.10):
        p.append(('wood', (x - 0.08, 0.02, zt), (x + 0.08, 0.62, zt + PP_STR), 'y'))
    for k, (y0, y1) in enumerate(((0.0, 0.21), (0.21, 0.42), (0.42, 0.62))):
        p.append(('wood.001', (-AB_NW + 0.02 + (0.20 if k == 1 else 0.0), y0 + 0.012, AB_DECK - PP_PLANK), (AB_NW - 0.02, y1 - 0.012, AB_DECK - (0.015 if k == 2 else 0.0)), 'x'))
    p.append(('stone.216', (-AB_NW, 0.62, AB_SILL), (AB_NW, 0.98, AB_STEP), 'x'))
    p.append(('stone.216', (-AB_NW, 0.98, AB_SILL), (AB_NW, 1.25, top), 'x'))
    p.append(('stone.216', (-AB_NW, 0.94, AB_STEP), (AB_NW, 1.02, top + 0.01), 'x'))          # the kerb at the paving's lip
    return p

# ================================================================ the tall granite quay (request edge_quay_h18_a)
# The island's big quay wall, in dock_abutment_a's frame (which takes the place of two of its spans): origin on the
# face line at ground, the still water 0.30 under it, the paving 1.50 over it; the quay on +Y, the water on -Y (+Z
# in glTF). Squared granite blocks in five courses under a coping of big stones 6 cm over the paving, every block's
# face arrises chamfered so the joints read as soft V's and each block's top edge catches the light. The two lowest
# courses are wet granite (dark) to 0.32 over the water, with wrack and weed along the waterline. Sliced on 2.5:
# alternate courses joint at the seam or carry a block across it (each slice half of it), so any run of mids bonds.
QH_TOP, QH_BOT, QH_D = AB_PAVE, WS - 0.45, 1.0                 # paving, the wall's foot (under the bed), body depth
QH_COURSES = [QH_BOT, -0.36, 0.02, 0.42, 0.84, 1.22]           # course beds; the coping from 1.22 to QH_TOP + 0.06
QH_WET = 2                                                     # courses under this index are wet stone
QH_C = 0.06                                                    # the arris chamfer
def qh_block(x0, x1, z0, z1, pr, mat, cl=True, cr=True, c=QH_C, back=0.45):
    """One face block from x0 to x1 (joints 1.2 cm), its face pr proud of the line; cl, cr: chamfer that side
    (a block cut by a seam is square there, so its two halves close into one)."""
    a, b = x0 + (0.015 if cl else 0.0), x1 - (0.015 if cr else 0.0)
    z0, z1 = z0 + 0.045, z1 - 0.010                              # the bed joint open below each block, so the courses read
    pts = ([(a, z0 + c), (a + c, z0)] if cl else [(a, z0)]) + ([(b - c, z0), (b, z0 + c)] if cr else [(b, z0)]) \
        + ([(b, z1 - c), (b - c, z1)] if cr else [(b, z1)]) + ([(a + c, z1), (a, z1 - c)] if cl else [(a, z1)])
    return ('pxz', mat, pts, -pr, back)
def qh_cuts(rnd, x0, x1, mean=0.64):
    """Joint positions from x0 to x1: blocks of about `mean`, no two alike."""
    n = max(1, round((x1 - x0) / mean))
    w = [0.75 + 0.5 * rnd.random() for _ in range(n)]
    s, out, x = sum(w), [x0], x0
    for v in w[:-1]:
        x += (x1 - x0) * v / s; out.append(x)
    return out + [x1]
QH_SEAM = 0.30                                                 # half the block that crosses the seam in odd courses
def qh_face(seed, keep=lambda x0, x1, i: True, forced=None, open_=None):
    """The coursed face of one 2.5 span. keep(x0, x1, course) drops blocks (an opening); forced[i] adds joints;
    open_[i] = (x0, x1): no bed joint strip there under course i."""
    rnd, p = random.Random(seed), []
    for i, (z0, z1) in enumerate(zip(QH_COURSES, QH_COURSES[1:])):
        mat = 'stone.217' if i < QH_WET else 'stone.216'
        if i % 2:
            inner = [-1.25 + QH_SEAM, 1.25 - QH_SEAM]
        else:
            inner = [-1.25, 1.25]
        js = sorted(set(inner + list((forced or {}).get(i, ()))))
        cuts = []
        for a, b in zip(js, js[1:]):
            cuts += qh_cuts(rnd, a, b)[:-1]
        cuts.append(js[-1])
        if i % 2: cuts = [-1.25] + cuts + [1.25]
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            seam_l, seam_r = (i % 2 and k == 0), (i % 2 and k == len(cuts) - 2)
            pr = 0.0 if (seam_l or seam_r) else (0.0, 0.02, 0.035, 0.01, 0.045, 0.025)[rnd.randrange(6)]
            if keep(a, b, i): p.append(qh_block(a, b, z0, z1, pr, mat, cl=not seam_l, cr=not seam_r))
        for a, b in (((-1.25, (open_ or {})[i][0]), ((open_ or {})[i][1], 1.25)) if i in (open_ or {}) else ((-1.25, 1.25),)) if i else ():
            p.append(('stone.212', (a, 0.0, z0 - 0.012), (b, 0.30, z0 + 0.04), 'x'))   # the bed joint under this course, seen from above
    return p
def qh_coping(x0=-1.25, x1=1.25, seed=3, ends=(False, False)):
    """Big coping stones on the wall head, a rounded front arris, 6 cm proud of the paving; ends: a dressed
    return at that end (where the coping stops short of the run's end)."""
    rnd, p = random.Random(seed), []
    prof = [(-0.08, 1.26), (-0.04, 1.22), (0.55, 1.22), (0.55, QH_TOP + 0.06), (-0.01, QH_TOP + 0.06), (-0.08, QH_TOP - 0.01)]
    cuts = qh_cuts(rnd, x0, x1, 0.78)
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        dz = (0.0, -0.012, 0.0, -0.006)[k % 4]                    # one stone settled a hair
        pr_ = [(y, z + (dz if z > 1.4 else 0.0)) for y, z in prof]
        p.append(('ext', 'stone.216', pr_, a + 0.006, b - 0.006, 1))
    return p
def qh_weed(seed, x0=-1.25, x1=1.25, every=0.30):
    """Wrack along the waterline: clusters of strands hanging from just over the water, ragged, with green
    moss on the wet stone above some of them."""
    rnd = random.Random(seed)
    p, x = [], x0 + 0.04 + 0.2 * rnd.random()
    while x < x1 - 0.10:
        n = 2 + rnd.randrange(3)
        top = WS + 0.04 + 0.10 * rnd.random()
        for k in range(n):
            w = 0.035 + 0.035 * rnd.random()
            if x + w > x1 - 0.02: break
            bot = WS - 0.10 - 0.18 * rnd.random()
            p.append(('dirt.207', (x, -0.07 - 0.01 * (k % 2), bot), (x + w, -0.04, top - 0.04 * rnd.random()), 'z'))
            x += w + 0.01 * rnd.random()
        if rnd.random() < 0.5:
            mx = x - 0.12 * rnd.random()
            p.append(('pine', (mx - 0.10, -0.065, top - 0.03), (mx + 0.02 + 0.08 * rnd.random(), -0.045, top + 0.05 + 0.07 * rnd.random()), None))
        x += every * (0.4 + 1.2 * rnd.random())
    return p
def qh_core(x0=-1.25, x1=1.25, top=QH_TOP - 0.06):
    return [('stone', (x0, 0.10, QH_BOT), (x1, QH_D, top), None),             # the hearting
            ('stone.212', (x0, 0.06, QH_BOT), (x1, 0.10, min(top, 1.22)), None)]   # behind the face: the joints read dark
def quay_h18_mid(seed=11, extra=()):
    return qh_core() + qh_face(seed) + qh_coping(seed=seed + 1) + qh_weed(seed + 2) + list(extra)
QH_BOL = (0.55, 0.30)                                          # mid_b's bollard (x, y)
def quay_h18_mid_b():
    """Another bond; a granite bollard on the coping, an iron mooring ring on the face under it."""
    x, y = QH_BOL
    zt = QH_TOP + 0.06
    ex = [('pxy', 'stone.216', octo_(x, y, 0.15), zt - 0.02, zt + 0.40), ('pxy', 'stone.216', octo_(x, y, 0.19), zt + 0.40, zt + 0.50),
          ('pxy', 'stone.216', octo_(x, y, 0.13), zt + 0.50, zt + 0.55)]
    rx, rz, ri, ro = -0.70, 0.66, 0.075, 0.115                  # the ring hangs from a staple
    ex.append(('steel', (rx - 0.05, -0.07, rz + 0.08), (rx + 0.05, -0.02, rz + 0.15), None))
    for k in range(8):
        t0, t1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        ex.append(('pxz', 'steel', [(rx + r * math.sin(t), rz - r * math.cos(t)) for r, t in ((ri, t0), (ro, t0), (ro, t1), (ri, t1))], -0.085, -0.05))
    return quay_h18_mid(23, ex)

# the culvert: a round arch at the waterline, its mouth dark, the barrel through the wall
QC_ZS, QC_RI, QC_RE = 0.02, 0.42, 0.72
def quay_h18_culvert(seed=37):
    ZS, RI, RE = QC_ZS, QC_RI, QC_RE
    XS = RE + 0.02                                              # the spandrels' outer joint
    def keep(a, b, i):
        if i < 2: return b <= -RI + 1e-6 or a >= RI - 1e-6     # the jambs under the springing
        if i < 4: return b <= -XS + 1e-6 or a >= XS - 1e-6     # the ring's courses: spandrels instead
        return True
    p = qh_face(seed, keep, forced={0: (-RI, RI), 1: (-RI, RI), 2: (-XS, XS), 3: (-XS, XS)}, open_={1: (-RI, RI), 2: (-XS, XS), 3: (-XS, XS)})
    # spandrels: horizontal strips from the outer joint to the extrados, per course, so each is convex
    RS = RE + 0.045                                             # the spandrels stand off the ring: a dark joint round it
    def arc_x(z):                                               # that joint's outer |x| at height z
        return math.sqrt(max(0.0, RS * RS - (z - ZS) ** 2))
    for i in (2, 3):
        z0, z1 = QH_COURSES[i] + 0.006, QH_COURSES[i + 1] - 0.006
        mat = 'stone.217' if i < QH_WET else 'stone.216'
        zs = [z0 + (min(z1, ZS + RS) - z0) * k / 6 for k in range(7)] if z0 < ZS + RS else []
        for s in (-1, 1):
            for za, zb in zip(zs, zs[1:]):
                xa, xb = arc_x(za), arc_x(zb)
                poly = [(-XS + 0.006, za), (-xa, za), (-xb, zb), (-XS + 0.006, zb)]
                if s > 0: poly = [(-x, z) for x, z in reversed(poly)]
                p.append(('pxz', mat, poly, 0.0, 0.45))
        if z1 > ZS + RS:                                        # over the crown: one long block
            p.append(qh_block(-XS, XS, max(z0, ZS + RS), z1 + 0.006, 0.0, 'stone.216'))
    for i in range(12):                                         # the dark joints round and between the voussoirs
        t0, t1 = math.pi * i / 12, math.pi * (i + 1) / 12
        p.append(('pxz', 'stone.212', [(r * math.cos(t), ZS + r * math.sin(t)) for r, t in ((RI + 0.01, t0), (RS + 0.01, t0), (RS + 0.01, t1), (RI + 0.01, t1))], 0.0, 0.30))
    n = 9
    for i in range(n):                                          # voussoirs, alternately long and short, the key proud
        a0, a1 = math.pi * i / n + 0.03, math.pi * (i + 1) / n - 0.03
        ro, y0 = (RE + 0.06, -0.05) if i == n // 2 else ((RE, -0.03) if i % 2 == 0 else (RE - 0.06, -0.03))
        mat = 'stone.217' if i in (0, n - 1) else 'stone.216'
        p.append(('pxz', mat, [(r * math.cos(t), ZS + r * math.sin(t)) for r, t in ((RI, a0), (ro, a0), (ro, a1), (RI, a1))], y0, 0.45))
    # the core with the barrel through it: jambs, the vault (rubble), the dark at the back
    p += qh_core(-1.25, -RI) + qh_core(RI, 1.25)
    k = 12
    for i in range(k):
        t0, t1 = math.pi * i / k, math.pi * (i + 1) / k
        x0, x1 = RI * math.cos(t0), RI * math.cos(t1)
        p.append(('pxz', 'stone', [(x1, ZS + RI * math.sin(t1)), (x0, ZS + RI * math.sin(t0)), (x0, QH_TOP - 0.06), (x1, QH_TOP - 0.06)], 0.02, QH_D))
    p.append(('ink.201', (-RI, QH_D - 0.30, QH_BOT), (RI, QH_D - 0.25, ZS + RI), None))
    p.append(('stone', (-RI, QH_D - 0.25, QH_BOT), (RI, QH_D, ZS + RI + 0.02), None))     # the barrel's end, closed behind
    for x in (-0.24, -0.08, 0.08, 0.24):                        # an iron grating set back in the mouth
        p.append(('steel', (x - 0.018, 0.30, QH_BOT), (x + 0.018, 0.34, ZS + RI * math.sqrt(max(0.0, 1 - (x / RI) ** 2)) - 0.01), None))
    p.append(('steel', (-RI, 0.30, ZS - 0.02), (RI, 0.34, ZS + 0.02), None))
    p += qh_coping(seed=seed + 1) + qh_weed(seed + 2, -1.25, -RE) + qh_weed(seed + 3, RE, 1.25)
    p += [('dirt.207', (-RI - 0.01, 0.0, WS - 0.14), (RI + 0.01, 0.30, WS + 0.03), None)]   # wrack caught in the mouth
    return p

# the left end: the wall dies into the turf. The coping stops short with a dressed return, the top course steps
# down after it; a turf bank rises in front from the water at the right to the paving's height at the left end,
# burying the courses, with quay blocks half sunk in it and wet rocks at its toe. r is l mirrored.
QH_BANK = [(-1.25, 1.46), (-0.55, 1.14), (0.35, 0.22), (0.98, BED)]   # the bank's crest against the face (x, z), concave
def qh_bank_z(x, drop):
    for (xa, za), (xb, zb) in zip(QH_BANK, QH_BANK[1:]):
        if xa <= x <= xb: return za + (zb - za) * (x - xa) / (xb - xa) - drop
    return BED - drop
def quay_h18_l(seed=51):
    p = qh_core(0.40, 1.25) + qh_core(-1.25, 0.40, 1.30)
    p += [q for q in qh_face(seed) if not (q[0] == 'pxz' and max(v[0] for v in q[2]) < -0.80 and min(v[1] for v in q[2]) > 1.20)]   # the top course stops
    p += qh_coping(-0.50, 1.25, seed + 1)
    p += [('ext', 'stone.216', [(-0.08, 1.26), (-0.04, 1.22), (0.55, 1.22), (0.55, QH_TOP + 0.04), (0.0, QH_TOP + 0.04), (-0.08, QH_TOP - 0.03)], -0.80, -0.506, 1)]   # a stone stepped down at the coping's end
    # turf on the wall head where the coping has gone, level with the heath beyond
    p += [('grass.202', (-1.25, -0.14, 1.30), (-0.80, QH_D, QH_TOP - 0.02), None), ('grass.202', (-0.80, 0.55, 1.30), (-0.50, QH_D, QH_TOP - 0.02), None)]
    # the bank: layers 0.16 deep stepping down toward the water, each a convex prism under the crest line
    W = 0.16
    for j in range(14):
        pts = [(x, z - j * W * 1.05) for x, z in QH_BANK]
        if pts[0][1] <= BED + 0.02: break
        poly = [(-1.25, BED)] + [q for q in pts if q[1] > BED]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            if za > BED >= zb: poly.append((xa + (xb - xa) * (za - BED) / (za - zb), BED)); break
        p.append(('pxz', 'grass.202' if pts[0][1] > WS + 0.45 else 'stone.212', poly, -(j + 1) * W, -j * W + 0.002))
    rnd = random.Random(seed)
    # quay blocks half sunk in the bank, tumbled from the top course
    for x, y, z, w, d, turn, tip in ((-0.95, -0.42, 1.08, 0.52, 0.34, 0.25, (0.10, -0.35)), (-0.30, -0.30, 0.84, 0.46, 0.30, -0.35, (-0.20, -0.30)),
                                     (-1.12, -0.95, 0.66, 0.40, 0.30, 0.6, (0.15, -0.40))):
        p.append(block(x, y, z, w, d, 0.30, turn, tip, 'stone.216'))
    # wet rocks along the toe at the waterline, tufts on the bank and against the face
    for k, (x, y, r) in enumerate(((0.55, -0.20, 0.20), (0.30, -0.62, 0.16), (0.02, -1.02, 0.22), (-0.38, -1.46, 0.18), (0.72, -0.42, 0.12))):
        p += boulder(x, y, r, BED, WS + 0.10 + 0.06 * (k % 2), 700 + k, mat='stone.212')
    tf = []
    for x, y in ((-1.05, -0.10), (-0.70, -0.20), (-0.40, -0.08), (-0.10, -0.06), (0.20, -0.07), (-0.85, -0.70), (-0.55, -0.60), (-1.15, -0.55), (-0.25, -0.55)):
        z = qh_bank_z(x, max(0.0, (-y) * 1.05))
        if z < WS + 0.15: continue
        w = 0.16 + 0.10 * rnd.random()
        tf += [('pxy', 'grass.201', hexa(x, y, w, w * 0.6), z - 0.04, z + 0.06), ('pxy', 'grass.201', hexa(x, y - 0.01, w * 0.6, w * 0.36), z + 0.05, z + 0.11)]
    p += tf
    p += qh_weed(seed + 2, 0.55, 1.25)
    return p

# corners in the ground family's corner frame (outward faces +X and +Y, glTF +X and -Z; CORNER_OUT_G / CORNER_IN_G):
# the quay here lies on -X / -Y, the water outside. out: the pier head's corner, a pilaster of long-and-short quoins
# standing 0.10 proud of both faces, a big coping stone over it. in: fills the notch behind both runs.
def quay_h18_corner_out():
    p = [('stone', (-QH_D, -QH_D, QH_BOT), (-0.02, -0.02, QH_TOP - 0.06), None)]
    for i, (z0, z1) in enumerate(zip(QH_COURSES, QH_COURSES[1:])):
        mat = 'stone.217' if i < QH_WET else 'stone.216'
        lx, ly = (0.70, 0.40) if i % 2 == 0 else (0.40, 0.70)  # long and short: alternately along each face
        z0_, z1_, c = z0 + 0.006, z1 - 0.006, QH_C
        # the quoin in plan, 0.10 proud of both faces, its outer vertical arrises chamfered; a chamfered cap ring on top
        poly = [(-lx, -ly), (0.10 - c, -ly), (0.10, -ly + c), (0.10, 0.10 - c), (0.10 - c, 0.10), (-lx, 0.10)]
        p.append(('pxy', mat, poly, z0_, z1_ - c))
        p.append(('pxy', mat, [(-lx, -ly + c), (0.10 - 2 * c, -ly + c), (0.10 - c, -ly + 2 * c), (0.10 - c, 0.10 - 2 * c), (0.10 - 2 * c, 0.10 - c), (-lx, 0.10 - c)], z1_ - c, z1_))
    # the corner coping stone, the paving's lip all round
    zt = QH_TOP + 0.06
    p.append(('pxy', 'stone.216', [(-0.85, -0.85), (0.04, -0.85), (0.16, -0.73), (0.16, 0.04), (0.04, 0.16), (-0.73, 0.16), (-0.85, 0.04)], 1.22, zt - 0.06))
    p.append(('pxy', 'stone.216', [(-0.85, -0.85), (0.05, -0.85), (0.10, -0.80), (0.10, 0.05), (0.05, 0.10), (-0.80, 0.10), (-0.85, 0.05)], zt - 0.06, zt))
    # the waterline wrack round the pilaster
    p += [('dirt.207', (-0.55, 0.10, WS - 0.18), (0.13, 0.135, WS + 0.12), 'z'), ('dirt.207', (0.10, -0.45, WS - 0.16), (0.135, 0.13, WS + 0.08), 'z')]
    return p
def quay_h18_corner_in():
    zt = QH_TOP + 0.06
    p = [('stone', (-QH_D, -QH_D, QH_BOT), (0.0, 0.0, QH_TOP - 0.06), None),
         ('ext', 'stone.216', [(-0.55, 1.22), (0.08, 1.22), (0.08, QH_TOP - 0.01), (0.01, zt), (-0.55, zt)], -0.55, 0.08, 1)]   # the coping across the angle
    p += [('dirt.207', (-0.30, -0.03, WS - 0.18), (0.0, 0.002, WS + 0.10), 'z'), ('dirt.207', (-0.03, -0.30, WS - 0.14), (0.002, 0.0, WS + 0.06), 'z')]
    return p

# water steps (request step_quay_h18_a): a flight set into one 2.5 span of the tall quay, in its frame.
# A trench 0.80 into the wall between a coursed cheek at -X (0.30, the odd courses' seam block) and a landing at +X
# (0.30) under the coping; eight granite steps go down along -X from the coping to 0.10 over the water, each a long
# stone with a chamfered nosing, their front ends a stepped line on the face. Each pair of steps beds on a course,
# so the courses under the flight stop at the steps; the low steps are wet granite, slimed and weeded at the water.
# A dressed back wall with a kerb at the paving's lip, an iron ring in it near the foot.
SQ_XC, SQ_XL, SQ_YB, SQ_N = -0.95, 0.95, 0.80, 8                 # cheek and landing faces, the trench's back, steps
SQ_FOOT = WS + 0.10                                             # the lowest tread, 0.10 over the water
SQ_RUN = (SQ_XL - SQ_XC) / SQ_N
SQ_TOPS = [QH_TOP - (QH_TOP - SQ_FOOT) * k / SQ_N for k in range(1, SQ_N + 1)]
def quay_h18_steps(seed=61):
    steps = []                                                  # (x0, x1, bed, top), top step first
    for k, top in enumerate(SQ_TOPS):
        x1 = SQ_XL - SQ_RUN * k
        bed = max(c for c in QH_COURSES if c <= top - 0.15)
        steps.append((x1 - SQ_RUN, x1, bed, top))
    def bed_at(x):                                              # the course bed the flight sits on at x (in the trench)
        for x0, x1, bed, _ in steps:
            if x0 - 1e-6 <= x <= x1 + 1e-6: return bed
        return QH_TOP
    # each course stops where the steps come down past its top: the first step whose bed is under it
    edge = {}
    for i, (z0, z1) in enumerate(zip(QH_COURSES, QH_COURSES[1:])):
        xs = [x0 for x0, _, bed, _ in steps if bed >= z1 - 1e-6]
        edge[i] = min(xs) if xs else SQ_XL
    forced = {i: (SQ_XC, edge[i]) for i in edge}
    def keep(a, b, i):
        return b <= SQ_XC + 1e-6 or a >= edge[i] - 1e-6
    p = [q for q in qh_face(seed, keep, forced=forced) if q[0] != 'stone.212']
    for i, z0 in enumerate(QH_COURSES[1:-1], 1):                # the bed joints, seen from above, only where the courses run
        for a, b in ((-1.25, SQ_XC), (edge[i], 1.25)):
            if b - a > 0.01: p.append(('stone.212', (a, 0.0, z0 - 0.012), (b, 0.30, z0 + 0.04), 'x'))
    # the core: the cheek and the landing full height, the trench's floor under each step, the back wall behind
    p += qh_core(-1.25, SQ_XC) + qh_core(SQ_XL, 1.25)
    for x0, x1, bed, _ in steps:
        p += [('stone', (x0, 0.10, QH_BOT), (x1, SQ_YB, bed), None), ('stone.212', (x0, 0.06, QH_BOT), (x1, 0.10, bed), None)]
    p.append(('stone', (SQ_XC, SQ_YB + 0.04, QH_BOT), (SQ_XL, QH_D, QH_TOP - 0.06), None))
    # the steps: long stones the trench's depth, nosing chamfered, joints 1.2 cm; dark behind the joints
    for k, (x0, x1, bed, top) in enumerate(steps):
        mat = 'stone.217' if top <= 0.42 else 'stone.216'
        pr = (0.03, 0.045, 0.025, 0.04)[k % 4]
        prof = [(-pr, bed + 0.04), (SQ_YB, bed + 0.04), (SQ_YB, top), (-pr + 0.05, top), (-pr, top - 0.05)]
        p.append(('ext', mat, prof, x0 + 0.006, x1 - 0.006, 1))
        p.append(('stone.212', (x0 - 0.006, 0.0, bed), (x1 + 0.006, SQ_YB, top - 0.04), None))
    # the cheek's dressed side face and the back wall, in courses with broken joints
    rnd = random.Random(seed + 4)
    zs = QH_COURSES[:-1] + [QH_TOP - 0.06]
    for i, (z0, z1) in enumerate(zip(zs, zs[1:])):
        mat = 'stone.217'                                       # in the trench's shade and damp: the wet stone, so the treads read against it
        cy = qh_cuts(rnd, -0.02 if i % 2 else 0.0, SQ_YB, 0.42)
        for a, b in zip(cy, cy[1:]):
            p.append((mat, (SQ_XC - 0.05, a + 0.006, z0 + 0.010), (SQ_XC + 0.01 * (i % 3), b - 0.006, z1 - 0.010), None))
        cx = qh_cuts(rnd, SQ_XC, SQ_XL, 0.66)
        for a, b in zip(cx, cx[1:]):
            p.append(qh_block(a, b, z0, z1, 0.0, mat)[:3] + (SQ_YB - 0.01 * ((i + int(a * 7)) % 3), QH_D - 0.02))
    p.append(('stone.212', (SQ_XC - 0.06, 0.0, QH_BOT), (SQ_XC - 0.04, SQ_YB, QH_TOP - 0.06), None))
    p.append(('stone.212', (SQ_XC, SQ_YB + 0.02, QH_BOT), (SQ_XL, SQ_YB + 0.04, QH_TOP - 0.06), None))
    # the coping over the cheek and the landing; flush granite caps behind it to the trench's back; the kerb along the back
    p += qh_coping(-1.25, SQ_XC, seed + 1) + qh_coping(SQ_XL, 1.25, seed + 2)
    p += [('stone.216', (-1.25, 0.55, QH_TOP - 0.06), (SQ_XC, QH_D, QH_TOP), 'x'), ('stone.216', (SQ_XL, 0.55, QH_TOP - 0.06), (1.25, QH_D, QH_TOP), 'x')]
    kerb = [(SQ_YB - 0.06, QH_TOP - 0.10), (QH_D, QH_TOP - 0.10), (QH_D, QH_TOP + 0.04), (SQ_YB - 0.01, QH_TOP + 0.04), (SQ_YB - 0.06, QH_TOP - 0.01)]
    for a, b in ((SQ_XC - 0.05, -0.30), (-0.30, 0.42), (0.42, SQ_XL)):
        p.append(('ext', 'stone.216', kerb, a + 0.006, b - 0.006, 1))
    # an iron ring stapled into the back wall over the lowest steps
    rx, rz, ri, ro = -0.62, 0.62, 0.065, 0.10
    p.append(('steel', (rx - 0.045, SQ_YB - 0.06, rz + 0.07), (rx + 0.045, SQ_YB, rz + 0.13), None))
    for k in range(8):
        t0, t1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        p.append(('pxz', 'steel', [(rx + r * math.sin(t), rz - r * math.cos(t)) for r, t in ((ri, t0), (ro, t0), (ro, t1), (ri, t1))], SQ_YB - 0.075, SQ_YB - 0.045))
    # weed on the tread the tide covers, wrack on the lowest steps' ends and along the cheek's waterline
    x0, x1, bed, top = steps[-1]
    p.append(('pine', (x0 + 0.02, 0.06, top), (x1 - 0.04, 0.34, top + 0.008), 'x'))   # a lick of weed on the lowest tread
    p += qh_weed(seed + 5, -1.25, SQ_XC - 0.02) + qh_weed(seed + 6, steps[-1][0] + 0.02, steps[-3][1] - 0.04, 0.22)
    return p

def quay_h18():
    l, m = quay_h18_l(), quay_h18_mid()
    return [piece('edge_quay_h18_a', m), piece('edge_quay_h18_l', l), piece('edge_quay_h18_mid_a', m), piece('edge_quay_h18_mid_b', quay_h18_mid_b()),
            piece('edge_quay_h18_mid_culvert_a', quay_h18_culvert()), piece('edge_quay_h18_r', mirror_x(l)),
            piece('edge_quay_h18_corner_out_a', quay_h18_corner_out()), piece('edge_quay_h18_corner_in_a', quay_h18_corner_in()),
            piece('step_quay_h18_a', quay_h18_steps())]

# Gangways (request gangway_a): plank ramps from a pier deck up to a moored ship's rail. The origin is the foot,
# centre of the ramp where it rests on the deck (put it on the deck top); it climbs along +X to its head, which hooks
# over the rail. Whole pieces, not slices: a slope can't tile by translation along a level run.
def gw_bar(mat, a, b, t, y0, y1):
    """A straight member from a to b ((x, z) centre line) t thick, square to its own line, y0..y1 across."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az); nx, nz = -(bz - az) / L * t / 2, (bx - ax) / L * t / 2
    return ('pxz', mat, [(ax - nx, az - nz), (bx - nx, bz - nz), (bx + nx, bz + nz), (ax + nx, az + nz)], y0, y1)
def gangway(L, rise, hw, cleat=0.40, posts=3, kerb=False, lost=()):
    """A ramp L long on the slope, climbing rise, hw half wide: two stringers (three on a wide one), planks across,
    cleats, stanchions with a rope rail swagged between them (or kerb boards), a foot board and hooks at the head."""
    ang = math.atan2(rise, math.sqrt(L * L - rise * rise)); ca, sa = math.cos(ang), math.sin(ang)
    X = L * ca
    at = lambda s, h=0.0: (s * ca - h * sa, s * sa + h * ca)          # a point s up the slope, h above the walking line
    p = []
    ys = (-hw + 0.06, hw - 0.06) if hw < 1.0 else (-hw + 0.06, 0.0, hw - 0.06)
    for y in ys:                                                       # stringers, their tops under the planks
        p.append(gw_bar('wood', at(0.0, -0.17), at(L, -0.17), 0.22, y - 0.07, y + 0.07))
    n = int(L / 0.25)
    for k in range(n):                                                 # planks across, a hair apart
        if k in lost: continue
        s0, s1 = k * L / n + 0.01, (k + 1) * L / n - 0.01
        p.append(gw_bar('wood.001', at(s0, -0.03), at(s1, -0.03), 0.06, -hw, hw))
    s = 0.30
    while s < L - 0.25:                                                # cleats: footholds across the planks
        p.append(gw_bar('wood', at(s - 0.04, 0.025), at(s + 0.04, 0.025), 0.05, -hw + 0.10, hw - 0.10)); s += cleat
    p.append(gw_bar('wood', at(-0.10, -0.06), at(0.10, -0.06), 0.12, -hw - 0.04, hw + 0.04))   # the foot board on the deck
    # the head: a cross bar and two iron hooks that drop over the ship's rail
    hx, hz = at(L, -0.06)
    p.append(gw_bar('wood', (hx - 0.12, hz), (hx + 0.06, hz), 0.14, -hw - 0.04, hw + 0.04))
    for y in (-hw + 0.20, hw - 0.20):
        p += [('steel', (hx, y - 0.03, hz - 0.03), (hx + 0.30, y + 0.03, hz + 0.03), 'x'), ('steel', (hx + 0.24, y - 0.03, hz - 0.34), (hx + 0.30, y + 0.03, hz), 'z')]
    for sy in (-1, 1):
        y = sy * (hw + 0.04)
        if kerb:                                                       # a wide cargo ramp: kerb boards to keep wheels and hooves on
            p.append(gw_bar('wood', at(0.15, 0.10), at(L - 0.10, 0.10), 0.20, y - 0.05, y + 0.05))
        tops = []
        for i in range(posts):                                         # stanchions, plumb, bolted to the stringer
            sp = 0.25 + i * (L - 0.55) / (posts - 1)
            x, z = at(sp, 0.0)
            p.append(('wood', (x - 0.05, y - 0.05, z - 0.20), (x + 0.05, y + 0.05, z + 0.95), 'z'))
            tops.append((x, z + 0.88))
        for (ax, az), (bx, bz) in zip(tops, tops[1:]):                 # the rope rail, swagged between them
            m = 8; pts = [(ax + (bx - ax) * k / m, az + (bz - az) * k / m - 0.22 * 4 * (k / m) * (1 - k / m)) for k in range(m + 1)]
            p += [gw_bar('bone.209', a, b, 0.06, y - 0.03, y + 0.03) for a, b in zip(pts, pts[1:])]
        x, z = tops[-1]                                                # the rope's tail hanging from the last post
        p.append(gw_bar('bone.209', (x + 0.04, z), (x + 0.10, z - 0.45), 0.05, y - 0.03, y + 0.03))
    return p
def gangways():
    return [piece('gangway_a', gangway(6.0, 1.55, 0.60, lost=(9,))), piece('gangway_b', gangway(7.0, 1.55, 1.40, cleat=0.50, posts=4, kerb=True))]

def water():
    P = []
    P += banks_inland()                                      # the bank set, on inland water's style (below, by the shaped pieces)
    P.append(piece('edge_bank_stone_a', bank_stone()))
    P.append(piece('edge_bank_stone_short_a', bank_stone(1.25)))
    st_c = [('stone', (-0.34, -0.34, BED), (0.30, 0.30, -0.02), None), ('stone.001', (-0.38, -0.38, -0.04), (0.32, 0.32, 0.03), None)]
    P.append(piece('edge_bank_stone_corner_a', st_c))
    # Stepping stones across a 2.5 cell, along X: flat-topped, tops at -0.05, set from the bed.
    def stepping(lst):
        return [('pxy', 'stone.209', hexa(x, y, w, d), BED, top) for x, y, w, d, top in lst] + \
               [('pxy', 'stone.001', hexa(x, y, w * 0.8, d * 0.8), top - 0.02, top + 0.01) for x, y, w, d, top in lst]   # dressed, lit tops
    P.append(piece('path_stepstones_a', stepping([(-0.95, 0.05, 0.46, 0.40, -0.05), (-0.30, -0.08, 0.42, 0.38, -0.06), (0.32, 0.06, 0.48, 0.40, -0.04), (0.95, -0.04, 0.42, 0.36, -0.05)])))
    P.append(piece('path_stepstones_b', stepping([(-1.00, -0.06, 0.40, 0.36, -0.05), (-0.42, 0.08, 0.46, 0.40, -0.04), (0.12, -0.05, 0.38, 0.34, -0.07), (0.62, 0.10, 0.44, 0.38, -0.05), (1.10, -0.02, 0.30, 0.28, -0.05)])))
    # Timber footbridge over a 2.5 channel (banks at x = +-1.25), along X: plank deck at 0.25 on two
    # beams, piles to the bed at the banks, ramps down to the ground at both ends, handrails.
    tb = [('pxz', 'wood.001', [(-2.5, 0.0), (-2.0, 0.13), (-2.0, 0.25), (-2.5, 0.03)], -0.85, 0.85, 1),
          ('pxz', 'wood.001', [(2.0, 0.13), (2.5, 0.0), (2.5, 0.03), (2.0, 0.25)], -0.85, 0.85, 1),
          ('wood.001', (-2.0, -0.85, 0.13), (2.0, 0.85, 0.25), 'y')]
    for yy in (-0.70, 0.70):
        tb += [('wood', (-2.1, yy - 0.08, 0.0), (2.1, yy + 0.08, 0.13), 'x')]
        for xx in (-1.30, 1.30):
            tb.append(('wood', (xx - 0.08, yy - 0.08, BED), (xx + 0.08, yy + 0.08, 0.13), 'z'))
    for yy in (-0.80, 0.80):                                                   # handrails
        for xx in (-2.0, -0.70, 0.70, 2.0):
            tb.append(('wood', (xx - 0.05, yy - 0.05, 0.25), (xx + 0.05, yy + 0.05, 1.10), 'z'))
        tb += [('wood', (-2.0, yy - 0.04, 1.02), (2.0, yy + 0.04, 1.10), 'x'), ('wood', (-2.0, yy - 0.03, 0.62), (2.0, yy + 0.03, 0.68), 'x')]
    tb += [('beam', 'wood', (-1.30, -0.50), (-0.20, 0.0), 0.08, (-0.74, -0.66)), ('beam', 'wood', (1.30, -0.50), (0.20, 0.0), 0.08, (-0.74, -0.66)),
           ('beam', 'wood', (-1.30, -0.50), (-0.20, 0.0), 0.08, (0.66, 0.74)), ('beam', 'wood', (1.30, -0.50), (0.20, 0.0), 0.08, (0.66, 0.74))]
    P.append(piece('bridge_timber_a', tb))
    # Stone humpback bridge over a 2.5 channel: an arch 2.0 wide (crown 0.20 above the ground,
    # 0.50 above the water), the deck rising to 0.45, low parapets that follow it. Built round the
    # opening in stepped courses (no boolean).
    sb = []
    for sx in (-1, 1):
        lo, hi = sorted((sx * 2.5, sx * 1.0))
        sb.append(('pxz', 'stone', [(lo, BED), (hi, BED), (hi, 0.40), (lo, 0.0)] if sx < 0 else [(lo, BED), (hi, BED), (hi, 0.0), (lo, 0.40)], -1.0, 1.0, 1))   # abutment, its top the ramp
        for x0, x1, z0 in ((0.80, 1.00, 0.0), (0.50, 0.80, 0.12)):          # the arch's stepped haunches
            a, b = sorted((sx * x0, sx * x1)); sb.append(('stone', (a, -1.0, z0), (b, 1.0, 0.43), None))
    sb.append(('stone', (-0.50, -1.0, 0.20), (0.50, 1.0, 0.43), None))     # over the crown
    sb += [('pxz', 'stone.001', [(-2.5, 0.0), (-1.0, 0.40), (-1.0, 0.45), (-2.5, 0.05)], -1.0, 1.0, 1), ('stone.001', (-1.0, -1.0, 0.40), (1.0, 1.0, 0.45), 'x'),
           ('pxz', 'stone.001', [(1.0, 0.40), (2.5, 0.0), (2.5, 0.05), (1.0, 0.45)], -1.0, 1.0, 1)]                  # paved deck
    for y0, y1 in ((-1.16, -0.98), (0.98, 1.16)):                          # parapets
        sb += [('pxz', 'stone', [(-2.3, 0.0), (-1.0, 0.40), (-1.0, 0.80), (-2.3, 0.45)], y0, y1, 1), ('stone', (-1.0, y0, 0.40), (1.0, y1, 0.80), None),
               ('pxz', 'stone', [(1.0, 0.40), (2.3, 0.0), (2.3, 0.45), (1.0, 0.80)], y0, y1, 1),
               ('stone.001', (-2.45, y0 - 0.02, 0.0), (-2.25, y1 + 0.02, 0.58), None), ('stone.001', (2.25, y0 - 0.02, 0.0), (2.45, y1 + 0.02, 0.58), None)]   # end piers
        sb += [('stone.001', (-1.0, y0 - 0.02, 0.80), (1.0, y1 + 0.02, 0.86), 'x')]
    P.append(piece('bridge_stone_a', sb))
    # Dock: spans 2.5 along X out over the water, deck 1.8 wide at 0.20 on joists, one pair of piles
    # at each span's start (the end piece brings the last pair).
    def dock(xs_missing=()):
        d = [('wood', (-1.25, yy - 0.06, 0.04), (1.25, yy + 0.06, 0.12), 'x') for yy in (-0.75, 0.0, 0.75)]
        n = 12
        for k in range(n):
            if k in xs_missing: continue
            x0 = -1.25 + k * 2.5 / n
            d.append(('wood.001', (x0 + 0.01, -0.90, 0.12), (x0 + 2.5 / n - 0.01, 0.90 - (0.12 if k % 5 == 2 else 0.0), 0.20), 'y'))
        for yy in (-0.80, 0.80):
            d.append(('wood', (-1.23, yy - 0.08, BED), (-1.07, yy + 0.08, 0.12), 'z'))
        return d
    P.append(piece('dock_span_a', dock()))
    P.append(piece('dock_span_b', dock(xs_missing=(7,)) + [('wood.001', (0.20, -0.72, 0.05), (0.40, 0.10, 0.11), 'y')]))   # a lost plank, the joist showing
    de = [('wood', (-0.625, yy - 0.06, 0.04), (0.625, yy + 0.06, 0.12), 'x') for yy in (-0.75, 0.0, 0.75)]
    for k in range(6):
        x0 = -0.625 + k * 1.25 / 6
        de.append(('wood.001', (x0 + 0.01, -0.90, 0.12), (x0 + 1.25 / 6 - 0.01, 0.90, 0.20), 'y'))
    for yy in (-0.80, 0.80):                                           # piles at both ends; the outer ones stand up as bollards
        de += [('wood', (-0.60, yy - 0.08, BED), (-0.44, yy + 0.08, 0.12), 'z'), ('pxy', 'wood', octo_(0.53, yy, 0.10), BED, 0.85),
               ('pxy', 'wood', octo_(0.53, yy, 0.12), 0.70, 0.76)]
    for z in (-0.40, -0.18, 0.04):                                     # a ladder down the end
        de.append(('wood', (0.64, -0.25, z), (0.68, 0.25, z + 0.05), 'y'))
    de += [('wood', (0.63, -0.30, BED), (0.69, -0.24, 0.20), 'z'), ('wood', (0.63, 0.24, BED), (0.69, 0.30, 0.20), 'z')]
    P.append(piece('dock_end_a', de))
    # Junction: a square 2.5 platform where a dock turns or branches (an L or a T). Deck at 0.20 like
    # the spans, planks across X on four joists, a rim board round all four sides, a pile at each
    # corner standing up as a bollard, outside the 1.8 deck of any span that leaves a side, so a
    # span can butt on from any side.
    dj = [('wood', (-1.25, yy - 0.06, 0.04), (1.25, yy + 0.06, 0.12), 'x') for yy in (-1.05, -0.35, 0.35, 1.05)]
    for k in range(12):
        x0 = -1.25 + k * 2.5 / 12
        dj.append(('wood.001', (x0 + 0.01, -1.09, 0.12), (x0 + 2.5 / 12 - 0.01, 1.09 - (0.12 if k in (3, 8) else 0.0), 0.20), 'y'))
    for sy in (-1, 1):                                                 # rim boards: a frame that reads the square
        dj.append(('wood', (-1.25, sy * 1.25 - (0.16 if sy > 0 else 0.0), 0.06), (1.25, sy * 1.25 + (0.16 if sy < 0 else 0.0), 0.21), 'x'))
    for sx in (-1, 1):
        dj.append(('wood', (sx * 1.25 - (0.16 if sx > 0 else 0.0), -1.09, 0.06), (sx * 1.25 + (0.16 if sx < 0 else 0.0), 1.09, 0.21), 'y'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 1.13, sy * 1.13
            dj += [('pxy', 'wood', octo_(cx, cy, 0.11), BED, 0.85), ('pxy', 'wood', octo_(cx, cy, 0.13), 0.70, 0.76)]   # bollard and its cap
    P.append(piece('dock_junction_a', dj))
    # Jetty abutment (request dock_abutment_a): the pier's land end in the tall quay; see abutment()
    ab = abutment()
    P.append(piece('dock_abutment_a', ab))
    # Stilt deck: a 2.5 x 2.5 plank platform over the water with its top at town ground (0), so a
    # house's pieces stand on it unchanged. Planks along Y on a rim of joists 0.20 deep (their foot
    # at -0.27, just over the water at -0.30) and two inner joists; a pile at each corner, inside the
    # tile, from the bed; an X brace on each outer face below the rim. The edges are plain, flush
    # with the tile, for a rope rail or a wall. The _edge_ variant is the water side of a deck: a
    # ladder down its -Y face (glTF +Z) and its two piles there standing up as bollards.
    SD_P, SD_J = -0.07, -0.27                                          # plank underside, joist foot
    def stilt_deck(edge=False):
        d = []
        for k in range(12):
            x0 = -1.25 + k * 2.5 / 12
            short = 0.22 if k in (4, 9) else 0.0                       # two short boards break the field
            d.append(('wood.001', (x0 + 0.01, -1.24 + (short if k == 9 else 0.0), SD_P), (x0 + 2.5 / 12 - 0.01, 1.24 - (short if k == 4 else 0.0), 0.0), 'y'))
            if short:
                y0, y1 = ((1.24 - short + 0.02, 1.24) if k == 4 else (-1.24, -1.24 + short - 0.02))
                d.append(('wood.001', (x0 + 0.01, y0, SD_P), (x0 + 2.5 / 12 - 0.01, y1, -0.005), 'y'))
        for sy in (-1, 1):                                             # rim joists along X, flush with the tile
            d.append(('wood', (-1.25, sy * 1.25 - (0.12 if sy > 0 else 0.0), SD_J), (1.25, sy * 1.25 + (0.12 if sy < 0 else 0.0), SD_P), 'x'))
        for sx in (-1, 1):                                             # and along Y
            d.append(('wood', (sx * 1.25 - (0.12 if sx > 0 else 0.0), -1.13, SD_J), (sx * 1.25 + (0.12 if sx < 0 else 0.0), 1.13, SD_P), 'y'))
        for yy in (-0.42, 0.42):                                       # inner joists
            d.append(('wood', (-1.13, yy - 0.06, SD_J + 0.02), (1.13, yy + 0.06, SD_P), 'x'))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = sx * 1.12, sy * 1.12
                top = 0.70 if edge and sy < 0 else SD_P
                d.append(('pxy', 'wood', octo_(cx, cy, 0.11), BED, top))
                if top > 0: d.append(('pxy', 'wood', octo_(cx, cy, 0.13), top - 0.06, top))   # a bollard's cap
        for sy in (-1, 1):                                             # X braces on the faces along X
            y0, y1 = (sy * 1.25 - (0.06 if sy > 0 else 0.0), sy * 1.25 + (0.06 if sy < 0 else 0.0))
            d += [('beam', 'wood', (-1.05, SD_J), (1.05, -0.56), 0.07, (y0, y1)), ('beam', 'wood', (-1.05, -0.56), (1.05, SD_J), 0.07, (y0, y1))]
        for sx in (-1, 1):                                             # and along Y
            x0, x1 = (sx * 1.25 - (0.06 if sx > 0 else 0.0), sx * 1.25 + (0.06 if sx < 0 else 0.0))
            d += [('beam_y', 'wood', (-1.05, SD_J), (1.05, -0.56), 0.07, (x0, x1)), ('beam_y', 'wood', (-1.05, -0.56), (1.05, SD_J), 0.07, (x0, x1))]
        if edge:                                                       # a ladder down the -Y face to a boat
            for z in (-0.46, -0.30, -0.14):
                d.append(('wood', (-0.25, -1.33, z), (0.25, -1.28, z + 0.05), 'x'))
            d += [('wood', (-0.31, -1.34, BED), (-0.24, -1.26, 0.32), 'z'), ('wood', (0.24, -1.34, BED), (0.31, -1.26, 0.32), 'z')]
        return d
    P.append(piece('dock_stilt_deck_a', stilt_deck()))
    P.append(piece('dock_stilt_deck_edge_a', stilt_deck(edge=True)))
    # Road bridge for a river two cells wide (5.0, banks at x = +-2.5), built as 2.5-wide modules
    # laid side by side across a street: two arches 2.0 wide on a central pier, the deck humped to
    # 0.40 and back to 0 at x = +-3.75 where the street tiles carry on. bridge_road_mid_a has no
    # faces to the outside; bridge_road_side_a has the arch faces, a cutwater on the pier and a
    # parapet on its outer side (+Y here, glTF -Z): turn it 180 for the other side of the street.
    def road_bridge(side):
        y0, y1 = -1.25, 1.25
        b = []
        for sx in (-1, 1):
            lo, hi = sorted((sx * 3.75, sx * 2.30))
            b.append(('pxz', 'stone', [(lo, BED), (hi, BED), (hi, 0.30), (lo, 0.0)] if sx < 0 else [(lo, BED), (hi, BED), (hi, 0.0), (lo, 0.30)], y0, y1, 1))   # abutments
            for x0_, x1_, z0_ in ((2.10, 2.30, 0.0), (1.80, 2.10, 0.12)):   # haunches of the outer arch springing
                a, c = sorted((sx * x0_, sx * x1_)); b.append(('stone', (a, y0, z0_), (c, y1, 0.36), None))
            for x0_, x1_, z0_ in ((0.30, 0.50, 0.0), (0.50, 0.80, 0.12)):   # haunches over the pier
                a, c = sorted((sx * x0_, sx * x1_)); b.append(('stone', (a, y0, z0_), (c, y1, 0.36), None))
            a, c = sorted((sx * 0.80, sx * 1.80)); b.append(('stone', (a, y0, 0.22), (c, y1, 0.36), None))   # over each crown
        b.append(('stone', (-0.30, y0, BED), (0.30, y1, 0.36), None))                                    # the pier
        b += [('pxz', 'stone.201', [(-3.75, 0.0), (-1.50, 0.40), (-1.50, 0.34), (-3.75, -0.06)], y0, y1, 1),     # cobbled deck, humped
              ('stone.201', (-1.50, y0, 0.34), (1.50, y1, 0.40), None),
              ('pxz', 'stone.201', [(1.50, 0.40), (3.75, 0.0), (3.75, -0.06), (1.50, 0.34)], y0, y1, 1)]
        if side:
            yo = y1
            b += [('pxz', 'stone', [(-3.6, 0.0), (-1.5, 0.40), (-1.5, 0.95), (-3.6, 0.55)], yo - 0.30, yo, 1), ('stone', (-1.5, yo - 0.30, 0.36), (1.5, yo, 0.95), None),
                  ('pxz', 'stone', [(1.5, 0.40), (3.6, 0.0), (3.6, 0.55), (1.5, 0.95)], yo - 0.30, yo, 1),
                  ('stone.001', (-1.5, yo - 0.33, 0.95), (1.5, yo + 0.03, 1.02), 'x'),
                  ('stone.001', (-3.85, yo - 0.33, -0.10), (-3.55, yo + 0.05, 0.75), 'z'), ('stone.001', (3.55, yo - 0.33, -0.10), (3.85, yo + 0.05, 0.75), 'z')]   # end piers
            # cutwater: a pointed nose on the pier, upstream and down (both faces of the module)
            b += [('pxy', 'stone.001', [(-0.30, yo), (0.30, yo), (0.0, yo + 0.45)], BED, 0.10), ('pxy', 'stone.001', [(-0.22, yo), (0.22, yo), (0.0, yo + 0.34)], 0.10, 0.36)]
            # voussoir rings round both arches on the outer face
            for sx in (-1, 1):
                for x0_, x1_, z0_, z1_ in ((2.30, 2.42, -0.30, 0.0), (2.10, 2.42, 0.0, 0.12), (1.80, 2.22, 0.12, 0.26), (0.80, 1.90, 0.22, 0.30),
                                           (0.30, 0.18, -0.30, 0.0), (0.50, 0.18, 0.0, 0.12), (0.80, 0.38, 0.12, 0.26)):
                    a, c = sorted((sx * x0_, sx * x1_)); b.append(('stone.001', (a, yo - 0.02, z0_), (c, yo + 0.03, z1_), None))
        return b
    P.append(piece('bridge_road_mid_a', road_bridge(False)))
    P.append(piece('bridge_road_side_a', road_bridge(True)))
    # Mill race: a straight timber-lined channel 5.0 long along X, 1.2 wide inside, plank walls on
    # posts from the bed to the bank tops at 0.10, plank walks either side, a sluice at the upstream
    # end (-X). The water region covers the channel (x +-2.5, z +-0.6). water_edge: where a wheel goes.
    mr = [('wood.001', (-2.5, -0.62, BED), (2.5, 0.62, BED + 0.04), 'x')]                        # bed boards
    for sy in (-1, 1):
        a, b = sorted((sy * 0.60, sy * 0.70)); w0, w1 = sorted((sy * 0.70, sy * 1.30))
        mr += [('wood.001', (-2.5, a, BED), (2.5, b, 0.10), 'x'),                                   # plank lining
               ('wood.001', (-2.5, w0, 0.02), (2.5, w1, 0.10), 'y')]                                 # walk on the bank top
        for x in (-2.45, -1.25, 0.0, 1.25, 2.45):
            p0, p1 = sorted((sy * 0.70, sy * 0.84)); mr.append(('wood', (x - 0.06, p0, BED), (x + 0.06, p1, 0.18), 'z'))
    mr += [('wood', (-2.50, -0.84, 0.10), (-2.38, 0.84, 1.10), 'z'), ('wood', (-2.50, -0.84, 1.10), (-2.38, 0.84, 1.22), 'y')]   # sluice frame
    mr += [('wood', (-2.48, -0.80, 0.10), (-2.40, -0.68, 1.10), 'z'), ('wood', (-2.48, 0.68, 0.10), (-2.40, 0.80, 1.10), 'z'),
           ('wood.001', (-2.47, -0.60, -0.10), (-2.41, 0.60, 0.40), 'y'), ('steel', (-2.47, -0.05, 0.40), (-2.41, 0.05, 1.10), 'z')]  # the gate, raised, on its rod
    P.append(piece('edge_millrace_a', mr))
    # Weir across a river 5.0 wide (banks at x = +-2.5), flow along +Z (Blender -Y): a dressed crest
    # 8 cm above inland water (WSI), foam spilling over it and broken foam below; abutments on both banks.
    wr = [('stone.001', (-2.62, -0.30, BED), (2.62, 0.30, WSI + 0.08), 'x'), ('stone', (-2.62, -1.0, BED), (2.62, -0.30, WSI - 0.10), None)]
    for sx in (-1, 1):
        a, b = sorted((sx * 2.45, sx * 2.95)); wr.append(('stone.001', (a, -1.2, BED), (b, 0.6, 0.12), None))
    wr += [('bone.201', (-2.45, -0.62, WSI + 0.004), (2.45, -0.30, WSI + 0.012), None)]        # the spill, foam
    for x, y, w, d in ((-1.9, -0.85, 0.6, 0.14), (-0.8, -0.95, 0.9, 0.12), (0.4, -0.82, 0.7, 0.14), (1.6, -0.98, 0.6, 0.12), (-1.2, -1.25, 0.4, 0.10), (0.9, -1.30, 0.5, 0.10)):
        wr.append(('pxy', 'bone.201', hexa(x, y, w, d), WSI - 0.02, WSI + 0.006))                 # broken foam below
    P.append(piece('edge_weir_a', wr))
    # Quay wall: dressed stone from the bed to the paving, a coping 8 cm over the water; the water
    # on +Z (Blender -Y) as with banks. b: a bollard and an iron ring; an iron ladder down.
    def quay(extra=(), L=2.5):
        h = L / 2
        return [('stone.001', (-h, -0.02, BED), (h, 0.40, -0.02), 'x'), ('stone.001', (-h, -0.08, -0.02), (h, 0.40, 0.06), 'x')] + list(extra)
    P.append(piece('edge_quay_a', quay()))
    P.append(piece('edge_quay_b', quay([('pxy', 'stone.001', octo_(0.6, 0.22, 0.12), 0.06, 0.48), ('pxy', 'stone.001', octo_(0.6, 0.22, 0.15), 0.40, 0.46),
                                         ('steel', (-0.30, -0.06, -0.20), (-0.18, -0.03, -0.08), None),
                                         ('steel', (-0.80, -0.10, BED), (-0.77, -0.06, 0.06), 'z'), ('steel', (-0.53, -0.10, BED), (-0.50, -0.06, 0.06), 'z')]
                                        + [('steel', (-0.80, -0.10, z), (-0.50, -0.07, z + 0.03), 'x') for z in (-0.45, -0.30, -0.15)])))
    P.append(piece('edge_quay_short_a', quay(L=1.25)))
    P.append(piece('edge_quay_corner_a', [('stone.001', (-0.42, -0.42, BED), (0.02, 0.02, -0.02), None), ('stone.001', (-0.42, -0.42, -0.02), (0.08, 0.08, 0.06), None)]))
    # Water steps down the quay face: four steps out over the water (along +X), on a quay span's origin.
    qs = []
    for k, top in enumerate((-0.12, -0.27, -0.42, -0.57)):
        qs.append(('stone.001', (-1.25 + 0.6 * k, -1.0, BED), (1.25, -0.02, top), 'x'))
    qs += [('stone.001', (-1.25, -1.16, BED), (-0.65, -1.0, 0.06), None), ('stone.001', (-0.65, -1.16, BED), (1.25, -1.0, -0.20), None)]   # outer side wall
    P.append(piece('step_quay_a', quay() + qs))
    # Covered timber bridge for a lane over a river 5.0 wide: deck at 0.30 with ramps, piles at both
    # banks and mid-stream, a framed and boarded side to 1.0 open above, a tile roof ridged along X.
    cb = [('pxz', 'wood.001', [(-3.75, 0.0), (-3.0, 0.24), (-3.0, 0.30), (-3.75, 0.03)], -1.2, 1.2, 1), ('wood.001', (-3.0, -1.2, 0.20), (3.0, 1.2, 0.30), 'y'),
          ('pxz', 'wood.001', [(3.0, 0.24), (3.75, 0.0), (3.75, 0.03), (3.0, 0.30)], -1.2, 1.2, 1)]
    for yy in (-1.05, 1.05):
        cb.append(('wood', (-3.2, yy - 0.10, 0.06), (3.2, yy + 0.10, 0.20), 'x'))
        for xx in (-2.5, 0.0, 2.5): cb.append(('wood', (xx - 0.10, yy - 0.10, BED), (xx + 0.10, yy + 0.10, 0.20), 'z'))
    for sy in (-1, 1):
        a, b = sorted((sy * 1.10, sy * 1.22))
        for xx in (-3.0, -1.5, 0.0, 1.5, 3.0): cb.append(('wood', (xx - 0.08, a, 0.30), (xx + 0.08, b, 2.30), 'z'))
        cb += [('wood.001', (-3.0, a, 0.30), (3.0, b, 1.00), 'z'), ('wood', (-3.1, a - 0.02, 0.98), (3.1, b + 0.02, 1.08), 'x'), ('wood', (-3.1, a - 0.02, 2.22), (3.1, b + 0.02, 2.34), 'x')]
        cb += [('beam', 'wood', (-3.0, 1.08), (-1.5, 2.22), 0.10, (a, b)), ('beam', 'wood', (3.0, 1.08), (1.5, 2.22), 0.10, (a, b))]
    cb.append(('ext', 'roof', [(-1.65, 2.34), (1.65, 2.34), (0.0, 3.35)], -3.4, 3.4, 4))
    P.append(piece('bridge_covered_a', cb))
    # Boats, moored: hulls float with their bottoms in the water (surface -0.30), long axis along X.
    # The rowing boat: a pointed hull, open (a floor at -0.22 inside thin gunwale planks), two
    # thwarts, oars shipped along the thwarts. The punt: a flat box hull, a pole lying in it.
    HULL = [(-1.20, 0.0), (-0.90, -0.40), (0.55, -0.50), (1.00, -0.30), (1.18, 0.0), (1.00, 0.30), (0.55, 0.50), (-0.90, 0.40)]
    rb = [('pxy', 'wood.001', HULL, -0.48, -0.22)]
    n = len(HULL)
    for k in range(n):   # gunwale: a thin plank wall along each side of the hull outline, leaning nothing
        (ax, ay), (bx, by) = HULL[k], HULL[(k + 1) % n]
        cx_, cy_ = (ax + bx) / 2, (ay + by) / 2
        ix_, iy_ = -cx_ * 0.08, -cy_ * 0.16                     # a little inward, toward the centre
        rb.append(('pxy', 'wood', [(ax, ay), (bx, by), (bx + ix_, by + iy_), (ax + ix_, ay + iy_)], -0.23, -0.04))
    rb += [('wood', (-0.45, -0.42, -0.16), (-0.27, 0.42, -0.12), 'y'), ('wood', (0.30, -0.44, -0.16), (0.48, 0.44, -0.12), 'y'),
           ('wood', (-0.90, -0.12, -0.13), (0.90, -0.08, -0.10), 'x'), ('wood', (-0.85, 0.08, -0.13), (0.95, 0.12, -0.10), 'x')]
    P.append(piece('dock_boat_row_a', rb))
    pt = [('wood.001', (-1.50, -0.45, -0.46), (1.50, 0.45, -0.24), 'x'),
          ('wood', (-1.50, -0.45, -0.25), (1.50, -0.38, -0.08), 'x'), ('wood', (-1.50, 0.38, -0.25), (1.50, 0.45, -0.08), 'x'),
          ('wood', (-1.50, -0.38, -0.25), (-1.42, 0.38, -0.08), 'y'), ('wood', (1.42, -0.38, -0.25), (1.50, 0.38, -0.08), 'y'),
          ('wood', (-1.70, -0.03, -0.20), (1.30, 0.03, -0.16), 'x')]
    P.append(piece('dock_punt_a', pt))
    P.append(piece('dock_post_a', [('pxy', 'wood', octo_(0, 0, 0.11), BED, 1.0), ('pxy', 'wood', octo_(0, 0, 0.13), 0.80, 0.86), ('pxy', 'steel', octo_(0, 0, 0.125), 0.50, 0.54)]))
    P.append(piece('dock_rail_rope_a', rr_post(RR_X0) + rr_swag(RR_X0 + RR_P / 2, 1.25)))
    P += dolphins()
    P.append(piece('dock_rail_rope_end_a', rr_post(RR_P / 2, tail=True)))
    return P

# Mooring dolphin (request dock_dolphin_a): four timber piles driven together off the quay
# or pier head, lashed round with rope at the top and halfway, weed at the waterline. The tallest pile
# takes a mooring line's eye over its head; the line runs off +X, sagging to the water, toward a ship.
# b: a single pile, leaning, an iron ring stapled to its face and a rope wrap under its head.
DD_TOP = 2.00                                    # the tallest pile's head, 2.6 over the bed
DD_PILES = [(-0.17, -0.17, 0.15, 1.78), (0.17, -0.17, 0.15, 1.86), (-0.17, 0.17, 0.15, 1.70), (0.17, 0.17, 0.16, DD_TOP)]
def dd_band(cx, cy, r0, r1, z0, z1, mat='bone.209', n=12):
    """A hollow ring round (cx, cy): rope wrapped round the whole cluster."""
    out = []
    for k in range(n):
        a0, a1 = 2 * math.pi * (k + 0.5) / n, 2 * math.pi * (k + 1.5) / n
        out.append(('pxy', mat, [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
                                 (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))], z0, z1))
    return out
def dd_rope(pts, w, y, mat='bone.209'):
    """A rope along a polyline in the x-z plane, w thick, its quads offset along each segment's normal."""
    out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az); nx, nz = -(bz - az) / L * w / 2, (bx - ax) / L * w / 2
        out.append(('pxz', mat, [(ax - nx, az - nz), (bx - nx, bz - nz), (bx + nx, bz + nz), (ax + nx, az + nz)], y - w / 2, y + w / 2))
    return out
def dolphins():
    a = []
    for x, y, r, top in DD_PILES:
        a += [('pxy', 'wood', octo_(x, y, r), BED - 0.04, top - 0.05), ('pxy', 'wood', octo_(x, y, r * 0.78), top - 0.05, top),   # a weathered, rounded head
              ('pxy', 'pine', octo_(x, y, r + 0.02), WS - 0.10, WS + 0.10 + 0.06 * ((x + y) > 0))]                           # weed at the water
    a += dd_band(0, 0, 0.30, 0.40, 1.44, 1.54) + dd_band(0, 0, 0.30, 0.39, 0.64, 0.72)   # the lashings
    ex, ey = DD_PILES[3][0], DD_PILES[3][1]
    a += dd_band(ex, ey, 0.14, 0.21, DD_TOP - 0.22, DD_TOP - 0.13)                     # the mooring line's eye over the tall pile's head
    n, x0, z0, x1, z1, sag = 12, ex + 0.20, DD_TOP - 0.18, 1.45, WS + 0.03, 0.55
    line = [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n - 4 * sag * (k / n) * (1 - k / n)) for k in range(n + 1)]
    a += dd_rope(line, 0.07, ey)
    b = [('beam', 'wood', (0.0, BED - 0.04), (0.30, 1.50), 0.24, (-0.12, 0.12)),
         ('beam', 'pine', (0.30 * (WS - 0.10 - BED) / 2.14, WS - 0.10), (0.30 * (WS + 0.12 - BED) / 2.14, WS + 0.12), 0.29, (-0.145, 0.145))]   # weed at the water
    xz = lambda z: 0.30 * (z - BED + 0.04) / 2.14
    b.append(('beam', 'wood', (xz(1.50), 1.50), (xz(1.56), 1.56), 0.17, (-0.085, 0.085)))                          # a weathered head
    b.append(('beam', 'bone.209', (xz(1.20), 1.20), (xz(1.32), 1.32), 0.30, (-0.15, 0.15)))                         # a rope wrap under it
    # an iron ring stapled to the -Y face (toward the camera), hanging
    rx, rz, ri, ro, fy = xz(0.80), 0.68, 0.085, 0.13, -0.12
    b.append(('steel', (rx - 0.05, fy - 0.04, rz + 0.07), (rx + 0.05, fy + 0.01, rz + 0.14), None))
    for k in range(10):
        t0, t1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        b.append(('pxz', 'steel', [(rx + r * math.sin(t), rz - r * math.cos(t)) for r, t in ((ri, t0), (ro, t0), (ro, t1), (ri, t1))], fy - 0.045, fy - 0.010))
    return [piece('dock_dolphin_a', a), piece('dock_dolphin_b', b)]

# ================================================================ sea shore (request edge_shore_a)
# A beach meeting the sea, as an edge with the sea on -Y (glTF +Z) like a bank's water. Unlike a
# bank it lies wholly on the sea cell, 1.5 out from the edge line, so a sand tile (or a path tile's
# height over the lawn) meets it flush at y = 0, z = 0. The sea surface is 0.30 down, and the beach
# takes that drop over 1.2, under 15 degrees: a steeper face hides from the land side under the 32
# degree camera, and reads as an earth bank from the sea side. Bands: dry sand with a wrack line of
# weed, wet sand with ripple marks, a ragged foam line at the waterline (y -1.20), then a band of
# lighter shallow water over the sand to the piece's end, over the renderer's darker sea.
# Every band is a function of y only (SHORE), so corner_in turns the same profile round the tip.
SHORE = [(0.0, 0.0), (-0.20, 0.0), (-1.20, -0.31), (-1.50, -0.42)]   # the dry band flat, so it meets a sand tile with no crease
WL = -1.20                      # the waterline
def shore_z(y):
    for (y0, z0), (y1, z1) in zip(SHORE, SHORE[1:]):
        if y1 <= y <= y0: return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return SHORE[0][1] if y > SHORE[0][0] else SHORE[-1][1]
SH_Z, FOAM_Z = WS + 0.006, WS + 0.014     # over the renderer's water, as the weir's foam is
FOAM = [(-1.25, 0.00, 0.12), (-0.95, 0.03, 0.09), (-0.60, -0.01, 0.14), (-0.20, 0.02, 0.09), (0.15, -0.02, 0.12), (0.55, 0.01, 0.08), (0.90, -0.01, 0.13)]
def foam_line():
    """The waterline's foam: short runs, each its own reach and width, stepping along X; both ends on the line so runs join."""
    out = []
    for i, (x0, dy, d) in enumerate(FOAM):
        x1 = FOAM[i + 1][0] if i + 1 < len(FOAM) else 1.25
        out.append(('bone.201', (x0, WL + dy - d / 2, SH_Z), (x1, WL + dy + d / 2, FOAM_Z), None))
    return out + [('pxy', 'bone.201', hexa(x, y, w, 0.07), SH_Z, FOAM_Z) for x, y, w in ((-0.70, -1.38, 0.40), (0.35, -1.42, 0.50), (0.98, -1.36, 0.30))]   # a broken second line
def wrack(lst):
    """Weed left at the high-tide line: (x, y, w) dark strands lying on the sand."""
    return [('pxy', 'pine', hexa(x, y, w, 0.07), shore_z(y) - 0.02, shore_z(y) + 0.012) for x, y, w in lst]
def shore_run(extra=(), L=2.5):
    h = L / 2
    return [('ext', 'dirt.205', SHORE[:2] + [(-0.20, -0.12), (0.0, -0.12)], -h, h, 3),
            ('ext', 'dirt.206', SHORE[1:] + [(-1.50, BED), (-0.20, BED)], -h, h, 3),
            ('steel.201', (-h, -1.50, SH_Z - 0.004), (h, WL + 0.06, SH_Z), None)] + foam_line() + list(extra)
def sector(mat, r0, r1, a0, a1, z0, z1, th=0.06):
    """A slab over one ring sector round the origin, top z0 at r0 and z1 at r1 (planar: z on r only)."""
    p = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
    top = [p(r0, a0, z0), p(r1, a0, z1), p(r1, a1, z1)] + ([] if r0 == 0 else [p(r0, a1, z0)])
    return ('slab', mat, top, th, 3)
def arc(mat, r0, r1, a0, a1, z0, z1):
    """A flat ring sector, a prism from z0 to z1 (foam, shallows)."""
    p = lambda r, a: (r * math.cos(a), r * math.sin(a))
    return ('pxy', mat, [p(r0, a0), p(r1, a0), p(r1, a1), p(r0, a1)], z0, z1)
def shore():
    P = []
    P.append(piece('edge_shore_a', shore_run(wrack([(-0.85, -0.24, 0.34), (-0.30, -0.20, 0.20), (0.40, -0.26, 0.40), (1.00, -0.22, 0.22)]))))
    # A beach of any width: dry sand as a ground tile, the shore's dry band at the same height.
    P.append(piece('ground_sand_tile_a', tile('dirt.205')))
    # outer corner (legs -X, -Y; the sea a bay): the runs cross in the bay with square contours and
    # their foam lines meet in an L at (-1.2, -1.2); this rounds that meeting with a foam knot and
    # lays wrack where the high-tide lines cross.
    co = [('pxy', 'bone.201', hexa(WL + 0.02, WL + 0.02, 0.26, 0.22), SH_Z, FOAM_Z + 0.002)] + wrack([(-0.30, -0.26, 0.24), (-0.22, -0.40, 0.20)])
    P.append(piece('edge_shore_corner_out_a', co))
    # inner corner (legs +X, +Y; a spit into the sea): the runs leave the tip's quadrant (-X, -Y)
    # open; it gets the profile turned through it, the foam and shallows bent round.
    tip, n = [], 8
    for k in range(n):
        a0, a1 = math.pi + math.pi / 2 * k / n, math.pi + math.pi / 2 * (k + 1) / n
        tip += [sector('dirt.205', 0.0, 0.20, a0, a1, shore_z(0), shore_z(-0.20)), sector('dirt.206', 0.20, 1.20, a0, a1, shore_z(-0.20), shore_z(-1.20)),
                sector('dirt.206', 1.20, 1.50, a0, a1, shore_z(-1.20), shore_z(-1.50)),
                arc('steel.201', 1.14, 1.50, a0, a1, SH_Z - 0.004, SH_Z),
                arc('bone.201', 1.14 + 0.02 * (k % 3), 1.26 - 0.02 * (k % 2), a0, a1, SH_Z, FOAM_Z)]
    tip += wrack([(-0.17, -0.17, 0.20)])
    P.append(piece('edge_shore_corner_in_a', tip))
    return P

# ================================================================ curved and ragged banks (request edge_bank_curve_out_a, water-study)
# edge_bank_a's profile swept along a path instead of extruded along X, so a pond or a stream can
# have an organic outline. The path is a list of samples (x, y, nx, ny): a point on the edge line
# and the unit normal toward the lawn. Each profile segment between two samples is a planar slab
# (an isosceles trapezoid on an arc, a parallelogram on a run whose normal stays +Y), the earth
# body under the face a prism from the bed. Same lip height, face and materials as edge_bank_a.
BANK_LIP = [((-0.06, -0.03), (0.0, -0.01), 0.08), ((0.0, -0.01), (0.30, -0.115), 0.03)]     # the lawn's lip (grass.202)
BANK_FACE = [((-0.40, -0.48), (-0.06, -0.04), 0.12), ((-0.06, -0.04), (0.02, -0.03), 0.06)]  # the earth face (dirt.204)
def bank_sweep(path):
    at = lambda s, y, z: (s[0] + s[2] * y, s[1] + s[3] * y, z)
    out = []
    for s0, s1 in zip(path, path[1:]):
        for mat, segs in (('dirt.204', BANK_FACE), ('grass.202', BANK_LIP)):
            for (ya, za), (yb, zb), th in segs:
                out.append(('slab', mat, [at(s0, ya, za), at(s1, ya, za), at(s1, yb, zb), at(s0, yb, zb)], th, 3))
        out.append(('pxy', 'dirt.204', [at(s0, -0.40, 0)[:2], at(s1, -0.40, 0)[:2], at(s1, -0.04, 0)[:2], at(s0, -0.04, 0)[:2]], BED, -0.46))
    return out
def arc_path(cx, cy, r, a0, a1, inward=False, n=12):
    """An edge line on a circle round (cx, cy): the lawn outside it, or inside it with inward."""
    out = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s = math.cos(a), math.sin(a)
        out.append((cx + r * c, cy + r * s, -c if inward else c, -s if inward else s))
    return out
def on_arc(cx, cy, r, a): return (cx + r * math.cos(a), cy + r * math.sin(a))
def ragged_e(x):
    """The ragged run's edge line, off the tile line: a spit into the water (-Y) left of centre, a
    bite into the lawn right of it, a small wobble; 0 and level at both ends so it joins edge_bank_a."""
    w = lambda c, h: math.cos(math.pi / 2 * min(1.0, abs(x - c) / h)) ** 2
    return -0.30 * w(-0.50, 0.50) + 0.24 * w(0.62, 0.38) + 0.04 * math.sin(math.pi * (x + 1.25) / 2.5) * math.sin(5.0 * x)
def curved_banks():
    """edge_bank_curve_out_a, edge_bank_curve_in_a, edge_bank_ragged_a: built with the bank set (banks_inland)."""
    return []

# ================================================================ rock pool (request tide_pool_a)
# A rock pool on the shore, 2.5 x 2.0, 0.5 high at most: a low shelf of wet rock, a ring of
# boulders round a still pool (the water held 0.10 up on the shelf, on the steel ramp like a
# puddle, so it takes the sky and isn't the renderer's sea), weed draped over the inner rims and
# floating in the water, and a crab pot sunk in the pool (a wicker hump with dark hoops just out of the water), its rope trailing in over the rim from a
# stake on the sand, a cork float on the water. Boulders are wet and dark below (stone.212), the
# crowns a dry grey (stone.209), so the ring reads as rock and the pool as a hole in it.
TP_WATER = 0.10
def wet_boulder(x, y, r, z1, seed, ry=None):
    b = boulder(x, y, r, -0.04, z1, seed, ry, 'stone.212')
    return [b[0], ('slab', 'stone.209', b[1][2], b[1][3], 0)]
def rope(pts, w=0.07, th=0.035):
    """A rope lying along a polyline of (x, y, z) points (its top): one slab per segment, w wide."""
    out = []
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
        out.append(('slab', 'bone.209', [(x0 + nx, y0 + ny, z0), (x1 + nx, y1 + ny, z1), (x1 - nx, y1 - ny, z1), (x0 - nx, y0 - ny, z0)], th, 0))
    return out
def tide_pool(ring, water_poly, weed, rope_pts, pot, float_at, stake):
    p = [lump(0.0, 0.0, 1.18, 0.92, -0.06, 0.04, 611, 'stone.212', 12),                 # the shelf
         ('pxy', 'steel', water_poly, 0.02, TP_WATER)]                                   # the still water
    for k, (x, y, r, z1) in enumerate(ring):
        p += wet_boulder(x, y, r, z1, 620 + 7 * k)
    p += [('pxy', 'pine', hexa(x, y, w, d), z - 0.02, z + 0.014) for x, y, z, w, d in weed]
    px, py, pl = pot                                                                     # creel on its side along X, its hump just out of the water
    half = [(0.16 * math.cos(math.pi * k / 6), TP_WATER - 0.11 + 0.16 * math.sin(math.pi * k / 6)) for k in range(7)]
    p.append(('ext', 'wood', [(py + yy, z) for yy, z in half], px - pl / 2, px + pl / 2, None))
    for xh in (px - pl / 2 + 0.04, px - 0.03, px + pl / 2 - 0.10):                     # three dark hoops
        p.append(('ext', 'ink', [(py + 1.10 * yy, TP_WATER - 0.11 + 1.10 * (z - TP_WATER + 0.11)) for yy, z in half], xh, xh + 0.065, None))
    p += rope(rope_pts)
    fx, fy = float_at
    p.append(('pxy', 'red.001', octo_(fx, fy, 0.075), TP_WATER - 0.02, TP_WATER + 0.05))
    sx, sy = stake
    p.append(('wood', (sx - 0.04, sy - 0.04, -0.04), (sx + 0.04, sy + 0.04, 0.22), 'z'))
    return p
def tide_pools():
    # low and uneven: the tallest (0.46) on the far corner, the rest 0.14-0.32 so the water shows from every yaw
    ring = [(-0.80, 0.50, 0.36, 0.46), (-1.00, 0.02, 0.24, 0.24), (-0.25, 0.76, 0.24, 0.22), (0.30, 0.74, 0.30, 0.30), (0.86, 0.44, 0.22, 0.18),
            (1.02, -0.05, 0.26, 0.28), (0.66, -0.66, 0.30, 0.20), (0.05, -0.76, 0.22, 0.16), (-0.45, -0.70, 0.28, 0.22), (-0.95, -0.46, 0.16, 0.14),
            (0.62, 0.70, 0.14, 0.14), (-0.70, -0.10, 0.12, 0.12)]
    water_poly = [(-0.78, 0.04), (-0.60, -0.40), (0.05, -0.54), (0.62, -0.38), (0.84, 0.06), (0.58, 0.48), (-0.05, 0.56), (-0.58, 0.40)]
    weed = [(-0.55, 0.30, 0.10, 0.18, 0.24), (0.40, 0.46, 0.10, 0.26, 0.12), (0.72, -0.30, 0.10, 0.14, 0.22), (0.00, -0.52, 0.10, 0.30, 0.10),   # floating at the rim
            (-0.82, 0.54, 0.44, 0.30, 0.18), (0.30, 0.72, 0.28, 0.30, 0.16), (1.00, -0.02, 0.26, 0.20, 0.18),                                     # over the crowns
            (0.62, -0.68, 0.18, 0.30, 0.16), (-1.08, -0.02, 0.22, 0.12, 0.20)]
    rope_pts = [(-1.22, -0.92, 0.02), (-0.80, -0.86, 0.04), (-0.52, -0.74, 0.22), (-0.38, -0.60, 0.20), (-0.30, -0.42, TP_WATER + 0.01), (-0.24, -0.12, TP_WATER + 0.01)]
    return [piece('tide_pool_a', tide_pool(ring, water_poly, weed, rope_pts, (-0.08, 0.02, 0.50), (0.36, 0.18), (-1.20, -0.92)))]

# ================================================================ heath pool (request pool_drystone_a)
# A sheep-wash or spring tank on the heath, 3.5 x 2.5 over all: a rectangle of unmortared granite
# fieldstone walls (the lines family's dry-stone drawing, so it reads as the field walls' stone) 0.34
# thick, the body to 0.30 and rounded top stones to 0.40-0.50, a turf bank leaning on the outside so the
# walls stand only a course or two above the turf and the pool reads as let into the ground. Dark still
# water fills the tank 0.08 up (it can't go below the terrain, so it is held up like tide_pool_a's):
# peaty, on the ink ramp, with a few sky glints on the steel so it reads as water. At the west end (-X) the top stones stop for a flat threshold
# slab, and two stone steps go down inside to the water. Heather and tufts crowd the bank.
PD_DS = 'stone.218'
MATS[PD_DS] = 'lines/drystone'                                          # the dry-stone field wall's fieldstone, reused
PD_X, PD_Y, PD_T = 1.55, 1.05, 0.34                                    # the walls' outer half-sizes and thickness
PD_BODY, PD_WATER = 0.30, 0.08
def pd_stone(cx, cy, z, w, d, h, turn=0.0):
    """A rounded fieldstone lying at z (as lines' rstone): a chamfered block and a smaller cap on it."""
    c_, s_ = math.cos(turn), math.sin(turn)
    def rot_(pts): return [(cx + x * c_ - y * s_, cy + x * s_ + y * c_) for x, y in pts]
    lo = [(x - w / 2, y - d / 2) for x, y in chamfer(0, 0, w, d, min(w, d) * 0.30)]
    hi = [(x - w / 2, y - d / 2) for x, y in chamfer(0.04, 0.035, w - 0.04, d - 0.035, min(w, d) * 0.28)]
    return [('pxy', PD_DS, rot_(lo), z, z + h * 0.66), ('pxy', PD_DS, rot_(hi), z + h * 0.66 - 0.005, z + h)]
def pd_run(a, b, fixed, along_x, lens, tops, seed):
    """Top stones along one wall's middle line from a to b."""
    p, t, k = [], a, seed
    for l, top in zip(lens, tops):
        if t + l > b + 0.01: l = b - t
        if l < 0.12: break
        m = t + l / 2; n = 0.012 * ((k % 3) - 1)
        cx, cy = (m, fixed + n) if along_x else (fixed + n, m)
        p += pd_stone(cx, cy, PD_BODY - 0.02, l - 0.02, PD_T - 0.04 - 0.02 * (k % 2), top - PD_BODY + 0.02, (0.0 if along_x else math.pi / 2) + 0.04 * ((k % 3) - 1))
        t += l; k += 1
    return p
def pool_drystone():
    X, Y, T, ym = PD_X, PD_Y, PD_T, PD_Y - PD_T / 2
    p = [(PD_DS, (-X, -Y, -0.04), (X, -Y + T, PD_BODY), None), (PD_DS, (-X, Y - T, -0.04), (X, Y, PD_BODY), None),             # long walls (along X)
         (PD_DS, (-X, -Y + T, -0.04), (-X + T, Y - T, PD_BODY), None), (PD_DS, (X - T, -Y + T, -0.04), (X, Y - T, PD_BODY), None),
         ('ink.201', (-X + T, -Y + T, -0.02), (X - T, Y - T, PD_WATER), None)]                                                  # the still water, peat-dark
    xi, yi = X - T, Y - T
    p += [('pxy', 'steel', [(x0, y0), (x1, y0 + 0.02), (x1 - 0.04, y0 + 0.07), (x0 + 0.05, y0 + 0.05)], PD_WATER - 0.01, PD_WATER + 0.004)
          for x0, x1, y0 in ((-0.40, 0.55, 0.30), (0.20, 0.95, -0.25), (-0.15, 0.20, -0.05))]                                  # the sky caught in it
    # top stones: corners first, then the runs between them; the west wall leaves a gap for the threshold
    for sx in (-1, 1):
        for sy in (-1, 1):
            p += pd_stone(sx * (X - T / 2), sy * ym, PD_BODY - 0.02, T + 0.02, T + 0.02, (0.50 if sx * sy > 0 else 0.46) - PD_BODY + 0.02, 0.10 * sx * sy)
    lens = [0.38, 0.30, 0.42, 0.34, 0.28, 0.40, 0.32, 0.36, 0.30]
    p += pd_run(-X + T + 0.01, X - T - 0.01, -ym, True, lens, [0.44, 0.41, 0.46, 0.42, 0.45, 0.40, 0.44, 0.47, 0.42], 0)
    p += pd_run(-X + T + 0.01, X - T - 0.01, ym, True, lens[3:] + lens[:3], [0.42, 0.46, 0.41, 0.44, 0.48, 0.42, 0.45, 0.41, 0.44], 1)
    p += pd_run(-Y + T + 0.01, Y - T - 0.01, X - T / 2, False, [0.36, 0.30, 0.38], [0.43, 0.47, 0.42], 2)
    p += pd_run(-Y + T + 0.01, -0.36, -X + T / 2, False, [0.34], [0.44], 3) + pd_run(0.36, Y - T - 0.01, -X + T / 2, False, [0.34], [0.45], 4)
    # the threshold and the steps down at the west end
    p += [block(-X + T / 2, 0.0, PD_BODY + 0.04, T + 0.06, 0.70, 0.08, 0.03, mat='stone.209'),
          block(-xi + 0.17, 0.0, 0.21, 0.34, 0.66, 0.22, -0.04, mat='stone.209'),
          block(-xi + 0.46, 0.02, 0.12, 0.26, 0.60, 0.14, 0.05, mat='stone.212')]
    p += [('pxy', 'pine', hexa(-xi + 0.52, -0.18, 0.14, 0.10), 0.10, 0.125)]                                                 # slime on the low step
    # the turf bank against the outside: up to 0.24 at the wall, out to the footprint's edge
    p += [('ext', 'grass.202', [(-Y - 0.20 + 0.0, -0.02), (-Y, -0.02), (-Y, 0.24), (-Y - 0.05, 0.24)], -X - 0.20, X + 0.20, 4),
          ('ext', 'grass.202', [(Y, -0.02), (Y + 0.20, -0.02), (Y + 0.05, 0.24), (Y, 0.24)], -X - 0.20, X + 0.20, 4)]
    p += [('pxz', 'grass.202', [(-X - 0.20, -0.02), (-X, -0.02), (-X, 0.24), (-X - 0.05, 0.24)], -Y, Y),
          ('pxz', 'grass.202', [(X, -0.02), (X + 0.20, -0.02), (X + 0.05, 0.24), (X, 0.24)], -Y, Y)]
    # heather and grass against the rim
    for x, y, w in ((-1.10, -1.16, 0.34), (-0.25, -1.18, 0.28), (0.70, -1.15, 0.36), (1.62, -0.55, 0.30), (1.64, 0.40, 0.26),
                    (0.95, 1.16, 0.32), (-0.05, 1.18, 0.26), (-1.30, 1.15, 0.30), (-1.64, -0.80, 0.26), (-1.62, 0.78, 0.28)):
        p += st_heather(x, y, w, 0.06)
    p += tufts([(0.25, -1.15, 0.24, 0.14, 0.18), (1.30, -1.14, 0.22, 0.12, 0.16), (1.62, 1.00, 0.22, 0.14, 0.16), (-0.70, 1.16, 0.24, 0.14, 0.18),
                (-1.66, 0.45, 0.22, 0.12, 0.15), (-1.66, -0.42, 0.22, 0.12, 0.15)])
    # lichen on a few top stones, a stone fallen out onto the bank
    p += [('pxy', 'pine', hexa(x, y, 0.12, 0.08), z, z + 0.012) for x, y, z in ((0.92, -ym, 0.44), (-0.55, ym, 0.45), (X - T / 2, 0.10, 0.46))]
    p += stones([(1.20, 1.22, 0.16, 0.12, 0.08), (-1.68, 1.12, 0.14, 0.10, 0.06)])
    return [piece('pool_drystone_a', p)]

# ================================================================ the Stilling's mark (request wrack_line_a)
# The old high-water line, 1.0-1.5 above today's still water: a pale band of dead barnacles with a
# dry black line of weed at its top. A strip 2.5 along X, 0.6 across, made as a profile v (across the
# strip: 0 the seaward edge, 0.6 the landward/top edge) so the same layout lies flat on a rock or quay
# top (wrack_line_a, v along +Y, the sea on -Y as on edge_shore_a) or stands on a vertical face
# (wrack_line_wall_a, v up Z, proud on +Y like a house decal). The crust's seaward edge is ragged and
# thins out in scattered patches; both ends are cut on the same values, so strips join end to end.
WR_X = [-1.25, -1.02, -0.80, -0.55, -0.34, -0.10, 0.12, 0.36, 0.58, 0.80, 1.04, 1.25]
WR_LO = [0.16, 0.10, 0.20, 0.13, 0.08, 0.17, 0.11, 0.21, 0.12, 0.09, 0.18, 0.16]   # the crust's ragged lower edge
WR_TOP = 0.46                                                                      # the crust's top, under the weed
WR_SPOTS = [(-1.12, 0.07, 0.10), (-0.66, 0.08, 0.14), (-0.44, 0.02, 0.08), (-0.20, 0.06, 0.12), (0.02, 0.04, 0.09),
            (0.26, 0.10, 0.13), (0.46, 0.03, 0.10), (0.70, 0.05, 0.08), (0.92, 0.02, 0.12), (1.14, 0.08, 0.09)]   # outliers below the edge (x, v, w)
# the weed line: runs (x0, x1, v at x0, v at x1, width), small gaps between, and lumps where it bunched
WR_WEED = [(-1.25, -0.88, 0.50, 0.53, 0.08), (-0.84, -0.40, 0.52, 0.49, 0.10), (-0.36, 0.06, 0.50, 0.54, 0.07),
           (0.10, 0.52, 0.53, 0.50, 0.09), (0.57, 0.98, 0.49, 0.52, 0.08), (1.02, 1.25, 0.52, 0.50, 0.08)]
WR_LUMPS = [(-0.62, 0.51, 0.20, 0.12), (0.30, 0.52, 0.24, 0.13), (0.86, 0.50, 0.16, 0.11)]
WR_DRIPS = [(-1.00, 0.18), (-0.70, 0.12), (-0.22, 0.20), (0.18, 0.14), (0.44, 0.10), (0.74, 0.17), (1.12, 0.12)]   # strands hanging off it on a face (x, length)

def wr_layout(face):
    """The strip as (material, polygon in (x, v), z or depth lo, hi) shapes."""
    out = []
    for x0, x1, a, b in zip(WR_X, WR_X[1:], WR_LO, WR_LO[1:]):
        out.append(('bone.202', [(x0, a), (x1, b), (x1, WR_TOP), (x0, WR_TOP)], 0.004))
    out += [('bone.202', hexa(x, v, w, w * 0.7), 0.003) for x, v, w in WR_SPOTS]
    for x0, x1, a, b, w in WR_WEED:
        out.append(('ink.201', [(x0, a - w / 2), (x1, b - w / 2), (x1, b + w / 2), (x0, a + w / 2)], 0.010))
    out += [('ink.201', hexa(x, v, w, d), 0.014) for x, v, w, d in WR_LUMPS]
    if face:
        for x, L in WR_DRIPS:
            out.append(('ink.201', [(x - 0.035, WR_TOP + 0.02), (x + 0.035, WR_TOP + 0.02), (x + 0.025, WR_TOP + 0.02 - L), (x - 0.025, WR_TOP + 0.02 - L)], 0.008))
    return out

def wrack_ground():
    """Flat, a few mm over a rock or quay top; v along +Y, centred on the origin."""
    return [('pxy', m, [(x, v - 0.30) for x, v in poly], -0.01, top) for m, poly, top in wr_layout(False)]
def wrack_face():
    """On a vertical face: v up Z from the origin, the back on the face plane (y = 0), proud on +Y."""
    return [('pxz', m, poly, -0.01, top + 0.004) for m, poly, top in wr_layout(True)]

# Weed in the stagnant water: bladder wrack, green-brown. _a a floating mat (in a tide pool, at the
# waterline): overlapping lobes, brown under green, with strap fronds splayed out round it. _b hangs
# over a rock lip into the water: a mat on the lip and fronds hanging down the face on -Y.
def frond(x, y, a, L, w=0.07):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(x - s_ * w / 2, y + c * w / 2), (x + c * L - s_ * w * 0.3, y + s_ * L + c * w * 0.3), (x + c * L + s_ * w * 0.3, y + s_ * L - c * w * 0.3), (x + s_ * w / 2, y - c * w / 2)]
def seaweed_mat(lobes_, fronds, z0=-0.03):
    p = [('pxy', 'dirt.207', hexa(x, y, w, d), z0, 0.018 + 0.003 * k) for k, (x, y, w, d) in enumerate(lobes_)]
    p += [('pxy', 'pine', hexa(x + 0.02, y + 0.02, w * 0.62, d * 0.62), z0, 0.034 + 0.003 * k) for k, (x, y, w, d) in enumerate(lobes_)]
    p += [('pxy', 'dirt.207' if k % 3 == 0 else 'pine', frond(x, y, a, L), z0, 0.012 + 0.002 * (k % 4)) for k, (x, y, a, L) in enumerate(fronds)]
    return p
def seaweed():
    P = []
    P.append(piece('seaweed_clump_a', seaweed_mat([(0.0, 0.0, 0.34, 0.24), (-0.18, 0.06, 0.24, 0.18), (0.16, -0.05, 0.26, 0.18), (0.05, 0.12, 0.18, 0.14)],
                                                  [(-0.26, 0.04, 160, 0.20), (-0.20, -0.06, 205, 0.18), (0.26, -0.04, 340, 0.20), (0.22, 0.06, 20, 0.16),
                                                   (0.02, 0.15, 95, 0.16), (-0.04, -0.12, 260, 0.16), (0.12, -0.12, 300, 0.14)])))
    # _b: the lip at the origin (the edge line along X, the rock top on +Y at z 0, the face and water on -Y).
    # A mat on the top, rolled over the lip, and a curtain of blades down the face: broad, overlapping,
    # each narrowing to a tip, the longest in the middle, so it reads as a hank of weed and not posts.
    top = seaweed_mat([(0.0, 0.12, 0.40, 0.22), (-0.22, 0.10, 0.24, 0.18), (0.20, 0.13, 0.26, 0.18)],
                      [(-0.26, 0.16, 150, 0.14), (0.28, 0.16, 30, 0.14), (0.02, 0.22, 90, 0.12)], z0=-0.02)
    hang = [('ext', 'dirt.207', [(0.0, -0.04), (0.04, 0.03), (-0.03, 0.04), (-0.05, -0.02)], -0.32, 0.34, 4)]   # the roll over the lip
    blades = [(-0.28, 0.20, 0.12), (-0.18, 0.34, 0.14), (-0.07, 0.42, 0.15), (0.04, 0.46, 0.15), (0.14, 0.38, 0.14), (0.24, 0.30, 0.13), (0.32, 0.18, 0.10)]
    for k, (x, L, w) in enumerate(blades):
        m = 'pine' if k in (1, 4) else 'dirt.207'
        dy = -0.05 - 0.012 * ((k * 3) % 4)                       # each a little proud of the last: they overlap without z-fighting
        hang.append(('pxz', m, [(x - w / 2, 0.0), (x + w / 2, 0.0), (x + w * 0.25 + 0.02 * (k % 2), -L), (x - w * 0.15, -L + 0.04)], dy, dy + 0.012))
    P.append(piece('seaweed_clump_b', top + hang))
    return P

def wrack_lines():
    return [piece('wrack_line_a', wrack_ground()), piece('wrack_line_wall_a', wrack_face())] + seaweed()

# ================================================================ weed on the sea bed (request tide_weed_bed_a)
# The dark shapes that show through the clear turquoise shallows by the quay and in the cove: weed
# and kelp lying on the pale sandy bed. A decal at the bed (BED, -0.60), under the renderer's water:
# each patch is a cluster of overlapping ragged lobes of brown kelp (kelp_bed, the wrack drawing made
# quiet), a green-brown heart, darker clots on it and strap fronds combed out one way by the current,
# all 6-40 mm over the bed.
# _a several patches over a 3.0 square, _b sparse (two small and a scrap), _c one long streak along X
# (weed combed out by the current). Every part is kept 0.10 inside the footprint so cells don't clip.
TW_Z = BED - 0.01
def tw_hull(pts):
    pts = sorted(set(pts))
    def half(seq):
        out = []
        for q in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0: out.pop()
            out.append(q)
        return out
    lo, hi = half(pts), half(pts[::-1])
    return lo[:-1] + hi[:-1]
def tw_lobe(x, y, rx, ry, rnd, a=0.0, n=9):
    """A ragged convex lobe: an ellipse rx x ry turned a degrees, its rim jittered, hulled."""
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    pts = []
    for i in range(n):
        t_ = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / n
        k = rnd.uniform(0.72, 1.08)
        u, v = rx * k * math.cos(t_), ry * k * math.sin(t_)
        pts.append((round(x + u * c - v * s_, 4), round(y + u * s_ + v * c, 4)))
    return tw_hull(pts)
def tw_patch(x, y, rx, ry, a, rnd, lobes=6, fronds=6):
    """One weed patch round (x, y), about rx x ry, long axis at a degrees."""
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    out, k = [], 0
    for _ in range(lobes):                                       # the brown body: overlapping lobes
        u, v = rnd.uniform(-0.62, 0.62) * rx, rnd.uniform(-0.55, 0.55) * ry
        lx, ly = x + u * c - v * s_, y + u * s_ + v * c
        r = rnd.uniform(0.38, 0.55)
        out.append(('pxy', 'dirt.208', tw_lobe(lx, ly, rx * r, ry * r * rnd.uniform(0.8, 1.2), rnd, a + rnd.uniform(-30, 30)), TW_Z, BED + 0.010 + 0.002 * (k % 5))); k += 1
    out.append(('pxy', 'pine', tw_lobe(x + 0.1 * rx, y, rx * 0.40, ry * 0.36, rnd, a), TW_Z, BED + 0.022))         # the dense green-brown heart
    for _ in range(max(1, lobes // 3)):                          # darker kelp clots over it
        u, v = rnd.uniform(-0.40, 0.40) * rx, rnd.uniform(-0.35, 0.35) * ry
        r = rnd.uniform(0.14, 0.20)
        out.append(('pxy', 'dirt.204', tw_lobe(x + u * c - v * s_, y + u * s_ + v * c, rx * r, ry * r, rnd, a), TW_Z, BED + 0.028 + 0.002 * (k % 3))); k += 1
    for j in range(fronds):                                      # straps combed out downstream (+X of the patch's own axis)
        f = rnd.uniform(-0.8, 0.8)
        ex, ey = rx * rnd.uniform(0.35, 0.70), ry * 0.55 * f
        fx, fy = x + ex * c - ey * s_, y + ex * s_ + ey * c
        ang = a + 18 * f + rnd.uniform(-10, 10)
        out.append(('pxy', 'dirt.208' if j % 3 else 'pine', frond(fx, fy, ang, rnd.uniform(0.18, 0.32), w=0.09), TW_Z, BED + 0.006 + 0.002 * (j % 3)))
    return out
def tw_bed(patches, seed):
    rnd = random.Random(seed)
    out = []
    for x, y, rx, ry, a, lobes, fronds in patches:
        out += tw_patch(x, y, rx, ry, a, rnd, lobes, fronds)
    return out
TW_A = [(-0.75, 0.55, 0.62, 0.42, 20, 7, 7), (0.70, 0.70, 0.42, 0.30, -35, 5, 5), (0.35, -0.55, 0.70, 0.40, 10, 8, 7),
        (-0.85, -0.70, 0.32, 0.24, 60, 4, 4), (0.10, 0.20, 0.20, 0.15, 0, 3, 3), (1.05, -0.15, 0.20, 0.16, 80, 3, 3)]
TW_B = [(-0.55, 0.35, 0.40, 0.28, 30, 5, 5), (0.65, -0.40, 0.30, 0.22, -20, 4, 4), (0.30, 0.80, 0.14, 0.11, 0, 2, 3)]
TW_C = [(-0.95, 0.05, 0.42, 0.22, 4, 5, 4), (-0.25, -0.02, 0.48, 0.24, -3, 6, 4), (0.45, 0.04, 0.40, 0.20, 6, 5, 4), (1.05, -0.03, 0.26, 0.14, -8, 3, 3)]
def tide_weed():
    return [piece('tide_weed_bed_a', tw_bed(TW_A, 195)), piece('tide_weed_bed_b', tw_bed(TW_B, 196)), piece('tide_weed_bed_c', tw_bed(TW_C, 197))]

# ================================================================ long road bridge on arches (request bridge_arch_span_a)
# A repeating arch span for a long stone road bridge over a river and its mud flats (a
# ford bridge about 20 long): bridge_arch_span_a is 5.0 along X, one segmental arch 3.0 wide
# springing at the water line (crown 0.14 up) between two half piers, so spans laid end to end
# share a full pier 2.0 wide at each joint. Each half pier carries half a cutwater on both faces,
# so the joint shows one pointed, stepped nose upstream and down. Deck flat at 0.45 (bridge_stone_a's
# deck), 2.1 between the parapets, cobbled; a string course at deck level; parapets 0.45 high with
# a dressed coping. bridge_arch_end_a is the abutment, 2.5 long: solid masonry with the other half
# of the last pier's cutwater on its bridge end (+X), the deck ramping from 0.45 down to the road
# at its land end (-X), parapets following it down to an end pier.
BA_DECK, BA_FILL, BA_Y, BA_YP = 0.45, 0.38, 1.20, 1.05         # deck top, top of the fill, face, parapet inner face
BA_A, BA_ZS, BA_ZC = 1.50, WS, 0.14                            # arch half chord, springing, intrados crown
BA_R = (BA_A ** 2 + (BA_ZC - BA_ZS) ** 2) / (2 * (BA_ZC - BA_ZS))
BA_ZO = BA_ZC - BA_R                                           # the arch circle's centre
def ba_intr(x): return BA_ZO + math.sqrt(BA_R ** 2 - x * x)
def ba_cutwater(x_pier, sx):
    """Half a cutwater on both faces: the pier's centre line at x_pier, this half on the sx side of it."""
    out = []
    for sy in (-1, 1):
        for half, z0, z1 in ((0.70, BED, 0.02), (0.52, 0.02, 0.14), (0.32, 0.14, 0.24)):
            pts = [(x_pier, sy * BA_Y), (x_pier + sx * half, sy * BA_Y), (x_pier, sy * (BA_Y + half))]
            out.append(('pxy', 'stone.001', pts, z0, z1))
    return out
def ba_side(sy, x0, x1):
    """Level parapet, its coping and the string course along one face, from x0 to x1."""
    a, b = sorted((sy * BA_YP, sy * BA_Y)); c, d = sorted((sy * (BA_YP - 0.02), sy * (BA_Y + 0.02))); e, f = sorted((sy * (BA_Y - 0.02), sy * (BA_Y + 0.04)))
    return [('stone', (x0, a, BA_FILL), (x1, b, 0.84), 'x'), ('stone.001', (x0, c, 0.84), (x1, d, 0.90), 'x'),
            ('stone.001', (x0, e, BA_FILL - 0.04), (x1, f, BA_DECK), 'x')]
def bridge_arch_span():
    p = []
    for sx in (-1, 1):                                                     # half piers, from the bed to the fill
        a, b = sorted((sx * BA_A, sx * 2.5)); p.append(('stone', (a, -BA_Y, BED), (b, BA_Y, BA_FILL), None))
        p += ba_cutwater(sx * 2.5, -sx)
    k = 12
    for i in range(k):                                                     # the barrel and the fill over it, in slices
        x0, x1 = -BA_A + 2 * BA_A * i / k, -BA_A + 2 * BA_A * (i + 1) / k
        p.append(('pxz', 'stone', [(x0, ba_intr(x0)), (x1, ba_intr(x1)), (x1, BA_FILL), (x0, BA_FILL)], -BA_Y, BA_Y))
    phi = math.asin(BA_A / BA_R)
    n = 11
    for i in range(n):                                                     # dressed voussoirs, alternately long and short, a proud keystone
        a0, a1 = -phi + 2 * phi * i / n + 0.004, -phi + 2 * phi * (i + 1) / n - 0.004
        ro, pr = (0.22, 0.05) if i == n // 2 else ((0.20, 0.03) if i % 2 == 0 else (0.15, 0.03))
        poly = [(r * math.sin(t), BA_ZO + r * math.cos(t)) for r, t in ((BA_R, a0), (BA_R, a1), (BA_R + ro, a1), (BA_R + ro, a0))]
        for sy in (-1, 1):
            y0, y1 = sorted((sy * (BA_Y - 0.02), sy * (BA_Y + pr)))
            p.append(('pxz', 'stone.001', poly, y0, y1))
    for sx in (-1, 1):                                                     # imposts at the springing
        a, b = sorted((sx * BA_A, sx * (BA_A + 0.22)))
        for sy in (-1, 1):
            y0, y1 = sorted((sy * (BA_Y - 0.02), sy * (BA_Y + 0.04)))
            p.append(('stone.001', (a, y0, BA_ZS - 0.08), (b, y1, BA_ZS), 'x'))
    p.append(('stone.201', (-2.5, -BA_YP, BA_FILL), (2.5, BA_YP, BA_DECK), None))   # cobbled deck
    for sy in (-1, 1):
        p += ba_side(sy, -2.5, 2.5)
        for sx in (-1, 1):                                                 # half a pilaster over each pier, the parapet's rhythm
            a, b = sorted((sx * 2.5, sx * 2.30)); y0, y1 = sorted((sy * (BA_YP - 0.03), sy * (BA_Y + 0.06)))
            p.append(('stone.001', (a, y0, BA_FILL - 0.04), (b, y1, 0.98), 'z'))
    return p
BA_RAMP0, BA_RAMP1 = -1.25, 0.25                                       # the end's ramp: from the road at x -1.25 to the deck at 0.25
def ba_ramp(x): return BA_DECK * (x - BA_RAMP0) / (BA_RAMP1 - BA_RAMP0)
def bridge_arch_end():
    X0, X1, XP = BA_RAMP0, 1.25, -1.03                                      # land end, bridge end, inner face of the end piers
    p = [('pxz', 'stone', [(X0, BED), (X1, BED), (X1, BA_FILL), (BA_RAMP1, BA_FILL), (X0, -0.07)], -BA_Y, BA_Y)]   # solid abutment
    p += ba_cutwater(X1, -1)
    p += [('pxz', 'stone.201', [(X0, -0.06), (BA_RAMP1, BA_FILL), (BA_RAMP1, BA_DECK), (X0, 0.0)], -BA_YP, BA_YP),   # ramp, cobbled
          ('stone.201', (BA_RAMP1, -BA_YP, BA_FILL), (X1, BA_YP, BA_DECK), None)]
    for sy in (-1, 1):
        p += ba_side(sy, BA_RAMP1, X1)
        a, b = sorted((sy * BA_YP, sy * BA_Y)); c, d = sorted((sy * (BA_YP - 0.02), sy * (BA_Y + 0.02))); e, f = sorted((sy * (BA_Y - 0.02), sy * (BA_Y + 0.04)))
        p += [('pxz', 'stone', [(XP, ba_ramp(XP) - 0.07), (BA_RAMP1, BA_FILL), (BA_RAMP1, 0.84), (XP, ba_ramp(XP) + 0.39)], a, b),         # raking parapet
              ('pxz', 'stone.001', [(XP, ba_ramp(XP) + 0.39), (BA_RAMP1, 0.84), (BA_RAMP1, 0.90), (XP, ba_ramp(XP) + 0.45)], c, d),     # its coping
              ('pxz', 'stone.001', [(X0, -0.10), (BA_RAMP1, BA_FILL - 0.04), (BA_RAMP1, BA_DECK), (X0, 0.0)], e, f)]                     # string course, raking
        y0, y1 = sorted((sy * (BA_YP - 0.04), sy * (BA_Y + 0.06))); y2, y3 = sorted((sy * (BA_YP - 0.07), sy * (BA_Y + 0.09)))
        p += [('stone.001', (X0, y0, -0.10), (XP, y1, 0.62), 'z'), ('stone.001', (X0 - 0.03, y2, 0.62), (XP + 0.03, y3, 0.70), None)]  # end pier and cap
        a, b = sorted((sy * (BA_Y - 0.02), sy * (BA_Y + 0.03)))
        for z0, z1, w in ((BED, -0.18, 0.34), (-0.18, 0.02, 0.22), (0.02, 0.22, 0.34)):                                             # quoins at the land end
            p.append(('stone.001', (X0, a, z0), (X0 + w, b, min(z1, ba_ramp(X0 + w) - 0.10)), None))
    return p
def bridge_arch():
    return [piece('bridge_arch_span_a', bridge_arch_span()), piece('bridge_arch_end_a', bridge_arch_end())]

# ================================================================ lane footbridge (request bridge_lane_footbridge_a)
# A stone footbridge between two terraces three levels (3.6) up, over a lane 5.0 wide cut between
# two stacks of edge_retain_h12 runs (their faces on x = +-2.5, the lane along Y). One low segmental
# arch springs from dressed imposts that sit on the second tier's coping (2.44) and rises to 3.28 at
# the crown, so the lane has 2.8 or more of headroom over its middle 4.0. Dressed voussoirs with a
# proud keystone, quoined jambs down the walls under each face (so the arch stands on something),
# a rubble soffit drawn, a string course at deck level. The deck is flagged at 3.66 from end to end,
# 2.0 between rubble parapets with a dressed coping; over the terraces it lies on the tiles (x +-2.5
# to +-3.75), and a pier ends each parapet, with a smaller one over each springing.
FB_A, FB_ZS, FB_ZC = 2.40, 2.58, 3.28                      # arch half chord, springing, intrados crown
FB_R = (FB_A ** 2 + (FB_ZC - FB_ZS) ** 2) / (2 * (FB_ZC - FB_ZS))
FB_ZO = FB_ZC - FB_R
FB_Y, FB_YP, FB_FILL, FB_DECK, FB_PT = 1.25, 1.0, 3.61, 3.66, 4.12   # face, parapet inner face, fill top, deck, parapet top
FB_X, FB_W = 3.75, 2.52                                    # bridge end; the masonry's end, 2 cm into the lane walls
def fb_intr(x): return FB_ZO + math.sqrt(FB_R ** 2 - x * x)
def lane_footbridge():
    p = []
    k = 16
    for i in range(k):                                                     # the barrel and the spandrel fill, in slices
        x0, x1 = -FB_A + 2 * FB_A * i / k, -FB_A + 2 * FB_A * (i + 1) / k
        p.append(('pxz', 'stone', [(x0, fb_intr(x0)), (x1, fb_intr(x1)), (x1, FB_FILL), (x0, FB_FILL)], -FB_Y, FB_Y))
    for sx in (-1, 1):                                                     # haunches over the imposts, back into the walls
        a, b = sorted((sx * FB_A, sx * FB_W)); p.append(('stone', (a, -FB_Y, FB_ZS), (b, FB_Y, FB_FILL), None))
    phi = math.asin(FB_A / FB_R)
    n = 13
    for i in range(n):                                                     # voussoirs, alternately long and short, a proud keystone
        a0, a1 = -phi + 2 * phi * i / n + 0.004, -phi + 2 * phi * (i + 1) / n - 0.004
        ro, pr = (0.30, 0.06) if i == n // 2 else ((0.26, 0.03) if i % 2 == 0 else (0.19, 0.03))
        poly = [(r * math.sin(t), FB_ZO + r * math.cos(t)) for r, t in ((FB_R - 0.01, a0), (FB_R - 0.01, a1), (FB_R + ro, a1), (FB_R + ro, a0))]
        for sy in (-1, 1):
            y0, y1 = sorted((sy * (FB_Y - 0.02), sy * (FB_Y + pr)))
            p.append(('pxz', 'stone.001', poly, y0, y1))
    for sx in (-1, 1):
        a, b = sorted((sx * (FB_A - 0.10), sx * FB_W))                     # imposts across the soffit, on the second tier's coping
        p.append(('stone.001', (a, -FB_Y - 0.05, 2 * LV + 0.05), (b, FB_Y + 0.05, FB_ZS), 'y'))
        for sy in (-1, 1):                                                 # quoined jambs down the wall under each face
            for j, (z0, z1) in enumerate(((-0.10, 0.42), (0.42, 0.84), (0.84, 1.26), (1.26, 1.66), (1.66, 2.06), (2.06, 2 * LV + 0.05))):
                w = 0.46 if j % 2 == 0 else 0.30
                ya, yb = sorted((sy * (FB_Y + 0.04), sy * (FB_Y - w)))
                xa, xb = sorted((sx * 2.36, sx * FB_W))
                p.append(('stone.001', (xa, ya, z0 + 0.006), (xb, yb, z1 - 0.006), 'z'))
    p.append(('stone.204', (-FB_X, -FB_YP, FB_FILL), (FB_X, FB_YP, FB_DECK), None))   # flagged deck, end to end
    for sy in (-1, 1):
        a, b = sorted((sy * FB_YP, sy * FB_Y)); c, d = sorted((sy * (FB_YP - 0.03), sy * (FB_Y + 0.03))); e, f = sorted((sy * (FB_Y - 0.02), sy * (FB_Y + 0.05)))
        p += [('stone', (-FB_X + 0.30, a, FB_FILL), (FB_X - 0.30, b, FB_PT), 'x'),                  # parapet
              ('stone.001', (-FB_X + 0.30, c, FB_PT), (FB_X - 0.30, d, FB_PT + 0.08), 'x'),         # its coping
              ('stone.001', (-FB_W, e, FB_FILL - 0.12), (FB_W, f, FB_DECK - 0.01), 'x')]            # string course over the arch
        for sx in (-1, 1):
            y0, y1 = sorted((sy * (FB_YP - 0.05), sy * (FB_Y + 0.05))); y2, y3 = sorted((sy * (FB_YP - 0.08), sy * (FB_Y + 0.08)))
            a, b = sorted((sx * FB_X, sx * (FB_X - 0.34)))                 # end piers and caps
            p += [('stone.001', (a, y0, FB_FILL), (b, y1, FB_PT + 0.20), 'z'), ('stone.001', (a - 0.03, y2, FB_PT + 0.20), (b + 0.03, y3, FB_PT + 0.28), None)]
            a, b = sorted((sx * 2.30, sx * 2.62))                          # a smaller pier over each springing
            p.append(('stone.001', (a, y0 + (0.02 if sy < 0 else 0), FB_FILL), (b, y1 - (0.02 if sy > 0 else 0), FB_PT + 0.12), 'z'))
    return p

# ================================================================ skyway (request bridge_skyway_a, town-reference)
# A covered timber gallery between the upper storeys of two jettied houses facing across a lane
# (the lane along Y, the ground storeys' wall faces on x = +-lane/2). The upper fronts stand the
# 0.45 jetty out, so the gallery's body runs between them, its ends open to butt on their walls.
# Floor at the upper storey's (3.50 = HG + JETTY_RISE) on two beams that lie beside the jetty
# joists, a knee brace under each from a wall post on the ground storey's face; the lane keeps
# 3.3 of headroom over its middle. Timber-framed sides (sill, posts, top plate, braces) with lime
# plaster panels and one window each side, a tile gable roof ridged across the lane to 6.55.
SK_J, SK_FL, SK_PL, SK_RG = 0.45, 3.50, 5.55, 6.55       # jetty, floor top, plate top, ridge
SK_Y, SK_T, SK_EV = 1.17, 0.12, 1.45                      # side outer face, side thickness, eave half width
def skyway(lane):
    h = lane / 2; xe = h - SK_J                            # body ends: the jettied upper faces
    p = []
    for yy in (-0.95, 0.95):                               # the two beams, beside the jetty joists, and their knee braces
        p.append(('wood', (-xe, yy - 0.10, 3.30), (xe, yy + 0.10, 3.42), 'x'))
        for sx in (-1, 1):
            a, b = sorted((sx * h, sx * (h - 0.14)))
            p.append(('wood', (a, yy - 0.09, 2.45), (b, yy + 0.09, 3.30), 'z'))            # wall post on the ground storey
            p.append(('beam', 'wood', (sx * (h - 0.14), 2.60), (sx * (h - min(0.80, 0.45 * lane)), 3.30), 0.12, (yy - 0.07, yy + 0.07)))
    p.append(('wood.001', (-xe, -SK_Y - 0.03, 3.42), (xe, SK_Y + 0.03, SK_FL), 'y'))       # floor boards, their ends showing
    n = 3 if lane > 3 else 1                                # bays per side; the window in the middle one
    xs = [-xe + 0.08 + (2 * xe - 0.16) * i / n for i in range(n + 1)]
    for sy in (-1, 1):
        o0, o1 = sorted((sy * SK_Y, sy * (SK_Y - SK_T)))            # the frame's depth
        i0, i1 = sorted((sy * (SK_Y - 0.03), sy * (SK_Y - SK_T + 0.01)))   # plaster, set back 2 cm
        p.append(('wood', (-xe, o0, SK_FL), (xe, o1, SK_FL + 0.14), 'x'))                  # sill rail
        p.append(('wood', (-xe, o0, SK_PL - 0.14), (xe, o1, SK_PL), 'x'))                  # top plate
        for x in xs:
            a, b = max(-xe, x - 0.08), min(xe, x + 0.08)
            p.append(('wood', (a, o0, SK_FL + 0.14), (b, o1, SK_PL - 0.14), 'z'))         # posts
        p.append(('bone', (-xe, i0, SK_FL + 0.14), (xe, i1, SK_PL - 0.14), None))         # plaster panels behind
        m = n // 2; wx0, wx1 = xs[m] + 0.08, xs[m + 1] - 0.08                              # the middle bay's window
        cx, ww = (wx0 + wx1) / 2, min(0.95, wx1 - wx0 - 0.20)
        z0, z1 = SK_FL + 0.80, SK_FL + 1.70
        p.append(('ink', (cx - ww / 2, i0 - 0.01, z0), (cx + ww / 2, i1 + 0.01, z1), None))
        f0, f1 = sorted((sy * (SK_Y + 0.02), sy * (SK_Y - SK_T)))
        p += [('wood', (cx - ww / 2 - 0.07, f0, z0 - 0.09), (cx + ww / 2 + 0.07, f1, z0), 'x'),   # sill
              ('wood', (cx - ww / 2 - 0.07, o0, z1), (cx + ww / 2 + 0.07, o1, z1 + 0.08), 'x'),   # head
              ('wood', (cx - ww / 2 - 0.07, o0, z0), (cx - ww / 2, o1, z1), 'z'), ('wood', (cx + ww / 2, o0, z0), (cx + ww / 2 + 0.07, o1, z1), 'z'),
              ('wood', (cx - 0.03, o0, z0), (cx + 0.03, o1, z1), 'z'), ('wood', (cx - ww / 2, o0, (z0 + z1) / 2 - 0.03), (cx + ww / 2, o1, (z0 + z1) / 2 + 0.03), 'x')]
        for i in range(n):                                  # braces in the outer bays, falling toward the houses
            if i == m: continue
            x0, x1 = xs[i] + 0.08, xs[i + 1] - 0.08
            a, b = ((x0, SK_PL - 0.14), (x1, SK_FL + 0.14)) if i < m else ((x1, SK_PL - 0.14), (x0, SK_FL + 0.14))
            p.append(('beam', 'wood', a, b, 0.10, (o0, o1)))
        if n == 1:                                          # short: a brace either side of the window
            for sx in (-1, 1):
                x0, x1 = sorted((sx * (ww / 2 + 0.07), sx * (xe - 0.08)))
                if x1 - x0 > 0.12:
                    a, b = ((x0, SK_FL + 0.14), (x1, SK_FL + 0.62)) if sx < 0 else ((x1, SK_FL + 0.14), (x0, SK_FL + 0.62))
                    p.append(('beam', 'wood', a, b, 0.08, (o0, o1)))
    p.append(('wood', (-xe, -SK_Y, SK_PL - 0.14), (xe, SK_Y, SK_PL - 0.04), 'y'))          # ceiling tie, under the roof
    p.append(('ext', 'roof', [(-SK_EV, SK_PL - 0.10), (SK_EV, SK_PL - 0.10), (0.0, SK_RG)], -xe, xe, 4))
    p.append(('ext', 'wood', [(-0.06, SK_RG - 0.10), (0.06, SK_RG - 0.10), (0.06, SK_RG + 0.04), (-0.06, SK_RG + 0.04)], -xe, xe, 1))   # ridge board
    return p

# ---- the skyway as slices (kit 1.5): l / r (1.25: the ground-storey wall post, the knee braces and beams'
# ends, the body from the jettied face for 0.80, one braced short bay); mid (2.5: one framed bay with a window
# each side); mid_b (2.5: a braced bay, no window). l + r spans a 2.5 lane, l + mid + r a 5.0 lane, and so on.
# Posts at the seams are halves, so two slices make one. Each in its own frame (x from -run/2 to run/2).
def sky_body(b0, b1, post0, post1, bay):
    """The gallery's body from b0 to b1: beams, floor, sides, tie, roof. post0/post1: 'full' (an end post at the
    jettied face), 'half' (half a seam post) or None. bay: 'window', 'brace_l' (falls toward -x), 'brace_r'."""
    p = []
    for yy in (-0.95, 0.95): p.append(('wood', (b0, yy - 0.10, 3.30), (b1, yy + 0.10, 3.42), 'x'))
    p.append(('wood.001', (b0, -SK_Y - 0.03, 3.42), (b1, SK_Y + 0.03, SK_FL), 'y'))
    for sy in (-1, 1):
        o0, o1 = sorted((sy * SK_Y, sy * (SK_Y - SK_T)))
        i0, i1 = sorted((sy * (SK_Y - 0.03), sy * (SK_Y - SK_T + 0.01)))
        p += [('wood', (b0, o0, SK_FL), (b1, o1, SK_FL + 0.14), 'x'), ('wood', (b0, o0, SK_PL - 0.14), (b1, o1, SK_PL), 'x'),
              ('bone', (b0, i0, SK_FL + 0.14), (b1, i1, SK_PL - 0.14), None)]
        e0 = b0 + {'full': 0.16, 'half': 0.08, None: 0.0}[post0]
        e1 = b1 - {'full': 0.16, 'half': 0.08, None: 0.0}[post1]
        if post0: p.append(('wood', (b0, o0, SK_FL + 0.14), (e0, o1, SK_PL - 0.14), 'z'))
        if post1: p.append(('wood', (e1, o0, SK_FL + 0.14), (b1, o1, SK_PL - 0.14), 'z'))
        if bay == 'window':
            cx, ww = (e0 + e1) / 2, min(0.95, e1 - e0 - 0.20)
            z0, z1 = SK_FL + 0.80, SK_FL + 1.70
            f0, f1 = sorted((sy * (SK_Y + 0.02), sy * (SK_Y - SK_T)))
            p += [('ink', (cx - ww / 2, i0 - 0.01, z0), (cx + ww / 2, i1 + 0.01, z1), None),
                  ('wood', (cx - ww / 2 - 0.07, f0, z0 - 0.09), (cx + ww / 2 + 0.07, f1, z0), 'x'),
                  ('wood', (cx - ww / 2 - 0.07, o0, z1), (cx + ww / 2 + 0.07, o1, z1 + 0.08), 'x'),
                  ('wood', (cx - ww / 2 - 0.07, o0, z0), (cx - ww / 2, o1, z1), 'z'), ('wood', (cx + ww / 2, o0, z0), (cx + ww / 2 + 0.07, o1, z1), 'z'),
                  ('wood', (cx - 0.03, o0, z0), (cx + 0.03, o1, z1), 'z'), ('wood', (cx - ww / 2, o0, (z0 + z1) / 2 - 0.03), (cx + ww / 2, o1, (z0 + z1) / 2 + 0.03), 'x')]
        else:   # a brace across the bay, its foot toward the house it falls to
            a, b = ((e1, SK_PL - 0.14), (e0, SK_FL + 0.14)) if bay == 'brace_l' else ((e0, SK_PL - 0.14), (e1, SK_FL + 0.14))
            p.append(('beam', 'wood', a, b, 0.10, (o0, o1)))
    p.append(('wood', (b0, -SK_Y, SK_PL - 0.14), (b1, SK_Y, SK_PL - 0.04), 'y'))
    p.append(('ext', 'roof', [(-SK_EV, SK_PL - 0.10), (SK_EV, SK_PL - 0.10), (0.0, SK_RG)], b0, b1, 4))
    p.append(('ext', 'wood', [(-0.06, SK_RG - 0.10), (0.06, SK_RG - 0.10), (0.06, SK_RG + 0.04), (-0.06, SK_RG + 0.04)], b0, b1, 1))
    return p
def skyway_l():
    h = 0.625; w0 = -h                                   # the ground-storey wall face at the slice's left end
    p = sky_body(w0 + SK_J, h, 'full', 'half', 'brace_l')
    for yy in (-0.95, 0.95):
        p.append(('wood', (w0, yy - 0.09, 2.45), (w0 + 0.14, yy + 0.09, 3.30), 'z'))
        p.append(('beam', 'wood', (w0 + 0.14, 2.60), (w0 + 0.80, 3.30), 0.12, (yy - 0.07, yy + 0.07)))
    return p

# ================================================================ inland water: streams, ponds, rivers, waterfalls
# Water features shaped by hand, several cells across, not tiles: each bank is a smooth curve through hand-placed
# points (cr_spline), so a stream pinches between boulders, opens into pools, splits round islands. Every piece
# carries its own water (kit.json `water`: regions in its glTF frame with the surface y, a `flow` for running water,
# `inland` and a `depth`), which the rig places with the prop and draws in layers by distance to the shore (depth
# bands, the far bank's reflection, the light rim: rig/src/water.ts). Pieces join at mouths (README "Inland water"):
# a stream mouth is 1.25 wide on a cell edge's centre, a river mouth 5.0 wide on a grid line, and within 0.5 of a
# mouth (1.0 for a river) the banks run straight and square to the edge, so two pieces meet without a kink.
# Inland water sits just under the lawn (WSI; the lawn's shader is at -0.08): a bank is a thin earth lip under a
# turf edge, or stacked boulders where the piece wants rock.
IW_STREAM, IW_RIVER = 0.5, 0.3                 # flow speeds, units a second
WSI = -0.16
INLAND_PROF = [('dirt.202', [((-0.10, -0.40), (-0.03, -0.18), 0.06), ((-0.03, -0.18), (0.0, -0.075), 0.05)]),
               ('grass.202', [((-0.025, -0.078), (0.0, -0.066), 0.04), ((0.0, -0.066), (0.22, -0.12), 0.03)])]
SAND_PROF = [('dirt.206', [((-0.30, -0.40), (-0.10, -0.20), 0.06), ((-0.10, -0.20), (0.0, -0.075), 0.05)]),
             ('dirt.205', [((-0.02, -0.078), (0.0, -0.066), 0.04), ((0.0, -0.066), (0.22, -0.10), 0.03)])]

def iw_sweep(path, prof=INLAND_PROF, body=True):
    """Bank profiles along a path of samples (x, y, nx, ny), n the unit normal toward the land: each profile segment
    between two samples is a slab; under the face, a body of earth from the bed."""
    def at(s, d, z): return (s[0] + s[2] * d, s[1] + s[3] * d, z)
    out = []
    for s0, s1 in zip(path, path[1:]):
        if math.hypot(s1[0] - s0[0], s1[1] - s0[1]) < 1e-4: continue
        for mat, segs in prof:
            for A, B, th in segs:
                out.append(('slab', mat, [at(s0, *A), at(s1, *A), at(s1, *B), at(s0, *B)], th, 3))
        if body:
            f = prof[0][1][0][0]
            out.append(('pxy', 'dirt.204', [at(s0, f[0], 0)[:2], at(s1, f[0], 0)[:2], at(s1, -0.02, 0)[:2], at(s0, -0.02, 0)[:2]], BED, f[1] + 0.02))
    return out

def iw_reg(poly, y=None, flow=None, depth=None, inland=True):
    """A water region for kit.json from a Blender-frame outline: glTF (x, z), y relative to the origin, flow [x, z]."""
    r = {'poly': [[round(x, 3) + 0.0, round(-y_, 3) + 0.0] for x, y_ in poly]}
    if y is not None: r['y'] = round(y, 3)
    if flow: r['flow'] = [round(flow[0], 3) + 0.0, round(-flow[1], 3) + 0.0]
    if inland: r['inland'] = True
    if depth is not None: r['depth'] = round(depth, 2)
    return r

def iw_foam(lst, z0=WSI + 0.004, top=WSI + 0.012, mat='bone.209'):
    """Flat foam on the water: (x, y, w, d) blobs, each a mm higher than the last so overlaps never z-fight."""
    return [('pxy', mat, hexa(x, y, w, d), z0, top + 0.001 * (i % 5)) for i, (x, y, w, d) in enumerate(lst)]

def iw_bob(x, y, w, d, z0, z1, amp=1, freq=0.5, mat='bone.209'):
    """A foam or spray blob that bobs on its own (CONVENTIONS "Motion": bob, with its own box): a low wide tier and
    a smaller crown. Returns (parts, loop spec)."""
    p = [('pxy', mat, hexa(x, y, w, d), z0, z0 + (z1 - z0) * 0.6), ('pxy', mat, hexa(x, y, w * 0.6, d * 0.6), z0 + (z1 - z0) * 0.5, z1)]
    box = [round(v, 3) for v in (x - w / 2 - 0.01, z0 - 0.01, -(y + d / 2) - 0.01, x + w / 2 + 0.01, z1 + 0.01, -(y - d / 2) + 0.01)]
    return p, {'kind': 'bob', 'box': box, 'amp': amp, 'freq': freq, 'pivot': [round(x, 3), round(z0, 3), round(-y, 3)]}

def iw_wet_rock(x, y, w, d, z0, z1, mat='stone.215', cap='stone.214'):
    """A block of rock standing in the water: wet granite below, a dry chamfered top a step lighter."""
    c = min(w, d) * 0.28
    return [('pxy', mat, chamfer(x - w / 2, y - d / 2, x + w / 2, y + d / 2, c), z0, z1 - 0.05),
            ('pxy', cap, chamfer(x - w * 0.42, y - d * 0.42, x + w * 0.42, y + d * 0.42, c * 0.8), z1 - 0.07, z1)]

def iw_pour_streaks(x0, x1, z0, z1, yf, seed, period=0.30, mat='bone.201', gap=(0.10, 0.16), ln=(0.08, 0.16)):
    """Light streaks on a falling sheet's face (yf, Blender), in columns across x0..x1, each column a dash every
    `period` up the sheet so the `pour` loop can slide them down and jump back a period unseen. They start a period
    under the sheet's foot (hidden in the water below) and stop a dash short of its head."""
    rnd = random.Random(seed); out = []
    x = x0 + rnd.uniform(0.0, 0.06)
    while x < x1 - 0.06:
        w = rnd.uniform(0.06, 0.09); o = rnd.uniform(0.0, period); L_ = rnd.uniform(*ln)
        z = z0 + o - period
        while z < z1 - L_:
            out.append((mat, (x, yf, max(z, z0 - period)), (min(x + w, x1), yf + 0.008, z + L_), None))
            z += period
        x += w + rnd.uniform(*gap)
    return out

def iw_pour_spec(x0, x1, y0, y1, yf, speed=1.6, period=0.30):
    """The `pour` loop over the streak layer at yf..yf+0.008 (Blender), x0..x1, heights y0..y1 (glTF)."""
    return {'kind': 'pour', 'box': [round(x0 - 0.02, 3), round(y0 - 0.02, 3), round(-(yf + 0.011), 3), round(x1 + 0.02, 3), round(y1 + 0.02, 3), round(-(yf - 0.002), 3)],
            'dir': [0, -1, 0], 'speed': speed, 'period': period}

IW_META = {}                                   # filled as the pieces are built, merged into META by iw_meta()
def iw_piece(name, parts, **meta):
    IW_META[name] = meta
    ob = piece(name, [q for q in parts if q[0] != 'hull'])
    hs = [q for q in parts if q[0] == 'hull']
    if hs: add_hulls(ob, hs)                     # rounded boulders (the props family's hulls)
    return ob

def rhexa(cx, cy, nx, ny, w, d):
    """A hexa blob turned square to a bank: w along the bank, d across it (n the bank's normal)."""
    tx, ty = ny, -nx
    return [(cx + tx * u + nx * v, cy + ty * u + ny * v) for u, v in hexa(0, 0, w, d)]

def round_stone(x, y, z0, rx, ry, rz, seed, mat='stone.209', n=40):
    """A rounded boulder (a hull of a jittered ellipsoid) sitting on z0, its crown rz up."""
    r = random.Random(seed); pts = []
    for dx, dy, dz in oc_spiral(n):
        k = 0.85 + 0.25 * r.random()
        pts.append((x + dx * rx * k, y + dy * ry * k, max(z0, z0 + rz * 0.45 + dz * rz * 0.55 * k)))
    return hull(mat, pts)

def mossy(x, y, rx, ry, rz, seed, z0=WSI - 0.10):
    """A boulder sitting half in the water or on the bank, moss on its crown."""
    return [round_stone(x, y, z0, rx, ry, rz, seed, mat='stone.209' if seed % 2 else 'stone.217'),
            ('pxy', 'pine', hexa(x - rx * 0.1, y + ry * 0.1, rx * 1.1, ry * 0.9), z0 + rz * 0.86, z0 + rz * 0.86 + 0.035)]

def inland_reeds(lst):
    """Reed clumps standing in shallow inland water: (x, y, n)."""
    return [('grass', (b[1][0], b[1][1], WSI - 0.10), b[2], b[3]) for b in reeds(lst)]

def pebbles(cx, cy, rx, ry, n, seed, z=WSI):
    """A gravel bar or a pebble beach: n small stones in an ellipse, just breaking the surface."""
    r = random.Random(seed); out = []
    for k in range(n):
        a, t = r.uniform(0, 2 * math.pi), math.sqrt(r.random()); w = r.uniform(0.06, 0.12)
        out.append(('pxy', 'stone.214' if k % 3 == 0 else 'stone.209', hexa(cx + rx * t * math.cos(a), cy + ry * t * math.sin(a), w, w * 0.8), z - 0.06, z + r.uniform(0.012, 0.03)))
    return out

def wob(seed, amp, waves=(1, 2, 3)):
    """A smooth wander of up to about amp along u 0..1, zero and level at both ends."""
    r = random.Random(seed); ph = [r.uniform(0, 2 * math.pi) for _ in waves]; a = [r.uniform(0.4, 1.0) for _ in waves]
    return lambda u: amp * math.sin(math.pi * u) ** 2 * sum(ai * math.sin(2 * math.pi * w * u + p) for ai, w, p in zip(a, waves, ph)) / sum(a)

def cr_spline(ctrl, closed=False, n_per=8):
    """A Catmull-Rom curve through the control points (x, y), n_per samples between each pair."""
    P = list(ctrl); m = len(P); out = []
    for i in range(m if closed else m - 1):
        p0 = P[(i - 1) % m] if closed or i > 0 else P[0]; p1 = P[i % m]; p2 = P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed or i + 2 < m else P[-1]
        for k in range(n_per):
            t = k / n_per; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed: out.append(tuple(P[-1]))
    return out

def area2(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))

def shore_path(pts, closed, lawn_left):
    """Sweep samples (x, y, nx, ny) along a curve, n toward the land (left of travel, or right)."""
    out, m = [], len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[(i - 1) % m] if closed or i > 0 else pts[i]; b = pts[(i + 1) % m] if closed or i < m - 1 else pts[i]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1.0; tx, ty = tx / L, ty / L
        nx, ny = (-ty, tx) if lawn_left else (ty, -tx)
        out.append((x, y, nx, ny))
    return out + ([out[0]] if closed else [])

def turf_shore(path, seed, tufts_=0.35, prof=INLAND_PROF):
    """A low turf bank along a sweep path, grass hanging over the edge here and there."""
    r = random.Random(seed); out = iw_sweep(path, prof)
    for s0 in path[:-1]:
        if prof is INLAND_PROF and r.random() < tufts_:
            w = r.uniform(0.14, 0.28); cx, cy = s0[0] + s0[2] * r.uniform(-0.04, 0.02), s0[1] + s0[3] * r.uniform(-0.04, 0.02)
            out += [('pxy', 'grass.201', rhexa(cx, cy, s0[2], s0[3], w, w * 0.5), -0.13, -0.050), ('pxy', 'grass.201', rhexa(cx + s0[2] * 0.03, cy + s0[3] * 0.03, s0[2], s0[3], w * 0.6, w * 0.3), -0.07, -0.032)]
    return out

def rock_shore(path, seed, tall=0.45):
    """A rocky bank along a sweep path: the turf lip behind, and dark boulders stacked along the waterline, some in
    two tiers, moss on a few crowns, ferns of grass in the gaps."""
    r = random.Random(seed); out = iw_sweep(path)
    acc, i = 0.0, 0
    while i < len(path) - 1:
        s0, s1 = path[i], path[i + 1]; acc += math.hypot(s1[0] - s0[0], s1[1] - s0[1]); i += 1
        if acc < r.uniform(0.28, 0.42): continue
        acc = 0.0
        x, y = s0[0] + s0[2] * r.uniform(-0.12, 0.10), s0[1] + s0[3] * r.uniform(-0.12, 0.10)
        rx, rz = r.uniform(0.16, 0.30), r.uniform(0.18, tall)
        out.append(round_stone(x, y, WSI - 0.14, rx, rx * r.uniform(0.75, 0.95), rz, seed * 100 + i, mat='stone.217' if r.random() < 0.5 else 'stone.209'))
        if r.random() < 0.45:                                       # a second tier, set back
            bx, by = x + s0[2] * rx * 0.6, y + s0[3] * rx * 0.6
            out.append(round_stone(bx, by, WSI - 0.14 + rz * 0.55, rx * 0.7, rx * 0.6, rz * 0.8, seed * 100 + i + 50, mat='stone.209'))
        if r.random() < 0.35:
            out.append(('pxy', 'pine', hexa(x, y + 0.02, rx * 1.0, rx * 0.7), WSI - 0.14 + rz * 0.86, WSI - 0.14 + rz * 0.86 + 0.035))
        elif r.random() < 0.4:
            out += tufts([(x + s0[2] * (rx + 0.06), y + s0[3] * (rx + 0.06), 0.22, 0.12, -0.02)])
    return out

def clip_rect(poly, x0, y0, x1, y1):
    """A polygon clipped to a rectangle (Sutherland-Hodgman, one half-plane at a time)."""
    def half(pts, inside, cut):
        out = []
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            if inside(a): out.append(a)
            if inside(a) != inside(b): out.append(cut(a, b))
        return out
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    pts = list(poly)
    for inside, cut in ((lambda p: p[0] >= x0, lambda a, b: lerp(a, b, (x0 - a[0]) / (b[0] - a[0]))), (lambda p: p[0] <= x1, lambda a, b: lerp(a, b, (x1 - a[0]) / (b[0] - a[0]))),
                        (lambda p: p[1] >= y0, lambda a, b: lerp(a, b, (y0 - a[1]) / (b[1] - a[1]))), (lambda p: p[1] <= y1, lambda a, b: lerp(a, b, (y1 - a[1]) / (b[1] - a[1])))):
        if not pts: break
        pts = half(pts, inside, cut)
    return pts if len(pts) >= 3 and abs(area2(pts)) > 1e-4 else None

def along(*lines, speed=IW_STREAM):
    """A flow field: the direction of the nearest segment of the guide polylines (x, y) through the water."""
    segs = [(a, b) for line in lines for a, b in zip(line, line[1:])]
    def f(p):
        best, dv = 1e9, (1.0, 0.0)
        for a, b in segs:
            vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
            t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
            d = math.hypot(p[0] - a[0] - vx * t, p[1] - a[1] - vy * t)
            if d < best: best, dv = d, (vx / math.sqrt(L2), vy / math.sqrt(L2))
        return (dv[0] * speed, dv[1] * speed)
    return f

def water_piece(name, banks, islands=(), dress=(), flow=None, depth=0.25, y=WSI, depth_at=None, loops=(), extra=(), seed=1, **meta):
    """A shaped piece of inland water. banks: the shore, in order round the water, as curves of control points,
    each ('turf' | 'rock' | 'sand', [points]); the gaps between one curve's end and the next's start are the
    mouths, left open. islands: closed curves of land in the water (turf on top). flow: a flow field (along()) or
    None for still water; the water is cut into 1.25 cells, each flowing its own way, and each taking depth_at(x, y)
    if given (a ford shallower, a pool deeper), else `depth`. extra: more regions (another level)."""
    def smooth(c, keep, passes=3):
        # soften sharp turns in the hand-placed shore (a bay's corner, a point) so it reads as one smooth bank;
        # the samples within `keep` of either end (a mouth's straight run) stay put
        c = list(c)
        for _ in range(passes):
            c = [c[i] if i < keep or i >= len(c) - keep else ((c[i - 1][0] + 2 * c[i][0] + c[i + 1][0]) / 4, (c[i - 1][1] + 2 * c[i][1] + c[i + 1][1]) / 4) for i in range(len(c))]
        return c
    curves = [(style, smooth(cr_spline(c), 17)) for style, c in banks]
    outline = [p for _, c in curves for p in c]
    lawn_left = area2(outline) < 0                  # walked clockwise round the water: the land on the left
    parts = []
    for k, (style, c) in enumerate(curves):
        path = shore_path(c, False, lawn_left)
        parts += rock_shore(path, seed + k) if style == 'rock' else turf_shore(path, seed + k, prof=SAND_PROF if style == 'sand' else INLAND_PROF)
    for k, isl in enumerate(islands):
        e = cr_spline(isl, closed=True)
        parts += turf_shore(shore_path(e, True, area2(e) > 0), seed + 20 + k, tufts_=0.5) + [('pxy', 'grass.202', e, WSI - 0.10, -0.066)]
    parts += list(dress)
    regions = []
    if flow is None and depth_at is None:
        regions.append(iw_reg(outline, y, None, depth))
    else:
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]
        gx0, gy0 = math.floor(min(xs) / H) * H, math.floor(min(ys) / H) * H
        gx = gx0
        while gx < max(xs):
            gy = gy0
            while gy < max(ys):
                c = clip_rect(outline, gx, gy, gx + H, gy + H)
                if c:
                    cx, cy = gx + H / 2, gy + H / 2
                    regions.append(iw_reg(c, y, flow((cx, cy)) if flow else None, depth_at(cx, cy) if depth_at else depth))
                gy += H
            gx += H
    regions += list(extra)
    return iw_piece(name, parts, water=regions, loop=list(loops) or None, **meta)

def mouth(x, y, axis, half=0.625, inner=0.5, side=1):
    """The three straight control points of one bank at a mouth: on the edge at (x, y), and `inner` into the piece.
    axis: the direction into the piece ((1, 0): the mouth is on the piece's -X edge); side +1 / -1 the bank on the
    axis's left or right. Returned in order from the edge inward."""
    ax, ay = axis; lx, ly = -ay, ax
    bx, by = x + lx * half * side, y + ly * half * side
    return [(bx, by), (bx + ax * inner / 2, by + ay * inner / 2), (bx + ax * inner, by + ay * inner)]

def rev(pts): return list(reversed(pts))

def foam_bobs(lst, z=WSI, amp=1, freq=0.8):
    """White water: a flat streak and a bobbing crown for each (x, y, w). Returns (parts, loops)."""
    parts, loops = [], []
    for x, y, w in lst:
        parts += iw_foam([(x + 0.10, y, w * 2.2, 0.06)], z0=z + 0.004, top=z + 0.012)
        bp, sp = iw_bob(x, y, w, w * 0.7, z + 0.004, z + 0.04, amp=amp, freq=freq); parts += bp; loops.append(sp)
    return parts, loops

# ---------------------------------------------------------------- streams: mouths 1.25 wide
def streams():
    P = []
    W3 = 3.75
    # Reach a (3 x 2 cells, mouths at the -X and +X edge centres): a pinch between boulders, a wide pool bulging
    # north with a rock islet, a narrow chute in white water, a pool south with a gravel bar pushing in from the north.
    fp, lp = foam_bobs([(1.25, 0.0, 0.10), (1.35, -0.18, 0.09)])
    P.append(water_piece('stream_reach_a',
        [('turf', mouth(-W3, 0, (1, 0), side=1) + [(-2.7, 0.55), (-2.2, 0.42), (-1.7, 1.15), (-1.1, 1.90), (-0.5, 2.05), (0.0, 1.30), (0.4, 0.55), (1.0, 0.32), (1.5, 0.45),
                   (2.0, 0.28), (2.5, 0.55), (2.9, 0.78)] + rev(mouth(W3, 0, (-1, 0), side=-1))),
         ('turf', mouth(W3, 0, (-1, 0), side=1) + [(2.9, -0.80), (2.5, -1.40), (2.0, -1.55), (1.5, -0.95), (1.0, -0.38), (0.4, -0.46), (0.0, -0.40), (-0.5, -0.62), (-1.1, -0.55),
                   (-1.7, -0.72), (-2.2, -0.36), (-2.7, -0.50)] + rev(mouth(-W3, 0, (1, 0), side=-1)))],
        islands=[[(-1.05, 0.85), (-0.70, 0.70), (-0.45, 0.95), (-0.65, 1.20), (-0.95, 1.15)]],
        dress=mossy(-2.2, 0.38, 0.24, 0.20, 0.26, 431) + mossy(-2.25, -0.40, 0.22, 0.18, 0.22, 432) + mossy(-0.75, 0.95, 0.18, 0.15, 0.20, 433, z0=-0.10)
              + mossy(0.95, 0.30, 0.20, 0.16, 0.22, 434) + mossy(1.05, -0.36, 0.18, 0.15, 0.20, 435) + mossy(2.7, -1.25, 0.26, 0.20, 0.24, 436)
              + pebbles(2.05, 0.12, 0.35, 0.18, 9, 437) + inland_reeds([(-1.6, 1.25, 5), (-0.2, 1.65, 4), (2.85, 0.68, 4), (-3.1, -0.52, 3), (0.2, -0.36, 3)]) + fp,
        flow=along([(-W3, 0), (-2.2, 0.03), (-1.2, 0.6), (0.2, 0.0), (1.2, 0.0), (2.2, -0.6), (W3, 0)]),
        depth_at=lambda x, y: 0.55 if (x < 0 and y > 0.4) or (x > 1.5 and y < -0.5) else 0.25, loops=lp, seed=441))
    # Reach b: an island splitting the stream into a narrow northern arm and a wider southern one, a still backwater
    # on the north bank, the arms joining in a riffle.
    fp, lp = foam_bobs([(1.75, 0.10, 0.09), (1.95, -0.15, 0.08)])
    P.append(water_piece('stream_reach_b',
        [('turf', mouth(-W3, 0, (1, 0), side=1) + [(-2.6, 1.00), (-1.9, 1.70), (-1.0, 1.95), (-0.2, 1.60), (0.6, 1.80), (1.4, 1.25), (2.1, 0.75), (2.75, 0.68)] + rev(mouth(W3, 0, (-1, 0), side=-1))),
         ('turf', mouth(W3, 0, (-1, 0), side=1) + [(2.75, -0.82), (2.1, -0.95), (1.4, -0.55), (0.6, -0.55), (-0.2, -1.05), (-1.0, -1.30), (-1.9, -0.90), (-2.6, -0.62)] + rev(mouth(-W3, 0, (1, 0), side=-1)))],
        islands=[[(-1.9, 0.35), (-1.0, 0.12), (0.0, 0.28), (0.6, 0.78), (0.0, 1.00), (-1.0, 0.98), (-1.7, 0.72)]],
        dress=mossy(-1.85, 0.38, 0.22, 0.18, 0.22, 451, z0=-0.10) + mossy(0.45, 0.80, 0.20, 0.16, 0.20, 452, z0=-0.10) + mossy(1.6, -0.55, 0.24, 0.18, 0.22, 453)
              + mossy(2.4, 0.70, 0.18, 0.14, 0.18, 454) + mossy(-2.7, -0.62, 0.20, 0.16, 0.20, 455)
              + inland_reeds([(-1.0, 1.75, 5), (-0.6, 1.80, 4), (0.4, 1.62, 4), (-1.2, 0.55, 3), (2.6, -0.80, 3)]) + fp,
        flow=along([(-W3, 0), (-1.0, -0.6), (0.6, -0.1), (2.0, 0.0), (W3, 0)], [(-1.9, 0.3), (-1.0, 1.45), (0.4, 1.2), (1.4, 0.4)]),
        depth_at=lambda x, y: 0.4 if y > 1.0 else 0.25, loops=lp, seed=461))
    # Reach c, the crossing: a broad shallow over gravel across the middle cell, 2.5 between banks that run straight
    # for 2.3, so path_stepstones_* (turned 90) or path_ford_a (its road across the stream) stands at the origin.
    P.append(water_piece('stream_reach_c',
        [('turf', mouth(-W3, 0, (1, 0), side=1) + [(-2.6, 0.80), (-1.9, 1.15), (-1.15, 1.25), (0.0, 1.25), (1.15, 1.25), (1.9, 1.05), (2.6, 0.75)] + rev(mouth(W3, 0, (-1, 0), side=-1))),
         ('turf', mouth(W3, 0, (-1, 0), side=1) + [(2.6, -0.85), (1.9, -1.20), (1.15, -1.25), (0.0, -1.25), (-1.15, -1.25), (-1.9, -1.00), (-2.6, -0.75)] + rev(mouth(-W3, 0, (1, 0), side=-1)))],
        dress=pebbles(-0.6, 0.85, 0.45, 0.25, 10, 471) + pebbles(0.7, -0.9, 0.5, 0.25, 10, 472) + mossy(2.3, 0.75, 0.22, 0.18, 0.22, 473) + mossy(-2.4, -0.72, 0.20, 0.16, 0.20, 474)
              + inland_reeds([(2.0, -1.0, 4), (-2.0, 0.95, 3)]),
        flow=along([(-W3, 0), (W3, 0)]), depth_at=lambda x, y: 0.1 if abs(x) < 1.4 else 0.25, seed=481))
    # Bend (2 x 2 cells): in at the -X edge on the south row (y -1.25), out at the +Y edge (glTF -Z) on the east
    # column (x 1.25); a gravel point bar on the inside, the outside cut under boulders and a pool.
    P.append(water_piece('stream_bend_a',
        [('turf', mouth(-2.5, -1.25, (1, 0), side=1) + [(-1.3, -0.45), (-0.55, 0.15), (0.2, 0.95)] + rev(mouth(1.25, 2.5, (0, -1), side=-1))),
         ('turf', mouth(1.25, 2.5, (0, -1), side=1) + [(2.15, 1.1), (1.95, 0.0), (1.3, -1.1), (0.2, -1.9), (-1.0, -2.0)] + rev(mouth(-2.5, -1.25, (1, 0), side=-1)))],
        dress=pebbles(-0.55, -0.35, 0.45, 0.22, 11, 491) + mossy(1.9, 0.5, 0.26, 0.20, 0.26, 492) + mossy(0.85, -1.55, 0.22, 0.18, 0.22, 493) + inland_reeds([(1.55, -0.9, 4), (-1.6, -1.55, 3)]),
        flow=along([(-2.5, -1.25), (-0.9, -1.0), (0.6, 0.1), (1.25, 1.4), (1.25, 2.5)]), depth_at=lambda x, y: 0.5 if x > 0.8 and y < 0.6 else 0.25, seed=501))
    # Fork and join (3 x 3 cells): in at the -X edge centre, out at +X and +Y (glTF -Z) edge centres, a pool at the
    # junction with a gravel islet. The join is the same banks with the +Y arm flowing in.
    fork_banks = [('turf', mouth(-W3, 0, (1, 0), side=1) + [(-2.5, 0.9), (-1.6, 1.4), (-0.9, 2.2)] + rev(mouth(0, W3, (0, -1), side=-1))),
                  ('turf', mouth(0, W3, (0, -1), side=1) + [(0.8, 2.5), (1.5, 1.6), (2.5, 1.0)] + rev(mouth(W3, 0, (-1, 0), side=-1))),
                  ('turf', mouth(W3, 0, (-1, 0), side=1) + [(2.4, -0.95), (1.2, -1.75), (0.0, -1.95), (-1.3, -1.45), (-2.5, -0.8)] + rev(mouth(-W3, 0, (1, 0), side=-1)))]
    fork_dress = (pebbles(0.65, 0.55, 0.30, 0.22, 10, 511) + mossy(-1.2, -1.35, 0.24, 0.18, 0.24, 512) + mossy(1.75, 1.45, 0.20, 0.16, 0.20, 513)
                  + inland_reeds([(-1.5, 1.25, 4), (2.2, -0.9, 4), (-0.5, 2.6, 3)]))
    deep = lambda x, y: 0.55 if math.hypot(x, y + 0.2) < 1.2 else 0.25
    P.append(water_piece('stream_fork_a', fork_banks, dress=fork_dress, flow=along([(-W3, 0), (0, -0.2), (W3, 0)], [(0, 0.3), (0, W3)]), depth_at=deep, seed=521))
    P.append(water_piece('stream_join_a', fork_banks, dress=fork_dress, flow=along([(-W3, 0), (0, -0.2), (W3, 0)], [(0, W3), (0, 0.3)]), depth_at=deep, seed=521))
    # Source (2 x 2 cells): a spring welling up in a deep round pool ringed with mossy boulders at its back, the
    # stream leaving at the +X edge on the south row.
    fp, lp = foam_bobs([(-0.75, 0.10, 0.12), (-0.95, -0.15, 0.09), (-0.55, -0.10, 0.08)], amp=1, freq=0.7)
    P.append(water_piece('stream_source_a',
        [('turf', mouth(2.5, -1.25, (-1, 0), side=-1) + [(1.2, -0.4), (0.6, 0.4), (0.0, 1.1), (-0.9, 1.35)]),
         ('rock', [(-0.9, 1.35), (-1.8, 0.9), (-2.0, 0.0), (-1.7, -0.9), (-0.9, -1.3)]),
         ('turf', [(-0.9, -1.3), (0.0, -1.45), (0.9, -1.8)] + rev(mouth(2.5, -1.25, (-1, 0), side=1)))],
        dress=inland_reeds([(0.4, 0.55, 4), (1.2, -1.55, 3)]) + fp,
        flow=along([(-0.8, 0.0), (1.0, -1.0), (2.5, -1.25)], speed=0.3), depth_at=lambda x, y: 0.8 if x < 0.3 else 0.25, loops=lp, seed=531))
    # End (2 x 2 cells): the stream from the -X edge (south row) running out into bog, the water spreading into
    # shallow fingers among reeds and bare mud.
    bog = [('pxy', 'dirt.202', hexa(x, y, w, d), -0.10, -0.068 + 0.001 * i) for i, (x, y, w, d) in enumerate(((1.6, -0.2, 0.9, 0.6), (1.2, 0.6, 0.6, 0.4), (1.9, -1.2, 0.6, 0.5), (0.6, -1.9, 0.7, 0.35)))]
    P.append(water_piece('stream_end_a',
        [('turf', mouth(-2.5, -1.25, (1, 0), side=1) + [(-1.3, -0.5), (-0.6, 0.1), (0.0, 0.6), (0.5, 0.4), (0.3, 0.0), (0.9, -0.2), (1.5, 0.2), (1.7, -0.2), (1.2, -0.8),
                   (1.5, -1.4), (1.0, -1.6), (0.2, -1.3), (-0.6, -1.7), (-1.3, -1.85)] + rev(mouth(-2.5, -1.25, (1, 0), side=-1)))],
        dress=bog + inland_reeds([(0.3, 0.35, 5), (0.9, 0.0, 4), (1.3, -0.4, 5), (1.1, -1.3, 4), (0.4, -1.4, 5), (-0.3, -1.5, 3), (1.5, -0.05, 3), (-0.4, 0.15, 3)])
              + [('pxy', 'steel.201', hexa(x, y, w, d), -0.10, -0.062 + 0.001 * i) for i, (x, y, w, d) in enumerate(((1.75, -0.55, 0.30, 0.18), (0.9, 0.85, 0.22, 0.12)))],
        flow=along([(-2.5, -1.25), (0.0, -0.6), (1.2, -0.5)], speed=0.2), depth=0.1, seed=541))
    # Fall: the stream coming off a rise (0.60) over a ledge of rock pillars, in two spills, into a deep pool below,
    # which leaves at the far edge. ground_slope_a's frame and origin (the rise's edge line; the high ground on
    # Blender -Y, glTF +Z): the upper mouth on the edge line, the slope span with a gully cut through it, then the pool
    # on the lawn over 3 x 2 cells to the far edge (y 5.0), its mouth at the middle.
    UP = RISE + WSI
    fl = [('ext', 'grass.202', [(-0.05, -0.12), (1.25, -0.12), (1.25, -0.095), (0.0, RISE), (-0.05, RISE)], -H, -0.78, 4),
          ('ext', 'grass.202', [(-0.05, -0.12), (1.25, -0.12), (1.25, -0.095), (0.0, RISE), (-0.05, RISE)], 0.78, H, 4)]
    for sx in (-1, 1):                                                        # the gully's walls: boulders stepping down
        for i, (y, rx, ry, z0, rz) in enumerate(((0.05, 0.30, 0.26, 0.10, 0.62), (0.42, 0.28, 0.24, -0.04, 0.55), (0.80, 0.30, 0.24, -0.14, 0.40), (1.15, 0.24, 0.20, -0.14, 0.26))):
            fl.append(round_stone(sx * (0.80 - 0.05 * (i % 2)), y, z0, rx, ry, rz, 900 + 10 * i + (sx > 0), mat='stone.217' if i % 2 else 'stone.209'))
        fl += [('pxy', 'pine', hexa(sx * 0.82, 0.08, 0.20, 0.12), 0.68, 0.73)]
    fl += [('stone.209', (-0.63, -0.02, -0.12), (0.63, 0.36, UP - 0.06), None)]                   # the upper pool's bed
    for x, rz in ((-0.62, 0.92), (-0.08, 0.98), (0.55, 0.88)):                                     # the ledge: three pillars
        fl += [round_stone(x, 0.46, -0.30, 0.16, 0.13, rz, 940 + int(x * 10), mat='stone.217'), round_stone(x + 0.05, 0.50, rz - 0.40, 0.12, 0.10, 0.22, 950 + int(x * 10), mat='stone.209')]
    fl += [('stone.215', (-0.62, 0.36, -0.30), (0.62, 0.44, UP + 0.02), None)]                    # the lip between them
    loops = []
    for x0, x1, seed in ((-0.50, -0.20, 3), (0.06, 0.42, 5)):                                     # two spills through the gaps
        fl += [('shallows.222', (x0, 0.44, WSI - 0.04), (x1, 0.50, UP + 0.01), None), ('bone.209', (x0, 0.38, UP - 0.01), (x1, 0.51, UP + 0.025), None)]
        fl += iw_pour_streaks(x0, x1, WSI, UP, 0.505, seed, period=0.20)
        loops.append(iw_pour_spec(x0, x1, WSI - 0.20, UP, 0.505, speed=1.4, period=0.20))
    fb, lb = foam_bobs([(-0.35, 0.65, 0.14), (0.24, 0.66, 0.15), (-0.05, 0.85, 0.10), (0.45, 0.95, 0.10), (-0.55, 1.0, 0.10)], amp=2, freq=0.7)
    fl += fb + iw_foam([(-0.2, 1.15, 0.6, 0.08), (0.3, 1.32, 0.4, 0.06), (-0.4, 1.45, 0.3, 0.05)]); loops += lb
    fall = water_piece('stream_fall_a',
        [('rock', [(-0.62, 0.55), (-1.4, 0.8), (-2.2, 1.4), (-2.4, 2.4)]),
         ('turf', [(-2.4, 2.4), (-2.1, 3.3), (-1.3, 3.8)] + rev(mouth(0, 5.0, (0, -1), side=-1))),
         ('turf', mouth(0, 5.0, (0, -1), side=1) + [(1.3, 3.9), (2.3, 3.2), (2.5, 2.2)]),
         ('rock', [(2.5, 2.2), (2.0, 1.2), (1.3, 0.75), (0.62, 0.55)])],
        dress=fl + mossy(-1.9, 2.0, 0.26, 0.20, 0.26, 961) + inland_reeds([(-1.8, 3.2, 4), (1.9, 3.4, 4)]),
        flow=along([(0, 0.6), (0, 2.4), (0, 5.0)], speed=0.35), depth_at=lambda x, y: 0.1 if y < 1.3 else (1.0 if y < 3.4 else 0.4), loops=loops, seed=971,
        extra=[iw_reg([(-0.63, 0.0), (0.63, 0.0), (0.63, 0.40), (-0.63, 0.40)], UP, (0, IW_STREAM * 0.6), 0.2)])
    P.append(fall)
    return P

# ---------------------------------------------------------------- ponds: shaped ponds, and an edge set for any rectangle
def bank_edge(L, seed, reach=0.45, extra=()):
    """A low turf bank along X (the edge frame, water on Blender -Y): its shore wanders out over the water up to
    `reach` and back to the tile line at both ends, turf covering the water region's straight edge behind it."""
    w = wob(seed, 1.0, (1, 2, 3))
    pts = [(-L / 2 + L * i / 16, -reach * math.sin(math.pi * i / 16) ** 2 * (0.6 + 0.4 * w(i / 16))) for i in range(17)]
    p = turf_shore(shore_path(pts, False, True), seed)
    p += [('pxy', 'grass.202', [(a[0], a[1] + 0.02), (b[0], b[1] + 0.02), (b[0], 0.02), (a[0], 0.02)], -0.13, -0.072) for a, b in zip(pts, pts[1:]) if min(a[1], b[1]) < -0.02]
    return p + list(extra)

def turf_fillet(r=0.7):
    """The water turning a convex corner at the origin (water in the -X, -Y quadrant): turf rounds it over the water."""
    arc = [(-r + r * math.cos(a), -r + r * math.sin(a)) for a in (math.pi / 2 * k / 8 for k in range(9))]
    fan = [('pxy', 'grass.202', [(0.02, 0.02), a, b], -0.13, -0.071) for a, b in zip(arc, arc[1:])]
    fan += [('pxy', 'grass.202', [(0.02, 0.02), (0.02, -r - 0.02), arc[0]], -0.13, -0.071), ('pxy', 'grass.202', [(0.02, 0.02), arc[-1], (-r - 0.02, 0.02)], -0.13, -0.071)]
    return turf_shore(shore_path(arc, False, False), 591) + fan

def banks_inland():
    """The kit's bank set (edge_bank_*) on inland water's style: water at WSI under a low turf bank. Same names,
    frames and origins as before: the edge frame with the water on +Z glTF (Blender -Y); corners on the corner of
    the two edge lines."""
    P = []
    P.append(iw_piece('edge_bank_a', bank_edge(2.5, 701, 0.40, mossy(-0.55, -0.35, 0.22, 0.18, 0.22, 702) + pebbles(0.6, -0.30, 0.45, 0.12, 8, 703))))
    P.append(iw_piece('edge_bank_b', bank_edge(2.5, 705, 0.50, inland_reeds([(-0.75, -0.55, 5), (-0.45, -0.62, 3), (0.60, -0.50, 4)]))))
    P.append(iw_piece('edge_bank_c', bank_edge(2.5, 707, 0.30, tufts([(-0.30, 0.04, 0.30, 0.16, -0.01), (0.80, 0.02, 0.24, 0.14, -0.02)]) + pebbles(-0.7, -0.25, 0.4, 0.12, 7, 708))))
    P.append(iw_piece('edge_bank_short_a', bank_edge(1.25, 709, 0.25)))
    P.append(iw_piece('edge_bank_corner_out_a', turf_fillet() + inland_reeds([(-0.75, -0.55, 4)])))
    P.append(iw_piece('edge_bank_corner_in_a', mossy(-0.20, -0.20, 0.22, 0.18, 0.22, 711) + inland_reeds([(-0.55, -0.15, 3)])))
    # the pond's corner rounded: the shore on a quarter circle of radius 2.5 round (-2.5, -2.5), taking the place of
    # both runs' last 2.5 and the outer corner; turf fills the cell corner the curve leaves dry, so a rectangular
    # water region still works
    C = -2.5
    arc = cr_spline([on_arc(C, C, 2.5, math.pi / 2 * k / 6) for k in range(7)])
    co = turf_shore(shore_path(arc, False, False), 713)
    for k in range(12):
        q0 = tuple(min(0.0, v) for v in on_arc(C, C, 2.62, math.pi / 2 * k / 12)); q1 = tuple(min(0.0, v) for v in on_arc(C, C, 2.62, math.pi / 2 * (k + 1) / 12))
        co.append(('pxy', 'grass.202', [q0, q1, (0.0, 0.0)], -0.14, -0.06))
    co += mossy(*on_arc(C, C, 2.2, 0.5), 0.22, 0.18, 0.22, 714) + inland_reeds([(*on_arc(C, C, 1.95, 1.1), 5)])
    P.append(iw_piece('edge_bank_curve_out_a', co))
    # a lawn corner (a spit or a bay's mouth) rounded: the shore round (2.5, 2.5), the water outside the circle
    C = 2.5
    arc = cr_spline([on_arc(C, C, 2.5, math.pi + math.pi / 2 * k / 6) for k in range(7)])
    P.append(iw_piece('edge_bank_curve_in_a', turf_shore(shore_path(arc, False, True), 715) + mossy(*on_arc(C, C, 2.75, 3.95), 0.20, 0.16, 0.20, 716)))
    # a run whose shore wanders further out, in a spit, with reeds: mirror it (scale x -1) for a second
    P.append(iw_piece('edge_bank_ragged_a', bank_edge(2.5, 717, 0.65, inland_reeds([(0.3, -0.8, 5), (0.6, -0.7, 3)]) + mossy(-0.4, -0.55, 0.20, 0.16, 0.20, 718))))
    return P

def ponds():
    P = []
    # a: three cells by two, a bay on its north shore, an island of turf with a stone and reeds; no mouths
    P.append(water_piece('pond_shape_a',
        [('turf', [(-3.0, -0.6), (-2.6, -1.6), (-1.5, -2.0), (-0.3, -1.7), (0.6, -2.05), (1.9, -1.9), (2.9, -1.2), (3.15, -0.1), (2.7, 0.9), (1.6, 1.3),
                   (0.9, 1.95), (-0.2, 1.8), (-0.9, 1.0), (-1.9, 1.5), (-2.9, 0.9), (-3.0, -0.6)])],
        islands=[[(1.0, -0.55), (1.45, -0.95), (1.95, -0.70), (1.85, -0.25), (1.35, -0.15)]],
        dress=mossy(1.55, -0.55, 0.22, 0.18, 0.22, 413, z0=-0.10) + mossy(-2.7, -0.4, 0.34, 0.26, 0.30, 414) + mossy(2.75, 0.7, 0.24, 0.20, 0.22, 415) + mossy(-0.25, -1.65, 0.18, 0.15, 0.18, 416)
              + inland_reeds([(-0.9, 1.25, 5), (-0.55, 1.15, 4), (-2.55, 1.10, 4), (2.9, -0.9, 5), (1.2, -0.25, 3)]),
        depth=0.7, seed=411))
    # b: four cells by three, a stream in (the -X edge, the middle row) and out (the -Y edge, glTF +Z, on the column
    # second from +X); coves to the north, a rocky point to the east, an island, reed beds
    P.append(water_piece('pond_shape_b',
        [('turf', mouth(-5.0, 0, (1, 0), side=1) + [(-4.1, 0.9), (-3.4, 2.4), (-2.3, 2.85), (-1.5, 2.3), (-0.6, 3.2), (0.8, 3.25), (1.6, 2.55), (2.6, 2.8), (3.7, 2.2), (4.3, 1.1)]),
         ('rock', [(4.3, 1.1), (3.85, -0.15), (4.5, -1.3), (4.0, -2.4)]),
         ('turf', [(4.0, -2.4), (2.9, -2.55), (2.3, -2.8)] + rev(mouth(1.25, -3.75, (0, 1), side=-1))),
         ('turf', mouth(1.25, -3.75, (0, 1), side=1) + [(0.2, -2.75), (-0.8, -2.95), (-1.8, -3.25), (-2.9, -2.70), (-3.4, -1.75), (-4.0, -0.95)] + rev(mouth(-5.0, 0, (1, 0), side=-1)))],
        islands=[[(1.7, 0.35), (2.2, -0.05), (2.85, 0.25), (2.75, 0.85), (2.1, 1.05)]],
        dress=mossy(2.3, 0.45, 0.26, 0.20, 0.24, 424, z0=-0.10) + mossy(-3.5, -1.65, 0.28, 0.22, 0.26, 428) + mossy(-1.3, 2.35, 0.20, 0.16, 0.20, 429)
              + inland_reeds([(-0.5, 2.85, 5), (-0.1, 2.95, 4), (0.4, 2.90, 5), (-2.6, 2.55, 4), (-2.4, -2.95, 5), (-1.9, -3.0, 4), (3.6, 1.95, 4), (2.9, 1.0, 3)]),
        depth_at=lambda x, y: 0.25 if (x < -3.6 or y < -2.6) else 0.8, seed=421))
    # c: a rock pool, three cells by three: dark stacked rock round most of it, deep, a stream in at the +Y edge
    # (glTF -Z) and out at the -Y edge, both at the middle column
    P.append(water_piece('pond_shape_c',
        [('rock', mouth(0, 3.75, (0, -1), side=-1) + [(-1.2, 2.6), (-2.4, 2.4), (-3.0, 1.2), (-2.9, -0.4), (-2.3, -1.6)]),
         ('turf', [(-2.3, -1.6), (-1.3, -2.4)] + rev(mouth(0, -3.75, (0, 1), side=1))),
         ('turf', mouth(0, -3.75, (0, 1), side=-1) + [(1.4, -2.3), (2.4, -1.9)]),
         ('rock', [(2.4, -1.9), (3.0, -0.6), (2.8, 0.9), (2.1, 2.2), (1.1, 2.7)] + rev(mouth(0, 3.75, (0, -1), side=1)))],
        dress=mossy(-1.6, 0.6, 0.30, 0.24, 0.30, 551) + mossy(1.9, -0.3, 0.24, 0.20, 0.24, 552) + inland_reeds([(-1.2, -1.85, 4), (1.1, -2.0, 4)]),
        flow=along([(0, 3.75), (0, 1.0), (0, -1.5), (0, -3.75)], speed=0.15), depth_at=lambda x, y: 0.25 if abs(y) > 2.3 else 1.0, seed=561))
    # The edge set, for a pond of any shape on the cell grid: the pond's water is the scene's region (inland, at
    # WSI), and these dress its sides. Edge frame (as edge_bank_a: the water on +Z glTF, Blender -Y). The shore wanders
    # out over the water up to `reach` and back to the tile line at both ends, turf covering the region's edge.
    edge = bank_edge
    P.append(iw_piece('pond_edge_a', edge(2.5, 581, extra=mossy(0.6, -0.40, 0.22, 0.18, 0.22, 582))))
    P.append(iw_piece('pond_edge_b', edge(2.5, 583, 0.55, inland_reeds([(-0.6, -0.70, 5), (-0.25, -0.75, 4), (0.4, -0.65, 5)]))))
    P.append(iw_piece('pond_edge_c', edge(2.5, 585, 0.30, pebbles(0.0, -0.45, 0.6, 0.15, 12, 586) + mossy(-0.8, -0.35, 0.20, 0.16, 0.20, 587))))
    P.append(iw_piece('pond_edge_short_a', edge(1.25, 589, 0.25)))
    # outer corner (the water turns a convex corner): a quarter of turf rounds it over the water
    arc = [(-0.7 + 0.7 * math.cos(a), -0.7 + 0.7 * math.sin(a)) for a in (math.pi / 2 * k / 8 for k in range(9))]   # (0, -0.7) round to (-0.7, 0)
    fan = [('pxy', 'grass.202', [(0.02, 0.02), a, b], -0.13, -0.071) for a, b in zip(arc, arc[1:])] + [('pxy', 'grass.202', [(0.02, 0.02), (0.02, -0.72), arc[0]], -0.13, -0.071),
                                                                                                    ('pxy', 'grass.202', [(0.02, 0.02), arc[-1], (-0.72, 0.02)], -0.13, -0.071)]
    P.append(iw_piece('pond_corner_out_a', turf_shore(shore_path(arc, False, False), 591) + fan + inland_reeds([(-0.75, -0.55, 4)])))
    # inner corner (a spit of lawn into the pond): the runs already meet at the tip; a boulder and reeds dress it
    P.append(iw_piece('pond_corner_in_a', mossy(-0.20, -0.20, 0.22, 0.18, 0.22, 594) + inland_reeds([(-0.55, -0.15, 3)])))
    return P

# ---------------------------------------------------------------- rivers: mouths 5.0 wide on a grid line
def rivers():
    P = []
    R5 = 2.5
    def rmouth(x, y, axis, side): return mouth(x, y, axis, half=R5, inner=1.0, side=side)
    # Reach a (4 x 3 cells, mouths at the -X and +X edges on the middle grid line): narrowing to 3.6 past a rocky
    # bank, opening to 6 round a gravel bar with a turf top, reed beds in the slack water
    P.append(water_piece('river_reach_a',
        [('turf', rmouth(-5, 0, (1, 0), 1) + [(-3.2, 2.9), (-2.2, 3.3), (-1.0, 2.6)]), ('rock', [(-1.0, 2.6), (0.2, 1.7), (1.2, 1.9)]),
         ('turf', [(1.2, 1.9), (2.4, 2.9), (3.4, 2.7)] + rev(rmouth(5, 0, (-1, 0), -1))),
         ('turf', rmouth(5, 0, (-1, 0), 1) + [(3.2, -2.0), (2.2, -1.6), (1.2, -2.4), (0.0, -3.3), (-1.2, -3.0), (-2.4, -2.2), (-3.4, -2.3)] + rev(rmouth(-5, 0, (1, 0), -1)))],
        islands=[[(0.5, -1.0), (1.3, -1.45), (2.2, -1.25), (2.0, -0.75), (1.1, -0.6)]],
        dress=pebbles(1.3, -0.95, 1.0, 0.45, 16, 601) + mossy(0.4, 1.55, 0.30, 0.24, 0.32, 602) + mossy(-3.6, -2.0, 0.26, 0.20, 0.24, 603)
              + inland_reeds([(-2.3, 2.9, 5), (-1.9, 3.0, 4), (-0.6, -2.85, 5), (0.0, -3.0, 4), (3.0, 2.4, 4)]),
        flow=along([(-5, 0), (0, 0.4), (2.5, 0.6), (5, 0)], [(0, -2.2), (2.5, -1.9)], speed=IW_RIVER), depth_at=lambda x, y: 0.9 if abs(y - 0.2) < 1.3 else 0.5, seed=611))
    # Reach b: a long pool with a still backwater bay on the north bank and boulders across a riffle at the tail
    fp, lp = foam_bobs([(2.6, 0.8, 0.12), (2.8, -0.4, 0.12), (2.5, -1.4, 0.10), (2.9, 1.6, 0.10)])
    P.append(water_piece('river_reach_b',
        [('turf', rmouth(-5, 0, (1, 0), 1) + [(-3.0, 2.2), (-2.0, 1.7), (-1.0, 2.0), (-0.4, 3.0), (0.6, 3.4), (1.4, 2.9), (2.4, 2.4), (3.4, 2.6)] + rev(rmouth(5, 0, (-1, 0), -1))),
         ('turf', rmouth(5, 0, (-1, 0), 1) + [(3.2, -2.8), (2.0, -3.3)]), ('rock', [(2.0, -3.3), (1.0, -2.8), (0.0, -2.0), (-1.0, -1.8)]),
         ('turf', [(-1.0, -1.8), (-2.0, -2.0), (-3.0, -2.4)] + rev(rmouth(-5, 0, (1, 0), -1)))],
        dress=fp + mossy(2.55, 0.2, 0.26, 0.20, 0.30, 621) + mossy(2.75, -1.0, 0.30, 0.24, 0.32, 622) + mossy(2.45, 1.25, 0.22, 0.18, 0.24, 623) + mossy(2.7, 2.0, 0.20, 0.16, 0.22, 624)
              + inland_reeds([(0.0, 2.9, 5), (0.5, 3.0, 4), (-0.5, 2.6, 4), (-2.6, -2.1, 4)]) + pebbles(-2.4, 1.6, 0.5, 0.2, 10, 625),
        flow=along([(-5, 0), (2.0, 0.0), (5, 0)], speed=IW_RIVER), depth_at=lambda x, y: 0.3 if x > 2.0 or y > 2.2 else 0.85, loops=lp, seed=631))
    # Bend (5 x 5 cells): in at the -X edge (its mouth on the grid line y -1.25), out at the +Y edge (glTF -Z, on
    # x 1.25), turning left round a gravel point bar; mirror it (scale x -1) for a right turn
    E = 6.25
    P.append(water_piece('river_bend_a',
        [('turf', rmouth(-E, -1.25, (1, 0), 1) + [(-4.0, 1.6), (-2.8, 2.4), (-1.9, 3.4), (-1.4, 4.6)] + rev(rmouth(1.25, E, (0, -1), -1))),
         ('turf', rmouth(1.25, E, (0, -1), 1) + [(4.2, 3.6), (3.9, 1.6)]), ('rock', [(3.9, 1.6), (3.0, -0.4), (1.4, -2.2)]),
         ('turf', [(1.4, -2.2), (-0.6, -3.6), (-2.8, -4.2), (-4.4, -3.9)] + rev(rmouth(-E, -1.25, (1, 0), -1)))],
        dress=pebbles(-2.6, 2.0, 1.0, 0.5, 18, 641) + mossy(3.2, 0.6, 0.32, 0.26, 0.34, 642) + mossy(2.2, -1.4, 0.28, 0.22, 0.28, 643) + mossy(-1.0, -3.6, 0.22, 0.18, 0.22, 644)
              + inland_reeds([(-4.6, 1.5, 5), (-1.7, 4.3, 4), (0.0, -3.4, 4)]),
        flow=along([(-E, -1.25), (-2.0, -0.9), (0.6, 1.2), (1.25, 3.4), (1.25, E)], speed=IW_RIVER), depth_at=lambda x, y: 0.4 if math.hypot(x + E, y - E) < 6.0 else 0.9, seed=651))
    # Fork and join (5 x 5 cells): in at -X (mouth on y -1.25), out at +X (y -1.25) and +Y (glTF -Z, on x 1.25), a
    # gravel island at the split
    fork = [('turf', rmouth(-E, -1.25, (1, 0), 1) + [(-3.8, 1.8), (-2.4, 2.9), (-1.5, 4.2)] + rev(rmouth(1.25, E, (0, -1), -1))),
            ('turf', rmouth(1.25, E, (0, -1), 1) + [(4.0, 4.0), (4.6, 2.6)] + rev(rmouth(E, -1.25, (-1, 0), -1))),
            ('turf', rmouth(E, -1.25, (-1, 0), 1) + [(3.8, -4.4), (1.8, -4.9)]), ('rock', [(1.8, -4.9), (-0.4, -4.7), (-2.6, -4.3)]),
            ('turf', [(-2.6, -4.3), (-4.4, -3.9)] + rev(rmouth(-E, -1.25, (1, 0), -1)))]
    fdress = pebbles(1.2, 0.6, 0.9, 0.6, 18, 661) + mossy(0.0, -4.2, 0.30, 0.24, 0.30, 662) + inland_reeds([(-1.6, 3.6, 5), (4.1, 2.8, 4)])
    fisl = [[(0.6, 0.2), (1.5, -0.1), (2.2, 0.5), (1.6, 1.2), (0.8, 1.0)]]
    deepf = lambda x, y: 0.9 if abs(y + 1.25) < 1.6 or (abs(x - 1.25) < 1.6 and y > 0) else 0.45
    P.append(water_piece('river_fork_a', fork, islands=fisl, dress=fdress, flow=along([(-E, -1.25), (E, -1.25)], [(1.25, 0.5), (1.25, E)], speed=IW_RIVER), depth_at=deepf, seed=671))
    P.append(water_piece('river_join_a', fork, islands=fisl, dress=fdress, flow=along([(-E, -1.25), (E, -1.25)], [(1.25, E), (1.25, 0.5)], speed=IW_RIVER), depth_at=deepf, seed=671))
    # Mouth onto a beach (4 cells across by 2): edge_shore_a's frame, the shore line along X at y 0, the sea on
    # Blender -Y (glTF +Z); the river comes down from the +Y edge (its mouth on x 0, glTF z -5) and runs out over a
    # bar onto the beach, its banks turning to sand. The beach either side is edge_shore_a's, to the piece's ends
    # at x +-5, so shore spans carry on from it. The river is inland water down to the bar; below it the channel is
    # at the sea's level (-0.30), as the sea's region is.
    ms = []
    for c in (-3.75, -1.25, 1.25, 3.75):                                                           # the beach, as shore spans, cut back to the channel
        lo, hi = (-5.0, -1.9) if c < 0 else (1.9, 5.0)
        ms += clip_x(shift(shore_run(), c), lo, hi)
    ms += [('slab', 'dirt.206', [(sx * 1.9, 0.6, -0.04), (sx * 1.1, 0.6, WS - 0.10), (sx * 1.1, -1.5, WS - 0.14), (sx * 1.9, -1.5, -0.42)], 0.06, 3) for sx in (-1, 1)]   # the channel's sand flanks
    fb, lb = foam_bobs([(-0.8, 0.66, 0.14), (0.0, 0.62, 0.16), (0.8, 0.68, 0.14)], z=WSI)
    ms += fb + iw_foam([(-1.0, 0.55, 0.6, 0.08), (0.4, 0.48, 0.8, 0.08), (0.0, -1.25, 1.8, 0.10)], z0=WS + 0.004, top=WS + 0.012)
    ms += [('dirt.206', (-1.3, 0.45, WS - 0.20), (1.3, 0.75, WSI - 0.03), None)]                  # the bar the river spills over
    P.append(water_piece('river_mouth_a',
        [('sand', [(-1.9, 0.6), (-2.2, 1.6), (-2.5, 2.6)] + rev(rmouth(0, 5.0, (0, -1), -1))),
         ('sand', rmouth(0, 5.0, (0, -1), 1) + [(2.5, 2.6), (2.2, 1.6), (1.9, 0.6)])],
        dress=ms, flow=along([(0, 5.0), (0, 1.0)], speed=IW_RIVER), depth_at=lambda x, y: 0.3 if y < 2.0 else 0.7, loops=lb, seed=681,
        extra=[iw_reg([(-1.9, -1.5), (1.9, -1.5), (1.9, 1.0), (-1.9, 1.0)], WS, (0, -0.15), None, inland=False)]))
    # Mouth between quays (4 cells across by 2): edge_quay_a's frame, the quay line along X at y 0, the harbour on
    # Blender -Y; the river comes down between dressed stone walls from the +Y edge and spills over a stone sill into
    # the harbour. The quay walls either side run to the piece's ends at x +-5, so edge_quay spans carry on from it.
    mq = []
    for sx in (-1, 1):
        lo, hi = sorted((sx * 5.0, sx * 2.9))
        mq += [('stone.001', (lo, -0.02, BED), (hi, 0.40, -0.02), 'x'), ('stone.001', (lo, -0.08, -0.02), (hi, 0.40, 0.06), 'x')]        # the harbour quay
        a, b = sorted((sx * 2.5, sx * 2.9))
        mq += [('stone.001', (a, -0.02, BED), (b, 5.0, -0.02), 'y'), ('stone.001', (min(a, b) - (0.04 if sx < 0 else 0.0), -0.08, -0.02), (max(a, b) + (0.0 if sx < 0 else 0.04), 5.0, 0.06), 'y')]   # the river walls
        mq += [('pxy', 'stone.001', octo_(sx * 2.7, 0.2, 0.26), -0.02, 0.14)]                    # a pier block on the corner
    mq += [('stone.001', (-2.5, 0.55, BED), (2.5, 0.85, WSI + 0.03), 'x')]                          # the sill
    mq += [('shallows.222', (-2.5, 0.48, WS - 0.02), (2.5, 0.55, WSI + 0.01), None)]                   # the spill over it
    mq += iw_pour_streaks(-2.5, 2.5, WS, WSI, 0.475, 7, period=0.14)
    fb, lb = foam_bobs([(-1.6, 0.30, 0.14), (-0.5, 0.25, 0.16), (0.6, 0.30, 0.14), (1.7, 0.26, 0.15)], z=WS)
    mq += fb
    P.append(iw_piece('river_mouth_quay_a', mq,
        water=[iw_reg([(-2.5, 0.85), (2.5, 0.85), (2.5, 5.0), (-2.5, 5.0)], WSI, (0, -IW_RIVER), 0.7), iw_reg([(-2.5, -0.3), (2.5, -0.3), (2.5, 0.55), (-2.5, 0.55)], WS, (0, -0.15), None, inland=False)],
        loop=lb + [iw_pour_spec(-2.5, 2.5, WS - 0.14, WSI, 0.475, speed=1.0, period=0.14)]))
    return P

RV = 0.625                                     # an end slice's half run
# ---------------------------------------------------------------- waterfalls: slices in width and height
# The cliff's frame (edge_cliff_a, cliff_sea_h24_a): the edge line along X, the high ground on Blender -Y (glTF +Z),
# the face toward glTF -Z. Width: slices like the river's, l and r 1.25, mids 2.5, so a fall is as wide as the river
# above it. Height: one sheet per 1.20 of cliff. Water to water, the drop is the cliff's height, so:
# - waterfall_lip_*: on the upper level at the edge line (its origin at y = the cliff's height): the brink, the
#   river's water rolling over a wet sill in a smooth tongue that curls down 0.32 in front of the face;
# - waterfall_sheet_*: origin on the edge line at the foot (y 0 for the lowest, + 1.20 each above), the sheet from
#   -0.16 (the water below, WSI) to 1.04 (the water above, under the lip's tongue), wet rock behind. One for edge_cliff_*
#   (1.20), two for cliff_sea_h24_* (2.40). Its streaks `pour`; every sheet runs in step, so stacked sheets join;
# - waterfall_pool_*: on the lower ground at the edge line: the boil, foam rings and spray at the foot. They lie on
#   the mouth of the river reach below, which carries the water.
WF_Y0, WF_Y1 = 0.31, 0.37                    # the sheet, plumb so sheets stack
WF_F = WF_Y1 + 0.005                          # its streak layer
MATS['shallows.222'] = 'ground/falls'          # falling water: light, streaked down its length
def wf_tongue(x0, x1, mat='shallows.222', n=6):
    """The river rolling over the brink: from the surface at the edge line down 0.32, curling to the sheet's face."""
    pts = [(0.37 * (i / n) ** 0.8, WSI + 0.004 - 0.32 * (i / n) ** 2) for i in range(n + 1)]
    return [('slab', mat, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], 0.05, 3) for (ya, za), (yb, zb) in zip(pts, pts[1:])]

def wf_lip(x0, x1, seed, rocks_=()):
    """The brink: a wet sill under the water, the tongue, a curl of white breaking along the edge."""
    r = random.Random(seed)
    p = [('stone.217', (x0, -0.45, BED), (x1, 0.08, WSI - 0.05), None)] + wf_tongue(x0, x1)
    x = x0
    while x < x1 - 0.06:
        w = r.uniform(0.18, 0.34); cx = min(x + w / 2, x1 - w / 2)
        p.append(('pxy', 'bone.201', hexa(cx, r.uniform(0.03, 0.10), w, r.uniform(0.09, 0.15)), WSI - 0.03, WSI + 0.02 + 0.025 * r.random()))
        x += w * 0.8
    for x, w in rocks_:
        p.append(round_stone(x, 0.02, WSI - 0.25, w / 2, 0.17, 0.42, 1000 + int(x * 10), mat='stone.217'))
    return p

def wf_side(sx, z0, z1, seed, turf_top=None):
    """Stacked dark wet boulders closing a fall's side against the cliff beside it (sx -1 for the _l slices),
    straddling the sheet's ragged edge, moss on some crowns; on the lip, turf and a tuft on top."""
    r = random.Random(seed); p = []
    z = z0
    while z < z1 - 0.12:
        for k in range(2):
            x = sx * r.uniform(0.52, 0.86); y = r.uniform(0.02, 0.46); rx = r.uniform(0.18, 0.30); rz = r.uniform(0.28, 0.46)
            p.append(round_stone(x, y, z, rx, rx * 0.9, min(rz, z1 - z + 0.05), seed * 31 + int(z * 100) + k, mat='stone.217' if r.random() < 0.6 else 'stone.209'))
            if r.random() < 0.35:
                p.append(('pxy', 'pine', hexa(x, y + 0.02, rx, rx * 0.7), z + rz * 0.86, z + rz * 0.86 + 0.035))
        z += r.uniform(0.30, 0.42)
    if turf_top is not None:
        lo, hi = sorted((sx * 1.0, sx * 0.45))
        p += [('grass.202', (lo, -0.70, turf_top - 0.06), (hi, 0.06, turf_top + 0.03), None)] + tufts([(sx * 0.7, -0.3, 0.26, 0.14, turf_top + 0.05)])
    return p

def wf_sheet(x0, x1, seed):
    """A sheet module: dark wet rock behind, the light streaked sheet, long light streaks that pour."""
    rnd = random.Random(seed); p = []
    x = x0
    while x < x1 - 1e-6:
        w = min(x1 - x, rnd.uniform(0.35, 0.60)); f = rnd.uniform(0.12, 0.24)
        p.append(('pxy', 'stone.217', chamfer(x, -0.45, x + w, f, 0.05), BED, WSI + 1.20)); x += w
    p.append(('shallows.222', (x0, WF_Y0, WSI - 0.06), (x1, WF_Y1, WSI + 1.20), None))
    p += iw_pour_streaks(x0, x1, WSI, WSI + 1.20, WF_F, seed + 7, period=0.60, gap=(0.14, 0.34), ln=(0.26, 0.44))
    return p, iw_pour_spec(x0, x1, WSI - 0.60, WSI + 1.20, WF_F, speed=2.4, period=0.60)

def wf_pool(x0, x1, seed, rocks_=()):
    """The foot: a cloud of white foam against the sheet, hiding its foot, spray that bobs over it, broken rings
    spreading out over the pool, boulders."""
    rnd = random.Random(seed); p, loops = [], []
    x = x0
    while x < x1 - 0.1:                                                                                    # the cloud, in tiers
        w = rnd.uniform(0.34, 0.52); cx = min(x + w / 2, x1 - 0.1); y = 0.50 + rnd.uniform(-0.04, 0.10)
        p += [('pxy', 'bone.201', hexa(cx, y, w, 0.40), WSI - 0.02, WSI + 0.10 + 0.002 * (len(p) % 5)),
              ('pxy', 'bone.201', hexa(cx + 0.03, y - 0.04, w * 0.7, 0.28), WSI + 0.08, WSI + 0.20 + 0.04 * rnd.random())]
        x += w * 0.7
    for i in range(max(1, int((x1 - x0) / 0.45))):                                                         # spray crowns that bob
        xx = x0 + 0.22 + i * 0.45 + rnd.uniform(-0.06, 0.06)
        bp, sp = iw_bob(xx, 0.48 + rnd.uniform(0, 0.08), 0.24, 0.18, WSI + 0.16, WSI + 0.34 + 0.06 * rnd.random(), amp=2, freq=0.6, mat='bone.201'); p += bp; loops.append(sp)
    for i in range(int((x1 - x0) / 0.40)):                                                                 # rings drifting off
        xx = x0 + 0.2 + i * 0.40 + rnd.uniform(-0.1, 0.1)
        p += iw_foam([(xx, 0.95 + rnd.uniform(0, 0.35), rnd.uniform(0.22, 0.40), 0.07), (xx + 0.15, 1.45 + rnd.uniform(0, 0.4), rnd.uniform(0.14, 0.28), 0.06)], mat='bone.201')
    for x, y, w, top in rocks_:
        p += [round_stone(x, y, WSI - 0.14, w / 2, w * 0.4, top - WSI + 0.14, 1100 + int(x * 10 + y), mat='stone.217')]
    return p, loops

def waterfalls():
    P = []
    for side, sx in (('l', -1), ('r', 1)):
        lo, hi = (-0.45, RV) if sx < 0 else (-RV, 0.45)
        P.append(iw_piece(f'waterfall_lip_{side}', wf_lip(lo, hi, 3 + (sx > 0)) + wf_side(sx, -0.40, 0.10, 5 + (sx > 0), turf_top=0.0)))
        sh, spec = wf_sheet(lo, hi, 21 + (sx > 0))
        P.append(iw_piece(f'waterfall_sheet_{side}', sh + wf_side(sx, WSI - 0.10, WSI + 1.20, 7 + (sx > 0)), loop=[spec]))
        pl, loops = wf_pool(lo, hi, 41 + (sx > 0), rocks_=((sx * 0.62, 0.70, 0.46, WSI + 0.22), (sx * 0.40, 1.35, 0.28, WSI + 0.10)))
        P.append(iw_piece(f'waterfall_pool_{side}', pl, loop=loops))
    P.append(iw_piece('waterfall_lip_mid_a', wf_lip(-H, H, 11)))
    P.append(iw_piece('waterfall_lip_mid_b', wf_lip(-H, H, 12, rocks_=((-0.55, 0.32), (0.70, 0.26)))))
    sm_, spec_m = wf_sheet(-H, H, 31)
    P.append(iw_piece('waterfall_sheet_mid_a', sm_, loop=[spec_m]))
    pm, loops_m = wf_pool(-H, H, 51, rocks_=((0.85, 1.75, 0.34, WSI + 0.12),))
    P.append(iw_piece('waterfall_pool_mid_a', pm, loop=loops_m))
    return P


def inland_water():
    P = streams() + ponds() + rivers() + waterfalls()
    iw_meta()
    return P

# ---------------------------------------------------------------- inland water: metadata
def iw_meta():
    def E(x, z, f, w): return {'at': [x, 0, z], 'facing': f, 'width': w}
    W_, E_, N_, S_ = [-1, 0, 0], [1, 0, 0], [0, 0, -1], [0, 0, 1]
    def m(slot, size, footprint, ends, note, **kw):
        return dict({'slot': slot, 'size': size, 'footprint': footprint, 'surface': 'water', 'walkable': False, 'water_surface': WSI,
                     'origin': 'centre of its footprint (a block of whole cells), at ground', 'ends': ends, 'note': note}, **kw)
    S, R = 1.25, 5.0
    notes = {
        'stream_reach_a': m('water_stream', [7.5, 0.4], [7.5, 5.0], [E(-3.75, 0, W_, S), E(3.75, 0, E_, S)],
            'A stream reach, 3 x 2 cells: a pinch between boulders, a pool bulging north with a rock islet, a narrow chute in white water, a pool south with a gravel bar'),
        'stream_reach_b': m('water_stream', [7.5, 0.4], [7.5, 5.0], [E(-3.75, 0, W_, S), E(3.75, 0, E_, S)], 'A stream reach split round an island into a narrow arm and a wide one, a still backwater, a riffle where they join'),
        'stream_reach_c': m('water_stream', [7.5, 0.4], [7.5, 5.0], [E(-3.75, 0, W_, S), E(3.75, 0, E_, S)],
            'The crossing: the stream broadening to a shallow 2.5 across over gravel in the middle cell, its banks straight there, so path_stepstones_* (turned 90) or path_ford_a (its road across the stream) stands at the origin'),
        'stream_bend_a': m('water_stream', [5.0, 0.4], [5.0, 5.0], [E(-2.5, 1.25, W_, S), E(1.25, -2.5, N_, S)],
            'A bend, 2 x 2 cells: in at -X on the +Z row, out at -Z on the +X column; a gravel point bar inside, a pool under boulders outside. Mirror it (scale x -1) for the other hand'),
        'stream_fork_a': m('water_stream', [7.5, 0.4], [7.5, 7.5], [E(-3.75, 0, W_, S), E(3.75, 0, E_, S), E(0, -3.75, N_, S)], 'A fork, 3 x 3 cells: in at -X, out at +X and -Z, a pool at the split with a gravel islet'),
        'stream_join_a': m('water_stream', [7.5, 0.4], [7.5, 7.5], [E(-3.75, 0, W_, S), E(3.75, 0, E_, S), E(0, -3.75, N_, S)], 'stream_fork_a as a confluence: the -Z arm flowing in', variant_of='stream_fork_a'),
        'stream_source_a': m('water_stream', [5.0, 0.6], [5.0, 5.0], [E(2.5, 1.25, E_, S)], 'A spring, 2 x 2 cells: a deep round pool walled with mossy rock at its back, the water boiling up (bob), the stream leaving at +X on the +Z row'),
        'stream_end_a': m('water_stream', [5.0, 0.6], [5.0, 5.0], [E(-2.5, 1.25, W_, S)], 'The stream from -X (the +Z row) running out into bog: shallow fingers among reeds and bare mud'),
        'stream_fall_a': m('water_stream_fall', [5.0, 1.0], [7.5, 5.0], [{'at': [0, RISE, 0], 'facing': S_, 'width': S}, E(0, -5.0, N_, S)],
            'The stream off a rise (0.60): over a ledge of rock pillars in two spills (pour) into a deep pool walled with rock, white water at their feet (bob), the pool leaving at its far edge. '
            'Above it, a stream piece on the rise\'s level (the scene\'s `levels`, y 0.60) whose mouth meets this one\'s',
            origin='as ground_slope_a: the middle of the rise\'s edge line, at the foot; the rise on +Z; the pool over 3 x 2 cells to z -5', replaces='one ground_slope_a span', rise=RISE),
        'pond_shape_a': m('water_pond', [6.6, 0.4], [7.5, 5.0], [], 'A pond, 3 x 2 cells: a bay on its north shore, an island of turf with a stone and reeds'),
        'pond_shape_b': m('water_pond', [9.5, 0.4], [10.0, 7.5], [E(-5.0, 0, W_, S), E(1.25, 3.75, S_, S)], 'A pond, 4 x 3 cells, a stream in at -X and out at +Z: coves, a rocky point, an island, reed beds'),
        'pond_shape_c': m('water_pond', [6.4, 0.6], [7.5, 7.5], [E(0, -3.75, N_, S), E(0, 3.75, S_, S)], 'A rock pool, 3 x 3 cells: deep, walled with stacked dark rock, a stream in at -Z and out at +Z'),
        'river_reach_a': m('water_river', [10.0, 0.5], [10.0, 7.5], [E(-5, 0, W_, R), E(5, 0, E_, R)], 'A river reach, 4 x 3 cells: narrowing past a rocky bank, opening round a gravel bar with a turf top, reed beds in the slack water'),
        'river_reach_b': m('water_river', [10.0, 0.5], [10.0, 7.5], [E(-5, 0, W_, R), E(5, 0, E_, R)], 'A long deep pool with a backwater bay, a rocky bank, boulders across a riffle at its tail'),
        'river_bend_a': m('water_river', [12.5, 0.5], [12.5, 12.5], [E(-6.25, 1.25, W_, R), E(1.25, -6.25, N_, R)], 'A bend, 5 x 5 cells, turning left round a gravel point bar under a rocky outer bank. Mirror it (scale x -1) for a right turn'),
        'river_fork_a': m('water_river', [12.5, 0.5], [12.5, 12.5], [E(-6.25, 1.25, W_, R), E(6.25, 1.25, E_, R), E(1.25, -6.25, N_, R)], 'A fork, 5 x 5 cells: in at -X, out at +X and -Z, a gravel island at the split'),
        'river_join_a': m('water_river', [12.5, 0.5], [12.5, 12.5], [E(-6.25, 1.25, W_, R), E(6.25, 1.25, E_, R), E(1.25, -6.25, N_, R)], 'river_fork_a as a confluence', variant_of='river_fork_a'),
        'river_mouth_a': m('water_river_mouth', [10.0, 0.5], [10.0, 6.5], [E(0, -5.0, N_, R)],
            'The river meeting the sea through a beach: it spills over a sand bar at the shore and runs out at the sea\'s level between sand flanks; edge_shore_a\'s beach either side to the piece\'s ends, so shore spans carry on',
            origin='as edge_shore_a: on the shore line at ground, the sea on +Z; the river from z -5'),
        'river_mouth_quay_a': m('water_river_mouth', [10.0, 0.7], [10.0, 5.4], [E(0, -5.0, N_, R)],
            'The river coming out between dressed stone walls and spilling over a stone sill (pour) into a harbour; the quay either side runs to the piece\'s ends, so edge_quay spans carry on',
            origin='as edge_quay_a: on the quay\'s edge line at ground, the water on +Z; the river from z -5'),
    }
    PD = {'slot': 'ground_edge', 'edge': 'pond', 'surface': 'water', 'outside': 'grass', 'walkable': False, 'water_surface': WSI, 'open': ['left', 'right'],
          'origin': EDGE_ORIGIN.replace('the bordered surface', 'the water'),
          'place': 'round a pond the scene draws as a region {rect or poly, y: -0.16, inland: true, depth: 0.7}, the water on the piece\'s +Z'}
    notes.update({
        'pond_edge_a': dict(PD, size=[2.5, 0.4], note='A pond\'s side: a low turf bank wandering out over the water up to 0.45 and back to the tile line at both ends, a mossy boulder'),
        'pond_edge_b': dict(PD, size=[2.5, 0.6], variant_of='pond_edge_a', note='With reed beds, reaching 0.55 out'),
        'pond_edge_c': dict(PD, size=[2.5, 0.4], variant_of='pond_edge_a', note='With a pebble beach and a boulder'),
        'pond_edge_short_a': dict(PD, size=[1.25, 0.3], note='1.25 long'),
        'pond_corner_out_a': dict(PD, slot='ground_edge_corner', size=[0.8, 0.6], **CORNER_OUT_G, note='The pond turns a convex corner: turf rounds it over the water (radius 0.7), reeds'),
        'pond_corner_in_a': dict(PD, slot='ground_edge_corner', size=[0.5, 0.6], **CORNER_IN_G, note='A spit of lawn into the pond: a boulder and reeds at its tip'),
    })
    WF = {'slot': 'water_fall', 'walkable': False, 'water_surface': WSI, 'drop_module': 1.20}
    WFO = {'origin': 'on the cliff\'s edge line at the upper level (y = the cliff\'s height: 1.20 on edge_cliff_*, 2.40 on cliff_sea_h24_*), centre of its run; the high ground on +Z'}
    SHO = {'origin': 'on the cliff\'s edge line at the foot of its 1.20 module: y 0 for the lowest, +1.20 for each above; the sheet runs from -0.16 (the water below) to 1.04'}
    POO = {'origin': 'on the cliff\'s edge line at the lower ground, centre of its run; it lies on the mouth of the river reach below, which carries the water'}
    notes.update({
        'waterfall_lip_l': dict(WF, size=[1.25, 0.75], footprint=[1.6, 1.2], **WFO, **slice_meta('l', 'waterfall_lip', 1.25),
                                note='The brink\'s left end: the river rolling over a wet sill in a smooth tongue, a granite buttress and turf closing the side. A fall as wide as a river mouth (5.0) is l + mid + r'),
        'waterfall_lip_mid_a': dict(WF, size=[2.5, 0.65], footprint=[2.5, 1.0], **WFO, **slice_meta('mid', 'waterfall_lip', 2.5), note='The brink: the tongue curling down 0.32 in front of the face, foam breaking along the edge'),
        'waterfall_lip_mid_b': dict(WF, size=[2.5, 0.75], footprint=[2.5, 1.0], **WFO, variant_of='waterfall_lip_mid_a', **slice_meta('mid', 'waterfall_lip', 2.5), note='With two rocks breaking the brink'),
        'waterfall_lip_r': dict(WF, size=[1.25, 0.75], footprint=[1.6, 1.2], **WFO, **slice_meta('r', 'waterfall_lip', 1.25), note='The right end'),
        'waterfall_sheet_l': dict(WF, size=[1.25, 1.50], footprint=[1.6, 1.1], **SHO, **slice_meta('l', 'waterfall_sheet', 1.25),
                                  note='The falling sheet\'s left edge, broken into loose ropes, against a buttress of granite columns. Light streaks pour (CONVENTIONS "Motion": pour), in step with every other sheet so stacked ones join'),
        'waterfall_sheet_mid_a': dict(WF, size=[2.5, 1.50], footprint=[2.5, 0.85], **SHO, **slice_meta('mid', 'waterfall_sheet', 2.5), note='The falling sheet over wet rock, darker ropes in it, light streaks pouring'),
        'waterfall_sheet_r': dict(WF, size=[1.25, 1.50], footprint=[1.6, 1.1], **SHO, **slice_meta('r', 'waterfall_sheet', 1.25), note='The right edge'),
        'waterfall_pool_l': dict(WF, size=[1.25, 0.70], footprint=[1.25, 2.0], **POO, **slice_meta('l', 'waterfall_pool', 1.25), note='The plunge\'s left side: the boil against the sheet, foam rings drifting off, spray that bobs, boulders'),
        'waterfall_pool_mid_a': dict(WF, size=[2.5, 0.70], footprint=[2.5, 2.0], **POO, **slice_meta('mid', 'waterfall_pool', 2.5), note='The boil, foam rings and spray'),
        'waterfall_pool_r': dict(WF, size=[1.25, 0.70], footprint=[1.25, 2.0], **POO, **slice_meta('r', 'waterfall_pool', 1.25), note='The right side'),
    })
    for n, mm in IW_META.items():                # the restyled bank set keeps its own entries in META
        META['pieces'][n] = dict(notes.get(n) or META['pieces'][n], **{k: v for k, v in mm.items() if v is not None and k != 'note'})

exec(open(os.path.join(HERE, 'land.py')).read())     # inland cliffs, hills, scree
exec(open(os.path.join(HERE, 'square.py')).read())   # a city square's patterned paving, dais, steps and sunken court
exec(open(os.path.join(HERE, 'slipway.py')).read())  # the boatyard's slipway and cradle (slipway.py)

# ================================================================ metadata
UP = [0, 1, 0]
OUT_ = OUT_DIR
IN_ = [0, 0, 1]
TILE_OPEN = ['left', 'right', 'front', 'back']
CORNER_OUT_G = {'origin': 'corner of the two edge lines, at ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'legs': [[-1, 0, 0], [0, 0, 1]], 'turn': 'out'}
CORNER_IN_G = {'origin': 'corner of the two edge lines, at ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'legs': [[1, 0, 0], [0, 0, -1]], 'turn': 'in'}
CORNER_BOTH = {'origin': 'corner of the two edge lines, at ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'turns': ['out', 'in'],
               'legs': {'out': [[-1, 0, 0], [0, 0, 1]], 'in': [[1, 0, 0], [0, 0, -1]]}, 'note': 'closes an outside or an inside turn (same shape)'}
EDGE_ORIGIN = 'middle of the tile edge, at ground; the bordered surface is on +Z, outside on -Z'
def t(surface, **kw): return dict({'slot': 'ground_tile', 'size': [2.5, 2.5], 'thickness': TH, 'top': 0.0, 'surface': surface, 'walkable': True, 'open': TILE_OPEN,
                                   'origin': 'centre of the top face (y = 0)'}, **kw)
META = {'pieces': {
    'cobble_tile_a': t('cobble'), 'cobble_tile_b': t('cobble', variant_of='cobble_tile_a', note='a sunken patch'),
    'cobble_tile_c': t('cobble', variant_of='cobble_tile_a', note='a repaired patch, two setts lost'),
    'path_tile_a': t('path'), 'path_tile_b': t('path', variant_of='path_tile_a', note='worn hollow down the middle'), 'path_tile_c': t('path', variant_of='path_tile_a', note='stonier'),
    'ground_flag_tile_a': t('flag'),
    **{k: t('cobble' if 'setts' in k else 'flag', lane=True, note=note, **({'variant_of': 'path_lane_setts_a'} if k.endswith('setts_b') else {}))
       for k, note in (('path_lane_setts_a', 'earth lane with a run of setts and a drain line down the middle; rows along X'),
                       ('path_lane_setts_b', 'as a, with a drain grate'), ('path_lane_flags_a', 'flagged lane with dressed edges; rows along X'))},
    'ground_cobble_path_a': t('cobble', surfaces={'outside (-Z) half': 'cobble', 'inside (+Z) half': 'path'}, transition=['cobble', 'path'], note='boundary at z = -0.10, loose setts strayed onto the path'),
    'ground_cobble_path_b': t('cobble', surfaces={'outside (-Z) half': 'cobble', 'inside (+Z) half': 'path'}, transition=['cobble', 'path'], variant_of='ground_cobble_path_a'),
    **{f'edge_{surf}_grass_corner_{turn}_a': dict({'slot': 'ground_edge_corner', 'edge': 'ragged', 'surface': surf, 'outside': 'grass', 'walkable': True, 'size': [0.6, 0.09],
        'note': 'outer: the surface turns a convex corner and the lawn wraps round it' if turn == 'out' else 'inner: two lanes meet and the lawn is a notch between them'},
        **(CORNER_OUT_G if turn == 'out' else CORNER_IN_G)) for surf in ('path', 'cobble') for turn in ('out', 'in')},
    **{f'edge_cobble_path_{v}': dict({'slot': 'ground_edge', 'edge': 'seam', 'size': [2.5, 0.01], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'path', 'outside': 'cobble',
        'walkable': True, 'note': 'a lane meeting a square side-on, without the transition tile: cobbles on -Z, the path on +Z'}, **({'variant_of': 'edge_cobble_path_a'} if v != 'a' else {})) for v in 'ab'},
    'edge_cobble_path_short_a': {'slot': 'ground_edge', 'edge': 'seam', 'size': [1.25, 0.01], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'path', 'outside': 'cobble', 'walkable': True},
    **{f'ground_passage_{k}_a': {'slot': 'ground_passage', 'surface': k, 'walkable': True, 'size': [2.6, 0.02], 'footprint': [2.6, 3.1], 'fits': 'gate_townwall_a',
        'origin': 'the gate\'s origin and turn (on the wall line, centre of the passage)', 'note': 'floor through the gatehouse; 6 mm over any lane tile beneath'} for k in ('cobble', 'path')},
    **{f'edge_bank_{v}': dict({'slot': 'ground_edge', 'edge': 'bank', 'size': [2.5, 0.60], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN.replace('the bordered surface', 'the water'),
        'surface': 'water', 'outside': 'grass', 'water_surface': WSI, 'bed': BED, 'walkable': False, 'note': note}, **({'variant_of': 'edge_bank_a'} if v != 'a' else {}))
        for v, note in (('a', 'a low turf bank on inland water (-0.16), its shore wandering out over the water and back to the tile line at both ends; a mossy boulder, pebbles'),
                        ('b', 'reed beds'), ('c', 'tufts on the lip, pebbles'))},
    'edge_bank_short_a': {'slot': 'ground_edge', 'edge': 'bank', 'size': [1.25, 0.40], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'water', 'outside': 'grass', 'water_surface': WSI, 'walkable': False},
    'edge_bank_stone_a': {'slot': 'ground_edge', 'edge': 'bank_stone', 'size': [2.5, 0.63], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'water', 'outside': 'paving or grass', 'walkable': True,
                          'note': 'a plumb rubble revetment with coping, for town channels'},
    'edge_bank_stone_short_a': {'slot': 'ground_edge', 'edge': 'bank_stone', 'size': [1.25, 0.63], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'water', 'walkable': True},
    'edge_bank_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'bank', 'size': [0.5, 0.6], 'walkable': False, 'note': 'the water turns a convex corner: turf rounds it over the water (radius 0.7), reeds'}, **CORNER_OUT_G),
    'edge_bank_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'bank', 'size': [0.8, 0.6], 'walkable': False, 'note': 'a spit of lawn into the water: the runs meet at the tip; a boulder and reeds dress it'}, **CORNER_IN_G),
    'edge_bank_curve_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'bank', 'size': [2.5, 0.6], 'footprint': [2.8, 2.8], 'radius': 2.5, 'walkable': False,
        'surface': 'water', 'outside': 'grass', 'water_surface': WSI, 'bed': BED,
        'replaces': 'the last 2.5 of both runs and edge_bank_corner_out_a: the runs stop 2.5 short of the corner',
        'note': "a pond's corner rounded: edge_bank_a's bank on a quarter circle of radius 2.5 round (-2.5, -2.5) in the corner water cell, tangent to both runs; "
                'turf fills the cell corner it leaves dry, so a rectangular water region works, and a polygon one traced on the arc too'}, **CORNER_OUT_G),
    'edge_bank_curve_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'bank', 'size': [2.5, 0.6], 'footprint': [2.8, 2.8], 'radius': 2.5, 'walkable': False,
        'surface': 'water', 'outside': 'grass', 'water_surface': WSI, 'bed': BED,
        'replaces': 'the first 2.5 of both runs and edge_bank_corner_in_a',
        'note': 'a lawn corner into the water rounded (a spit, a bay\'s mouth): the bank on a quarter circle of radius 2.5 round (2.5, 2.5), the lawn inside it; '
                'needs a polygon water region traced along the arc (the curve takes water out of the lawn cell)'}, **CORNER_IN_G),
    'edge_bank_ragged_a': {'slot': 'ground_edge', 'edge': 'bank', 'size': [2.5, 0.60], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN.replace('the bordered surface', 'the water'),
        'surface': 'water', 'outside': 'grass', 'water_surface': WSI, 'bed': BED, 'walkable': False, 'variant_of': 'edge_bank_a', 'mirror': True,
        'note': 'edge_bank_a with its shore wandering further out (0.65) in a spit with reed beds, back on the tile line at both ends; mirror it (scale x -1) for a second run'},
    'edge_shore_a': {'slot': 'ground_edge', 'edge': 'shore', 'size': [2.5, 0.60], 'footprint': [2.5, 1.5], 'open': ['left', 'right'],
        'origin': 'middle of the tile edge, at ground; the piece lies wholly on the sea side (+Z, 1.5 out), the land cell on -Z',
        'surface': 'water', 'outside': 'sand or grass', 'water_surface': WS, 'bed': BED, 'waterline': 1.2, 'walkable': True,
        'note': 'a beach meeting the sea: dry sand flush with ground_sand_tile_a at the edge line, a wrack line, wet sand sloping to the waterline 1.2 out, foam, lighter shallows to the end; give the sea cell a water region'},
    'ground_sand_tile_a': t('sand', note='dry sea sand: lay behind edge_shore_a for a wide beach'),
    'edge_shore_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'shore', 'size': [0.5, 0.02], 'walkable': True, 'note': 'a bay: the two runs cross on their own; this knots their foam lines and wrack where they meet'}, **CORNER_OUT_G),
    'edge_shore_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'shore', 'size': [1.5, 0.42], 'walkable': True, 'note': 'a spit of sand into the sea: the tip, the profile turned with the foam and shallows bent round it'}, **CORNER_IN_G),
    'wrack_line_a': {'slot': 'ground_decal', 'size': [2.5, 0.014], 'width': 0.6, 'walkable': True, 'open': ['left', 'right'],
        'origin': 'centre, at ground; lies 4-14 mm over a rock or quay top, the sea on +Z (the crust\'s ragged edge), the weed line on -Z; strips join end to end along X',
        'note': 'the Stilling\'s mark, laid flat: a pale band of dead barnacles with a dry black weed line along its landward edge, at the old high-water level 1.0-1.5 over today\'s still water'},
    'wrack_line_wall_a': {'slot': 'decal', 'size': [2.5, 0.60], 'depth': 0.02, 'fits': 'any vertical rock or quay face',
        'origin': 'bottom centre, on the face (z = 0), proud on -Z; set it about 1.0 over still water so the weed line is at about 1.5; strips join end to end along X',
        'note': 'the Stilling\'s mark on a face: dead barnacles bleached pale, a dry black weed line at the top with strands hanging off it', 'variant_of': 'wrack_line_a'},
    'seaweed_clump_a': {'slot': 'ground_decal', 'size': [0.70, 0.04], 'walkable': True, 'surface': 'weed',
        'origin': 'centre, at the surface it lies on (a tide pool\'s water, a rock, the waterline); turn freely', 'note': 'bladder wrack floating or stranded: a green-brown mat with strap fronds splayed round it'},
    'seaweed_clump_b': {'slot': 'ground_decal', 'size': [0.70, 0.47], 'walkable': False, 'variant_of': 'seaweed_clump_a',
        'origin': 'the middle of a rock or pool lip, at its top: the mat lies on the top (-Z), the fronds hang down the face on +Z into the water',
        'note': 'wrack draped over a lip, hanging 0.2-0.45 into a pool or the still water'},
    **{k: {'slot': 'ground_decal', 'size': sz, 'footprint': fp, 'walkable': False, 'surface': 'weed', 'bed': BED, 'water_surface': WS, 'place': ['island', 'quay', 'cove', 'shallows'],
           'origin': 'centre, at ground (like the bank and dock pieces); it lies 6-40 mm over the sea bed at -0.60, under the water: lay it in a water region\'s shallows and turn it freely',
           'note': note, **({'variant_of': 'tide_weed_bed_a'} if k != 'tide_weed_bed_a' else {})}
       for k, sz, fp, note in (('tide_weed_bed_a', [3.0, 0.05], [3.0, 3.0], 'dark weed and kelp patches on the pale sandy bed: half a dozen ragged brown patches with dark hearts and fronds trailing out, the dark shapes that show through clear shallows by the quay and in the cove'),
                               ('tide_weed_bed_b', [3.0, 0.05], [3.0, 3.0], 'the weed bed sparse: two small patches and a scrap, for the sand between the dense ones'),
                               ('tide_weed_bed_c', [3.0, 0.05], [3.0, 1.0], 'a long streak of weed along X, combed out by the current: lay it lengthways along the quay foot or the cove\'s channel'))},
    'tide_pool_a': {'slot': 'ground_feature', 'size': [2.5, 0.50], 'footprint': [2.5, 2.0], 'walkable': False, 'origin': 'centre at ground; turn freely',
        'water_surface': TP_WATER, 'place': 'the shore above the waterline: on sand or wet rock (ground_sand_tile_a, beside edge_shore_*)',
        'note': 'a ring of wet rocks round a still pool (its own water, on the steel ramp, 0.10 up), weed, a crab pot sunk in it with its rope trailing in from a stake on the sand',
        'decor': [{'name': 'quest', 'at': g(-0.08, 0.02, TP_WATER), 'facing': UP, 'note': 'the crab pot: where a quest marker or a pick-up goes'}]},
    'pool_drystone_a': {'slot': 'ground_feature', 'size': [3.5, 0.50], 'footprint': [3.5, 2.5], 'walkable': False, 'origin': 'centre at ground; the step end on -X (glTF); turn freely',
        'water_surface': PD_WATER, 'place': 'the heath, by a path: on turf (the lawn or a heath cell)',
        'note': 'the heath pool: a sheep-wash or spring tank, a rectangle of dry-stone fieldstone walls standing a course or two over a turf bank, dark still water inside (its own, peat-dark on the ink ramp with sky glints, 0.08 up), a threshold slab and two stone steps down at the -X end, heather and tufts against the rim',
        'decor': [{'name': 'step', 'at': g(-PD_X + PD_T / 2, 0.0, PD_BODY + 0.04), 'facing': [-1, 0, 0]}, {'name': 'water', 'at': g(0.20, 0.0, PD_WATER), 'facing': UP}]},
    'edge_bank_stone_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'bank_stone', 'size': [0.7, 0.63], 'walkable': True}, **CORNER_BOTH),
    **{f'path_stepstones_{v}': {'slot': 'ground_crossing', 'size': [2.5, 0.55], 'top': -0.05, 'walkable': True, 'origin': 'centre of the water cell, at ground; stones along X',
        'note': 'stepping stones across a 2.5 channel', **({'variant_of': 'path_stepstones_a'} if v != 'a' else {})} for v in 'ab'},
    'bridge_timber_a': {'slot': 'ground_bridge', 'size': [5.0, 1.10], 'width': 1.7, 'deck': 0.25, 'spans': 2.5, 'walkable': True,
                        'origin': 'centre of the bridge at ground; crosses along X a channel 2.5 wide (banks at x = +-1.25), ramps reach x = +-2.5',
                        'decor': [{'name': 'bridge_end', 'at': g(-2.6, 0, 0), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(2.6, 0, 0), 'facing': [1, 0, 0]}]},
    'bridge_stone_a': {'slot': 'ground_bridge', 'size': [5.0, 0.86], 'width': 1.96, 'deck': 0.45, 'spans': 2.5, 'walkable': True, 'arch': {'width': 2.0, 'crown': 0.20},
                       'origin': 'centre of the bridge at ground; crosses along X a channel 2.5 wide; deck rises to 0.45',
                       'decor': [{'name': 'bridge_end', 'at': g(-2.6, 0, 0), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(2.6, 0, 0), 'facing': [1, 0, 0]}]},
    **{f'dock_span_{v}': {'slot': 'dock_span', 'size': [2.5, 0.20], 'width': 1.8, 'deck': 0.20, 'open': ['left', 'right'], 'walkable': True,
        'origin': 'centre of the span at ground; runs out over the water along +X, first span starting on the bank line', 'note': note, **({'variant_of': 'dock_span_a'} if v != 'a' else {})}
        for v, note in (('a', 'piles at the span start'), ('b', 'a plank lost'))},
    'dock_end_a': {'slot': 'dock_end', 'size': [1.25, 0.85], 'width': 1.8, 'deck': 0.20, 'open': ['left'], 'walkable': True, 'origin': 'centre of the end at ground; joins a span on -X',
                   'note': 'bollards and a ladder on the end', 'decor': [{'name': 'post_top', 'at': g(0.53, -0.8, 0.85), 'facing': [0, 1, 0]}, {'name': 'post_top', 'at': g(0.53, 0.8, 0.85), 'facing': [0, 1, 0]}]},
    'dock_abutment_a': {'slot': 'ground_edge', 'edge': 'quay_h18', 'size': [5.0, 2.31], 'width': 3.3, 'deck': AB_DECK, 'rise': AB_PAVE, 'open': ['front'], 'walkable': True,
                        'replaces': 'edge_quay_h18_a', 'place': ['harbour', 'quay'],
                        'origin': 'middle of the quay\'s face line, at ground (the water surface 0.30 under it, as pier_pile\'s); the paving 1.50 up on -Z (glTF), the water on +Z',
                        'decor': [{'name': 'jetty_start', 'at': g(0, 0, AB_DECK), 'facing': [0, 0, 1]}],
                        'note': 'The land end of the timber jetty, let into the tall granite quay in place of two of its 2.5 spans (edge_quay_h18_a). A notch 3.3 wide in the paving steps down 0.15 onto a granite step and 0.15 more onto a short deck at the pier\'s height (1.20, 0.30 under the paving) on a timber cross-beam, strapped with iron to a granite sill that stands 0.30 out of the face. '
                                'Start the pier at the jetty_start point: pier_pile_l\'s -X end (its land end) on the face line, turned to run out over the water (+Z in glTF), so its bearer lies on the sill. Coursed granite cheeks either side, edge_quay_a\'s coping, weed at the waterline.'},
    'dock_junction_a': {'slot': 'dock_junction', 'size': [2.5, 0.85], 'width': 2.5, 'deck': 0.20, 'open': ['left', 'right', 'front', 'back'], 'walkable': True,
                        'origin': 'centre of the platform at ground; a span joins on any side, its 1.8 deck centred on that side',
                        'note': 'where a dock run turns or branches (L or T); bollards at the four corners',
                        'decor': [{'name': 'post_top', 'at': g(sx * 1.13, sy * 1.13, 0.85), 'facing': [0, 1, 0]} for sx in (-1, 1) for sy in (-1, 1)]},
    'dock_stilt_deck_a': {'slot': 'dock_deck', 'size': [2.5, 0.0], 'footprint': [2.5, 2.5], 'deck': 0.0, 'walkable': True, 'water_surface': WS,
        'open': ['left', 'right', 'front', 'back'], 'origin': 'centre of the deck at ground: its plank top is the town ground (0), so house pieces stand on it unchanged; tiles every 2.5 over the water',
        'note': 'a plank deck on piles over the water that a house can stand on; edges plain, flush with the tile, for dock_rail_rope_a or a house wall; joists to -0.27, corner piles to the bed, X braces on the faces'},
    'dock_stilt_deck_edge_a': {'slot': 'dock_deck', 'size': [2.5, 0.70], 'footprint': [2.5, 2.5], 'deck': 0.0, 'walkable': True, 'water_surface': WS, 'variant_of': 'dock_stilt_deck_a',
        'open': ['left', 'right', 'back'], 'origin': 'as dock_stilt_deck_a; its water side, with the ladder, is +Z',
        'note': 'the outer edge of a stilt deck: a ladder down its +Z face to a boat, the two piles on that side standing up as bollards',
        'decor': [{'name': 'post_top', 'at': g(sx * 1.12, -1.12, 0.70), 'facing': [0, 1, 0]} for sx in (-1, 1)] + [{'name': 'mooring', 'at': g(0.0, -1.45, WS), 'facing': [0, 0, 1]}]},
    'bridge_road_mid_a': {'slot': 'ground_bridge', 'size': [7.5, 0.40], 'width': 2.5, 'deck': 0.40, 'spans': 5.0, 'walkable': True, 'module': True,
        'origin': 'centre of the module at ground; crosses along X a river 5.0 wide (banks at x = +-2.5); the deck humps to 0.40 and lands at x = +-3.75',
        'note': 'an inner 2.5-wide strip of the road bridge: lay one per street row between the two side modules'},
    'bridge_road_side_a': {'slot': 'ground_bridge', 'size': [7.5, 1.02], 'width': 2.5, 'deck': 0.40, 'spans': 5.0, 'walkable': True, 'module': True,
        'origin': 'as bridge_road_mid_a; its parapet, arch faces and cutwater are on the outer side (-Z): turn 180 for the far side of the street',
        'decor': [{'name': 'bridge_end', 'at': g(-3.9, 1.0, 0), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(3.9, 1.0, 0), 'facing': [1, 0, 0]}]},
    'edge_millrace_a': {'slot': 'water_channel', 'size': [5.0, 1.22], 'width': 1.2, 'water_surface': WSI, 'bank_top': 0.10, 'walkable': False,
        'origin': 'centre of the race at ground; runs along X, the sluice at -X; it carries its water (inland, x +-2.5, z +-0.6)',
        'water': [iw_reg([(-2.5, -0.6), (2.5, -0.6), (2.5, 0.6), (-2.5, 0.6)], WSI, (0.5, 0), 0.4)],
        'decor': [{'name': 'water_edge', 'at': [0.8, WSI, 0.0], 'facing': UP, 'flow': [1, 0, 0], 'note': 'a wheel goes here: axle 1.0 above, along Z'},
                  {'name': 'beside_race', 'at': g(0.8, 1.0, 0.10), 'facing': OUT_}]},
    'edge_weir_a': {'slot': 'water_weir', 'size': [5.9, 0.12], 'spans': 5.0, 'water_surface': WSI, 'walkable': False,
        'origin': 'on the river\'s centre line, crossing it along X (banks at x = +-2.5); the flow runs to +Z', 'note': 'a dressed crest with foam over it and broken foam below'},
    **{f'edge_quay_{v}': dict({'slot': 'ground_edge', 'edge': 'quay', 'size': [2.5, 0.66], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN.replace('the bordered surface', 'the water'),
        'surface': 'water', 'outside': 'paving', 'walkable': True, 'note': note}, **({'variant_of': 'edge_quay_a'} if v != 'a' else {})) for v, note in (('a', 'dressed quay wall'), ('b', 'a bollard, an iron ring, a ladder'))},
    'edge_quay_short_a': {'slot': 'ground_edge', 'edge': 'quay', 'size': [1.25, 0.66], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'water', 'walkable': True},
    'edge_quay_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'quay', 'size': [0.5, 0.66], 'walkable': True}, **CORNER_BOTH),
    'step_quay_a': {'slot': 'ground_step', 'size': [2.5, 0.66], 'risers': 4, 'walkable': True, 'replaces': 'edge_quay_a', 'origin': 'the quay edge\'s origin; four steps down to the water out on +Z, 1.0 out'},
    'bridge_covered_a': {'slot': 'ground_bridge', 'size': [7.5, 3.35], 'width': 2.4, 'deck': 0.30, 'spans': 5.0, 'walkable': True, 'covered': True,
        'origin': 'centre of the bridge at ground; crosses along X a river 5.0 wide (banks at x = +-2.5); ramps land at x = +-3.75',
        'decor': [{'name': 'bridge_end', 'at': g(-3.9, 0, 0), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(3.9, 0, 0), 'facing': [1, 0, 0]}]},
    'bridge_arch_span_a': {'slot': 'ground_bridge', 'size': [5.0, 0.98], 'width': 2.1, 'footprint': [5.0, 2.4], 'deck': BA_DECK, 'walkable': True, 'module': True,
        'arch': {'width': 2 * BA_A, 'crown': BA_ZC, 'springing': BA_ZS}, 'pier': 2.0, 'repeat': 5.0, 'fits': 'bridge_arch_end_a',
        'origin': 'centre of the span at ground; the bridge runs along X; lay spans end to end every 5.0, each joint a full pier 2.0 wide with cutwaters on both faces',
        'note': 'one segmental arch 3.0 wide between half piers, the deck level at 0.45 (bridge_stone_a\'s), 2.1 between parapets; for a long road bridge over a river and its mud flats. End a run with bridge_arch_end_a at each end'},
    'bridge_skyway_a': {'slot': 'ground_bridge', 'size': [5.0, SK_RG + 0.04], 'width': 2 * SK_Y, 'footprint': [5.0, 2 * SK_EV], 'deck': SK_FL, 'spans': 5.0, 'jetty': SK_J,
        'headroom': 3.3, 'walkable': True, 'covered': True, 'fits': 'two jettied upper storeys facing across a lane',
        'origin': 'centre of the lane at ground; the gallery crosses along X between ground-storey wall faces at x = +-2.5, its body between the jettied upper faces at +-2.05',
        'note': 'a covered timber gallery between the upper storeys of two houses across a lane 5.0 wide: floor at 3.50 on two beams with knee braces, framed sides with a window each side, a tile gable roof to 6.6; the ends are open, to butt on the upper walls (a door_upper_a or an open bay there). Hides about 4.8 behind it: lanes only (visibility rule 8)',
        'decor': [{'name': 'bridge_end', 'at': g(-2.05, 0, SK_FL), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(2.05, 0, SK_FL), 'facing': [1, 0, 0]}]},
    'bridge_skyway_s25_a': {'slot': 'ground_bridge', 'size': [2.5, SK_RG + 0.04], 'width': 2 * SK_Y, 'footprint': [2.5, 2 * SK_EV], 'deck': SK_FL, 'spans': 2.5, 'jetty': SK_J,
        'headroom': 3.3, 'walkable': True, 'covered': True, 'variant_of': 'bridge_skyway_a', 'fits': 'two jettied upper storeys facing across a lane',
        'origin': 'centre of the lane at ground; the gallery crosses along X between ground-storey wall faces at x = +-1.25, its body between the jettied upper faces at +-0.80',
        'note': 'bridge_skyway_a over a lane one cell (2.5) wide: one framed bay a side with its window',
        'decor': [{'name': 'bridge_end', 'at': g(-0.80, 0, SK_FL), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(0.80, 0, SK_FL), 'facing': [1, 0, 0]}]},
    **{f'bridge_skyway_{v}': dict({'slot': 'ground_bridge', 'size': [run_, SK_RG + 0.04], 'width': 2 * SK_Y, 'footprint': [run_, 2 * SK_EV], 'deck': SK_FL, 'jetty': SK_J,
        'headroom': 3.3, 'walkable': True, 'covered': True, 'fits': 'two jettied upper storeys facing across a lane', 'open': op_,
        'origin': 'bottom centre of its run, on the lane\'s centre line (the lane runs along Z under it)', 'note': note,
        'decor': dec}, **slice_meta(sl_, 'bridge_skyway', run_), **({'variant_of': 'bridge_skyway_mid_a'} if v == 'mid_b' else {}))
       for v, sl_, run_, op_, note, dec in (
        ('l', 'l', 1.25, ['right'], 'the left end of a skyway: a post on the ground-storey wall at x = -0.625, knee braces and beam ends, the gallery from the jettied face (x = -0.175) with a braced short bay. l + r spans a 2.5 lane; add bridge_skyway_mid_* for 5.0, 7.5 …', [{'name': 'bridge_end', 'at': g(-0.175, 0, SK_FL), 'facing': [-1, 0, 0]}]),
        ('r', 'r', 1.25, ['left'], 'the right end of a skyway (bridge_skyway_l mirrored)', [{'name': 'bridge_end', 'at': g(0.175, 0, SK_FL), 'facing': [1, 0, 0]}]),
        ('mid_a', 'mid', 2.5, ['left', 'right'], 'one 2.5 bay of the skyway\'s gallery: framed sides, a window each side, the gable roof', []),
        ('mid_b', 'mid', 2.5, ['left', 'right'], 'a braced bay of the skyway with no window', []))},
    'bridge_lane_footbridge_a': {'slot': 'ground_bridge', 'size': [7.5, FB_PT + 0.28], 'width': 2 * FB_YP, 'footprint': [7.5, 2.5], 'deck': FB_DECK, 'spans': 5.0, 'walkable': True,
        'arch': {'width': 2 * FB_A, 'crown': FB_ZC, 'springing': FB_ZS}, 'headroom': 2.8, 'surface': 'flag',
        'origin': 'centre of the lane under the bridge, at the lane\'s ground; crosses along X a lane 5.0 wide between two stacks of three edge_retain_h12 runs (faces at x = +-2.5, terraces at 3.6); its ends lie on the terrace tiles out to x = +-3.75',
        'note': 'a stone footbridge over a sunken lane: walk across it at 3.66 and under it along the lane (2.8+ headroom over the middle 4.0); the imposts sit on the second tier\'s coping, quoined jambs run down the walls under both faces',
        'decor': [{'name': 'bridge_end', 'at': g(-3.9, 0, 3 * LV), 'facing': [-1, 0, 0]}, {'name': 'bridge_end', 'at': g(3.9, 0, 3 * LV), 'facing': [1, 0, 0]},
                  {'name': 'post_top', 'at': g(-3.58, -1.13, FB_PT + 0.28), 'facing': UP}, {'name': 'post_top', 'at': g(-3.58, 1.13, FB_PT + 0.28), 'facing': UP},
                  {'name': 'post_top', 'at': g(3.58, -1.13, FB_PT + 0.28), 'facing': UP}, {'name': 'post_top', 'at': g(3.58, 1.13, FB_PT + 0.28), 'facing': UP}]},
    'bridge_arch_end_a': {'slot': 'ground_bridge', 'size': [2.5, 0.98], 'width': 2.1, 'footprint': [2.5, 2.4], 'deck': BA_DECK, 'walkable': True, 'module': True, 'fits': 'bridge_arch_span_a',
        'origin': 'centre of the abutment at ground; its bridge end (+X) meets a span\'s end 3.75 from that span\'s origin; the road meets its land end at x = -1.25',
        'note': 'the abutment of bridge_arch_span_a: solid masonry carrying the other half of the last pier\'s cutwater, the deck ramping from 0.45 down to the road; turn it 180 for the far end. 20 long = end + 3 spans + end',
        'decor': [{'name': 'bridge_end', 'at': g(-1.35, 0, 0), 'facing': [-1, 0, 0]}]},
    **{k: {'slot': 'dock_boat', 'size': sz, 'walkable': False, 'water_surface': WS, 'origin': 'centre of the boat at ground (it floats: hull bottom about -0.47); long axis along X',
           'loop': {'kind': 'bob', 'amp': 1, 'freq': 0.18},
           'decor': [{'name': 'mooring', 'at': [mx, -0.08, 0.0], 'facing': [1 if mx > 0 else -1, 0, 0]}]}
       for k, sz, mx in (('dock_boat_row_a', [2.4, 0.44], -1.2), ('dock_punt_a', [3.2, 0.38], -1.5))},
    'dock_rail_rope_a': {'slot': 'dock_rail', 'size': [2.5, 1.0], 'depth': 0.20, 'open': ['left', 'right'], 'rise': RR_SAG,
        'origin': 'middle of the deck edge line, at the deck top (z = 0: a stilt deck or boardwalk at ground; on dock_span_a lift it by the deck, 0.20); the deck on +Z, the rail 0.10 in from the edge',
        'note': 'a post 0.15 square, 1.0 tall, at the span start (-X) and a thick rope swagged to the next span\'s post, 0.25 deep; lay spans end to end along X and close the run with dock_rail_rope_end_a',
        'decor': [{'name': 'post_top', 'at': g(RR_X0, RR_Y, 1.0), 'facing': [0, 1, 0]}]},
    'dock_rail_rope_end_a': {'slot': 'dock_rail_end', 'size': [0.19, 1.0], 'depth': 0.20,
        'origin': 'the run\'s last joint on the deck edge line (the last span\'s origin + 1.25 along X), at the deck top; the post stands on +X of it like the next span\'s would',
        'note': 'the post that closes a rope rail run, the rope\'s tail hanging from its lashing', 'decor': [{'name': 'post_top', 'at': g(RR_P / 2, RR_Y, 1.0), 'facing': [0, 1, 0]}]},
    'dock_post_a': {'slot': 'dock_post', 'size': [0.26, 1.0], 'origin': 'the post\'s foot on the water surface line (stands from the bed)', 'note': 'a mooring pile', 'decor': [{'name': 'post_top', 'at': [0, 1.0, 0], 'facing': [0, 1, 0]}]},
    'dock_dolphin_a': {'slot': 'dock_post', 'size': [1.0, DD_TOP], 'footprint': [1.0, 1.0], 'place': ['harbour', 'quay', 'bay'], 'water_surface': WS, 'bed': BED,
        'origin': 'the cluster\'s centre at ground (the water surface 0.30 under it); the piles stand from the bed, 0.60 down; the mooring line runs off along +X (glTF) to x 1.45, at the water',
        'note': 'a mooring dolphin: four timber piles driven together, 1.7-2.0 over ground, lashed round with rope at the top and halfway, weed at the waterline; a mooring line\'s eye over the tallest pile\'s head, the line sagging off along +X toward a ship',
        'decor': [{'name': 'post_top', 'at': g(DD_PILES[3][0], DD_PILES[3][1], DD_TOP), 'facing': [0, 1, 0]},
                  {'name': 'mooring', 'at': g(DD_PILES[3][0], DD_PILES[3][1], DD_TOP - 0.18), 'facing': [1, 0, 0]}]},
    'dock_dolphin_b': {'slot': 'dock_post', 'size': [0.50, 1.56], 'variant_of': 'dock_dolphin_a', 'place': ['harbour', 'quay', 'bay'], 'water_surface': WS, 'bed': BED,
        'origin': 'the pile\'s foot on the bed, under its origin at ground (the water surface 0.30 under it); it leans along +X (glTF), its head 0.30 over',
        'note': 'a single old pile, leaning, weed at the water, a rope wrap under its weathered head and an iron ring stapled to its face (+Z, glTF) for a boat\'s painter',
        'decor': [{'name': 'mooring', 'at': g(0.30 * (0.70 - BED + 0.04) / 2.14, -0.16, 0.66), 'facing': [0, 0, 1]}]},
    **{f'path_track_{v}': dict(t('path'), note='farm track: wheel ruts along X, grass crown; rows of tiles along X', **({'variant_of': 'path_track_a'} if v != 'a' else {})) for v in 'ab'},
    **{k: {'slot': 'ground_decal', 'size': sz, 'walkable': True, 'origin': 'centre, at ground; lies 3-10 mm over any tile; turn it freely', 'note': note}
       for k, sz, note in (('ground_wear_dirt_a', [1.5, 0.006], 'worn earth: in front of a door, at a gateway'), ('ground_wear_dirt_b', [1.2, 0.006], 'worn earth, smaller'),
                           ('ground_wear_smooth_a', [2.5, 0.006], 'setts worn smooth: one 2.5 length of a wheel rut or door path along X, ends join; lay as tracks of 4+, on cell centres with no turn so the setts line up'),
                           ('ground_joint_grass_a', [2.5, 0.055], 'grass in the joints along a wall foot: a row along X'), ('ground_joint_grass_b', [2.5, 0.05], 'grass in the joints, sparser'),
                           ('ground_mud_a', [1.6, 0.009], 'mud with standing water'), ('ground_straw_a', [1.4, 0.01], 'scattered straw: stables, carts, market'))},
    **{k: {'slot': 'ground_decal', 'size': [2.5, 0.013], 'walkable': True, 'surface': 'path', 'place': ['island', 'pasture', 'heath', 'farm'],
           'origin': 'centre of its cell, at ground; lies 3-13 mm over the lawn or a grass tile',
           'note': note, **({'variant_of': 'ground_pen_trampled_a'} if k != 'ground_pen_trampled_a' else {})}
       for k, note in (('ground_pen_trampled_a', 'a cattle pen\'s floor: trampled earth the full cell, mud wallows with hoof pocks and a little standing water, dung pats, wisps of hay, a few scraps of turf; cells join seamlessly, turn them freely'),
                       ('ground_pen_trampled_b', 'the pen floor with more mud and dung'),
                       ('ground_pen_trampled_edge_a', 'the pen floor along the fence: earth whole on -Y (glTF +Z), its front wandering about 0.45 in from the +Y edge and worn ragged into the turf, scuffed earth thinning out to about 1.05, tufts under the rails; lay the fence on the +Y cell edge, a row of these inside it and ground_pen_trampled_a/b in the middle. The front comes back to the same depth at both ends, so edges join along X'))},
    **{f'path_puddle_{v}': {'slot': 'ground_decal', 'size': [1.6 if v == 'b' else 1.0, 0.007], 'surface': 'water', 'walkable': True, 'origin': 'centre, at ground; lies over a path, track or yard', 'variant_of': 'path_puddle_a'} for v in 'bc'},
    **{k: {'slot': 'ground_decal', 'size': [L_, 0.014], 'width': 1.2, 'walkable': True, 'surface': 'path', 'open': op, 'place': ['heath', 'island', 'moor', 'pasture'],
           'origin': 'centre of its cell, at ground; lies 3-14 mm over the lawn or a grass tile and runs along X; the sand meets the cell edge centred, 0.96 wide, so any path_foot piece joins any other (turn them freely in 90s)',
           'note': note, **({'variant_of': 'path_foot_a'} if k != 'path_foot_a' else {})}
       for k, L_, op, note in (('path_foot_a', 2.5, ['left', 'right'], 'a narrow sandy footpath worn through turf, one person wide: pale dry sand with small stones, turf lapping its soft edges, a broken grass line down the middle; runs straight across the cell'),
                               ('path_foot_b', 2.5, ['left', 'right'], 'the footpath wobbling within its cell: leaves and enters on the centre line, wanders 0.3 either side between'),
                               ('path_foot_short_a', 1.25, ['left', 'right'], 'a 1.25 length of the footpath, to shift a path half a cell'),
                               ('path_foot_end_a', 2.5, ['left'], 'where the footpath gives out in the heath: whole from the -X edge to the middle, then patches of sand thinning into turf to about 0.9; no cut edge'),
                               ('path_foot_mouth_a', 2.5, ['left', 'right'], 'path to paving: the footpath comes in at the -X edge and flares into a worn sand-and-earth apron the full 2.5 width of the +X edge, where paving (the quay, the chapel gate) or edge_cobble_fray_a takes over; a few setts kicked loose onto the sand'))},
    **{k: {'slot': 'ground_decal', 'size': [2.5, 0.014], 'width': 1.2, 'walkable': True, 'surface': 'path', 'open': op, 'place': ['heath', 'island', 'moor', 'pasture'],
           'origin': 'centre of its cell, at ground; lies 3-14 mm over the lawn or a grass tile like path_foot_a; ' + og,
           'note': note, **({'variant_of': 'path_foot_bend_a'} if k in ('path_foot_diag_a', 'path_foot_half_a', 'path_foot_half_b') else {}), **({'variant_of': 'path_foot_fork_a'} if k == 'path_foot_fork_b' else {})}
       for k, op, og, note in (
           ('path_foot_bend_a', ['left', 'front'], 'the sand meets the -X and -Y edge centres 0.96 wide, so it joins any straight path_foot piece; turn it in 90s for the other three turns',
            'the footpath turning 90°: a quarter circle (radius 1.25 on its centre line) from the -X edge centre round to the -Y edge centre'),
           ('path_foot_diag_a', ['left-front corner', 'right-back corner'], 'the path runs corner to corner from (-1.25, -1.25) to (1.25, 1.25) (Blender x, y); its mouth at each corner is 0.96 wide square to the path, so it overhangs the two side cells by up to 0.34 there',
            'the footpath running at 45° across the grid: corner to corner, lay along a diagonal of cells; ends with path_foot_half_a or _b to rejoin a straight path'),
           ('path_foot_half_a', ['left', 'right-back corner'], 'from the -X edge centre (0.96 wide, like path_foot_a) to the +X+Y corner (0.96 wide at 45°, like path_foot_diag_a)',
            'half a bend: the footpath leaving a straight run and turning 45° into a diagonal; the two halves are mirror images, since a decal turns but never flips'),
           ('path_foot_half_b', ['left', 'right-front corner'], 'from the -X edge centre to the +X-Y corner: path_foot_half_a mirrored',
            'half a bend the other way: the straight footpath turning 45° to the right into a diagonal'),
           ('path_foot_fork_a', ['left', 'front', 'back'], 'the stem meets the -X edge centre, the arms the -Y and +Y edge centres, each 0.96 wide; the +X edge is turf',
            'the footpath forking: a Y, the stem from -X, the sand worn wide where the arms part with a turf tongue in the crotch, the arms curving out to -Y and +Y'),
           ('path_foot_fork_b', ['left', 'right', 'back'], 'the main path runs along X edge centre to edge centre; the side path meets the +Y edge centre 0.96 wide',
            'a T: the footpath straight through with a fainter side path leaving it for +Y, cutting the junction corner, narrower and patchier, no grass line'))},
    **{k: dict({'slot': 'ground_tile', 'size': [2.5, RISE], 'rise': RISE, 'width': 1.2, 'walkable': True, 'surface': 'path', 'open': op, 'place': ['heath', 'island', 'moor'],
                'origin': 'centre of its cell, at the lower ground; the turf climbs one rise (0.60) toward +X, to meet a ground_rise_top_a there',
                'note': note, **({'variant_of': 'path_steps_turf_a'} if k != 'path_steps_turf_a' else {})}, **st_m)
       for k, op, note, st_m in (
           ('path_steps_turf_a', ['left', 'right'], 'the island footpath climbing a slope in two steps: rough granite risers about 1.2 across set into the turf, sand treads, turf and heather crowding the stones\' ends. The sand meets the -X edge centre at ground and the +X edge centre at 0.60, 0.96 wide, so path_foot pieces join it below and on the rise; the turf eases into ground_slope_a\'s surface at the side edges, so lay ground_slope_a along the same rise either side (its edge line on this cell\'s +X edge). Risers show when the path climbs away from the camera; the turf banks carry it from the other views',
            {'risers': 2, 'riser': 0.30, 'steps': [{'at': g(-0.40, 0, 0.30), 'rise': 0.30}, {'at': g(0.50, 0, 0.60), 'rise': 0.30}]}),
           ('path_steps_turf_b', ['left', 'right'], 'one step and a longer tread: a riser at x -0.50 to 0.30, then the sand climbs evenly to 0.60 by the +X edge. Joins and neighbours as path_steps_turf_a',
            {'risers': 1, 'riser': 0.30, 'steps': [{'at': g(-0.50, 0, 0.30), 'rise': 0.30}]}),
           ('path_steps_turf_turn_a', ['front', 'right'], 'the steps turning as they climb: the path comes in at the -Y edge centre at ground (along the foot of the rise) and bends round a quarter circle (radius 1.25 about the +X-Y corner) to leave at the +X edge centre at 0.60, two risers on the bend. For a turn the other way, mirror it across the path line (scale z -1 in glTF), since turning it would turn the rise too; neighbours as path_steps_turf_a',
            {'risers': 2, 'riser': 0.30}))},
    'path_puddle_a': {'slot': 'ground_decal', 'size': [1.3, 0.007], 'surface': 'water', 'walkable': True, 'origin': 'centre, at ground; lies 4-7 mm over a path, track or yard',
                      'note': 'a puddle for a field gateway or a yard'},
    **{f'edge_retain_h12_{v}': dict({'slot': 'ground_edge', 'edge': 'retain', 'size': [2.5, LV + 0.04], 'rise': LV, 'open': ['left', 'right'],
        'origin': EDGE_ORIGIN + '; the upper level\'s tiles sit at y = 1.20 on +Z', 'faces': {'outside': 'rubble face (-Z)'}, 'note': note,
        'decor': [{'name': 'line_base', 'at': g(0, 0.12, 0), 'facing': OUT_}, {'name': 'terrace_edge', 'at': g(0, -0.40, LV), 'facing': UP}]}, **({'variant_of': 'edge_retain_h12_a'} if v != 'a' else {}))
        for v, note in (('a', 'rubble, dressed base and coping'), ('b', 'a drain spout and a weep hole'), ('c', 'moss, grass at the foot'))},
    **{f'edge_rock_h12_{v}': dict({'slot': 'ground_edge', 'edge': 'rock', 'size': [2.5, LV + 0.04], 'rise': LV, 'open': ['left', 'right'],
        'origin': EDGE_ORIGIN + '; the upper level\'s tiles sit at y = 1.20 on +Z', 'faces': {'outside': 'turf bank with boulders (-Z)'}, 'walkable': False, 'note': note,
        'replaces': 'edge_retain_h12_a', 'decor': [{'name': 'terrace_edge', 'at': g(0, -0.40, LV), 'facing': UP}]}, **({'variant_of': 'edge_rock_h12_a'} if v != 'a' else {}))
        for v, note in (('a', 'granite boulders in a turf bank, a grass lip: a wild level edge'), ('b', 'boulders, lichen'), ('c', 'one big boulder up to the lip'))},
    'edge_rock_h12_short_a': {'slot': 'ground_edge', 'edge': 'rock', 'size': [1.25, LV + 0.04], 'rise': LV, 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'walkable': False, 'replaces': 'edge_retain_h12_short_a'},
    'edge_rock_h12_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'rock', 'size': [0.95, LV + 0.04], 'rise': LV, 'walkable': False, 'note': 'a boulder pile on the corner'}, **CORNER_OUT_G),
    'edge_rock_h12_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'rock', 'size': [0.75, LV + 0.04], 'rise': LV, 'walkable': False, 'note': 'turf fills the notch, a boulder in the valley'}, **CORNER_IN_G),
    **{f'cliff_sea_h24_{v}': dict({'slot': 'ground_edge', 'edge': 'cliff_sea', 'size': [L_, SC + 0.04], 'footprint': [L_, 1.2], 'rise': SC, 'open': ['left', 'right'],
        'origin': EDGE_ORIGIN.replace('outside on -Z', 'the sea on -Z') + '; the upper level\'s tiles sit at y = 2.40 on +Z', 'faces': {'outside': 'jointed granite face (-Z), its foot in the sea'},
        'surface': 'water', 'water_surface': WS, 'bed': BED, 'walkable': False, 'note': note,
        'decor': [{'name': 'terrace_edge', 'at': g(0, -0.40, SC), 'facing': UP}]}, **({'variant_of': 'cliff_sea_h24_a'} if v == 'b' else {}))
        for v, L_, note in (('a', 2.5, 'a granite sea cliff two levels high: columns between vertical joints stepping back in tiers, ledges with sea pinks, lichen, a wet dark foot with weed'),
                            ('b', 2.5, 'other columns and ledges, for long runs'), ('short_a', 1.25, 'half a run'))},
    'cliff_sea_h24_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'cliff_sea', 'size': [1.15, SC + 0.04], 'rise': SC, 'walkable': False, 'note': 'a headland point: the tiers rounded round the corner'}, **CORNER_OUT_G),
    'cliff_sea_h24_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'cliff_sea', 'size': [1.28, SC + 0.04], 'rise': SC, 'walkable': False, 'note': 'a cove\'s back: rock and turf fill the notch, a wet fallen block at the foot'}, **CORNER_IN_G),
    'edge_retain_h12_short_a': {'slot': 'ground_edge', 'edge': 'retain', 'size': [1.25, LV + 0.04], 'rise': LV, 'open': ['left', 'right'], 'origin': EDGE_ORIGIN},
    'edge_retain_h12_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'retain', 'size': [0.74, LV + 0.16], 'rise': LV, 'note': 'a dressed pier on the corner',
        'decor': [{'name': 'post_top', 'at': g(-0.19, -0.19, LV + 0.16), 'facing': UP}]}, **CORNER_OUT_G),
    'edge_retain_h12_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'retain', 'size': [0.45, LV + 0.04], 'rise': LV, 'note': 'fills the notch behind both runs'}, **CORNER_IN_G),
    'step_flight8_in_a': {'slot': 'ground_step', 'size': [2.5, LV + 0.04], 'risers': 8, 'riser': 0.15, 'going': 0.30, 'width': 1.6, 'walkable': True, 'surface': 'flag', 'replaces': 'edge_retain_h12_a',
        'footprint': [2.5, 2.5], 'origin': 'the retaining edge\'s origin; climbs into the upper cell behind it (+Z), which gets no tile'},
    'step_flight8_in_tall_a': {'slot': 'ground_step', 'size': [2.5, 2 * LV + 0.04], 'rise': 2 * LV, 'risers': 16, 'riser': 0.15, 'going': 0.30, 'width': 1.6, 'walkable': True, 'surface': 'flag',
        'replaces': 'edge_retain_h12_a', 'variant_of': 'step_flight8_in_a', 'footprint': [2.5, 5.0],
        'origin': 'the lower retaining edge\'s origin; climbs two levels into the two cells behind it (+Z), which get no tiles: the middle terrace cell and the upper one',
        'note': 'for stacked terraces (edges 2.5 apart): replaces the edge_retain_h12 span at the foot and the one at the second edge; the cheeks are level with the middle terrace through the first cell and with the upper one through the second'},
    **{f'step_flight8_along_{s_}': {'slot': 'ground_step', 'size': [2.5, LV + KERB], 'risers': 8, 'riser': 0.15, 'going': 0.30, 'width': ALONG_W, 'walkable': True, 'surface': 'flag',
        'footprint': [2.5, 2.5], 'origin': 'the retaining edge\'s origin; stands on the lower side (-Z), a full cell out (as step_landing_a), in front of an edge_retain_h12 span', 'rises_toward': [1 if s_ == 'l' else -1, 0, 0]} for s_ in 'lr'},
    'step_landing_a': {'slot': 'ground_step', 'size': [2.5, LV + 0.04], 'footprint': [2.5, 2.5], 'top': LV + 0.02, 'rise': LV, 'walkable': True, 'surface': 'flag',
        'origin': 'centre of the cell, at ground (as ground_rise_top_h12_a); stands on the lower level', 'faces': {'retain': [[1, 0, 0], [0, 0, -1]]}, 'open': ['left', 'front'],
        'note': 'a landing one level up: retaining faces on +X and -Z (as edge_retain_h12_a), open on -X and +Z, where a step_flight8_along arrives and the next leaves. '
                'Stand it with its open +Z side against the wall; two stacked make a 2.48 switchback',
        'decor': [{'name': 'landing_corner', 'at': g(1.04, 1.04, LV + 0.16), 'facing': UP}]},
    **{f'path_ramp_along_h12_{s_}': {'slot': 'ground_step', 'size': [7.5, LV + KERB], 'rise': LV, 'width': ALONG_W, 'walkable': True, 'surface': 'cobble', 'cart': True,
        'footprint': [7.5, 2.5], 'rises_toward': [1 if s_ == 'l' else -1, 0, 0],
        'ramp': {'from': [-3.75 if s_ == 'l' else 3.75, 0.0, -ALONG_W / 2], 'to': [3.75 if s_ == 'l' else -3.75, LV, -ALONG_W / 2], 'width': ALONG_W},
        'origin': 'the retaining edge\'s origin at the middle of its three cells; stands on the lower side (-Z), a full cell out, in front of the wall (edge_retain_h12_* or the rig\'s drawn wall)',
        'note': 'a cart ramp along a masonry wall, climbing a level over three cells (about 1 in 6) beside the face, a full cell deep with a low kerb on its open side; at its head the cobbles meet the wall\'s coping. '
                'Its origin sits on a cell centre (three cells); two, with step_landing_a-like turns or end to end on stacked walls, climb further'} for s_ in 'lr'},
    'step_flight8_along_plinth_a': {'slot': 'ground_step', 'size': [2.5, LV - 0.07], 'rise': LV, 'walkable': False, 'fits': 'step_flight8_along',
        'origin': 'the retaining edge\'s origin, as step_flight8_along_*; stands on the lower side (-Z), a full cell out',
        'note': 'a rubble plinth one level high under step_flight8_along_l/_r (placed on it at y 1.20), so a flight along the wall can start a level up; stack plinths, '
                'and stack step_landing_a at the turns, to climb a 2.40 or 3.60 wall: flight, landing, plinth + flight, two landings, two plinths + flight'},
    'path_ramp_cobble_a': {'slot': 'ground_step', 'size': [2.5, LV + 0.04], 'rise': LV, 'width': 2.0, 'walkable': True, 'surface': 'cobble', 'replaces': 'edge_retain_h12_a', 'cart': True,
        'footprint': [2.5, 7.5], 'origin': 'the retaining edge\'s origin; rises into the upper level (+Z) over three cells, which get no tiles'},
    'edge_retain_arch_h36_a': {'slot': 'ground_step', 'edge': 'retain', 'size': [2.5, 3 * LV + 0.04], 'rise': 3 * LV, 'footprint': [2.5, 2.5], 'open': ['left', 'right'],
        'walkable': True, 'surface': 'cobble', 'replaces': 'edge_retain_h12_a', 'passage': {'width': 1.8, 'crown': 2.8, 'depth': 2.5},
        'origin': 'the retaining edge\'s origin on the lowest of three stacked edge_retain_h12 runs; the barrel runs 2.5 into +Z under the upper cell (no tiles there, below or on top) to a second, mirrored face on the far edge line',
        'note': 'an arched passage through a three-level (3.6) retaining wall, so a lower lane runs on under the upper terrace; both mouths finished, floor setts and vault drawn, the top flagged at 3.6. Sides join h12 stacks',
        'decor': [{'name': 'terrace_edge', 'at': g(0, -0.40, 3 * LV), 'facing': UP}, {'name': 'passage', 'at': g(0, 0.30, 0), 'facing': OUT_},
                  {'name': 'passage', 'at': g(0, -2.80, 0), 'facing': [0, 0, 1]}]},
    **{f'edge_retain_arch_h36_{v}': dict({'slot': 'ground_step', 'edge': 'retain', 'size': [run_, 3 * LV + 0.04], 'rise': 3 * LV, 'footprint': [run_, 2.5], 'open': ['left', 'right'],
        'walkable': True, 'surface': 'cobble', 'replaces': 'edge_retain_h12_a', 'passage': {'crown': 2.8, 'depth': 2.5},
        'origin': 'bottom centre of its run on the lowest of three stacked edge_retain_h12 runs; the barrel runs 2.5 into +Z under the upper cell', 'note': note,
        'decor': [{'name': 'terrace_edge', 'at': g(0, -0.40, 3 * LV), 'facing': UP}]}, **slice_meta(sl_, 'edge_retain_arch_h36', run_), **({'variant_of': 'edge_retain_arch_h36_mid_a'} if v == 'key_a' else {}))
       for v, sl_, run_, note in (('l', 'l', 1.25, 'the left jamb of the passage through a 3.6 retaining wall: the pier\'s three tiers, a quarter of the ring and barrel, half the keystone. l + r = edge_retain_arch_h36_a (a 1.8 passage); each mid widens it by 2.5'),
                                  ('r', 'r', 1.25, 'the right jamb of the passage (edge_retain_arch_h36_l mirrored)'),
                                  ('mid_a', 'mid', 2.5, '2.5 of the passage\'s flat crown: straight voussoirs at 2.78, rubble over them, setts below, the terrace flagged on top; both mouths'),
                                  ('key_a', 'key', 2.5, 'the flat crown with a keystone: the middle mid of an odd count'))},
    'edge_retain_planter_a': {'slot': 'ground_edge_addon', 'fits': 'edge_retain_h12', 'size': [2.0, 0.44], 'origin': 'the retaining edge\'s origin', 'note': 'a trough on the coping, ivy down the face'},
    'edge_retain_parapet_a': {'slot': 'ground_edge_addon', 'fits': 'edge_retain_h12', 'size': [2.5, 0.66], 'origin': 'the retaining edge\'s origin', 'note': 'a low wall on the coping, for drops beside paths'},
    **{k: dict({'slot': 'ground_edge_addon', 'fits': 'edge_retain_h12', 'edge': 'cistern_rim', 'size': [L_, 0.26], 'footprint': [L_, 0.61], 'top': round(CR_TOP, 3), 'open': ['left', 'right'],
        'origin': 'the retaining edge\'s origin (as edge_retain_parapet_a); lies over its coping, the lip overhanging the drop (-Z) by 0.14', 'walkable': False, 'note': note,
        'decor': ([{'name': 'spout', 'at': g(-0.55, 0.44, LV - 0.15), 'facing': OUT_}] if k == 'cistern_rim_a' else []) + [{'name': 'rim_top', 'at': g(x_, -0.16, CR_TOP), 'facing': UP} for x_ in xs]},
        **({'variant_of': 'cistern_rim_a'} if k != 'cistern_rim_a' else {}))
       for k, L_, xs, note in (('cistern_rim_a', 2.5, (0.0,), 'a sunk cistern\'s coping on a 1.2 level edge: dressed slabs with a bull-nosed lip over the basin, one worn down in a saddle by buckets, a lead spout under the lip with a green stain below it. Makes a level edge read as a built cistern'),
                               ('cistern_rim_b', 2.5, (-0.6, 0.85), 'other slabs, two worn saddles, no spout: for the rest of the run'),
                               ('cistern_rim_short_a', 1.25, (0.0,), 'half a run, on edge_retain_h12_short_a'))},
    'cistern_rim_corner_in_a': dict({'slot': 'ground_edge_corner', 'fits': 'edge_retain_h12_corner_in_a', 'edge': 'cistern_rim', 'size': [0.63, 0.27], 'walkable': False,
        'note': 'the basin\'s corner slab: the lip turns round it, a centimetre over the two runs\' ends; with edge_retain_h12_corner_in_a (the basin is the quadrant both legs leave into)',
        'decor': [{'name': 'post_top', 'at': g(-0.15, -0.15, CR_TOP + 0.012), 'facing': UP}]}, **CORNER_IN_G),
    **{k: {'slot': 'ground_edge_addon', 'fits': 'edge_retain_h12', 'edge': 'balustrade', 'size': [L_, 1.10], 'open': ['left', 'right'], 'origin': 'the retaining edge\'s origin (as edge_retain_parapet_a); stands on the coping',
           'note': note, 'decor': [{'name': 'post_top', 'at': g(x_, BY, B_PIER), 'facing': UP} for x_ in (-L_ / 2, L_ / 2)], **({'variant_of': 'edge_retain_balustrade_a'} if L_ < 2.5 else {})}
       for k, L_, note in (('edge_retain_balustrade_a', 2.5, 'an open stone balustrade on the coping: plinth rail, seven turned balusters, a heavy top rail, a half pier at each end (two spans make a full pier, an urn or a lamp stands on it)'),
                           ('edge_retain_balustrade_short_a', 1.25, 'half span, three balusters'))},
    'edge_retain_balustrade_corner_a': dict({'slot': 'ground_edge_corner', 'fits': 'edge_retain_h12_corner_out_a', 'edge': 'balustrade', 'size': [0.58, 1.24], 'note': 'a square pier dressed on both faces; takes in the half piers of the two runs, and ends a run on its own',
        'decor': [{'name': 'post_top', 'at': g(BY, BY, B_PIER + 0.14), 'facing': UP}]}, **CORNER_BOTH),
    **{f'step_balustrade_flight8_{s_}': {'slot': 'ground_step_addon', 'fits': f'step_flight8_along_{s_}', 'edge': 'balustrade', 'size': [2.5, 2.35],
        'origin': f'step_flight8_along_{s_}\'s origin and turn; stands on the flight\'s kerb on its open side (-Z, 2.4 out)', 'rises_toward': [1 if s_ == 'l' else -1, 0, 0],
        'note': 'the raking balustrade: a plumb turned baluster on each step of the flight\'s parapet, the rail 1.0 over the nosing line, a pier at the foot and the head; the head pier stands at the terrace balustrade\'s height. step_flight8_in_a\'s cheeks are level with the terrace: use edge_retain_balustrade_a turned along them',
        'decor': [{'name': 'post_top', 'at': g((1 if s_ == 'l' else -1) * u_, SY, nosing(RK_U[u_ > 0]) + 1.10), 'facing': UP} for u_ in (-1.13, 1.10)],
        **({'variant_of': 'step_balustrade_flight8_l'} if s_ == 'r' else {})} for s_ in 'lr'},
    'ground_square_border_a': {'slot': 'ground_edge', 'edge': 'border', 'size': [2.5, 0.009], 'open': ['left', 'right'], 'walkable': True, 'surface': 'flag',
        'origin': 'middle of the square\'s edge line, at ground; the band lies 0.6 inside it (+Z)'},
    'ground_square_border_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'border', 'size': [0.6, 0.01], 'walkable': True}, **CORNER_OUT_G),
    'ground_gutter_a': {'slot': 'ground_decal', 'size': [2.5, 0.007], 'walkable': True, 'origin': 'centre, at ground; runs along X down a street\'s centre line', 'open': ['left', 'right']},
    'ground_drain_a': {'slot': 'ground_decal', 'size': [0.72, 0.011], 'walkable': True, 'origin': 'centre, at ground; on a gutter or in a yard'},
    'ground_square_paving_a': t('flag', note='quiet flags in random bond for the body of a big square: two steps of stone, no joint crosses the tile, so 500 tiles make no pattern; turn freely'),
    'ground_square_paving_b': t('brick', variant_of='ground_square_paving_a', note='herringbone brick, as in Siena\'s Campo: two steps of the dirt ramp, old brick weathered brown (colourways red and grey); turn freely (a quarter turn mirrors the herringbone)'),
    'ground_square_paving_strip_a': {'slot': 'ground_decal', 'size': [2.5, 0.009], 'width': 0.40, 'walkable': True, 'surface': 'flag', 'open': ['left', 'right'],
        'origin': 'centre, at ground; runs along X over the paving, so lines of it cut a square into sections (the Campo\'s travertine lines)'},
    'ground_square_paving_strip_cross_a': {'slot': 'ground_decal', 'size': [2.5, 0.010], 'width': 0.40, 'walkable': True, 'surface': 'flag', 'variant_of': 'ground_square_paving_strip_a',
        'open': ['left', 'right', 'front', 'back'], 'origin': 'centre, at ground; where two strips cross, one along X and one along Z'},
    'ground_square_setts_a': t('cobble', note='banded setts for a square; bands along X: turn tiles so bands run parallel to the nearest side of the square'),
    'ground_square_setts_b': t('cobble', variant_of='ground_square_setts_a', note='with a drain grate in the middle'),
    'ground_square_centre_a': dict(t('flag'), size=[5.0, 5.0], footprint_cells=[2, 2], disc=2.0, origin='centre of the piece (a grid point), top at y = 0',
        note='a flagged disc of radius 2.0 in a dressed ring, radial setts to a dressed border; fits fountain_a (2.8)',
        decor=[{'name': 'square_centre', 'at': [0, 0.008, 0], 'facing': UP}]),
    'ground_square_centre_large_a': dict(t('flag'), size=[10.0, 10.0], footprint_cells=[4, 4], disc=3.0, origin='centre of the piece (a grid point), top at y = 0',
        note='a flagged disc of radius 3.0 in a dressed ring, radial setts to a dressed border; fits a fountain up to 5.6 across',
        decor=[{'name': 'square_centre', 'at': [0, 0.008, 0], 'facing': UP}]),
    'ground_rise_top_a': {'slot': 'ground_tile', 'size': [2.5, RISE], 'top': RISE, 'surface': 'grass', 'walkable': True, 'origin': 'centre at ground; its turf top at 0.60', 'open': TILE_OPEN},
    'ground_rise_top_h12_a': {'slot': 'ground_tile', 'size': [2.5, CLIFF], 'top': CLIFF, 'surface': 'grass', 'walkable': True, 'origin': 'centre at ground; its turf top at 1.20 (above a cliff)', 'open': TILE_OPEN},
    **{k: dict({'slot': 'ground_edge', 'edge': 'slope', 'size': [L_, RISE], 'rise': RISE, 'open': ['left', 'right'], 'walkable': True,
        'origin': 'the rise\'s edge line at ground; the rise on +Z, the slope runs down 1.25 onto the lower side (-Z)'}, **({'variant_of': 'ground_slope_a'} if k.endswith('_b') else {}))
       for k, L_ in (('ground_slope_a', 2.5), ('ground_slope_b', 2.5), ('ground_slope_short_a', 1.25))},
    'ground_slope_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'slope', 'size': [2.44, RISE], 'walkable': True, 'note': 'a stepped cone round a convex corner of a rise'}, **CORNER_OUT_G),
    'ground_slope_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'slope', 'size': [1.0, 0.25], 'walkable': True, 'note': 'the two slopes meet by themselves; this dresses the valley'}, **CORNER_IN_G),
    **{k: dict({'slot': 'ground_edge', 'edge': 'cliff', 'size': [L_, CLIFF + 0.04], 'rise': CLIFF, 'open': ['left', 'right'], 'walkable': False,
        'origin': 'the edge line at ground; the high ground (ground_rise_top_h12_a) on +Z, the face toward -Z'}, **({'variant_of': 'edge_cliff_a'} if k.endswith('_b') else {}))
       for k, L_ in (('edge_cliff_a', 2.5), ('edge_cliff_b', 2.5), ('edge_cliff_short_a', 1.25))},
    'edge_cliff_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'cliff', 'size': [1.2, CLIFF + 0.06], 'walkable': False}, **CORNER_OUT_G),
    'edge_cliff_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'cliff', 'size': [0.56, CLIFF + 0.04], 'walkable': False}, **CORNER_IN_G),
    **{f'ground_outcrop_{v}': {'slot': 'ground_feature', 'size': [1.6, h], 'walkable': False, 'origin': 'centre at ground; turn freely', **({'variant_of': 'ground_outcrop_a'} if v != 'a' else {})}
       for v, h in (('a', 0.75), ('b', 1.10), ('c', 0.40))},
    **{f'path_holloway_{v}': dict(t('path'), size=[2.5, 1.10], note='a lane sunk between banks 0.9 high with scrub on top; along X; the lane 1.44 wide', **({'variant_of': 'path_holloway_a'} if v != 'a' else {})) for v in 'ab'},
    'ground_waystone_a': {'slot': 'ground_feature', 'size': [0.44, 1.05], 'walkable': False, 'origin': 'centre at ground', 'note': 'a standing stone by a crossroads'},
    **{f'rubble_heap_{v}': {'slot': 'ground_feature', 'size': [w_, h_], 'footprint': [w_, d_], 'walkable': False, 'origin': 'centre at ground; turn freely', 'place': 'the foot of a broken wall or a breach (townwall_*_ruin_*), walk-around clutter',
        'note': n_, **({'variant_of': 'rubble_heap_a'} if v != 'a' else {})}
       for v, w_, d_, h_, n_ in (('a', 2.2, 1.6, 0.80, 'a heap of fallen dressed blocks on a rubble core'), ('b', 2.0, 1.1, 0.52, 'a long low spill, lies along X at the foot of a wall'),
                                 ('c', 1.6, 1.2, 0.42, 'a few fallen blocks with little core, for a breach floor'))},
    **{f'rubble_block_{v}': {'slot': 'ground_feature', 'size': [0.56, h_], 'walkable': False, 'origin': 'centre at ground; turn freely', 'note': n_, **({'variant_of': 'rubble_block_a'} if v != 'a' else {})}
       for v, h_, n_ in (('a', 0.28, 'one fallen dressed block lying flat'), ('b', 0.42, 'one fallen block tipped up on a stone'))},
    'path_ford_a': {'slot': 'ground_crossing', 'size': [5.0, 0.44], 'width': 2.2, 'walkable': True, 'surface': 'cobble', 'water_surface': WS,
        'origin': 'centre at ground; the road runs along X through a stream 2.5 wide along Z (banks at x = +-1.25); give the stream its water region'},
    'kerb_a': {'slot': 'ground_edge', 'edge': 'kerb', 'size': [2.5, 0.06], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'cobble', 'walkable': True, 'straddles': [-0.12, 0.16],
               'decor': [{'name': 'kerb', 'at': g(0, 0.12, 0.05), 'facing': OUT_}]},
    'kerb_b': {'slot': 'ground_edge', 'edge': 'kerb', 'size': [2.5, 0.06], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'cobble', 'walkable': True, 'variant_of': 'kerb_a', 'note': 'one stone sunk, one chipped'},
    'kerb_short_a': {'slot': 'ground_edge', 'edge': 'kerb', 'size': [1.25, 0.06], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'cobble', 'walkable': True},
    'kerb_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'kerb', 'size': [0.32, 0.07], 'walkable': True}, **CORNER_BOTH),
    **{f'edge_{sf}_grass_{v}': dict({'slot': 'ground_edge', 'edge': 'ragged', 'size': [2.5, 0.07], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': sf, 'outside': 'grass', 'walkable': True,
        'reach': [-0.30, 0.30], 'mirror': True, 'note': 'the boundary wanders up to 0.3 either side of the tile line and meets it at both ends; mirror with scale x -1. gen/edges.ts picks variant and mirror so neighbours differ',
        'decor': [{'name': 'path_edge', 'at': g(0, 0.40 if sf == 'cobble' else 0.35, 0), 'facing': OUT_}]}, **({'variant_of': f'edge_{sf}_grass_a'} if v != 'a' else {}))
       for sf in ('cobble', 'path') for v in 'abcd'},
    **{f'edge_sand_grass_{v}': dict({'slot': 'ground_edge', 'edge': 'ragged', 'size': [2.5, 0.07], 'footprint': [2.5, 1.0], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'sand', 'outside': 'grass',
        'walkable': True, 'reach': [-1.0, 0.70], 'mirror': True, 'place': 'above a beach: ground_sand_tile_a on -Z, the lawn (or machair) on +Z; the transition to the Strand',
        'note': 'grass giving way to dry sand: the boundary wanders up to 0.3 either side of the tile line, tufts of dune grass thin out over the sand to about 0.9 out, scrapes of blown sand in the turf; mirror with scale x -1'},
        **({'variant_of': 'edge_sand_grass_a'} if v != 'a' else {})) for v in 'ab'},
    **{f'edge_cobble_fray_{v}' + ('_a' if v == 'short' else ''): dict({'slot': 'ground_edge', 'edge': 'fray', 'size': [L_, 0.07], 'footprint': [L_, 1.15], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN,
        'surface': 'cobble', 'outside': 'grass', 'walkable': True, 'reach': [-0.05, 1.15], 'mirror': True, 'place': ['quay', 'island', 'chapel gate', 'harbour'],
        'note': note}, **({'variant_of': 'edge_cobble_fray_a'} if v != 'a' else {}))
       for v, L_, note in (('a', 2.5, 'paving breaking up into turf, no kerb: cobble_tile_a\'s setts run on 0.3 past the tile line gapped with earth, then bare earth with loose setts and a flag or two thinning out to about 0.8, then turf lobes and lone stones to about 1.15; the bands meet the same depths at both ends, so any fray joins any other; mirror with scale x -1'),
                           ('b', 2.5, 'the fray with other gaps and stones'), ('c', 2.5, 'the fray more broken: more gaps in the setts, three flags tipped out'),
                           ('short', 1.25, 'a 1.25 length of the fray'))},
    'edge_cobble_fray_corner_out_a': dict({'slot': 'ground_edge_corner', 'edge': 'fray', 'size': [1.15, 0.07], 'walkable': True,
        'note': 'the paving turns a convex corner: the setts, earth and loose stones swung round the point'}, **CORNER_OUT_G),
    'edge_cobble_fray_corner_in_a': dict({'slot': 'ground_edge_corner', 'edge': 'fray', 'size': [0.95, 0.07], 'walkable': True,
        'note': 'the turf notch between two frays: a pad 1.8 cm proud over the square [0, 0.95] where the two runs cross, the setts an L round the point, earth, turf in the far corner'}, **CORNER_IN_G),
    **{k: dict({'slot': 'ground_decal', 'edge': 'overgrowth', 'size': [2.5, sz], 'footprint': [2.5, 0.80], 'open': ['left', 'right'], 'walkable': True, 'surface': 'paving', 'outside': 'grass',
        'reach': [-0.50, 0.30], 'place': ['quay', 'island', 'harbour', 'chapel gate', 'wall foot'],
        'origin': EDGE_ORIGIN + '; lies 6-30 mm over the paving (tufts to 0.13), so it sits on top of any paving edge, a kerb lip or a fray; laid on a cell centre with no turn at a cobble_tile_a +Z edge, the joint weeds sit in the drawing\'s own joints',
        'note': note}, **({'variant_of': 'ground_overgrowth_a'} if k != 'ground_overgrowth_a' else {}))
       for k, sz, note in (('ground_overgrowth_a', 0.13, 'plants over the paving\'s edge where it meets turf: verge turf lapping 0.1-0.25 over the setts, moss creeping out in front, grass tufts, sea pinks and flat weeds on the edge, and green running down the sett joints for about 0.5; the turf front comes back to the same depth at both ends, so strips join'),
                           ('ground_overgrowth_b', 0.12, 'a sparser strip: fewer tufts, one thrift, less green in the joints'))},
    'ground_overgrowth_corner_a': dict({'slot': 'ground_decal', 'edge': 'overgrowth', 'size': [0.40, 0.13], 'walkable': True, 'variant_of': 'ground_overgrowth_a',
        'note': 'the request\'s c: the paving\'s convex corner, where two ground_overgrowth strips (laid along the legs, ending at the point) meet; the turf wrapped round the point, moss, a big tuft and two thrift cushions on it'}, **CORNER_OUT_G),
    **{k: {'slot': 'ground_decal', 'size': sz, 'walkable': True, 'origin': 'centre, at ground; stands on any paving away from the edge; turn it freely', 'place': ['quay', 'island', 'harbour', 'yard'], 'note': note,
           **({'variant_of': 'ground_overgrowth_clump_a'} if k != 'ground_overgrowth_clump_a' else {})}
       for k, sz, note in (('ground_overgrowth_clump_a', [0.60, 0.14], 'a free tuft of grass and a thrift cushion rooted in a joint on the paving, a moss collar and sprigs running off down the joints'),
                           ('ground_overgrowth_clump_b', [0.50, 0.07], 'a moss cushion on the paving: a low three-tier dome, fingers of moss down the joints, a few blades of grass through it'))},
    'edge_cobble_grass_earth_a': {'slot': 'ground_edge', 'edge': 'ragged', 'size': [2.5, 0.07], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'cobble', 'outside': 'grass', 'walkable': True,
                                  'reach': [-0.10, 0.70], 'mirror': True, 'variant_of': 'edge_cobble_grass_a', 'note': 'a strip of bare earth 0.3-0.6 wide between the setts and the grass, thinning out at both ends; about a third of a cobble edge'},
    **{f'edge_verge_{v}': dict({'slot': 'ground_edge', 'edge': 'verge', 'size': [2.5, 0.06], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'paving', 'outside': 'grass',
        'walkable': True, 'reach': [-0.70, 0.45], 'note': 'turf over a paving edge, sloping into the lawn shader (groundY -0.08)'}, **({'variant_of': 'edge_verge_a'} if v != 'a' else {})) for v in 'abc'},
    'edge_verge_short_a': {'slot': 'ground_edge', 'edge': 'verge', 'size': [1.25, 0.05], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'paving', 'outside': 'grass', 'walkable': True},
    'edge_verge_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'verge', 'size': [1.0, 0.05], 'walkable': True}, **CORNER_BOTH),
    'edge_retain_a': {'slot': 'ground_edge', 'edge': 'retain', 'size': [2.5, RT + 0.02], 'rise': RT, 'open': ['left', 'right'], 'origin': EDGE_ORIGIN + '; the terrace tiles sit at y = 0.45 on +Z',
                      'faces': {'outside': 'rubble face (-Z)'}, 'decor': [{'name': 'line_base', 'at': g(0, 0.04, 0), 'facing': OUT_}, {'name': 'terrace_edge', 'at': g(0, -0.40, RT), 'facing': UP}]},
    'edge_retain_short_a': {'slot': 'ground_edge', 'edge': 'retain', 'size': [1.25, RT + 0.02], 'rise': RT, 'open': ['left', 'right'], 'origin': EDGE_ORIGIN},
    'edge_retain_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'retain', 'size': [0.36, RT + 0.03], 'rise': RT}, **CORNER_BOTH),
    'step_perron_a': {'slot': 'ground_step', 'size': [5.0, 1.40], 'footprint': [5.0, 2.5], 'risers': 5, 'riser': PR_RISE, 'going': PR_GO, 'width': 2 * PR_W,
                      'top': PR_TOP, 'rise': PR_TOP, 'landing': PR_LAND, 'walkable': True, 'surface': 'flag',
                      'origin': 'the door\'s origin (bottom centre of the wall\'s outer face, at the square); the perron stands out 2.5 on -Z',
                      'note': 'broad steps up to a raised hall door (a ground floor on a 0.9 plinth): a flagged landing 1.25 deep at 0.90, five 0.18 risers, rubble cheeks with a dressed coping raking with the flight, a ball finial on a pier at each cheek\'s foot',
                      'decor': [{'name': 'landing', 'at': g(0, 0.60, PR_TOP), 'facing': OUT_}] + [{'name': 'post_top', 'at': g(sx * 2.34, 2.31, 1.40), 'facing': UP} for sx in (-1, 1)]},
    'cellar_hatch_a': {'slot': 'ground_apron', 'size': [1.6, 0.022], 'footprint': [1.6, 1.2], 'starts': CH_Y0, 'reach': CH_Y1, 'walkable': True, 'surface': 'wood', 'state': 'shut',
                       'origin': 'the wall line at a bay centre (bottom centre of the wall\'s outer face), as an apron; the hatch lies on -Z from 0.28 to 1.48',
                       'place': 'in front of a house or an inn, on a bay without a door (the plinth stands 0.26 out): a barrel drop, a back way into the cellar',
                       'note': 'two plank leaves meeting on the centre line in a dressed stone frame flush with the pavement (top 0.02), iron strap hinges and a ring on each',
                       'decor': [{'name': 'hatch', 'at': g(0, (CH_Y0 + CH_Y1) / 2, 0.02), 'facing': UP}]},
    'cellar_hatch_open_a': {'slot': 'ground_apron', 'size': [1.6, 0.74], 'footprint': [1.6, 1.2], 'starts': CH_Y0, 'reach': CH_Y1, 'walkable': False, 'surface': 'wood', 'state': 'open',
                            'variant_of': 'cellar_hatch_a', 'origin': 'as cellar_hatch_a',
                            'note': 'the leaves thrown up past upright, leaning out, the stair going down from the street side toward the wall into the dark; walk in from -Z (the street side)',
                            'decor': [{'name': 'stair_head', 'at': g(0, CH_IY1 - 0.12, 0.012), 'facing': OUT_}]},
    'step_stone_a': {'slot': 'ground_step', 'size': [2.5, 0.15], 'risers': 1, 'riser': 0.15, 'going': 0.35, 'walkable': True, 'surface': 'flag',
                     'origin': 'middle of the upper level\'s edge, at the lower ground; the step stands out on -Z'},
    'step_stone_b': {'slot': 'ground_step', 'size': [2.5, 0.15], 'risers': 1, 'riser': 0.15, 'going': 0.35, 'walkable': True, 'surface': 'flag', 'variant_of': 'step_stone_a', 'note': 'worn tread, chipped nosing'},
    'step_flight3_a': {'slot': 'ground_step', 'size': [2.5, 0.45], 'risers': 3, 'riser': 0.15, 'going': 0.30, 'walkable': True, 'surface': 'flag', 'replaces': 'edge_retain_a',
                       'origin': 'the terrace edge (edge_retain_a\'s origin); the flight stands out 0.94 on -Z', 'note': 'treads 2.2 wide between stepped cheek walls'},
}}
FIELD = {'slot': 'field_tile', 'size': [2.5, 2.5], 'top': 0.0, 'surface': 'tilled', 'walkable': True, 'open': TILE_OPEN, 'origin': 'centre of the base (y = 0)',
         'rows': 5, 'row_axis': [1, 0, 0], 'row_pitch': 0.5, 'row_offsets': [round(-y, 3) for y in RIDGES], 'ridge_top': RIDGE_TOP,
         'note': 'rows run along local X and continue tile to tile; crops sit on it with the same origin and turn'}
META['pieces'].update({
    'field_furrow_a': dict(FIELD), 'field_furrow_b': dict(FIELD, variant_of='field_furrow_a', note='weeds and stones between the rows'),
    'field_edge_a': {'slot': 'ground_edge', 'edge': 'field', 'size': [2.5, 0.13], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'tilled', 'outside': 'grass', 'walkable': True,
                     'fits_lines': ['fence_rail', 'fence', 'lowwall', 'hedge'], 'note': 'turf margin over the row ends; a line on the same edge line, outer face out, stands on it',
                     'decor': [{'name': 'plot_edge', 'at': g(0, -0.30, 0.13), 'facing': OUT_}]},
    'field_edge_b': {'slot': 'ground_edge', 'edge': 'field', 'size': [2.5, 0.13], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'tilled', 'outside': 'grass', 'walkable': True,
                     'variant_of': 'field_edge_a', 'fits_lines': ['fence_rail', 'fence', 'lowwall', 'hedge'], 'decor': [{'name': 'plot_edge', 'at': g(0, -0.30, 0.13), 'facing': OUT_}]},
    'field_edge_short_a': {'slot': 'ground_edge', 'edge': 'field', 'size': [1.25, 0.13], 'open': ['left', 'right'], 'origin': EDGE_ORIGIN, 'surface': 'tilled', 'outside': 'grass', 'walkable': True},
    'field_edge_corner_a': dict({'slot': 'ground_edge_corner', 'edge': 'field', 'size': [1.1, 0.16], 'walkable': True, 'decor': [{'name': 'plot_corner', 'at': g(-0.30, -0.30, 0.13), 'facing': [0.707, 0, -0.707]}]}, **CORNER_BOTH),
})
CROP_H = {'cabbage': [0.06, 0.16, 0.30], 'wheat': [0.17, 0.62, 0.90], 'vine': [1.20, 1.20, 1.20]}
for crop in ('cabbage', 'wheat', 'vine'):
    for st in (1, 2, 3):
        META['pieces'][f'crop_{crop}_{st}'] = {'slot': 'crop', 'crop': crop, 'stage': st, 'stages': 3, 'fits': 'field_furrow', 'size': [2.5, CROP_H[crop][st - 1]],
            'origin': 'the field tile\'s origin and turn', 'walkable': crop != 'vine', 'blocks_sight': crop == 'wheat' and st == 3,
            'note': {'cabbage': 'five heads on each ridge', 'wheat': 'a standing row on each ridge', 'vine': 'two rows on stakes and wires, 1.25 apart (rows continue tile to tile)'}[crop]}
for v, note in (('a', 'cabbages, herbs, a few flowers'), ('b', 'leeks and young cabbages'), ('c', 'seedlings')):
    META['pieces'][f'field_bed_{v}'] = {'slot': 'field_bed', 'size': [2.5, 0.26], 'footprint': [2.5, 1.25], 'origin': 'centre of the bed, at ground', 'walkable': False, 'note': note,
                                       'decor': [{'name': 'bed_end', 'at': g(1.35, 0, 0), 'facing': [1, 0, 0]}], **({'variant_of': 'field_bed_a'} if v != 'a' else {})}
FB_META = {'slot': 'flower_bed', 'walkable': False, 'origin': 'centre of the bed, at ground; runs along X, 0.8 deep (glTF X, Z)'}
META['pieces']['field_bed_flowers_a'] = dict(FB_META, size=[2.5, 0.40], footprint=[2.5, 0.8], season='summer',
    note='A kerbed flower bed: dressed kerb 0.15 high all round, earth, flower clumps 0.26-0.40 in red, yellow and white, a gap near the middle. Lay along a house front, a street edge or a terrace foot; ends are kerbed, so runs butt end to end. Seasons: _spring, _autumn, _winter.',
    decor=[{'name': 'bed_end', 'at': g(1.25, 0, 0), 'facing': [1, 0, 0]}])
META['pieces']['field_bed_flowers_short_a'] = dict(FB_META, size=[1.25, 0.36], footprint=[1.25, 0.8], note='the flower bed at half length, for a gap or a short front')
META['pieces']['field_bed_flowers_corner_a'] = dict(FB_META, size=[0.8, 0.38], footprint=[0.8, 0.8],
    origin='centre of the square, at ground; stand it where two runs\' centre lines cross, the runs butting its faces',
    note='a square bed with one clump, to turn a run round a corner')
for season, h, note in (('spring', 0.24, 'spring bulbs: low clumps of yellow, white and purple, more earth showing'),
                        ('autumn', 0.40, 'autumn: bronze leaves, dark seed heads on stalks, a few late yellow flowers'),
                        ('winter', 0.20, 'winter: cut back to stubs, an evergreen mound here and there')):
    META['pieces'][f'field_bed_flowers_a_{season}'] = dict(FB_META, size=[2.5, h], footprint=[2.5, 0.8], season=season, variant_of='field_bed_flowers_a', note=note)
APRON = {'slot': 'ground_apron', 'walkable': True, 'origin': 'the door slice\'s origin (bottom centre of the wall\'s outer face)', 'starts': 0.28,
         'note': 'lies in front of the house step (0.30 out, 0.15 high)'}
for kind, surface, top in (('flag', 'flag', 0.02), ('path', 'path', 0.01)):
    for s_, fits, depth in (('l', 'door_slice_l', 1.30), ('m', 'door_slice_m', 1.30), ('r', 'door_slice_r', 1.30)):
        META['pieces'][f'apron_{kind}_{s_}'] = dict(APRON, size=[1.25, top], reach=depth, fits=fits, surface=surface,
            decor=[{'name': 'beside_door', 'at': g(0.40 if s_ == 'l' else -0.40, 0.70, top), 'facing': OUT_}] if s_ != 'm' else [])

# ---- slices (kit 1.5): sets already built as ends and repeating bays get the metadata; the one-piece versions
# name the slices that rebuild them
_P = META['pieces']
for side in 'lr':
    _P[f'edge_retain_balustrade_{side}'] = dict({'slot': 'ground_edge_addon', 'fits': 'edge_retain_h12', 'edge': 'balustrade', 'size': [1.25, 1.62], 'open': ['right' if side == 'l' else 'left'],
        'origin': 'bottom centre of its run, at the retaining edge\'s origin (as edge_retain_parapet_a); stands on the coping',
        'note': f'the {"left" if side == "l" else "right"} end of a balustrade run: a newel pier with a ball finial, three balusters, half a pier at the seam. A run is edge_retain_balustrade_l + n x edge_retain_balustrade_a + _r',
        'decor': [{'name': 'post_top', 'at': g(-0.445 if side == 'l' else 0.445, BY, B_PIER + 0.48), 'facing': UP}]}, **slice_meta(side, 'edge_retain_balustrade', 1.25))
_P['edge_retain_balustrade_a'].update(slice_meta('mid', 'edge_retain_balustrade', 2.5))
_P['bridge_arch_span_a'].update(slice_meta('mid', 'bridge_arch', 5.0, 5.0))
_P['bridge_arch_end_a'].update(slice_meta('lr', 'bridge_arch', 2.5, 5.0))
_P['edge_retain_arch_h36_a'].update(slice_set='edge_retain_arch_h36', assembly=assembly(('edge_retain_arch_h36_l', -0.625), ('edge_retain_arch_h36_r', 0.625)))
_P['bridge_skyway_s25_a'].update(slice_set='bridge_skyway', assembly=assembly(('bridge_skyway_l', -0.625), ('bridge_skyway_r', 0.625)))
_P['bridge_skyway_a'].update(slice_set='bridge_skyway', assembly=assembly(('bridge_skyway_l', -1.875), ('bridge_skyway_mid_a', 0.0), ('bridge_skyway_r', 1.875)))

# the pier on piles (request pier_pile_a): l + n x mid + r, the r being the 5.0 landing stage
_PP = {'slot': 'pier', 'width': 3.0, 'deck': PP_DECK, 'walkable': True, 'place': ['harbour', 'quay', 'bay'],
       'origin': 'bottom centre of its run, at ground (the water surface 0.30 under it); the pier runs out over the water along +X (glTF), the deck 1.5 over the still water'}
_P['pier_pile_l'] = dict(_PP, size=[2.5, PP_DECK + 1.15], open=['right'], **slice_meta('l', 'pier_pile', 2.5),
    note='The land end: a 3.0 deck span whose -X end rests on a bearer (on dock_abutment_a\'s sill, a step under edge_quay_h18_a\'s paving), a pair of tall posts there, a bent of three piles, cleats.',
    decor=[{'name': 'post_top', 'at': g(-1.0, sy * 1.52, PP_DECK + 1.15), 'facing': UP} for sy in (-1, 1)])
_P['pier_pile_mid_a'] = dict(_PP, size=[2.5, PP_DECK + 0.34], open=['left', 'right'], **slice_meta('mid', 'pier_pile', 2.5),
    note='One 2.5 span: planks across four stringers, a headstock on three piles at its centre, the outer two standing 0.3 proud and rope-wrapped at the water, X-braced. Repeat for length.')
_P['pier_pile_r'] = dict(_PP, size=[5.0, PP_DECK + 0.74], width=5.0, open=['left'], **slice_meta('r', 'pier_pile', 5.0),
    note='The landing stage at the head, 5.0 x 5.0, for unloading the big ships: three bents of piles (the seaward ones standing 0.7 proud), braced along the sides, two bollards, four cleats, a fascia round the edge, '
         'rope-wrapped fender piles and a ladder down to the water on the head (+X), one plank lost. Ships moor along either side or the head.',
    decor=[{'name': 'post_top', 'at': g(1.95, sy * 1.85, PP_DECK + 0.60), 'facing': UP} for sy in (-1, 1)] + [{'name': 'mooring', 'at': g(1.95, sy * 1.85, PP_DECK + 0.30), 'facing': [0, 0, -sy]} for sy in (-1, 1)])
_P['pier_pile_a'] = dict(_PP, size=[10.0, PP_DECK + 1.15], width=5.0, open=['left'], slice_set='pier_pile',
    assembly=assembly(('pier_pile_l', -3.75), ('pier_pile_mid_a', -1.25), ('pier_pile_r', 2.5)),
    origin='centre of its 10.0 run, at ground (the water surface 0.30 under it); runs out along +X (glTF), the land end at x -5.0',
    note="The harbour pier as one piece, 10.0 long: the land end, one span and the 5.0 x 5.0 landing stage. Build longer ones from the slices.")

# the tall granite quay (request edge_quay_h18_a): l + n x mid + r, mids of any variant in any order; corners in the
# family's corner frame
_QH = {'slot': 'ground_edge', 'edge': 'quay_h18', 'rise': QH_TOP, 'surface': 'water', 'outside': 'paving', 'water_surface': WS, 'bed': BED,
       'walkable': True, 'place': ['harbour', 'quay'], 'footprint': [2.5, QH_D],
       'origin': 'bottom centre of its run on the quay\'s face line, at ground (the water surface 0.30 under it, as dock_abutment_a and pier_pile); the paving 1.50 up on -Z (glTF), the water on +Z',
       'faces': {'outside': 'coursed granite face (+Z), its foot in the water'}}
_QH_H = round(QH_TOP + 0.06 - QH_BOT, 3)
_P['edge_quay_h18_a'] = dict(_QH, size=[2.5, _QH_H], open=['left', 'right'], slice_set='edge_quay_h18', assembly=assembly(('edge_quay_h18_mid_a', 0.0)),
    note='The island\'s big quay wall, one 2.5 span: squared granite in five courses with rounded arrises under a coping of big stones 6 cm over the paving (1.50, 1.80 over the still water), '
         'the two lowest courses wet and dark with wrack along the waterline. Butts end to end; dock_abutment_a takes the place of two spans. For ends, a culvert and a bollard, use the edge_quay_h18 slices.',
    decor=[{'name': 'terrace_edge', 'at': g(0, 0.40, QH_TOP), 'facing': UP}])
_P['edge_quay_h18_mid_a'] = dict(_QH, size=[2.5, _QH_H], open=['left', 'right'], **slice_meta('mid', 'edge_quay_h18', 2.5),
    note='One 2.5 span of the tall quay (as edge_quay_h18_a). Alternate courses joint at the seam or carry a block across it, so any mids bond.',
    decor=[{'name': 'terrace_edge', 'at': g(0, 0.40, QH_TOP), 'facing': UP}])
_P['edge_quay_h18_mid_b'] = dict(_QH, size=[2.5, round(QH_TOP + 0.61 - QH_BOT, 3)], open=['left', 'right'], variant_of='edge_quay_h18_mid_a', **slice_meta('mid', 'edge_quay_h18', 2.5),
    note='Another bond, with a granite bollard on the coping and an iron mooring ring on the face: where a ship ties up.',
    decor=[{'name': 'post_top', 'at': g(QH_BOL[0], QH_BOL[1], QH_TOP + 0.61), 'facing': UP}, {'name': 'mooring', 'at': g(QH_BOL[0], QH_BOL[1], QH_TOP + 0.30), 'facing': [0, 0, 1]},
           {'name': 'mooring', 'at': g(-0.70, -0.10, 0.55), 'facing': [0, 0, 1]}])
_P['edge_quay_h18_mid_culvert_a'] = dict(_QH, size=[2.5, _QH_H], open=['left', 'right'], variant_of='edge_quay_h18_mid_a', **slice_meta('mid', 'edge_quay_h18', 2.5),
    note='A span with a round-arched culvert at the waterline: 0.84 wide, its crown 0.74 over the water, dressed voussoirs and a proud key, an iron grating set back in the dark mouth, wrack caught in it.')
for side_ in 'lr':
    _P[f'edge_quay_h18_{side_}'] = dict(_QH, size=[2.5, _QH_H], open=['right' if side_ == 'l' else 'left'], footprint=[2.5, 2.1], **slice_meta(side_, 'edge_quay_h18', 2.5),
        note=('The quay\'s landward end' if side_ == 'l' else 'The quay\'s other landward end (edge_quay_h18_l mirrored)') +
             ': the wall dies into the turf. The coping stops short and steps down, a turf bank rises in front of the face from the water to the paving\'s height at the end, '
             'burying the courses, quay blocks half sunk in it, wet rocks at its toe. The heath beyond the end is at the paving\'s height (1.50).')
_P['edge_quay_h18_corner_out_a'] = dict({'slot': 'ground_edge_corner', 'edge': 'quay_h18', 'size': [0.95, _QH_H], 'rise': QH_TOP, 'walkable': True, 'place': ['harbour', 'quay'],
    'note': 'The pier head\'s corner: a pilaster of long-and-short quoins standing 0.10 proud of both faces, a big coping stone over it, wrack at the waterline'}, **CORNER_OUT_G)
_P['edge_quay_h18_corner_in_a'] = dict({'slot': 'ground_edge_corner', 'edge': 'quay_h18', 'size': [1.0, _QH_H], 'rise': QH_TOP, 'walkable': True, 'place': ['harbour', 'quay'],
    'note': 'fills the notch behind both runs, the coping carried across the angle'}, **CORNER_IN_G)

# water steps in the tall quay (request step_quay_h18_a): a mid of the edge_quay_h18 set
_P['step_quay_h18_a'] = dict(_QH, size=[2.5, _QH_H], open=['left', 'right'], variant_of='edge_quay_h18_mid_a', **slice_meta('mid', 'edge_quay_h18', 2.5),
    risers=SQ_N, replaces='edge_quay_h18_mid_a', place=['harbour', 'quay', 'stairs'],
    note='Granite water steps set into one 2.5 span of the tall quay, in place of a mid: a trench 0.80 into the wall between a coursed cheek (-X) and a landing under the coping (+X), '
         'eight steps going down along -X from the paving (1.50) to a last tread 0.10 over the water, the low ones wet and slimed, an iron ring in the back wall. '
         'Lay it in an edge_quay_h18 run like any mid; leave the paving off the strip 0.80 deep behind the face over the flight, as over dock_abutment_a\'s notch.',
    decor=[{'name': 'stair_head', 'at': g(1.10, 0.40, QH_TOP), 'facing': [-1, 0, 0]}, {'name': 'stair_foot', 'at': g(-0.83, 0.40, SQ_FOOT), 'facing': [0, 0, 1]},
           {'name': 'mooring', 'at': g(-0.62, SQ_YB - 0.10, 0.55), 'facing': [0, 0, 1]}])

# granite outcrops (request rock_outcrop_mass_a): the rocky hillside's stacked boulder masses
_OC = {'slot': 'ground_feature', 'walkable': False, 'solid': True, 'place': ['hillside', 'heath', 'cliff_top', 'path_edge'],
       'origin': 'centre at ground; turn freely. The bottom course runs on to 0.6 below ground, so sink a mass into terrain up to 0.5 and overlap masses freely',
       'ref': "a photo of a rocky granite hillside"}
for n_, sz_, fp_, note_ in (
        ('rock_outcrop_mass_a', [8.9, 3.7], [8.9, 6.6], 'A big granite mass, about 8 x 5 of rock and 3.7 high (the footprint counts the turf round its foot): rounded boulders 1.2-2.9 across piled in four courses, each resting in the hollows of the one below, in two tones of granite. Heather (some in flower) and grass grow in the crevices and turf laps round the foot; small lichen patches on the sides, no caps. Build a steep hill flank or a low cliff from several, sunk and overlapping.'),
        ('rock_outcrop_mass_b', [5.5, 2.4], [5.5, 3.8], 'The mid cluster, about 4 x 3 of rock and 2.4 high: three courses of rounded boulders, plants in the gaps.'),
        ('rock_outcrop_ledge_a', [6.7, 1.5], [6.7, 3.0], 'A long low ledge along X, about 6 x 2 of rock and 1.5 high: a row of rounded boulders with a second course along its middle, for a terrace edge or the lip of a slope.'),
        ('rock_outcrop_boulder_a', [3.4, 1.55], [3.4, 2.6], 'A single big boulder about 2.5 across and 1.5 high, two small stones at its foot, turf round it.'),
        ('rock_outcrop_slope_a', [8.4, 3.9], [8.4, 6.5], 'The slope-facing mass, about 7 x 5 of rock and 3.9 high: boulders stepping up in three tiers away from the yaw-0 view (low on the glTF +Z side, high on -Z), heather and grass on the ledges between. Lay it with its high side uphill on a slope so it reads as the hillside breaking through, not set on it.')):
    _P[n_] = dict(_OC, size=sz_, footprint=fp_, note=note_, **({'variant_of': 'rock_outcrop_mass_a'} if n_ != 'rock_outcrop_mass_a' else {'variants': ['rock_outcrop_mass_a', 'rock_outcrop_mass_b', 'rock_outcrop_ledge_a', 'rock_outcrop_boulder_a', 'rock_outcrop_slope_a']}))

# gangways (request gangway_a): ramps from a pier deck up to a ship's rail
_GW = {'slot': 'gangway', 'walkable': True, 'place': ['pier', 'quay', 'harbour'], 'rise': 1.55,
       'origin': "the foot: centre of the ramp's lower end, at the surface it rests on (a pier deck's top); the ramp climbs along +X (glTF), its head 1.55 up with two iron hooks to drop over a ship's rail"}
_P['gangway_a'] = dict(_GW, size=[5.95, 2.55], width=1.2, length=6.0,
    note="The cargo gangway: a cleated plank ramp 6.0 long and 1.2 wide on two stringers, climbing 1.55 (15 degrees) from a pier deck (1.5 over the water) to a ship's rail at about 3.0; one plank lost. Three stanchions a side with a rope rail swagged between them and its tail hanging at the head. A whole piece: a slope can't tile by translation, so it isn't sliced.")
_P['gangway_b'] = dict(_GW, size=[6.98, 2.55], width=2.8, length=7.0, variant_of='gangway_a',
    note='The wide cargo ramp for oxen and carts: 7.0 long and 2.8 wide on three stringers, climbing 1.55 (13 degrees), cleats every 0.5, kerb boards along both sides to keep wheels and hooves on, four stanchions a side with rope rails, hooks at the head.')

# worn granite stair path (request step_path_stone_a): the lantern stairs
def _sp_end(kind, L=2.5, z=0.40, ang=15.0):
    F, head = sp_line(kind, L); x, y = F(L, 0); h = head(L)
    return [{'at': g(-1.25, 0, 0), 'facing': [-1, 0, 0]}, {'at': g(x, y, z), 'facing': [round(math.cos(h), 4), 0, round(-math.sin(h), 4)]}]
_SP = {'slot': 'ground_tile', 'walkable': True, 'surface': 'stone', 'width': SP_W, 'tread': SP_T, 'riser': SP_R, 'place': ['hillside', 'island', 'churchyard', 'stairs'],
       'origin': 'the -X end of the path\'s centre line, at the tread level there (mid-tread); the stair climbs along +X (glTF), 4.0 wide across Z, the turf banks easing to the terrain pad at the side edges (|z| 2.0)',
       'lamp': 'keeper_lamp_a'}
_SP_RUN = ('Lay it on a terrain pad sloping 0.16 (0.40 per 2.5): each tread is half cut into the slope and half proud of it, so the ground needs no levelling. '
           'Chain runs end to end (+2.5 along, +0.40 up); mix _a, _b, _c so the flags and edge rocks don\'t repeat. ')
_P.update({
    'step_path_stone_a': dict(_SP, size=[2.5, 0.43], footprint=[2.5, 4.0], rise=0.40, run=2.5, risers=2, ends=_sp_end('straight'),
        decor=sp_lamps('straight', 2.5, SP_LEV, ((1.25, 1),)) + sp_lamps('straight', 2.5, SP_LEV, ((1.25, -1),)),
        note='A broad path of worn granite steps climbing straight up a hillside, two or three abreast (4.0 wide): long shallow treads (1.25) of irregular flags in random bond, worn and sunk in the middle, '
             'low risers (0.20) of long rough granite stones whose ends bury in the turf, the edges ragged into grass, heather and small rocks with no retaining sides. ' + _SP_RUN +
             'Lanterns (keeper_lamp_a) stand at the edge on `lamp` points, alternating sides every run or two.'),
    'step_path_stone_b': dict(_SP, size=[2.5, 0.43], footprint=[2.5, 4.0], rise=0.40, run=2.5, risers=2, ends=_sp_end('straight'), variant_of='step_path_stone_a',
        decor=sp_lamps('straight', 2.5, SP_LEV, ((1.25, 1),)) + sp_lamps('straight', 2.5, SP_LEV, ((1.25, -1),)),
        note='The stair run with other flags and two boulders shouldering in at the edges. ' + _SP_RUN),
    'step_path_stone_c': dict(_SP, size=[2.5, 0.45], footprint=[2.5, 4.0], rise=0.40, run=2.5, risers=2, ends=_sp_end('straight'), variant_of='step_path_stone_a',
        decor=sp_lamps('straight', 2.5, SP_LEV, ((1.25, 1),)) + sp_lamps('straight', 2.5, SP_LEV, ((1.25, -1),)),
        note='The stair run, rockier at the edges, a big boulder on the left. ' + _SP_RUN),
    'step_path_stone_landing_a': dict(_SP, size=[4.0, 0.30], footprint=[4.0, 4.0], rise=0.0, run=4.0, risers=0, ends=_sp_end('straight', 4.0, 0.0), variant_of='step_path_stone_a',
        decor=sp_lamps('straight', 4.0, lambda s: 0.0, ((2.0, 1),)) + sp_lamps('straight', 4.0, lambda s: 0.0, ((2.0, -1),)),
        note='A flat landing 4 x 4 between flights, on a level pad: the same worn flags and ragged edges with no risers, so a run\'s mid-tread end meets it level. A lantern stands at each landing (`lamp` points either side).'),
    'step_path_stone_bend_l_a': dict(_SP, size=[2.5, 0.43], footprint=[2.6, 4.3], rise=0.40, run=2.5, risers=2, turn=15, ends=_sp_end('left'), variant_of='step_path_stone_a',
        decor=sp_lamps('left', 2.5, SP_LEV, ((1.25, -1),)),
        note='The stair run bending 15 degrees to the left (toward -Z in glTF) as it climbs, along an arc of radius 9.5; `ends` gives where the next run starts and the way it heads. Same treads and risers, the risers square to the line.'),
    'step_path_stone_bend_r_a': dict(_SP, size=[2.5, 0.43], footprint=[2.6, 4.3], rise=0.40, run=2.5, risers=2, turn=-15, ends=_sp_end('right'), variant_of='step_path_stone_a',
        decor=sp_lamps('right', 2.5, SP_LEV, ((1.25, 1),)),
        note='The stair run bending 15 degrees to the right (toward +Z in glTF) as it climbs; as step_path_stone_bend_l_a mirrored.'),
    'step_path_stone_bottom_a': dict(_SP, size=[2.5, 0.43], footprint=[2.5, 4.0], rise=0.40, run=2.5, risers=2, ends=_sp_end('straight'), variant_of='step_path_stone_a',
        decor=sp_lamps('straight', 2.5, SP_LEV, ((1.25, -1),)),
        note='The foot of the stairs: the dirt path (1.5 wide at the -X edge, at ground) spreads into a worn earth apron with sunk flags, then the flagged treads start and the two risers climb 0.40, so step_path_stone_a follows on.'),
    'step_path_stone_top_a': dict(_SP, size=[2.5, 0.36], footprint=[2.5, 4.0], rise=0.20, run=2.5, risers=1, ends=_sp_end('straight', 2.5, 0.20), variant_of='step_path_stone_a',
        decor=sp_lamps('straight', 2.5, lambda s: 0.20, ((1.6, 1),)) + [{'name': 'gateway', 'at': g(1.25, 0, 0.20), 'facing': [1, 0, 0]}],
        note='The head of the stairs at a gateway: one last riser (0.20), then the flags narrow from the stair\'s width to 1.8 at a sill row of long granite stones on the +X edge, '
             'where gate_drystone_piers_a (1.40 clear) stands on the `gateway` point, its line along Z; boulders and turf close in either side under the piers.'),
})

# Standing in open water on every side (CONVENTIONS "Pieces in water"): piers, dock spans and posts, moored boats.
# The gallery stages these with the rig's water at -0.30. Quay and bank edges aren't: they have land behind them.
for n_ in ('pier_pile_l', 'pier_pile_mid_a', 'pier_pile_r', 'pier_pile_a', 'dock_span_a', 'dock_span_b', 'dock_end_a', 'dock_junction_a',
           'dock_post_a', 'dock_dolphin_a', 'dock_dolphin_b', 'dock_stilt_deck_a', 'dock_stilt_deck_edge_a', 'dock_boat_row_a', 'dock_punt_a'):
    _P[n_]['in_water'] = True

crops_meta(_P)
slipway_meta(_P)

def layer(name, m, lo, hi):
    """kit.json `layer`: everything is `ground` but the covered bridge, which carries its own roof."""
    if name.startswith('bridge_skyway'): return 'upper'      # cut with the upper storeys it joins
    return 'whole' if name in ('bridge_covered_a', 'bridge_lane_footbridge_a') or name.startswith('edge_retain_arch_h36') else 'ground'

if __name__ == '__main__':
    run('ground', build, META, layer=layer, occluders=True)
