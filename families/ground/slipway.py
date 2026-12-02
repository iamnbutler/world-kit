# The boatyard's slipway (request slipway_a): timber ways from the foot of a quay down into the harbour mud, sliced
# along the quay so a yard has as many slips side by side as it needs, and a cradle a small boat sits in on the ways.
# Executed by families/ground/build.py into its own namespace (it uses the build's helpers: piece, hexa, hull ...),
# kept apart so other work on build.py doesn't collide with it.
#
# The frame is the tall quay's (edge_quay_h18_*): the run along X on the quay's face line at its foot (y 0 here,
# z 0 the ground the quay rises 1.50 from), the quay on +Y, the slip running out 7.5 along -Y (glTF +Z). Each slip
# is two greased ways 0.9 apart on sleepers across the whole width, laid on groundways that carry them from 0.52 at
# the head (a heavy headstock against the quay's foot) down at 1 in 13 until the ways sink into a band of wet mud
# over the last 1.6. Seams fall on the slips' centre lines: the l and r (1.25 each) are a slip's outer halves with a
# side wale and piles, so l + r is one slip and every mid adds another; each mid has the walk between two slips
# at its centre. Sleepers, groundways and the mud's ragged edge are the same at every seam, so any slices join.
SW_L = 7.5                                    # how far the slip runs out from the quay's face
SW_HEAD, SW_TOE = -0.30, -7.30                # the ways' upper and lower ends (y)
SW_TOP0, SW_TOP1 = 0.52, -0.02                # the ways' top at the head and at the toe (under the mud)
SW_RAIL_H, SW_SL_H = 0.14, 0.12               # the ways' depth, the sleepers'
SW_GAUGE = 0.45                               # half the distance between a slip's two ways
SW_MUD = -5.90                                # the mud band's edge, about
SW_SLEEPERS = [-0.62 - 0.72 * k for k in range(10)]   # sleeper centres down the slip
WAY, GREASE, MUD, PUDDLE = 'wood.001', 'ink.201', 'dirt.204', 'steel.201'

def sw_top(y):
    """The top of the ways at y."""
    return SW_TOP0 + (SW_TOP1 - SW_TOP0) * (y - SW_HEAD) / (SW_TOE - SW_HEAD)

def sw_way(x):
    """One way centred on x: the greased runner, a sleeper bed under it (the groundway) down to the ground."""
    t0, t1 = sw_top(SW_HEAD), sw_top(SW_TOE)
    ps = [('ext', WAY, [(SW_TOE, t1 - SW_RAIL_H), (SW_HEAD, t0 - SW_RAIL_H), (SW_HEAD, t0), (SW_TOE, t1)], x - 0.10, x + 0.10, 2),
          ('ext', GREASE, [(SW_TOE, t1), (SW_HEAD, t0), (SW_HEAD, t0 + 0.015), (SW_TOE, t1 + 0.015)], x - 0.06, x + 0.06, 0)]
    # the groundway: from the ground up to the sleepers' underside, where that is over the ground
    b0 = t0 - SW_RAIL_H - SW_SL_H
    y_out = SW_HEAD + (SW_TOE - SW_HEAD) * (b0 - 0.0) / (t0 - t1)     # where the sleepers' underside meets the ground
    ps.append(('ext', 'wood', [(y_out, -0.02), (SW_HEAD - 0.06, -0.02), (SW_HEAD - 0.06, b0 + 0.005)], x - 0.13, x + 0.13, 2))
    return ps

def sw_sleepers(x0, x1):
    """The sleepers from x0 to x1, each level, under the ways' slope; past the mud's edge they lie half sunk."""
    ps = []
    for y in SW_SLEEPERS:
        top = sw_top(y) - SW_RAIL_H
        ps.append(('wood', (x0, y - 0.09, max(top - SW_SL_H, -0.10)), (x1, y + 0.09, top), 'x'))
    return ps

