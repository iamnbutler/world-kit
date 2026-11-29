# Houses in the town wall, and the wall on a slope, run by build.py with its helpers in scope (exec'd, so it shares
# build.py's names).
#
# A house built into the wall's line (a Wiekhaus) has the wall's masonry for its ground storey: townwall_house_base_*
# slices take the wall's slots under it, and its timber storeys stand on them jettied out over the outer face on struts.
# The spans either side stop short of the jetty (townwall_span_house_end_*). Footings carry the wall's face down a
# level's edge, so a town on a terrace has its wall standing on the drop, and step spans take the wall up a slope.
#
# Everything keeps the town wall's section (1.60 thick, the walk at 4.20, merlons on a 1.25 rhythm), so these mix
# with townwall_span_* and take its towers, corners, stairs and hoardings.

HG = STOREY_GROUND
WH_F, WH_D, WH_B = STY['t1']['face'], DRESS, BASE
WH_SKIN = -0.50       # the outer skin built round the openings; the core behind it stays one box

def wh_skin(x0, x1, z0, z1, holes, y0=WH_SKIN):
    """The wall's outer skin from x0 to x1, z0 to z1, built in 0.125 columns round holes [(xc, hw, sill, head)]."""
    p, n = [], max(1, round((x1 - x0) / 0.125))
    edges = sorted(set([round(x0 + i * (x1 - x0) / n, 4) for i in range(n + 1)] + [round(xc + s * hw, 4) for xc, hw, _, _ in holes for s in (-1, 1)]))
    for a, b in zip(edges[:-1], edges[1:]):
        m = (a + b) / 2
        h = next(((sl, hd) for xc, hw, sl, hd in holes if abs(m - xc) < hw), None)
        if h is None: p.append((WH_F, (a, y0, z0), (b, 0.0, z1), None)); continue
        if h[0] > z0 + 0.01: p.append((WH_F, (a, y0, z0), (b, 0.0, h[0]), None))
        if h[1] < z1 - 0.01: p.append((WH_F, (a, y0, h[1]), (b, 0.0, z1), None))
    return p

def wh_window(xc, sill=1.70, w=0.60, h=0.90, lights=1):
    """A small window punched through: a casement deep in the reveal, the dark of the house behind, iron bars, a
    dressed surround standing 0.06 proud, a sill throwing a shadow."""
    hw = w / 2
    p = [('ink', (xc - hw, WH_SKIN, sill), (xc + hw, WH_SKIN + 0.02, sill + h), None),           # the room behind
         ('blue.002', (xc - hw, -0.38, sill), (xc + hw, -0.36, sill + h), None),                 # glass
         ('wood', (xc - hw, -0.38, sill), (xc + hw, -0.32, sill + 0.06), 'x'), ('wood', (xc - hw, -0.38, sill + h - 0.06), (xc + hw, -0.32, sill + h), 'x'),
         (WH_D, (xc - hw - 0.14, -0.02, sill - 0.12), (xc + hw + 0.14, 0.12, sill), 'x'),          # sill
         (WH_D, (xc - hw - 0.16, -0.02, sill + h), (xc + hw + 0.16, 0.08, sill + h + 0.20), 'x')]  # lintel
    for s in (-1, 1):
        a, b = sorted((xc + s * hw, xc + s * (hw + 0.12)))
        p.append((WH_D, (a, -0.02, sill), (b, 0.06, sill + h), 'z'))
    if lights == 2:
        p.append((WH_D, (xc - 0.06, -0.30, sill), (xc + 0.06, 0.04, sill + h), 'z'))           # a stone mullion
        for x in (xc - hw / 2, xc + hw / 2):
            p.append(('steel', (x - 0.025, -0.20, sill), (x + 0.025, -0.15, sill + h), 'z'))
    else:
        for x in (xc - hw / 3, xc + hw / 3):
            p.append(('steel', (x - 0.025, -0.20, sill), (x + 0.025, -0.15, sill + h), 'z'))
    return p

