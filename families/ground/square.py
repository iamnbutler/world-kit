# ================================================================ a city square: patterned paving, level changes
# Run by build.py into its own globals (it uses the build's helpers: piece, tile, hexa, tufts, stones, lobes ...).
#
# The square is the biggest flat area in a town, so its paving keeps to the quiet budget: patterns are told by their
# joints, one step down from a body that covers most of the drawing, and light is spent only on wear (a few whole
# bricks or setts a step lighter where feet go) and on the dressed stone that frames the pattern (bands, kerbs).
# Every tile is a 2.5 cell with its top at y 0, 6 cm thick like the square tiles already in the kit, so any of them
# meets ground_square_* and the street pieces at a cell edge. Bands, drains and aprons are decals laid over tiles.
#
# Level changes: a dais 0.45 up (the terrace height of edge_retain_a, three 0.15 risers) with dressed edges, steps on
# any side and wrapped corners; a broad flight to a 1.20 level (the hills' raised level and edge_retain_h12_*);
# and a sunken court 0.60 down as one shaped piece that cuts the lawn over its pit.
import bmesh
SQ_META = {}                                   # filled as pieces are built, merged into META by square_meta()
SQ_DAIS = 0.45                                 # the dais top: three 0.15 risers
SQ_SUNK = -0.60                                # the sunken court's floor: four 0.15 risers down

# ---------------------------------------------------------------- drawings (80 px = one 2.5 tile, seamless)
_N = 80
def _joints(own, body=2, joint=1):
    """Body everywhere, a joint texel wherever the right or lower neighbour belongs to another stone."""
    g = [[body] * _N for _ in range(_N)]
    for y in range(_N):
        for x in range(_N):
            o = own[y][x]
            if own[y][(x + 1) % _N] != o or own[(y + 1) % _N][x] != o: g[y][x] = joint
    return g

def _wear(g, own, centres, seed, light=0.0, fill=0.6):
    """Feet polish the stones flat: within each (cx, cy, r) the joints of most stones fill to the body step (the
    paving goes smooth, not bright), fewer toward the edge of the patch so a worn tile meets a plain one unseen. `light`
    puts a share of whole stones a step lighter as well; it stays off on the square's tiles, where they read as flecks."""
    R = random.Random(seed); stones = {}
    for y in range(_N):
        for x in range(_N): stones.setdefault(own[y][x], []).append((x, y))
    out = [row[:] for row in g]
    for sid, px in stones.items():
        mx = sum(p[0] for p in px) / len(px); my = sum(p[1] for p in px) / len(px)
        best = 0.0
        for cx, cy, r in centres:
            dx = (mx - cx + _N / 2) % _N - _N / 2; dy = (my - cy + _N / 2) % _N - _N / 2
            best = max(best, 1.0 - math.hypot(dx, dy) / r)
        if best <= 0: continue
        smooth = R.random() < fill * min(1.0, best * 1.6)
        lit = R.random() < light * 6 * best
        for x, y in px:
            if smooth and out[y][x] == 1:
                # keep the joint on the stone's lower edge only now and then, so its outline doesn't vanish whole
                if R.random() < 0.75: out[y][x] = 2
            if lit and out[y][x] == 2: out[y][x] = 3
    return out

def sq_basket():
    """Basketweave brick (dirt ramp, old brick weathered brown, as the herringbone): cells of 10 px (0.31), each two bricks 10 x 5 laid along X
    or along Y in turn, so the cells alternate like a woven mat. 8 cells to the tile."""
    own = [[None] * _N for _ in range(_N)]
    for cy in range(8):
        for cx in range(8):
            for k in range(2):
                for d in range(5):
                    for e in range(10):
                        x, y = (cx * 10 + e, cy * 10 + k * 5 + d) if (cx + cy) % 2 == 0 else (cx * 10 + k * 5 + d, cy * 10 + e)
                        own[y][x] = (cx, cy, k)
    return own

