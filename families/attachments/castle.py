# A castle's wall fittings, run by build.py with its helpers in scope (exec'd, so it shares build.py's names).
# Origin: the mounting point on the wall face, the wall's outer face the plane y = 0, out +Y (-Z in glTF).
FLAME = 'glow'

def flame(x, y, z, h=0.34):
    """A torch flame: two tongues of glow over the pitch head, the taller one leaning back a little."""
    return [hull(FLAME, [(x + dx, y + dy, z) for dx in (-0.07, 0.07) for dy in (-0.07, 0.07)] + [(x - 0.01, y - 0.02, z + h)], 0),
            hull(FLAME, [(x + 0.02 + dx, y + 0.03 + dy, z + 0.04) for dx in (-0.04, 0.04) for dy in (-0.04, 0.04)] + [(x + 0.05, y + 0.04, z + h * 0.65)], 0)]

def torch(base, top):
    """A pine torch from its butt to its head: a stave wound with pitch-soaked rag at the top, lit."""
    hx, hy, hz = top
    return [rod_(TIMBER, base, top, 0.07), rod_('ink', (hx, hy, hz - 0.16), (hx, hy, hz + 0.02), 0.11)] + flame(hx, hy, hz + 0.02)

def rod_(mat, a, b, w):
    """A square rod between two 3D points (props' stick, for a torch that leans out of its cup)."""
    ax = [q - p for p, q in zip(a, b)]; L = math.sqrt(sum(c * c for c in ax)); ax = [c / L for c in ax]
    up = (0, 0, 1) if abs(ax[2]) < 0.9 else (0, 1, 0)
    u = [ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0]]
    n = math.sqrt(sum(c * c for c in u)); u = [c / n for c in u]
    v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    return hull(mat, [tuple(p[i] + su * w / 2 * u[i] + sv * w / 2 * v[i] for i in range(3)) for p in (a, b) for su in (-1, 1) for sv in (-1, 1)], 3)

def torch_sconce(kind):
    """a: an iron cup on a forged arm from a wall plate, the torch upright in it. b: a ring sconce, the torch
    leaning out of a ring with a drip pan under it, on a scrolled bracket."""
    if kind == 'a':
        ps = [(IRON, (-0.09, 0.0, -0.20), (0.09, 0.03, 0.20), None), (IRON, (-0.03, 0.03, -0.04), (0.03, 0.30, 0.03), 'y'),
              ('beam_y', IRON, (0.03, -0.18), (0.24, -0.02), 0.04, (-0.02, 0.02)),
              lathe(IRON, [(-0.08, 0.05), (0.06, 0.09), (0.10, 0.09)], 8, c=(0, 0.32, 0), grain=0)]
        return ps + torch((0, 0.32, -0.05), (0, 0.33, 0.42))
    ps = [(IRON, (-0.08, 0.0, -0.24), (0.08, 0.03, 0.14), None), rod_(IRON, (0, 0.03, -0.18), (0, 0.24, -0.06), 0.04), rod_(IRON, (0, 0.24, -0.06), (0, 0.30, 0.08), 0.04),
          (IRON, (-0.02, 0.03, 0.04), (0.02, 0.30, 0.08), None)]
    ps += ring(IRON, [(0.04, 0.09), (0.08, 0.09)], 0.03, 8, c=(0, 0.30, 0), grain=0)
    ps.append(lathe(IRON, [(-0.26, 0.10), (-0.22, 0.10)], 8, c=(0, 0.26, 0), grain=0))          # the drip pan under it
    return ps + torch((0, 0.16, -0.20), (0, 0.42, 0.40))

