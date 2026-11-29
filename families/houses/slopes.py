# Houses on changes of level, run by build.py with its helpers in scope (exec'd, so it shares build.py's names):
# foundation walls that carry a house's plinth down to lower ground, whole bays and half bays (the ground's level
# edges fall on the 2.5 grid, which is the middle of a house's bay), the corner that wraps them, and undercroft
# bays a storey tall with a door, a window or an open arch onto the lower ground.
#
# Frame as a wall bay: origin the bottom centre of the outer face line at the LOWER ground, outer face +Y here
# (-Z in glTF). The house's own plinth stands on the top at the rise, so a house lifted onto a level keeps its
# pieces as built. Rises are the levels' steps: 1.20, 2.40 and 3.60 (an undercroft storey: a door's 2.6 under it).

FD_FACE = 0.24        # the body's face: between the plinth's body (0.20) and its cap (0.26), so the plinth sits on it
FD_TOP = 0.30         # the top course's lip, lit under the plinth
FD_FOOT = 0.36        # the footing course, partly buried
FD_BACK = -0.30       # the house wall's inner face

def fd_body(x0, x1, H, ends=False, holes=()):
    """A foundation run from x0 to x1, rise H: a footing course, rubble (role rubble, so a style takes it), a dressed
    top course. ends closes both ends (a half bay can stand beside a lower one). holes: [(xc, hw, sill, head(d))],
    the body built round them in 0.125 columns (as the bank fronts), so nothing is cut and no reveal is left raw."""
    p = []
    edges = sorted(set([round(x0 + i * (x1 - x0) / max(1, round((x1 - x0) / 0.125)), 4) for i in range(max(1, round((x1 - x0) / 0.125)) + 1)]
                       + [round(xc + s * hw, 4) for xc, hw, _, _ in holes for s in (-1, 1) if x0 < xc + s * hw < x1]))
    for a, b in zip(edges[:-1], edges[1:]):
        m = (a + b) / 2
        h = next(((sl, hd(min(abs(a - xc), abs(b - xc)))) for xc, hw, sl, hd in holes if abs(m - xc) < hw), None)
        if h is None:
            p += [('stone.001', (a, FD_BACK, -0.10), (b, FD_FOOT, 0.26), 'x'), ('stone', (a, FD_BACK, 0.26), (b, FD_FACE, H - 0.14), None)]
            continue
        lo, hi = h
        if lo > 0.27: p += [('stone.001', (a, FD_BACK, -0.10), (b, FD_FOOT, 0.26), 'x'), ('stone', (a, FD_BACK, 0.26), (b, FD_FACE, lo - 0.01), None)]
        if hi < H - 0.16: p.append(('stone', (a, FD_BACK, hi + 0.01), (b, FD_FACE, H - 0.14), None))
    p.append(('stone.001', (x0, FD_BACK, H - 0.14), (x1, FD_TOP, H - 0.005), 'x'))
    if ends:
        p.append(('stone', (x0, FD_BACK - 0.02, 0.26), (x1, FD_BACK, H - 0.14), None))   # back skin, seen past a step from inside a level's edge
    return p

def rect_hole(xc, w, sill, h): return (xc, w / 2, sill, lambda d: sill + h)
def arch_hole(xc, R, SP): return (xc, R, 0.0, lambda d: SP + math.sqrt(max(0.0, R * R - d * d)))

def fd_quoins(x, sx, H, y=FD_FACE):
    """Long and short dressed blocks up the end of a run at x (sx points into the run), on the face and the return."""
    out, z, k = [], 0.26, 0
    while z < H - 0.20:
        a = 0.42 if k % 2 == 0 else 0.26
        x0, x1 = sorted((x - 0.02 * sx, x + a * sx))
        out.append(('stone.001', (x0, FD_BACK, z), (x1, y + 0.03, min(H - 0.15, z + 0.38)), None))
        z += 0.40; k += 1
    return out