def wh_footing(H, kind='a'):
    """The wall's face carried down a level's edge: battered in the wall's stone with a dressed
    course at each level's height, on a dressed foot course; a dressed set-off at the top 0.66 out (so the curtain's talus and the span's plinth both
    stand on it), ends closed. b: a stepped buttress; c: a drain's arched outlet and its stain."""
    out = 0.66 + 0.10 * H               # the batter: 0.10 out per unit of rise
    p = [(WH_D, (-1.25, -1.72, -0.06), (1.25, out + 0.10, 0.34), None),
         ('ext', WH_F, [(-1.72, 0.34), (out, 0.34), (0.66, H - 0.12), (-1.72, H - 0.12)], -1.25, 1.25, 4),
         ('ext', WH_D, [(-1.72, H - 0.12), (0.70, H - 0.12), (0.66, H - 0.01), (-1.72, H - 0.01)], -1.25, 1.25, 4)]
    for zl in [1.20 * k for k in range(1, int(round(H / 1.20)))]:    # a dressed course at each level's height: the drop reads in lifts
        yl = out + (0.66 - out) * (zl - 0.34) / (H - 0.46)
        p.append(('ext', WH_D, [(-1.0, zl - 0.10), (yl + 0.05, zl - 0.10), (yl + 0.05, zl + 0.02), (-1.0, zl + 0.02)], -1.25, 1.25, 4))
    if kind == 'b':
        top = H - 0.40
        p += [('ext', WH_F, [(0.30, 0.34), (out + 0.55, 0.34), (0.86, top), (0.30, top)], 0.30, 1.05, 4),
              ('ext', WH_D, [(0.30, top), (0.90, top), (0.66, top + 0.30), (0.30, top + 0.30)], 0.26, 1.09, 4)]
        z, k = 0.34, 0
        while z < top - 0.30:
            a = 0.30 if k % 2 == 0 else 0.18
            yo = out + 0.55 - (out + 0.55 - 0.86) * (z - 0.34) / max(0.01, top - 0.34)
            p.append((WH_D, (0.30, 0.30, z), (0.30 + a, yo + 0.03, min(top - 0.02, z + 0.34)), None))
            z += 0.36; k += 1
    if kind == 'c':
        face = lambda z: out + (0.66 - out) * (z - 0.34) / (H - 0.46)     # the battered face's y at height z
        zc = min(1.10, H - 0.70)
        yf = face(zc + 0.30)
        p += [('ink', (-0.24, yf - 0.20, zc - 0.30), (0.24, yf + 0.02, zc), None),
              ('pxz', 'ink', [(-0.24, zc), (0.24, zc), (0.17, zc + 0.17), (0.0, zc + 0.24), (-0.17, zc + 0.17)], yf - 0.20, yf + 0.02)]
        for i in range(5):
            a0, a1 = math.pi * i / 5 + 0.02, math.pi * (i + 1) / 5 - 0.02
            p.append(('pxz', WH_D, [(0.24 * math.cos(a0), zc + 0.24 * math.sin(a0)), (0.40 * math.cos(a0), zc + 0.40 * math.sin(a0)),
                                    (0.40 * math.cos(a1), zc + 0.40 * math.sin(a1)), (0.24 * math.cos(a1), zc + 0.24 * math.sin(a1))], yf - 0.20, yf + 0.05))
        z0, z1 = 0.34, zc - 0.36
        p += [(WH_D, (-0.40, yf - 0.20, zc - 0.36), (0.40, face(zc - 0.36) + 0.10, zc - 0.30), 'x'),
              ('pine', (-0.20, out + 0.10, 0.22), (0.24, out + 0.13, 0.34), None)]                 # moss where it runs out
        if z1 > z0 + 0.05:
            p.append(('ext', 'ink', [(face(z0) - 0.02, z0), (face(z0) + 0.012, z0), (face(z1) + 0.012, z1), (face(z1) - 0.02, z1)], -0.14, 0.14, 4))   # the stain below
    return p

