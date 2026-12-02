"""Family: attachments. Things fixed to a building at a decoration point: lanterns,
hanging signs, awnings, window boxes, downpipes, ivy, firewood and benches against a wall.
See docs/brief-attachments.md and README.md (here) for how a generator places them.

  python3 families/attachments/draw.py          (the drawings -> textures/attachments/)
  blender -b -P families/attachments/build.py   (or: make build FAMILY=attachments)

Frame (Blender, Z up): a piece's origin is its mounting point, and it faces out of the wall like
a wall piece: +Y here, -Z in glTF. For wall_base pieces (ivy, firewood, benches) the origin is the
wall_base point, the front edge of the plinth cap, 0.48 up and 0.26 proud of the plaster: the
ground is at z = -0.48 and the plaster at y = -0.26. For corner_base pieces (downpipes) the origin
is the corner_base point on the ground, 0.42 out from the corner on the diagonal.

Pieces (each rebuilt by hand; references: Quaternius Fantasy Props Lantern_Wall, Banner_*;
Medieval Village Prop_Vine*; a village pack's inn sign, window box and bench):
- lanterns: wall_lantern_a (hanging), lantern_wall_b (standing on a bracket), lantern_wall_c (caged, on a board)
- hanging signs: sign_hanging_a (board, cup), sign_hanging_b (shield, hammer), sign_hanging_c (cask);
  sign_board_a (a flat name board over a shop)
- awnings: awning_cloth_a (green), awning_cloth_b (red), awning_cloth_c (blue, short), awning_plank_a (door hood)
- window boxes: window_box_flowers_a, window_box_flowers_b (blue and white), window_box_herbs_a (clay trough)
- downpipes: downpipe_a (one storey), downpipe_jetty_a (two storeys, stepping out under the jetty),
  downpipe_barrel_a (one storey, into a rain barrel)
- ivy: ivy_a (to the sill), ivy_b (to the top plate), ivy_c (low and wide); ivy_top_a, ivy_top_b (over a wall top, down both faces)
- firewood: firewood_a (a long stack), firewood_b (a short stack and a chopping block)
- benches: bench_a (planks), bench_b (stone)
- lantern strings: lantern_string_a (2.5), _b (4.0), _c (5.0): paper lanterns on a line across a lane
- across a lane: awning_span_a (a striped cloth slung between facing upper storeys, 5.0 span)
- clocks: clock_face_a (a round dial in a stone surround, for a gable or a tower face), clock_face_hooded_a (under a pent hood)
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
sys.path.insert(0, os.path.join(HERE, '..', 'props'))
from kitlib import *
from parts import *     # hull parts: lathe, ring, hull, rod, make (families/props/parts.py)

MATS.update({   # the attachments drawings, numbered in the attachments range .4xx
    'red.401': 'attachments/canvas_red', 'blue.401': 'attachments/canvas_blue', 'bone.401': 'attachments/canvas_cream',
    'roof.401': 'attachments/terracotta', 'pine.401': 'attachments/ivy', 'grass.401': 'attachments/herbs',
    'wood.401': 'attachments/endgrain', 'blue.402': 'attachments/water', 'pine.402': 'attachments/moss', 'purple.401': 'attachments/wisteria', 'red.402': 'attachments/roses',
    'bone.402': None, 'ink.401': None,   # flat: the clock's dial and hands (the plaster and glass drawings would read as noise)
    'blue.403': None,   # flat blue cloth (no drawing): the street banner, where the canvas stripes read as an awning
})
IRON, TIMBER, PLANK, IVY, END = 'steel', 'wood', 'wood.001', 'pine.401', 'wood.401'
BARK_A = 'wood'
META = {'pieces': {}}
P = lambda name, parts: make(name, parts, META)

# ---------------------------------------------------------------- the first set (kept as they were)
def wall_lantern_a():
    """Wall plate, iron arm and strut, a lantern with glowing glass hanging from the arm's end."""
    return [(IRON, (-0.07, 0.0, -0.12), (0.07, 0.03, 0.12), None),            # wall plate
            (IRON, (-0.025, 0.03, 0.04), (0.025, 0.42, 0.09), None),          # arm
            ('beam_y', IRON, (0.03, -0.10), (0.30, 0.06), 0.035, (-0.02, 0.02)),   # strut under the arm
            (IRON, (-0.02, 0.36, -0.06), (0.02, 0.40, 0.04), None),           # hanger
            (IRON, (-0.11, 0.27, -0.12), (0.11, 0.49, -0.06), None),          # lantern roof
            (IRON, (-0.04, 0.34, -0.06), (0.04, 0.42, -0.02), None),          # finial
            ('glow', (-0.08, 0.30, -0.36), (0.08, 0.46, -0.12), None),        # glass (lit)
            (IRON, (-0.10, 0.28, -0.40), (0.10, 0.48, -0.36), None)]          # base

def window_box_flowers_a():
    """Under a window sill: a plank box, then clumps of red and gold flower heads over leaves."""
    wb = [(PLANK, (-0.52, 0.26, 1.24), (0.52, 0.48, 1.42), 'x'), (TIMBER, (-0.55, 0.25, 1.40), (0.55, 0.50, 1.43), 'x')]
    for fx, fy, col, hgt in [(-0.42, 0.37, 'red.001', 0.14), (-0.27, 0.42, 'gold', 0.10), (-0.13, 0.33, 'red.001', 0.16),
                             (0.02, 0.40, 'red.001', 0.12), (0.17, 0.35, 'gold', 0.15), (0.31, 0.41, 'red.001', 0.11), (0.44, 0.34, 'gold', 0.13)]:
        wb.append(('grass', (fx - 0.07, fy - 0.07, 1.43), (fx + 0.07, fy + 0.07, 1.43 + hgt * 0.6), None))
        wb.append((col, (fx - 0.045, fy - 0.045, 1.43 + hgt * 0.6), (fx + 0.045, fy + 0.045, 1.43 + hgt), None))
    return wb

def bracket(reach=1.05):
    """The iron bracket every hanging sign shares: wall plate, arm out from the wall, diagonal stay."""
    return [(IRON, (-0.06, 0.0, -0.20), (0.06, 0.03, 0.10), None),
            (IRON, (-0.025, 0.03, 0.02), (0.025, reach, 0.07), None),
            ('beam_y', IRON, (0.03, -0.18), (0.70, 0.02), 0.035, (-0.02, 0.02))]

def sign_hanging_a():
    return bracket() + [
        (IRON, (-0.015, 0.40, -0.12), (0.015, 0.43, 0.02), None), (IRON, (-0.015, 0.92, -0.12), (0.015, 0.95, 0.02), None),   # hangers
        (PLANK, (-0.035, 0.32, -0.62), (0.035, 1.02, -0.12), 'y'),                                                           # board
        (TIMBER, (-0.05, 0.30, -0.64), (0.05, 1.04, -0.60), 'y'), (TIMBER, (-0.05, 0.30, -0.14), (0.05, 1.04, -0.10), 'y'),   # frame
        ('gold', (-0.045, 0.55, -0.48), (0.045, 0.79, -0.26), None), ('gold', (-0.045, 0.63, -0.52), (0.045, 0.71, -0.48), None)]   # a gold cup

def awning_a():
    aw = [('ext', 'cloth', [(0.02, 0.0), (1.10, -0.42), (1.10, -0.38), (0.02, 0.04)], -1.15, 1.15, 0),
          ('beam_y', IRON, (0.05, -0.30), (1.05, -0.44), 0.03, (-1.05, -0.99)),
          ('beam_y', IRON, (0.05, -0.30), (1.05, -0.44), 0.03, (0.99, 1.05))]
    for i in range(9):
        cx = -1.0 + i * 0.25
        aw.append(('cloth', (cx - 0.11, 1.08, -0.62), (cx + 0.11, 1.12, -0.40), None))
    return aw

# ---------------------------------------------------------------- lanterns
def lantern_b():
    """A lantern standing on the end of a short bracket, with a pyramid roof and a ring on top."""
    c = 0.30
    return [(IRON, (-0.07, 0.0, -0.20), (0.07, 0.03, 0.10), None),                                  # wall plate
            (IRON, (-0.03, 0.03, -0.08), (0.03, c + 0.06, -0.03), None),                            # arm
            rod(IRON, (0.03, -0.18), (c - 0.06, -0.07), 0.045, (-0.022, 0.022), plane='y'),        # stay
            (IRON, (-0.10, c - 0.10, -0.03), (0.10, c + 0.10, 0.01), None),                         # base
            ('glow', (-0.075, c - 0.075, 0.01), (0.075, c + 0.075, 0.20), None),                    # glass
            *[(IRON, (sx * 0.085 - 0.022, c + sy * 0.085 - 0.022, 0.01), (sx * 0.085 + 0.022, c + sy * 0.085 + 0.022, 0.20), None)
              for sx in (-1, 1) for sy in (-1, 1)],                                                 # corner posts
            hull(IRON, [(-0.12, c - 0.12, 0.20), (0.12, c - 0.12, 0.20), (-0.12, c + 0.12, 0.20), (0.12, c + 0.12, 0.20),
                        (-0.12, c - 0.12, 0.23), (0.12, c - 0.12, 0.23), (-0.12, c + 0.12, 0.23), (0.12, c + 0.12, 0.23),
                        (-0.02, c - 0.02, 0.34), (0.02, c - 0.02, 0.34), (-0.02, c + 0.02, 0.34), (0.02, c + 0.02, 0.34)]),   # roof
            (IRON, (-0.045, c - 0.02, 0.34), (0.045, c + 0.02, 0.42), None)]                        # ring

def lantern_c():
    """A caged lamp close to the wall on a plank backboard, with an iron hood: for low walls and porches."""
    return [(PLANK, (-0.13, 0.0, -0.24), (0.13, 0.05, 0.22), 'z'),                                   # backboard
            ('glow', (-0.075, 0.07, -0.11), (0.075, 0.19, 0.09), None),                              # glass
            (IRON, (-0.095, 0.05, -0.15), (0.095, 0.21, -0.11), None),                               # base band
            (IRON, (-0.095, 0.05, 0.09), (0.095, 0.21, 0.12), None),                                 # top band
            (IRON, (-0.022, 0.19, -0.11), (0.022, 0.23, 0.09), None),                                # front bar
            (IRON, (-0.095, 0.10, -0.11), (-0.06, 0.15, 0.09), None), (IRON, (0.06, 0.10, -0.11), (0.095, 0.15, 0.09), None),   # side bars
            hull(IRON, [(-0.12, 0.05, 0.12), (0.12, 0.05, 0.12), (-0.12, 0.25, 0.12), (0.12, 0.25, 0.12),
                        (-0.10, 0.05, 0.22), (0.10, 0.05, 0.22)])]                                    # hood

LIGHT = '#ffc070'
# ---------------------------------------------------------------- signs
def sign_hanging_b():
    """A red shield hung from the bracket, edge-on to the wall, with a gold hammer on both faces."""
    shield = [(0.30, -0.10), (0.96, -0.10), (0.96, -0.44), (0.63, -0.74), (0.30, -0.44)]
    return bracket() + [
        (IRON, (-0.015, 0.40, -0.12), (0.015, 0.43, 0.02), None), (IRON, (-0.015, 0.86, -0.12), (0.015, 0.89, 0.02), None),
        ('ext', 'red', shield, -0.035, 0.035, 2),
        ('ext', TIMBER, [(0.28, -0.08), (0.98, -0.08), (0.98, -0.13), (0.28, -0.13)], -0.05, 0.05, 2),     # top rail
        ('gold', (-0.048, 0.59, -0.58), (0.048, 0.67, -0.24), None),                                       # hammer handle
        ('gold', (-0.048, 0.48, -0.31), (0.048, 0.78, -0.21), None)]                                       # hammer head

def sign_hanging_c():
    """A wine or ale cask hung on two chains under the bracket: the tavern's sign."""
    prof = [(0.38, 0.15), (0.62, 0.20), (0.86, 0.15)]
    ps = bracket() + [(IRON, (-0.02, 0.48, -0.30), (0.02, 0.52, 0.02), None), (IRON, (-0.02, 0.72, -0.30), (0.02, 0.76, 0.02), None)]
    ps.append(lathe(PLANK, prof, 8, axis='y', c=(0, 0, -0.48), grain=2))
    for y0 in (0.44, 0.74):
        ps.append(lathe(IRON, [(y0, 0.19), (y0 + 0.06, 0.19)], 8, axis='y', c=(0, 0, -0.48), grain=0))
    ps.append(lathe(END, [(0.855, 0.12), (0.875, 0.12)], 8, axis='y', c=(0, 0, -0.48), grain=0))     # the head, with a tap
    ps.append((IRON, (-0.03, 0.87, -0.60), (0.03, 0.93, -0.54), None))
    return ps

def sign_board_a():
    """A long name board on two brackets, flat to the wall, gold letters painted on: over a shop."""
    ps = [(TIMBER, (sx - 0.05, 0.0, -0.02), (sx + 0.05, 0.15, 0.38), 'z') for sx in (-0.62, 0.62)]          # brackets
    ps += [(PLANK, (-0.85, 0.15, 0.0), (0.85, 0.21, 0.36), 'x'),
           (TIMBER, (-0.90, 0.14, -0.04), (0.90, 0.23, 0.02), 'x'), (TIMBER, (-0.90, 0.14, 0.34), (0.90, 0.23, 0.40), 'x'),   # frame
           (TIMBER, (-0.90, 0.14, 0.02), (-0.84, 0.23, 0.34), 'z'), (TIMBER, (0.84, 0.14, 0.02), (0.90, 0.23, 0.34), 'z')]
    for x0, x1, z0, z1 in ((-0.70, -0.62, 0.10, 0.26), (-0.56, -0.40, 0.10, 0.16), (-0.56, -0.48, 0.16, 0.26), (-0.34, -0.26, 0.10, 0.26),
                           (-0.20, -0.04, 0.10, 0.16), (-0.20, -0.04, 0.20, 0.26), (0.04, 0.12, 0.10, 0.26), (0.18, 0.34, 0.15, 0.21),
                           (0.40, 0.48, 0.10, 0.26), (0.54, 0.70, 0.20, 0.26), (0.58, 0.66, 0.10, 0.20)):
        ps.append(('gold', (x0, 0.205, z0), (x1, 0.225, z1), None))                                     # letters, 2+ texels
    return ps

# ---------------------------------------------------------------- awnings
def awning_stripes(a, b, half=1.15, reach=1.10, drop=0.42, n=9):
    """Cloth in stripes of two ramps sloping out on two iron rods, with a pointed valance."""
    poly = [(0.02, 0.0), (reach, -drop), (reach, -drop + 0.04), (0.02, 0.04)]
    w = 2 * half / n
    ps = [('beam_y', IRON, (0.05, -0.30), (reach - 0.05, -drop - 0.02), 0.03, (-half + 0.10, -half + 0.16)),
          ('beam_y', IRON, (0.05, -0.30), (reach - 0.05, -drop - 0.02), 0.03, (half - 0.16, half - 0.10))]
    for i in range(n):
        x0, x1 = -half + i * w, -half + (i + 1) * w
        m = a if i % 2 == 0 else b
        ps.append(('ext', m, poly, x0, x1, 4, (i == 0, i == n - 1)))
        ps.append(('pxz', m, [(x0, -drop + 0.02), (x1, -drop + 0.02), (x1, -drop - 0.16), ((x0 + x1) / 2, -drop - 0.24), (x0, -drop - 0.16)],
                   reach - 0.03, reach + 0.01, 3))
    return ps

def awning_plank():
    """A door hood: a pent roof of planks on two timber brackets with diagonal braces."""
    ps = [('ext', PLANK, [(0.0, 0.02), (0.72, -0.26), (0.72, -0.20), (0.0, 0.08)], -0.82, 0.82, 4),
          (TIMBER, (-0.86, 0.66, -0.30), (0.86, 0.74, -0.20), 'x')]                                       # fascia
    for x in (-0.70, 0.70):
        ps += [(TIMBER, (x - 0.05, 0.0, -0.70), (x + 0.05, 0.10, 0.02), 'z'),                             # wall post
               (TIMBER, (x - 0.05, 0.0, -0.06), (x + 0.05, 0.70, 0.02), 'y'),                             # bearer
               rod(TIMBER, (0.06, -0.62), (0.58, -0.06), 0.08, (x - 0.04, x + 0.04), plane='y')]          # brace
    return ps

# ---------------------------------------------------------------- window boxes (origin: the window hole's bottom centre)
def window_box(kind):
    if kind == 'blue':
        wb = [(PLANK, (-0.52, 0.26, 1.24), (0.52, 0.48, 1.42), 'x'), ('blue', (-0.55, 0.25, 1.40), (0.55, 0.50, 1.43), 'x')]
        for fx, fy, col, hgt in [(-0.43, 0.36, 'blue.401', 0.13), (-0.29, 0.42, 'bone.401', 0.16), (-0.14, 0.34, 'blue.401', 0.11),
                                 (0.00, 0.41, 'bone.401', 0.14), (0.15, 0.35, 'blue.401', 0.16), (0.29, 0.42, 'bone.401', 0.12), (0.43, 0.35, 'blue.401', 0.14)]:
            wb.append(('grass', (fx - 0.07, fy - 0.07, 1.43), (fx + 0.07, fy + 0.07, 1.43 + hgt * 0.6), None))
            wb.append((col, (fx - 0.05, fy - 0.05, 1.43 + hgt * 0.6), (fx + 0.05, fy + 0.05, 1.43 + hgt), None))
        return wb
    # a clay trough of herbs on two iron brackets
    wb = [hull('roof.401', [(-0.50, 0.28, 1.26), (0.50, 0.28, 1.26), (-0.50, 0.46, 1.26), (0.50, 0.46, 1.26),
                            (-0.54, 0.25, 1.44), (0.54, 0.25, 1.44), (-0.54, 0.50, 1.44), (0.54, 0.50, 1.44)], 1)]
    wb += [(IRON, (x - 0.025, 0.20, 1.20), (x + 0.025, 0.42, 1.25), None) for x in (-0.32, 0.32)]
    for x0, x1, y0, y1, h in ((-0.48, -0.26, 0.29, 0.45, 0.16), (-0.28, -0.08, 0.31, 0.48, 0.24), (-0.10, 0.12, 0.28, 0.44, 0.13),
                              (0.10, 0.30, 0.30, 0.47, 0.21), (0.28, 0.49, 0.28, 0.45, 0.15)):
        wb.append(lathe('grass.401', [(1.43, 0.0 + (x1 - x0) * 0.45), (1.43 + h * 0.6, (x1 - x0) * 0.55), (1.43 + h, (x1 - x0) * 0.25)], 6,
                        c=((x0 + x1) / 2, (y0 + y1) / 2, 0), sy=0.8, grain=0))
    return wb