def fd_grate(xc, z0, w=0.56, h=0.30):
    """A cellar light: a low dark slot in a dressed frame, three iron bars."""
    p = [('ink', (xc - w / 2, -0.05, z0), (xc + w / 2, FD_FACE + 0.005, z0 + h), None),
         ('stone.001', (xc - w / 2 - 0.10, FD_BACK, z0 - 0.10), (xc + w / 2 + 0.10, FD_TOP, z0), 'x'),
         ('stone.001', (xc - w / 2 - 0.10, FD_BACK, z0 + h), (xc + w / 2 + 0.10, FD_TOP, z0 + h + 0.10), 'x')]
    for k in range(3):
        x = xc - w / 2 + w * (k + 1) / 4
        p.append(('steel', (x - 0.025, FD_FACE - 0.06, z0), (x + 0.025, FD_FACE - 0.01, z0 + h), 'z'))
    return p

def fd_window(xc, sill, w=0.70, h=0.90):
    """A small undercroft window: deep reveal, dressed sill and lintel, a casement far in, two iron bars."""
    p = [('blue.002', (xc - w / 2, -0.12, sill), (xc + w / 2, -0.10, sill + h), None),
         ('wood', (xc - w / 2, -0.12, sill), (xc + w / 2, -0.06, sill + 0.06), 'x'), ('wood', (xc - w / 2, -0.12, sill + h - 0.06), (xc + w / 2, -0.06, sill + h), 'x'),
         ('wood', (xc - 0.03, -0.12, sill), (xc + 0.03, -0.06, sill + h), 'z'),
         ('stone.001', (xc - w / 2 - 0.12, FD_BACK, sill - 0.12), (xc + w / 2 + 0.12, FD_TOP + 0.04, sill), 'x'),
         ('stone.001', (xc - w / 2 - 0.16, FD_BACK, sill + h), (xc + w / 2 + 0.16, FD_TOP, sill + h + 0.20), 'x')]
    for s in (-1, 1):
        p.append(('stone.001', (min(xc + s * w / 2, xc + s * (w / 2 + 0.12)), FD_BACK, sill), (max(xc + s * w / 2, xc + s * (w / 2 + 0.12)), FD_TOP, sill + h), 'z'))
        x = xc + s * w / 4
        p.append(('steel', (x - 0.025, FD_FACE - 0.10, sill), (x + 0.025, FD_FACE - 0.05, sill + h), 'z'))
    return p


def fd_arch(xc, R, SP, depth=1.10, ring=0.30, n=7, fill='ink'):
    """A round-headed opening: dressed jambs, voussoirs (the key proud), a dark interior 'depth' in, reveal sides."""
    p = []
    for s in (-1, 1):
        a, b = sorted((xc + s * (R - 0.01), xc + s * (R + 0.18)))
        p.append(('stone.001', (a, FD_BACK, 0.26), (b, FD_TOP, SP), 'z'))
    for i in range(n):
        a0, a1 = math.pi * i / n + 0.012, math.pi * (i + 1) / n - 0.012
        ro, y1 = (R + ring + 0.10, FD_TOP + 0.06) if i == n // 2 else (R + ring, FD_TOP)
        p.append(('pxz', 'stone.001', [(xc + r * math.cos(t), SP + r * math.sin(t)) for r, t in ((R, a0), (ro, a0), (ro, a1), (R, a1))], FD_BACK, y1))
    # the reveal and the dark beyond: side walls and a soffit of rubble, the back dark
    arc = [(xc + R * math.cos(math.pi * i / 10), SP + R * math.sin(math.pi * i / 10)) for i in range(11)]
    p.append(('pxz', fill, [(xc + R, 0.0)] + arc + [(xc - R, 0.0)], -depth - 0.04, -depth))
    for s in (-1, 1):
        a, b = sorted((xc + s * R, xc + s * (R + 0.06)))
        p.append(('stone', (a, -depth, 0.0), (b, FD_BACK, SP), None))
    return p