def sw_mud_edge(u):
    """The mud band's edge at u, measured from a slip's centre line: the same at every seam, symmetric."""
    a = 2 * math.pi * u / 2.5
    return SW_MUD + 0.22 * math.cos(a) + 0.10 * math.cos(2 * a + 0.0) - 0.06 * math.cos(3 * a)

def sw_taper(x, side):
    """Past a slip's outer side (at x `side`, the l's; None in a mid) the mud draws in toward the toe."""
    return 0.0 if side is None else max(0.0, side - x) * 1.6

def sw_mud_toe(u, x, side):
    """The mud's far edge: ragged, never past the slip's end, drawn in past the outer side like its head edge."""
    a = 2 * math.pi * u / 2.5
    return -SW_L + 0.12 + 0.07 * math.cos(2 * a) + 0.05 * math.cos(3 * a) + sw_taper(x, side) * 0.5

def sw_mud(x0, x1, centre, side=None):
    """The wet mud from the edge out to the slip's end, x0..x1, the slip's centre line at `centre`; a few puddles."""
    ps, n = [], max(2, round((x1 - x0) / 0.25))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        ps.append(('pxy', MUD, [(a, sw_mud_toe(a - centre, a, side)), (b, sw_mud_toe(b - centre, b, side)), (b, sw_mud_edge(b - centre) - sw_taper(b, side)),
                                (a, sw_mud_edge(a - centre) - sw_taper(a, side))], -0.03, 0.006))
    return ps

def sw_puddles(lst):
    return [('pxy', PUDDLE, hexa(x, y, w, d), -0.01, 0.012) for x, y, w, d in lst]

def sw_headstock(x0, x1):
    """The headstock the ways butt against, at the quay's foot: a squared balk on a granite sill."""
    t0 = sw_top(SW_HEAD)
    return [('stone.216', (x0, -0.46, -0.04), (x1, -0.06, 0.10), 'x'),
            ('wood', (x0, -0.40, 0.10), (x1, -0.10, t0 + 0.08), 'x')]

def sw_eye(x):
    """An iron eye bolted to the headstock's face over a way, for the hauling tackle."""
    t0 = sw_top(SW_HEAD)
    return [('steel', (x - 0.05, -0.44, t0 - 0.10), (x + 0.05, -0.40, t0 - 0.02), None),
            ('steel', (x - 0.10, -0.49, t0 - 0.20), (x + 0.10, -0.43, t0 - 0.14), 'x')]

def sw_side(x, out):
    """A slip's outer side at x (`out` the outward sign): a wale along the sleepers' ends and three piles."""
    t0, t1 = sw_top(SW_HEAD) - SW_RAIL_H, sw_top(SW_TOE) - SW_RAIL_H
    xa, xb = sorted((x, x + out * 0.14))
    ps = [('ext', 'wood', [(SW_TOE, t1 - 0.14), (SW_HEAD - 0.10, t0 - 0.14), (SW_HEAD - 0.10, t0 + 0.04), (SW_TOE, t1 + 0.04)], xa, xb, 2)]
    for y, h in ((-1.40, 1.05), (-3.60, 0.85), (-5.70, 0.70)):
        c = x + out * 0.24
        ps += [('wood', (c - 0.09, y - 0.09, -0.05), (c + 0.09, y + 0.09, h), 'z'),
               ('pxy', 'wood', [(c - 0.06, y - 0.09), (c + 0.06, y - 0.09), (c + 0.09, y - 0.06), (c + 0.09, y + 0.06), (c + 0.06, y + 0.09), (c - 0.06, y + 0.09), (c - 0.09, y + 0.06), (c - 0.09, y - 0.06)], h, h + 0.05)]
    return ps