def shields_row():
    """Three heater shields hung on pegs along a wall, 2.2 wide: the barracks' arms. Painted: red with a gold bend,
    blue with a white chevron, a gold one with a red cross."""
    ps = [(TIMBER, (-1.10, 0.0, -0.06), (1.10, 0.06, 0.06), 'x')]          # the peg board
    for x, (field, mark), shape in ((-0.72, ('red', 'gold'), 'bend'), (0.0, ('blue', 'bone'), 'chev'), (0.72, ('gold', 'red'), 'cross')):
        y0, y1 = 0.08, 0.14
        out = [(x - 0.30, 0.10), (x + 0.30, 0.10), (x + 0.30, -0.22), (x + 0.20, -0.42), (x, -0.56), (x - 0.20, -0.42), (x - 0.30, -0.22)]
        ps.append(hull(field, [(u, y, z) for u, z in out for y in (y0, y1)], 0))
        ps.append(hull(IRON, [(u, y, z) for u, z in ((x - 0.33, 0.13), (x + 0.33, 0.13), (x - 0.33, 0.07), (x + 0.33, 0.07)) for y in (y0 - 0.01, y1 + 0.005)], 0))   # rim
        if shape == 'cross':
            ps += [(mark, (x - 0.04, y1, -0.46), (x + 0.04, y1 + 0.01, 0.07), None), (mark, (x - 0.26, y1, -0.12), (x + 0.26, y1 + 0.01, -0.04), None)]
        elif shape == 'chev':
            ps += [rod_(mark, (x - 0.24, y1 + 0.005, -0.30), (x, y1 + 0.005, -0.06), 0.07), rod_(mark, (x, y1 + 0.005, -0.06), (x + 0.24, y1 + 0.005, -0.30), 0.07)]
        else:
            ps.append(rod_(mark, (x - 0.24, y1 + 0.005, 0.06), (x + 0.20, y1 + 0.005, -0.40), 0.09))
        ps.append(blobp_(IRON, (x, y1 + 0.02, -0.14)))
    return ps

def blobp_(mat, c, r=0.05):
    x, y, z = c
    return lathe(mat, [(-r, r * 0.4), (0.0, r), (r, r * 0.4)], 6, axis='y', c=(x, y, z), grain=0)

def hoist_beam():
    """A hayloft hoist on a gable: a beam out from the wall under a little pent hood, a pulley block at its end, a rope
    down to a hay bale hanging at the loft door's sill, the rope's tail cleated to the wall."""
    ps = [(TIMBER, (-0.09, -0.10, -0.10), (0.09, 1.25, 0.08), 'y'), (TIMBER, (-0.12, 0.0, -0.40), (0.12, 0.05, 0.12), None),
          rod_(TIMBER, (0, 0.03, -0.70), (0, 0.80, -0.06), 0.08),
          ('ext', 'wood.001', [(0.0, 0.30), (1.40, 0.10), (1.40, 0.16), (0.0, 0.36)], -0.30, 0.30, 4),
          (IRON, (-0.06, 1.05, -0.32), (0.06, 1.19, -0.12), None), lathe('wood', [(-0.04, 0.11), (0.04, 0.11)], 8, axis='x', c=(0, 1.12, -0.22), grain=0)]
    ps += [rod_('bone', (0, 1.05, -0.30), (0, 1.05, -1.30), 0.04), rod_('bone', (0, 1.19, -0.30), (0.10, 0.10, -1.60), 0.04),
           (IRON, (0.05, 0.03, -1.66), (0.15, 0.08, -1.56), None)]
    ps += [('gold', (-0.30, 0.84, -1.80), (0.30, 1.26, -1.34), 'x'), ('wood', (-0.31, 0.83, -1.62), (0.31, 1.27, -1.56), 'x')]   # the bale and its band
    return ps

def castle_attachments(B):
    B('torch_sconce_a', torch_sconce('a')); B('torch_sconce_b', torch_sconce('b'))
    B('shields_wall_a', shields_row()); B('hoist_hayloft_a', hoist_beam())

def castle_attachments_meta(add, M):
    fl = lambda at: [{'at': g(*at), 'color': '#ff9a48', 'intensity': 9, 'distance': 6, 'flicker': 0.35}]
    add(['torch_sconce_a', 'torch_sconce_b'], 'torch', ['wall', 'over_door_lamp', 'gate'],
        all={'origin': 'wall face at the mounting plate', 'mount_height': 2.4,
             'note': 'A lit torch on an iron sconce: for castle walls, gateways and towers, in pairs either side of a door or arch.'},
        torch_sconce_a={'lights': fl((0, 0.33, 0.55))},
        torch_sconce_b={'lights': fl((0, 0.42, 0.52)), 'note': 'A torch leaning out of a ring sconce over a drip pan, on a scrolled bracket.'})
    add(['shields_wall_a'], 'shields', ['wall', 'under_eave'], all={'origin': 'wall face at the peg board\'s centre', 'mount_height': 2.6,
        'note': 'Three painted heater shields on pegs, 2.2 wide: a barracks or guardhouse front, a hall wall.'})
    add(['hoist_hayloft_a'], 'hoist', ['gable_apex', 'wall'], all={'origin': 'wall face at the beam\'s root', 'mount_height': 4.6,
        'note': 'A hayloft hoist: a beam 1.25 out under a pent hood, a pulley, a bale hanging 1.6 below it. On a stable\'s or barn\'s gable over its loft door.'})