def fd_door(xc):
    """A round-headed plank door 1.20 x 2.60 deep in the reveal, battens, strap hinges, a ring; a step out front."""
    R, SP = 0.60, 2.20
    RL = R + 0.04
    arc = [(xc + RL * math.cos(math.pi * i / 8), SP + RL * math.sin(math.pi * i / 8)) for i in range(9)]
    return [('pxz', 'wood.001', [(xc + RL, 0.19)] + arc + [(xc - RL, 0.19)], -0.24, -0.18),
            ('wood.001', (xc - 0.56, -0.18, 0.55), (xc + 0.56, -0.14, 0.67), 'x'), ('wood.001', (xc - 0.56, -0.18, 1.90), (xc + 0.56, -0.14, 2.02), 'x'),
            ('ink', (xc - 0.54, -0.14, 0.58), (xc - 0.10, -0.12, 0.64), None), ('ink', (xc - 0.54, -0.14, 1.93), (xc - 0.10, -0.12, 1.99), None),
            ('steel', (xc + 0.36, -0.18, 1.20), (xc + 0.44, -0.10, 1.28), None),
            ('stone.001', (xc - R, FD_BACK, 0.14), (xc + R, 0.0, 0.20), 'x'),
            ('stone.001', (xc - 0.86, FD_FOOT, -0.04), (xc + 0.86, 0.70, 0.17), 'x')]

# ---------------------------------------------------------------- the way in from another level
# A stone outside stair in stair_ext_wood_a's frame (so either fits the same upper door), and a short bridge from a
# raised path across the area behind a house to its upper door, for a house whose back is dug into a bank.
SX_HL = HG + JETTY_RISE + 0.20          # the landing, as the wooden stair's: 3.70
def stair_stone():
    """A solid flight: rubble (role rubble) under a stepped soffit line, dressed treads, a raking parapet with a
    dressed coping, the landing over a round-headed recess (a store under the stair) faced on the outside."""
    HL, NS, L = SX_HL, 14, 3.40
    R, G = HL / NS, L / (NS - 1)
    p = [('stone', (-0.70, 0.0, 0.0), (0.70, 1.25, HL - 0.12), None),                                   # the landing's block
         ('stone.001', (-0.74, 0.0, HL - 0.12), (0.74, 1.29, HL), 'x'),                                  # the landing's flags, oversailing
         ('ink', (-0.42, 1.25, 0.04), (0.42, 1.262, 1.50), None),                                        # the store under it, a dark recess
         ('pxz', 'ink', [(-0.42, 1.50), (0.42, 1.50), (0.30, 1.80), (0.0, 1.92), (-0.30, 1.80)], 1.25, 1.262),
         ('stone.001', (-0.60, 1.25, 0.0), (-0.42, 1.30, 1.50), 'z'), ('stone.001', (0.42, 1.25, 0.0), (0.60, 1.30, 1.50), 'z')]
    for i in range(5):                                                                                   # its arch ring
        a0, a1 = math.pi * i / 5 + 0.02, math.pi * (i + 1) / 5 - 0.02
        p.append(('pxz', 'stone.001', [(0.42 * math.cos(a0), 1.50 + 0.42 * math.sin(a0)), (0.62 * math.cos(a0), 1.50 + 0.62 * math.sin(a0)),
                                       (0.62 * math.cos(a1), 1.50 + 0.62 * math.sin(a1)), (0.42 * math.cos(a1), 1.50 + 0.42 * math.sin(a1))], 1.25, 1.31))
    # the flight's mass: under each tread a block to the ground, so the side reads as a stepped wall
    for i in range(1, NS):
        z = HL - i * R; x0 = 0.70 + (i - 1) * G
        p += [('stone', (x0, 0.0, 0.0), (x0 + G, 1.25, z - 0.08), None),
              ('stone.001', (x0 - 0.02, 0.0, z - 0.08), (x0 + G + 0.02, 1.02, z), 'x')]                 # dressed tread with a nosing
    # the parapet on the open side, raking, and round the landing
    top = lambda x: (HL if x < 0.70 else HL - (x - 0.70) / L * HL) + 0.80
    p += [('pxz', 'stone', [(0.70, top(0.70) - 0.10), (0.70 + L, top(0.70 + L) - 0.10), (0.70 + L, 0.0), (0.70, HL - 0.30)], 1.02, 1.25),
          ('pxz', 'stone.001', [(0.70, top(0.70)), (0.70 + L + 0.04, top(0.70 + L)), (0.70 + L + 0.04, top(0.70 + L) - 0.12), (0.70, top(0.70) - 0.12)], 0.98, 1.29),
          ('stone', (-0.70, 1.02, HL), (0.70, 1.25, top(0) - 0.10), None),
          ('stone.001', (-0.74, 0.98, top(0) - 0.10), (0.74, 1.29, top(0) + 0.02), 'x'),
          ('stone.001', (0.66, 0.98, 0.0), (0.74 + L, 1.29, 0.20), 'x')]                                 # a footing course along the open side
    return p