STEP_RISE = 1.20
def curtain_foot(x0=-1.25, x1=1.25):
    """The curtain's foot (castle.py's curtain_body): a dark base, the battered talus, its dressed top."""
    return [(CB, (x0, -1.72, -0.06), (x1, 0.62, 0.30), None), ('ext', CF, TALUS, x0, x1, 4),
            ('ext', CD, [(0.0, 1.54), (0.14, 1.54), (0.04, 1.70), (0.0, 1.70)], x0, x1, 4)]

def wh_step_up(curtain=False):
    """A span that climbs one level (1.20) toward +X: the left half the wall's section at the run's height, the right
    half raised 1.20 (string course, parapet, coping and merlon stepping at the middle, each step's return dressed),
    the walk climbing in five steps with its kerb; the body and the plinth run on at the foot, over the lower ground.
    The span to its right stands on the level, 1.20 up."""
    R, F = STEP_RISE, (CF if curtain else WH_F)
    p = curtain_foot() if curtain else [(BASE, (-1.25, -1.72, 0.0), (1.25, 0.12, 0.75), None),
                                        ('ext', BASE, [(-1.72, 0.75), (0.12, 0.75), (0.0, 0.86), (-1.60, 0.86)], -1.25, 1.25, 4)]
    p += [(F, (-1.25, -TD, 0.80), (0.0, 0.0, 4.06), None), (F, (0.0, -TD, 0.80), (1.25, 0.0, 4.06 + R), None),
         (DRESS, (-1.25, -0.44, 4.02), (0.0, 0.10, 4.22), 'x'), (DRESS, (0.0, -0.44, 4.02 + R), (1.25, 0.10, 4.22 + R), 'x'),
         (DRESS, (-0.04, -0.44, 4.22), (0.0, 0.10, 4.02 + R), 'z'),                                    # the string course's return, down the step
         (F, (-1.25, -0.40, 4.20), (0.0, 0.0, 5.00), None), (F, (0.0, -0.40, 4.20), (1.25, 0.0, 5.00 + R), None),
         (DRESS, (-1.25, -0.46, 5.00), (0.0, 0.06, 5.10), 'x'), (DRESS, (-0.06, -0.46, 5.00 + R), (1.25, 0.06, 5.10 + R), 'x'),
         (DRESS, (-0.06, -0.46, 5.10), (0.04, 0.06, 5.00 + R), 'z')]                                    # the coping's return
    for c, z0 in ((-0.625, 5.10), (0.625, 5.10 + R)):
        p += [(F, (c - 0.375, -0.40, z0), (c + 0.375, 0.0, z0 + 0.75), None), (DRESS, (c - 0.415, -0.44, z0 + 0.75), (c + 0.415, 0.04, z0 + 0.85), None)]
    # the walk: flat to -0.80, five risers of 0.24, the top tread from 0.80 on at 5.40
    xs = [-1.25, -0.80, -0.40, 0.0, 0.40, 0.80, 1.25]
    for k in range(6):
        z = WALK + 0.24 * k
        p += [(F, (xs[k], -TD, 4.06), (xs[k + 1], -0.40, z), None),
              (DRESS, (xs[k], -1.64, z - 0.10), (xs[k + 1], -1.46, z + 0.22), 'x')]
        if k: p.append((DRESS, (xs[k], -1.40, z - 0.03), (xs[k] + 0.06, -0.40, z + 0.005), 'y'))   # a dressed nosing on each step
    return p + [putlog(-0.70, 2.30, 0.0), putlog(0.60, 3.10, 0.0), putlog(0.0, 2.30, -TD, -1)]

