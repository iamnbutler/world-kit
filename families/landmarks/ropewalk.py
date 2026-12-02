# The covered ropewalk as slices (request ropewalk_l): ropewalk_l + n x ropewalk_mid_a/_b + ropewalk_r, runs of 6-12
# along a town wall in the harbour quarter. Executed by families/landmarks/build.py into its own namespace (it uses
# that file's parts, materials and the open shed's frame), kept apart so other work on build.py doesn't collide with it.
#
# Each slice is one bay of the open-sided shed (shed_bay: posts on pads at y +-SY, plates, a tie and king post at each
# post line, a low tiled gable along X), so a ropewalk reads as the same building as the cart sheds and net lofts
# built from shed_open_*. The yarns run the whole length at waist height, the same four lines at every seam, so any
# mids join: in mid_a they ride over a stake head (a T post with pegs between the yarns), in mid_b they hang free
# and dip a little between the seams over bales of hemp. The l is the head of the walk: a boarded gable at -X, the
# spinner's wheel turning the jack, whose whirl hooks the yarns are spun from. The r is the foot: the gable at +X,
# the yarns made fast to the traveller (a weighted sledge with a hook bar), the finished rope coiled on the floor.
YARN = SAIL                                   # hemp yarn: the pale sailcloth, so it reads against the shade under the roof
RW_ROPE = 'dirt.301'                          # laid rope, the burlap brown the props' rope uses
RW_Y = (-0.76, -0.28, 0.28, 0.76)             # the yarns across the walk: the outer ones near the posts, so they show under the eaves
RW_Z, RW_T = 1.00, 0.07                       # the yarns' underside at the seams, their thickness (2 texels)

def rw_mirror(parts):
    """mirror_x, with the props' hulls (the shed's struts and braces) mirrored too."""
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(hull(p[1], [(-x, y, z) for x, y, z in p[2]], p[3]))
        else: out += mirror_x([p])
    return out

def rw_yarns(x0, x1, sag=0.0, n=8):
    """The four yarns from x0 to x1, at RW_Z at both ends, dipping `sag` midway (plumb-cut quads)."""
    out = []
    for y in RW_Y:
        if sag <= 0.0:
            out.append((YARN, (x0, y - RW_T / 2, RW_Z), (x1, y + RW_T / 2, RW_Z + RW_T), 'x'))
            continue
        pts = [(x0 + (x1 - x0) * k / n, RW_Z - 4 * sag * (k / n) * (1 - k / n)) for k in range(n + 1)]
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            out.append(('pxz', YARN, [(ax, az), (bx, bz), (bx, bz + RW_T), (ax, az + RW_T)], y - RW_T / 2, y + RW_T / 2))
    return out

def rw_stake(x):
    """A stake head: a post with a cross bar under the yarns and pegs between them, on a sole across the floor."""
    ps = [(TIMBER, (x - 0.07, -0.07, 0.0), (x + 0.07, 0.07, RW_Z - 0.08), 'z'),
          (TIMBER, (x - 0.08, -0.55, 0.0), (x + 0.08, 0.55, 0.10), 'y'),                                  # the sole it's tenoned into
          (TIMBER, (x - 0.06, -0.90, RW_Z - 0.10), (x + 0.06, 0.90, RW_Z - 0.005), 'y')]                   # the bar the yarns ride on
    for y in (-0.86, -0.52, 0.0, 0.52, 0.86):                                                             # pegs between the yarns
        ps.append((TIMBER, (x - 0.035, y - 0.035, RW_Z - 0.01), (x + 0.035, y + 0.035, RW_Z + 0.17), 'z'))
    for sy in (-1, 1):                                                                                     # braces down to the sole
        ps.append(rod(TIMBER, (sy * 0.05, RW_Z - 0.30), (sy * 0.50, 0.10), 0.07, (x - 0.035, x + 0.035), plane='y'))
    return ps

def rw_bale(x, y, turn=0.0):
    """A bale of raw hemp: a squared bundle of burlap tied with two cords."""
    L, W, H = 0.62, 0.40, 0.34
    ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    def box(mat, x0, x1, y0, y1, z0, z1):
        return hull(mat, [(x + u * ca - v * sa, y + u * sa + v * ca, z) for u in (x0, x1) for v in (y0, y1) for z in (z0, z1)], 1)
    ps = [box('dirt.301', -L / 2, L / 2, -W / 2, W / 2, 0.0, H), box('dirt.301', -L / 2 + 0.04, L / 2 - 0.04, -W / 2 + 0.04, W / 2 - 0.04, H, H + 0.05)]
    for u in (-0.16, 0.16):
        ps.append(box(TIMBER, u - 0.03, u + 0.03, -W / 2 - 0.015, W / 2 + 0.015, -0.0, H + 0.065))
    return ps

