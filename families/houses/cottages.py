# Village cottages, run by build.py with its names in scope (exec'd): cob walls, cottage gables and chimneys,
# and the roof pieces that make a cottage look lived in (a sagging ridge). build() calls cottage_pieces() with
# the roof and rubble helpers it defines inside itself; cottage_meta() adds the metadata.
#
# A cottage keeps the kit's storey (3.30 to the wall-top plane), so every roof, dormer and chimney of the kit sits
# on it. What makes it humble is the wall, not the height: cob or rubble with no timber showing, small deep windows,
# a battered foot on a stone footing and rounded corners.
import random
import parts as PP     # the props family's hull parts, for rounded corners

MATS['wood.004'] = 'wood_timber'   # weatherboards: the timber drawing, not the timber role, so styles leave it and colourways paint it
CG = HG - 0.01          # wall bodies stop 1 cm under the wall-top plane, as the rubble and ashlar bays do
CF = 0.40               # top of the cob's stone footing
BAT = 0.05              # the cob's batter: this much proud at the footing, plumb from BAT_TOP up
BAT_TOP = 1.40
SL = 0.625              # half a door slice

def _mk(name, parts):
    ob = piece(name, [p for p in parts if p[0] != 'hull'])
    hs = [p for p in parts if p[0] == 'hull']
    if hs: PP.add_hulls(ob, hs)
    return ob

def _cob_y(z):
    """outer face of a cob wall at height z: battered from the footing to BAT_TOP"""
    return 0.0 if z >= BAT_TOP else BAT * (BAT_TOP - max(z, CF)) / (BAT_TOP - CF)

def cob_body(x0, x1, z0=CF, z1=CG, mat='bone'):
    """the cob between x0 and x1, from z0 to z1, its outer face following the batter"""
    pts = [(-0.30, z0), (_cob_y(z0), z0)]
    if z0 < BAT_TOP < z1: pts.append((0.0, BAT_TOP))
    pts += [(_cob_y(z1), z1), (-0.30, z1)]
    return ('ext', mat, pts, x0, x1, 3)

def cob_footing(x0, x1, seed):
    """the stone footing under cob: a sloped-top plinth of rubble (role rubble, so a stone style greys it), with a
    few big stones standing a little proud so it reads as laid stone, not a band"""
    rng = random.Random(seed)
    P = [('ext', 'stone', [(-0.30, 0.0), (BAT + 0.04, 0.0), (BAT + 0.04, CF - 0.10), (BAT, CF + 0.01), (-0.30, CF + 0.01)], x0, x1, 3)]
    x = x0 + rng.uniform(0.05, 0.4)
    while x < x1 - 0.45:
        w = rng.uniform(0.30, 0.55)
        h = rng.choice((0.16, 0.20, 0.24))
        P.append(('stone', (x, -0.20, 0.02), (min(x + w, x1 - 0.05), BAT + 0.07, 0.02 + h), None))
        x += w + rng.uniform(0.35, 0.9)
    return P

def cob_wall(x0, x1, seed, holes=(), top=CG):
    """a cob span x0..x1 with rectangular holes [(hx0, hx1, hz0, hz1)] cut through its body: split into strips at
    the holes' edges, each strip's body below and above the holes it crosses"""
    xs = sorted({x0, x1, *[v for h in holes for v in (h[0], h[1]) if x0 < v < x1]})
    P = []
    for a, b in zip(xs, xs[1:]):
        z = CF
        for hx0, hx1, hz0, hz1 in sorted((h for h in holes if h[0] <= a and h[1] >= b), key=lambda h: h[2]):
            if hz0 > z: P.append(cob_body(a, b, z, hz0))
            z = max(z, hz1)
        if z < top: P.append(cob_body(a, b, z, top))
    footing_gaps = [h for h in holes if h[2] < CF]
    fx = sorted({x0, x1, *[v for h in footing_gaps for v in (h[0], h[1])]})
    for a, b in zip(fx, fx[1:]):
        if not any(h[0] <= a and h[1] >= b for h in footing_gaps): P += cob_footing(a, b, seed + int(a * 10))
    return P

def cob_window(cx, ws, hw=0.40, ht=1.00, sill=True):
    """a small window in cob: glazing set 0.20 back (a deep reveal), an oak lintel 0.05 proud over it that runs
    0.22 into the wall either side, a slate sill. Four lights, a glazing bar each way."""
    wt = ws + ht
    P = [('wood', (cx - hw - 0.22, -0.32, wt - 0.02), (cx + hw + 0.22, 0.05, wt + 0.18), 'x'),                  # lintel
         ('ink', (cx - hw, -0.24, ws), (cx + hw, -0.22, wt), None),                                              # glass
         ('wood', (cx - hw, -0.20, ws), (cx + hw, -0.16, ws + 0.06), 'x'), ('wood', (cx - hw, -0.20, wt - 0.06), (cx + hw, -0.16, wt), 'x'),
         ('wood', (cx - hw, -0.20, ws), (cx - hw + 0.06, -0.16, wt), 'z'), ('wood', (cx + hw - 0.06, -0.20, ws), (cx + hw, -0.16, wt), 'z'),
         ('wood', (cx - 0.03, -0.20, ws), (cx + 0.03, -0.17, wt), 'z'), ('wood', (cx - hw, -0.20, ws + ht / 2 - 0.03), (cx + hw, -0.17, ws + ht / 2 + 0.03), 'x')]
    if sill: P.append(('stone.001', (cx - hw - 0.08, -0.30, ws - 0.08), (cx + hw + 0.08, 0.09, ws + 0.01), None))
    return P

def cob_door(side):
    """a door slice in cob, the door_2slice opening (1.43 x 2.60 at 0.15) so door_plank_* fit: an oak frame 0.04
    proud with a heavy lintel, a stone step, cob beside and over it. Built with its post at -X, as door_slice():
    that one is the right-hand slice seen from outside, mirrored for the left."""
    m = -1 if side == 'l' else 1
    X = (lambda x0, x1: (min(-x0, -x1), max(-x0, -x1))) if side == 'r' else (lambda x0, x1: (x0, x1))
    def b(mat, x0, y0, z0, x1, y1, z1, g=None):
        a0, a1 = X(x0, x1); return (mat, (a0, y0, z0), (a1, y1, z1), g)
    P = [b('wood', -0.30 if side != 'm' else -SL, -0.32, 2.75, SL, 0.06, 2.97, 'x'),     # lintel share
         b('stone.001', -0.28 if side != 'm' else -SL, -0.30, 0.0, SL, 0.30, 0.15)]       # step
    a0, a1 = X(-SL, SL)
    P.append(cob_body(a0, a1, 2.97, CG))
    if side != 'm':
        a0, a1 = X(-SL, -0.24)
        P += [cob_body(a0, a1, CF, 2.97)] + cob_footing(a0, a1, 77 if side == 'l' else 78)
        P += [b('wood', -0.25, -0.30, 0.15, -0.09, 0.06, 2.75, 'z')]                       # door post
    return P