def bridge_upper(kind):
    """A bridge from a raised path to an upper door: across the area behind a house (1.25), its deck level with the
    path at 0.30 over the upper floor, a threshold step down to the door. Stone: a flagged slab on a segmental arch with
    a parapet each side. Wood: planks on two beams, a post rail each side."""
    D, L = 0.30, 1.25 + 0.30           # the deck's top; it runs over the edge's coping 0.30
    if kind == 'stone':
        p = [('stone.001', (-0.70, 0.0, D - 0.14), (0.70, L, D), 'x'),
             ('ext', 'stone', [(0.0, D - 0.14), (L, D - 0.14), (L, D - 0.60), (1.10, D - 0.60), (0.62, D - 0.38), (0.20, D - 0.48), (0.0, D - 0.62)], -0.62, 0.62, 4),
             ('stone.001', (-0.42, -0.02, 0.0), (0.42, 0.18, 0.24), 'x')]                               # the threshold step
        for sx in (-1, 1):
            a, b = sorted((sx * 0.56, sx * 0.74))
            p += [('stone', (a, 0.10, D), (b, L, D + 0.72), None), ('stone.001', (a - 0.03, 0.08, D + 0.72), (b + 0.03, L + 0.02, D + 0.82), 'y')]
        return p
    p = [('wood.001', (-0.62, 0.0, D - 0.08), (0.62, L, D), 'y')]
    for x in (-0.48, 0.48):
        p.append(('wood', (x - 0.08, -0.04, D - 0.28), (x + 0.08, L, D - 0.08), 'y'))
    p.append(('wood', (-0.42, -0.02, 0.0), (0.42, 0.18, 0.20), 'x'))
    for sx in (-1, 1):
        a, b = sorted((sx * 0.56, sx * 0.66))
        for y in (0.14, L - 0.10):
            p.append(('wood', (a, y - 0.05, D), (b, y + 0.05, D + 0.95), 'z'))
        p += [('wood', (a - 0.01, 0.06, D + 0.88), (b + 0.01, L, D + 0.98), 'y'), ('wood', (a, 0.06, D + 0.42), (b, L, D + 0.48), 'y')]
    return p

# ---------------------------------------------------------------- hanging out over a terrace's edge
# A house on a terrace whose wall stands 1.25 out past the edge, over the drop, on a timber platform: a sole beam under
# the bay, joists running back into the terrace, planks under them, and two long raking struts down to stone pads on
# the retaining wall's face. Origin: the bay's at the HOUSE's floor (it hangs below it); the edge line is 1.25 in.
OV_EDGE = -1.25
def overhang_bay(x0, x1, struts):
    p = [('wood', (x0, -0.30, -0.22), (x1, 0.22, -0.005), 'x')]                                        # the sole beam the wall stands on
    n = max(2, int(round((x1 - x0) / 0.62)))
    for k in range(n):
        x = x0 + (k + 0.5) * (x1 - x0) / n
        p.append(('wood', (x - 0.08, OV_EDGE - 0.15, -0.42), (x + 0.08, 0.26, -0.22), 'y'))         # joists, their ends out past the beam
    p.append(('wood.001', (x0, OV_EDGE, -0.45), (x1, 0.16, -0.42), 'x'))                              # planks under them
    for x in struts:
        p += [('beam_y', 'wood', (OV_EDGE + 0.06, -1.70), (0.08, -0.42), 0.15, (x - 0.08, x + 0.08)),
              ('stone.001', (x - 0.20, OV_EDGE - 0.10, -1.90), (x + 0.20, OV_EDGE + 0.10, -1.66), None)]   # a pad on the wall's face
    return p