def rw_coil(x, y, r, layers, mat=None):
    """A coil of laid rope on the floor, each turn a little in from the last."""
    ps = []
    for k in range(layers):
        z = 0.075 * k
        ps += ring(mat or RW_ROPE, [(z, r - 0.025 * k), (z + 0.075, r - 0.025 * k)], 0.10, 12, c=(x, y, 0.0), rot=11 * k, grain=0)
    return ps

def ropewalk_head():
    """ropewalk_l: the gable at -X; the wheel in the X-Z plane, its crank toward the walk; the jack with its whirls."""
    ps = rw_mirror(shed_bay(end=True))
    WX, WY, WZ, WR = -0.62, 0.55, 0.82, 0.60                       # the wheel's centre and radius; its axle along Y
    ps += ring(TIMBER, [(-0.05, WR), (0.05, WR)], 0.10, 16, axis='y', c=(WX, WY, WZ), grain=0)
    for a in (0, 45, 90, 135):                                                                         # eight spokes, as four diameters
        ca, sa = math.cos(math.radians(a + 11)), math.sin(math.radians(a + 11)); L = WR - 0.08
        ps.append(hull(TIMBER, [(WX + ca * L * s_ - sa * w, WY + dy, WZ + sa * L * s_ + ca * w) for s_ in (-1, 1) for w in (-0.035, 0.035) for dy in (-0.03, 0.03)], 1))
    ps.append(lathe(IRON, [(-0.24, 0.07), (0.14, 0.07)], 8, axis='y', c=(WX, WY, WZ), grain=0))        # the axle
    for sx in (-1, 1):                                                                                 # the A-frame it turns in, behind it
        ps.append(rod(TIMBER, (WX + sx * 0.46, 0.0), (WX, WZ), 0.10, (WY + 0.12, WY + 0.21)))
    ps.append(rod(TIMBER, (WX - 0.40, 0.18), (WX + 0.40, 0.18), 0.08, (WY + 0.12, WY + 0.21)))
    ps += [(TIMBER, (WX - 0.04, WY - 0.16, WZ - 0.04), (WX + 0.04, WY - 0.06, WZ + 0.04), None),          # the crank: arm and handle
           rod(TIMBER, (WX, WZ), (WX + 0.30, WZ - 0.24), 0.07, (WY - 0.16, WY - 0.09)),
           (TIMBER, (WX + 0.26, WY - 0.40, WZ - 0.28), (WX + 0.33, WY - 0.09, WZ - 0.21), 'y')]
    # the jack: a heavy head across the walk on two legs, a whirl (spindle and hook) per yarn facing down the walk
    JX = 0.20
    for y in (-0.90, 0.90):
        ps.append((TIMBER, (JX - 0.08, y - 0.08, 0.0), (JX + 0.08, y + 0.08, 1.32), 'z'))
        ps.append(rod(TIMBER, (y * 0.5, 0.02), (y, 0.60), 0.08, (JX - 0.12, JX - 0.05), plane='y'))     # a strut behind each leg
    ps.append((TIMBER, (JX - 0.10, -0.98, 0.88), (JX + 0.10, 0.98, 1.16), 'y'))
    ps.append((TIMBER, (JX - 0.12, -1.00, 1.32), (JX + 0.12, 1.00, 1.40), 'y'))                          # a cap over the band
    for y in RW_Y:
        ps.append(lathe(IRON, [(JX + 0.10, 0.045), (JX + 0.22, 0.03)], 6, axis='x', c=(0, y, RW_Z + RW_T / 2), grain=0))
        ps.append((IRON, (JX + 0.20, y - 0.03, RW_Z - 0.01), (JX + 0.27, y + 0.03, RW_Z + RW_T + 0.01), None))   # the hook
    # the band from the wheel's rim to the whirls, over the head
    ps.append(rod(YARN, (WX + 0.20, WZ + WR - 0.04), (JX - 0.02, 1.36), 0.06, (WY - 0.03, WY + 0.03)))
    ps.append(rod(YARN, (WX + 0.50, WZ + 0.30), (JX - 0.02, 1.30), 0.06, (WY - 0.03, WY + 0.03)))
    ps += rw_yarns(JX + 0.27, 1.25)
    ps += rw_bale(-0.70, -0.55, 6)                                                                      # hemp waiting by the wheel
    return ps