def cob_corner(R=0.34, n=6, top=CG):
    """the outside corner (arms 1.25 along +X face and the -Y face... see CONVENTIONS "Origins"): the corner
    rounded on a radius R, the cob's batter and the footing following it round"""
    import math
    P = [cob_body(-1.25, -R, CF, top)] + cob_footing(-1.25, -R, 91)
    # arm B along -Y, outer face +X: build as arm A and swap (along, out) = (x, y) -> (y, x)
    def swap(p):
        if p[0] == 'ext':   # ext along x of a (y, z) section -> along y of an (x, z) section: rebuild as a box-ish hull
            _, mat, poly, x0, x1, g = p
            pts = [(yy, xx, zz) for xx in (x0, x1) for yy, zz in poly]
            return ('hull', mat, pts, g)
        return (p[0], (p[1][1], p[1][0], p[1][2]), (p[2][1], p[2][0], p[2][2]), p[3])
    P += [swap(p) for p in [cob_body(-1.25, -R, CF, top)] + cob_footing(-1.25, -R, 92)]
    # the round: rings about (-R, -R), out to R plus the batter at the foot
    cx = cy = -R
    def ring(r, z, inner=0.30):
        return [(cx + r * math.cos(math.radians(90 * i / n)), cy + r * math.sin(math.radians(90 * i / n)), z) for i in range(n + 1)] + [(cx, cy, z)]
    P.append(('hull', 'bone', ring(R + BAT, CF) + ring(R, BAT_TOP), 3))
    P.append(('hull', 'bone', ring(R, BAT_TOP) + ring(R, top), 3))
    P.append(('hull', 'stone', ring(R + BAT + 0.04, 0.0) + ring(R + BAT + 0.04, CF - 0.10) + ring(R + BAT, CF + 0.01), 3))
    return P