# ---------------------------------------------------------------- a house built into the wall line
# Where a house stands in the wall (a Wiekhaus), the wall's masonry is its ground storey: these slices carry the wall's
# face and plinth up to the storey (3.30) at the house's ground-storey depth (1.25, so its side walls start on the bay
# grid), a dressed wall plate on top, and timber struts up the face to the jetty joists; the house's timber storeys
# stand on it, jettied 0.45 out over the face. The spans either side stop short of the house's jetty: their walk ends
# at a parapet return 0.55 from the house, and the last 0.55 drops to the storey under the jetty.
WHB_D = 1.25            # the house's ground storey wall: the bay grid starts 1.25 in
def wh_house_base(holes=(), extra=(), curtain=False):
    """One 2.5 slot of the wall as a house's ground storey: plinth (or the curtain's talus), face round holes, wall
    plate, two struts."""
    if curtain:
        foot = [(CB, (-1.25, -WHB_D, -0.06), (1.25, 0.62, 0.30), None),
                ('ext', CF, [(-WHB_D, 0.0), (0.55, 0.0), (0.55, 0.30), (0.04, 1.58), (-WHB_D, 1.58)], -1.25, 1.25, 4),
                ('ext', CD, [(0.0, 1.54), (0.14, 1.54), (0.04, 1.70), (0.0, 1.70)], -1.25, 1.25, 4)]
    else:
        foot = [(BASE, (-1.25, -WHB_D - 0.12, 0.0), (1.25, 0.12, 0.75), None),
                ('ext', BASE, [(-WHB_D - 0.12, 0.75), (0.12, 0.75), (0.0, 0.86), (-WHB_D, 0.86)], -1.25, 1.25, 4)]
    p = foot + [
         (WH_F, (-1.25, -WHB_D, 0.80), (1.25, WH_SKIN, HG - 0.20), None),
         ('wood', (-1.25, -WHB_D, HG - 0.20), (1.25, 0.06, HG - 0.01), 'x')]          # the wall plate the joists sit on
    p += wh_skin(-1.25, 1.25, 0.80, HG - 0.20, holes)
    for x in (-0.50, 0.50):                                                              # struts from the face up under the joists
        p += [('beam_y', 'wood', (0.02, HG - 1.30), (0.36, HG - 0.22), 0.13, (x - 0.07, x + 0.07)),
              (WH_D, (x - 0.12, -0.02, HG - 1.42), (x + 0.12, 0.08, HG - 1.24), None)]   # its stone corbel
    return p + list(extra)

def wh_arch_door(xc=0.0):
    """A round-headed plank door in brick-red dressings, as the wall houses' ground-floor doors."""
    R, SP = 0.60, 2.10
    p = [('pxz', 'wood.001', [(xc + R, 0.86)] + [(xc + R * math.cos(math.pi * i / 8), SP + R * math.sin(math.pi * i / 8)) for i in range(9)] + [(xc - R, 0.86)], -0.40, -0.34),
         ('wood.001', (xc - 0.56, -0.34, 1.30), (xc + 0.56, -0.30, 1.40), 'x'), ('wood.001', (xc - 0.56, -0.34, 2.20), (xc + 0.56, -0.30, 2.30), 'x'),
         ('ink', (xc - R, WH_SKIN, 0.86), (xc + R, WH_SKIN + 0.02, SP + R), None),
         (WH_D, (xc - 0.86, -0.20, 0.0), (xc + 0.86, 0.40, 0.18), 'x')]                    # the step
    for s_ in (-1, 1):
        a, b = sorted((xc + s_ * (R - 0.01), xc + s_ * (R + 0.16)))
        p.append((WH_D, (a, -0.02, 0.86), (b, 0.06, SP), 'z'))
    n = 7
    for i in range(n):
        a0, a1 = math.pi * i / n + 0.015, math.pi * (i + 1) / n - 0.015
        ro, y1 = (R + 0.34, 0.10) if i == n // 2 else (R + 0.26, 0.06)
        p.append(('pxz', WH_D, [(xc + r * math.cos(t), SP + r * math.sin(t)) for r, t in ((R, a0), (ro, a0), (ro, a1), (R, a1))], -0.02, y1))
    return p

