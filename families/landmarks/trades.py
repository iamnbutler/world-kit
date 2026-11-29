# Trade buildings' landmark pieces: the mine's adit, the granary's staddle stones, the tithe barn's wagon porch.
# Executed by families/landmarks/build.py into its own namespace (it uses that file's parts and materials), kept
# apart so other work on build.py doesn't collide with it.
MATS['dirt.201'] = 'ground/path_a'; TILE_FOR['dirt.201'] = 2.5      # the ground family's earth path drawing, reused for banks and aprons
MATS['wood.303'] = 'props/endgrain'                                 # the props family's sawn end grain, reused

def adit():
    """A mine's mouth: a timber set (two battered posts and a cap, logs laid over it) in a cut rock face, the dark
    of the level behind it, set into a bank of earth and rock with turf on its crown and back. The mouth only: the
    level itself isn't built. Its toe sits on the ground (y 0) and runs back 4.4; the face is at y 0.25 here."""
    EARTH, ROCK, TURF = 'dirt.201', 'stone.501', 'grass.202'
    R = random.Random(23)
    def mound(mat, cx, cy, rx, ry, h, z0=0.0):
        """A lump of hillside: a ragged ellipse on the ground drawn in to a rounded top, each ring point jittered."""
        pts = []
        for k in range(9):
            a = 2 * math.pi * (k + 0.3 * R.random()) / 9
            j = 0.85 + 0.3 * R.random()
            pts.append((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a), z0))
            pts.append((cx + rx * 0.62 * j * math.cos(a + 0.2), cy + ry * 0.62 * j * math.sin(a + 0.2), z0 + h * (0.55 + 0.15 * R.random())))
        pts.append((cx + 0.2 * (R.random() - 0.5), cy + 0.2 * (R.random() - 0.5), z0 + h))
        return hull(mat, pts, 0)
    # the hillside: overlapping turf lumps, highest behind the mouth, lower to the sides and back
    ps = [mound(TURF, 0.0, -2.6, 2.5, 2.6, 3.8), mound(TURF, -2.6, -1.7, 2.0, 2.1, 2.5), mound(TURF, 2.7, -2.0, 2.2, 2.3, 2.9),
          mound(TURF, -1.2, -4.4, 2.5, 2.0, 2.7), mound(TURF, 1.9, -4.5, 2.3, 1.9, 2.2), mound(TURF, -3.9, -3.6, 1.6, 1.8, 1.5)]
    # the cut: a face of bare earth round the mouth, its top running back into the hill
    ps.append(hull(EARTH, [(sx * 2.0, 0.25, 0.0) for sx in (-1, 1)] + [(sx * 1.7, -0.05, 2.55) for sx in (-1, 1)] + [(sx * 1.5, -1.0, 2.75) for sx in (-1, 1)]
                   + [(sx * 2.0, -1.8, 0.0) for sx in (-1, 1)], 0))
    ps.append(mound(TURF, 0.1, -1.05, 2.2, 1.15, 3.35))   # the turf brow over the cut, hanging a little over its top
    # rock breaking through the turf on the hill
    for x, y, z, r in ((-1.6, -3.0, 2.3, 0.55), (2.4, -1.4, 2.2, 0.45), (0.9, -4.6, 1.9, 0.5)):
        ps.append(hull(ROCK, [(x + r * math.cos(k * 1.1) * (0.9 + 0.3 * R.random()), y + r * math.sin(k * 1.1) * (0.9 + 0.3 * R.random()), z + (0.25 if k % 2 else -0.35)) for k in range(6)] + [(x, y, z + r * 0.9), (x, y, z - 0.6)], 0))
    # the rock the face is cut through: boulders either side of the set, one over it
    for x, y, z, r in ((-1.45, 0.25, 0.45, 0.55), (-1.95, 0.05, 1.05, 0.45), (1.40, 0.30, 0.40, 0.50), (1.85, 0.0, 1.25, 0.50), (1.15, 0.15, 1.75, 0.40), (-1.20, 0.10, 1.85, 0.42), (0.10, -0.05, 2.60, 0.45)):
        ps.append(hull(ROCK, [(x + r * math.cos(a) * 1.1, y + r * 0.6 * math.sin(a) + 0.15, z + r * 0.8 * math.sin(a + 0.6)) for a in [k * 0.9 for k in range(7)]]
                         + [(x, y + r * 0.75, z), (x + 0.1, y - r * 0.6, z + r * 0.6), (x - 0.1, y + r * 0.5, z + r * 0.7)], 0))
    # the dark of the level, then the set standing in front of it
    ps.append(('ink', (-0.72, 0.27, 0.0), (0.72, 0.31, 2.02), None))
    for sx in (-1, 1):
        ps.append(stick_('wood', (sx * 0.86, 0.42, 0.0), (sx * 0.77, 0.42, 2.04), 0.20))
        ps.append(('stone.501', (sx * 0.86 - 0.16, 0.30, 0.0), (sx * 0.86 + 0.16, 0.58, 0.10), None))   # post pads
    ps += [('wood', (-1.10, 0.26, 2.00), (1.10, 0.56, 2.24), 'x'),                              # the cap
           ('wood', (-0.98, 0.30, 1.86), (-0.62, 0.52, 2.00), 'x'), ('wood', (0.62, 0.30, 1.86), (0.98, 0.52, 2.00), 'x')]   # wedges under its ends
    for z, x0, x1 in ((2.33, -1.18, 1.05), (2.50, -0.95, 1.20)):                                  # logs laid over the cap, back into the bank
        ps.append(lathe('wood', [(x0, 0.09), (x1, 0.085)], 7, axis='x', c=(0, 0.36, z), grain=1))
        ps.append(lathe('wood.303', [(x1 - 0.004, 0.08), (x1 + 0.01, 0.08)], 7, axis='x', c=(0, 0.36, z), grain=0))
    # side lagging: boards behind the posts holding the cut's sides
    ps += [('wood.001', (-0.78, 0.30, 0.10), (-0.72, 0.34, 1.90), 'z'), ('wood.001', (0.72, 0.30, 0.10), (0.78, 0.34, 1.90), 'z')]
    # the worn apron in front of the mouth, a lantern on the -X post, a pick leant on the +X one
    ps += [hull(EARTH, [(sx * 1.5, 0.25, 0.0) for sx in (-1, 1)] + [(sx * 1.2, 1.5, 0.0) for sx in (-1, 1)] + [(sx * 1.3, 0.30, 0.03) for sx in (-1, 1)] + [(sx * 1.0, 1.3, 0.025) for sx in (-1, 1)], 0),
           ('steel', (-0.80, 0.53, 1.55), (-0.76, 0.66, 1.59), None), ('steel', (-0.76, 0.62, 1.30), (-0.62, 0.76, 1.33), None),
           ('glow', (-0.74, 0.64, 1.33), (-0.64, 0.74, 1.48), None), ('steel', (-0.76, 0.62, 1.48), (-0.62, 0.76, 1.52), None),
           stick_('wood', (1.20, 0.80, 0.0), (0.98, 0.56, 1.20), 0.05), stick_('steel', (0.90, 0.48, 1.18), (1.16, 0.66, 1.08), 0.05)]
    return ps

