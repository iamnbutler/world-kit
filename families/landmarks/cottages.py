# Village cottages' landmark pieces: the privy at the bottom of the garden. Executed by families/landmarks/build.py
# into its own namespace (its parts and materials), kept apart so other work on build.py doesn't collide with it.

def privy(stone=False):
    """A privy, 1.3 square: a plank door on the front (+Y here, -Z in glTF) with a diamond cut in it, a pent roof
    falling to the back. Timber: corner posts and boards on a sill. Stone: rubble walls under a stone slab roof."""
    H0, H1, Hw = 2.35, 2.05, 0.65            # roof underside at the front and back, half width
    ps = []
    if stone:
        ps += [('stone', (-Hw, -Hw, 0.0), (Hw, Hw - 0.25, H1), None), ('stone', (-Hw, Hw - 0.25, 0.0), (-0.38, Hw, H0), None),
               ('stone', (0.38, Hw - 0.25, 0.0), (Hw, Hw, H0), None), ('stone', (-0.38, Hw - 0.25, 1.90), (0.38, Hw, H0), None),
               ('pxz', 'stone', [(-Hw, H1), (Hw, H1), (Hw, H0), (-Hw, H0)], -Hw, Hw - 0.25, 1),
               ('stone.001', (-0.46, Hw - 0.30, 1.88), (0.46, Hw + 0.06, 2.02), None)]                      # lintel
        roof = 'stone.001'; th = 0.10
    else:
        for sx in (-1, 1):
            for sy in (-1, 1):
                ps.append(('wood', (sx * Hw - (0.10 if sx > 0 else 0.0), sy * Hw - (0.10 if sy > 0 else 0.0), 0.0),
                           (sx * Hw + (0.0 if sx > 0 else 0.10), sy * Hw + (0.0 if sy > 0 else 0.10), (H0 if sy > 0 else H1) - 0.02), 'z'))
        ps += [('wood', (-Hw, -Hw, 0.0), (Hw, Hw, 0.12), 'x'),                                                # sill
               ('wood.001', (-Hw + 0.10, -Hw + 0.02, 0.12), (Hw - 0.10, -Hw + 0.08, H1), 'z'),               # back boards
               ('ext', 'wood.001', [(-Hw + 0.10, 0.12), (Hw - 0.10, 0.12), (Hw - 0.10, H0), (-Hw + 0.10, H1)], -Hw + 0.02, -Hw + 0.08, 3),   # side boards
               ('ext', 'wood.001', [(-Hw + 0.10, 0.12), (Hw - 0.10, 0.12), (Hw - 0.10, H0), (-Hw + 0.10, H1)], Hw - 0.08, Hw - 0.02, 3),
               ('wood', (-Hw + 0.10, Hw - 0.10, 1.98), (Hw - 0.10, Hw, 2.10), 'x')]                          # head over the door
        roof = 'wood.001'; th = 0.08
    # the door: planks, two ledges, a diamond cut showing the dark inside, a latch
    ps += [('wood.001', (-0.36, Hw - 0.06, 0.12 if not stone else 0.04), (0.36, Hw + 0.0, 1.90), 'z'),
           ('wood', (-0.34, Hw, 0.40), (0.34, Hw + 0.04, 0.50), 'x'), ('wood', (-0.34, Hw, 1.45), (0.34, Hw + 0.04, 1.55), 'x'),
           ('pxz', 'ink', [(0.0, 1.62), (0.09, 1.72), (0.0, 1.82), (-0.09, 1.72)], Hw + 0.001, Hw + 0.01, 1),
           ('steel', (0.24, Hw, 0.98), (0.30, Hw + 0.05, 1.06), None)]
    T = th
    ps += [('ext', roof, [(Hw + 0.22, H0 + 0.02), (-Hw - 0.18, H1 - 0.03), (-Hw - 0.18, H1 - 0.03 + T), (Hw + 0.22, H0 + 0.02 + T)], -Hw - 0.15, Hw + 0.15, None)]
    return ps

def cottage_land_build(B):
    B('privy_a', privy()); B('privy_b', privy(stone=True))

def cottage_land_meta(M):
    for k, note in (('privy_a', 'boarded on corner posts, its roof boards falling to the back'),
                    ('privy_b', 'rubble walls under a stone slab roof falling to the back')):
        M[k] = {'slot': 'landmark', 'landmark': 'privy', 'front': True, 'place': ['garden', 'yard'],
                'origin': 'bottom centre of its 1.3 square; the door on the -Z side in glTF',
                'note': f'A privy at the bottom of a cottage garden, 1.3 square and 2.4 to the roof\'s front edge: {note}; a plank door with a diamond cut in it. '
                        'Set it well back from the house, its door to a path.'}
