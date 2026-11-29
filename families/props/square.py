# A square's bollards and the iron chain hung between them: round a dais or a sunken court, across a square's entry,
# before a hall's apron. Executed by families/props/build.py into its own namespace (it uses that file's parts and
# materials), kept apart so other work on build.py doesn't collide with it.
BOLLARD_HOOK = 0.62           # the chain's eye on every square bollard: a chain slung between two of them hangs from here

def bollard_square(kind):
    """A bollard 0.30-0.36 across: a dressed octagonal post with a domed cap (stone), a squarer worn post with a
    pyramid cap (worn), or an old cannon set muzzle-up with a ball in it (iron). Each carries an iron eye at
    BOLLARD_HOOK on its ±X faces for a chain."""
    if kind == 'stone':
        ps = [lathe(ASHLAR, [(0.0, 0.20), (0.08, 0.20)], 8, rot=22.5, grain=0), lathe(DRESSED, [(0.08, 0.16), (0.70, 0.15)], 8, rot=22.5, grain=3),
              lathe(DRESSED, [(0.70, 0.17), (0.76, 0.17), (0.84, 0.12), (0.88, 0.05)], 8, rot=22.5, grain=0)]
        r = 0.15
    elif kind == 'worn':
        ps = [(ASHLAR, (-0.18, -0.18, 0.0), (0.18, 0.18, 0.06), None),
              hull(DRESSED, [(sx * 0.15, sy * 0.15, 0.06) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.14, sy * 0.13, 0.72) for sx in (-1, 1) for sy in (-1, 1)]
                   + [(sx * 0.11, sy * 0.15, 0.66) for sx in (-1, 1) for sy in (-1, 1)]),
              hull(DRESSED, [(sx * 0.15, sy * 0.14, 0.72) for sx in (-1, 1) for sy in (-1, 1)] + [(0.01, -0.01, 0.84)])]
        r = 0.15
    else:
        ps = [lathe(IRON, [(0.0, 0.15), (0.06, 0.15), (0.10, 0.13), (0.72, 0.11)], 10, grain=3), lathe(IRON, [(0.72, 0.14), (0.80, 0.14)], 10, grain=0),
              lathe(IRON, [(0.78, 0.10), (0.84, 0.10)], 10, grain=0), lathe('ink', [(0.80, 0.07), (0.845, 0.07)], 8, grain=0),
              lathe(IRON, [(0.80, 0.05), (0.86, 0.065), (0.92, 0.05)], 8, grain=0)]           # the ball rammed in the muzzle
        r = 0.12
    for s in (-1, 1):
        ps += [(IRON, (s * r - 0.03 if s > 0 else s * r - 0.04, -0.03, BOLLARD_HOOK - 0.05), (s * r + 0.04 if s > 0 else s * r + 0.03, 0.03, BOLLARD_HOOK + 0.05), None)]
    return ps

def bollard_chain():
    """An iron chain slung 2.5 along X between two square bollards' eyes (BOLLARD_HOOK, at x ±1.25 less the post),
    dipping 0.22: links of 0.12 alternately flat and on edge."""
    ps = []; x0, x1 = -1.25 + 0.17, 1.25 - 0.17; n = 18
    z = lambda x: BOLLARD_HOOK - 0.22 * (1 - (x / x1) ** 2)
    for k in range(n):
        a = x0 + (x1 - x0) * k / n; b = x0 + (x1 - x0) * (k + 1) / n
        ps.append(stick(IRON, (a, 0.0, z(a)), (b, 0.0, z(b)), 0.06 if k % 2 else 0.035, 0.035 if k % 2 else 0.07))
    return ps

def square_props_build(B):
    B('bollard_square_a', bollard_square('stone'))
    B('bollard_square_b', bollard_square('worn'))
    B('bollard_square_c', bollard_square('iron'))
    B('bollard_square_chain_a', bollard_chain())

def square_props_meta(M):
    PL = ['square_edge', 'square_centre', 'dais', 'street_edge']
    eye = lambda r: [{'name': 'chain', 'at': g(s * r, 0.0, BOLLARD_HOOK), 'facing': [s, 0, 0]} for s in (-1, 1)]
    base = dict(slot='prop_ground', origin='bottom centre', prop='bollard_square', attach=['street'], cluster=['street'], place=PL)
    M['bollard_square_a'] = dict(base, state='stone', states=['bollard_square_a', 'bollard_square_b', 'bollard_square_c'], decor=eye(0.15),
        note='A dressed octagonal stone bollard 0.88 tall with a domed cap and an iron eye each side (chain points at 0.62). In a row 2.5 apart round a dais, a sunken court or a fountain\'s basin, '
             'across a square\'s mouth to keep carts out, or at a flight\'s head; sling bollard_square_chain_a between neighbours')
    M['bollard_square_b'] = dict(base, state='worn', variant_of='bollard_square_a', decor=eye(0.15), note='A squarer, older stone post, worn and leaning a little, a pyramid cap')
    M['bollard_square_c'] = dict(base, state='cannon', variant_of='bollard_square_a', decor=eye(0.12), note='An old cannon set muzzle-up as a bollard, a ball rammed in its mouth')
    M['bollard_square_chain_a'] = dict(slot='prop_ground', prop='bollard_chain', attach=['chain'], place=PL, origin='the middle between two bollards 2.5 apart, at ground; the chain runs along X',
        note='An iron chain slung between two square bollards 2.5 apart (from their chain eyes at 0.62), dipping 0.22. Turn it with the line of bollards')