GRANARY_FLOOR = 1.00   # the top of the staddle frame: a granary's walls stand on it (house pieces placed at y 1.00)
def staddles():
    """The staddle stones a granary stands on, keeping it dry and the rats out: nine stones on a 5.0 square, each a
    tapering pier with a mushroom cap wider than it (a rat can't climb round), and on them the oak sill frame and the
    joists, up to the floor at 1.00. Each stone is its own height, taper and cap."""
    R = random.Random(37); ps = []
    for x in (-2.05, 0.0, 2.05):
        for y in (-2.05, 0.0, 2.05):
            h = 0.60 + 0.06 * R.random(); lean = (R.random() - 0.5) * 0.04; rb = 0.19 + 0.03 * R.random()
            ps.append(hull('stone.001', [(x + rb * math.cos(a * 0.785), y + rb * math.sin(a * 0.785), 0.0) for a in range(8)]
                           + [(x + lean + 0.10 * math.cos(a * 0.785), y + 0.10 * math.sin(a * 0.785), h) for a in range(8)], 0))
            rc = 0.30 + 0.04 * R.random()
            ps.append(hull('stone.001', [(x + lean + rc * math.cos(a * 0.785 + 0.2), y + rc * math.sin(a * 0.785 + 0.2), h + 0.02) for a in range(8)]
                           + [(x + lean + rc * 0.75 * math.cos(a * 0.785 + 0.2), y + rc * 0.75 * math.sin(a * 0.785 + 0.2), h + 0.14) for a in range(8)], 0))
    top = 0.80
    ps += [('wood', (-2.30, y - 0.12, top), (2.30, y + 0.12, top + 0.20), 'x') for y in (-2.05, 0.0, 2.05)]   # sills on the caps
    ps += [('wood', (x - 0.08, -2.35, top + 0.20 - 0.04), (x + 0.08, 2.35, GRANARY_FLOOR - 0.01), 'y') for x in (-2.15, -1.08, 0.0, 1.08, 2.15)]   # joists
    return ps

def granary_steps():
    """Steps up to a granary door, standing free of it (a gap the rats can't cross): six timber treads on two
    stringers to 0.93 up, a hand rail on one side. They run out along -Z in glTF from the origin, which
    goes 0.35 out from the door's wall face."""
    ps, n, rise, go = [], 6, 0.155, 0.28
    for sx in (-0.55, 0.55):
        ps.append(stick_('wood', (sx, n * go + 0.05, 0.0), (sx, 0.05, n * rise), 0.10))
    for k in range(n):
        y = (n - 1 - k) * go + go / 2; z = (k + 1) * rise
        ps.append(('wood.001', (-0.62, y - go / 2 - 0.02, z - 0.05), (0.62, y + go / 2, z), 'x'))
    ps += [('wood', (-0.62, -0.02, 0.0), (-0.50, 0.10, n * rise + 0.85), 'z'), stick_('wood', (-0.56, n * go, 0.85), (-0.56, 0.05, n * rise + 0.85), 0.07)]
    return ps