def found_pieces():
    P = []
    for H, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        if tag != 'h36': P.append(piece(f'plinth_found_{tag}_a', fd_body(-1.25, 1.25, H)))   # h36_a has its vent (below)
        P.append(piece(f'plinth_found_{tag}_half_a', fd_body(-0.625, 0.625, H, ends=True)))
        # the corner: both arms 1.25 from the footprint corner (outward +X and +Y), quoins up the arris
        arm_a = [('stone.001', (-1.25, FD_BACK, -0.10), (FD_FOOT, FD_FOOT, 0.26), 'x'), ('stone', (-1.25, FD_BACK, 0.26), (FD_FACE, FD_FACE, H - 0.14), None),
                 ('stone.001', (-1.25, FD_BACK, H - 0.14), (FD_TOP, FD_TOP, H - 0.005), 'x')]
        arm_b = [('stone.001', (FD_BACK, -1.25, -0.10), (FD_FOOT, FD_BACK, 0.26), 'y'), ('stone', (FD_BACK, -1.25, 0.26), (FD_FACE, FD_BACK, H - 0.14), None),
                 ('stone.001', (FD_BACK, -1.25, H - 0.14), (FD_TOP, FD_BACK, H - 0.005), 'y')]
        q = []
        z, k = 0.26, 0
        while z < H - 0.20:
            a, b = (0.44, 0.26) if k % 2 == 0 else (0.26, 0.44)
            q.append(('stone.001', (-a, FD_BACK, z), (FD_FACE + 0.03, FD_FACE + 0.03, min(H - 0.15, z + 0.38)), None))
            q.append(('stone.001', (FD_BACK, -b, z), (FD_FACE + 0.03, FD_BACK, min(H - 0.15, z + 0.38)), None))
            z += 0.40; k += 1
        P.append(piece(f'plinth_found_{tag}_corner_a', arm_a + arm_b + q))
    # h12_b: a cellar light under the bay's window
    P.append(piece('plinth_found_h12_b', fd_body(-1.25, 1.25, 1.20) + fd_grate(0.0, 0.56)))
    # h24_window_a: a low cellar window, barred
    P.append(piece('plinth_found_h24_window_a', fd_body(-1.25, 1.25, 2.40, holes=[rect_hole(0.0, 0.70, 1.00, 0.80)]) + fd_window(0.0, 1.00, 0.70, 0.80)))
    # h36: an undercroft storey. _a plain with a slit vent and put-log holes; _window_a; _door_a; _arch_a, an open cart arch
    P.append(piece('plinth_found_h36_a', fd_body(-1.25, 1.25, 3.60) + [
        ('ink', (-0.05, -0.05, 1.60), (0.05, FD_FACE + 0.005, 2.50), None),
        ('stone.001', (-0.16, FD_BACK, 1.48), (0.16, FD_TOP, 1.60), 'x'), ('stone.001', (-0.16, FD_BACK, 2.50), (0.16, FD_TOP, 2.62), 'x'),
        ('ink', (-0.86, FD_FACE - 0.01, 2.96), (-0.74, FD_FACE + 0.005, 3.08), None), ('ink', (0.74, FD_FACE - 0.01, 2.90), (0.86, FD_FACE + 0.005, 3.02), None)]))
    P.append(piece('plinth_found_h36_window_a', fd_body(-1.25, 1.25, 3.60, holes=[rect_hole(0.0, 0.70, 1.70, 0.90)]) + fd_window(0.0, 1.70)))
    P.append(piece('plinth_found_h36_door_a', fd_body(-1.25, 1.25, 3.60, holes=[arch_hole(0.0, 0.60, 2.20)]) + fd_arch(0.0, 0.60, 2.20, depth=0.30, fill='stone') + fd_door(0.0)))
    P.append(piece('plinth_found_h36_arch_a', fd_body(-1.25, 1.25, 3.60, holes=[arch_hole(0.0, 0.95, 1.95)]) + fd_arch(0.0, 0.95, 1.95, depth=1.10)
                   + [('stone.001', (-0.95, -1.10, -0.02), (0.95, FD_FOOT, 0.04), 'x')]))          # a sill of setts through the arch
    P.append(piece('plinth_overhang_a', overhang_bay(-1.25, 1.25, (-0.62, 0.62))))
    P.append(piece('plinth_overhang_corner_a', overhang_bay(-1.25, 0.22, (-0.62,)) + [
        ('wood', (-0.30, -1.25, -0.22), (0.22, -0.30, -0.005), 'y'),                                    # the side's sole beam
        ('wood', (-0.06, -1.40, -0.42), (0.10, 0.26, -0.22), 'y'),
        ('beam_y', 'wood', (OV_EDGE + 0.06, -1.70), (0.10, -0.42), 0.15, (-0.04, 0.12)),
        ('stone.001', (-0.16, OV_EDGE - 0.10, -1.90), (0.24, OV_EDGE + 0.10, -1.66), None)]))
    P.append(piece('stair_ext_stone_a', stair_stone()))
    P.append(piece('stair_bridge_stone_a', bridge_upper('stone')))
    P.append(piece('stair_bridge_wood_a', bridge_upper('wood')))
    return P