def sag_piece(ob, x0, x1, depth, z_lo, z_hi):
    """bend a roof strip so its ridge sags: vertices drop by depth * s(x) * t(z), s 0 at the
    run's ends (x0, x1 in the piece's frame; the run may be longer than the piece) and 1 at its middle, flat at both
    (a raised cosine, so no crease shows where it meets a straight strip), t from 0.35 at the eave (z_lo) to 1 at
    the ridge (z_hi). Build the strip from narrow slices (sliced()) so the bend is smooth."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    import math
    for v in bm.verts:
        u = min(1.0, max(0.0, (v.co.x - x0) / (x1 - x0)))
        s = (1 - math.cos(2 * math.pi * u)) / 2
        t = min(1.0, max(0.0, (v.co.z - z_lo) / (z_hi - z_lo)))
        v.co.z -= depth * s * (0.35 + 0.65 * t)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    return ob

LOW = 2.20              # the wall-top of a low range: an outshot, a byre, a privy; the lean-to's eave height
LT = LOW - 0.01

def low_door(cx, hw=0.45, top=1.95):
    """a low plank door in cob, its leaf built in (role door): 0.90 x 1.85 on a stone step, an oak frame and lintel"""
    return [('wood', (cx - hw - 0.14, -0.32, top), (cx + hw + 0.14, 0.05, top + 0.16), 'x'),
            ('wood', (cx - hw - 0.10, -0.30, 0.10), (cx - hw, 0.05, top), 'z'), ('wood', (cx + hw, -0.30, 0.10), (cx + hw + 0.10, 0.05, top), 'z'),
            ('stone.001', (cx - hw - 0.12, -0.30, 0.0), (cx + hw + 0.12, 0.22, 0.10), None),
            ('wood.001', (cx - hw, -0.18, 0.10), (cx + hw, -0.12, top), 'z'),
            ('wood.001', (cx - hw + 0.04, -0.12, 0.40), (cx + hw - 0.04, -0.08, 0.52), 'x'), ('wood.001', (cx - hw + 0.04, -0.12, top - 0.40), (cx + hw - 0.04, -0.08, top - 0.28), 'x'),
            ('steel', (cx + hw - 0.16, -0.12, 0.95), (cx + hw - 0.10, -0.06, 1.03), None)]

def mirror_y(parts):
    """the parts mirrored across y = 0 (front and back swapped); polygons keep their winding by reversal"""
    out = []
    for p in parts:
        k = p[0]
        if k == 'ext': out.append((k, p[1], [(-y, z) for y, z in reversed(p[2])]) + tuple(p[3:]))
        elif k == 'pxz': out.append((k, p[1], p[2], -p[4], -p[3]) + tuple(p[5:]))
        elif k == 'hull': out.append((k, p[1], [(x, -y, z) for x, y, z in p[2]], p[3]))
        elif k in ('beam_y',): out.append((k, p[1], (-p[2][0], p[2][1]), (-p[3][0], p[3][1]), p[4], p[5]))
        elif k in ('pxy', 'slab', 'beam'): raise ValueError('mirror_y: ' + k)
        else:
            m, lo, hi, gr = p
            out.append((m, (lo[0], -hi[1], lo[2]), (hi[0], -lo[1], hi[2]), gr))
    return out

def catslide_back(finish, x0, x1, span=5.0, reach=2.5):
    """a catslide's back slope, in the roof frame (origin on the ridge line on the wall-top plane, front +Y): the main
    40° slope down to the back wall line, then on at a flatter pitch over an outshot `reach` deep to an eave whose
    underside stands LIFT over a low wall (LOW). Two convex slabs meeting on a mitre, a thatch nose or a tile edge."""
    import math
    D2, tp, L = span / 2, TPR, ROOF_LIFT
    th = 0.40 if finish == 'thatch' else 0.16
    t2 = (HG - LOW) / reach                                   # the outshot's fall per unit: 1.10 / 2.5
    TS1, TS2 = th / math.cos(math.radians(PITCH)), th / math.cos(math.atan(t2))
    u = lambda a: L + (D2 - a) * tp if a <= D2 else L - (a - D2) * t2   # underside at a behind the ridge
    a_m = D2 + (TS1 - TS2) / (tp - t2)                         # where the two top surfaces cross (the mitre's top)
    top_m = u(a_m) + TS2
    ye = D2 + reach + 0.45
    P = [('ext', 'roof', [(0, u(0)), (0, u(0) + TS1), (-a_m, top_m), (-D2, u(D2))], x0, x1, None, (False, False))]
    if finish == 'thatch':
        P.append(('ext', 'roof', [(-D2, u(D2)), (-a_m, top_m), (-(ye - 0.20), u(ye - 0.20) + TS2), (-(ye + 0.10), u(ye) + TS2 * 0.55), (-(ye - 0.05), u(ye))], x0, x1, None, (False, False)))
    else:
        P.append(('ext', 'roof', [(-D2, u(D2)), (-a_m, top_m), (-ye, u(ye) + TS2), (-ye, u(ye))], x0, x1, None, (False, False)))
    return P, u, ye

BP = 0.45     # top of a weatherboarded wall's plinth
BC = 0.22     # one weatherboard course: its exposed face

def board_wall(x0, x1, holes=(), top=CG, seed=0):
    """weatherboards x0..x1 over a plinth: a back slab recessed 0.04, and in front of it courses BC tall with a gap
    of 0.03 between them, each lapped (its foot 0.05 proud, its top 0.02), so every course has a lit lip and a shadow
    under it. Holes [(hx0, hx1, hz0, hz1)] are cut out of slab and courses alike."""
    xs = sorted({x0, x1, *[v for h in holes for v in (h[0], h[1]) if x0 < v < x1]})
    P = []
    def span(a, b, z0, z1):
        if z1 - z0 < 0.01: return
        P.append(('wood.004', (a, -0.30, z0), (b, -0.03, z1), 'x'))
        z = BP
        while z < z1 - 0.02:
            c0, c1 = max(z, z0), min(z + BC - 0.03, z1)
            if c1 - c0 > 0.02: P.append(('ext', 'wood.004', [(-0.04, c0), (0.05, c0), (0.02, c1), (-0.04, c1)], a, b, 1))
            z += BC
    for a, b in zip(xs, xs[1:]):
        z = BP
        for hx0, hx1, hz0, hz1 in sorted((h for h in holes if h[0] <= a and h[1] >= b), key=lambda h: h[2]):
            span(a, b, z, hz0); z = max(z, hz1)
        span(a, b, z, top)
    gaps = [h for h in holes if h[2] < BP]
    fx = sorted({x0, x1, *[v for h in gaps for v in (h[0], h[1])]})
    for a, b in zip(fx, fx[1:]):
        if not any(h[0] <= a and h[1] >= b for h in gaps):
            P += [('stone.001', (a, -0.30, 0.0), (b, 0.08, BP - 0.06), None), ('stone.001', (a, -0.30, BP - 0.06), (b, 0.10, BP), None)]
    return P

def board_door(side):
    """a door slice in weatherboard, the door_2slice opening so door_plank_* fit: an oak casing 0.06 proud, a step;
    built with its post at -X (the right-hand slice seen from outside), as cob_door()"""
    X = (lambda x0, x1: (min(-x0, -x1), max(-x0, -x1))) if side == 'r' else (lambda x0, x1: (x0, x1))
    def b(mat, x0, y0, z0, x1, y1, z1, g=None):
        a0, a1 = X(x0, x1); return (mat, (a0, y0, z0), (a1, y1, z1), g)
    a0, a1 = X(-SL, SL)
    P = board_wall(a0, a1, holes=[(a0 - 0.01, a1 + 0.01, 0.0, 2.92)] if side == 'm' else [(*X(-0.24, SL), 0.0, 2.92)])
    P += [b('wood', -0.30 if side != 'm' else -SL, -0.32, 2.75, SL, 0.08, 2.92, 'x'), b('stone.001', -0.28 if side != 'm' else -SL, -0.30, 0.0, SL, 0.30, 0.15)]
    if side != 'm': P += [b('wood', -0.25, -0.30, 0.15, -0.09, 0.08, 2.75, 'z')]
    return P

def board_corner():
    """the outside corner: weatherboard arms 1.25 on both faces closed by two corner boards"""
    def swap(p):
        if p[0] == 'ext':
            _, mat, poly, x0, x1, gr = p
            return ('hull', mat, [(yy, xx, zz) for xx in (x0, x1) for yy, zz in poly], gr)
        return (p[0], (p[1][1], p[1][0], p[1][2]), (p[2][1], p[2][0], p[2][2]), 'y' if p[3] == 'x' else p[3])
    A = board_wall(-1.25, -0.06)
    P = A + [swap(p) for p in board_wall(-1.25, -0.06)]
    P += [('wood', (-0.20, -0.02, BP), (0.08, 0.08, CG), 'z'), ('wood', (-0.02, -0.20, BP), (0.08, 0.06, CG), 'z'),
          ('stone.001', (-0.30, -0.30, 0.0), (0.10, 0.10, BP), None)]
    return P

def sliced(parts, x0=-1.25, x1=1.25, n=10):
    """the parts cut into n slices across x, so a bend has vertices to move (open seams: the roof slabs have no caps)"""
    return [q for i in range(n) for q in clip_x(parts, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n)]

def cottage_pieces(roof, gable_chimney, rim, GR, rub_face, rub_body):
    P = []
    # ---- cob walls (request village_cottages): a whitewashed earth wall on a stone footing, its foot battered out,
    # no timber but the lintels and door frames. Same bay grid, holes and origins as the rubble set.
    P.append(_mk('wall_cob_a', cob_wall(-W, W, 1)))
    P.append(_mk('wall_cob_b', cob_wall(-W, W, 2)))
    P.append(_mk('wall_cob_half_a', cob_wall(-SL, SL, 3)))
    hw = 0.40
    P.append(_mk('wall_cob_window_a', cob_wall(-W, W, 4, holes=[(-hw, hw, 1.50, 2.50)]) + cob_window(0.0, 1.50)))
    # off-centre and a little lower: cottage windows sit where the room inside wanted them, not on the bay's axis
    P.append(_mk('wall_cob_window_b', cob_wall(-W, W, 5, holes=[(-0.35 - hw, -0.35 + hw, 1.35, 2.35)]) + cob_window(-0.35, 1.35)))
    # blocked up: the old window's lintel left in the wall, its hole filled with rubble a little behind the face, the
    # whitewash not carried over it
    bl = cob_wall(-W, W, 6, holes=[(-hw, hw, 1.42, 2.50)])
    bl += [('wood', (-hw - 0.22, -0.32, 2.48), (hw + 0.22, 0.05, 2.68), 'x'),
           ('stone', (-hw, -0.30, 1.42), (hw, -0.02, 2.50), None),
           ('stone', (-0.36, -0.10, 1.48), (0.02, 0.0, 1.70), None), ('stone', (0.06, -0.10, 1.74), (0.36, 0.0, 1.96), None),
           ('stone', (-0.34, -0.10, 2.02), (-0.04, 0.0, 2.20), None), ('stone', (0.0, -0.10, 2.24), (0.38, 0.0, 2.44), None)]
    P.append(_mk('wall_cob_blocked_a', bl))
    P.append(_mk('wall_cob_door_r', cob_door('l')))   # built post at -X: the right-hand slice seen from outside
    P.append(_mk('wall_cob_door_m', cob_door('m')))
    P.append(_mk('wall_cob_door_l', cob_door('r')))
    P.append(_mk('wall_corner_out_cob_a', cob_corner()))

    # ---- gables for a cottage roof: the thatch end with its plaster triangle and timbers swapped for a plain cob
    # triangle (gable_cob), as gable_rubble_s75_a is for a rubble house
    for span, tag in ((5.0, 's50'), (7.5, 's75')):
        _, tg, _ = roof(span, 1.25, finish='thatch')
        tg = [p for p in tg if p[0] not in ('wood', 'beam_y')]
        P.append(piece(f'gable_cob_{tag}_a', tg, u_off=END_U))

    # ---- a rubble gable for a 5.0 span (gable_rubble_s75_a's build): under tile or stone slate, and under thatch
    for fin, nm in (('tile', 'gable_rubble_s50_a'), ('thatch', 'gable_rubble_thatch_s50_a')):
        _, rg, _ = roof(5.0, 1.25, finish=fin)
        rg = [('ext', 'stone') + tuple(p[2:]) if p[:2] == ('ext', 'bone') else p for p in rg
              if not (p[0] in ('wood', 'beam_y') or (p[:2] == ('ext', 'wood') and abs(p[3] - 0.30) < 1e-6))]
        for sg in (-1, 1):
            rg += rim((GR, (-0.30, min(sg * 2.15, sg * 2.50), 0.0), (0.05, max(sg * 2.15, sg * 2.50), 0.22), None), 0, 0.0, (2, 0.0, 9))   # kneeler
            rg += rim((GR, (-0.30, min(sg * 0.85, sg * 1.45), 0.62), (0.04, max(sg * 0.85, sg * 1.45), 0.80), None), 0)      # through-stone
        rg += rim((GR, (-0.30, -0.30, 1.45), (0.04, 0.30, 1.63), None), 0)
        P.append(piece(nm, rg, u_off=END_U))

    # ---- a rubble window blocked up (wall_rubble_blocked_a): the granite lintel and sill left in the wall, the hole
    # filled with smaller stones a little behind the face
    rb = [rub_body(-W, -0.40), rub_body(0.40, W), rub_body(-0.40, 0.40, 0.0, 1.36), rub_body(-0.40, 0.40, 2.52, HG - 0.01)]
    rb += rub_face(-W, W, 1863, holes=[(-0.60, 0.60, 1.36, 2.80)])
    rb += rim((GR, (-0.56, -0.30, 1.36), (0.56, 0.08, 1.50), None)) + rim((GR, (-0.78, -0.30, 2.50), (0.78, 0.10, 2.80), None))
    rb += [('stone', (-0.40, -0.30, 1.50), (0.40, -0.04, 2.50), None)]
    for i, (a, b, z0, z1) in enumerate(((-0.36, -0.02, 1.56, 1.78), (0.04, 0.36, 1.60, 1.84), (-0.30, 0.10, 1.88, 2.08), (0.14, 0.36, 1.92, 2.16), (-0.36, -0.06, 2.18, 2.44), (0.0, 0.34, 2.24, 2.46))):
        rb.append(('stone', (a, -0.10, z0), (b, -0.01, z1), None))
    P.append(piece('wall_rubble_blocked_a', rb))

    # ---- gable-end chimney for a 5.0 span under thatch: the stack stands 0.9 clear of the thatch ridge (sparks)
    P.append(piece('chimney_gable_s50_a', gable_chimney(CH50T, 0.0)))

    # ---- a sagging ridge: two thatch strips that bend down to meet 0.24 low at their seam, the eave a third of that.
    # Put _sag_l then _sag_r in a run; the seams to their neighbours are straight.
    D = 0.24
    tstrip, _, _ = roof(5.0, 1.25, finish='thatch')
    zr = roof_apex(5.0, 'thatch') + 0.25
    # strips are placed turned 180° (the front slope toward the house front), which puts the piece's +X on the viewer's
    # left: so _l bends down toward its -X end and _r toward its +X end
    P.append(sag_piece(piece('roof_thatch40_s50_strip_sag_l', sliced(tstrip), u_off=1.25), -3.75, 1.25, D, 0.0, zr))
    P.append(sag_piece(piece('roof_thatch40_s50_strip_sag_r', sliced(tstrip), u_off=3.75), -1.25, 3.75, D, 0.0, zr))
    # ---- low walls (LOW = 2.20): an outshot under a catslide or a lean-to, a byre, a privy. The cob set at a lower
    # wall-top, with a low plank door and a small window
    P.append(_mk('wall_low_cob_a', cob_wall(-W, W, 11, top=LT)))
    P.append(_mk('wall_low_cob_half_a', cob_wall(-SL, SL, 12, top=LT)))
    P.append(_mk('wall_low_cob_window_a', cob_wall(-W, W, 13, holes=[(-0.30, 0.30, 1.10, 1.80)], top=LT) + cob_window(0.0, 1.10, 0.30, 0.70)))
    P.append(_mk('wall_low_cob_door_a', cob_wall(-W, W, 14, holes=[(-0.55, 0.55, 0.0, 2.11)], top=LT) + low_door(0.0)))
    P.append(_mk('wall_corner_out_low_cob_a', cob_corner(top=LT)))

    # ---- catslide: the main roof's back slope carried on, flatter (24°), over a 2.5 outshot of low walls. A strip,
    # and an end each side (seen from the front) with the gable's plaster triangle and a plaster cheek over the
    # outshot's low end wall. Strips are placed turned 180° like every strip; end_l at the left end (turned 180°),
    # end_r at the right (turned 0), so each end is built with its catslide where that turn puts the back.
    for fin, fam in (('thatch', 'thatch40'), ('tile', 'gable40')):
        st, ge, _ = roof(5.0, 1.25, finish=fin)
        back = lambda p: p[0] in ('ext',) and max(q[0] for q in p[2]) <= 0.001     # the back slope's slab, eave course and tails
        cb, u, ye = catslide_back(fin, -1.25, 1.25)
        P.append(piece(f'roof_{fam}_s50_catslide_strip', [p for p in st if not back(p)] + cb))
        GV = 0.40 if fin == 'thatch' else 0.30
        ge = [p for p in ge if p[0] not in ('wood', 'beam_y') and not back(p)]
        ge = [p for p in ge if not (p[:2] == ('ext', 'wood') and min(q[0] for q in p[2]) < -0.001)]   # the back barge board
        cbe, _, _ = catslide_back(fin, -1.25, GV)
        cheek = [('ext', 'bone', [(-2.5, LOW - HG - 0.02), (-5.0, LOW - HG - 0.02), (-5.0, u(5.0) - 0.02), (-2.5, u(2.5) - 0.02)], -0.30, 0.0, 0)]
        built = ge + cbe + cheek            # catslide on -Y: turned 180° that is the back, so this is the left end
        P.append(piece(f'roof_{fam}_s50_catslide_end_l', built, u_off=END_U))
        P.append(piece(f'roof_{fam}_s50_catslide_end_r', mirror_y(built), u_off=END_U))
    P += home_pieces(roof)
    return P

CH50T = round(wall_top(1) + roof_apex(5.0, 'thatch') + 0.90, 3)

def cottage_meta(META):
    OUTD = [0, 0, -1]
    COB = ('cob: a whitewashed earth wall (role plaster, so a style or a swatch tints it) on a stone footing (role rubble), '
           'its foot battered 0.05 out, no timber but lintels and door frames')
    base = lambda **k: {'size': [2.5, HG], 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', **k}
    wb = [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUTD}]   # where the wall_base attachments expect it (the plinth cap's), clear of the footing
    META['holes'].setdefault('window_small', {'width': 0.8, 'height': 1.0, 'sill': 1.5})
    META['pieces'].update({
        'wall_cob_a': base(slot='wall_bay', hole=None, note=COB + '; replaces frame + infill + plinth', decor=wb),
        'wall_cob_b': base(slot='wall_bay', variant_of='wall_cob_a', hole=None, note='as wall_cob_a with other footing stones', decor=wb),
        'wall_cob_half_a': {**base(slot='wall_bay', variant_of='wall_cob_a', hole=None, decor=wb), 'size': [1.25, HG], 'origin': 'half-bay bottom centre, outer face',
            'note': 'half a cob bay (1.25): a doorway centred in a 5.0 end wall, or the full-height wall beside a catslide outshot'},
        'wall_cob_window_a': base(slot='wall_bay', variant_of='wall_cob_a', hole='window_small', note='a small window 0.80 x 1.00 at sill 1.50, glazing 0.20 back, an oak lintel and a slate sill; glazing built in',
            decor=[{'name': 'under_window', 'at': g(0, 0.09, 1.50), 'facing': OUTD}] + wb),
        'wall_cob_window_b': base(slot='wall_bay', variant_of='wall_cob_a', hole='window_small', note='as wall_cob_window_a, 0.35 right of the bay centre seen from outside and 0.15 lower (sill 1.35): mix with _a so windows don\'t line up',
            decor=[{'name': 'under_window', 'at': g(-0.35, 0.09, 1.35), 'facing': OUTD}] + wb),
        'wall_rubble_blocked_a': {'slot': 'wall_bay', 'variant_of': 'wall_rubble_a', 'size': [2.5, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
            'note': 'a rubble window blocked up: its granite lintel and sill left in the wall, the hole filled with smaller stones a little behind the face',
            'decor': [{'name': 'wall_base', 'at': g(0, 0.05, 0.30), 'facing': OUTD}]},
        'wall_cob_blocked_a': base(slot='wall_bay', variant_of='wall_cob_a', hole=None, note='a window blocked up: its lintel still in the wall, the hole filled with rubble a little behind the whitewash', decor=wb),
        'wall_cob_door_l': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['right'], 'pair': 'wall_cob_door_r', 'origin': 'slice bottom centre, outer face',
            'note': 'left as seen from outside; the door_2slice opening (1.43 x 2.60 at 0.15), so door_plank_l fits; an oak post and lintel, a stone step',
            'decor': [{'name': 'beside_door', 'at': g(0.40, 0.30, 0.0), 'facing': OUTD}, {'name': 'over_door_lamp', 'at': g(0.40, 0.06, 2.60), 'facing': OUTD}]},
        'wall_cob_door_m': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left', 'right'], 'repeat': True, 'origin': 'slice bottom centre, outer face', 'note': 'widens a cob door by 1.25; door_plank_m fits'},
        'wall_cob_door_r': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left'], 'pair': 'wall_cob_door_l', 'origin': 'slice bottom centre, outer face', 'note': 'right as seen from outside; door_plank_r fits',
            'decor': [{'name': 'beside_door', 'at': g(-0.40, 0.30, 0.0), 'facing': OUTD}, {'name': 'over_door_lamp', 'at': g(-0.40, 0.06, 2.60), 'facing': OUTD}]},
        'wall_corner_out_cob_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, HG], 'origin': 'outer corner of the footprint, ground', 'outward': [[1, 0, 0], [0, 0, -1]],
            'note': 'cob arms 1.25, the corner rounded on a 0.34 radius, the batter and footing carried round it',
            'decor': [{'name': 'corner_base', 'at': g(0.20, 0.20, 0.0), 'facing': [0.707, 0, -0.707]}]},
        'chimney_gable_s50_a': {'slot': 'chimney', 'size': [1.8, round(CH50T + 0.36, 2)], 'origin': 'end wall outer face at ground, centred', 'fits': 'roof_thatch40_s50_end',
            'note': 'an outside stack against a cottage\'s end wall, its cap 0.90 over a 5.0 thatch ridge (sparks); fits the tile s50 end too, standing a little taller'},
    })
    for nm, fin in (('gable_rubble_s50_a', 'tile'), ('gable_rubble_thatch_s50_a', 'thatch')):
        fam = 'gable40' if fin == 'tile' else 'thatch40'
        META['pieces'][nm] = {'slot': 'roof_gable', 'pitch': PITCH, 'span': 5.0, 'finish': fin, 'size': [1.55 if fin == 'tile' else 1.65, 5.0], 'apex': round(roof_apex(5.0, fin), 3),
            'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'replaces': f'roof_{fam}_s50_end', 'covers_inward': 1.25,
            'note': f'roof_{fam}_s50_end with a rubble gable triangle (role rubble) in place of the plaster and timbers, granite kneelers and through-stones: the gable of a rubble cottage'}
    for tag, span in (('s50', 5.0), ('s75', 7.5)):
        META['pieces'][f'gable_cob_{tag}_a'] = {'slot': 'roof_gable', 'pitch': PITCH, 'span': span, 'finish': 'thatch', 'size': [1.65, span], 'apex': round(roof_apex(span, 'thatch'), 3),
            'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'replaces': f'roof_thatch40_{tag}_end', 'covers_inward': 1.25,
            'note': f'roof_thatch40_{tag}_end with a plain plaster triangle and no timbers: the gable of a cob or whitewashed cottage'}
    TH = {'pitch': PITCH, 'span': 5.0, 'finish': 'thatch', 'thickness': 0.40, 'apex': round(roof_apex(5.0, 'thatch'), 3)}
    for sd, other in (('l', 'r'), ('r', 'l')):
        META['pieces'][f'roof_thatch40_s50_strip_sag_{sd}'] = {'slot': 'roof', 'variant_of': 'roof_thatch40_s50_strip', 'size': [2.5, 5.0], **TH, 'origin': 'ridge line on the wall-top plane',
            'open': ['left', 'right'], 'sag': 0.24, 'pair': f'roof_thatch40_s50_strip_sag_{other}',
            'note': 'an old roof\'s ridge sagging: _l then _r (left to right seen from the front) bend down to meet 0.24 low at their seam, the eave about a third of that; '
                    'their outer seams are straight, so they sit between any strips'}

def cottage_meta_low(META):
    OUTD = [0, 0, -1]
    LOWN = 'cob at the low wall-top (2.20): an outshot under a catslide or a lean-to, a byre, a privy'
    wb = [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUTD}]   # where the wall_base attachments expect it (the plinth cap's), clear of the footing
    META['holes'].setdefault('door_low', {'width': 0.9, 'height': 1.85, 'sill': 0.10, 'note': 'a low plank door, its leaf built in'})
    META['holes'].setdefault('window_low', {'width': 0.6, 'height': 0.7, 'sill': 1.10, 'note': 'glazing built in, 0.20 back'})
    META['storeys']['low'] = LOW
    META['pieces'].update({
        'wall_low_cob_a': {'slot': 'wall_bay', 'size': [2.5, LOW], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'wall_top': LOW, 'note': LOWN, 'decor': wb},
        'wall_low_cob_half_a': {'slot': 'wall_bay', 'variant_of': 'wall_low_cob_a', 'size': [1.25, LOW], 'hole': None, 'open': ['left', 'right'], 'origin': 'half-bay bottom centre, outer face', 'wall_top': LOW,
            'note': LOWN + '; half a bay', 'decor': wb},
        'wall_low_cob_window_a': {'slot': 'wall_bay', 'variant_of': 'wall_low_cob_a', 'size': [2.5, LOW], 'hole': 'window_low', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'wall_top': LOW,
            'note': LOWN + '; a small window 0.60 x 0.70 at sill 1.10 under an oak lintel', 'decor': [{'name': 'under_window', 'at': g(0, 0.09, 1.10), 'facing': OUTD}] + wb},
        'wall_low_cob_door_a': {'slot': 'wall_bay', 'variant_of': 'wall_low_cob_a', 'size': [2.5, LOW], 'hole': 'door_low', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'wall_top': LOW,
            'note': LOWN + '; a low plank door 0.90 x 1.85 (leaf built in) in an oak frame, on a stone step',
            'decor': [{'name': 'beside_door', 'at': g(0.80, 0.30, 0.0), 'facing': OUTD}, {'name': 'beside_door', 'at': g(-0.80, 0.30, 0.0), 'facing': OUTD}]},
        'wall_corner_out_low_cob_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, LOW], 'origin': 'outer corner of the footprint, ground', 'outward': [[1, 0, 0], [0, 0, -1]], 'wall_top': LOW,
            'note': 'wall_corner_out_cob_a at the low wall-top', 'decor': [{'name': 'corner_base', 'at': g(0.20, 0.20, 0.0), 'facing': [0.707, 0, -0.707]}]},
    })
    import math
    t2 = (HG - LOW) / 2.5
    for fin, fam in (('thatch', 'thatch40'), ('tile', 'gable40')):
        C = {'pitch': PITCH, 'span': 5.0, 'finish': fin, 'shape': 'catslide', 'reach': 2.5, 'pitch_out': round(math.degrees(math.atan(t2)), 1), 'apex': round(roof_apex(5.0, fin), 3)}
        META['pieces'].update({
            f'roof_{fam}_s50_catslide_strip': {'slot': 'roof', 'size': [2.5, 7.5], **C, 'origin': 'ridge line on the wall-top plane (front wall outer face at +2.5, the outshot\'s back wall at -5.0)', 'open': ['left', 'right'],
                'note': f'a 5.0 span whose back slope carries on past the back wall, at {C["pitch_out"]}°, over an outshot 2.5 deep of low walls (wall_low_*, 2.20): '
                        f'the cottage\'s back kitchen or dairy under the main roof. Ends: roof_{fam}_s50_catslide_end_l / _r'},
            f'roof_{fam}_s50_catslide_end_l': {'slot': 'roof_gable', 'size': [1.65, 7.5], **C, 'side': 'l', 'origin': 'end wall outer face plane at the ridge line, wall-top height; placed turned 180° at the left end seen from the front',
                'open': ['inward'], 'covers_inward': 1.25, 'note': 'the left end of a catslide: the gable\'s plaster triangle (no timbers) and a plaster cheek over the outshot\'s low end wall'},
            f'roof_{fam}_s50_catslide_end_r': {'slot': 'roof_gable', 'size': [1.65, 7.5], **C, 'side': 'r', 'origin': 'end wall outer face plane at the ridge line, wall-top height; placed unturned at the right end',
                'open': ['inward'], 'covers_inward': 1.25, 'note': f'roof_{fam}_s50_catslide_end_l mirrored front to back'},
        })


def home_pieces(roof):
    """what makes a cottage homely, and its loft: a porch with benches, a bread oven, an eyebrow dormer, lit glass"""
    import math
    P = []
    # ---- porch with benches (porch_bench_a): over a door, rubble dwarf walls each side with a plank bench inside along
    # each, oak posts on the walls carrying a small 40° gabled roof (role roof, so a thatched style thatches it) whose
    # ridge runs back into the main roof. A stone floor; the front is open.
    D, HW, E = 1.60, 1.05, 2.25                        # reach, half width to the dwarf walls' outer faces, eave
    rt = lambda x: E + (HW + 0.25 - abs(x)) * TPR      # roof underside at x
    TSr = 0.22 / math.cos(math.radians(PITCH))
    pb = [('stone.001', (-HW, 0.0, 0.0), (HW, D, 0.12), None)]
    for sg in (-1, 1):
        a, b = sorted((sg * HW, sg * (HW - 0.25)))
        pb += [('stone', (a, 0.0, 0.12), (b, D, 0.95), None),                                   # dwarf wall
               ('stone.001', (a - 0.03, 0.0, 0.95), (b + 0.03, D + 0.03, 1.03), None),          # its capping
               ('wood', (sg * HW - (0.20 if sg > 0 else 0.0), D - 0.20, 1.03), (sg * HW + (0.0 if sg > 0 else 0.20), D, E), 'z'),   # front post
               ('wood', (sg * HW - (0.20 if sg > 0 else 0.0), 0.0, 1.03), (sg * HW + (0.0 if sg > 0 else 0.20), 0.18, E), 'z'),     # back post, on the wall
               ('wood', (sg * HW - (0.20 if sg > 0 else 0.0), 0.0, E - 0.16), (sg * HW + (0.0 if sg > 0 else 0.20), D, E), 'y')]    # wall plate
        c, d = sorted((sg * (HW - 0.25), sg * (HW - 0.62)))
        pb += [('wood.001', (c, 0.10, 0.46), (d, D - 0.10, 0.53), 'y'),                        # bench seat
               ('wood', (c + 0.06, 0.22, 0.12), (d - 0.06, 0.30, 0.46), 'z'), ('wood', (c + 0.06, D - 0.30, 0.12), (d - 0.06, D - 0.22, 0.46), 'z')]
    pb += [('wood', (-HW, D - 0.20, E - 0.18), (HW, D, E), 'x'),                                  # tie beam over the front
           ('pxz', 'wood', [(-HW + 0.05, E), (HW - 0.05, E), (0, rt(0) - 0.04)], D - 0.12, D - 0.04, 1),   # boarded front gable
           ('pxz', 'roof', [(-HW - 0.25, rt(HW + 0.25)), (0, rt(0)), (0, rt(0) + TSr), (-HW - 0.25, rt(HW + 0.25) + TSr)], -0.40, D + 0.25, 4),
           ('pxz', 'roof', [(HW + 0.25, rt(HW + 0.25)), (HW + 0.25, rt(HW + 0.25) + TSr), (0, rt(0) + TSr), (0, rt(0))], -0.40, D + 0.25, 4),
           ('roof', (-0.10, -0.40, rt(0) + TSr - 0.06), (0.10, D + 0.27, rt(0) + TSr + 0.08), None)]          # ridge
    for sg in (-1, 1):   # barge boards on the front gable
        pb.append(('pxz', 'wood', [(0, rt(0) - 0.06), (sg * (HW + 0.27), rt(HW + 0.27) - 0.06), (sg * (HW + 0.27), rt(HW + 0.27) + TSr + 0.05), (0, rt(0) + TSr + 0.05)][::sg], D + 0.25, D + 0.31, 1))
    P.append(piece('porch_bench_a', pb))

    # ---- bread oven (oven_bread_a): the cob dome of a bake oven bulging out of a gable end beside the hearth, on a
    # rubble base, under its own small lean-to roof (role roof). Origin: the wall's outer face at ground, centred.
    ob = [('stone', (-0.62, 0.0, 0.0), (0.62, 1.15, 0.70), None), ('stone.001', (-0.66, 0.0, 0.70), (0.66, 1.19, 0.78), None)]
    dome = []
    for i in range(9):
        a = math.radians(180 * i / 8)
        for k in range(5):
            b = math.radians(90 * k / 4)
            dome.append((0.56 * math.cos(a) * math.cos(b), 0.98 * math.sin(a) * math.cos(b), 0.78 + 0.62 * math.sin(b)))
    ob.append(('hull', 'bone', dome + [(-0.56, -0.05, 0.78), (0.56, -0.05, 0.78), (0, -0.05, 1.40)], 3))
    rz0, rz1, rr = 1.95, 1.48, 1.35   # the lean-to over it: from the wall down to its eave, reaching rr out
    TSo = 0.16 / math.cos(math.atan((rz0 - rz1) / rr))
    ob += [('ext', 'roof', [(-0.05, rz0), (rr, rz1), (rr, rz1 + TSo), (-0.05, rz0 + TSo)], -0.76, 0.76, None),
           ('ext', 'roof', [(-0.05, rz0 + TSo - 0.02), (0.25, rz0 + TSo - 0.02), (0.25, rz0 + TSo + 0.08), (-0.05, rz0 + TSo + 0.08)], -0.76, 0.76, 0),   # flashing
           ('wood', (-0.70, rr - 0.12, 0.78), (-0.58, rr - 0.02, rz1 + 0.02), 'z'), ('wood', (0.58, rr - 0.12, 0.78), (0.70, rr - 0.02, rz1 + 0.02), 'z'),   # posts
           ('ink', (-0.20, 0.96, 0.92), (0.20, 1.00, 1.14), None)]                    # a soot-dark vent in the dome's face
    P.append(_mk('oven_bread_a', ob))

    # ---- eyebrow dormer (dormer_eyebrow_s50_a): a loft window in a thatched 5.0 roof, the thatch lifted over it in a
    # smooth eyebrow and run level back into the roof, so the cottage is a storey and a half. Slices across x, each
    # a hull of its two edges, so the brow curves. Origin as dormer_gable_a (the roof wall line: host wall outer face
    # at the wall-top height, dormer centre); into the roof is -Y.
    T = 0.40 / math.cos(math.radians(PITCH))
    Rt = lambda d: ROOF_LIFT + d * TPR + T                       # the host thatch's top at d inside the wall line
    WH, B, yf, yw = 2.00, 1.35, -0.15, -0.35                       # half width, brow height, hood front, window face
    zt = lambda x: Rt(-yf) + B * max(0.0, math.cos(math.pi * x / (2 * WH))) ** 1.5 + 0.02   # a low round brow, flaring into the roof
    db = lambda z: (z - ROOF_LIFT - T) / TPR                       # where the roof top reaches height z, inside the wall line
    ed = []
    n = 20
    for i in range(n):
        x0, x1 = -WH + 2 * WH * i / n, -WH + 2 * WH * (i + 1) / n
        pts = []
        for x in (x0, x1):
            z = zt(x); yb = -(db(z) + 0.05)
            if abs((x0 + x1) / 2) < 0.40:      # over the window: a hood slab; solid behind the window face (below)
                pts.append([(x, yf + 0.10, z - T * 0.45), (x, yf, z), (x, yw, z), (x, yw, z - T), (x, yf, z - T)])
            else:
                pts.append([(x, yf + 0.10, z - T * 0.45), (x, yf, z), (x, yb, z), (x, yb, Rt(-yb) - 0.02), (x, yf, Rt(-yf) - 0.02)])
        ed.append(('hull', 'roof', [q for pp in pts for q in pp], 4))
        if abs((x0 + x1) / 2) < 0.40:
            back = [(x, -(db(zt(x)) + 0.05)) for x in (x0, x1)]
            ed.append(('hull', 'roof', [(x, yw, zt(x)) for x in (x0, x1)] + [(x, yb, zt(x)) for x, yb in back]
                       + [(x, yb, Rt(-yb) - 0.02) for x, yb in back] + [(x, yw, Rt(-yw) - 0.02) for x in (x0, x1)], 4))
    zs, zh = Rt(-yw) + 0.06, zt(0.40) - T - 0.02                    # sill, head
    ed += [('bone', (-0.40, yw - 0.30, Rt(-yw) - 0.30), (0.40, yw, zh + 0.30), None),               # the front wall, into the hood
           ('ink', (-0.28, yw - 0.18, zs), (0.28, yw - 0.16, zh), None),                             # glass
           ('wood', (-0.34, yw - 0.16, zs - 0.06), (0.34, yw + 0.05, zs), 'x'),                      # sill
           ('wood', (-0.34, yw - 0.16, zs), (-0.28, yw - 0.12, zh), 'z'), ('wood', (0.28, yw - 0.16, zs), (0.34, yw - 0.12, zh), 'z'),
           ('wood', (-0.03, yw - 0.16, zs), (0.03, yw - 0.13, zh), 'z'), ('wood', (-0.28, yw - 0.16, zh - 0.06), (0.28, yw - 0.12, zh), 'x')]
    P.append(_mk('dormer_eyebrow_s50_a', ed))

    # ---- lit glass for the built-in windows (window_small_lit_a, window_low_lit_a): a warm pane set just in front
    # of the dark glass, placed at the hole's bottom centre for dusk (the builders swap it in, as window_grid_lit_a)
    # ---- cruck gable (gable_cruck_s50_a): the cruck frame of an old longhouse showing on its cob end wall: two curved
    # oak blades from the ground near the corners up to meet under the ridge, a tie beam at the wall-top and a collar.
    # An overlay 0.12 proud of the wall face; origin the end wall's outer face at ground, centred (as a gable stack).
    blade = [(2.02, 0.0), (2.10, 1.0), (2.06, 2.0), (1.86, 2.9), (1.48, 3.75), (0.98, 4.5), (0.45, 5.08), (0.0, 5.42)]
    cr = []
    for sg in (-1, 1):
        for (x0, z0), (x1, z1) in zip(blade, blade[1:]):
            cr.append(PP.rod('wood', (sg * x0, z0), (sg * x1, z1), 0.26, (0.0, 0.12)))
        cr.append(('stone', (sg * 2.02 - 0.20, -0.02, 0.0), (sg * 2.02 + 0.20, 0.16, 0.30), None))      # the padstone it stands on
    cr += [('wood', (-2.12, 0.0, HG - 0.30), (2.12, 0.14, HG - 0.08), 'x'),                                # tie beam
           ('wood', (-1.30, 0.0, 4.22), (1.30, 0.12, 4.40), 'x'),                                          # collar
           ('wood', (-0.07, 0.0, HG - 0.08), (0.07, 0.10, 4.22), 'z')]                                     # a short post between them
    P.append(_mk('gable_cruck_s50_a', cr))

    # ---- weatherboarded walls (wall_board_*): lapped horizontal boards (wood.004, the timber drawing, painted by a
    # colourway: tarred, white, weathered) on a plinth, oak casings, the same holes and slices as the cob set
    P.append(_mk('wall_board_a', board_wall(-W, W)))
    P.append(_mk('wall_board_half_a', board_wall(-SL, SL)))
    P.append(_mk('wall_board_window_a', board_wall(-W, W, holes=[(-0.40, 0.40, 1.42, 2.50)]) + cob_window(0.0, 1.50)
                 + [('wood', (-0.50, -0.30, 1.42), (-0.40, 0.08, 2.50), 'z'), ('wood', (0.40, -0.30, 1.42), (0.50, 0.08, 2.50), 'z')]))
    P.append(_mk('wall_board_door_r', board_door('l')))
    P.append(_mk('wall_board_door_m', board_door('m')))
    P.append(_mk('wall_board_door_l', board_door('r')))
    P.append(_mk('wall_corner_out_board_a', board_corner()))
    # its gables: the end's plaster triangle and timbers swapped for weatherboard courses on a back slab
    for fin, nm in (('tile', 'gable_board_s50_a'), ('thatch', 'gable_board_thatch_s50_a')):
        _, gb, _ = roof(5.0, 1.25, finish=fin)
        gb = [p for p in gb if p[0] not in ('wood', 'beam_y') and p[:2] != ('ext', 'bone')]
        apex = ROOF_LIFT + 2.5 * TPR
        hw = lambda z: 2.5 if z <= ROOF_LIFT else 2.5 * (apex - z) / (apex - ROOF_LIFT)
        gb.append(('ext', 'wood.004', [(-2.5, 0.0), (2.5, 0.0), (2.5, ROOF_LIFT), (0.0, apex), (-2.5, ROOF_LIFT)], -0.30, -0.04, 0))
        z = 0.0
        while z < apex - 0.15:
            z1 = min(z + BC - 0.03, apex - 0.05)
            gb.append(('ext', 'wood.004', [(-hw(z), z), (hw(z), z), (hw(z1), z1), (-hw(z1), z1)], -0.04, 0.03, 1))
            z += BC
        P.append(piece(nm, [p for p in gb if p], u_off=END_U))

    P.append(piece('window_small_lit_a', [('glow', (-0.40, -0.219, 0.0), (0.40, -0.215, 1.00), None)]))
    P.append(piece('window_low_lit_a', [('glow', (-0.30, -0.219, 0.0), (0.30, -0.215, 0.70), None)]))
    return P

def cottage_meta_home(META):
    OUTD = [0, 0, -1]
    BOARD = 'weatherboard: lapped horizontal boards (wood.004, the timber drawing; colourways tarred, white, weathered) on a plinth (role plinth)'
    META['pieces'].update({
        'porch_bench_a': {'slot': 'extension', 'size': [2.6, 3.4], 'reach': 1.85, 'origin': 'wall outer face at ground, centred on the door', 'fits': 'door_2slice',
            'note': 'a cottage porch: rubble dwarf walls each side with a plank bench inside along each, oak posts and a boarded front gable, a small 40° roof (role roof) '
                    'whose ridge runs back into the main roof'},
        'oven_bread_a': {'slot': 'extension', 'size': [1.52, 2.1], 'reach': 1.35, 'origin': 'wall outer face at ground, centred',
            'note': 'a bake oven\'s cob dome bulging from a gable end (put it beside a gable stack), on a rubble base, under a small lean-to roof (role roof) on two posts'},
        'dormer_eyebrow_s50_a': {'slot': 'roof_extension', 'size': [4.0, 2.4], 'reach_in': 2.2, 'origin': 'roof wall line: host wall outer face at the wall-top height, dormer centre',
            'fits': 'roof_thatch40_s50_strip', 'finish': 'thatch',
            'note': 'a loft window under an eyebrow of thatch lifted 1.35 over the roof and run level back into it: a cottage of a storey and a half. Centre it on a strip; the strip needs no cut',
            'decor': [{'name': 'under_window', 'at': g(0, -0.35, round(ROOF_LIFT + 0.35 * TPR + 0.40 / math.cos(math.radians(PITCH)) + 0.06, 3)), 'facing': OUTD}]},
        'gable_cruck_s50_a': {'slot': 'gable_frame', 'span': 5.0, 'size': [4.66, 5.54], 'origin': 'end wall outer face at ground, centred (as a gable stack)', 'fits': 'gable_cob_s50_a',
            'note': 'a cruck frame showing on a 5.0 end wall: two curved oak blades (role timber) on padstones near the corners, meeting under the ridge, a tie beam at the wall-top '
                    'and a collar; 0.12 proud of the wall and the plain gable over it (gable_cob_s50_a). The end of an old longhouse or cruck cottage'},
        'wall_board_a': {'slot': 'wall_bay', 'size': [2.5, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face', 'note': BOARD + '; replaces frame + infill + plinth',
            'decor': [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUTD}]},
        'wall_board_half_a': {'slot': 'wall_bay', 'variant_of': 'wall_board_a', 'size': [1.25, HG], 'hole': None, 'open': ['left', 'right'], 'origin': 'half-bay bottom centre, outer face', 'note': BOARD + '; half a bay',
            'decor': [{'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUTD}]},
        'wall_board_window_a': {'slot': 'wall_bay', 'variant_of': 'wall_board_a', 'size': [2.5, HG], 'hole': 'window_small', 'open': ['left', 'right'], 'origin': 'bay bottom centre, outer face',
            'note': BOARD + '; a small window 0.80 x 1.00 at sill 1.50 in an oak casing, glazing built in',
            'decor': [{'name': 'under_window', 'at': g(0, 0.09, 1.50), 'facing': OUTD}, {'name': 'wall_base', 'at': g(0, 0.26, 0.48), 'facing': OUTD}]},
        'wall_board_door_l': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['right'], 'pair': 'wall_board_door_r', 'origin': 'slice bottom centre, outer face',
            'note': 'left as seen from outside; the door_2slice opening, so door_plank_l fits', 'decor': [{'name': 'beside_door', 'at': g(0.40, 0.30, 0.0), 'facing': OUTD}, {'name': 'over_door_lamp', 'at': g(0.40, 0.08, 2.60), 'facing': OUTD}]},
        'wall_board_door_m': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left', 'right'], 'repeat': True, 'origin': 'slice bottom centre, outer face', 'note': 'widens a weatherboard door by 1.25'},
        'wall_board_door_r': {'slot': 'wall_slice', 'size': [1.25, HG], 'open': ['left'], 'pair': 'wall_board_door_l', 'origin': 'slice bottom centre, outer face', 'note': 'right as seen from outside',
            'decor': [{'name': 'beside_door', 'at': g(-0.40, 0.30, 0.0), 'facing': OUTD}, {'name': 'over_door_lamp', 'at': g(-0.40, 0.08, 2.60), 'facing': OUTD}]},
        'wall_corner_out_board_a': {'slot': 'corner_outside', 'size': [1.25, 1.25, HG], 'origin': 'outer corner of the footprint, ground', 'outward': [[1, 0, 0], [0, 0, -1]],
            'note': 'weatherboard arms 1.25 closed by two oak corner boards', 'decor': [{'name': 'corner_base', 'at': g(0.20, 0.20, 0.0), 'facing': [0.707, 0, -0.707]}]},
        'gable_board_s50_a': {'slot': 'roof_gable', 'pitch': PITCH, 'span': 5.0, 'finish': 'tile', 'size': [1.55, 5.0], 'apex': round(roof_apex(5.0), 3), 'replaces': 'roof_gable40_s50_end', 'covers_inward': 1.25,
            'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'note': 'roof_gable40_s50_end with a weatherboarded gable (wood.004, as the wall_board_* set) in place of plaster and timbers'},
        'gable_board_thatch_s50_a': {'slot': 'roof_gable', 'pitch': PITCH, 'span': 5.0, 'finish': 'thatch', 'size': [1.65, 5.0], 'apex': round(roof_apex(5.0, 'thatch'), 3), 'replaces': 'roof_thatch40_s50_end', 'covers_inward': 1.25,
            'origin': 'end wall outer face plane at the ridge line, wall-top height (as the gable end)', 'note': 'roof_thatch40_s50_end with a weatherboarded gable'},
        'window_small_lit_a': {'slot': 'insert', 'fits': 'window_small', 'origin': 'hole bottom centre', 'note': 'a lit pane for the built-in glazing of window_small walls (wall_cob_window_*, wall_rubble_window_a), for dusk'},
        'window_low_lit_a': {'slot': 'insert', 'fits': 'window_low', 'origin': 'hole bottom centre', 'note': 'a lit pane for wall_low_cob_window_a, for dusk'},
    })