def slipway_end():
    """slipway_l: the outer half of a slip, its outer side at -X (x -0.625), the slip's centre line on the +X seam."""
    c = 0.625                                  # the slip's centre line, the seam
    ps = sw_headstock(-0.625, c) + sw_sleepers(-0.62, c) + sw_way(c - SW_GAUGE) + sw_eye(c - SW_GAUGE)
    ps += sw_side(-0.62, -1) + sw_mud(-1.10, c, c, -0.62)
    ps += sw_puddles([(-0.30, -6.65, 0.42, 0.24), (0.40, -7.05, 0.30, 0.16)])
    return ps

def slipway_mid(var):
    """A mid: the inner halves of two slips (ways at x +-0.80) and the walk between them at its centre."""
    ps = sw_headstock(-1.25, 1.25) + sw_sleepers(-1.25, 1.25)
    for s in (-1, 1): ps += sw_way(s * (1.25 - SW_GAUGE)) + sw_eye(s * (1.25 - SW_GAUGE))
    ps += sw_mud(-1.25, 1.25, 1.25)
    if var == 'a':
        # the walk: planks along the sleepers between the slips, down to the mud
        for y0, y1 in ((-0.50, -2.70), (-2.70, -4.90)):
            for k, x in enumerate((-0.30, -0.08, 0.14)):
                z0, z1 = sw_top(y0) - SW_RAIL_H, sw_top(y1) - SW_RAIL_H
                ps.append(('ext', 'wood.001', [(y1, z1), (y0, z0), (y0, z0 + 0.05), (y1, z1 + 0.05)], x - 0.10 + 0.01 * k, x + 0.10, 2))
        ps += sw_puddles([(0.55, -6.55, 0.46, 0.22), (-0.70, -7.10, 0.36, 0.18)])
        return ps
    # b: shipwrights' staging between the slips (two uprights and a ledger), a grease pot and its swab on the sleepers
    for y in (-1.50, -3.50):
        ps.append(('wood', (-0.08, y - 0.08, sw_top(y) - SW_RAIL_H - SW_SL_H), (0.08, y + 0.08, 2.10), 'z'))
    ps += [('ext', 'wood', [(-3.58, 1.62), (-1.42, 1.62), (-1.42, 1.76), (-3.58, 1.76)], -0.17, -0.08, 2),        # the ledger
           ('ext', 'wood.001', [(-3.70, 1.76), (-1.30, 1.76), (-1.30, 1.82), (-3.70, 1.82)], -0.30, 0.30, 2)]       # a staging plank on it
    yp = -4.95; zp = sw_top(yp) - SW_RAIL_H
    ps += [hull('steel', [(0.20 * math.cos(a) * r, yp + 0.20 * math.sin(a) * r, zp + h) for a in [k * math.pi / 4 for k in range(8)] for r, h in ((0.85, 0.0), (1.0, 0.26))]),
           hull(GREASE, [(0.17 * math.cos(a), yp + 0.17 * math.sin(a), zp + 0.27) for a in [k * math.pi / 4 for k in range(8)]] + [(0.0, yp, zp + 0.25)]),
           hull('wood', [(0.05, yp + 0.02, zp + 0.24), (0.09, yp + 0.02, zp + 0.24), (0.40, yp + 0.20, zp + 0.62), (0.36, yp + 0.20, zp + 0.62),
                         (0.05, yp + 0.07, zp + 0.24), (0.38, yp + 0.25, zp + 0.62)])]
    ps += sw_puddles([(-0.45, -6.70, 0.50, 0.24), (0.70, -7.15, 0.30, 0.16)])
    return ps