FOUND_NOTE = {
    'h12': 'one level (1.20)', 'h24': 'two levels (2.40)', 'h36': 'three levels (3.60): an undercroft storey under the house, a door\'s height to spare',
}
def found_meta(M):
    for H, tag in ((1.20, 'h12'), (2.40, 'h24'), (3.60, 'h36')):
        base = {'slot': 'foundation', 'rise': H, 'fits': 'under a ground-storey wall bay (plinth_rubble_a and what stands on it)',
                'origin': 'bottom centre of the outer face line at the LOWER ground; the house wall\'s bay (its plinth) stands on the top at the rise',
                'faces': {'outside': 'rubble on a footing course, a dressed top course lit under the plinth (-Z)'}}
        M[f'plinth_found_{tag}_a'] = dict(base, size=[2.5, H], open=['left', 'right'],
            note=f'a house\'s foundation wall down to lower ground, {FOUND_NOTE[tag]}: rubble (role rubble, so a style takes it) between a footing course and a dressed top course')
        M[f'plinth_found_{tag}_half_a'] = dict(base, size=[1.25, H], closed=['left', 'right'], variant_of=f'plinth_found_{tag}_a',
            note='half a bay, ends closed: the ground\'s level edges fall on the 2.5 grid, the middle of a house\'s bay, so a bay over a step stands on two halves of different rises')
        M[f'plinth_found_{tag}_corner_a'] = dict(base, slot='foundation_corner', size=[1.25, 1.25, H], origin='the footprint\'s outer corner at the lower ground, as wall_corner_out_a; turn it as that piece',
            outward=[[1, 0, 0], [0, 0, -1]], note='the foundation wrapping an outer corner, arms 1.25, quoins up the arris')
    M['plinth_found_h12_b'] = dict(M['plinth_found_h12_a'], variant_of='plinth_found_h12_a', note='one level, a barred cellar light in a dressed frame under the bay\'s middle')
    M['plinth_found_h24_window_a'] = dict(M['plinth_found_h24_a'], variant_of='plinth_found_h24_a', note='two levels, a small barred cellar window (0.70 x 0.80, sill 1.00)')
    h36 = M['plinth_found_h36_a']
    h36['note'] = 'an undercroft storey (3.60): rubble with a slit vent and put-log holes; the house stands on it at the street above'
    M['plinth_found_h36_window_a'] = dict(h36, variant_of='plinth_found_h36_a', note='an undercroft bay with a barred window (0.70 x 0.90, sill 1.70), the casement deep in')
    M['plinth_found_h36_door_a'] = dict(h36, variant_of='plinth_found_h36_a', hole='door_arched', note='an undercroft door onto the lower ground: round-headed plank door 1.20 x 2.60 in dressed jambs and voussoirs, a step out front',
        decor=[{'name': 'beside_door', 'at': g(-1.0, 0.30, 0.0), 'facing': OUT_DIR}, {'name': 'over_door_lamp', 'at': g(-0.98, FD_FACE, 2.45), 'facing': OUT_DIR}])
    M['plinth_found_h36_arch_a'] = dict(h36, variant_of='plinth_found_h36_a', note='an open arch 1.90 wide, 2.90 high into the undercroft (a store, a byre, a cart bay as in a bank barn): dark within, setts through it')

    OV = ('a house\'s wall hanging out 1.25 past a terrace\'s edge on a timber platform: a sole beam, joists running back into the terrace, planks under them, '
          'long raking struts down to stone pads on the retaining wall\'s face (1.70 down). Origin: the wall\'s at the HOUSE\'s floor; the edge line is 1.25 in. onGround(..., { overhang: true }) places it')
    M['plinth_overhang_a'] = {'slot': 'foundation', 'size': [2.5, 1.9], 'reach': 1.25, 'origin': 'bottom centre of the wall bay\'s outer face, at the house\'s floor; it hangs below', 'note': f'{OV}: one bay, two struts'}
    M['plinth_overhang_corner_a'] = {'slot': 'foundation_corner', 'size': [1.47, 1.47, 1.9], 'origin': 'the footprint\'s outer corner at the house\'s floor, as wall_corner_out_a; turn it as that piece',
        'outward': [[1, 0, 0], [0, 0, -1]], 'note': f'{OV}: the corner, both arms on beams, a strut under the corner post'}
    M['stair_ext_stone_a'] = {'slot': 'extension', 'size': [4.2, round(SX_HL + 0.82, 2)], 'reach': 1.29, 'variant_of': 'stair_ext_wood_a',
        'origin': 'ground below the landing wall edge, on the upper wall face plane; flight runs down along +X (as stair_ext_wood_a)',
        'note': 'a solid stone outside stair to an upper door (door_upper_a): landing at 3.70 on a block with a round-headed store under it, 13 dressed treads, '
                'a raking parapet with a dressed coping on the open side; rubble in role rubble, so a style takes it',
        'decor': [{'name': 'landing', 'at': g(0, 0.62, SX_HL), 'facing': [0, 1, 0]}, {'name': 'beside_door', 'at': g(0.0, 1.50, 0.0), 'facing': OUT_DIR}]}
    for k, kn in (('stone', 'a flagged slab on a segmental arch, a parapet each side'), ('wood', 'planks on two beams, a post rail each side')):
        M[f'stair_bridge_{k}_a'] = {'slot': 'extension', 'storey': 'upper', 'fits': 'door_upper_a', 'size': [1.48, 1.12], 'reach': 1.55,
            **({'variant_of': 'stair_bridge_stone_a'} if k == 'wood' else {}),
            'origin': 'upper bay origin (as door_upper_a): bottom centre of the upper wall\'s outer face, at the upper floor; it runs out along -Z',
            'note': f'a bridge to an upper door from a raised path: across the 1.25 area between a house\'s wall and a level\'s edge, its deck at 0.30 over the upper '
                    f'floor (a flush house on the lower ground: 3.30 + 0.30 = the 3.60 level), 0.30 onto the edge\'s coping, a threshold step down to the door: {kn}',
            'decor': [{'name': 'deck', 'at': g(0, 0.80, 0.30), 'facing': [0, 1, 0]}]}

def found_layer(name):
    return 'ground' if name.startswith('plinth_found_') else None
