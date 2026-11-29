# A castle's yard and siege props, run by build.py with its helpers in scope (exec'd, so it shares build.py's
# names: stick, hull, lathe, ring, blobp and the material constants). Front (+Y here) faces -Z in glTF.

def ball(mat, c, r, n=8):
    """A round shot: a turned sphere of radius r centred at c."""
    x, y, z = c
    return lathe(mat, [(z - r, r * 0.30), (z - r * 0.70, r * 0.72), (z, r), (z + r * 0.70, r * 0.72), (z + r, r * 0.30)], n, c=(x, y, 0), grain=0)

def bolt(p0, p1, w=0.06):
    """A ballista bolt from its fletched end p0 to its iron head at p1."""
    d = [b - a for a, b in zip(p0, p1)]
    head0 = tuple(p1[i] - d[i] * 0.16 for i in range(3))
    tail1 = tuple(p0[i] + d[i] * 0.16 for i in range(3))
    return [stick(TIMBER, p0, head0, w), stick(IRON, head0, p1, w * 1.6, w * 0.8),
            stick('red', p0, tail1, w * 2.4, 0.015), stick('red', p0, tail1, 0.015, w * 2.4)]

# ---------------------------------------------------------------- ballista
def ballista():
    """A great crossbow on a turning post, 2.9 long: a cross-footed stand, a post with a yoke, the stock pointing
    up a little toward the front (+Y), a torsion frame at its front with two rope skeins, bow arms swept back, the
    string drawn to the trigger, a bolt laid in the groove, and the windlass at the back."""
    ps = []
    for a in (0, 90):   # the feet: two crossed sills, braces up to the post
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ps.append(stick(TIMBER, (-0.95 * ca, -0.95 * sa, 0.10), (0.95 * ca, 0.95 * sa, 0.10), 0.18, 0.20))
        for s in (-1, 1): ps.append(stick(TIMBER, (s * 0.78 * ca, s * 0.78 * sa, 0.18), (s * 0.12 * ca, s * 0.12 * sa, 0.78), 0.10))
    ps += [(TIMBER, (-0.13, -0.13, 0.18), (0.13, 0.13, 0.98), 'z'), (IRON, (-0.15, -0.15, 0.86), (0.15, 0.15, 0.92), None),
           (TIMBER, (-0.30, -0.12, 0.98), (0.30, 0.12, 1.10), 'x')]                                    # post, its iron band, the yoke
    for s in (-1, 1): ps.append((TIMBER, (s * 0.30 - 0.07, -0.12, 1.00), (s * 0.30 + 0.07, 0.12, 1.34), 'z'))
    tilt = 0.10                                                                                         # the stock rises this much per unit to the front
    zs = lambda y: 1.24 + y * tilt
    y0, y1 = -1.30, 1.45
    ps.append(hull(TIMBER, [(x, y, zs(y) + dz) for x in (-0.16, 0.16) for y in (y0, y1) for dz in (-0.12, 0.10)], 2))       # the stock
    ps.append(hull(STAVE, [(x, y, zs(y) + 0.102) for x in (-0.05, 0.05) for y in (y0 + 0.30, y1)] + [(x, y, zs(y) + 0.11) for x in (-0.05, 0.05) for y in (y0 + 0.30, y1)], 2))   # its groove
    # the torsion frame at the front: two stiles, top and bottom rails, two skeins of rope
    fy = y1 - 0.30
    ps += [(TIMBER, (-0.55, fy - 0.14, zs(fy) - 0.38), (0.55, fy + 0.14, zs(fy) - 0.26), 'x'), (TIMBER, (-0.55, fy - 0.14, zs(fy) + 0.30), (0.55, fy + 0.14, zs(fy) + 0.42), 'x')]
    for s in (-1, 1):
        ps += [(TIMBER, (s * 0.55 - 0.08 if s > 0 else -0.55, fy - 0.14, zs(fy) - 0.38), (0.55 if s > 0 else -0.55 + 0.08, fy + 0.14, zs(fy) + 0.42), 'z'),
               lathe('dirt', [(zs(fy) - 0.30, 0.11), (zs(fy) + 0.34, 0.11)], 8, c=(s * 0.34, fy, 0), grain=3),          # the skein
               (IRON, (s * 0.34 - 0.14, fy - 0.15, zs(fy) + 0.42), (s * 0.34 + 0.14, fy + 0.15, zs(fy) + 0.48), None)]
        # the arm: from the skein out and back, an iron cap at its tip
        tip = (s * 1.35, fy - 0.55, zs(fy) + 0.02)
        ps += [stick(TIMBER, (s * 0.34, fy, zs(fy) + 0.02), tip, 0.11, 0.09), stick(IRON, tip, (tip[0] + s * 0.10, tip[1] - 0.05, tip[2]), 0.12)]
        ps.append(stick('bone', tip, (0.0, y0 + 0.42, zs(y0 + 0.42) + 0.14), 0.035))                    # the string, drawn back
    ps += [(IRON, (-0.10, y0 + 0.30, zs(y0 + 0.30) + 0.08), (0.10, y0 + 0.52, zs(y0 + 0.52) + 0.20), None)]   # the trigger claw
    ps += bolt((0.0, y0 + 0.50, zs(y0 + 0.50) + 0.18), (0.0, y1 + 0.35, zs(y1 + 0.35) + 0.16))
    # the windlass at the back: a drum across the stock, a spoked handle each side
    wy = y0 + 0.12
    ps.append(lathe(TIMBER, [(-0.40, 0.09), (0.40, 0.09)], 8, axis='x', c=(0, wy, zs(wy) - 0.02), grain=1))
    for s in (-1, 1):
        for k in range(3):
            a = math.radians(30 + 120 * k)
            ps.append(stick(TIMBER, (s * 0.38, wy, zs(wy) - 0.02), (s * 0.38, wy + 0.34 * math.cos(a), zs(wy) - 0.02 + 0.34 * math.sin(a)), 0.05))
    return ps