def buttress():
    """A stone buttress against a barn wall: 0.70 wide, stepping in twice, each step with a sloped weathering, to
    2.9. Origin: the wall's outer face at ground, at a bay joint; it stands out along -Z in glTF."""
    ps = []
    for y0, y1, z0, z1 in ((0.0, 1.00, 0.0, 1.10), (0.0, 0.70, 1.10, 2.05), (0.0, 0.42, 2.05, 2.70)):
        ps.append(('stone', (-0.35, y0 + 0.01, z0), (0.35, y1, z1 - 0.12), None))
        ps.append(('ext', 'stone.001', [(0.01, z1 - 0.12), (y1 + 0.04, z1 - 0.12), (y1 + 0.04, z1 - 0.08), (0.01, z1 + 0.18)], -0.38, 0.38, 4))   # weathering
    return ps

def stick_(mat, p0, p1, w):
    """A square rod between two 3D points (posts with a batter, a leaning pick)."""
    ax = [b - a for a, b in zip(p0, p1)]; L = math.sqrt(sum(c * c for c in ax)); ax = [c / L for c in ax]
    up = (0, 0, 1) if abs(ax[2]) < 0.9 else (0, 1, 0)
    u = [ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0]]
    n = math.sqrt(sum(c * c for c in u)); u = [c / n for c in u]
    v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    return hull(mat, [tuple(p[i] + su * w / 2 * u[i] + sv * w / 2 * v[i] for i in range(3)) for p in (p0, p1) for su in (-1, 1) for sv in (-1, 1)], 3)

def trades_build(B):
    B('mine_adit_a', adit())
    B('granary_staddles_a', staddles()); B('granary_steps_a', granary_steps()); B('barn_buttress_a', buttress())

def trades_meta(M):
    M['mine_adit_a'] = {'slot': 'landmark', 'landmark': 'mine', 'front': True, 'place': ['hillside', 'quarry', 'town_edge'], 'trade': 'miner',
        'origin': 'bottom centre of the mouth, on the face line\'s foot (the face is 0.25 behind it, toward +Z in glTF); the hillside runs back about 6.5 toward +Z',
        'decor': [{'name': 'track', 'at': g(0, 0.30, 0), 'facing': [0, 0, -1], 'note': 'where a mine_track_r slice\'s +X end goes in: put the slice 1.25 out (toward -Z) from here, turned so its +X points in'}],
        'lights': [{'at': g(-0.69, 0.80, 1.42), 'color': '#ffb060', 'intensity': 3, 'distance': 3.5}],
        'note': 'A mine\'s mouth (the adit only; the level isn\'t built): a timber set of two battered posts and a cap with logs laid over it, 1.44 clear and 2.0 high, '
                'the dark of the level behind, cut into a rock face in a hillside of turf about 9 wide, 6.5 deep and 3.8 high, rock breaking through it. A lantern on the -X post, a pick leant on the +X one. '
                'Front -Z in glTF. Bring a mine track out of it (`track` point), a winch and spoil heaps in the yard in front; set it against a hillside or cliff foot where one exists.'}
    M['granary_staddles_a'] = {'slot': 'landmark', 'landmark': 'granary', 'place': ['farm_yard', 'near_fields'], 'trade': 'farm', 'floor': GRANARY_FLOOR,
        'set': ['granary_staddles_a', 'a 5.0 x 5.0 house4() of house pieces lifted to y 1.00 (its plinths left out)', 'granary_steps_a'],
        'origin': 'the centre of a 5.0 x 5.0 footprint, at ground',
        'note': 'A granary\'s base: nine staddle stones on a 5.0 square (tapering piers 0.6 tall with mushroom caps 0.6 across, each its own height and lean), oak sills on the caps '
                'and joists to the floor at 1.00. Build the granary on it from house pieces placed 1.00 up (a 5.0 x 5.0 house4, plinths left out), and stand granary_steps_a at its door.'}
    M['granary_steps_a'] = {'slot': 'landmark', 'landmark': 'granary', 'front': True, 'place': ['farm_yard'], 'trade': 'farm', 'set': ['granary_staddles_a'],
        'origin': '0.35 out from the door\'s wall face, at ground; the flight runs out along -Z in glTF',
        'note': 'Six timber treads on two stringers up to 0.93, a hand rail on the -X side, standing free of the granary\'s door (the gap keeps rats out). Turn it like the wall the door is in.'}
    M['barn_buttress_a'] = {'slot': 'landmark', 'landmark': 'barn', 'front': True, 'place': ['farm_yard', 'church_yard'],
        'origin': 'the wall\'s outer face at ground, on a bay joint; it stands out 1.0 along -Z in glTF',
        'note': 'A stone buttress 0.70 wide stepping in twice to 2.9, sloped weatherings on each step: against a tithe barn\'s long walls at the bay joints, '
                'turned like the wall, in the barn\'s style (#stone_slate) so its stone matches.'}
