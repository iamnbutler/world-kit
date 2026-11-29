# The market district's house pieces: shop fronts with depth, a bay whose shutters open out into the street. Executed
# by families/houses/build.py into its own namespace (it uses that file's frame numbers and parts).
#
# A shutter shop front replaces frame, infill and plinth in its bay, like shopfront_bay_a, with a wider, taller opening
# (2.0 x 1.45 over a sill at 0.95) and its two shutter leaves hung on the opening's edges: the lower leaf hinged at the
# sill and let down flat into a counter 0.70 deep out over the street, the upper leaf hinged at the lintel and propped
# up as a hood. The leaves carry the open-shutter role ('blue'), so a style paints them like the house's shutters; shut,
# they carry the closed role ('red'). Inside, two deep shelves of wares against a dark back. Same origin as every wall
# bay: the bottom centre of the outer face.
SS_SILL, SS_LINTEL, SS_HW = 0.95, 2.40, 1.00     # the opening: sill, lintel underside, half width

def ss_frame():
    """The bay's frame round the opening: plinth, sole plate, jamb posts, a heavy sill and lintel, plaster above, top
    plate, the dark interior back and the side reveals."""
    return [('stone.001', (-W, -0.30, 0.00), (W, 0.20, 0.42), None), ('stone.001', (-W, -0.30, 0.42), (W, 0.26, 0.48), None),
            ('wood', (-W, T0, 0.45), (W, T1, 0.65), 'x'),
            ('wood.001', (-SS_HW, -0.24, 0.65), (SS_HW, -0.18, SS_SILL - 0.08), 'z'),             # boards under the sill
            ('wood', (-W, T0, 0.65), (-SS_HW, T1, PT), 'z'), ('wood', (SS_HW, T0, 0.65), (W, T1, PT), 'z'),
            ('wood', (-SS_HW, T0, SS_SILL - 0.10), (SS_HW, T1 + 0.04, SS_SILL), 'x'),               # sill, the counter's hinge line
            ('wood', (-W, T0, SS_LINTEL), (W, 0.20, SS_LINTEL + 0.22), 'x'),                         # lintel
            ('bone', (-W, -0.30, SS_LINTEL + 0.22), (W, 0.0, HG - 0.04), None),
            ('wood', (-W, -0.31, PT), (W, 0.20, HG), 'x'),
            ('ink', (-SS_HW, -1.05, SS_SILL), (SS_HW, -1.00, SS_LINTEL), None),                       # the shop's dark
            ('wood.001', (-SS_HW - 0.02, -1.00, SS_SILL), (-SS_HW, T0, SS_LINTEL), 'z'), ('wood.001', (SS_HW, -1.00, SS_SILL), (SS_HW + 0.02, T0, SS_LINTEL), 'z')]

def ss_wares(kind):
    """Two deep shelves inside: pots and jars (a), or bolts end-on and folded cloth (b)."""
    ps = [('wood', (-SS_HW, -0.95, 1.30), (SS_HW, -0.45, 1.36), 'x'), ('wood', (-SS_HW, -0.95, 1.85), (SS_HW, -0.55, 1.91), 'x')]
    if kind == 'a':
        for x, h, w, m in ((-0.80, 0.24, 0.10, 'roof'), (-0.52, 0.16, 0.12, 'gold'), (-0.22, 0.28, 0.09, 'roof'), (0.10, 0.18, 0.11, 'red.001'), (0.42, 0.22, 0.10, 'roof'), (0.74, 0.14, 0.12, 'gold')):
            ps.append((m, (x - w, -0.80, 1.36), (x + w, -0.62, 1.36 + h), None))
        for x, h, m in ((-0.70, 0.20, 'red.001'), (-0.30, 0.26, 'roof'), (0.20, 0.16, 'gold'), (0.62, 0.24, 'roof')):
            ps.append((m, (x - 0.10, -0.85, 1.91), (x + 0.10, -0.68, 1.91 + h), None))
    else:
        for i, x in enumerate((-0.84, -0.60, -0.36, -0.12, 0.12, 0.36, 0.60, 0.84)):
            ps.append((('red.001', 'gold', 'cloth', 'red.001', 'roof', 'gold', 'cloth', 'red.001')[i], (x - 0.10, -0.90, 1.36), (x + 0.10, -0.52, 1.56), 'y'))
        for i, x in enumerate((-0.70, -0.20, 0.30, 0.75)):
            ps.append((('cloth', 'gold', 'red.001', 'roof')[i], (x - 0.18, -0.85, 1.91), (x + 0.18, -0.60, 1.91 + 0.08 + 0.04 * (i % 2)), 'x'))
    return ps