# ---------------------------------------------------------------- trebuchet
TB_AX = 4.20         # the axle's height
def trebuchet():
    """A counterweight trebuchet at rest, cocked: a sill frame 5.0 long (Y) and 2.4 wide on the ground, two A-frame
    trusses up to the axle at 4.2, the throwing arm (7.2 long) pulled down to the rear with its sling and a stone in
    the trough, the counterweight box raised on the short end at the front, and a windlass with two spoked wheels at
    the back. About 3.0 x 7.6, 6.4 tall."""
    ps = []
    for s in (-1, 1):   # sills along Y, cross ties along X
        x = s * 1.05
        ps += [(TIMBER, (x - 0.14, -2.70, 0.0), (x + 0.14, 2.40, 0.30), 'y')]
        # the A-frame: two raking posts and an upright to the axle, a brace across
        ps += [stick(TIMBER, (x, -2.10, 0.30), (x, -0.10, TB_AX - 0.10), 0.22), stick(TIMBER, (x, 2.10, 0.30), (x, 0.10, TB_AX - 0.10), 0.22),
               (TIMBER, (x - 0.12, -0.12, 0.30), (x + 0.12, 0.12, TB_AX - 0.08), 'z'),
               stick(TIMBER, (x, -1.20, 2.00), (x, 1.20, 2.00), 0.14), (IRON, (x - 0.16, -0.16, TB_AX - 0.18), (x + 0.16, 0.16, TB_AX - 0.08), None)]
        ps += [(TIMBER, (x - 0.15, -0.20, TB_AX - 0.10), (x + 0.15, 0.20, TB_AX + 0.10), None)]
    for y in (-2.50, -0.50, 0.70, 2.20): ps.append((TIMBER, (-1.30, y - 0.12, 0.04), (1.30, y + 0.12, 0.28), 'x'))
    ps.append(lathe(IRON, [(-1.25, 0.10), (1.25, 0.10)], 8, axis='x', c=(0, 0, TB_AX), grain=1))                  # the axle
    # the arm: pivot at y = 0.6 along it from the short end; the long end down at the rear (-Y)
    ang = math.radians(-38)   # below horizontal toward -Y
    L_long, L_short = 5.40, 1.70
    ca, sa = math.cos(ang), math.sin(ang)
    tip = (0.0, -L_long * ca, TB_AX + L_long * sa)
    butt = (0.0, L_short * ca, TB_AX - L_short * sa)
    ps += [stick(TIMBER, butt, (0.0, 0.0, TB_AX), 0.32, 0.36), stick(TIMBER, (0.0, 0.0, TB_AX), tip, 0.26, 0.24)]
    for t in (0.35, 0.65):   # iron bands round the arm
        p = (0.0, -L_long * ca * t, TB_AX + L_long * sa * t)
        ps.append(stick(IRON, (p[0], p[1] + 0.06, p[2] - 0.05), (p[0], p[1] - 0.06, p[2] + 0.05), 0.30, 0.28))
    # the counterweight: an iron-strapped box of stones hanging from a pin at the butt, between the frames
    bx, by, bz = butt
    ps += [stick(IRON, (-0.55, by, bz), (0.55, by, bz), 0.08), stick(TIMBER, (-0.50, by, bz), (-0.55, by, bz - 1.00), 0.12), stick(TIMBER, (0.50, by, bz), (0.55, by, bz - 1.00), 0.12),
           (TIMBER, (-0.75, by - 0.60, bz - 2.20), (0.75, by + 0.60, bz - 1.00), 'y')]
    for z in (bz - 2.10, bz - 1.20): ps.append((IRON, (-0.77, by - 0.62, z), (0.77, by + 0.62, z + 0.08), None))
    ps += [ball('stone', (x, y, bz - 0.92), 0.22, 6) for x, y in ((-0.40, by - 0.30), (0.10, by + 0.25), (0.45, by - 0.15), (-0.15, by - 0.05))]   # stones heaped in it
    # the sling: two ropes from the arm's tip down the trough to a pouch with a stone in it
    ps += [(TIMBER, (-0.40, -4.95, 0.0), (0.40, -2.70, 0.12), 'y'), (TIMBER, (-0.45, -4.95, 0.12), (-0.35, -2.70, 0.30), 'y'), (TIMBER, (0.35, -4.95, 0.12), (0.45, -2.70, 0.30), 'y')]
    pouch = (0.0, -3.30, 0.40)
    ps += [stick('dirt', tip, (-0.10, pouch[1], pouch[2] + 0.05), 0.04), stick('dirt', tip, (0.10, pouch[1], pouch[2] + 0.05), 0.04),
           hull('dirt.301', [(x, y, z) for x in (-0.24, 0.24) for y in (pouch[1] - 0.25, pouch[1] + 0.25) for z in (0.14, 0.30)], 0), ball('stone', pouch, 0.24)]
    # the windlass at the rear between the sills: a drum and a spoked wheel at each end, the rope up to the arm
    wy, wz = -2.10, 0.95
    ps.append(lathe(TIMBER, [(-0.95, 0.13), (0.95, 0.13)], 8, axis='x', c=(0, wy, wz), grain=1))
    for s in (-1, 1):
        ps += ring(TIMBER, [(s * 1.30 - 0.07, 0.75), (s * 1.30 + 0.07, 0.75)], 0.10, 12, axis='x', c=(0, wy, wz), grain=0)
        for k in range(4):
            a = math.radians(45 * k)
            ps.append(stick(TIMBER, (s * 1.30, wy - 0.72 * math.cos(a), wz - 0.72 * math.sin(a)), (s * 1.30, wy + 0.72 * math.cos(a), wz + 0.72 * math.sin(a)), 0.07))
    ps.append(stick('dirt', (0.0, wy, wz + 0.12), (0.0, -L_long * ca * 0.85, TB_AX + L_long * sa * 0.85), 0.04))
    return ps