# ---------------------------------------------------------------- downpipes (origin: corner_base, on the ground)
def pipe(z0, z1, y=0.0):
    return (IRON, (-0.05, y - 0.05, z0), (0.05, y + 0.05, z1), 'z')

def head(z, y=0.0):
    """The rainwater head at the top of a downpipe, under the eave."""
    return hull(IRON, [(-0.07, y - 0.07, z), (0.07, y - 0.07, z), (-0.07, y + 0.07, z), (0.07, y + 0.07, z),
                       (-0.13, y - 0.13, z + 0.22), (0.13, y - 0.13, z + 0.22), (-0.13, y + 0.13, z + 0.22), (0.13, y + 0.13, z + 0.22)])

def clips(zs, y=0.0):
    return [(IRON, (-0.07, y - 0.13, z), (0.07, y + 0.07, z + 0.05), None) for z in zs]

def shoe():
    """The foot of the pipe, kicked out to throw water clear of the wall."""
    return rod(IRON, (0.0, 0.26), (0.20, 0.06), 0.10, (-0.05, 0.05), plane='y')

def downpipe(kind):
    if kind == 'one':
        return [pipe(0.22, 3.60), head(3.58), shoe()] + clips((1.2, 2.5))
    if kind == 'jetty':   # the upper corner is 0.45 out on both walls: 0.64 out on the diagonal
        J = 0.64
        return ([pipe(0.22, 3.62), shoe(), rod(IRON, (0.0, 3.58), (J, 4.20), 0.10, (-0.05, 0.05), plane='y'),
                 pipe(4.16, 6.94, J), head(6.92, J)] + clips((1.2, 2.5)) + clips((5.2, 6.3), J))
    if kind == 'barrel':  # into a rain barrel standing in front of the corner
        by = 0.30
        ps = [pipe(1.25, 3.60), head(3.58), rod(IRON, (0.0, 1.30), (by, 1.04), 0.10, (-0.05, 0.05), plane='y')] + clips((2.4,))
        prof = [(0.0, 0.25), (0.42, 0.29), (0.84, 0.25)]
        ps += [shift_hull(p, 0, by) for p in ring(PLANK, prof, 0.045)]
        ps.append(shift_hull(lathe(PLANK, [(0.0, 0.24), (0.06, 0.25)]), 0, by))
        ps.append(shift_hull(lathe('blue.402', [(0.66, 0.24), (0.70, 0.245)], grain=0), 0, by))
        for z0 in (0.12, 0.62):
            ps += [shift_hull(p, 0, by) for p in ring(IRON, [(z0, 0.30), (z0 + 0.08, 0.30)], 0.04, grain=0)]
        return ps

def shift_hull(p, dx, dy, dz=0.0):
    return ('hull', p[1], [(x + dx, y + dy, z + dz) for x, y, z in p[2]], p[3])

# ---------------------------------------------------------------- wall_base pieces (ground at z = -0.48, plaster at y = -0.26)
G = -0.48
# Ivy: small flat leaves (0.16-0.24 across, 0.05 thick) strung along stems on the wall face,
# each leaf at its own depth (0.15+ off the plaster, in front of the timbers at -0.12), so leaves
# overlap without sharing faces. Stems are polylines (x, z); leaves are placed along them with a
# seeded jitter. This replaced the box clumps after the vegetation test (FINDINGS.md there).
def lcg(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return s[0] / 0x7fffffff
    return r

def ivy(stems, seed, spacing=0.09):
    j = lcg(seed); ps = []
    for st in stems:
        for (x0, z0), (x1, z1) in zip(st, st[1:]):
            ps.append(rod(TIMBER, (x0, z0), (x1, z1), 0.045, (-0.13, -0.085)))
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / spacing))
            for k in range(n):
                t = k / n; x = x0 + (x1 - x0) * t + (j() - 0.5) * 0.3; z = z0 + (z1 - z0) * t + (j() - 0.5) * 0.12
                if z < 0.02: continue
                w = 0.08 + 0.04 * j(); yf = -0.10 + 0.09 * j()
                ps.append(hull(IVY if j() > 0.3 else 'grass.401', [(x - w, yf - 0.05, z), (x + w, yf - 0.05, z + 0.02), (x, yf - 0.05, z + w * 1.3), (x, yf - 0.05, z - w),
                                                                     (x - w * 0.6, yf, z), (x + w * 0.6, yf, z + 0.02), (x, yf, z + w * 0.8)]))
    j2 = lcg(seed + 1)   # the roots: a leafy mound in front of the plinth
    pts = [(0.24 * dx * (0.8 + 0.4 * j2()), 0.05 + 0.2 * dy * (0.8 + 0.4 * j2()), max(G, -0.30 + 0.2 * dz * (0.8 + 0.4 * j2())))
           for dx, dy, dz in [(math.cos(a) * math.sqrt(1 - zz * zz), math.sin(a) * math.sqrt(1 - zz * zz), zz) for k in range(14) for zz, a in [(1 - 2 * (k + 0.5) / 14, k * 2.4)]]]
    ps.append(hull(IVY, pts))
    return ps

IVY_A = [[(0.0, -0.40), (0.05, 0.35), (-0.10, 0.85), (0.02, 1.30)], [(0.0, 0.05), (0.32, 0.55), (0.40, 1.05)], [(0.0, 0.15), (-0.36, 0.60), (-0.42, 1.00)]]
IVY_B = [[(0.0, -0.40), (0.05, 0.40), (-0.10, 1.30), (0.05, 2.20), (-0.05, 3.10)], [(0.0, 0.0), (0.45, 0.60), (0.55, 1.40), (0.70, 2.00), (0.55, 2.60)],
         [(0.0, 0.2), (-0.50, 0.80), (-0.60, 1.60), (-0.45, 2.20), (-0.55, 2.80)]]
IVY_C = [[(0.0, -0.40), (-0.30, 0.20), (-0.70, 0.40), (-0.85, 0.55)], [(0.0, -0.40), (0.30, 0.25), (0.65, 0.45), (0.85, 0.50)],
         [(0.0, -0.20), (-0.05, 0.55), (0.10, 0.70)]]