def wh_span_house_end(side, curtain=False):
    """A span whose end toward a house (side 'r': the house past +X here; 'l': past -X) stops short of the house's
    jetty: the walk ends against a parapet return 0.55 short, the merlon on that side gone, the last 0.55 a stub of
    the face up to the house's storey with a coping, under the jetty."""
    s_ = 1 if side == 'r' else -1
    e = 0.70 * s_                       # where the walk and parapet stop
    lo, hi = sorted((-1.25 * s_, e))
    st0, st1 = sorted((e, 1.25 * s_))
    p = (curtain_foot() if curtain else [(BASE, (-1.25, -1.72, 0.0), (1.25, 0.12, 0.75), None),
                                         ('ext', BASE, [(-1.72, 0.75), (0.12, 0.75), (0.0, 0.86), (-1.60, 0.86)], -1.25, 1.25, 4)]) + [
         (WH_F, (lo, -TD, 0.80), (hi, 0.0, 4.06), None),
         (WH_F, (st0, -TD, 0.80), (st1, 0.0, HG - 0.12), None),
         (DRESS, (st0, -TD - 0.04, HG - 0.12), (st1, 0.06, HG - 0.01), 'x'),                 # the stub's coping, under the jetty
         (DRESS, (lo, -0.44, 4.02), (hi, 0.10, 4.22), 'x'),
         (WH_F, (lo, -TD, 4.06), (hi, -0.40, WALK), None),
         (DRESS, (lo, -1.64, 4.10), (hi, -1.46, 4.42), 'x'),
         (WH_F, (lo, -0.40, 4.20), (hi, 0.0, 5.00), None),
         (DRESS, (lo, -0.46, 5.00), (hi, 0.06, 5.10), 'x')]
    a, b = sorted((e, e - 0.40 * s_))
    p += [(WH_F, (a, -TD, WALK), (b, -0.40, 5.00), None), (DRESS, (min(a, b) - 0.03, -TD - 0.03, 5.00), (max(a, b) + 0.03, 0.06, 5.10), 'x')]   # the parapet return across the walk's end
    c = -0.625 * s_
    p += [(WH_F, (c - 0.375, -0.40, 5.10), (c + 0.375, 0.0, 5.85), None), (DRESS, (c - 0.415, -0.44, 5.85), (c + 0.415, 0.04, 5.95), None)]
    return p + [putlog(-0.30 * s_, 2.30, 0.0), putlog(0.0, 2.30, -TD, -1)]