# ---------------------------------------------------------------- shot, pikes
SHOT_R = 0.22
def shot_stack():
    """Stone shot for the trebuchet, stacked in a pyramid on two planks (4 x 3, 3 x 2, 2 x 1) with two loose beside it."""
    r, d = SHOT_R, 2 * SHOT_R
    ps = [(STAVE, (-1.00, -0.60, 0.0), (1.00, -0.30, 0.06), 'x'), (STAVE, (-1.00, 0.30, 0.0), (1.00, 0.60, 0.06), 'x')]
    z = 0.06 + r
    for nx, ny in ((4, 3), (3, 2), (2, 1)):
        for i in range(nx):
            for j in range(ny):
                ps.append(ball('stone', ((i - (nx - 1) / 2) * d, (j - (ny - 1) / 2) * d, z), r * 0.98))
        z += r * 1.41
    ps += [ball('stone', (1.30, 0.35, r), r), ball('stone', (1.05, -0.75, r * 0.85), r * 0.85)]
    return ps

def pike_rack():
    """A rack of pikes: two trestle ends 2.4 apart, a notched top rail at 1.55 and a foot rail; eight pikes 4.2 long
    stood in it, leaning a little either way, iron heads at the top; one leant against the end."""
    ps = []
    for s in (-1, 1):
        x = s * 1.20
        ps += [stick(TIMBER, (x, -0.42, 0.0), (x, 0.0, 1.62), 0.10), stick(TIMBER, (x, 0.42, 0.0), (x, 0.0, 1.62), 0.10),
               (TIMBER, (x - 0.06, -0.40, 0.30), (x + 0.06, 0.40, 0.38), 'y')]
    ps += [(TIMBER, (-1.32, -0.07, 1.50), (1.32, 0.07, 1.62), 'x'), (TIMBER, (-1.25, -0.30, 0.10), (1.25, -0.16, 0.22), 'x'), (TIMBER, (-1.25, 0.16, 0.10), (1.25, 0.30, 0.22), 'x')]
    for k, (x, lean, h) in enumerate(((-0.95, -0.06, 4.15), (-0.68, 0.04, 4.20), (-0.40, -0.02, 4.10), (-0.13, 0.06, 4.22), (0.15, -0.05, 4.12), (0.42, 0.03, 4.18), (0.70, -0.04, 4.05), (0.96, 0.05, 4.20))):
        top = (x + lean, 0.12 if k % 2 else -0.12, h)
        foot = (x - lean * 0.2, 0.23 if k % 2 else -0.23, 0.10)
        ps += [stick(TIMBER, foot, top, 0.08), stick(IRON, top, (top[0] + lean * 0.06, top[1], top[2] + 0.34), 0.11, 0.05),
               stick(IRON, (top[0] - 0.09, top[1], top[2] - 0.02), (top[0] + 0.09, top[1], top[2] - 0.02), 0.06)]
    ps += [stick(TIMBER, (1.55, 0.30, 0.0), (1.30, 0.05, 4.10), 0.08), stick(IRON, (1.30, 0.05, 4.10), (1.28, 0.03, 4.44), 0.11, 0.05)]
    return ps