# the cradle: on a slip's ways, its centre 2.9 down the slip; the keel blocks' tops are level at SW_KEEL
SW_CR = (-1.30, -4.50)                        # the runners' ends
SW_CR_BEAMS = (-1.55, -2.90, -4.25)           # the cradle beams
SW_KEEL = 0.86                                # the boat's keel line, level
def slipway_cradle():
    ps = []
    for s in (-1, 1):
        x = s * SW_GAUGE
        a, b = SW_CR
        ps.append(('ext', 'wood', [(b, sw_top(b)), (a, sw_top(a)), (a, sw_top(a) + 0.16), (b, sw_top(b) + 0.16)], x - 0.12, x + 0.12, 2))   # the runners
        ps += [('ext', 'steel', [(b + 0.20, sw_top(b + 0.20) + 0.16), (b, sw_top(b) + 0.16), (b, sw_top(b) + 0.17), (b + 0.20, sw_top(b + 0.20) + 0.17)], x - 0.13, x + 0.13, 0)]
    for y in SW_CR_BEAMS:
        z0 = sw_top(y) + 0.16
        ps.append(('wood', (-0.78, y - 0.11, z0), (0.78, y + 0.11, z0 + 0.16), 'x'))                     # a cradle beam across
        h = SW_KEEL - (z0 + 0.16)
        n = 1 if h < 0.22 else 2                                                                         # keel blocks, stacked to the level line
        for k in range(n):
            za, zb = z0 + 0.16 + h * k / n, z0 + 0.16 + h * (k + 1) / n
            ps.append(('wood.001' if k % 2 else 'wood', (-0.20 + 0.03 * k, y - 0.14, za), (0.20 - 0.03 * k, y + 0.14, zb - 0.005), 'x'))
        ps.append(('wood', (-0.24, y - 0.08, SW_KEEL - 0.005), (0.24, y + 0.08, SW_KEEL + 0.06), 'x'))      # a wedge under the keel
        for s in (-1, 1):                                                                                # poppets up to the bilges, raking in
            ps.append(hull('wood', [(s * xx, y + dy, z) for xx, z in ((0.72, z0 + 0.16), (0.58, SW_KEEL + 0.55)) for dy in (-0.07, 0.07) for xx in (xx - 0.07, xx + 0.07)]))
            ps.append(hull('wood', [(s * xx, y + dy, z) for xx, z in ((0.50, SW_KEEL + 0.52), (0.66, SW_KEEL + 0.60)) for dy in (-0.10, 0.10) for xx in (xx, xx + 0.08 * s)]))   # the pad the bilge bears on
    # ribbands along the poppets' heads, tying the three together
    for s in (-1, 1):
        ys = (SW_CR_BEAMS[-1] - 0.12, SW_CR_BEAMS[0] + 0.12)
        ps.append(('ext', 'wood.001', [(ys[0], SW_KEEL + 0.30), (ys[1], SW_KEEL + 0.30), (ys[1], SW_KEEL + 0.40), (ys[0], SW_KEEL + 0.40)], s * 0.66 - 0.05, s * 0.66 + 0.05, 2))
    # the hauling chain shackled to the runners' heads, running up the slip to the headstock's eye
    for s in (-1, 1):
        x = s * SW_GAUGE
        y0, y1 = SW_CR[0] + 0.02, -0.55
        n = 9
        for k in range(n):
            ya, yb = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
            za, zb = sw_top(ya) + 0.03, sw_top(yb) + 0.03
            w = 0.07 if k % 2 else 0.04
            ps.append(('ext', 'steel', [(ya, za), (yb, zb), (yb, zb + 0.06), (ya, za + 0.06)], x - w / 2 - 0.04 * s, x + w / 2 - 0.04 * s, 0))
    return ps

def sw_piece(name, parts):
    """piece() for the boxes and prisms, then the hulls added to the same object (as farm.py does)."""
    ob = piece(name, [q for q in parts if q[0] != 'hull'])
    hs = [q for q in parts if q[0] == 'hull']
    if hs: add_hulls(ob, hs)
    return ob

def slipway():
    piece = sw_piece
    l = slipway_end()
    return [piece('slipway_l', l), piece('slipway_mid_a', slipway_mid('a')), piece('slipway_mid_b', slipway_mid('b')),
            piece('slipway_r', sw_mirror(l)), piece('slipway_cradle_a', slipway_cradle()),
            piece('slipway_a', shift_h(l, -0.625) + sw_mirror_shift(l, 0.625))]