def wall_house_pieces():
    P = [piece('townwall_house_base_a', wh_house_base(extra=[putlog(-0.90, 1.60, 0.0), putlog(0.85, 1.40, 0.0)])),
         piece('townwall_house_base_b', wh_house_base([(0.0, 0.30, 1.40, 2.30)], wh_window(0.0, 1.40))),
         piece('townwall_house_base_c', wh_house_base([(0.0, 0.50, 1.40, 2.30)], wh_window(0.0, 1.40, w=1.00, lights=2)))]
    # the door: the face built round a round head
    holes = [(0.0, 0.60, 0.86, 2.10 + 0.60)]
    door = wh_house_base(holes, wh_arch_door(0.0))
    door = [q for q in door if not (q[0] == BASE and q[1][0] == -1.25 and q[2][0] == 1.25 and q[1][2] == 0.0)]   # the plinth stops either side of the step
    door += [(BASE, (-1.25, -WHB_D - 0.12, 0.0), (-0.62, 0.12, 0.75), None), (BASE, (0.62, -WHB_D - 0.12, 0.0), (1.25, 0.12, 0.75), None),
             (BASE, (-0.62, -WHB_D - 0.12, 0.0), (0.62, -0.42, 0.86), None)]
    door = [q for q in door if not (q[0] == 'ext' and q[1] == BASE)] + [('ext', BASE, [(-WHB_D - 0.12, 0.75), (0.12, 0.75), (0.0, 0.86), (-WHB_D, 0.86)], x0, x1, 4) for x0, x1 in ((-1.25, -0.62), (0.62, 1.25))]
    P.append(piece('townwall_house_base_door_a', door))
    P += [piece('townwall_span_house_end_l', wh_span_house_end('l')), piece('townwall_span_house_end_r', wh_span_house_end('r'))]
    # the castle's: the curtain's talus at the foot (a house in the curtain: a hall, a lodging range)
    P += [piece('townwall_curtain_house_base_a', wh_house_base(extra=[putlog(-0.90, 2.10, 0.0), putlog(0.85, 1.95, 0.0)], curtain=True)),
          piece('townwall_curtain_house_base_b', wh_house_base([(0.0, 0.30, 1.90, 2.80)], wh_window(0.0, 1.90), curtain=True)),
          piece('townwall_curtain_house_base_c', wh_house_base([(0.0, 0.50, 1.90, 2.80)], wh_window(0.0, 1.90, w=1.00, lights=2), curtain=True)),
          piece('townwall_curtain_house_end_l', wh_span_house_end('l', True)), piece('townwall_curtain_house_end_r', wh_span_house_end('r', True))]
    return P

def wall_house_meta(M):
    WB = ('the town wall as the ground storey of a house built into its line: the wall\'s face and plinth up to the storey (3.30) at the house\'s '
          'ground-storey depth (1.25), a timber wall plate on top and two struts on stone corbels up to the jetty joists. Lay one per slot under the house; '
          'the house (wallHouse() in families/houses/walls.ts) stands on it, its back corners and ground-storey back wall replaced by these, its timber storeys jettied 0.45 out over the face')
    for v, note in (('a', 'plain, put-log holes'), ('b', 'a small barred window of the house\'s ground floor'), ('c', 'a two-light window with a stone mullion'),
                    ('door_a', 'a round-headed plank door in dressed jambs and voussoirs, a step out front')):
        M[f'townwall_house_base_{v}'] = {'slot': 'line_span', 'line': 'townwall', 'size': [2.5, HG], 'depth': WHB_D + 0.12, 'open': ['left', 'right'],
            'faces': {'outside': 'the wall\'s face (-Z)', 'inside': 'the house\'s inside (+Z), never seen'}, 'top': HG,
            'decor': [{'name': 'line_base', 'side': 'outside', 'at': g(0, 0.25, 0), 'facing': OUT_}],
            **({'variant_of': 'townwall_house_base_a'} if v != 'a' else {}), **({'hole': 'door_arched'} if v == 'door_a' else {}), 'note': f'{WB}: {note}'}
    for v, note in (('a', 'plain, put-log holes'), ('b', 'a small barred window above the talus'), ('c', 'a two-light window with a stone mullion above the talus')):
        M[f'townwall_curtain_house_base_{v}'] = dict(M[f'townwall_house_base_{v}'], depth=WHB_D + 0.62, decor=[{'name': 'line_base', 'side': 'outside', 'at': g(0, 0.62, 0), 'facing': OUT_}],
            note=WB.replace('the wall\'s face and plinth', 'the curtain\'s face and talus') + f': {note}', **({'variant_of': 'townwall_curtain_house_base_a'} if v != 'a' else {}))
        if v == 'a': M['townwall_curtain_house_base_a'].pop('variant_of', None)
    for side, sx in (('l', '-X'), ('r', '+X')):
        M[f'townwall_curtain_house_end_{side}'] = span('townwall', 2.5, 5.95, TD + 0.55, TW_FACES, base(0.60, -1.70) + TW_WALK(0.3 if side == 'l' else -0.3), walk=WALK,
            variant_of='townwall_curtain_mid_a', note=f'the curtain beside a house built into it (the house past its {sx} end, in glTF), the talus at its foot: the walk ends at a parapet return 0.55 short, '
                                                      'the merlon on that side gone, the last 0.55 a stub up to the storey (3.30) under the house\'s jetty')
        M[f'townwall_span_house_end_{side}'] = span('townwall', 2.5, 5.85, TD, TW_FACES, base(0.25, -1.70) + TW_WALK(0.3 if side == 'l' else -0.3), walk=WALK,
            variant_of='townwall_span_a', note=f'the span beside a house built into the wall (the house past its {sx} end, in glTF): the walk ends at a parapet return 0.55 short, '
                                               'the merlon on that side gone, the last 0.55 a stub of the face up to the storey (3.30) under the house\'s jetty')