# ---------------------------------------------------------------- the knight
def statue_knight():
    """A knight in armour on a moulded plinth, his hands crossed on the pommel of a sword stood point down before
    him, a kite shield at his left side, a great helm: 4.0 tall. Dressed stone, the plaque on the front (+Y)."""
    ps = [(ASHLAR, (-0.80, -0.80, 0.0), (0.80, 0.80, 0.22), None), (ASHLAR, (-0.68, -0.68, 0.22), (0.68, 0.68, 0.34), None),
          (DRESSED, (-0.56, -0.56, 0.34), (0.56, 0.56, 1.36), None), (ASHLAR, (-0.66, -0.66, 1.36), (0.66, 0.66, 1.50), None),
          ('gold', (-0.24, 0.56, 0.70), (0.24, 0.585, 1.02), None)]
    z = 1.50
    for sx in (-1, 1):   # legs apart, planted
        ps += [stick(DRESSED, (sx * 0.17, 0.0, z + 0.06), (sx * 0.14, 0.0, z + 0.86), 0.18, 0.20),
               (DRESSED, (sx * 0.17 - 0.10, -0.08, z), (sx * 0.17 + 0.10, 0.18, z + 0.12), None)]
    ps += [lathe(DRESSED, [(z + 0.66, 0.36), (z + 1.30, 0.27)], 8, sy=0.72, grain=3),                       # the surcoat skirt
           lathe(DRESSED, [(z + 1.28, 0.27), (z + 1.70, 0.34), (z + 1.86, 0.23)], 8, sy=0.68, grain=3),       # the chest
           (DRESSED, (-0.30, -0.22, z + 1.24), (0.30, 0.22, z + 1.32), None),
           lathe(DRESSED, [(z + 1.84, 0.09), (z + 1.92, 0.09)], 8, grain=0),
           (DRESSED, (-0.15, -0.15, z + 1.92), (0.15, 0.15, z + 2.26), None),                                 # the great helm, flat topped
           ('ink', (-0.12, 0.149, z + 2.08), (0.12, 0.16, z + 2.12), None),                                   # its eye slit
           (DRESSED, (-0.17, -0.17, z + 2.26), (0.17, 0.17, z + 2.30), None)]
    ps += [blobp(DRESSED, (sx * 0.34, 0.0, z + 1.76), 0.14, sq=0.8, seed=191 + sx) for sx in (-1, 1)]       # pauldrons
    # both arms forward and down to the hands on the pommel, the sword point down between the feet
    hands = (0.0, 0.36, z + 1.20)
    for sx in (-1, 1):
        el = (sx * 0.34, 0.20, z + 1.40)
        ps += [stick(DRESSED, (sx * 0.36, 0.02, z + 1.72), el, 0.14), stick(DRESSED, el, (sx * 0.06, 0.36, z + 1.22), 0.12)]
    ps += [blobp(DRESSED, hands, 0.10, seed=193), blobp(DRESSED, (0.0, 0.36, z + 1.36), 0.06, seed=194),      # the hands and the pommel
           (DRESSED, (-0.24, 0.32, z + 1.02), (0.24, 0.40, z + 1.09), None),                                  # the cross guard
           stick(DRESSED, (0.0, 0.36, z + 1.02), (0.0, 0.40, z + 0.06), 0.10, 0.05)]                          # the blade
    # the kite shield against his left side (-X), its point on the slab
    ps.append(hull(DRESSED, [(-0.48, -0.20, z + 1.55), (-0.48, 0.24, z + 1.55), (-0.55, -0.20, z + 1.55), (-0.55, 0.24, z + 1.55),
                             (-0.48, -0.22, z + 1.20), (-0.48, 0.26, z + 1.20), (-0.55, -0.22, z + 1.20), (-0.55, 0.26, z + 1.20),
                             (-0.48, 0.02, z + 0.10), (-0.55, 0.02, z + 0.10)], 3))
    ps += [(DRESSED, (-0.57, -0.02, z + 0.40), (-0.55, 0.06, z + 1.50), None), (DRESSED, (-0.57, -0.18, z + 1.24), (-0.55, 0.22, z + 1.32), None)]   # a cross on it
    # the cloak behind
    ps.append(hull(DRESSED, [(-0.32, -0.16, z + 1.80), (0.32, -0.16, z + 1.80), (-0.32, -0.24, z + 1.80), (0.32, -0.24, z + 1.80),
                             (-0.44, -0.26, z + 0.08), (0.44, -0.26, z + 0.08), (-0.44, -0.36, z + 0.08), (0.44, -0.36, z + 0.08)], 3))
    return ps