def sw_mirror(parts):
    """mirror_x, with hulls mirrored too."""
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(hull(p[1], [(-x, y, z) for x, y, z in p[2]], p[3]))
        else: out += mirror_x([p])
    return out

def shift_h(parts, dx):
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(hull(p[1], [(x + dx, y, z) for x, y, z in p[2]], p[3]))
        else: out += shift([p], dx)
    return out

def sw_mirror_shift(parts, dx): return shift_h(sw_mirror(parts), dx)

def slipway_meta(P_):
    base = {'slot': 'slipway', 'walkable': True, 'place': ['boatyard', 'harbour', 'quay_foot', 'strand'], 'rise': 0.0, 'reach': SW_L,
            'origin': 'bottom centre of its run, on the quay\'s face line at its foot (edge_quay_h18\'s origin line, at ground); the slip runs out 7.5 along +Z (glTF), away from the quay'}
    common = ('A timber slipway from the foot of a quay out into the harbour mud, 7.5 long: greased ways 0.9 apart on sleepers, carried on groundways from 0.52 at a headstock '
              'against the quay down at 1 in 13 until they sink into wet mud over the last 1.6. Lay it along the quay\'s foot like an edge run: slipway_l + n x slipway_mid_* + slipway_r '
              'makes n + 1 slips side by side (l + r alone is one slip, 2.5 wide). Each slip\'s centre line is a seam; put slipway_cradle_a there for a boat on the ways, and a capstan_a on the quay above. ')
    P_['slipway_l'] = dict(base, size=[1.25, 1.10], open=['right'], **slice_meta('l', 'slipway', 1.25),
        note=common + 'The left end: the outer half of a slip, one way, a wale along the sleepers\' ends and three piles on its outer side.')
    P_['slipway_r'] = dict(base, size=[1.25, 1.10], open=['left'], **slice_meta('r', 'slipway', 1.25),
        note=common + 'The right end (slipway_l mirrored).')
    P_['slipway_mid_a'] = dict(base, size=[2.5, 0.60], open=['left', 'right'], **slice_meta('mid', 'slipway', 2.5),
        note=common + 'The inner halves of two slips (ways at x +-0.80) with a plank walk between them on the sleepers.')
    P_['slipway_mid_b'] = dict(base, size=[2.5, 2.10], open=['left', 'right'], variant_of='slipway_mid_a', **slice_meta('mid', 'slipway', 2.5),
        note=common + 'As mid_a with shipwrights\' staging between the slips instead of the walk (two uprights to 2.1, a ledger and a plank at 1.8), and a pot of grease with its swab.')
    P_['slipway_a'] = dict(base, size=[2.5, 1.10], open=[], slice_set='slipway', assembly=assembly(('slipway_l', -0.625), ('slipway_r', 0.625)),
        note=common + 'One slip as one piece: slipway_l + slipway_r.')
    P_['slipway_cradle_a'] = {'slot': 'slipway_cradle', 'fits': 'slipway', 'walkable': False, 'place': ['boatyard', 'slipway'],
        'origin': 'a slip\'s centre line on the quay\'s face line, at ground: a seam of the slipway run (between slipway_l and the next slice, or between two mids); it sits on the ways 1.3-4.5 out',
        'decor': [{'name': 'keel', 'at': g(0.0, -2.90, SW_KEEL + 0.06), 'facing': [0, 0, 1]}],
        'note': 'A boat cradle on a slip\'s ways: two runners on the greased ways shackled to a hauling chain from the headstock, three beams across with keel blocks stacked to a level keel line '
                f'({SW_KEEL + 0.06:.2f} over the ground) though the ways slope, and raking poppets with ribbands for the bilges. A small boat (5 long, 1.6 across) sits on the `keel` point, '
                'its keel along Z (glTF): turn a boat built along X a quarter turn.'}