# Ivy over a wall top (request ivy_top_a): the origin is on the wall top's centre line. A leafy mat
# lies over the top and curtains hang down both faces, each stem its own length so the lower edge is
# ragged. Leaves stand 0.15-0.30 off the centre line, so one piece fits walls 0.30 (the ruin bays) to
# 0.45 (the low wall) thick: on the thinner wall they stand clear, on the thicker the deepest show.
def ivy_top(W, drops, seed, mounds, off=0.17):
    j = lcg(seed); ps = []
    def leaf(x, z, s, w):
        yf = s * (off + 0.13 * j())
        b = yf - s * 0.05
        return hull(IVY if j() > 0.3 else 'grass.401', [(x - w, b, z), (x + w, b, z + 0.02), (x, b, z + w * 1.3), (x, b, z - w),
                                                        (x - w * 0.6, yf, z), (x + w * 0.6, yf, z + 0.02), (x, yf, z + w * 0.8)])
    for s, side in ((1, drops[0]), (-1, drops[1])):
        for x, L, lean in side:
            ys = (off - 0.05, off + 0.03) if s > 0 else (-off - 0.03, -off + 0.05)
            ps.append(rod(TIMBER, (x, 0.02), (x + lean * 0.8, -L * 0.8), 0.045, ys))   # stops short of the last leaves                                 # the hanging stem
            ps.append(rod(TIMBER, (0.0, 0.07), (s * (off + 0.03), 0.0), 0.045, (x - 0.022, x + 0.022), plane='y'))   # over the edge
            n = max(2, int(L / 0.085))
            for k in range(n + 1):
                t = k / n
                xx = x + lean * t + (j() - 0.5) * 0.26 * (1.0 - 0.5 * t)
                zz = -L * t + (j() - 0.5) * 0.08
                ps.append(leaf(xx, zz, s, (0.08 + 0.04 * j()) * (1.0 - 0.3 * t)))
    for x0, x1, h in mounds:   # the mat on the top: low leafy mounds, then single leaves lying on them
        pts = []
        for k in range(12):
            a = k * 2.4; r = 0.8 + 0.4 * j()
            pts.append(((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(a) * r, 0.26 * math.sin(a) * r, -0.06))
        pts += [((x0 + x1) / 2 + (x1 - x0) * (j() - 0.5) * 0.6, 0.16 * (j() - 0.5), h * (0.8 + 0.2 * j())) for _ in range(4)]
        ps.append(hull(IVY, pts))
    for k in range(int(W / 0.11)):
        x = -W / 2 + 0.12 + (W - 0.24) * j(); y = (j() - 0.5) * 0.50; z = 0.04 + 0.10 * j(); w = 0.07 + 0.04 * j()
        ps.append(hull(IVY if j() > 0.35 else 'grass.401', [(x - w, y - w * 0.8, z), (x + w, y - w * 0.6, z + 0.02), (x, y + w, z + 0.01),
                                                             (x - w * 0.5, y - w * 0.3, z + 0.05), (x + w * 0.5, y, z + 0.05)]))
    return ps

# (x, hang length, lean) per stem, the outer face then the inner
IVY_TOP_A = ([(-1.00, 0.55, 0.05), (-0.70, 1.05, -0.08), (-0.40, 0.75, 0.04), (-0.10, 1.30, 0.06), (0.22, 0.90, -0.05), (0.52, 1.15, 0.08), (0.85, 0.60, -0.04), (1.05, 0.35, 0.03)],
             [(-0.95, 0.70, -0.04), (-0.60, 0.45, 0.05), (-0.30, 1.10, -0.06), (0.05, 0.80, 0.04), (0.40, 1.25, -0.05), (0.75, 0.70, 0.06), (1.02, 0.40, -0.03)])
IVY_TOP_B = ([(-0.48, 0.40, 0.04), (-0.20, 0.75, -0.05), (0.10, 0.55, 0.05), (0.42, 0.70, -0.04)],
             [(-0.42, 0.65, -0.04), (-0.10, 0.35, 0.05), (0.18, 0.72, -0.05), (0.46, 0.45, 0.03)])

def logs(cols, rows, x0=0.0, D=0.52, y0=0.04):
    """A stack of split logs running into the wall (along Y), so their sawn ends face the street.
    rows bottom up; each row a list of log radii left to right, starting at x0."""
    ps, z = [], G + 0.06
    for k, row in enumerate(rows):
        r0 = max(row); x = x0 + (0.0 if k % 2 == 0 else r0)
        for j, r in enumerate(row):
            cx, cz = x + r, z + r
            d = D - (0.05 if (j + k) % 3 == 1 else 0.0)                              # some logs stop short
            ps.append(lathe(TIMBER, [(y0, r), (y0 + d, r)], 6, axis='y', c=(cx, 0, cz), grain=2))
            ps.append(lathe(END, [(y0 + d - 0.004, r - 0.012), (y0 + d + 0.012, r - 0.012)], 6, axis='y', c=(cx, 0, cz), grain=0))
            x += 2 * r + 0.005
        z += 2 * r0 * 0.86
    return ps

def firewood(kind):
    if kind == 'long':
        W = 1.40
        ps = logs(0, [[0.10, 0.11, 0.10, 0.10, 0.11, 0.10, 0.10], [0.11, 0.10, 0.10, 0.11, 0.10, 0.10], [0.10, 0.11, 0.10, 0.10, 0.11, 0.10, 0.10],
                      [0.10, 0.10, 0.11, 0.10, 0.10, 0.10], [0.11, 0.10, 0.10, 0.11, 0.10]], x0=-W / 2 + 0.02)
        ps += [(TIMBER, (-W / 2, 0.08, G), (W / 2, 0.16, G + 0.06), 'x'), (TIMBER, (-W / 2, 0.42, G), (W / 2, 0.50, G + 0.06), 'x')]   # bearers
        for sx in (-1, 1):
            for yy in (0.10, 0.50):
                ps.append((TIMBER, (sx * (W / 2 + 0.06) - 0.04, yy - 0.04, G), (sx * (W / 2 + 0.06) + 0.04, yy + 0.04, G + 1.00), 'z'))   # stakes
        ps.append((PLANK, (-W / 2 - 0.14, -0.02, G + 1.00), (W / 2 + 0.14, 0.62, G + 1.05), 'x'))                       # a board on top
        return ps
    # a short stack, and a chopping block with an axe in it
    ps = logs(0, [[0.10, 0.11, 0.10, 0.11], [0.11, 0.10, 0.10], [0.10, 0.11]], x0=-0.72, D=0.44)
    ps += [lathe(TIMBER, [(G, 0.21), (G + 0.40, 0.21)], 8, c=(0.55, 0.40, 0), grain=3),
           lathe(END, [(G + 0.396, 0.198), (G + 0.412, 0.198)], 8, c=(0.55, 0.40, 0), grain=0),
           rod(TIMBER, (0.46, G + 0.42), (0.80, G + 0.68), 0.05, (0.38, 0.43)),                              # axe handle
           hull(IRON, [(0.44, 0.37, G + 0.38), (0.54, 0.37, G + 0.38), (0.44, 0.44, G + 0.38), (0.54, 0.44, G + 0.38),
                       (0.42, 0.38, G + 0.50), (0.56, 0.38, G + 0.50), (0.42, 0.43, G + 0.50), (0.56, 0.43, G + 0.50)])]   # axe head, buried
    ps += [lathe(END, [(G + 0.00, 0.10), (G + 0.035, 0.10)], 6, c=(0.30, 0.78, 0), grain=0),
           lathe(END, [(G + 0.00, 0.09), (G + 0.035, 0.09)], 6, c=(0.10, 0.72, 0), grain=0)]                 # split pieces on the ground
    return ps

def bench(kind):
    if kind == 'plank':
        ps = [(PLANK, (-0.80, 0.06, -0.07), (0.80, 0.46, -0.02), 'x')]                                       # seat (0.46 up)
        for x in (-0.62, 0.62):
            ps += [(TIMBER, (x - 0.05, 0.10, G), (x + 0.05, 0.18, -0.07), 'z'), (TIMBER, (x - 0.05, 0.34, G), (x + 0.05, 0.42, -0.07), 'z'),
                   (TIMBER, (x - 0.05, 0.10, G + 0.14), (x + 0.05, 0.42, G + 0.20), 'y')]                     # legs, rail
        ps.append((TIMBER, (-0.57, 0.24, G + 0.14), (0.57, 0.30, G + 0.20), 'x'))                             # stretcher
        return ps
    ps = [('stone.001', (-0.72, 0.04, -0.12), (0.72, 0.46, -0.03), None)]                                    # slab
    for x in (-0.48, 0.48):
        ps.append(('stone', (x - 0.13, 0.08, G), (x + 0.13, 0.42, -0.12), None))                             # blocks
    return ps


# ---------------------------------------------------------------- bird boxes and dovecotes (under_eave, gable_apex)
# Origin: the point on the wall face (plaster), facing out (+Y here). They hang below and around it.
def dove(x, y, z, flip=1):
    """A white dove sitting on a ledge, 0.16 long, its head toward flip * X."""
    return [lathe('bone', [(-0.08, 0.025), (-0.04, 0.045), (0.03, 0.045), (0.07, 0.025)], 6, axis='x', c=(x, y, z + 0.045), grain=0) if flip > 0 else
            lathe('bone', [(-0.07, 0.025), (-0.03, 0.045), (0.04, 0.045), (0.08, 0.025)], 6, axis='x', c=(x, y, z + 0.045), grain=0),
            lathe('bone', [(0.0, 0.03), (0.06, 0.03)], 6, c=(x + flip * 0.06, y, z + 0.06), grain=0)]

def birdbox(kind):
    if kind == 'box':   # a nesting box on a back board, pitched lid, round hole and a perch
        return [(PLANK, (-0.14, 0.01, -0.52), (0.14, 0.04, -0.06), 'z'),
                (PLANK, (-0.12, 0.04, -0.46), (0.12, 0.26, -0.17), 'z'),
                ('pxz', PLANK, [(-0.17, -0.18), (0.17, -0.18), (0.17, -0.13), (0.0, -0.04), (-0.17, -0.13)], 0.02, 0.30, 1),
                lathe('ink', [(0.255, 0.045), (0.27, 0.045)], 8, axis='y', c=(0, 0, -0.27), grain=0),
                (TIMBER, (-0.02, 0.26, -0.39), (0.02, 0.33, -0.35), 'y')]
    # a hollowed log hung on an iron strap, with a lid
    return [(IRON, (-0.03, 0.01, -0.50), (0.03, 0.05, -0.04), None),
            lathe(BARK_A, [(-0.50, 0.11), (-0.14, 0.12)], 7, c=(0, 0.17, 0), grain=3),
            lathe(PLANK, [(-0.14, 0.15), (-0.10, 0.15)], 7, c=(0, 0.17, 0), grain=0),
            lathe('ink', [(0.285, 0.04), (0.30, 0.04)], 8, axis='y', c=(0, 0, -0.30), grain=0)]

def dovecote(kind):
    """A wall dovecote: back board, plank body, holes in a row (or two), a landing ledge and a tiled
    pent-gable roof; the first has two doves on the ledge."""
    W = 0.44 if kind == 'small' else 0.54
    ps = [(PLANK, (-W - 0.04, 0.01, -0.46), (W + 0.04, 0.05, 0.18), 'z'),
          (PLANK, (-W, 0.05, -0.40), (W, 0.40, 0.14), 'x'),
          ('pxz', 'roof', [(-W - 0.08, 0.13), (W + 0.08, 0.13), (W + 0.08, 0.19), (0.0, 0.44), (-W - 0.08, 0.19)], 0.02, 0.48, 1),
          (TIMBER, (-W - 0.04, 0.38, -0.25), (W + 0.04, 0.52, -0.20), 'x')]
    z0, xs = (-0.16, [-0.28, 0.0, 0.28]) if kind == 'small' else (-0.18, [-0.36, -0.12, 0.12, 0.36])
    for x in xs: ps.append(('ink', (x - 0.07, 0.40, z0), (x + 0.07, 0.415, z0 + 0.15), None))   # holes
    if kind == 'small': ps += dove(-0.18, 0.46, -0.20) + dove(0.30, 0.45, -0.20, -1)
    else: ps += [(TIMBER, (x - 0.025, 0.40, -0.40), (x + 0.025, 0.46, -0.25), 'z') for x in (-0.48, 0.48)]   # brackets
    return ps


# ---------------------------------------------------------------- clock faces (gable_apex, a tower or turret face)
# Origin: the point on the wall face, facing out (+Y here). The dial is centred CLOCK_DROP below it, so at a
# gable_apex its top clears the verge of the smallest (s50) gable.
CLOCK_DROP, CLOCK_R, DIAL_R = 0.35, 0.60, 0.50

def clock_hand(mat, ang, L, w, tail, y0, y1, cz):
    """A flat hand from tail behind the centre to L out, w wide, pointing ang degrees clockwise from 12."""
    a = math.radians(ang); ux, uz = math.sin(a), math.cos(a); nx, nz = uz * w / 2, -ux * w / 2
    pts = []
    for t, k in ((-tail, 1.0), (L * 0.8, 1.0), (L, 0.35)):
        for s in (-1, 1):
            for y in (y0, y1): pts.append((ux * t + s * nx * k, y, cz + uz * t + s * nz * k))
    return hull(mat, pts, 0)

def clock_face(hood=False):
    """A round bone dial 1.0 across in a moulded stone surround (1.2 across, 0.15 proud), ink hands at ten past
    ten (2 texels and more across), gold dots for the hours, bigger at the quarters."""
    cz = -CLOCK_DROP
    ps = ring('stone.001', [(0.01, CLOCK_R), (0.11, CLOCK_R), (0.13, CLOCK_R - 0.03)], 0.10, 16, axis='y', c=(0, 0, cz), grain=0)   # the surround, its outer edge rounded
    ps += ring('stone.001', [(0.10, DIAL_R + 0.04), (0.15, DIAL_R + 0.02)], 0.06, 16, axis='y', c=(0, 0, cz), grain=0)          # the raised inner moulding
    ps.append(lathe('bone.402', [(0.01, DIAL_R + 0.01), (0.11, DIAL_R + 0.01)], 16, axis='y', c=(0, 0, cz), grain=0))           # the dial
    for i in range(12):
        a = math.radians(30 * i); r, d = (0.40, 0.055) if i % 3 == 0 else (0.41, 0.035)
        ps.append(lathe('gold', [(0.105, d), (0.125, d)], 6, axis='y', c=(r * math.sin(a), 0, cz + r * math.cos(a)), grain=0))
    ps.append(clock_hand('ink.401', 300 + 5, 0.27, 0.085, 0.06, 0.12, 0.14, cz))     # hour hand, just past ten
    ps.append(clock_hand('ink.401', 60, 0.38, 0.07, 0.08, 0.14, 0.16, cz))           # minute hand, on the two
    ps.append(lathe('gold', [(0.155, 0.045), (0.175, 0.03)], 8, axis='y', c=(0, 0, cz), grain=0))   # the boss
    if hood:   # a small boarded pent hood on two timber brackets, kicking out over the surround (planks, not tiles: a tile hood out-shouts the dial)
        top, W, out, drop = cz + CLOCK_R + 0.20, CLOCK_R + 0.08, 0.36, 0.24
        ps.append(hull(PLANK, [(x, y, z + dz) for x in (-W, W) for y, z in ((0.01, top), (out, top - drop)) for dz in (0.0, 0.05)], 1))
        ps.append((TIMBER, (-W + 0.02, 0.01, top - 0.04), (W - 0.02, 0.07, top + 0.01), 'x'))   # the wall plate under it
        for x in (-W + 0.06, W - 0.06):
            ps.append(rod(TIMBER, (0.02, top - 0.36), (out - 0.06, top - drop + 0.02), 0.07, (x - 0.035, x + 0.035), plane='y'))
    return ps

# ---------------------------------------------------------------- lines between two walls: laundry, bunting
# Origin: the anchor on the first wall's face, facing out (+Y here). The line runs straight out to
# the facing wall at span L (its second anchor at y = L), sagging 0.06 L at the middle.
def sag(L, y):
    return -0.24 * L * (y / L) * (1 - y / L) / 1.0

def line(L, n=6):
    ps = [(IRON, (-0.03, 0.0, -0.10), (0.03, 0.06, 0.04), None), (IRON, (-0.03, L - 0.06, -0.10), (0.03, L, 0.04), None)]   # hooks
    for i in range(n):
        y0, y1 = L * i / n, L * (i + 1) / n
        ps.append(rod(TIMBER, (y0, sag(L, y0)), (y1, sag(L, y1)), 0.04, (-0.02, 0.02), plane='y'))
    return ps

CLOTHES = ['bone.401', 'blue.401', 'red.401', 'cloth', 'bone.401', 'blue.401']
def laundry(L, seed):
    ps = line(L); j = lcg(seed); y = 0.35; k = 0
    while y < L - 0.5:
        m = CLOTHES[(k + seed) % len(CLOTHES)]; z = sag(L, y + 0.2) - 0.02
        kind = int(j() * 3)
        if kind == 0:     # a sheet
            w, h = 0.55, 0.50
            ps.append(('ext', m, [(y, z), (y + w, z), (y + w, z - h), (y, z - h + 0.04)], -0.02, 0.02, 2))
        elif kind == 1:   # a shirt: body and sleeves
            w, h = 0.36, 0.40
            ps += [('ext', m, [(y + 0.05, z), (y + w - 0.05, z), (y + w - 0.05, z - h), (y + 0.05, z - h)], -0.02, 0.02, 2),
                   ('ext', m, [(y - 0.04, z), (y + w + 0.04, z), (y + w + 0.04, z - 0.14), (y - 0.04, z - 0.14)], -0.025, 0.025, 2)]
        else:             # a pair of stockings
            w = 0.24
            ps += [('ext', m, [(y, z), (y + 0.08, z), (y + 0.08, z - 0.30), (y, z - 0.30)], -0.02, 0.02, 2),
                   ('ext', m, [(y + 0.14, z), (y + 0.22, z), (y + 0.22, z - 0.26), (y + 0.14, z - 0.26)], -0.02, 0.02, 2)]
        y += w + 0.12 + 0.1 * j(); k += 1
    return ps

PENNANTS = ['red.401', 'gold', 'blue.401', 'bone.401']
def bunting(L, seed):
    ps = line(L, 8); k = 0; y = 0.25
    while y < L - 0.3:
        z = sag(L, y + 0.11) - 0.02
        ps.append(('ext', PENNANTS[(k + seed) % 4], [(y, z), (y + 0.24, z), (y + 0.12, z - 0.30)], -0.02, 0.02, 2))
        y += 0.34; k += 1
    return ps

# ---------------------------------------------------------------- lantern strings (request lantern_string_a, town-reference)
# Bunting's line and frame (origin on the first wall, the line running out +Y to the facing wall at L), with a
# small paper lantern every 0.8 hung on a short drop: a glowing body between a coloured cap and foot, and a
# tassel. Caps alternate LANTERN_CAPS (the colourways remap them). Every third lantern, at most, carries a light.
LANTERN_CAPS = ['red.401', 'gold']
def lantern_positions(L, step=0.8):
    """Every `step` along the line, centred, none nearer than 0.35 to a wall."""
    n = int((L - 0.7) / step) + 1
    return [L / 2 + (k - (n - 1) / 2) * step for k in range(n)]

def paper_lantern(y, ztop, cap):
    """Hung from the line at (y, ztop): a hanger, a cap 0.20 across, a glowing body 0.16 x 0.20, a foot and a tassel."""
    zc = ztop - 0.07                                                              # cap top
    ps = [(IRON, (-0.012, y - 0.012, zc), (0.012, y + 0.012, ztop + 0.01), None)]                 # drop
    ps += [hull(cap, [(sx * 0.06, y + sy * 0.06, zc) for sx in (-1, 1) for sy in (-1, 1)] +
                     [(sx * 0.10, y + sy * 0.10, zc - 0.05) for sx in (-1, 1) for sy in (-1, 1)])]   # cap
    ps += [('glow', (-0.085, y - 0.085, zc - 0.26), (0.085, y + 0.085, zc - 0.05), None)]          # body (lit)
    ps += [(cap, (-0.095, y - 0.095, zc - 0.165), (0.095, y + 0.095, zc - 0.145), None)]            # rib round the waist
    ps += [hull(cap, [(sx * 0.10, y + sy * 0.10, zc - 0.26) for sx in (-1, 1) for sy in (-1, 1)] +
                     [(sx * 0.06, y + sy * 0.06, zc - 0.31) for sx in (-1, 1) for sy in (-1, 1)])]   # foot
    ps += [(cap, (-0.02, y - 0.02, zc - 0.40), (0.02, y + 0.02, zc - 0.31), None)]                  # tassel
    return ps, (0.0, y, zc - 0.155)

def lantern_string(L, seed=0):
    ps = line(L, 8); lights = []
    for k, y in enumerate(lantern_positions(L)):
        parts, c = paper_lantern(y, sag(L, y), LANTERN_CAPS[(k + seed) % 2])
        ps += parts
        if k % 3 == 1: lights.append(c)
    return ps, lights

LANTERN_STRINGS = {'lantern_string_a': 2.5, 'lantern_string_b': 4.0, 'lantern_string_c': 5.0}

# ---------------------------------------------------------------- across a wide street (request street_banner_span_a, guild-district)
# Same frame as the lines above, but for the 10- and 15-wide streets: a heavier rope drawn tauter (it dips
# `dip` x L at the middle, not 0.06 L), wall plates with a ring, bigger pennants, and on the banner pieces
# one big cloth hung broadside to the street (in the Y-Z plane, so it faces along the street both ways).
def dip_z(L, y, dip):
    return -4.0 * dip * L * (y / L) * (1 - y / L)

def rope(L, dip, n=16, w=0.06):
    ps = []
    for y0 in (0.0, L - 0.10):                                                        # wall plates and eyes
        ps += [(IRON, (-0.07, y0, -0.14), (0.07, y0 + 0.10, 0.08), None)]
    for i in range(n):
        y0, y1 = L * i / n, L * (i + 1) / n
        ps.append(rod(TIMBER, (y0, dip_z(L, y0, dip)), (y1, dip_z(L, y1, dip)), w, (-w / 2, w / 2), plane='y'))
    return ps

def pennants(L, dip, seed, y_from, y_to, w=0.34, h=0.44, step=0.46):
    ps = []; k = 0; y = y_from
    while y + w <= y_to:
        z0, z1 = dip_z(L, y, dip) - 0.02, dip_z(L, y + w, dip) - 0.02
        ps.append(('ext', PENNANTS[(k + seed) % 4], [(y, z0), (y + w, z1), (y + w / 2, (z0 + z1) / 2 - h)], -0.025, 0.025, 2))
        y += step; k += 1
    return ps

def bunting_wide(L, seed, dip=0.035):
    return rope(L, dip) + pennants(L, dip, seed, 0.35, L - 0.35)

def street_banner(L, W, cloth, trim, sign, sign_col, dip=0.035, seed=0):
    """Rope, a timber batten under its middle, and a cloth W wide hanging 1.0 below the batten with a
    dagged hem of three points; trim bands and the sign on both faces. Pennants on the rope either side."""
    c = L / 2; zt = dip_z(L, c, dip) - 0.10; t = 0.03                                 # batten centre height; cloth half thickness
    yl, yr = c - W / 2, c + W / 2; zb = zt - 0.95; zp = zt - 1.18
    ps = rope(L, dip)
    ps += [(TIMBER, (-0.045, yl - 0.12, zt - 0.045), (0.045, yr + 0.12, zt + 0.045), 'y')]   # the batten
    for y in (yl + 0.15, yr - 0.15):                                                  # ties from the rope down to it
        ps.append((TIMBER, (-0.02, y - 0.02, zt), (0.02, y + 0.02, dip_z(L, y, dip)), 'z'))
    ps += [('ext', cloth, [(yl, zt), (yr, zt), (yr, zb), (yl, zb)], -t, t, 2)]
    third = W / 3
    for i in range(3):                                                                # the dagged hem
        a = yl + i * third
        ps.append(('ext', cloth, [(a, zb + 0.01), (a + third, zb + 0.01), (a + third / 2, zp)], -t, t, 2))
    for s in (1, -1):                                                                 # both faces
        f0, f1 = (t, t + 0.012) if s > 0 else (-t - 0.012, -t)
        for z in (zt - 0.16, zb + 0.06):
            ps.append(('ext', trim, [(yl, z), (yr, z), (yr, z - 0.08), (yl, z - 0.08)], f0, f1, 2))
        K = 1.25 if sign == 'anvil' else 0.95; ez = (zt - 0.16 - 0.08 + zb + 0.06) / 2
        for poly in emblem(sign):
            pts = [(c + x * K * s, ez + z * K) for x, z in poly]
            if s < 0: pts = pts[::-1]
            ps.append(('ext', sign_col, pts, f0, f1, 2))
    ps += pennants(L, dip, seed, 0.35, yl - 0.35) + pennants(L, dip, seed + 1, yr + 0.35, L - 0.35)
    return ps

# ---------------------------------------------------------------- strung lines as slices (kit 1.5, CONVENTIONS "Spanning pieces: slices")
# Any span is l + n x mid + r along the line (module 2.5): l carries the hook on the first wall, r the hook on
# the facing wall, a mid tiles. A curve can't tile, so a light line is a festoon: a taut guide line at the anchor
# height with one swag hung under it per module (tied up at every seam), and a heavy rope (street banners, the wide
# bunting) is drawn taut. Built here in the run's own frame (y from 0 to the slice's run), then moved so the
# origin is the centre of its run at the anchor height (the line still runs out along +Y, glTF -Z).
SMOD = 2.5
def ysh(parts, dy):
    out = []
    for p in parts:
        k = p[0]
        if k == 'hull': out.append(('hull', p[1], [(x, y + dy, z) for x, y, z in p[2]], p[3]))
        elif k == 'ext': out.append((k, p[1], [(y + dy, z) for y, z in p[2]]) + tuple(p[3:]))
        elif k in ('beam', 'beam_y', 'pxz', 'pxy', 'slab'): raise ValueError('ysh: boxes, hulls and ext only')
        else: out.append((p[0], (p[1][0], p[1][1] + dy, p[1][2]), (p[2][0], p[2][1] + dy, p[2][2]), p[3]))
    return out

def festoon(dip, n=6, hooks=()):
    """One module of a light line: the taut guide line at z 0, the swag under it dipping `dip`, ties at the seams."""
    sw = lambda y: -4.0 * dip * (y / SMOD) * (1 - y / SMOD)
    ps = [rod(TIMBER, (0.0, 0.0), (SMOD, 0.0), 0.03, (-0.015, 0.015), plane='y')]
    for i in range(n):
        y0, y1 = SMOD * i / n, SMOD * (i + 1) / n
        ps.append(rod(TIMBER, (y0, sw(y0)), (y1, sw(y1)), 0.04, (-0.02, 0.02), plane='y'))
    for y in (0.0, SMOD - 0.05):
        ps.append((IRON, (-0.03, y, -0.05), (0.03, y + 0.05, 0.03), None))                          # the tie at each seam
    for y in hooks: ps.append((IRON, (-0.03, y, -0.10), (0.03, y + 0.06, 0.04), None))            # wall hooks
    return ps, sw

def lantern_slice(part, caps=0):
    hooks = {'l': (0.0,), 'r': (SMOD - 0.06,)}.get(part, ())
    ps, sw = festoon(0.15, hooks=hooks); lights = []
    for k, y in enumerate((0.45, 1.25, 2.05)):
        parts, c = paper_lantern(y, sw(y), LANTERN_CAPS[(k + caps) % 2])
        ps += parts
        if k == 1: lights.append((c[0], c[1] - SMOD / 2, c[2]))
    return ysh(ps, -SMOD / 2), lights

def bunting_slice(part, seed=0):
    hooks = {'l': (0.0,), 'r': (SMOD - 0.06,)}.get(part, ())
    ps, sw = festoon(0.12, n=8, hooks=hooks)
    for k in range(7):
        y = 0.07 + k * SMOD / 7; z = sw(y + 0.12) - 0.02
        ps.append(('ext', PENNANTS[(k + seed) % 4], [(y, z), (y + 0.24, z), (y + 0.12, z - 0.30)], -0.02, 0.02, 2))
    return ysh(ps, -SMOD / 2)

def banner_slice(part, flags=False, cloth=None):
    """The taut rope (wall plates on the ends), the wide bunting's pennants on a flags mid, or a cloth on a key."""
    ps = [rod(TIMBER, (0.0, 0.0), (SMOD, 0.0), 0.06, (-0.03, 0.03), plane='y')]
    if part == 'l': ps.append((IRON, (-0.07, 0.0, -0.14), (0.07, 0.10, 0.08), None))
    if part == 'r': ps.append((IRON, (-0.07, SMOD - 0.10, -0.14), (0.07, SMOD, 0.08), None))
    if flags:
        for k in range(5):
            y = 0.08 + k * 0.5
            ps.append(('ext', PENNANTS[k % 4], [(y, -0.02), (y + 0.34, -0.02), (y + 0.17, -0.46)], -0.025, 0.025, 2))
    if cloth:
        body = street_banner(SMOD, 2.3, *cloth, dip=0.0)
        ps += body[len(rope(SMOD, 0.0)):]                        # the batten, ties, cloth, hem, trim and sign: not its rope
    return ysh(ps, -SMOD / 2)

# ---------------------------------------------------------------- a freestanding washing line (request laundry_poles_a)
# The camp green's washing line: forked poles driven into the turf, a line resting in each fork and sagging between,
# shirts and cloths pegged along it. Not strung between walls, so it is a ground line in the slice frame (CONVENTIONS
# "Spanning pieces: slices"): the run along +X, origin the bottom centre of the slice's run on the ground, the
# washing broadside to +-Y (glTF +-Z). Every slice carries the pole at its left seam, so any l + n x mid + r has a
# pole at every seam: l carries the first end pole 0.45 in from its left end with a guy rope pegged out to the end,
# r the pole at its left seam and the last end pole and guy. Each pole-to-pole span sags on its own, so the seams
# (in the forks) are the same section.
LP_H = 1.70                   # the line in the fork
LP_END = 0.80                 # the end poles, this far from the slice's centre (0.45 in from the run's end)

def lp_pole(x, lean=0.0):
    """A forked pole: a rough stake from the turf to the fork at LP_H - 0.08, two prongs up past the line."""
    top = LP_H - 0.08
    return [rod(BARK_A, (x, -0.02), (x + lean, top), 0.08, (-0.04, 0.04)),
            rod(BARK_A, (x + lean, top - 0.04), (x + lean - 0.11, LP_H + 0.16), 0.06, (-0.03, 0.03)),
            rod(BARK_A, (x + lean, top - 0.04), (x + lean + 0.11, LP_H + 0.14), 0.06, (-0.03, 0.03))]

def lp_guy(x, out):
    """A guy rope from the end pole's fork down and out to a peg at the run's end (out: -1 left, +1 right)."""
    px = x + out * 0.45
    return [rod(TIMBER, (x, LP_H - 0.06), (px, 0.10), 0.035, (-0.0175, 0.0175)),
            (BARK_A, (px - 0.035, -0.035, -0.02), (px + 0.035, 0.035, 0.16), None)]

def lp_line(xa, xb, dip, n=6):
    """The line from the fork at xa to the fork at xb, dipping `dip` at the middle; returns its parts and z(x)."""
    L = xb - xa
    z = lambda x: LP_H - 4.0 * dip * ((x - xa) / L) * (1 - (x - xa) / L)
    ps = [rod(TIMBER, (xa + L * i / n, z(xa + L * i / n)), (xa + L * (i + 1) / n, z(xa + L * (i + 1) / n)), 0.04, (-0.02, 0.02)) for i in range(n)]
    return ps, z

def lp_wash(xa, xb, z, seed):
    """Shirts, cloths and stockings pegged along the line from xa to xb, their tops following its sag. White
    (bone.401, the canvas), every third or so plain cream linen (bone.402, flat), at least one of each so the colourways
    always apply (the dyed and work colourways remap them)."""
    items = []; j = lcg(seed); x = xa
    def cloth(m, x0, x1, h, d=0.02):
        z0, z1 = z(x0) - 0.03, z(x1) - 0.03
        return ('pxz', m, [(x0, z0), (x0, z0 - h), (x1, z1 - h), (x1, z1)], -d, d)
    def peg(px):
        return (BARK_A, (px - 0.025, -0.035, z(px) - 0.09), (px + 0.025, 0.035, z(px) + 0.03), None)
    while True:
        kind = int(j() * 3)
        w = {0: 0.46, 1: 0.40, 2: 0.22}[kind]
        if x + w > xb: break
        if kind == 0:     # a cloth or towel, hung square
            h = 0.42 + 0.08 * j()
            items.append(lambda m, x=x, w=w, h=h: [cloth(m, x, x + w, h), peg(x + 0.04), peg(x + w - 0.04)])
        elif kind == 1:   # a shirt: body and sleeves, pegged by its hem
            items.append(lambda m, x=x, w=w: [cloth(m, x + 0.06, x + w - 0.06, 0.44), cloth(m, x - 0.02, x + w + 0.02, 0.15, 0.025), peg(x + 0.06), peg(x + w - 0.06)])
        else:             # a pair of stockings
            items.append(lambda m, x=x: [cloth(m, x, x + 0.08, 0.32), cloth(m, x + 0.14, x + 0.22, 0.28), peg(x + 0.04), peg(x + 0.18)])
        x += w + 0.10 + 0.12 * j()
    n = len(items); linen = {k for k in range(n) if (k + seed) % 3 == 1} or {n // 2}
    if len(linen) == n: linen = {0}
    ps = []
    for k, it in enumerate(items): ps += it('bone.402' if k in linen else 'bone.401')
    return ps

def laundry_poles(part, seed=0, wash=True):
    h = SMOD / 2
    xa = -LP_END if part == 'l' else -h
    xb = LP_END if part == 'r' else h
    span = xb - xa
    line, z = lp_line(xa, xb, 0.09 * span)
    ps = lp_pole(xa, 0.02 if part == 'l' else 0.0) + line
    if part == 'l': ps += lp_guy(xa, -1)
    if part == 'r': ps += lp_pole(xb, -0.02) + lp_guy(xb, 1)
    if wash: ps += lp_wash(xa + 0.22, xb - 0.20, z, seed)
    return ps

def lp_xshift(parts, dx):
    """Move boxes, hulls and pxz prisms along X (the one-piece line laid from its slices)."""
    out = []
    for p in parts:
        if p[0] == 'hull': out.append(('hull', p[1], [(x + dx, y, z) for x, y, z in p[2]], p[3]))
        elif p[0] == 'pxz': out.append(('pxz', p[1], [(x + dx, z) for x, z in p[2]]) + tuple(p[3:]))
        else: out.append((p[0], (p[1][0] + dx, p[1][1], p[1][2]), (p[2][0] + dx, p[2][1], p[2][2]), p[3]))
    return out

# ---------------------------------------------------------------- mooring lines (request rope_mooring_a)
# A ship's mooring line, from an eye dropped over a bollard or pile on the quay up to a fairlead on the ship's rail.
# Strung, so in the strung-line frame (kit 1.5): the line runs out along +Y (glTF -Z) from the post, each slice's
# origin the centre of its run at the eye's height. l (run 1.25) is the spliced eye round the post and a short slack
# reach, a mid (2.5) a slack reach dipping MM_DIP between seams at the eye's height, r (2.5) the reach that climbs
# MM_RISE to the rail, the fairlead and a tail over it. The rope is TIMBER (wood) and nothing else is, so the chain
# colourway (colourways.json) sends the line to iron.
MM_W, MM_DIP, MM_RISE, MM_EYE = 0.08, 0.10, 1.80, 0.26     # hawser width, a reach's dip, the rail over the eye, the eye's outer radius
ROPE = TIMBER

def mm_seg(a, b, w=MM_W):
    """A square-section length of rope between two (x, y, z) points (any direction), w across."""
    (ax, ay, az), (bx, by, bz) = a, b
    dx, dy, dz = bx - ax, by - ay, bz - az; L = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / L, dy / L, dz / L
    px, py, pz = (-uy, ux, 0.0) if abs(uz) < 0.95 else (1.0, 0.0, 0.0)          # a side vector across the rope
    n = math.sqrt(px * px + py * py + pz * pz); px, py, pz = px / n, py / n, pz / n
    qx, qy, qz = uy * pz - uz * py, uz * px - ux * pz, ux * py - uy * px       # and one up across it
    h = w / 2
    pts = [(c[0] + sp * h * px + sq * h * qx, c[1] + sp * h * py + sq * h * qy, c[2] + sp * h * pz + sq * h * qz)
           for c in (a, b) for sp in (-1, 1) for sq in (-1, 1)]
    return hull(ROPE, pts, 2)

def mm_reach(y0, y1, z, n):
    """The rope from y0 to y1 along the line (x = 0), its height z(y), in n lengths."""
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    return [mm_seg((0.0, ys[i], z(ys[i])), (0.0, ys[i + 1], z(ys[i + 1]))) for i in range(n)]

def mm_dip(y0, y1, dip):
    return lambda y: -4.0 * dip * ((y - y0) / (y1 - y0)) * (1 - (y - y0) / (y1 - y0))

def rope_mooring(part, guard=False):
    """One slice in its run frame (y from 0 to its run), moved so the origin is the run's centre at the eye height."""
    run = 1.25 if part == 'l' else SMOD
    ps = []
    if part == 'l':
        ps += ring(ROPE, [(-MM_W / 2, MM_EYE), (MM_W / 2, MM_EYE)], MM_W, 12, c=(0.0, 0.0, 0.0), rot=0)     # the eye, round the post
        for sx in (-1, 1):                                                                                  # its two legs into the splice
            ps.append(mm_seg((sx * 0.17, 0.19, 0.0), (sx * 0.03, 0.62, -0.03)))
        ps.append(mm_seg((0.0, 0.58, -0.03), (0.0, 0.86, -0.04), 0.11))                                     # the splice, served thick
        ps += mm_reach(0.80, run, lambda y: -0.04 * (run - y) / (run - 0.80), 3)
    elif part == 'mid':
        ps += mm_reach(0.0, run, mm_dip(0.0, run, MM_DIP), 8)
        if guard:                                                                                           # a rat guard: a tin cone, flared to the ship
            y = run * 0.6; z = mm_dip(0.0, run, MM_DIP)(y)
            ps.append(lathe(IRON, [(-0.12, 0.05), (0.0, 0.24), (0.025, 0.24)], 12, axis='y', c=(0.0, y, z), grain=0))
    else:
        z = lambda y: MM_RISE * (y / run) ** 2 - 4.0 * 0.06 * (y / run) * (1 - y / run)                 # sags off the seam, then climbs
        ps += mm_reach(0.0, run, z, 10)
        top = MM_RISE
        ps += [(IRON, (-0.13, run - 0.09, top - 0.10), (0.13, run + 0.09, top - 0.04), None)]                # the fairlead on the rail: a base
        ps += [(IRON, (sx * 0.13 - 0.035, run - 0.08, top - 0.04), (sx * 0.13 + 0.035, run + 0.08, top + 0.09), None) for sx in (-1, 1)]   # and its two horns
        ps += [mm_seg((0.0, run, top), (0.0, run + 0.16, top + 0.02)), mm_seg((0.0, run + 0.16, top + 0.02), (0.0, run + 0.26, top - 0.24))]   # over the rail, inboard
    return ps, run

def rope_mooring_slice(part, guard=False):
    ps, run = rope_mooring(part, guard)
    return ysh(ps, -run / 2)

def rope_mooring_one():
    """The 6.25 line from its slices, origin at the eye: l + mid_a + r."""
    return ysh(rope_mooring('l')[0], 0.0) + ysh(rope_mooring('mid')[0], 1.25) + ysh(rope_mooring('r')[0], 1.25 + SMOD)

LP_SWAY = lambda xa, xb: dict(pivot=[0, LP_H, 0], axis=[1, 0, 0], amp=3.5, freq=0.4, box=[xa, 0.6, -0.3, xb, LP_H + 0.05, 0.3])

# ---------------------------------------------------------------- ladders (wall_base frame: ground z -0.48, plaster y -0.26)
def ladder(top, foot):
    """Two rails leaning on the wall from a foot `foot` out to a top at height `top`, rungs every 0.28."""
    a, b = (foot, G), (-0.10, top)
    ps = [rod(TIMBER, a, b, 0.07, (x - 0.035, x + 0.035), plane='y') for x in (-0.22, 0.22)]
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(L / 0.28)
    for i in range(1, n):
        t = i / n; y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        ps.append((TIMBER, (-0.20, y - 0.025, z - 0.025), (0.20, y + 0.025, z + 0.025), 'x'))
    return ps

def ladder_hung():
    """A ladder hung flat on the wall on two iron hooks, 1.0 above the ground."""
    ps = [(IRON, (x - 0.03, -0.12, 0.70), (x + 0.03, 0.06, 0.76), None) for x in (-0.7, 0.7)]
    for z in (0.52, 0.94):
        ps.append((TIMBER, (-1.10, -0.08, z - 0.035), (1.10, 0.0, z + 0.035), 'x'))
    for x in [-1.0 + 0.28 * i for i in range(8)]:
        ps.append((TIMBER, (x - 0.025, -0.07, 0.55), (x + 0.025, -0.01, 0.91), 'z'))
    return ps

# ---------------------------------------------------------------- roof clutter (patches for tile roofs; moss and ridge pieces for any finish)
CP, SP = math.cos(math.radians(ROOF_PITCH)), math.sin(math.radians(ROOF_PITCH))   # the houses' roof pitch (kitlib: 40 since kit 1.0)
def slope_pt(u, v, n, ridge=True):
    """A point on the front roof slope: u along the ridge, v down-slope distance from the ridge (or
    up-slope from the eave), n out from the roof surface. Frames: the ridge point, on top of the
    ridge cap (the tile surface runs 0.066 below it), or the roof_edge point, on the surface.
    Down-slope runs (cos p, -sin p) and the normal (sin p, cos p), p = ROOF_PITCH."""
    if ridge: return (u, v * CP + n * SP, -v * SP + n * CP - 0.066)
    return (u, -v * CP + n * SP, v * SP + n * CP)

def tile_slab(mat, u0, u1, v0, v1, lift0=0.0, lift1=0.0, t=0.04, ridge=True):
    pts = []
    for u in (u0, u1):
        for v, lift in ((v0, lift0), (v1, lift1)):
            for n in (lift, lift + t): pts.append(slope_pt(u, v, n, ridge))
    return hull(mat, pts, 1)

def roof_patch(kind):
    if kind == 'new':   # a mended patch of new, lighter tiles in courses
        ps = []
        for r, (v0, v1) in enumerate(((1.30, 1.62), (1.58, 1.90), (1.86, 2.18), (2.14, 2.46))):
            for c, u0 in enumerate((-0.55, -0.27, 0.01, 0.29)):
                if (r, c) in ((0, 0), (3, 3)): continue
                ps.append(tile_slab('roof.401', u0 + 0.01, u0 + 0.27, v0, v1, 0.0, 0.03 + 0.01 * ((r + c) % 2)))
        return ps
    # slipped tiles: a dark gap where tiles are gone, and three loose ones lifted or slid down
    ps = [tile_slab('ink', -0.30, 0.30, 1.60, 2.10, 0.005, 0.005, t=0.02)]
    ps += [tile_slab('roof', -0.36, -0.08, 2.05, 2.40, 0.0, 0.10), tile_slab('roof', 0.04, 0.32, 2.12, 2.46, 0.02, 0.08),
           tile_slab('roof', -0.10, 0.18, 2.62, 2.96, 0.0, 0.06)]
    return ps

def moss_patch(seed):
    """Flat cushions of moss hugging the lower roof, in the roof_edge frame (v up-slope from the eave):
    five clusters, each a large low cushion with two smaller ones around it."""
    j = lcg(seed); ps = []
    for k in range(5):
        cu, cv = (j() - 0.5) * 1.9, 0.25 + j() * 0.7
        for i, (du, dv, r) in enumerate(((0, 0, 0.24 + 0.08 * j()), (0.22, 0.10, 0.13), (-0.18, 0.16, 0.12))):
            pts = []
            for q in range(10):
                a = 2 * math.pi * q / 10; rr = r * (0.85 + 0.3 * j())
                pts += [slope_pt(cu + du + rr * math.cos(a), cv + dv + rr * 0.8 * math.sin(a), 0.0, ridge=False),
                        slope_pt(cu + du + rr * 0.6 * math.cos(a), cv + dv + rr * 0.5 * math.sin(a), 0.035 + 0.02 * j(), ridge=False)]
            ps.append(hull('pine.402' if i else IVY, pts))
    return ps

RIDGE_TOP = 0.0    # the ridge point is on top of the ridge cap (kit 0.7)
def bird(x, kind, flip=1):
    """A pigeon ('steel') or a crow ('ink') sitting on the ridge, about 0.3 long."""
    m = 'steel' if kind == 'pigeon' else 'ink'; z = RIDGE_TOP
    return [lathe(m, [(-0.16 * flip, 0.02), (-0.08 * flip, 0.07), (0.05 * flip, 0.075), (0.11 * flip, 0.04)][::flip], 6, axis='x', c=(x, 0, z + 0.09), grain=0),
            lathe(m, [(0.0, 0.045), (0.08, 0.045)], 6, c=(x + 0.11 * flip, 0, z + 0.13), grain=0),
            ('gold', (x + 0.15 * flip - 0.02, -0.015, z + 0.165), (x + 0.15 * flip + 0.03, 0.015, z + 0.19), None),
            (m, (x - 0.02, -0.04, z), (x + 0.02, 0.04, z + 0.04), None)]

def weathervane():
    z = RIDGE_TOP
    ps = [(IRON, (-0.08, -0.08, z), (0.08, 0.08, z + 0.10), None), (IRON, (-0.025, -0.025, z + 0.10), (0.025, 0.025, z + 1.30), 'z'),
          (IRON, (-0.30, -0.02, z + 0.78), (0.30, 0.02, z + 0.82), None), (IRON, (-0.02, -0.30, z + 0.78), (0.02, 0.30, z + 0.82), None),   # compass arms
          ('pxz', 'gold', [(-0.42, z + 1.18), (0.30, z + 1.18), (0.42, z + 1.24), (0.30, z + 1.30), (-0.42, z + 1.30)], -0.02, 0.02, 1),   # arrow
          ('pxz', 'gold', [(-0.12, z + 1.30), (0.10, z + 1.30), (0.16, z + 1.42), (0.06, z + 1.56), (-0.14, z + 1.48)], -0.02, 0.02, 1)]   # cockerel
    return ps


# ---------------------------------------------------------------- doorsteps: pots, planters, climbers (research item 5)
# Pots and planters stand on the ground at a beside_door point (origin on the ground, the wall face
# 0.26 behind at y = -0.26). Climbers frame a whole door: origin at the door's centre on the wall
# face (z = 0 of the door slices), on the ground.
CLAY = 'roof.401'
def flower_heads(cx, cy, z, r, cols, n=7, seed=1):
    j = lcg(seed); ps = []
    for i in range(n):
        a = 2 * math.pi * i / n + j(); rr = r * (0.3 + 0.7 * j())
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        ps.append((cols[i % len(cols)], (x - 0.04, y - 0.04, z + 0.05 * j()), (x + 0.04, y + 0.04, z + 0.06 + 0.05 * j()), None))
    return ps

def leaf_ball(c, r, sq=1.0, m='grass.401', seed=1):
    j = lcg(seed); pts = []
    for k in range(16):
        zz = 1 - 2 * (k + 0.5) / 16; a = k * 2.4; rr = r * (0.85 + 0.3 * j())
        pts.append((c[0] + rr * math.sqrt(1 - zz * zz) * math.cos(a), c[1] + rr * math.sqrt(1 - zz * zz) * math.sin(a), c[2] + rr * zz * sq))
    return hull(m, pts)

def pot_plant(size, y=0.0, x=0.0):
    if size == 'small':   # a clay pot with a round green shrub
        return [lathe(CLAY, [(0.0, 0.11), (0.20, 0.14), (0.24, 0.15)], 8, c=(x, y, 0), grain=0), leaf_ball((x, y, 0.36), 0.17, 0.9, seed=3)]
    if size == 'medium':  # a wider pot spilling flowers
        return ([lathe(CLAY, [(0.0, 0.15), (0.28, 0.20), (0.33, 0.21)], 10, c=(x, y, 0), grain=0), leaf_ball((x, y, 0.42), 0.22, 0.6, seed=5)]
                + flower_heads(x, y, 0.48, 0.18, ['red.001', 'gold', 'bone.401'], 8, seed=7))
    # a tall urn with a clipped ball tree
    return [lathe(CLAY, [(0.0, 0.14), (0.10, 0.18), (0.40, 0.21), (0.50, 0.17), (0.55, 0.22)], 10, c=(x, y, 0), grain=0),
            (TIMBER, (x - 0.025, y - 0.025, 0.50), (x + 0.025, y + 0.025, 0.86), 'z'), leaf_ball((x, y, 1.02), 0.24, 1.0, seed=11)]

def planter_barrel():
    pr = [(0.0, 0.26), (0.38, 0.29)]
    ps = ring(PLANK, pr, 0.04, 8) + [lathe(PLANK, [(0.0, 0.25), (0.05, 0.25)], 8)]
    for z0 in (0.05, 0.27): ps += ring(IRON, [(z0, 0.30), (z0 + 0.06, 0.30)], 0.03, 8, grain=0)
    ps += [lathe('wood', [(0.30, 0.26), (0.34, 0.26)], 8, grain=0), leaf_ball((0, 0, 0.46), 0.27, 0.55, seed=13)]
    return ps + flower_heads(0, 0, 0.52, 0.24, ['red.402', 'gold', 'blue.401', 'bone.401'], 11, seed=17)

def basket_hanging():
    """A hanging basket of trailing flowers on an iron bracket, at lantern height (over_door_lamp)."""
    return [(IRON, (-0.06, 0.0, -0.10), (0.06, 0.03, 0.10), None), (IRON, (-0.02, 0.03, 0.04), (0.02, 0.40, 0.08), None),
            (IRON, (-0.015, 0.33, -0.18), (0.015, 0.36, 0.04), None),
            lathe('wood', [(-0.36, 0.06), (-0.26, 0.15), (-0.20, 0.17)], 8, c=(0, 0.34, 0), grain=0),
            leaf_ball((0, 0.34, -0.18), 0.19, 0.6, seed=19), leaf_ball((0.08, 0.40, -0.36), 0.10, 1.4, seed=21), leaf_ball((-0.09, 0.30, -0.38), 0.09, 1.5, seed=23)] + \
           flower_heads(0, 0.34, -0.12, 0.16, ['red.402', 'bone.401', 'purple.401'], 9, seed=25)

def climber(kind):
    """Climbing roses or wisteria framing a door: stems up both sides of the frame and an arch of
    leaves and flowers over the lintel (door 1.43 x 2.60 at 0.15), standing 0.16-0.30 off the wall."""
    bloom = 'red.402' if kind == 'rose' else 'purple.401'
    j = lcg(31 if kind == 'rose' else 37); ps = []
    for s_ in (-1, 1):
        ps.append(rod(TIMBER, (s_ * 0.95, 0.0), (s_ * 0.90, 2.90), 0.05, (0.15, 0.20)))
        for k in range(8):
            z = 0.4 + 0.33 * k; x = s_ * (0.92 + 0.10 * (j() - 0.5))
            ps.append(leaf_ball((x, 0.23, z), 0.15 + 0.05 * j(), 1.1, seed=40 + k + (10 if s_ > 0 else 0)))
            if k > 1 and j() > 0.35: ps.append(leaf_ball((x + s_ * 0.05, 0.31, z + 0.05), 0.07, 1.0, bloom, seed=60 + k))
    for k in range(9):   # the arch over the lintel
        x = -0.95 + 1.9 * k / 8; z = 2.95 + 0.18 * math.sin(math.pi * k / 8)
        ps.append(leaf_ball((x, 0.24, z), 0.17, 0.9, seed=80 + k))
        ps.append(leaf_ball((x + 0.05, 0.33, z - (0.10 if kind == 'wisteria' else -0.02)), 0.08, 1.8 if kind == 'wisteria' else 1.0, bloom, seed=90 + k))
    if kind == 'wisteria':   # hanging racemes
        for k in range(7):
            x = -0.80 + 1.6 * k / 6
            ps.append(leaf_ball((x, 0.30, 2.62 - 0.08 * (k % 2)), 0.06, 3.0, bloom, seed=100 + k))
    return ps

def doorstep_cluster():
    """A little bench against the wall with a pot either side: a cared-for doorstep."""
    ps = [(PLANK, (-0.45, -0.24, 0.38), (0.45, 0.06, 0.43), 'x')] + [(TIMBER, (x - 0.04, -0.20, 0.0), (x + 0.04, 0.02, 0.38), 'z') for x in (-0.36, 0.36)]
    return ps + pot_plant('small', -0.05, -0.75) + pot_plant('medium', -0.02, 0.78)


# ---------------------------------------------------------------- trade signs: cut-out icons on the bracket (research item 10)
# Same frame as sign_hanging_a: origin the wall face at the bracket root, the arm runs out along +Y at
# 0.02-0.07, the icon hangs edge-on to the wall (in the Y-Z plane, 0.06 thick) so it reads both ways.
def icon(mat, poly, t=0.03):
    """A flat cut-out in the Y-Z plane, t either side of x = 0, as a hull (so it can be turned)."""
    return hull(mat, [(x, y, z) for y, z in poly for x in (-t, t)], 2)

ICON_TURN = 35.0   # icons hang turned about their hanger, so they read from the front as well as along the street
def turned(parts, yc, a=ICON_TURN):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [('hull', p[1], [(x * ca - (y - yc) * sa, yc + x * sa + (y - yc) * ca, z) for x, y, z in p[2]], p[3]) if p[0] == 'hull' else p for p in parts]

def hangers(y0=0.42, y1=0.90, z=-0.14):
    return [(IRON, (-0.015, y0, z), (0.015, y0 + 0.03, 0.02), None), (IRON, (-0.015, y1, z), (0.015, y1 + 0.03, 0.02), None)]

def trade_sign(kind):
    k = 1.3   # icons 1.3x about the hanger point, so they read at 34 px per unit
    big = [('hull', p[1], [(x * k, 0.68 + (y - 0.68) * k, -0.14 + (z + 0.14) * k) for x, y, z in p[2]], p[3]) for p in _icons(kind) if p[0] == 'hull']
    return bracket() + [p for p in _icons(kind) if p[0] != 'hull'] + turned(big, 0.68)

def _icons(kind):
    ps = []
    if kind == 'boot':        # cobbler: a red leather boot
        ps += hangers(0.50, 0.66) + [icon('red', [(0.50, -0.14), (0.70, -0.14), (0.70, -0.55), (0.50, -0.55)]),
                                     icon('red', [(0.50, -0.50), (0.74, -0.50), (0.92, -0.58), (0.92, -0.68), (0.50, -0.68)]),
                                     icon('wood', [(0.48, -0.68), (0.94, -0.68), (0.94, -0.72), (0.48, -0.72)], 0.035)]
    elif kind == 'pretzel':   # baker: a gilt pretzel of three loops
        ps += hangers(0.50, 0.80)
        for c, r in (((0.0, 0.54, -0.32), 0.13), ((0.0, 0.78, -0.32), 0.13), ((0.0, 0.66, -0.52), 0.16)):
            ps += ring('gold', [(-0.03, r), (0.03, r)], 0.055, 10, axis='x', c=c, grain=0)
    elif kind == 'anvil':     # smith: an iron anvil in profile
        ps += hangers(0.46, 0.86) + [icon(IRON, [(0.44, -0.16), (0.90, -0.16), (0.90, -0.28), (0.44, -0.28)]),
                                     icon(IRON, [(0.90, -0.16), (1.04, -0.20), (0.90, -0.26)]),
                                     icon(IRON, [(0.56, -0.28), (0.78, -0.28), (0.74, -0.40), (0.60, -0.40)]),
                                     icon(IRON, [(0.50, -0.40), (0.84, -0.40), (0.84, -0.48), (0.50, -0.48)])]
    elif kind == 'tankard':   # tavern: a foaming tankard
        ps += hangers(0.50, 0.78) + [icon(PLANK, [(0.48, -0.20), (0.78, -0.20), (0.76, -0.62), (0.50, -0.62)], 0.05),
                                     icon(IRON, [(0.47, -0.30), (0.79, -0.30), (0.79, -0.34), (0.47, -0.34)], 0.055),
                                     icon(IRON, [(0.48, -0.52), (0.78, -0.52), (0.78, -0.56), (0.48, -0.56)], 0.055),
                                     icon('bone.401', [(0.46, -0.20), (0.80, -0.20), (0.76, -0.12), (0.52, -0.12)], 0.05)]
        ps += ring(TIMBER, [(-0.025, 0.12), (0.025, 0.12)], 0.045, 8, axis='x', c=(0.0, 0.86, -0.40), grain=0)
    elif kind == 'key':       # locksmith: a gilt key
        ps += hangers(0.50, 0.70) + ring('gold', [(-0.03, 0.13), (0.03, 0.13)], 0.05, 10, axis='x', c=(0.0, 0.60, -0.28), grain=0)
        ps += [icon('gold', [(0.56, -0.40), (0.64, -0.40), (0.64, -0.92), (0.56, -0.92)]), icon('gold', [(0.64, -0.74), (0.76, -0.74), (0.76, -0.80), (0.64, -0.80)]),
               icon('gold', [(0.64, -0.84), (0.80, -0.84), (0.80, -0.92), (0.64, -0.92)])]
    elif kind == 'fish':      # fishmonger: a blue fish
        ps += hangers(0.44, 0.84) + [icon('blue', [(0.40, -0.40), (0.62, -0.26), (0.86, -0.34), (0.86, -0.46), (0.62, -0.54)]),
                                     icon('blue', [(0.86, -0.40), (1.02, -0.28), (1.02, -0.52)]), icon('ink', [(0.50, -0.37), (0.54, -0.37), (0.54, -0.41), (0.50, -0.41)], 0.035)]
    elif kind == 'cloth':     # draper: a bolt of red cloth with a fold hanging off it
        ps += hangers(0.46, 0.86) + [lathe('red.401', [(0.40, 0.11), (0.92, 0.11)], 8, axis='y', c=(0, 0, -0.30), grain=2),
                                     lathe('bone.401', [(0.385, 0.06), (0.935, 0.06)], 8, axis='y', c=(0, 0, -0.30), grain=0),
                                     icon('red.401', [(0.70, -0.40), (0.90, -0.40), (0.88, -0.74), (0.72, -0.70)], 0.02)]
    elif kind == 'barrel':    # cooper: a hooped barrel on its side
        ps += hangers(0.46, 0.86) + [lathe(PLANK, [(0.42, 0.16), (0.67, 0.20), (0.92, 0.16)], 8, axis='y', c=(0, 0, -0.36), grain=2)]
        for y0 in (0.50, 0.80): ps.append(lathe(IRON, [(y0, 0.205), (y0 + 0.05, 0.205)], 8, axis='y', c=(0, 0, -0.36), grain=0))
    elif kind == 'saw':       # carpenter: a frame saw
        ps += hangers(0.44, 0.88) + [icon(TIMBER, [(0.42, -0.18), (0.48, -0.18), (0.48, -0.66), (0.42, -0.66)]), icon(TIMBER, [(0.86, -0.18), (0.92, -0.18), (0.92, -0.66), (0.86, -0.66)]),
                                     icon(TIMBER, [(0.48, -0.40), (0.86, -0.40), (0.86, -0.44), (0.48, -0.44)]), icon(IRON, [(0.48, -0.60), (0.86, -0.60), (0.86, -0.64), (0.48, -0.64)], 0.02)]
    elif kind == 'wheel':     # wheelwright: a little spoked wheel
        ps += hangers(0.50, 0.80) + ring(TIMBER, [(-0.03, 0.26), (0.03, 0.26)], 0.05, 12, axis='x', c=(0.0, 0.66, -0.42), grain=0)
        for a in (0, 60, 120):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            ps.append(icon(TIMBER, [(0.66 + ca * 0.22 - sa * 0.02, -0.42 + sa * 0.22 + ca * 0.02), (0.66 + ca * 0.22 + sa * 0.02, -0.42 + sa * 0.22 - ca * 0.02),
                                    (0.66 - ca * 0.22 + sa * 0.02, -0.42 - sa * 0.22 - ca * 0.02), (0.66 - ca * 0.22 - sa * 0.02, -0.42 - sa * 0.22 + ca * 0.02)], 0.025))
        ps.append(lathe(IRON, [(-0.045, 0.05), (0.045, 0.05)], 8, axis='x', c=(0.0, 0.66, -0.42), grain=0))
    elif kind == 'anchor':    # chandler and anchor smith: an iron anchor hung by its timber stock, the ring on top
        ps += hangers(0.48, 0.86) + [icon(TIMBER, [(0.42, -0.17), (0.94, -0.17), (0.92, -0.24), (0.44, -0.24)], 0.045),
                                     icon(IRON, [(0.65, -0.24), (0.71, -0.24), (0.71, -0.80), (0.65, -0.80)]),
                                     icon(IRON, [(0.60, -0.78), (0.76, -0.78), (0.68, -0.86)])]
        ps += ring(IRON, [(-0.03, 0.065), (0.03, 0.065)], 0.035, 8, axis='x', c=(0.0, 0.68, -0.115), grain=0)
        for s in (-1, 1):   # the arms curving up from the crown, a broad palm at each tip
            pts = [(0.68 + s * 0.27 * math.sin(math.radians(a)), -0.56 - 0.27 * math.cos(math.radians(a))) for a in (0, 30, 60, 85)]
            for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
                ps.append(icon(IRON, [(y0, z0 - 0.03), (y1, z1 - 0.03), (y1, z1 + 0.03), (y0, z0 + 0.03)][::s]))
            ps.append(icon(IRON, [(0.68 + s * 0.20, -0.66), (0.68 + s * 0.32, -0.64), (0.68 + s * 0.29, -0.48)][::s]))
    elif kind in GUILD_ICONS:   # the guild halls' signs (request sign_trade_flask_a): the banner emblem's outline, cut out in colour
        mats, (h0, h1) = GUILD_ICONS[kind]
        polys = emblem(kind) if kind in GUILD_BANNERS else extra_emblem(kind)
        if kind == 'flask': polys = polys + [[(-0.12, -0.10), (-0.05, -0.10), (-0.05, -0.02), (-0.12, -0.02)]]   # a glint on the glass
        top = max(z for p in polys for _, z in p)
        ps += hangers(h0, h1)
        for i, poly in enumerate(polys):
            m, t = mats[min(i, len(mats) - 1)] if isinstance(mats[min(i, len(mats) - 1)], tuple) else (mats[min(i, len(mats) - 1)], 0.03)
            ps.append(icon(m, [(0.68 + x * EMB_S, -0.15 + (z - top) * EMB_S) for x, z in poly], t))
    return ps

EMB_S = 0.95   # the banner emblems (about 0.6 across) on a trade sign, before trade_sign's 1.3

def extra_emblem(kind):
    """Signs the banners don't carry, in emblem()'s frame (x out from the wall, z up, about 0.6 across)."""
    if kind == 'bow':      # bowyer: a bent bow, its string, and an arrow nocked across it
        arc = [(-0.06 + 0.20 * math.cos(math.radians(a)), 0.30 * math.sin(math.radians(a))) for a in (-90, -55, -20, 20, 55, 90)]
        ps = [bar(arc[i], arc[i + 1], 0.075) for i in range(len(arc) - 1)]                    # the stave, wood
        ps += [bar((-0.06, 0.31), (-0.06, -0.31), 0.04)]                                       # the string
        ps += [bar((-0.26, 0.0), (0.22, 0.0), 0.065), [(0.20, 0.07), (0.34, 0.0), (0.20, -0.07)]]   # shaft, head
        ps += [[(-0.30, 0.0), (-0.18, 0.0), (-0.22, 0.09), (-0.32, 0.09)], [(-0.30, 0.0), (-0.18, 0.0), (-0.22, -0.09), (-0.32, -0.09)]]   # fletching
        return [sorted_ccw(p) for p in ps]
    if kind == 'gem':      # jeweller: a cut stone, crown over pavilion, with a glint
        return [[(-0.26, 0.06), (0.26, 0.06), (0.15, 0.22), (-0.15, 0.22)], [(-0.26, 0.06), (0.26, 0.06), (0.0, -0.30)],
                [(-0.10, 0.10), (0.02, 0.10), (-0.02, 0.18), (-0.10, 0.18)]]
    return []

TRADE_SIGNS = {'boot': 'cobbler', 'pretzel': 'baker', 'anvil': 'smith', 'tankard': 'tavern', 'key': 'locksmith', 'fish': 'fishmonger',
               'cloth': 'draper', 'barrel': 'cooper', 'saw': 'carpenter', 'wheel': 'wheelwright',
               'flask': 'alchemist', 'shears': 'tailor', 'quill': 'scribe', 'swords': 'warriors', 'star': 'mages', 'dagger': 'rogues',
               'bow': 'bowyer', 'scales': 'moneychanger', 'gem': 'jeweller', 'anchor': 'chandler'}
# per sign: each outline's material (in emblem order; the last repeats), with its half-thickness when it lies over another; the hangers' y
GLINT = 'steel.001'
GUILD_ICONS = {
    'flask':  (['blue.401', 'blue.401', (TIMBER, 0.035), ('bone.401', 0.04)], (0.62, 0.74)),
    'shears': ([GLINT, GLINT, (IRON, 0.035)], (0.56, 0.80)),
    'quill':  (['bone.401', ('ink', 0.035)], (0.62, 0.86)),
    'swords': ([GLINT, ('gold', 0.035), ('gold', 0.035)] * 2, (0.48, 0.88)),
    'star':   (['gold'], (0.60, 0.76)),
    'dagger': ([GLINT, 'gold', TIMBER, 'gold'], (0.62, 0.74)),
    'bow':    ([TIMBER] * 5 + ['bone.401', (TIMBER, 0.035), IRON, 'red.001'], (0.54, 0.60)),
    'scales': (['gold'], (0.46, 0.90)),
    'gem':    (['red.001', 'red.001', ('bone.401', 0.04)], (0.56, 0.80)),
}

# ---------------------------------------------------------------- guild banners (request guild_banner_a, guild-district)
# Origin: the wall face at the pole's height, centred. Two iron arms run out 0.62 from the wall to a pole
# parallel to the wall, and the banner hangs from it facing out (+Y here, -Z in glTF), so the guild's sign
# reads from across a square. 0.6 out clears a 0.45 jetty and the window sills below. The cloth is red.001
# (colourways remap it); the trim is gold and the sign cream, on both faces.
BAN_Y, BAN_T, BAN_W = 0.62, 0.016, 0.40          # cloth plane, half thickness, half width
BAN_BODY, BAN_TAIL = -2.50, -2.85                # the body's bottom, the swallowtail's points
EMB, EMB_K = (0.0, -1.25), 1.25                  # the sign's centre on the cloth (x, z) and its scale

def oct_(cx, cz, r, n=8):
    return [(cx + r * math.cos(math.radians(22.5 + i * 360 / n)), cz + r * math.sin(math.radians(22.5 + i * 360 / n))) for i in range(n)]

def bar(a, b, w):
    """A flat strip in x-z from a to b, w wide (a quad, for rods in an emblem)."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az); nx, nz = -(bz - az) / L * w / 2, (bx - ax) / L * w / 2
    return [(ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz)]

def emblem(kind):
    """The guild's sign as convex x-z outlines about (0, 0), about 0.6 across: 2 texels or more in every stroke."""
    if kind == 'anvil':    # smiths
        return [[(-0.28, 0.14), (0.14, 0.14), (0.14, 0.02), (-0.28, 0.02)], [(0.14, 0.14), (0.30, 0.09), (0.14, 0.04)],
                [(-0.14, 0.02), (0.04, 0.02), (0.0, -0.12), (-0.10, -0.12)], [(-0.22, -0.12), (0.12, -0.12), (0.12, -0.22), (-0.22, -0.22)]]
    if kind == 'flask':    # alchemists
        return [oct_(0, -0.12, 0.20), [(-0.06, 0.04), (0.06, 0.04), (0.06, 0.24), (-0.06, 0.24)], [(-0.10, 0.22), (0.10, 0.22), (0.10, 0.29), (-0.10, 0.29)]]
    if kind == 'shears':   # tailors
        return [bar((-0.16, 0.30), (0.08, -0.08), 0.08), bar((0.16, 0.30), (-0.08, -0.08), 0.08), oct_(-0.12, -0.18, 0.09), oct_(0.12, -0.18, 0.09)]
    if kind == 'hide':     # leatherworkers: a stretched hide
        return [[(-0.24, 0.28), (0.0, 0.20), (0.24, 0.28), (0.18, 0.0), (0.0, -0.06), (-0.18, 0.0)],
                [(-0.18, 0.0), (0.0, -0.06), (0.18, 0.0), (0.28, -0.26), (0.0, -0.18), (-0.28, -0.26)]]
    if kind == 'quill':    # scribes: a feather on the slant
        a = math.atan2(0.56, 0.36); ux, uz = math.cos(a), math.sin(a); nx, nz = -uz, ux
        pt = lambda t, w: (-0.18 + ux * t + nx * w, -0.28 + uz * t + nz * w)
        return [[pt(0.14, 0), pt(0.30, 0.10), pt(0.52, 0.11), pt(0.67, 0.0), pt(0.52, -0.06), pt(0.30, -0.06)], bar(pt(-0.02, 0), pt(0.20, 0), 0.065)]
    if kind == 'swords':   # arms: two crossed swords, points up
        ps = []
        for s in (-1, 1):
            ps += [bar((s * -0.22, -0.26), (s * 0.20, 0.30), 0.075),            # blade
                   bar((s * -0.20, -0.06), (s * -0.04, -0.18), 0.07),           # cross-guard
                   oct_(s * -0.25, -0.29, 0.05)]                                 # pommel
        return ps
    if kind == 'star':     # mages: a five-point star, a pentagon and its points
        R, r = 0.30, 0.13
        inner = [(r * math.cos(math.radians(90 + 36 + 72 * i)), r * math.sin(math.radians(90 + 36 + 72 * i))) for i in range(5)]
        ps = [inner]
        for i in range(5):
            tip = (R * math.cos(math.radians(90 + 72 * i)), R * math.sin(math.radians(90 + 72 * i)))
            ps.append([inner[(i - 1) % 5], tip, inner[i]])
        return ps
    if kind == 'dagger':   # rogues: a dagger, point down
        return [[(-0.06, 0.06), (0.06, 0.06), (0.06, -0.18), (0.0, -0.32), (-0.06, -0.18)], [(-0.17, 0.06), (0.17, 0.06), (0.17, 0.13), (-0.17, 0.13)],
                [(-0.04, 0.13), (0.04, 0.13), (0.04, 0.26), (-0.04, 0.26)], oct_(0, 0.29, 0.06)]
    if kind == 'scales':   # moneychangers
        ps = [[(-0.25, 0.17), (0.25, 0.17), (0.25, 0.23), (-0.25, 0.23)], [(-0.035, -0.22), (0.035, -0.22), (0.035, 0.30), (-0.035, 0.30)],
              [(-0.15, -0.28), (0.15, -0.28), (0.15, -0.21), (-0.15, -0.21)]]
        for s in (-1, 1):
            ps += [bar((s * 0.21, 0.18), (s * 0.13, -0.04), 0.065), bar((s * 0.21, 0.18), (s * 0.29, -0.04), 0.065),
                   [(s * 0.31, -0.03), (s * 0.11, -0.03), (s * 0.14, -0.10), (s * 0.28, -0.10)]]
        return [sorted_ccw(p) for p in ps]
    return []

def sorted_ccw(poly):
    cx, cz = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    return sorted(poly, key=lambda p: math.atan2(p[1] - cz, p[0] - cx))

def guild_banner(kind=None):
    y0, y1 = BAN_Y - BAN_T, BAN_Y + BAN_T
    ps = []
    for x in (-0.34, 0.34):                                                             # wall plates, arms, stays
        ps += [(IRON, (x - 0.06, 0.0, -0.22), (x + 0.06, 0.03, 0.08), None),
               (IRON, (x - 0.025, 0.03, 0.02), (x + 0.025, BAN_Y + 0.02, 0.075), None),
               ('beam_y', IRON, (0.03, -0.20), (BAN_Y * 0.75, 0.02), 0.035, (x - 0.02, x + 0.02))]
    ps += [(IRON, (-0.50, BAN_Y - 0.035, 0.02), (0.50, BAN_Y + 0.035, 0.09), 'x')]      # the pole
    ps += [lathe('gold', [(0.50, 0.05), (0.56, 0.06), (0.60, 0.0)], 6, axis='x', c=(0, BAN_Y, 0.055), grain=0),
           lathe('gold', [(-0.50, 0.05), (-0.56, 0.06), (-0.60, 0.0)], 6, axis='x', c=(0, BAN_Y, 0.055), grain=0)]   # finials
    C = 'red.001'          # flat red: the striped awning canvas read as an awning, and fought the sign
    ps += [(C, (-BAN_W - 0.01, BAN_Y - 0.05, -0.02), (BAN_W + 0.01, BAN_Y + 0.05, 0.11), 'x'),   # the sleeve round the pole
           ('pxz', C, [(-BAN_W, BAN_BODY), (BAN_W, BAN_BODY), (BAN_W, -0.02), (-BAN_W, -0.02)], y0, y1, 3),
           ('pxz', C, [(-BAN_W, BAN_TAIL), (0.0, BAN_BODY), (-BAN_W, BAN_BODY)], y0, y1, 3),
           ('pxz', C, [(BAN_W, BAN_TAIL), (BAN_W, BAN_BODY), (0.0, BAN_BODY)], y0, y1, 3)]
    for s in (1, -1):                                                                   # both faces: trim and sign
        f0, f1 = (y1, y1 + 0.012) if s > 0 else (y0 - 0.012, y0)
        ps += [('pxz', 'gold', [(-BAN_W, -0.28), (BAN_W, -0.28), (BAN_W, -0.20), (-BAN_W, -0.20)], f0, f1, 3),
               ('pxz', 'gold', [(-BAN_W, -2.34), (BAN_W, -2.34), (BAN_W, -2.26), (-BAN_W, -2.26)], f0, f1, 3)]
        for poly in emblem(kind) if kind else []:
            pts = [(EMB[0] + x * s * EMB_K, EMB[1] + z * EMB_K) for x, z in poly]
            if s < 0: pts = pts[::-1]
            ps.append(('pxz', 'bone.401', pts, f0, f1, 3))
    return ps

GUILD_BANNERS = {'anvil': 'smiths', 'flask': 'alchemists', 'shears': 'tailors', 'hide': 'leatherworkers', 'quill': 'scribes',
                 'swords': 'arms', 'star': 'mages', 'dagger': 'rogues', 'scales': 'moneychangers'}

# ---------------------------------------------------------------- bracket flags (request flag_bracket_a, town-reference)
# Origin: the wall face at the socket (a beside_window point, a gable_apex, or a plain wall), facing out (+Y here).
# A pole 2.0 long leaves an iron socket at 35 degrees above the horizontal, and the cloth hangs under its outer
# end in the Y-Z plane, square to the wall: so the flag is broadside in the two views where its facade is edge-on.
FLAG_A = math.radians(35.0)
FLAG_C, FLAG_S = math.cos(FLAG_A), math.sin(FLAG_A)
FLAG_Y0, FLAG_L = 0.03, 2.0               # the pole leaves the plate at y 0.03; its length
def pole_pt(s):
    """(y, z) on the pole's centre line, s along it from the wall plate."""
    return (FLAG_Y0 + s * FLAG_C, s * FLAG_S)

def flag_pole():
    end = pole_pt(FLAG_L); sk = pole_pt(0.32)
    return [(IRON, (-0.08, 0.0, -0.20), (0.08, 0.03, 0.16), None),                               # wall plate
            rod(IRON, pole_pt(0.0), sk, 0.11, (-0.055, 0.055), plane='y'),                        # the socket
            rod(IRON, pole_pt(0.25), pole_pt(0.30), 0.13, (-0.065, 0.065), plane='y'),            # its collar
            rod(IRON, (0.03, -0.17), (sk[0] - 0.04, sk[1] - 0.06), 0.035, (-0.02, 0.02), plane='y'),   # stay under it
            rod(TIMBER, pole_pt(0.05), end, 0.07, (-0.035, 0.035), plane='y'),                     # the pole
            hull('gold', [(x, end[0] + dy, end[1] + dz) for x in (-0.055, 0.055) for dy, dz in
                          ((-0.04, -0.03), (0.06, -0.06), (0.10, 0.02), (0.0, 0.07), (0.07, 0.08))])]   # gilt knob

def wave(s, s0, amp=0.04, n=2.0, span=1.0):
    """The cloth's sideways (x) set at s along the pole: n whole waves over span, growing toward the fly."""
    t = (s - s0) / span
    return amp * (0.4 + 0.6 * t) * math.sin(2 * math.pi * n * t)

def flag_cloth(bands, s0=0.95, L=1.0, drop=0.70, cols=10, gap=0.045, t=0.015):
    """A 1.0 x 0.7 flag hung along the pole from s0: cols columns, each a waved slab; bands is a list of
    (z0, z1, (u0, u1), mat) in fractions of the drop (from the top) and of the length (from the wall end)."""
    ps = []
    for i in range(cols):
        sa, sb = s0 + L * i / cols, s0 + L * (i + 1) / cols
        u0, u1 = i / cols, (i + 1) / cols
        for z0, z1, (ua, ub), mat in bands:
            if u1 <= ua or u0 >= ub: continue
            pts = []
            for s in (sa, sb):
                y, zc = pole_pt(s); top = zc - gap; x = wave(s, s0, span=L)
                for f in (z0, z1):
                    for dx in (-t, t): pts.append((x + dx, y, top - f * drop))
            ps.append(hull(mat, pts, 2))
    return ps

def pennant_cloth(s0=1.40, s1=1.95, drop=1.50, rows=8, t=0.015):
    """A long pennant hung from the pole's end: the hoist along the pole, tapering down to a point,
    waving sideways down its length; a gold band at the hoist."""
    (ya, za), (yb, zb) = pole_pt(s0), pole_pt(s1)
    za -= 0.045; zb -= 0.045
    ym, tip = (ya + yb) / 2, (za + zb) / 2 - drop
    def edge(f):
        """the pennant's two side points at fraction f of the drop from the hoist"""
        return ((ya + (ym - ya) * f, za + (tip - za) * f), (yb + (ym - yb) * f, zb + (tip - zb) * f))
    ps = []
    cuts = [0.0, 0.13] + [0.13 + 0.87 * k / rows for k in range(1, rows + 1)]
    for k, (f0, f1) in enumerate(zip(cuts, cuts[1:])):
        pts = []
        for f in (f0, f1):
            x = 0.05 * f * math.sin(2 * math.pi * 1.5 * f)
            (y0, z0), (y1, z1) = edge(f)
            if f1 == 1.0 and f == f1: y0, z0 = y1, z1 = (ym, tip)
            for y, z in ((y0, z0), (y1, z1)):
                for dx in (-t, t): pts.append((x + dx, y, z))
        ps.append(hull('gold' if k == 0 else 'red.401', pts, 2))
    return ps

FLAG_SPLIT = [(0.0, 1.0, (0.0, 0.5), 'red.401'), (0.0, 1.0, (0.5, 1.0), 'bone.401')]                           # wall half, fly half
FLAG_STRIPE = [(0.0, 0.36, (0.0, 1.0), 'red.401'), (0.36, 0.64, (0.0, 1.0), 'gold'), (0.64, 1.0, (0.0, 1.0), 'red.401')]   # a band along the pole

# ---------------------------------------------------------------- a cloth across a lane (request awning_span_a, town-reference)
# Bunting's frame (origin on the first wall at mount height, the lane running out +Y to the facing wall at L):
# a striped sheet SPAN_W wide (across x, along the street) slung between the walls on four corner ropes, sagging
# SPAN_SAG at the middle, with a pointed hem along both long edges so it reads as cloth from along the street.
SPAN_W, SPAN_SAG, SPAN_IN = 2.2, 0.40, 0.45          # sheet width, sag at the middle, rope run from each wall to the sheet

def span_z(L, y):
    return -4.0 * SPAN_SAG * (y / L) * (1 - y / L)

def awning_span(L, a='red.401', b='bone.401', n=9, t=0.03, steps=8):
    half = SPAN_W / 2; y0, y1 = SPAN_IN, L - SPAN_IN
    ys = [y0 + (y1 - y0) * i / steps for i in range(steps + 1)]
    w = SPAN_W / n; ps = []
    for i in range(n):                                                            # stripes running across the lane, in short
        for ya, yb in zip(ys, ys[1:]):                                            # straight runs along the sag (convex sections)
            za, zb = span_z(L, ya), span_z(L, yb)
            ps.append(('ext', a if i % 2 == 0 else b, [(ya, za), (yb, zb), (yb, zb - t), (ya, za - t)],
                       -half + i * w, -half + (i + 1) * w, 4, (i == 0, i == n - 1)))
    k = 0; step = (y1 - y0) / 8                                                  # the hem: eight points along each long edge
    for j in range(8):
        ya, yb = y0 + j * step, y0 + (j + 1) * step; ym = (ya + yb) / 2
        za, zb = span_z(L, ya) - t, span_z(L, yb) - t
        hem = [(ya, za + 0.01), (yb, zb + 0.01), (yb, zb - 0.08), (ym, (za + zb) / 2 - 0.20), (ya, za - 0.08)]
        for x in (-half, half):
            ps.append(('ext', b if j % 2 == 0 else a, hem, x - 0.02, x + 0.02, 2))
    for x in (-half + 0.03, half - 0.03):                                         # corner ropes, wall plates
        for yw, ys_ in ((0.0, y0), (L, y1)):
            ps.append(rod(TIMBER, (yw, 0.0), (ys_, span_z(L, ys_) - t / 2), 0.05, (x - 0.025, x + 0.025), plane='y'))
            yp = 0.0 if yw == 0.0 else L - 0.06
            ps.append((IRON, (x - 0.06, yp, -0.10), (x + 0.06, yp + 0.06, 0.06), None))
    return ps

# ---------------------------------------------------------------- build
def build():
    ps = []
    B = lambda name, parts: ps.append(P(name, parts))
    B('wall_lantern_a', wall_lantern_a())
    B('lantern_wall_b', lantern_b())
    B('lantern_wall_c', lantern_c())
    B('sign_hanging_a', sign_hanging_a())
    B('sign_hanging_b', sign_hanging_b())
    B('sign_hanging_c', sign_hanging_c())
    B('sign_board_a', sign_board_a())
    B('awning_cloth_a', awning_a())
    B('awning_cloth_b', awning_stripes('red.401', 'bone.401'))
    B('awning_cloth_c', awning_stripes('blue.401', 'bone.401', half=0.80, reach=0.80, drop=0.32, n=7))
    B('awning_plank_a', awning_plank())
    # window boxes are built with their origin at the hole's bottom centre (the sill, 1.50 up)
    for name, parts in (('window_box_flowers_a', window_box_flowers_a()), ('window_box_flowers_b', window_box('blue')), ('window_box_herbs_a', window_box('herbs'))):
        ob = piece(name, [p for p in parts if p[0] != 'hull'], origin=(0, 0, 1.50))
        hs = [shift_hull(p, 0, 0, -1.50) for p in parts if p[0] == 'hull']
        if hs: add_hulls(ob, hs)
        vs = [v.co for v in ob.data.vertices]
        m = META['pieces'][name]
        m['size'] = [round(max(v.x for v in vs) - min(v.x for v in vs), 2), round(max(v.z for v in vs) - min(v.z for v in vs), 2)]
        m['footprint'] = [m['size'][0], round(max(v.y for v in vs) - min(v.y for v in vs), 2)]
        ps.append(ob)
    B('downpipe_a', downpipe('one'))
    B('downpipe_jetty_a', downpipe('jetty'))
    B('downpipe_barrel_a', downpipe('barrel'))
    B('ivy_a', ivy(IVY_A, 11))
    B('ivy_b', ivy(IVY_B, 91))
    B('ivy_c', ivy(IVY_C, 53, spacing=0.08))
    B('ivy_top_a', ivy_top(2.5, IVY_TOP_A, 29, [(-1.15, -0.35, 0.16), (-0.55, 0.40, 0.20), (0.25, 1.15, 0.15)]))
    B('ivy_top_b', ivy_top(1.25, IVY_TOP_B, 47, [(-0.55, 0.05, 0.14), (-0.10, 0.55, 0.17)], off=0.24))
    B('firewood_a', firewood('long'))
    B('firewood_b', firewood('short'))
    B('bench_a', bench('plank'))
    B('bench_b', bench('stone'))
    B('laundry_line_a', laundry(2.5, 1)); B('laundry_line_b', laundry(4.0, 2)); B('laundry_line_c', laundry(5.0, 3))
    B('bunting_a', bunting(2.5, 0)); B('bunting_b', bunting(4.0, 1)); B('bunting_c', bunting(5.0, 2))
    B('street_banner_span_a', street_banner(15.0, 3.0, 'red.001', 'gold', 'star', 'gold'))
    B('street_banner_span_b', street_banner(10.0, 2.4, 'blue.403', 'gold', 'anvil', 'bone.401', seed=1))
    for n, L in LANTERN_STRINGS.items(): B(n, lantern_string(L)[0])
    B('bunting_span_10_a', bunting_wide(10.0, 2)); B('bunting_span_15_a', bunting_wide(15.0, 3))
    # strung lines as slices (kit 1.5)
    for pt in ('l', 'r'): B(f'lantern_string_{pt}', lantern_slice(pt)[0])
    B('lantern_string_mid_a', lantern_slice('mid')[0]); B('lantern_string_mid_b', lantern_slice('mid', 1)[0])
    for pt in ('l', 'r'): B(f'bunting_{pt}', bunting_slice(pt, 0 if pt == 'l' else 2))
    B('bunting_mid_a', bunting_slice('mid', 1)); B('bunting_mid_b', bunting_slice('mid', 3))
    # a freestanding washing line (request laundry_poles_a)
    B('laundry_poles_l', laundry_poles('l', 1)); B('laundry_poles_r', laundry_poles('r', 4))
    B('laundry_poles_mid_a', laundry_poles('mid', 2)); B('laundry_poles_mid_b', laundry_poles('mid', 3))
    B('laundry_poles_a', lp_xshift(laundry_poles('l', 1), -SMOD / 2) + lp_xshift(laundry_poles('r', 4), SMOD / 2))   # the 5.0 line: l + r
    # a ship's mooring line (request rope_mooring_a)
    B('rope_mooring_l', rope_mooring_slice('l')); B('rope_mooring_r', rope_mooring_slice('r'))
    B('rope_mooring_mid_a', rope_mooring_slice('mid')); B('rope_mooring_mid_b', rope_mooring_slice('mid', guard=True))
    B('rope_mooring_a', rope_mooring_one())
    for pt in ('l', 'r'): B(f'street_banner_{pt}', banner_slice(pt))
    B('street_banner_mid_a', banner_slice('mid')); B('street_banner_mid_b', banner_slice('mid', flags=True))
    B('street_banner_key_a', banner_slice('mid', cloth=('red.001', 'gold', 'star', 'gold')))
    B('street_banner_key_b', banner_slice('mid', cloth=('blue.403', 'gold', 'anvil', 'bone.401')))
    B('awning_span_a', awning_span(5.0))
    B('ladder_a', ladder(3.0, 0.95)); B('ladder_b', ladder(1.7, 0.60)); B('ladder_hung_a', ladder_hung())
    B('roof_patch_a', roof_patch('new')); B('roof_patch_b', roof_patch('slipped')); B('roof_moss_a', moss_patch(5)); B('roof_moss_b', moss_patch(17))
    B('bird_ridge_a', bird(-0.3, 'pigeon') + bird(0.25, 'pigeon', -1)); B('bird_ridge_b', bird(0.0, 'crow')); B('weathervane_a', weathervane())
    B('pot_plant_a', pot_plant('small')); B('pot_plant_b', pot_plant('medium')); B('pot_plant_c', pot_plant('tall'))
    B('planter_barrel_a', planter_barrel()); B('basket_hanging_a', basket_hanging())
    B('climber_rose_a', climber('rose')); B('climber_wisteria_a', climber('wisteria')); B('doorstep_cluster_a', doorstep_cluster())
    for k in TRADE_SIGNS: B(f'sign_trade_{k}_a', trade_sign(k))
    B('birdbox_a', birdbox('box'))
    B('birdbox_b', birdbox('log'))
    B('dovecote_a', dovecote('small'))
    B('dovecote_b', dovecote('long'))
    B('clock_face_a', clock_face()); B('clock_face_hooded_a', clock_face(hood=True))
    B('guild_banner_a', guild_banner())
    for k in GUILD_BANNERS: B(f'guild_banner_{k}_a', guild_banner(k))
    B('flag_bracket_a', flag_pole() + flag_cloth(FLAG_SPLIT))
    B('flag_bracket_b', flag_pole() + flag_cloth(FLAG_STRIPE))
    B('flag_bracket_pennant_a', flag_pole() + pennant_cloth())
    castle_attachments(B)
    market_attachments(B)
    fishery_attachments_build(B)
    return ps

# ---------------------------------------------------------------- metadata
# Every piece: slot prop_attached, faces out of the wall (-Z in glTF). Hand-written here: attach
# (the decoration points it fits, plus 'wall' = anywhere on a plain wall at mount_height),
# mount_height, origin, variant_of / variants, lights, fits, note. size [width, height] and
# footprint [width, depth out from the wall] are measured from the mesh at build time.
def meta():
    M = {}
    def add(names, kind, attach, **kw):
        for i, n in enumerate(names):
            m = dict(slot='prop_attached', kind=kind, attach=attach)
            if i == 0: m['variants'] = names
            else: m['variant_of'] = names[0]
            m.update(kw.get('all', {})); m.update(kw.get(n, {}))
            M[n] = m
    lamp = lambda at: [{'at': g(*at), 'color': LIGHT, 'intensity': 10, 'distance': 6}]
    add(['wall_lantern_a', 'lantern_wall_b', 'lantern_wall_c'], 'lantern', ['over_door_lamp', 'wall'],
        all={'origin': 'wall face at the mounting plate'},
        wall_lantern_a={'mount_height': 2.5, 'lights': lamp((0, 0.38, -0.24))},
        lantern_wall_b={'mount_height': 2.5, 'lights': lamp((0, 0.30, 0.10))},
        lantern_wall_c={'mount_height': 2.2, 'lights': lamp((0, 0.24, 0.0)), 'note': 'Sits close to the wall: for porches, under a jetty, and narrow lanes.'})
    add(['sign_hanging_a', 'sign_hanging_b', 'sign_hanging_c', 'sign_board_a'], 'sign', ['over_shop', 'over_door_lamp', 'wall'],
        all={'mount_height': round(STOREY_GROUND - 0.4, 2), 'origin': 'wall face at the bracket root', 'note': 'The sign hangs edge-on to the wall, so it reads from both ways along the street.'},
        sign_hanging_b={'trade': 'smith'}, sign_hanging_c={'trade': 'tavern'}, sign_hanging_a={'trade': 'inn'},
        sign_board_a={'attach': ['over_shop', 'wall'], 'mount_height': round(STOREY_GROUND - 0.35, 2), 'origin': 'wall face at the board bottom centre',
                      'note': 'Flat to the wall over a shop opening; it stands 0.15 off the wall on two brackets.'})
    add(['awning_cloth_a', 'awning_cloth_b', 'awning_cloth_c', 'awning_plank_a'], 'awning', ['over_shop', 'wall'],
        all={'mount_height': 2.75, 'origin': 'wall face at the awning top centre'},
        awning_cloth_c={'note': 'Short (1.6): over a door or a single window.'},
        awning_plank_a={'attach': ['over_door_lamp', 'wall'], 'mount_height': 2.80,
                        'note': 'A door hood, 1.6 wide: centre it over a door (between the two over_door_lamp points), not at one of them.'})
    add(['window_box_flowers_a', 'window_box_flowers_b', 'window_box_herbs_a'], 'window_box', ['under_window'],
        all={'fits': 'window', 'origin': 'the under_window point: the window hole bottom centre on the outer face (the sill line), same as the window insert origin'})
    add(['downpipe_a', 'downpipe_jetty_a', 'downpipe_barrel_a'], 'downpipe', ['corner_base'],
        all={'origin': 'corner_base point, on the ground; turn it to the point\'s diagonal facing'},
        downpipe_a={'note': 'One storey: the head sits under the eave at 3.6-3.8.'},
        downpipe_jetty_a={'note': 'Two storeys with a 0.45 jetty: steps out 0.64 on the diagonal above 3.6 to the upper corner, head at 6.9-7.1.'},
        downpipe_barrel_a={'note': 'One storey, ending in a rain barrel 0.30 out from the corner.'})
    add(['ivy_a', 'ivy_b', 'ivy_c'], 'ivy', ['wall_base'],
        all={'origin': 'wall_base point (plinth cap front edge); the ground is 0.48 below, the plaster 0.26 behind'},
        ivy_a={'note': 'Climbs to about 1.8 above the ground: under a window.'},
        ivy_b={'note': 'Climbs to about 3.7, just under the top plate: a solid bay.'},
        ivy_c={'note': 'Low and wide (1.7): along a plinth, under a window or a bench.'})
    add(['ivy_top_a', 'ivy_top_b'], 'ivy_top', ['wall'],
        all={'origin': 'on the wall top, on its centre line (z = 0 the top); the curtains hang down both faces, +Y and -Y',
             'place': ['ruins', 'wall_top'], 'fits': 'walls 0.30-0.45 thick: the ruin bays (wall_stone_ruin_*), lowwall_span_*',
             'note': 'Ivy grown over a broken wall top: a leafy mat over the top, ragged curtains hanging down both faces. Set it on '
                     'the highest step it covers; the mat stands 0.2 above it and hides a step of 0.1 under it.'},
        ivy_top_a={'note': 'Over 2.5 of a ruined bay top, hanging to 1.3 below it. Ivy over a broken wall top, down both faces.'},
        ivy_top_b={'note': 'Short (1.25), hanging to 0.75: for the low wall (top 1.0), or one step of a ruin bay.'})
    add(['firewood_a', 'firewood_b'], 'firewood', ['wall_base'],
        all={'origin': 'wall_base point; stands on the ground 0.48 below, in front of the plinth'},
        firewood_b={'note': 'A short stack with a chopping block and axe to its right.'})
    add(['bench_a', 'bench_b'], 'bench', ['wall_base'],
        all={'origin': 'wall_base point; stands on the ground 0.48 below, in front of the plinth. Seat 0.45 up.', 'note': 'Best under a window or beside a door.'})
    add(['birdbox_a', 'birdbox_b'], 'birdbox', ['under_eave', 'wall'],
        all={'mount_height': 3.55, 'origin': 'the under_eave point on the plaster under the top plate; the box hangs below it'},
        birdbox_b={'note': 'A hollowed log on an iron strap.'})
    add(['dovecote_a', 'dovecote_b'], 'dovecote', ['gable_apex', 'under_eave'],
        all={'origin': 'the gable_apex (or under_eave) point on the wall face; the dovecote hangs around it, roof 0.44 above'},
        dovecote_a={'note': 'Three holes and two doves on the ledge.'}, dovecote_b={'note': 'Four holes on a long ledge, on brackets: for a wide gable.'})
    add(['clock_face_a', 'clock_face_hooded_a'], 'clock', ['gable_apex', 'wall'],
        all={'mount_height': 5.6, 'origin': f'the gable_apex point on the wall face (or a tower or turret face); the dial is centred {CLOCK_DROP} below it',
             'note': 'A clock: a bone dial 1.0 across in a round stone surround 1.2 across, 0.15 proud, hands at ten past ten. A "which way am I '
                     'looking" cue: it reads only in the views it faces, so put one on the face a street or square looks at. At a gable_apex it '
                     'clears the verge of every gable, the s50 included. On a wall or tower face, mount_height is the origin (5.6: the dial over a '
                     'two-storey front\'s upper window line; on tower_church_a about 8.5).'},
        clock_face_hooded_a={'note': 'Under a small boarded pent hood on two brackets, 1.36 wide: for tower and turret faces and gables of s75 and up '
                                     '(on an s50 gable the hood meets the verge). Otherwise as clock_face_a.'})
    for kind, names in (('laundry', ['laundry_line_a', 'laundry_line_b', 'laundry_line_c']), ('bunting', ['bunting_a', 'bunting_b', 'bunting_c'])):
        add(names, kind, ['wall_pair', 'wall'], all={'mount_height': 3.2, 'origin': 'the anchor on the first wall face; the line runs straight out (-Z in glTF) to the facing wall',
                                                     'note': 'Between two walls facing each other across a lane or street, span apart, both anchors at mount_height.'},
            **{n: {'span': L, 'anchors': [[0, 0, 0], [0, 0, -L]]} for n, L in zip(names, (2.5, 4.0, 5.0))})
    add(['street_banner_span_a', 'street_banner_span_b'], 'street_banner', ['wall_pair', 'wall'],
        all={'origin': 'the anchor on the first wall face; the rope runs straight out (-Z in glTF) to the facing wall',
             'note': 'Festival dress across a wide street: a rope between two walls (or two pole_a) facing each other, span apart, both anchors '
                     'at mount_height. The rope dips 0.035 of the span at the middle, and a big cloth hangs under it, broadside along the street.'},
        street_banner_span_a={'span': 15.0, 'anchors': [[0, 0, 0], [0, 0, -15.0]], 'mount_height': 6.0,
                              'note': 'For the 15-wide Guildway: a red cloth 3.0 wide with a gold star, hanging to 1.7 below the anchors. '
                                      'Mount at 6.0 (upper storeys) so the hem clears 4.3 over the street.'},
        street_banner_span_b={'span': 10.0, 'anchors': [[0, 0, 0], [0, 0, -10.0]], 'mount_height': 5.5,
                              'note': 'For the 10-wide streets (Anvil Row): a blue cloth 2.4 wide with a cream anvil, hanging to 1.5 below the anchors.'})
    LS = list(LANTERN_STRINGS)
    add(LS, 'lantern_string', ['wall_pair', 'wall'],
        all={'mount_height': 3.2, 'origin': 'the anchor on the first wall face; the line runs straight out (-Z in glTF) to the facing wall',
             'note': 'The night version of bunting: paper lanterns every 0.8 on a line between two walls (or two pole_a) facing each other '
                     'across a lane or market, span apart, both anchors at mount_height. Lit after dark; a light on every third lantern. '
                     'Colourways red and gold, blue and white, green and gold, purple and gold, all white.'},
        **{n: {'span': L, 'anchors': [[0, 0, 0], [0, 0, -L]],
               'lights': [{'at': g(*c), 'color': LIGHT, 'intensity': 5, 'distance': 4} for c in lantern_string(L)[1]]}
           for n, L in LANTERN_STRINGS.items()})
    BW = {'bunting_span_10_a': 10.0, 'bunting_span_15_a': 15.0}
    add(list(BW), 'bunting', ['wall_pair', 'wall'],
        all={'mount_height': 5.0, 'origin': 'the anchor on the first wall face; the rope runs straight out (-Z in glTF) to the facing wall',
             'note': 'Bunting for the 10- and 15-wide streets: a heavier rope dipping 0.035 of the span, bigger pennants (0.34 x 0.44). '
                     'Between two walls (or two pole_a) facing each other, span apart, both anchors at mount_height.'},
        **{n: {'span': L, 'anchors': [[0, 0, 0], [0, 0, -L]]} for n, L in BW.items()})
    # strung lines as slices (kit 1.5): any span = l + n x mid + r, laid along the line (glTF -Z)
    AX = [0, 0, -1]
    SO = 'the centre of its 2.5 of line, at the anchor height; the line runs out along -Z in glTF from the first wall'
    def sliced(kind, setn, names, mh, notes, extra=lambda n: {}):
        add(names, kind, ['wall_pair', 'wall'], all={'mount_height': mh, 'origin': SO})
        for n in names:
            pt = n[len(setn) + 1:]
            part = 'l' if pt == 'l' else 'r' if pt == 'r' else 'key' if pt.startswith('key') else 'mid'
            M[n].update(slice_meta(part, setn, SMOD, SMOD, axis=AX), note=notes[pt], **extra(n))
            if part in ('l', 'r'): M[n]['anchors'] = [[0, 0, 1.25 if part == 'l' else -1.25]]
    sliced('lantern_string', 'lantern_string', ['lantern_string_l', 'lantern_string_mid_a', 'lantern_string_mid_b', 'lantern_string_r'], 3.2, {
        'l': 'The first wall\'s hook and 2.5 of a lantern festoon: a taut guide line at the anchor height, a swag under it with three paper lanterns. '
             'Any span = lantern_string_l + n x lantern_string_mid_* + lantern_string_r (5.0 and up, in 2.5s).',
        'r': 'The facing wall\'s hook and the last 2.5 of the festoon.', 'mid_a': '2.5 of lantern festoon, tied up to the guide line at both ends: caps red, gold, red.',
        'mid_b': 'As mid_a with the caps the other way round (gold, red, gold): alternate with mid_a.'},
        lambda n: {'lights': [{'at': g(*c), 'color': LIGHT, 'intensity': 5, 'distance': 4} for c in lantern_slice('mid', 0)[1]]})
    sliced('bunting', 'bunting', ['bunting_l', 'bunting_mid_a', 'bunting_mid_b', 'bunting_r'], 3.2, {
        'l': 'The first wall\'s hook and 2.5 of a bunting festoon (seven pennants on a swag under a taut guide line). Any span = bunting_l + n x bunting_mid_* + bunting_r.',
        'r': 'The facing wall\'s hook and the last 2.5.', 'mid_a': '2.5 of bunting festoon.', 'mid_b': 'As mid_a, the colours one pennant on.'})
    sliced('street_banner', 'street_banner', ['street_banner_l', 'street_banner_mid_a', 'street_banner_mid_b', 'street_banner_key_a', 'street_banner_key_b', 'street_banner_r'], 6.0, {
        'l': 'The first wall\'s plate and 2.5 of a heavy rope drawn taut across a wide street. Any span = street_banner_l + n x mid/key + street_banner_r; '
             'put a key (the cloth) at the middle of an odd count. Mount at 6.0 on the 15-wide streets, 5.5 on the 10-wide.',
        'r': 'The facing wall\'s plate and the last 2.5 of rope.', 'mid_a': '2.5 of bare rope.',
        'mid_b': '2.5 of rope with five big pennants (0.34 x 0.44): the wide streets\' bunting (bunting_span_10_a / _15_a as slices).',
        'key_a': 'The banner: a red cloth 2.3 wide with a gold star on a batten under 2.5 of rope, hanging to 1.3 below it, broadside along the street.',
        'key_b': 'As key_a in blue with a cream anvil (Anvil Row).'})
    # a freestanding washing line (request laundry_poles_a): a ground line in the slice frame, not strung between walls
    LPN = ['laundry_poles_l', 'laundry_poles_mid_a', 'laundry_poles_mid_b', 'laundry_poles_r']
    lp_notes = {
        'l': 'The first end of a freestanding washing line: a forked pole 0.45 in from the run\'s left end, guyed out to a peg at the end, '
             'and 2.05 of line sagging to the next pole, with washing pegged along it. Any length = laundry_poles_l + n x laundry_poles_mid_* + laundry_poles_r (5.0 and up, in 2.5s).',
        'r': 'The last end: the forked pole at its left seam, 2.05 of line with washing, and the end pole guyed out to a peg at the run\'s right end.',
        'mid_a': 'A forked pole at its left seam and 2.5 of line sagging 0.22 to the next pole, hung with white shirts, cloths and stockings.',
        'mid_b': 'As mid_a, the washing in another order and colours: alternate with mid_a.'}
    for i, n in enumerate(LPN):
        pt = n[len('laundry_poles_'):]
        part = 'mid' if pt.startswith('mid') else pt
        xa = -LP_END + 0.10 if part == 'l' else -SMOD / 2 + 0.10
        xb = LP_END - 0.10 if part == 'r' else SMOD / 2
        M[n] = dict(slot='prop_ground', kind='laundry_poles', attach=['yard', 'field'], place=['camp', 'green', 'farm_yard', 'yard', 'pasture'],
                    origin='bottom centre of its 2.5 of run, on the ground; the line runs along +X, the washing broadside to +-Z',
                    line_height=LP_H, note=lp_notes[pt], sway=LP_SWAY(xa, xb), **slice_meta(part, 'laundry_poles', SMOD, SMOD))
        M[n].update({'variants': LPN} if i == 0 else {'variant_of': LPN[0]})
    M['laundry_poles_a'] = dict(slot='prop_ground', kind='laundry_poles', attach=['yard', 'field'], place=['camp', 'green', 'farm_yard', 'yard', 'pasture'],
                                origin='bottom centre of its 5.0 run, on the ground; the line runs along +X', line_height=LP_H, slice_set='laundry_poles',
                                assembly=assembly(('laundry_poles_l', -SMOD / 2), ('laundry_poles_r', SMOD / 2)),
                                note='A freestanding washing line on a camp green or farm yard: three forked poles driven into the turf, the end ones guyed out, '
                                     'a line resting in the forks and sagging between, white shirts and cloths pegged along it. 5.0 long, 1.86 to the fork tips; '
                                     'laundry_line_* is the one strung between two walls. Longer lines from the laundry_poles slices.',
                                sway=[LP_SWAY(-SMOD / 2 - LP_END + 0.10, -0.10), LP_SWAY(0.10, SMOD / 2 + LP_END - 0.10)])
    # a ship's mooring line (request rope_mooring_a): strung from a post on the quay up to a ship's rail
    RM = ['rope_mooring_l', 'rope_mooring_mid_a', 'rope_mooring_mid_b', 'rope_mooring_r']
    rm_notes = {
        'l': 'The quay end of a mooring line: a spliced eye 0.52 across dropped over a bollard or pile (its centre on the post, 0.625 before the origin), '
             'and 1.25 of slack hawser. Any line = rope_mooring_l + n x rope_mooring_mid_* + rope_mooring_r (3.75 and up, in 2.5s).',
        'mid_a': '2.5 of slack hawser, dipping 0.10 between seams at the eye\'s height.',
        'mid_b': 'As mid_a with a tin rat guard on the rope, its cone flared toward the ship: use the mid next to rope_mooring_r.',
        'r': f'The ship end: 2.5 of hawser climbing {MM_RISE} to a fairlead on the ship\'s rail at the run\'s end, and the tail over it inboard. '
             f'Lay the run so the rail is {MM_RISE} above the eye.'}
    for i, n in enumerate(RM):
        pt = n[len('rope_mooring_'):]
        part = 'mid' if pt.startswith('mid') else pt
        run = 1.25 if part == 'l' else SMOD
        M[n] = dict(slot='prop_attached', kind='mooring_line', attach=['bollard', 'pile'], place=['quay', 'dock', 'harbour'],
                    origin=f'the centre of its {run} of line, at the eye\'s height (the top of the post); the line runs out along -Z in glTF toward the ship',
                    note=rm_notes[pt], **slice_meta(part, 'rope_mooring', run, SMOD, axis=AX))
        M[n].update({'variants': RM} if i == 0 else {'variant_of': RM[0]})
    M['rope_mooring_l']['anchors'] = [[0, 0, 0.625]]
    M['rope_mooring_r']['anchors'] = [[0, MM_RISE, -1.25]]
    M['rope_mooring_a'] = dict(slot='prop_attached', kind='mooring_line', attach=['bollard', 'pile'], place=['quay', 'dock', 'harbour'], slice_set='rope_mooring',
                               origin='the eye\'s centre, on the post at the eye\'s height; the line runs out along -Z in glTF to the ship',
                               span=6.25, anchors=[[0, 0, 0], [0, MM_RISE, -6.25]],
                               assembly=assembly(('rope_mooring_l', 0.625), ('rope_mooring_mid_a', 2.5), ('rope_mooring_r', 5.0)),
                               note=f'A ship\'s mooring line: a heavy hawser from a spliced eye dropped over a bollard (bollard_a/_b/_c) or pile on the quay, '
                                    f'slack in a shallow curve, up {MM_RISE} to a fairlead on the ship\'s rail 6.25 out. Turn it so -Z points at the ship. '
                                    'Colourways rope and chain. Longer or shorter lines from the rope_mooring slices.')
    for n in ['lantern_string_a', 'lantern_string_b', 'lantern_string_c']: M[n]['slice_set'] = 'lantern_string'
    for n in ['bunting_a', 'bunting_b', 'bunting_c']: M[n]['slice_set'] = 'bunting'
    for n in ['street_banner_span_a', 'street_banner_span_b', 'bunting_span_10_a', 'bunting_span_15_a']: M[n]['slice_set'] = 'street_banner'
    add(['awning_span_a'], 'awning_span', ['wall_pair', 'wall'],
        all={'mount_height': 4.5, 'span': 5.0, 'anchors': [[0, 0, 0], [0, 0, -5.0]],
             'origin': 'the anchor on the first wall face; the cloth runs straight out (-Z in glTF) to the facing wall',
             'note': 'Shade over a market lane: a striped cloth 2.2 wide (along the street) slung between two walls facing each other '
                     'across a lane, span apart, on ropes at its four corners, both anchors at mount_height (4.5: between the upper storeys). '
                     'It sags 0.4 at the middle and its hem hangs to about 0.6 below the anchors. Layer crown, so a renderer fades it; at 4.5 '
                     'it hides about 7.2 behind it, so only over lanes 5 wide or less. Colourways as awning_cloth_b.'})
    add(['ladder_a', 'ladder_b', 'ladder_hung_a'], 'ladder', ['wall_base'],
        all={'origin': 'wall_base point; the foot stands on the ground 0.48 below'},
        ladder_a={'note': 'Leans to 3.5 above the ground, foot 0.95 out.'}, ladder_b={'note': 'Short: leans to 2.2, foot 0.6 out.'},
        ladder_hung_a={'note': 'Hung flat on the wall on two hooks.'})
    add(['roof_patch_a', 'roof_patch_b'], 'roof_patch', ['ridge'],
        all={'origin': f'the ridge point of a {ROOF_PITCH}-degree tile roof strip (on the ridge cap); lies on the front slope 1.3-3.0 down from the ridge', 'finish': ['tile']},
        roof_patch_a={'note': 'A mended patch of new tiles.'}, roof_patch_b={'note': 'Slipped tiles and a dark gap.'})
    add(['roof_moss_a', 'roof_moss_b'], 'roof_moss', ['roof_edge'],
        all={'origin': 'the roof_edge point (on the finished surface); clumps lie on the slope up to 1.7 above the eave'})
    add(['bird_ridge_a', 'bird_ridge_b', 'weathervane_a'], 'ridge', ['ridge'],
        all={'origin': 'the ridge point, on top of the ridge cap'},
        bird_ridge_a={'note': 'Two pigeons.'}, bird_ridge_b={'note': 'A crow.'}, weathervane_a={'note': 'Iron and gilt, 1.6 tall: on the end strip of a ridge, or a chimney-less house.'})
    add(['pot_plant_a', 'pot_plant_b', 'pot_plant_c', 'planter_barrel_a', 'doorstep_cluster_a'], 'doorstep', ['beside_door', 'wall_base'],
        all={'origin': 'on the ground at a beside_door point (the wall face 0.26 behind); at a wall_base point, place it 0.48 lower'},
        pot_plant_a={'note': 'Small clay pot with a round shrub, 0.5 tall.'}, pot_plant_b={'note': 'Medium pot spilling flowers.'},
        pot_plant_c={'note': 'Tall urn with a clipped ball tree, 1.3 tall.'}, planter_barrel_a={'note': 'A half barrel of flowers.'},
        doorstep_cluster_a={'note': 'A little bench against the wall with a pot either side.'})
    add(['basket_hanging_a'], 'hanging_basket', ['over_door_lamp', 'wall'], all={'mount_height': 2.5, 'origin': 'wall face at the bracket plate'})
    add(['climber_rose_a', 'climber_wisteria_a'], 'climber', ['door'],
        all={'origin': "the door's centre on the wall face, on the ground: the join between door_slice_l and door_slice_r (door_slice_l's origin, 0.625 toward the join)",
             'note': 'Frames a two-slice door (1.43 x 2.60): stems up both sides, an arch over the lintel.'})
    names = [f'sign_trade_{k}_a' for k in TRADE_SIGNS]
    add(names, 'sign', ['over_shop', 'over_door_lamp', 'wall'],
        all={'mount_height': 3.0, 'origin': 'wall face at the bracket root', 'note': 'A cut-out trade icon hung edge-on to the wall: reads from both ways along the street.'},
        **{f'sign_trade_{k}_a': {'trade': t} for k, t in TRADE_SIGNS.items()})
    gb = ['guild_banner_a'] + [f'guild_banner_{k}_a' for k in GUILD_BANNERS]
    add(gb, 'banner', ['under_eave', 'wall'],
        all={'mount_height': 6.0, 'origin': 'wall face at the pole height, centred on the bay; the banner hangs 0.62 out, 2.85 below',
             'note': 'A guild hall\'s banner, facing out: mount it at an upper-storey bay centre about 1.0 above the sill (6.0 on two storeys, '
                     'the under_eave point 0.2 lower works too). 0.62 out clears a 0.45 jetty. Colourways red, blue, purple, pine, gold.'},
        guild_banner_a={'note': 'The plain banner, gold trim and no sign. Mount it at an upper-storey bay centre about 1.0 above the sill (6.0 on two storeys). '
                                'Colourways red, blue, purple, pine, gold.'},
        **{f'guild_banner_{k}_a': {'guild': g, 'sign': k} for k, g in GUILD_BANNERS.items()})
    fb = ['flag_bracket_a', 'flag_bracket_b', 'flag_bracket_pennant_a']
    add(fb, 'flag', ['beside_window_l', 'beside_window_r', 'gable_apex', 'wall'],
        all={'mount_height': 4.5, 'origin': 'wall face at the iron socket; the pole leaves it at 35 degrees, out (-Z in glTF) and up, 2.0 long',
             'note': 'A flag on a short pole angled out of the wall, the cloth square to the wall so it is broadside when the facade is '
                     'edge-on. Best upstairs, beside an upper window (mount_height 4.5 on two storeys: the upper sill line) or at a gable_apex; '
                     'at a ground-storey window the cloth hangs 1.3 above the street. Sways about the pole.'},
        flag_bracket_a={'note': 'Two-colour split: wall half red, fly half white. Colourways red, blue, gold, green, purple, white.'},
        flag_bracket_b={'note': 'A gold stripe along the middle of a red field. Colourways red, blue, green, purple, gold, white.'},
        flag_bracket_pennant_a={'note': 'A long pennant tapering to a point 1.5 below the pole end, gold at the hoist. Colourways as flag_bracket_b.'})
    # ambient motion (viewer/src/anim.ts), glTF frame: hanging signs swing about their bracket arm (glTF Z),
    # washing and bunting about the line's chord, the basket under its hook, the vane turns now and then
    SIGN = dict(pivot=[0, 0.045, -0.6], axis=[0, 0, 1], amp=4, freq=0.35, box=[-0.25, -1.1, -1.3, 0.25, -0.1, -0.25])   # below the hangers' tops and the stay
    for n in ['sign_hanging_a', 'sign_hanging_b', 'sign_hanging_c'] + [f'sign_trade_{k}_a' for k in TRADE_SIGNS]:
        if n in M: M[n]['sway'] = SIGN
    for n in M:
        if n.startswith('laundry_line_'): M[n]['sway'] = dict(pivot=[0, 0, 0], axis=[0, 0, 1], amp=3.5, freq=0.4)
        if n.startswith(('bunting_', 'lantern_string_')): M[n]['sway'] = dict(pivot=[0, 0, 0], axis=[0, 0, 1], amp=4, freq=0.45)
        if n == 'awning_span_a': M[n]['sway'] = dict(pivot=[0, 0, 0], axis=[0, 0, 1], amp=1.5, freq=0.3)
        if n.startswith('street_banner_'): M[n]['sway'] = dict(pivot=[0, 0, 0], axis=[0, 0, 1], amp=2, freq=0.3)
    for n in gb: M[n]['sway'] = dict(pivot=[0, 0.055, -BAN_Y], axis=[1, 0, 0], amp=2.5, freq=0.3, box=[-0.45, -2.9, -BAN_Y - 0.1, 0.45, -0.03, -BAN_Y + 0.1])
    # bracket flags swing about the pole (glTF: Blender (x, y, z) -> (x, z, -y)); the box leaves the plate and socket still
    py, pz = pole_pt(1.45)
    for n in fb: M[n]['sway'] = dict(pivot=[0, round(pz, 3), round(-py, 3)], axis=[0, round(FLAG_S, 4), round(-FLAG_C, 4)], amp=4, freq=0.45,
                                     box=[-0.2, -0.8, -1.9, 0.2, 1.4, -0.45])
    if 'basket_hanging_a' in M: M['basket_hanging_a']['sway'] = dict(pivot=[0, 0.06, -0.34], axis=[0, 0, 1], amp=3, freq=0.4, box=[-0.4, -0.7, -0.75, 0.4, 0.04, -0.05])
    if 'weathervane_a' in M: M['weathervane_a']['loop'] = dict(kind='vane', pivot=[0, 0, 0], axis=[0, 1, 0], amp=40, freq=0.1, box=[-0.5, 1.1, -0.5, 0.5, 1.7, 0.5])
    castle_attachments_meta(add, M)
    market_attachments_meta(add, M)
    fishery_attachments_meta(add, M)
    return M
exec(open(os.path.join(HERE, 'castle.py')).read())   # the castle's torches, shields and hoist
exec(open(os.path.join(HERE, 'market.py')).read())   # the market district's pentice
exec(open(os.path.join(HERE, 'fishery.py')).read())   # the Strand fishery's tide gauge
META['pieces'] = meta()

def layer(name, m, lo, hi):
    """kit.json `layer`, the piece's own default: from its first decoration point (kitlib POINT_LAYER: eave, ridge,
    roof edge and gable apex are `roof`). Downpipes run from the corner's foot to the eave, `whole`; laundry lines and
    bunting are strung between upper storeys, `upper`. A generator writes the layer of the point it actually mounts a
    piece at on the placed prop (a window box under an upper window is `upper`)."""
    if name.startswith('downpipe_'): return 'whole'
    if name.startswith('awning_span_'): return 'crown'
    if name.startswith('awning_pentice_'): return 'ground'
    if name.startswith(('laundry_line_', 'bunting_', 'lantern_string_', 'guild_banner_', 'flag_bracket_', 'street_banner_')): return 'upper'
    return POINT_LAYER.get((m.get('attach') or ['wall'])[0], 'ground')

if __name__ == '__main__':
    run('attachments', build, META, layer=layer, occluders=True)