def castle_props(B):
    B('ballista_a', ballista()); B('trebuchet_a', trebuchet()); B('shot_stack_a', shot_stack()); B('pike_rack_a', pike_rack())
    B('statue_knight_a', statue_knight())

def castle_props_meta(add_t, add_q, M):
    CY = 'castle_yard'
    add_t([('ballista_a', 'loaded')], 'ballista', [CY, 'wall_walk', 'tower_top'], 'arms', attach=('yard', 'walk', 'tower_top'),
          ballista_a={'front': True, 'note': 'A great crossbow 2.9 long on a cross-footed turning post: torsion skeins, swept arms, the string drawn, a bolt laid. '
                                              'It shoots toward -Z (glTF). Small enough for a tower top (tower_top) or a curtain\'s walk (walk point).'})
    add_t([('trebuchet_a', 'cocked')], 'trebuchet', [CY, 'siege_camp', 'field_edge'], 'arms',
          trebuchet_a={'front': True, 'note': 'A counterweight trebuchet at rest, cocked: 3.0 x 7.6, 6.4 tall. The counterweight box raised at the front (-Z in glTF), '
                                                'the arm pulled down to the rear with a stone in the sling in its trough, the windlass at the back. Needs a yard or a field; it throws toward -Z.'})
    add_t([('shot_stack_a', 'stacked')], 'shot', [CY, 'siege_camp'], 'arms', attach=('yard', 'wall_base'),
          shot_stack_a={'note': 'Stone shot in a pyramid on two planks (4 x 3, 3 x 2, 2 x 1, each 0.44 across), two loose beside it: set it by trebuchet_a or a tower door.'})
    add_t([('pike_rack_a', 'full')], 'pike_rack', [CY, 'gate', 'guardhouse'], 'arms', attach=('yard', 'wall_base', 'line_base'),
          pike_rack_a={'note': 'Eight pikes 4.2 long stood in a trestle rack 2.4 wide, one leant against its end: against a barracks or a curtain wall\'s town side.'})
    add_q([('statue_knight_a', 'knight')], 'statue', ['castle_yard', 'square', 'gate'],
          statue_knight_a={'front': True, 'note': 'A knight in a great helm on a moulded plinth 1.6 square, his hands on the pommel of a sword stood point down, '
                                                  'a kite shield at his side: 4.0 tall, the plaque facing out (-Z in glTF). Beside statue_a; for a castle yard or a gate.'})