def ropewalk_mid(var):
    ps = shed_bay()
    if var == 'a':
        return ps + rw_stake(0.0) + rw_yarns(-1.25, 1.25)
    ps += rw_yarns(-1.25, 1.25, sag=0.07)
    ps += rw_bale(-0.40, -0.74, 4) + rw_bale(0.30, -0.70, -8)
    ps += rw_coil(0.66, 0.50, 0.26, 3)                                                                # a coil of laid rope on the floor
    return ps

def ropewalk_foot():
    """ropewalk_r: the gable at +X; the yarns made fast to the traveller's hooks; the finished rope coiled down."""
    ps = shed_bay(end=True)
    TX = -0.15
    # the traveller: a sledge of two runners and a deck, weighted with stones, a hook bar on two posts
    for y in (-0.70, 0.70):
        ps.append(('pxz', TIMBER, [(TX - 0.50, 0.04), (TX - 0.42, 0.0), (TX + 0.40, 0.0), (TX + 0.40, 0.12), (TX - 0.50, 0.12)], y - 0.06, y + 0.06))
    ps.append((PLANK, (TX - 0.40, -0.80, 0.12), (TX + 0.40, 0.80, 0.18), 'y'))
    ps += [lathe(STONE, [(0.18, 0.16), (0.26, 0.18), (0.36, 0.12)], 7, c=(TX + 0.18, y, 0.0), grain=0) for y in (-0.30, 0.22)]
    for y in (-0.90, 0.90):
        ps.append((TIMBER, (TX - 0.40, y - 0.06, 0.12), (TX - 0.28, y + 0.06, 1.18), 'z'))
    ps.append((TIMBER, (TX - 0.42, -0.98, 0.90), (TX - 0.26, 0.98, 1.12), 'y'))
    ps += [rod(TIMBER, (sy * 0.90, 0.66), (sy * 0.55, 0.18), 0.07, (TX - 0.38, TX - 0.30), plane='y') for sy in (-1, 1)]
    for y in RW_Y:
        ps.append((IRON, (TX - 0.52, y - 0.03, RW_Z - 0.01), (TX - 0.42, y + 0.03, RW_Z + RW_T + 0.01), None))
    ps += rw_yarns(-1.25, TX - 0.52)
    # the finished rope: a big coil by the gable, a smaller one stacked beside it, its end run out across the floor
    ps += rw_coil(0.68, -0.40, 0.42, 4) + rw_coil(0.74, 0.50, 0.30, 3)
    ps.append(rod(RW_ROPE, (0.30, 0.05), (-0.20, 0.05), 0.08, (-0.06, 0.02)))
    return ps

def ropewalk_build(B):
    B('ropewalk_l', ropewalk_head())
    B('ropewalk_mid_a', ropewalk_mid('a'))
    B('ropewalk_mid_b', ropewalk_mid('b'))
    B('ropewalk_r', ropewalk_foot())

def ropewalk_meta(M):
    common = ('A covered ropewalk, one 2.5 bay per slice: the open-sided shed (as shed_open_*: posts on pads, plates at 2.05, a low tiled gable to 2.9, 2.5 deep) '
              'with four yarns of hemp stretched down its length at waist height (1.0-1.07). A walk is ropewalk_l + n x ropewalk_mid_a/_b + ropewalk_r, 6 to 12 slices '
              'along a town wall or the back of a quay; alternate mid_a and mid_b, or two mid_b between stakes. ')
    T = {'l': ('l', 'The head of the walk: a boarded gable at -X, the spinner\'s wheel (1.2 across, its crank toward the walk) turning the jack, whose four whirl hooks the yarns are spun from; a bale of hemp by the wheel.'),
         'mid_a': ('mid', 'A bay with a stake head at its centre: a T post with pegs, the yarns riding over its bar.'),
         'mid_b': ('mid', 'A bay with no stake: the yarns dip 0.07 between the seams over two bales of hemp, a hank of yarn on the floor.'),
         'r': ('r', 'The foot of the walk: the gable at +X, the yarns made fast to the traveller (a sledge weighted with stones, its hook bar on two posts), the finished rope in two coils by the gable.')}
    for k, (part, t) in T.items():
        M[f'ropewalk_{k}'] = dict(slice_meta(part, 'ropewalk', 2.5, 2.5), slot='landmark', landmark='shed', front=False, place=['ropewalk', 'harbour', 'town_wall', 'fishery'],
                                  trade='ropemaker', origin='bottom centre of the bay, between its two post lines (x +-1.25), on the walk\'s centre line',
                                  **({'variant_of': 'ropewalk_mid_a'} if k == 'mid_b' else {}), note=common + t)

ROPEWALK_LAYER = {f'ropewalk_{k}': 'whole' for k in ('l', 'mid_a', 'mid_b', 'r')}
