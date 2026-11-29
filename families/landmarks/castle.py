# A castle's yard pieces, run by build.py with its helpers in scope (exec'd, so it shares build.py's names): two guard
# boxes. They wear the town wall's finish (the lines family's calm face, dressing and base), so they read with a
# castle's curtain.
MATS.update({'stone.102': 'lines/wall_calm', 'stone.103': 'lines/wall_dress', 'stone.104': 'lines/wall_calm_base'})
KF, KD, KB_ = 'stone.102', 'stone.103', 'stone.104'
SLATE = 'steel.602'

def arch_uz_(u, w, h, z0=0.0, n=8):
    r = w / 2
    return [(u - r, z0), (u + r, z0)] + [(u + r * math.cos(math.pi * k / n), z0 + h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]

# ---------------------------------------------------------------- the guard box
# A sentry's shelter at a gate or a yard's corner, open at the front (+Y here, -Z in glTF): a for a man standing
# (inside 1.2 wide, 2.4 clear), b in stone with a slate cone.
def guardbox(kind):
    if kind == 'a':   # timber: corner posts on a stone plinth, boarded sides and back, a gabled shingle roof, a lantern
        W, D, H = 0.80, 0.70, 2.65
        ps = [(KB_, (-W - 0.10, -D - 0.10, 0.0), (W + 0.10, D + 0.10, 0.18), None), ('wood.001', (-W, -D, 0.18), (W, D, 0.24), 'y')]
        for sx in (-1, 1):
            for sy in (-1, 1): ps.append(('wood', (sx * W - 0.07, sy * D - 0.07, 0.18), (sx * W + 0.07, sy * D + 0.07, H), 'z'))
            ps.append(('wood.001', (sx * W - 0.04, -D, 0.24), (sx * W + 0.04, D - 0.07, H - 0.05), 'z'))       # the side boards
            ps.append(('wood', (sx * W - 0.06, -D, 1.10), (sx * W + 0.06, D, 1.20), 'y'))                     # a rail across them
            ps.append(('wood', (sx * W - 0.06, -D, 1.95), (sx * W + 0.06, D, 2.05), 'y'))
        ps += [('wood.001', (-W, -D - 0.04, 0.24), (W, -D + 0.04, H - 0.05), 'z'),
               ('wood', (-W - 0.07, D - 0.09, H - 0.18), (W + 0.07, D + 0.09, H), 'x'), ('wood', (-W - 0.07, -D - 0.09, H - 0.18), (W + 0.07, -D + 0.09, H), 'x'),
               ('ink', (-0.20, -D - 0.045, 1.70), (0.20, -D - 0.04, 1.82), None)]                            # a squint in the back
        ps += [hull('wood.601', [(x, y, z) for x in (-W - 0.25, W + 0.25) for y, z in ((-D - 0.30, H - 0.02), (D + 0.35, H - 0.02))] + [(x, 0.0, H + 0.62) for x in (-W - 0.25, W + 0.25)] +
                    [(x, y, z + 0.08) for x in (-W - 0.25, W + 0.25) for y, z in ((-D - 0.30, H - 0.02), (D + 0.35, H - 0.02))], 4)]
        ps += [('ext', 'wood.001', [(-D, H), (D, H), (0.0, H + 0.55)], -W - 0.06, -W + 0.02, 3), ('ext', 'wood.001', [(-D, H), (D, H), (0.0, H + 0.55)], W - 0.02, W + 0.06, 3)]
        ps += [('steel', (W - 0.02, D + 0.05, 2.20), (W + 0.02, D + 0.30, 2.24), 'y'), ('steel', (W - 0.02, D + 0.26, 1.98), (W + 0.02, D + 0.30, 2.20), None),
               ('steel', (W - 0.10, D + 0.18, 1.70), (W + 0.06, D + 0.38, 1.74), None), ('glow', (W - 0.07, D + 0.21, 1.74), (W + 0.03, D + 0.35, 1.92), None),
               ('steel', (W - 0.10, D + 0.18, 1.92), (W + 0.06, D + 0.38, 1.98), None)]
        return ps
    # b: stone, round, a slate cone, its open arch to the front
    r = 1.00
    ps = [lathe(KB_, [(-0.06, r + 0.16), (0.25, r + 0.16)], 12, grain=0), lathe(KF, [(0.25, r), (2.75, r)], 12, grain=0),
          lathe(KD, [(2.75, r + 0.08), (2.90, r + 0.08)], 12, grain=0), lathe(SLATE, [(2.90, r + 0.24), (3.10, r + 0.12), (4.80, 0.06)], 12, grain=4),
          ('steel', (-0.03, -0.03, 4.70), (0.03, 0.03, 5.30), None), lathe('gold', [(5.10, 0.08), (5.20, 0.08)], 8, grain=0)]
    ps += [hull('ink', [(u, y, z) for u, z in arch_uz_(0.0, 1.00, 2.45, 0.25) for y in (r - 0.25, r + 0.03)], 0),
           hull(KD, [(u, y, z) for u, z in arch_uz_(0.0, 1.30, 2.62, 0.25) for y in (r - 0.20, r + 0.02)], 0),
           (KD, (-0.70, r - 0.10, -0.04), (0.70, r + 0.45, 0.25), None)]
    for a in (150, 30, 270):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(hull('ink', [(ca * rr - sa * u, sa * rr + ca * u, z) for rr in (r - 0.05, r + 0.02) for u in (-0.05, 0.05) for z in (1.50, 2.30)], 0))
    return ps

def castle_pieces(B):
    B('guardbox_a', guardbox('a')); B('guardbox_b', guardbox('b'))

def castle_meta(L):
    M = {}
    GB = dict(slot='prop_ground', landmark='castle', origin='bottom centre', front=True, place=['castle_gate', 'castle_yard', 'gate', 'bridge_end'])
    M['guardbox_a'] = dict(GB, set=['guardbox_a', 'guardbox_b'], note='A timber sentry box 1.8 x 1.6 on a stone plinth, open at the front (-Z in glTF), room for one standing: boarded sides and back with a squint, a shingled gable, a lit lantern on its corner. Beside a gate or a barbican, its back to the wall.')
    M['guardbox_a']['lights'] = [{'at': g(0.80, 0.98, 1.83), 'color': '#ffc070', 'intensity': 7, 'distance': 5}]
    M['guardbox_b'] = dict(GB, variant_of='guardbox_a', note='A round stone sentry box 2.0 across under a slate cone to 5.2, an open arch to the front (-Z in glTF), slits to the sides and back.')
    return M

CASTLE_LAYER = {'guardbox_a': 'whole', 'guardbox_b': 'whole'}