def wallhouse_pieces():
    P = []
    P += wall_house_pieces()
    P.append(piece('townwall_span_step_up_a', wh_step_up()))
    P.append(piece('townwall_span_step_down_a', mirror_x(wh_step_up())))
    P.append(piece('townwall_curtain_step_up_a', wh_step_up(True)))
    P.append(piece('townwall_curtain_step_down_a', mirror_x(wh_step_up(True))))
    for H, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        for v in 'abc': P.append(piece(f'townwall_footing_{tag}_{v}', wh_footing(H, v)))
    return P

def wallhouse_meta(M):
    wall_house_meta(M)
    for kind, (sname, D, extra) in (('span', ('townwall_span', TD, {})), ('curtain', ('townwall_curtain', TD + 0.55, {}))):
      for d, sx in (('up', 'right (+X in glTF)'), ('down', 'left (-X in glTF)')):
        M[f'{sname}_step_{d}_a'] = dict(span('townwall', 2.5, 5.85 + STEP_RISE, D, TW_FACES, base(0.25, -1.70) + TW_WALK(-1.0 if d == 'up' else 1.0)
                                              + [{'name': 'walk', 'at': g(1.0 if d == 'up' else -1.0, -1.0, WALK + STEP_RISE), 'facing': UP}],
                                              walk=WALK, walk_to=WALK + STEP_RISE, rise=STEP_RISE, rises_toward=[1, 0, 0] if d == 'up' else [-1, 0, 0],
                                              note=f'a span that climbs one level (1.20) toward its {sx}, for a wall going up a slope: the walk climbs five steps of 0.24, '
                                                   'string course, parapet, coping and merlons step at the middle. The span on its high side stands on the level, 1.20 up; '
                                                   'it stands over the lower ground itself (a level\'s edge on its high end)' + (' (the curtain\'s talus at its foot)' if kind == 'curtain' else '')), **extra)
    for H, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        for v, vn in (('a', ''), ('b', ' A stepped buttress in the middle, 0.55 proud at its foot, quoined.'), ('c', ' A drain\'s arched outlet, moss and a stain below it.')):
          M[f'townwall_footing_{tag}_{v}'] = {**({'variant_of': f'townwall_footing_{tag}_a'} if v != 'a' else {}), 'slot': 'line_footing', 'line': 'townwall', 'size': [2.5, H], 'depth': TD + 0.76 + 0.10 * H, 'rise': H, 'open': ['left', 'right'],
            'fits': ['townwall_span_*', 'townwall_curtain_*', 'gate_townwall_a', 'townwall_tower_*'],
            'origin': 'on the run line at the LOWER ground, at the slot\'s centre like a span; the span (or curtain slice) above stands on its top, at the same x and z, raised by the rise',
            'note': f'the town wall carried down a level\'s edge ({H:.2f}): battered in the wall\'s stone with a dressed course at each 1.20, on a dressed foot course, a dressed set-off at the top 0.66 out, '
                    'so the span\'s plinth and the curtain\'s talus both stand on it. Lay one under every slot along the drop (mix the variants); the level (the town) is on +Z, the lower ground outside.' + vn}