def ss_open(kind):
    """The shutters open: the lower leaf let down flat as a counter on two hinged legs (a) or on chains to the jambs (b);
    the upper leaf propped up on two poles (a) or hung out level on chains to the plaster (b)."""
    D = 0.70
    ps = [('blue', (-SS_HW + 0.02, T1 + 0.04, SS_SILL - 0.06), (SS_HW - 0.02, T1 + 0.04 + D, SS_SILL), 'x'),            # the counter leaf
          ('wood', (-SS_HW + 0.02, T1 + D, SS_SILL - 0.10), (SS_HW - 0.02, T1 + 0.04 + D, SS_SILL), 'x')]               # its edge batten
    if kind == 'a':
        for x in (-0.80, 0.80):
            ps.append(('wood', (x - 0.04, T1 + D - 0.10, 0.0), (x + 0.04, T1 + D - 0.02, SS_SILL - 0.06), 'z'))       # legs
        # the hood: hinged at the lintel's face, propped up 20 degrees above level on two poles from the counter
        ext = 0.95; a = math.radians(20)
        y1, z1 = T1 + 0.06 + ext * math.cos(a), SS_LINTEL + 0.20 + ext * math.sin(a)
        ps.append(('ext', 'blue', [(T1 + 0.06, SS_LINTEL + 0.16), (y1, z1 - 0.04), (y1, z1 + 0.02), (T1 + 0.06, SS_LINTEL + 0.22)], -SS_HW, SS_HW, 4))
        for x in (-0.86, 0.86):
            ps.append(('beam_y', 'wood', (T1 + D - 0.12, SS_SILL), (y1 - 0.08, z1 - 0.04), 0.05, (x - 0.025, x + 0.025)))
    else:
        for x in (-0.94, 0.94):
            ps.append(('beam_y', 'steel', (T1 + 0.02, SS_LINTEL - 0.10), (T1 + D - 0.04, SS_SILL), 0.03, (x - 0.015, x + 0.015)))   # chains to the counter
        ps.append(('blue', (-SS_HW, T1 + 0.06, SS_LINTEL + 0.22), (SS_HW, T1 + 0.06 + 0.85, SS_LINTEL + 0.28), 'x'))          # the hood, level
        for x in (-0.94, 0.94):
            ps.append(('beam_y', 'steel', (0.20, HG - 0.30), (T1 + 0.85, SS_LINTEL + 0.28), 0.03, (x - 0.015, x + 0.015)))
    # wares set out on the counter
    z = SS_SILL
    if kind == 'a':
        for x, r, m in ((-0.70, 0.12, 'roof'), (-0.38, 0.09, 'gold'), (-0.05, 0.13, 'roof'), (0.36, 0.10, 'red.001'), (0.68, 0.11, 'roof')):
            ps.append((m, (x - r, T1 + 0.20, z), (x + r, T1 + 0.20 + 2 * r, z + 0.05 + r), None))
    else:
        for x, m in ((-0.70, 'cloth'), (-0.25, 'red.001'), (0.20, 'gold'), (0.62, 'cloth')):
            ps += [(m, (x - 0.18, T1 + 0.16, z), (x + 0.18, T1 + 0.50, z + 0.05), 'x'), (m, (x - 0.16, T1 + 0.18, z + 0.05), (x + 0.16, T1 + 0.46, z + 0.09), 'x')]
    return ps

def ss_closed():
    """Shut for the night: both leaves closed in the opening, an iron bar across them on staples."""
    return [('red', (-SS_HW + 0.02, 0.10, SS_SILL), (SS_HW - 0.02, 0.16, SS_SILL + 0.72), 'z'), ('red', (-SS_HW + 0.02, 0.10, SS_SILL + 0.73), (SS_HW - 0.02, 0.16, SS_LINTEL), 'z'),
            ('wood', (-SS_HW + 0.04, 0.16, SS_SILL + 0.66), (SS_HW - 0.04, 0.19, SS_SILL + 0.80), 'x'),
            ('steel', (-SS_HW - 0.12, 0.19, SS_SILL + 0.68), (SS_HW + 0.12, 0.23, SS_SILL + 0.76), None),
            ('steel', (-SS_HW - 0.14, 0.14, SS_SILL + 0.64), (-SS_HW - 0.06, 0.24, SS_SILL + 0.80), None), ('steel', (SS_HW + 0.06, 0.14, SS_SILL + 0.64), (SS_HW + 0.14, 0.24, SS_SILL + 0.80), None)]

def market_houses():
    return [piece('shopfront_shutter_a', ss_frame() + ss_wares('a') + ss_open('a')),
            piece('shopfront_shutter_b', ss_frame() + ss_wares('b') + ss_open('b')),
            piece('shopfront_shutter_closed_a', ss_frame() + ss_wares('a') + ss_closed())]

def market_houses_meta(M):
    decor = [{'name': 'over_shop', 'at': g(0, 0.20, HG - 0.55), 'facing': OUT_DIR}, {'name': 'beside_door', 'at': g(-1.45, 0.26, 0.0), 'facing': OUT_DIR}]
    base = {'slot': 'wall_bay', 'size': [2.5, HG], 'open': ['left', 'right'], 'decor': decor}
    M['shopfront_shutter_a'] = dict(base, states=['shopfront_shutter_a', 'shopfront_shutter_b', 'shopfront_shutter_closed_a'],
        note='A shop front with depth: replaces frame + infill + plinth. An opening 2.0 x 1.45 over a sill at 0.95; the lower shutter let down flat into a counter 0.70 out over '
             'the street on two legs, the upper one propped up as a hood on two poles from the counter (to 2.9 and 1.0 out); pots and jars on two deep shelves inside and on the counter. '
             'The leaves take the style\'s shutter paint (open role). Swap in shopfront_shutter_closed_a at dusk (`when`).')
    M['shopfront_shutter_b'] = dict(base, variant_of='shopfront_shutter_a',
        note='As shopfront_shutter_a, the counter hung on chains from the jambs and the hood held out level on chains from the plaster; bolts and folded cloth inside and on the counter: a draper\'s.')
    M['shopfront_shutter_closed_a'] = dict(base, variant_of='shopfront_shutter_a',
        note='The shutter shop front shut for the night: both leaves closed in the opening (closed role) with an iron bar across on staples.')