def sq_fan():
    """Fan setts (segmental arcs): scales 2.5 across (one per tile width) on a staggered lattice, rows 1.25 apart, each
    later row laid over the last, so every scale shows as an arc; inside each, rings of setts 10 px deep cut every
    12 px along the ring. Bodies on one step, joints one down."""
    own = [[None] * _N for _ in range(_N)]
    R2 = 60.0
    for y in range(_N):
        for x in range(_N):
            pick = None
            for j in range(6, -3, -1):
                cy = 40 * j; dy = y + 0.5 - cy
                if abs(dy) > R2: continue
                cx = 40 * (j % 2)
                dx = (x + 0.5 - cx + 40) % 80 - 40
                if dx * dx + dy * dy < R2 * R2:
                    pick = (j, dx, dy); break
            j, dx, dy = pick
            r = math.hypot(dx, dy); ring = int(r // 10)
            segs = max(3, round(math.pi * (ring * 10 + 5) / 12))
            a = (math.atan2(dy, dx) / math.pi + 1.0 + (0.5 / segs if ring % 2 else 0)) % 2.0
            own[y][x] = (j % 2, ring, int(a * segs))
    return own

def sq_hall_flags():
    """Big flags in courses for a hall floor: courses 18-26 px (0.56-0.81), stones 20-34 px long, each course offset so
    no joint runs on. Built on the base drawing's course helper."""
    heights = [20, 18, 22, 20]
    widths = [28, 22, 34, 26, 30, 20, 32, 24]
    offsets = [(0, 0), (3, 11), (5, 25), (1, 6)]
    c, own = DRAW['courses'](heights, widths, offsets, [2])
    return own

def sq_flags_big():
    """Square flagstones for aprons and the compass's ground: as the hall floor, a little smaller."""
    heights = [18, 22, 16, 24]
    widths = [22, 18, 26, 20, 24, 16]
    offsets = [(0, 0), (2, 9), (4, 17), (1, 5)]
    c, own = DRAW['courses'](heights, widths, offsets, [2])
    return own

def sq_soldier():
    """A soldier course: bricks 5 px wide on end across a band (V along the band's width), mortar a step down."""
    g = [[2] * _N for _ in range(_N)]
    for y in range(_N):
        for x in range(_N):
            if x % 5 == 4: g[y][x] = 1
    return g

_W = DRAW['write']
_HB = DRAW['herringbone']()
_hb_own = None
def _herring_own(a=5):
    own = [[None] * _N for _ in range(_N)]
    for n in range(-2 * _N // a, 2 * _N // a):
        for q in range(-2 * _N // a, 2 * _N // a):
            ox, oy = n * a + q * 2 * a, n * a - q * 2 * a
            for k, (x0, y0, w, h) in enumerate(((ox, oy, 2 * a, a), (ox, oy + a, a, 2 * a))):
                for yy in range(max(0, y0), min(_N, y0 + h)):
                    for xx in range(max(0, x0), min(_N, x0 + w)): own[yy][xx] = (n % (_N // a), k, q % (_N // (2 * a)))
    return own
_hb_own = _herring_own()
_bk = sq_basket(); _BK = _joints(_bk)
_fan = sq_fan(); _FAN = _joints(_fan)
_hall = sq_hall_flags(); _HALL = _joints(_hall)
_flg = sq_flags_big(); _FLG = _joints(_flg)
_set_own = [[(y // 8 if (y % 40) < 32 else 100 + y // 40, ((x + (4 if (y // 8) % 2 else 0)) // 8) if (y % 40) < 32 else (x + (y // 40) * 10) // 20) for x in range(_N)] for y in range(_N)]
_SETTS = DRAW['square_setts']()
WORN = [(40, 40, 34)]                                          # the patch: the tile's middle, fading out by its edge
_W('square_basket', 'dirt', _BK)
_W('square_basket_worn', 'dirt', _wear(_BK, _bk, WORN, 11))
_W('square_herringbone_worn', 'dirt', _wear(_HB, _hb_own, WORN, 12))
_W('square_setts_worn', 'stone', _wear(_SETTS, _set_own, WORN, 13))
_W('square_fan', 'stone', _FAN)
_W('square_fan_worn', 'stone', _wear(_FAN, _fan, WORN, 14))
_W('square_hall_flags', 'stone', _HALL)
_W('square_hall_flags_b', 'stone', _wear(_HALL, _hall, [(26, 52, 30)], 15))
_W('square_flags_big', 'stone', _FLG)
_W('square_flags_big_worn', 'stone', _wear(_FLG, _flg, [(40, 24, 34)], 17))
_W('square_soldier', 'dirt', sq_soldier())
for k_, f_ in (('dirt.231', 'square_basket'), ('dirt.232', 'square_basket_worn'), ('dirt.233', 'square_herringbone_worn'), ('stone.230', 'square_setts_worn'),
               ('stone.231', 'square_fan'), ('stone.232', 'square_fan_worn'), ('stone.233', 'square_hall_flags'), ('stone.234', 'square_hall_flags_b'),
               ('stone.235', 'square_flags_big'), ('stone.236', 'square_flags_big_worn'), ('dirt.234', 'square_soldier')):
    MATS[k_] = 'ground/' + f_; kitlib.TILE_FOR[k_] = 2.5
MATS['sage.201'] = 'vegetation/moss'

# ---------------------------------------------------------------- pieces
def sq_piece(name, parts, **meta):
    SQ_META[name] = meta
    ob = piece(name, [q for q in parts if q[0] != 'hull'])
    hs = [q for q in parts if q[0] == 'hull']
    if hs: add_hulls(ob, hs)
    if 'size' not in meta:
        vs = [v.co for v in ob.data.vertices]
        meta['size'] = [round(max(v.x for v in vs) - min(v.x for v in vs), 2), round(max(v.z for v in vs), 3)]
    return ob

def sq_dressed(x0, x1, y0, y1, lens, top, mat='stone.211', along='x', z0=-0.03, gap=0.02):
    """A row of dressed stones of the given lengths between x0..x1 (or y0..y1 when along y), with hairline gaps."""
    out = []; a = x0 if along == 'x' else y0
    for l in lens:
        if along == 'x': out.append((mat, (a + gap / 2, y0, z0), (min(a + l, x1) - gap / 2, y1, top), 'x'))
        else: out.append((mat, (x0, a + gap / 2, z0), (x1, min(a + l, y1) - gap / 2, top), 'y'))
        a += l
    return out

def sq_moss(lst, z=0.010):
    """Moss in a corner or at a wall's foot: soft patches of the moss drawing, a darker core of flat pine in the
    biggest, a crown of grass where it's thickest. lst: (x, y, w, d)."""
    out = []
    for k, (x, y, w, d) in enumerate(lst):
        out.append(('pxy', 'sage.201', hexa(x, y, w, d), -0.02, z + 0.001 * (k % 3)))
        if w * d > 0.12: out.append(('pxy', 'pine', hexa(x + 0.03, y - 0.02, w * 0.5, d * 0.5), -0.02, z + 0.004))
    return out

def square_pieces():
    P = []
    # ------------------------------------------------------------ tiles: patterned body paving and its worn variants
    P.append(sq_piece('ground_square_basket_a', tile('dirt.231'), kind='tile', surface='brick', note='basketweave brick: pairs of bricks laid along X and along Y in turn, cells 0.31 across; two steps of the dirt ramp (old brick weathered brown; colourways red and grey), like ground_square_paving_b (herringbone). A quarter turn shifts the weave by a cell, so turn freely'))
    P.append(sq_piece('ground_square_basket_worn_a', tile('dirt.232'), kind='tile', surface='brick', variant_of='ground_square_basket_a', note='the weave worn smooth in the middle of the tile: joints filled, a few bricks a step lighter. Where feet go: the square\'s middle, a door, a stall front'))
    P.append(sq_piece('ground_square_herring_worn_a', tile('dirt.233'), kind='tile', surface='brick', variant_of='ground_square_paving_b', note='ground_square_paving_b (herringbone) worn smooth in the middle of the tile'))
    P.append(sq_piece('ground_square_setts_worn_a', tile('stone.230'), kind='tile', surface='cobble', variant_of='ground_square_setts_a', note='ground_square_setts_a worn smooth in the middle of the tile; turn it as setts_a (bands parallel to the nearest side)'))
    P.append(sq_piece('ground_square_fan_a', tile('stone.231'), kind='tile', surface='cobble', note='fan setts: setts laid in segmental arcs, one fan 2.5 across per tile width, rows of fans 1.25 apart and staggered. The arcs open toward -Z (glTF); turn the whole square\'s fan tiles alike, arcs facing the square\'s main approach'))
    P.append(sq_piece('ground_square_fan_worn_a', tile('stone.232'), kind='tile', surface='cobble', variant_of='ground_square_fan_a', note='the fan setts worn smooth in the middle of the tile'))
    P.append(sq_piece('ground_square_floor_hall_a', tile('stone.233'), kind='tile', surface='flag', note='big flags in courses (0.6-0.8 deep, 0.6-1.1 long) for the floor of a market hall or an arcade; courses run along X'))
    P.append(sq_piece('ground_square_floor_hall_b', tile('stone.234'), kind='tile', surface='flag', variant_of='ground_square_floor_hall_a', note='the hall floor worn smooth toward one corner (joints filled), for the hall\'s busy side'))
    # A stall pitch: banded setts with a shallow dished channel along the customers' side (Blender +Y, glTF -Z)
    pitch = tile('stone.205') + sq_dressed(-H, H, 0.78, 0.92, [0.65, 0.55, 0.70, 0.60], 0.006, 'stone.001') + sq_dressed(-H, H, 1.10, 1.24, [0.55, 0.70, 0.62, 0.63], 0.006, 'stone.001') \
        + [('stone.209', (-H, 0.92, -0.03), (H, 1.10, 0.002), 'x')]
    P.append(sq_piece('ground_square_pitch_a', pitch, kind='tile', surface='cobble', note='banded setts with a shallow drain channel 0.46 wide along the -Z edge (glTF): lay it under a row of stalls with the channel on the customers\' side'))
    # ------------------------------------------------------------ the centre: a compass rose on flags (5.0, a grid point)
    hs = 2.5
    cp = [('stone.235', (-hs, -hs, -TH), (hs, hs, 0.0), None)] + ring(2.12, 2.34, -0.03, 0.012, n=24) + [('pxy', 'stone.206', disc(2.11, 24), -0.03, 0.006)]
    def ray(a, r0, r1, w, lit, dark):
        c, s_ = math.cos(a), math.sin(a); px, py = -s_, c
        tip = (r1 * c, r1 * s_); base = (r0 * c, r0 * s_)
        sideL = (base[0] + px * w, base[1] + py * w); sideR = (base[0] - px * w, base[1] - py * w)
        return [('pxy', lit, [(0.0, 0.0), sideL, tip], -0.02, 0.016), ('pxy', dark, [(0.0, 0.0), tip, sideR], -0.02, 0.015)]
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4
        long_ = k % 2 == 0
        cp += ray(a, 0.0, 2.05 if long_ else 1.30, 0.34 if long_ else 0.24, 'stone.211' if long_ else 'stone.001', 'stone.001' if long_ else 'stone.204')
    cp += [('pxy', 'stone.001', disc(0.30, 12), -0.02, 0.020), ('pxy', 'steel', disc(0.12, 8), -0.02, 0.024)]
    for x0, x1, y0, y1 in ((-hs, hs, -hs, -hs + 0.14), (-hs, hs, hs - 0.14, hs), (-hs, -hs + 0.14, -hs + 0.14, hs - 0.14), (hs - 0.14, hs, -hs + 0.14, hs - 0.14)):
        cp.append(('stone.001', (x0, y0, -0.03), (x1, y1, 0.006), None))
    P.append(sq_piece('ground_square_compass_a', cp, kind='centre', surface='flag', footprint_cells=[2, 2], size=[5.0, 0.024],
                      note='a compass rose for a square\'s middle: an eight-point star of pale and dressed stone (the long points north-south-east-west, -Z north in glTF) on a disc of radial setts in a dressed ring, square flags to a dressed border. A grid point; stand nothing on it, or a market cross or a flagpole at its centre'))
    # ------------------------------------------------------------ banded border: a dressed kerb, a soldier course, flags
    def band(lens_k, lens_f, extra=()):
        p = sq_dressed(-H, H, -0.24, -0.02, lens_k, 0.010, 'stone.211')
        p.append(('dirt.234', (-H, -0.5625, -0.03), (H, -0.25, 0.008), None))
        p += sq_dressed(-H, H, -0.82, -0.5725, lens_f, 0.009, 'stone.204')
        return p + list(extra)
    P.append(sq_piece('ground_square_band_a', band([0.80, 0.55, 0.65, 0.50], [0.60, 0.75, 0.55, 0.60]), kind='edge', size=[2.5, 0.010]))
    P.append(sq_piece('ground_square_band_b', band([0.45, 0.70, 0.60, 0.75], [0.70, 0.50, 0.80, 0.50], sq_moss([(-0.95, -0.12, 0.40, 0.16), (-0.55, -0.70, 0.30, 0.18)])), kind='edge', size=[2.5, 0.012], variant_of='ground_square_band_a'))
    P.append(sq_piece('ground_square_band_corner_a', [('stone.001', (-0.82, -0.82, -0.03), (-0.02, -0.02, 0.011), None), ('stone.211', (-0.64, -0.64, -0.03), (-0.20, -0.20, 0.014), None)], kind='corner', size=[0.8, 0.014]))
    # ------------------------------------------------------------ a drain line: a dished channel between dressed stones
    def drain(x0, x1, lens_a, lens_b, extra=()):
        p = sq_dressed(x0, x1, -0.22, -0.08, lens_a, 0.008, 'stone.001') + sq_dressed(x0, x1, 0.08, 0.22, lens_b, 0.008, 'stone.001')
        p.append(('stone.209', (x0, -0.08, -0.03), (x1, 0.08, 0.002), 'x'))
        return p + list(extra)
    grate = lambda x, w: [('stone.001', (x - w / 2 - 0.08, -0.30, -0.03), (x + w / 2 + 0.08, 0.30, 0.009), None), ('steel', (x - w / 2, -0.20, -0.02), (x + w / 2, 0.20, 0.011), None)] \
        + [('ink', (x - w / 2 + 0.04 + 0.09 * k, -0.17, -0.01), (x - w / 2 + 0.08 + 0.09 * k, 0.17, 0.012), None) for k in range(int((w - 0.04) / 0.09))]
    P.append(sq_piece('ground_square_drain_mid_a', drain(-H, H, [0.70, 0.55, 0.65, 0.60], [0.55, 0.75, 0.60, 0.60]), kind='drain', **slice_meta('mid', 'ground_square_drain', 2.5)))
    P.append(sq_piece('ground_square_drain_mid_b', drain(-H, H, [0.60, 0.40, 0.80, 0.70], [0.75, 0.50, 0.55, 0.70], grate(0.35, 0.40)), kind='drain', variant_of='ground_square_drain_mid_a', **slice_meta('mid', 'ground_square_drain', 2.5)))
    head = [('pxy', 'stone.001', hexa(-0.92, 0.0, 0.30, 0.44) , -0.03, 0.010)]
    P.append(sq_piece('ground_square_drain_l', drain(-0.86, H, [0.60, 0.80, 0.70], [0.75, 0.70, 0.65]) + head, kind='drain', **slice_meta('l', 'ground_square_drain', 2.5)))
    P.append(sq_piece('ground_square_drain_r', drain(-H, 0.55, [0.70, 0.60, 0.50], [0.55, 0.65, 0.60]) + grate(0.85, 0.50), kind='drain', **slice_meta('r', 'ground_square_drain', 2.5)))
    # ------------------------------------------------------------ flag aprons in front of an important building (slices)
    # Origin: the bay's origin on the wall's outer face (as the door aprons); the apron runs out along +Y (glTF -Z) from
    # 0.28 (under the house's step) to 2.20, big flags in courses, a dressed kerb along its outer edge.
    def apron_(x0, x1, mat, kerb_lens, ends=(), extra=()):
        p = [(mat, (x0, 0.28, -0.03), (x1, 1.96, 0.018), None)]
        p += sq_dressed(x0, x1, 1.98, 2.20, kerb_lens, 0.022, 'stone.001')
        for x, side in ends:                                             # an end: the kerb turns back to the wall
            p += sq_dressed(x - 0.22 if side > 0 else x, x if side > 0 else x + 0.22, 0.28, 1.96, [0.70, 0.55, 0.43], 0.022, 'stone.001', along='y')
        return p + list(extra)
    P.append(sq_piece('apron_square_mid_a', apron_(-H, H, 'stone.235', [0.65, 0.70, 0.55, 0.60]), kind='apron', **slice_meta('mid', 'apron_square', 2.5)))
    P.append(sq_piece('apron_square_mid_b', apron_(-H, H, 'stone.236', [0.55, 0.60, 0.70, 0.65]), kind='apron', variant_of='apron_square_mid_a', **slice_meta('mid', 'apron_square', 2.5)))
    mossL = sq_moss([(-1.00, 0.42, 0.42, 0.22), (-1.06, 0.80, 0.22, 0.30), (-0.70, 0.36, 0.20, 0.12)]) + tufts([(-1.10, 0.36, 0.20, 0.12, 0.06)])
    P.append(sq_piece('apron_square_l', apron_(-H, H, 'stone.235', [0.62, 0.68, 0.60, 0.60], ends=[(-H, -1)], extra=mossL), kind='apron', **slice_meta('l', 'apron_square', 2.5)))
    P.append(sq_piece('apron_square_r', apron_(-H, H, 'stone.235', [0.60, 0.55, 0.70, 0.65], ends=[(H, 1)], extra=mirror_x(mossL)), kind='apron', **slice_meta('r', 'apron_square', 2.5)))
    # ------------------------------------------------------------ moss for a square's corners and wall feet
    P.append(sq_piece('ground_square_moss_corner_a', sq_moss([(-0.30, -0.22, 0.52, 0.34), (-0.20, -0.62, 0.30, 0.50), (-0.75, -0.16, 0.50, 0.24), (-0.55, -0.45, 0.26, 0.20), (-1.10, -0.12, 0.30, 0.16), (-0.14, -1.05, 0.18, 0.30)])
                      + tufts([(-0.12, -0.12, 0.22, 0.16, 0.07), (-0.40, -0.10, 0.16, 0.10, 0.05)]), kind='decal', size=[1.3, 0.07],
                      origin='corner of a square or a court where two walls meet, at ground; the moss spreads into the quadrant on -X and +Z (glTF)'))
    P.append(sq_piece('ground_square_moss_a', sq_moss([(-0.95, -0.14, 0.50, 0.20), (-0.40, -0.10, 0.30, 0.14), (0.25, -0.16, 0.56, 0.24), (0.85, -0.10, 0.28, 0.12), (0.30, -0.40, 0.24, 0.16)])
                      + tufts([(0.20, -0.08, 0.18, 0.12, 0.05)]), kind='decal', size=[2.3, 0.05], open=['left', 'right'],
                      origin='middle of a wall\'s foot, at ground; the moss lies along X on +Z (glTF), away from the wall'))
    P += sq_levels()
    return P

# ---------------------------------------------------------------- the dais: a platform 0.45 up with dressed edges
# Edge frame (as edge_retain_a): the dais on -Y (glTF +Z), the square on +Y. Its top is any tile laid at 0.45.
def sq_dais_face(lens, chip=None, extra=()):
    p = [('stone.001', (-H, -0.30, -0.10), (H, 0.0, SQ_DAIS - 0.07), 'x'),
         ('stone.001', (-H, -0.02, -0.04), (H, 0.06, 0.10), 'x')]          # a plinth course proud at the foot
    x = -H
    for k, l in enumerate(lens):                                          # coping: dressed slabs, a moulded lip
        x1 = min(x + l, H)
        top = SQ_DAIS + 0.02 - (0.015 if chip == k else 0.0)
        p.append(('stone.211', (x + 0.01, -0.28, SQ_DAIS - 0.07), (x1 - 0.01, 0.05, top), 'x'))
        x = x1
    return p + list(extra)

def sq_steps(x0, x1, worn=False):
    """Three risers out along +Y from the dais's edge: treads 0.30, each tread of stones of their own lengths."""
    R = random.Random(int(x0 * 100) + (7 if worn else 3)); p = []
    for k in range(3):                                                    # k 0: the bottom step, out to 0.90
        top = 0.15 * (k + 1); yout = 0.90 - 0.30 * k
        x = x0
        while x < x1 - 0.05:
            l = min(R.choice((0.55, 0.62, 0.70, 0.80)), x1 - x)
            if x1 - (x + l) < 0.25: l = x1 - x
            dip = 0.012 if worn and abs((x + l / 2) - (x0 + x1) / 2) < 0.6 and k < 2 else 0.0
            p.append(('stone.001', (x + 0.008, -0.10, -0.10), (x + l - 0.008, yout - 0.02, top - dip - 0.04), 'x'))
            p.append(('stone.211', (x + 0.008, -0.10, top - dip - 0.04), (x + l - 0.008, yout, top - dip), 'x'))   # the tread, a pale dressed slab with a lit nosing
            x += l
    return p

def sq_levels():
    P = []
    P.append(sq_piece('edge_dais_a', sq_dais_face([0.70, 0.55, 0.65, 0.60]), kind='dais_edge', size=[2.5, SQ_DAIS + 0.02], open=['left', 'right']))
    P.append(sq_piece('edge_dais_b', sq_dais_face([0.55, 0.80, 0.50, 0.65], chip=1, extra=sq_moss([(-0.70, 0.14, 0.50, 0.14), (0.55, 0.12, 0.26, 0.10)], z=0.012)
                                                  + [('pxy', 'sage.201', hexa(-0.65, 0.015, 0.40, 0.03), 0.10, 0.22)]), kind='dais_edge', size=[2.5, SQ_DAIS + 0.02], open=['left', 'right'], variant_of='edge_dais_a'))
    # its corner: a dressed pier on the corner point that takes in both faces' ends (either turn)
    P.append(sq_piece('edge_dais_corner_a', [('stone.001', (-0.32, -0.32, -0.10), (0.06, 0.06, SQ_DAIS - 0.06), None), ('stone.001', (-0.04, -0.04, -0.04), (0.08, 0.08, 0.10), None),
                                             ('stone.211', (-0.30, -0.30, SQ_DAIS - 0.07), (0.07, 0.07, SQ_DAIS + 0.03), None)], kind='dais_corner', size=[0.4, SQ_DAIS + 0.03]))
    P.append(sq_piece('step_dais_a', sq_steps(-H, H), kind='dais_steps', size=[2.5, SQ_DAIS], open=['left', 'right']))
    P.append(sq_piece('step_dais_b', sq_steps(-H, H, worn=True), kind='dais_steps', size=[2.5, SQ_DAIS], open=['left', 'right'], variant_of='step_dais_a'))
    # steps round an outer corner: each tread a square quarter out from the corner point
    sc = []
    for k in range(3):
        top = 0.15 * (k + 1); o = 0.90 - 0.30 * k
        sc.append(('stone.001', (-0.10, -0.10, -0.10), (o, o, top), None))
    P.append(sq_piece('step_dais_corner_a', sc, kind='dais_steps_corner', size=[1.0, SQ_DAIS]))
    # a cheek where a flight of steps stops beside a plain face: a dressed block with a sloped top, out on the run's
    # end. _l closes the run's -X end, _r its +X end.
    ck = [('stone.001', (-0.34, -0.30, -0.10), (0.0, 0.05, SQ_DAIS + 0.02), None),
          ('ext', 'stone.001', [(0.05, -0.10), (0.96, -0.10), (0.96, 0.20), (0.05, SQ_DAIS + 0.02)], -0.34, 0.0, 4)]
    P.append(sq_piece('step_dais_cheek_l', ck, kind='dais_cheek', size=[0.34, SQ_DAIS + 0.02]))
    P.append(sq_piece('step_dais_cheek_r', mirror_x(ck), kind='dais_cheek', size=[0.34, SQ_DAIS + 0.02]))
    # a low wall on the dais's edge: seat height, its coping a step lighter, at the edge's origin
    def parapet(lens):
        p = [('stone.001', (-H, -0.26, SQ_DAIS - 0.02), (H, -0.02, SQ_DAIS + 0.40), 'x')]
        x = -H
        for l in lens:
            p.append(('stone.211', (x + 0.01, -0.30, SQ_DAIS + 0.40), (min(x + l, H) - 0.01, 0.02, SQ_DAIS + 0.50), 'x')); x += l
        return p
    P.append(sq_piece('edge_dais_parapet_a', parapet([0.85, 0.80, 0.85]), kind='dais_parapet', size=[2.5, SQ_DAIS + 0.50], open=['left', 'right']))
    # ------------------------------------------------------------ a broad flight up to a 1.20 level, sliced
    # Eight 0.15 risers on 0.30 treads, out along +Y from the level's edge line (the level on -Y), a full cell wide so
    # flights side by side make one wide stair; the ends carry a cheek wall with a dressed coping.
    def flight(x0, x1, seed):
        R = random.Random(seed); p = []
        for k in range(8):
            top = 0.15 * (k + 1); yout = 2.40 - 0.30 * k
            x = x0
            while x < x1 - 0.05:
                l = min(R.choice((0.60, 0.70, 0.80, 0.90)), x1 - x)
                if x1 - (x + l) < 0.30: l = x1 - x
                y0 = yout - 0.32 if k < 7 else -0.10
                p.append(('stone.001', (x + 0.008, y0, top - 0.17 if k else -0.10), (x + l - 0.008, yout - 0.02, top - 0.04), 'x'))
                p.append(('stone.211', (x + 0.008, y0, top - 0.04), (x + l - 0.008, yout, top), 'x'))
                x += l
        return p
    def cheek(side):
        x0, x1 = (-H, -H + 0.36) if side < 0 else (H - 0.36, H)
        return [('ext', 'stone', [(-0.10, -0.10), (2.50, -0.10), (2.50, 0.30), (0.0, 1.20 + 0.18), (-0.10, 1.20 + 0.18)], x0, x1, 4),
                ('stone.211', (x0 - 0.02, -0.12, 1.20 + 0.10), (x1 + 0.02, 0.0, 1.20 + 0.24), 'x'),
                ('ext', 'stone.211', [(0.0, 1.20 + 0.10), (2.54, 0.22), (2.54, 0.36), (0.0, 1.20 + 0.24)], x0 - 0.02, x1 + 0.02, 4)]
    P.append(sq_piece('step_terrace_h12_mid_a', flight(-H, H, 41), kind='terrace_steps', rise=1.20, size=[2.5, 1.20], **slice_meta('mid', 'step_terrace_h12', 2.5)))
    P.append(sq_piece('step_terrace_h12_l', flight(-H + 0.36, H, 43) + cheek(-1), kind='terrace_steps', rise=1.20, size=[2.5, 1.44], **slice_meta('l', 'step_terrace_h12', 2.5)))
    P.append(sq_piece('step_terrace_h12_r', flight(-H, H - 0.36, 47) + cheek(1), kind='terrace_steps', rise=1.20, size=[2.5, 1.44], **slice_meta('r', 'step_terrace_h12', 2.5)))
    P.append(sq_sunk('ground_square_sunk_a', sides=(1, 3)))
    P.append(sq_sunk('ground_square_sunk_b', sides=(0, 1, 2, 3)))
    return P

# ---------------------------------------------------------------- a sunken court, 3 x 3 cells, 0.60 down
# One shaped piece on a cell centre: a rim of flags at ground round a pit 5.9 square, dressed retaining walls down to
# a floor of herringbone brick, a flight of four steps down on the chosen sides (0: -Y, 1: +X, 2: +Y, 3: -X), a low
# wall with coping on the rim between the flights, a drain grate in the floor, moss in the floor's corners. The pit
# cuts the lawn (lawn_cut), as a cliff's crest does.
def sq_sunk(name, sides):
    E, I = 3.75, 2.95                                  # the footprint's half width; the pit's
    p = []
    # the rim: flags at ground in four strips round the pit
    for x0, y0, x1, y1 in ((-E, -E, E, -I), (-E, I, E, E), (-E, -I, -I, I), (I, -I, E, I)):
        p.append(('stone.235', (x0, y0, -TH), (x1, y1, 0.0), None))
    p.append(('dirt.230', (-I, -I, SQ_SUNK - TH), (I, I, SQ_SUNK), None))          # the floor
    rot = lambda pts, s: [((x, y), (-y, x), (-x, -y), (y, -x))[s] for x, y in pts]
    def box_s(mat, lo, hi, s, grain=None):            # a box given for side 0 (-Y), turned to side s
        xs = [lo[0], hi[0]]; ys = [lo[1], hi[1]]
        c = rot([(xs[0], ys[0]), (xs[1], ys[1])], s)
        return (mat, (min(c[0][0], c[1][0]), min(c[0][1], c[1][1]), lo[2]), (max(c[0][0], c[1][0]), max(c[0][1], c[1][1]), hi[2]), grain)
    for s in range(4):
        st = s in sides
        if st:                                          # a flight of four risers down, 2.2 wide, cheeks either side
            for k in range(4):
                top = -0.15 * (k + 1); y0 = -I + 0.30 * k
                p.append(box_s('stone.001', (-1.10, y0, SQ_SUNK - 0.06), (1.10, y0 + 0.30 + (0.05 if k < 3 else 0.0), top), s))
            for a, b in ((-I, -1.10), (1.10, I)):     # the retaining face either side of the flight
                p.append(box_s('stone.001', (a, -I, SQ_SUNK - 0.06), (b, -I + 0.10, -0.06), s, 'x'))
                p.append(box_s('stone.211', (a, -I - 0.02, -0.07), (b, -I + 0.12, 0.012), s, 'x'))
            for a in (-1.30, 1.10):                     # cheeks
                p.append(box_s('stone.001', (a, -I, SQ_SUNK - 0.06), (a + 0.20, -I + 1.20, 0.02), s))
            # bollards at the head of the flight
            for bx in (-1.25, 1.25):
                c = rot([(bx, -I - 0.30)], s)[0]
                p += [('hull', 'stone.001', [(c[0] + 0.13 * math.cos(a), c[1] + 0.13 * math.sin(a), 0.0) for a in [k * math.pi / 4 for k in range(8)]]
                       + [(c[0] + 0.10 * math.cos(a), c[1] + 0.10 * math.sin(a), 0.62) for a in [k * math.pi / 4 for k in range(8)]] + [(c[0], c[1], 0.72)], 0)]
        else:
            p.append(box_s('stone.001', (-I, -I, SQ_SUNK - 0.06), (I, -I + 0.10, -0.06), s, 'x'))
            # a low wall on the rim, a seat to look down from
            p.append(box_s('stone.001', (-I - 0.10, -I - 0.40, -0.04), (I + 0.10, -I - 0.04, 0.38), s, 'x'))
            p.append(box_s('stone.211', (-I - 0.14, -I - 0.44, 0.38), (-0.02, -I, 0.46), s, 'x'))
            p.append(box_s('stone.211', (0.02, -I - 0.44, 0.38), (I + 0.14, -I, 0.46), s, 'x'))
    for cx, cy in ((-I, -I), (I, -I), (I, I), (-I, I)):  # dressed piers at the pit's corners, moss at their feet below
        p.append(('stone.001', (cx - 0.16, cy - 0.16, SQ_SUNK - 0.06), (cx + 0.16, cy + 0.16, 0.05), None))
        sx, sy = (1 if cx < 0 else -1), (1 if cy < 0 else -1)
        p += [(q[0], q[1], [(x, y) for x, y in q[2]], q[3] + SQ_SUNK, q[4] + SQ_SUNK) if q[0] == 'pxy' else q
              for q in sq_moss([(cx + sx * 0.45, cy + sy * 0.30, 0.50, 0.26), (cx + sx * 0.25, cy + sy * 0.60, 0.24, 0.40)])]
    p += [('stone.001', (-0.36, -0.36, SQ_SUNK - 0.03), (0.36, 0.36, SQ_SUNK + 0.008), None), ('steel', (-0.26, -0.26, SQ_SUNK - 0.02), (0.26, 0.26, SQ_SUNK + 0.010), None)]
    p += [('ink', (-0.22 + 0.11 * k, -0.24, SQ_SUNK - 0.01), (-0.18 + 0.11 * k, 0.24, SQ_SUNK + 0.011), None) for k in range(5)]
    cut = [[-I, -I], [I, -I], [I, I], [-I, I]]
    which = {0: '-Y', 1: '+X', 2: '+Y', 3: '-X'}
    gl = {0: '+Z', 1: '+X', 2: '-Z', 3: '-X'}
    return sq_piece(name, p, kind='sunk', size=[7.5, 0.72], footprint_cells=[3, 3], floor=SQ_SUNK,
                    lawn_cut=[{'poly': [[x, -y] for x, y in cut], 'y': 0.0}],
                    flights=[gl[s] for s in sides])

def square_meta():
    """The square pieces' kit.json entries, from what each build recorded plus the notes here."""
    T = lambda **kw: dict({'slot': 'ground_tile', 'size': [2.5, 2.5], 'thickness': TH, 'top': 0.0, 'walkable': True, 'open': TILE_OPEN,
                           'origin': 'centre of the top face'}, **kw)
    EDGE_O = 'middle of the edge line, at ground; the band lies on +Z (glTF), inside the square'
    for n, m in SQ_META.items():
        k = m.pop('kind'); size = m.pop('size', None)
        if k == 'tile': e = T(**m)
        elif k == 'centre': e = dict({'slot': 'ground_tile', 'top': 0.0, 'walkable': True, 'origin': 'centre of the piece (a grid point), top at y = 0',
                                      'decor': [{'name': 'square_centre', 'at': [0, 0.024, 0], 'facing': [0, 1, 0]}]}, **m)
        elif k == 'edge': e = dict({'slot': 'ground_edge', 'edge': 'band', 'walkable': True, 'surface': 'brick', 'open': ['left', 'right'], 'width': 0.80, 'origin': EDGE_O,
                                    'note': 'a banded border just inside a square\'s edge: a pale dressed kerb, a soldier course of brick, a row of flags, 0.80 wide, laid over the paving tiles. Run it round the square with ground_square_band_corner_a at each turn; b has moss along the kerb'}, **m)
        elif k == 'corner': e = dict({'slot': 'ground_edge_corner', 'edge': 'band', 'walkable': True, **CORNER_BOTH, 'note': 'a dressed corner stone with a pale inset, 0.80 square, closing the band at a turn (either turn)'}, **m)
        elif k == 'drain': e = dict({'slot': 'ground_decal', 'walkable': True, 'origin': 'centre of its run, at ground; the channel runs along X',
                                     'note': 'a drain line across a square: a dished channel between dressed stones, 0.44 wide. l starts it at a rounded head stone, r ends it at a grated catch pit, mid_b has a grate on the way. Run it down the square\'s fall, away from the middle, and lay it on the cell centre line'}, **m)
        elif k == 'apron': e = dict({'slot': 'ground_apron', 'walkable': True, 'surface': 'flag', 'fits': 'a bay of a house\'s front (its origin)',
                                     'origin': 'the bay\'s origin on the wall\'s outer face, at ground; the apron runs out along -Z (glTF) from 0.28 to 2.20',
                                     'note': 'flagstones 2 cm proud in front of an important building (a hall, a church, an inn) with a dressed kerb on its outer edge. One slice per bay of the front: l, mids, r; l and r turn the kerb back to the wall and carry moss in the corner at the wall\'s foot. mid_b is worn smooth before a door'}, **m)
        elif k == 'decal': e = dict({'slot': 'ground_decal', 'walkable': True, 'note': 'moss on paving where nobody walks: in a square\'s corners, at the foot of a blank wall, behind a fountain'}, **m)
        elif k == 'dais_edge': e = dict({'slot': 'ground_edge', 'edge': 'dais', 'rise': SQ_DAIS, 'walkable': False, 'origin': 'middle of the edge line, at the lower ground; the dais on +Z (glTF), the square on -Z',
                                         'note': f'the dressed face of a dais {SQ_DAIS} up: ashlar on a proud plinth course, a pale moulded coping 2 cm over the dais\'s tiles (laid at y {SQ_DAIS}). b has a chipped coping stone and moss at its foot. A dais stands in the middle of a square, with steps (step_dais_*) on two or more sides'}, **m)
        elif k == 'dais_corner': e = dict({'slot': 'ground_edge_corner', 'edge': 'dais', 'rise': SQ_DAIS, **CORNER_BOTH, 'note': 'a dressed pier on the corner of two dais faces (either turn)'}, **m)
        elif k == 'dais_steps': e = dict({'slot': 'ground_step', 'rise': SQ_DAIS, 'risers': 3, 'riser': 0.15, 'going': 0.30, 'walkable': True,
                                          'origin': 'middle of the dais\'s edge line, at the lower ground; the steps stand out 0.90 along -Z (glTF), the dais on +Z',
                                          'note': 'three steps the full 2.5 up onto a dais, in place of an edge_dais_* span: runs of them side by side make one wide flight; step_dais_corner_a wraps an outer corner, step_dais_cheek_l/_r close a flight beside a plain face. b is worn in the middle of its two lower treads'}, **m)
        elif k == 'dais_steps_corner': e = dict({'slot': 'ground_step', 'rise': SQ_DAIS, 'risers': 3, 'walkable': True, **CORNER_OUT_G,
                                                 'note': 'the dais steps wrapped round an outer corner: three square treads out 0.90 on both faces, between two step_dais_* runs'}, **m)
        elif k == 'dais_cheek': e = dict({'slot': 'ground_step', 'rise': SQ_DAIS, 'walkable': False, 'origin': 'the end of a step_dais_* run, on the edge line at the lower ground',
                                          'note': 'a cheek block with a sloped top closing the end of a flight of dais steps beside a plain face: _l at the run\'s -X end (it stands on -X), _r at its +X end'}, **m)
        elif k == 'dais_parapet': e = dict({'slot': 'ground_edge', 'edge': 'dais', 'walkable': False, 'origin': 'the edge_dais_* span\'s origin; it stands on the dais\'s coping',
                                            'note': 'a low wall at seat height (0.50 over the dais) on a dais edge, its coping a step lighter: round a dais\'s back and sides, or a terrace over a sunken court'}, **m)
        elif k == 'terrace_steps': e = dict({'slot': 'ground_step', 'risers': 8, 'riser': 0.15, 'going': 0.30, 'walkable': True,
                                             'origin': 'middle of the level\'s edge line, at the lower ground; the flight stands out 2.40 along -Z (glTF), the 1.20 level on +Z',
                                             'note': 'a broad flight of eight steps the full 2.5 up to a 1.20 level (a raised level, or tiles at 1.20 edged with edge_retain_h12_*), in place of edge spans: l + mid… + r makes a stair of any width, the ends carrying rubble cheek walls under a dressed coping. The cell in front of each slice gets no tile'}, **m)
        elif k == 'sunk': e = dict({'slot': 'ground_tile', 'walkable': True, 'origin': 'centre of its 3 x 3 cells (a cell centre), top of the rim at y 0',
                                    'note': f'a sunken court 3 x 3 cells: a rim of flags at ground round a pit 5.9 square and {-SQ_SUNK:.2f} deep, dressed retaining walls, a herringbone floor with a drain grate, four-step flights down ({", ".join(m["flights"])}) with bollards at their heads, a low wall with a seat-height coping along the other sides, moss in the floor\'s corners. Lay no tiles under it; it cuts the lawn over its pit (lawn_cut)'}, **m)
        if size: e['size'] = size
        META['pieces'][n] = e
