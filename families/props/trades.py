# Trade yards: the pieces that make a smithy, a lumbermill, a mine, a tavern front and a threshing floor
# recognisable. Executed by families/props/build.py into its own namespace (it uses the build's parts,
# materials and helpers), so it reads like the rest of that file; kept apart so other work on build.py
# doesn't collide with it.

for _m in ("purple", "pine"): MATS.setdefault(_m, None)   # the pergola vine: grapes and its darker leaves, flat

# ---------------------------------------------------------------- smithy
def forge_large():
    """A big stone forge to stand against a wall: a raised hearth with an arched fire mouth glowing on its front,
    a stone hood drawn in above it to a square stack that rises 6.4, over a one-storey roof's ridge, and
    bellows on its +X side. Front -Z in glTF; its back (y -0.65 here) goes against the wall or 0.3 off it,
    clear of a gable's verge."""
    ps = [(ASHLAR, (-1.08, -0.68, 0.0), (1.08, 0.72, 0.15), None),                                  # plinth
          (STONE, (-1.0, -0.65, 0.15), (1.0, 0.20, 1.50), None),                                    # body behind the mouth
          (STONE, (-1.0, 0.20, 0.15), (-0.45, 0.60, 1.50), None), (STONE, (0.45, 0.20, 0.15), (1.0, 0.60, 1.50), None),   # jambs
          (STONE, (-0.45, 0.20, 0.15), (0.45, 0.60, 0.55), None)]                                   # under the hearth
    for x0, x1, z0 in ((-0.45, -0.38, 1.15), (-0.38, -0.28, 1.25), (-0.28, -0.15, 1.32), (-0.15, 0.15, 1.36), (0.15, 0.28, 1.32), (0.28, 0.38, 1.25), (0.38, 0.45, 1.15)):
        ps.append((STONE, (x0, 0.20, z0), (x1, 0.60, 1.50), None))                                # the arch, stepped
    # dressed voussoirs and jambs round the mouth, standing a little proud
    ps += [(ASHLAR, (-0.58, 0.60, 0.50), (-0.45, 0.65, 1.16), None), (ASHLAR, (0.45, 0.60, 0.50), (0.58, 0.65, 1.16), None),
           (ASHLAR, (-0.58, 0.60, 0.48), (0.58, 0.66, 0.56), None)]
    for k in range(7):
        cx, cz = 0.51 * math.cos(math.radians(180 - k * 30)), 1.15 + 0.32 * math.sin(math.radians(180 - k * 30))
        ps.append(stick(ASHLAR, (cx * 0.86, 0.625, 1.15 + (cz - 1.15) * 0.75), (cx * 1.12, 0.625, 1.15 + (cz - 1.15) * 1.18), 0.11, 0.05))
    # the fire: a bed of coals on the hearth, flames standing up in the mouth, the back of the mouth lit
    ps += [(GLASS, (-0.40, 0.22, 0.55), (0.40, 0.58, 0.63), None), (GLASS, (-0.34, 0.205, 0.63), (0.34, 0.21, 1.02), None)]
    for x, h in ((-0.22, 0.98), (0.02, 1.12), (0.24, 0.92)):
        ps.append(hull(GLASS, [(x - 0.10, 0.30, 0.63), (x + 0.10, 0.30, 0.63), (x - 0.10, 0.46, 0.63), (x + 0.10, 0.46, 0.63), (x + 0.02, 0.37, h)]))
    j = rnd(41)
    for i in range(6): ps.append(blobp('ink', (-0.32 + 0.13 * i, 0.50 + 0.06 * j(), 0.64), 0.05, sq=0.5, seed=60 + i))
    # a working ledge either side of the mouth, at the hearth's height
    ps += [(ASHLAR, (-1.04, 0.10, 0.82), (-0.60, 0.72, 0.90), None), (ASHLAR, (0.60, 0.10, 0.82), (1.04, 0.72, 0.90), None)]
    # the hood: drawn in from the body to the stack, a dressed course at its foot
    ps += [(ASHLAR, (-1.05, -0.68, 1.50), (1.05, 0.66, 1.60), None),
           hull(STONE, [(sx * 1.0, y, 1.60) for sx in (-1, 1) for y in (-0.65, 0.62)] + [(sx * 0.44, y, 2.55) for sx in (-1, 1) for y in (-0.65, 0.10)])]
    # the stack, a band at the eave line, a cap and its dark mouth
    ps += [(STONE, (-0.42, -0.65, 2.55), (0.42, 0.08, 6.25), None), (ASHLAR, (-0.47, -0.70, 3.85), (0.47, 0.13, 3.95), None),
           (ASHLAR, (-0.52, -0.75, 6.25), (0.52, 0.18, 6.38), None), (STONE, (-0.30, -0.53, 6.38), (0.30, -0.04, 6.52), None),
           ('ink', (-0.20, -0.43, 6.52), (0.20, -0.14, 6.521), None)]
    # bellows on the +X side: a leather bag on a frame, its nozzle into the side of the hearth, a lever over it
    ps += [hull(BURLAP, [(1.02, -0.20, 0.55), (1.02, 0.30, 0.55), (1.65, 0.0, 0.48), (1.65, 0.10, 0.48), (1.02, -0.15, 0.82), (1.02, 0.25, 0.82), (1.60, 0.05, 0.58)]),
           (TIMBER, (1.25, -0.10, 0.0), (1.37, 0.20, 0.50), 'z'), (TIMBER, (1.62, -0.05, 0.0), (1.72, 0.15, 0.48), 'z'),
           rod(TIMBER, (1.35, 0.95), (1.95, 1.45), 0.06, (0.02, 0.10))]
    return ps

def forge_hood():
    """The forge's hood: a pent roof on two posts, its back on a ledger fixed to a house wall (origin: the wall's
    outer face at ground, the hood's centre), falling 3.0 out to a front beam at 2.45. Open at the front and both
    sides, so the fire shows from three ways. Covers forge_b (or forge_a) set against the wall under it; their
    stacks go up through it."""
    X, YF = 1.75, 2.85                                 # half width at the posts; post line out from the wall
    ZB, ZF = 3.15, 2.45                               # ledger and front beam tops
    sl = (ZB - ZF) / YF
    zr = lambda y: ZB + 0.04 - y * sl
    ps = [(TIMBER, (x - 0.09, YF - 0.09, 0.0), (x + 0.09, YF + 0.09, ZF - 0.18), 'z') for x in (-X, X)]
    ps += [(STONE, (x - 0.14, YF - 0.14, 0.0), (x + 0.14, YF + 0.14, 0.16), None) for x in (-X, X)]
    ps += [(TIMBER, (-X - 0.30, YF - 0.10, ZF - 0.22), (X + 0.30, YF + 0.10, ZF), 'x'),             # front beam
           (TIMBER, (-X - 0.30, 0.01, ZB - 0.18), (X + 0.30, 0.15, ZB), 'x')]                       # ledger on the wall
    for x in (-X, X):
        ps.append(rod(TIMBER, (0.02, ZB - 0.04), (YF + 0.12, zr(YF + 0.12) - 0.08), 0.14, (x - 0.07, x + 0.07), plane='y'))   # rafters
        ps.append(rod(TIMBER, (x + (0.55 if x < 0 else -0.55), ZF - 0.18), (x, ZF - 0.80), 0.08, (YF - 0.04, YF + 0.04)))   # knee braces
        ps.append(rod(TIMBER, (YF - 0.55, ZF - 0.18 + 0.55 * sl), (YF, ZF - 0.80), 0.08, (x - 0.04, x + 0.04), plane='y'))
    ps.append(('ext', 'roof', [(-0.02, zr(-0.02)), (YF + 0.55, zr(YF + 0.55)), (YF + 0.55, zr(YF + 0.55) + 0.14), (-0.02, zr(-0.02) + 0.14)], -X - 0.45, X + 0.45, 4))
    ps.append(('ext', 'roof', [(-0.02, zr(-0.02) + 0.14), (0.30, zr(0.30) + 0.14), (0.30, zr(0.30) + 0.22), (-0.02, zr(-0.02) + 0.22)], -X - 0.45, X + 0.45, 0))   # flashing on the wall
    # tools hung on the -X post: tongs, a hammer, horseshoes on a peg
    x = -X + 0.10
    ps += [(IRON, (x, YF - 0.04, 1.05), (x + 0.03, YF + 0.0, 1.70), None), (IRON, (x, YF + 0.02, 1.10), (x + 0.03, YF + 0.06, 1.72), None),
           (TIMBER, (x, YF - 0.06, 1.80), (x + 0.16, YF + 0.06, 1.86), 'x'),
           (IRON, (x + 0.05, YF - 0.08, 1.48), (x + 0.09, YF + 0.08, 1.52), None), (IRON, (x + 0.05, YF - 0.08, 1.36), (x + 0.09, YF - 0.04, 1.52), None),
           (IRON, (x + 0.05, YF + 0.04, 1.36), (x + 0.09, YF + 0.08, 1.52), None)]
    return ps

def trough_quench():
    """The smith's slack trough: a low stone trough of dark water, cinders on its rim, bars and tongs left in it."""
    hx, hy, h = 0.62, 0.30, 0.55
    ps = [(STONE, (-hx, -hy, 0.0), (hx, -hy + 0.10, h), None), (STONE, (-hx, hy - 0.10, 0.0), (hx, hy, h), None),
          (STONE, (-hx, -hy + 0.10, 0.0), (-hx + 0.10, hy - 0.10, h), None), (STONE, (hx - 0.10, -hy + 0.10, 0.0), (hx, hy - 0.10, h), None),
          (STONE, (-hx + 0.10, -hy + 0.10, 0.0), (hx - 0.10, hy - 0.10, 0.12), None),
          ('ink', (-hx + 0.10, -hy + 0.10, 0.44), (hx - 0.10, hy - 0.10, 0.47), None),           # slack water, black with scale
          (ASHLAR, (-hx - 0.03, -hy - 0.03, h), (hx + 0.03, -hy + 0.09, h + 0.06), None), (ASHLAR, (-hx - 0.03, hy - 0.09, h), (hx + 0.03, hy + 0.03, h + 0.06), None),
          (ASHLAR, (-hx - 0.03, -hy + 0.09, h), (-hx + 0.09, hy - 0.09, h + 0.06), None), (ASHLAR, (hx - 0.09, -hy + 0.09, h), (hx + 0.03, hy - 0.09, h + 0.06), None)]
    ps += [stick(IRON, (-0.30, -0.12, 0.30), (-0.05, 0.10, 0.92), 0.045),              # tongs and two bars standing in it
           stick(IRON, (-0.24, -0.08, 0.30), (0.02, 0.14, 0.88), 0.04),
           stick(IRON, (0.25, 0.0, 0.30), (0.42, -0.10, 0.80), 0.05), stick(IRON, (0.32, 0.08, 0.30), (0.50, 0.06, 0.74), 0.05)]
    ps += bumps('ink', [(-0.45, -0.23, h + 0.04), (0.10, 0.25, h + 0.04), (0.48, 0.20, h + 0.04)], 0.05)   # clinker on the rim
    return ps

def shoeing_frame():
    """A shoeing frame (a travis): four heavy posts on a sill, rails at belly and back height down both sides,
    a yoke beam at the front, a windlass roller on one side for the belly sling, and a foot rest on a post.
    Long axis X, the horse's head toward +X: horse_a stands in it at the same origin and turn."""
    L, Wd = 1.15, 0.52                                 # half length, half width between post centres
    ps = []
    for x in (-L, L):
        for y in (-Wd, Wd):
            ps += [(TIMBER, (x - 0.09, y - 0.09, 0.0), (x + 0.09, y + 0.09, 1.95), 'z'), (TIMBER, (x - 0.11, y - 0.11, 1.95), (x + 0.11, y + 0.11, 2.02), None)]
    ps += [(TIMBER, (-L - 0.12, y - 0.07, 0.0), (L + 0.12, y + 0.07, 0.14), 'x') for y in (-Wd, Wd)]          # sills
    ps += [(TIMBER, (x - 0.07, -Wd - 0.12, 0.0), (x + 0.07, Wd + 0.12, 0.14), 'y') for x in (-L, L)]
    for y in (-Wd, Wd):                                                               # side rails: belly and back
        s = -1 if y < 0 else 1
        ps += [(TIMBER, (-L - 0.04, y + s * 0.09, 0.82), (L + 0.04, y + s * 0.17, 0.94), 'x'),
               (TIMBER, (-L - 0.04, y + s * 0.09, 1.40), (L + 0.04, y + s * 0.17, 1.52), 'x')]
    ps += [(TIMBER, (L - 0.10, -Wd - 0.12, 1.84), (L + 0.10, Wd + 0.12, 1.98), 'y'),   # yoke beam over the front
           (TIMBER, (-L - 0.10, -Wd - 0.12, 1.84), (-L + 0.10, Wd + 0.12, 1.98), 'y'),  # and the back
           (TIMBER, (-L - 0.04, -0.05, 1.92), (L + 0.04, 0.05, 2.02), 'x')]               # ridge bar
    # the windlass roller on the -Y side, a spoked wheel at its +X end, and the sling hanging slack from it
    ps += [lathe(TIMBER, [(-L + 0.10, 0.08), (L - 0.10, 0.08)], 8, axis='x', c=(0, -Wd - 0.22, 1.62), grain=1),
           (TIMBER, (L - 0.06, -Wd - 0.26, 1.58), (L + 0.20, -Wd - 0.18, 1.66), 'x')]
    for k in range(4):
        a = math.radians(45 * k)
        ps.append(stick(TIMBER, (L + 0.16, -Wd - 0.22 + 0.30 * math.cos(a), 1.62 + 0.30 * math.sin(a)), (L + 0.16, -Wd - 0.22 - 0.30 * math.cos(a), 1.62 - 0.30 * math.sin(a)), 0.05))
    ps.append(hull(BURLAP, [(-0.40, -Wd - 0.24, 1.56), (0.40, -Wd - 0.24, 1.56), (-0.40, -Wd - 0.18, 1.56), (0.40, -Wd - 0.18, 1.56),
                            (-0.36, -Wd + 0.02, 0.98), (0.36, -Wd + 0.02, 0.98), (-0.36, -Wd + 0.08, 1.02), (0.36, -Wd + 0.08, 1.02)], 1))
    # a foot rest: a short post with a padded cradle beside the back -Y post, a hoof stand
    ps += [(TIMBER, (-L + 0.30, -Wd - 0.45, 0.0), (-L + 0.42, -Wd - 0.33, 0.55), 'z'),
           (TIMBER, (-L + 0.24, -Wd - 0.51, 0.55), (-L + 0.48, -Wd - 0.27, 0.62), None),
           ring(IRON, [(0.0, 0.06), (0.02, 0.06)], 0.02, 6, c=(-L + 0.36, -Wd - 0.39, 0.62))[0]]
    # the horse's tie ring on the yoke beam
    ps.append(ring(IRON, [(0.0, 0.06), (0.03, 0.06)], 0.025, 6, axis='x', c=(L + 0.10, 0.0, 1.70))[0])
    return ps

def coal_heap():
    """The smith's coal, tipped against a wall: three lumpy heaps run together, low at the ends, with a
    shovel stuck in the biggest and lumps spilled round the foot. Long axis X."""
    j = rnd(77)
    ps = []
    for cx, cy, r, h in ((-0.55, 0.05, 0.62, 0.62), (0.25, -0.05, 0.78, 0.86), (0.95, 0.12, 0.48, 0.44)):
        pts = []
        for k in range(9):
            a = 2 * math.pi * (k + 0.3 * j()) / 9
            rr = r * (0.85 + 0.3 * j())
            pts += [(cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a), 0.0), (cx + rr * 0.55 * math.cos(a + 0.3), cy + rr * 0.45 * math.sin(a + 0.3), h * (0.45 + 0.2 * j()))]
        pts.append((cx + 0.08 * (j() - 0.5), cy + 0.08 * (j() - 0.5), h))
        ps.append(hull('ink.301', pts, 0))
    ps += [stick(TIMBER, (0.30, -0.10, 0.70), (0.62, -0.26, 1.45), 0.05),                            # the shovel: haft
           hull(IRON, [(0.18, -0.10, 0.55), (0.40, -0.06, 0.55), (0.18, -0.04, 0.85), (0.40, 0.0, 0.85), (0.20, -0.14, 0.58), (0.38, -0.10, 0.58)])]
    ps += bumps('ink.301', [(-1.15, -0.30, 0.0), (-0.30, -0.62, 0.0), (0.70, -0.55, 0.0), (1.45, -0.10, 0.0), (0.45, 0.70, 0.0)], 0.06)
    return ps

# ---------------------------------------------------------------- lumbermill
def saw_pit():
    """A saw pit: a timber-kerbed pit 3.8 x 1.1 (its floor dark, below the camera's sight), two bearers across it,
    a squared baulk on them half sawn down its length, the pit saw standing in the cut with its tiller handle
    up top, a ladder out of one end, and sawdust heaped at the side. Long axis X."""
    ps = [('ink', (-1.90, -0.55, 0.0), (1.90, 0.55, 0.012), None)]                           # the pit
    ps += [(TIMBER, (-2.10, y0, 0.0), (2.10, y1, 0.14), 'x') for y0, y1 in ((-0.75, -0.55), (0.55, 0.75))]   # kerb sleepers
    ps += [(TIMBER, (x0, -0.55, 0.0), (x1, 0.55, 0.14), 'y') for x0, x1 in ((-2.10, -1.90), (1.90, 2.10))]
    ps += [(STAVE, (-1.88, y0, 0.0), (1.88, y1, 0.02), 'x') for y0, y1 in ((-0.55, -0.50), (0.50, 0.55))]   # the lining's top edge
    for x in (-1.25, 0.95):                                                                  # bearers across the pit
        ps.append((TIMBER, (x - 0.09, -0.86, 0.14), (x + 0.09, 0.86, 0.32), 'y'))
    # the baulk: squared, bark left on its arrises, a kerf down its middle from the +X end to the saw
    ps += [(TIMBER, (-2.30, -0.20, 0.32), (2.25, 0.20, 0.72), 'x'),
           ('wood.303', (2.25, -0.18, 0.34), (2.26, 0.18, 0.70), None), ('wood.303', (-2.31, -0.18, 0.34), (-2.30, 0.18, 0.70), None),
           ('ink', (0.55, -0.015, 0.715), (2.26, 0.015, 0.722), None), ('ink', (2.255, -0.015, 0.34), (2.262, 0.015, 0.72), None)]
    ps += [lathe('wood', [(-2.30, 0.03), (2.25, 0.03)], 4, axis='x', c=(0, sy * 0.20, 0.72), grain=1) for sy in (-1, 1)]   # waney edges
    # the pit saw: a long blade on edge in the kerf, the tiller (a cross handle) at its top, the box handle low in the pit
    ps += [(IRON, (0.48, -0.012, 0.03), (0.60, 0.012, 1.70), None),
           (TIMBER, (0.50, -0.30, 1.70), (0.58, 0.30, 1.78), 'y'), (TIMBER, (0.52, -0.04, 1.60), (0.56, 0.04, 1.70), 'z'),
           (TIMBER, (0.46, -0.22, 0.10), (0.62, 0.22, 0.16), 'y')]
    # the ladder out of the -X end, leaning on the kerb
    for sy in (-0.20, 0.20):
        ps.append(stick(TIMBER, (-1.55, sy, 0.01), (-2.02, sy, 1.05), 0.05))
    for k in range(4):
        t = 0.12 + 0.24 * k; ps.append((TIMBER, (-1.55 - 0.47 * t / 1.04 * 1.0 - 0.03, -0.20, 0.01 + t), (-1.55 - 0.47 * t / 1.04 + 0.01, 0.20, 0.05 + t), 'y'))
    # sawdust: in heaps beside the pit under the cut, pale
    ps += [lathe('wood.303', [(0.0, 0.40), (0.06, 0.30), (0.12, 0.10)], 8, c=(0.70, 1.05, 0), sx=1.3, grain=0),
           lathe('wood.303', [(0.0, 0.24), (0.05, 0.16), (0.08, 0.05)], 7, c=(1.40, -0.98, 0), grain=0)]
    return ps

def plank_stack(kind):
    """Sawn boards drying in a stickered stack on three bearers: each layer its own boards (widths, lengths and
    ends all different), sticks across between layers, the top layer uneven, a board or two cast on top. Long axis X."""
    R = rnd(13 if kind == 'tall' else 29)
    layers = 7 if kind == 'tall' else 4
    ps = [(TIMBER, (x - 0.08, -0.62, 0.0), (x + 0.08, 0.62, 0.14), 'y') for x in (-0.95, 0.05, 1.00)]
    z = 0.14
    for L in range(layers):
        y = -0.56 + 0.04 * R()
        while y < 0.50:
            w = 0.18 + 0.12 * R()
            if y + w > 0.58: break
            if L == layers - 1 and R() < 0.3: y += w + 0.02; continue       # the top layer has gaps
            x0 = -1.15 - 0.20 * R(); x1 = 1.10 + 0.25 * R()
            ps += [(STAVE, (x0, y, z), (x1, y + w - 0.015, z + 0.05), 'x'),
                   ('wood.303', (x1, y + 0.005, z + 0.005), (x1 + 0.006, y + w - 0.02, z + 0.045), None)]
            y += w + 0.004 + 0.02 * R()
        z += 0.05
        if L < layers - 1:
            ps += [(TIMBER, (x - 0.03, -0.60, z), (x + 0.03, 0.60, z + 0.035), 'y') for x in (-0.95, 0.05, 1.00)]   # stickers
            z += 0.035
    # boards cast on top, askew
    ps.append(rod(STAVE, (-0.90, z + 0.02), (0.75, z + 0.11), 0.05, (-0.30 + 0.2 * R(), -0.05 + 0.2 * R())))
    if kind == 'tall':   # a weighting of offcuts on the top and a plank leaning at the end
        ps += [(STAVE, (0.30, -0.25, z), (0.80, 0.05, z + 0.08), 'x'), stick(STAVE, (1.70, 0.10, 0.0), (1.30, 0.05, z - 0.10), 0.22, 0.05)]
    else:
        ps.append(stick(STAVE, (-1.70, -0.20, 0.0), (-1.25, -0.30, z + 0.05), 0.24, 0.05))
    return ps

def log_deck():
    """Felled logs waiting for the pit, rolled onto two skids: a bottom row of five, two on top, every log its own
    girth and length, chocks at the ends of the row, a cant hook leant on it. Long axis X."""
    R = rnd(57)
    ps = [lathe(TIMBER, [(-1.05, 0.11), (1.05, 0.11)], 6, axis='y', c=(x, 0, 0.10), grain=2) for x in (-0.95, 0.90)]   # skids
    ps += [(TIMBER, (x - 0.12, -1.05, 0.0), (x + 0.12, -0.90, 0.08), None) for x in (-0.95, 0.90)]
    def log(cy, cz, r, x0, x1):
        return [lathe(TIMBER, [(x0, r), (x1, r * 0.92)], 8, axis='x', c=(0, cy, cz), grain=1),
                lathe('wood.303', [(x1 - 0.004, r * 0.86), (x1 + 0.012, r * 0.86)], 8, axis='x', c=(0, cy, cz), grain=0),
                lathe('wood.303', [(x0 - 0.012, r * 0.92), (x0 + 0.004, r * 0.92)], 8, axis='x', c=(0, cy, cz), grain=0)]
    y, row = -0.80, []
    for k in range(5):
        r = 0.15 + 0.08 * R(); y += r
        x0, x1 = -1.35 - 0.35 * R(), 1.30 + 0.40 * R()
        ps += log(y, 0.21 + r, r, x0, x1); row.append((y, r)); y += r + 0.01
    for k in range(2):   # the top row, each in the hollow between two below
        (ya, ra), (yb, rb) = row[k * 2 + 1], row[k * 2 + 2]
        r = 0.13 + 0.05 * R(); cy = (ya + yb) / 2
        cz = 0.21 + max(ra, rb) + r * 0.9 + 0.08
        ps += log(cy, cz, r, -1.10 - 0.3 * R(), 1.05 + 0.3 * R())
    (y0, r0), (y1, r1) = row[0], row[-1]
    for x in (-0.95, 0.90):   # chocks on the skids, either end of the row
        for yy, sgn in ((y0 - r0 - 0.08, 1), (y1 + r1 + 0.08, -1)):
            ps.append(hull(TIMBER, [(x - 0.07, yy - 0.08, 0.21), (x + 0.07, yy - 0.08, 0.21), (x - 0.07, yy + 0.08, 0.21), (x + 0.07, yy + 0.08, 0.21),
                                    (x - 0.07, yy + 0.08 * sgn, 0.36), (x + 0.07, yy + 0.08 * sgn, 0.36)]))
    # the cant hook, leant against the row's end
    ps += [stick(TIMBER, (1.95, -0.40, 0.0), (1.55, -0.30, 1.15), 0.06), stick(IRON, (1.62, -0.32, 0.95), (1.50, -0.18, 0.80), 0.04)]
    return ps

# ---------------------------------------------------------------- mine
ROCK = 'stone.303'      # the props' flat dark stone: spoil, ore
def spoil_heap(kind):
    """Spoil tipped out of the mine, built of rubble: lumps of rock 0.3-1.0 across heaped on each other, each its own
    size and tone, the heap high where the carts tip and spreading away (a), or a rounded tip (b); weeds on the
    older side."""
    R = rnd(71 if kind == 'fan' else 83)
    if kind == 'fan':   # high (1.1) at -X where the carts tip, falling and spreading to +X
        height = lambda x, y: max(0.0, 1.10 - 0.36 * max(0.0, x + 1.2) - 0.55 * abs(y) * (1.2 - 0.15 * (x + 1.6)) ** -1)
        box, n = (-1.7, 1.8, -1.2, 1.2), 34
    else:
        height = lambda x, y: max(0.0, 0.85 * (1 - math.hypot(x / 1.05, y / 0.9)))
        box, n = (-1.0, 1.0, -0.9, 0.9), 18
    ps = []
    placed = 0
    while placed < n:
        x = box[0] + (box[1] - box[0]) * R(); y = box[2] + (box[3] - box[2]) * R()
        h = height(x, y)
        if h <= 0.02 and R() < 0.7: continue
        r = (0.16 + 0.22 * R()) * (0.6 + 0.6 * min(1.0, h + 0.3))
        mat = ROCK if R() < 0.65 else 'stone'
        pts = []
        for k in range(7):
            a_ = 2 * math.pi * (k + 0.4 * R()) / 7
            rr = r * (0.75 + 0.5 * R())
            pts += [(x + rr * math.cos(a_), y + rr * math.sin(a_), max(0.0, h - r * 0.9)), (x + rr * 0.6 * math.cos(a_ + 0.4), y + rr * 0.6 * math.sin(a_ + 0.4), h + r * (0.2 + 0.3 * R()))]
        ps.append(hull(mat, pts, 0)); placed += 1
    # small stuff in the gaps at the foot
    ps += [blobp(ROCK, (box[0] + (box[1] - box[0]) * R(), box[2] + (box[3] - box[2]) * R(), 0.04), 0.06 + 0.04 * R(), sq=0.6, seed=200 + k) for k in range(8)]
    for x, y in ((1.3, 0.9), (1.6, -0.5), (0.7, 1.1)) if kind == 'fan' else ((0.8, 0.45),):
        ps.append(lathe('grass', [(0.0, 0.10), (0.10, 0.06)], 5, c=(x, y, 0.0), grain=0))
    return ps

def mine_winch():
    """A hand winch at the head of the track: a drum between two A-frames on sills, a crank at each end, the rope
    wound on and paid out forward (-Z in glTF) to a hook on the ground, a brake lever."""
    ps = []
    for x in (-0.62, 0.62):
        ps += [(TIMBER, (x - 0.07, -0.65, 0.0), (x + 0.07, 0.65, 0.12), 'y'),
               rod(TIMBER, (-0.50, 0.12), (0.0, 1.05), 0.10, (x - 0.05, x + 0.05), plane='y'), rod(TIMBER, (0.50, 0.12), (0.0, 1.05), 0.10, (x - 0.05, x + 0.05), plane='y'),
               (TIMBER, (x - 0.05, -0.30, 0.50), (x + 0.05, 0.30, 0.58), 'y')]
    ps += [(TIMBER, (-0.69, -0.05, 0.12), (0.69, 0.05, 0.20), 'x'),
           lathe(TIMBER, [(-0.55, 0.17), (0.55, 0.17)], 8, axis='x', c=(0, 0, 0.98), grain=1),
           lathe('wood.303', [(-0.56, 0.18), (-0.54, 0.18)], 8, axis='x', c=(0, 0, 0.98), grain=0), lathe('wood.303', [(0.54, 0.18), (0.56, 0.18)], 8, axis='x', c=(0, 0, 0.98), grain=0),
           lathe(BURLAP, [(-0.40, 0.21), (0.30, 0.21)], 8, axis='x', c=(0, 0, 0.98), grain=1)]            # rope wound on
    for x, sgn in ((-0.70, -1), (0.70, 1)):                                                         # cranks
        ps += [lathe(IRON, [(min(x, x + 0.10 * sgn), 0.03), (max(x, x + 0.10 * sgn), 0.03)], 6, axis='x', c=(0, 0, 0.98), grain=0),
               (IRON, (x + 0.08 * sgn - 0.025, -0.025, 0.98), (x + 0.08 * sgn + 0.025, 0.025, 1.36), None),
               lathe(TIMBER, [(min(x + 0.08 * sgn, x + 0.30 * sgn), 0.03), (max(x + 0.08 * sgn, x + 0.30 * sgn), 0.03)], 6, axis='x', c=(0, 0, 1.34), grain=1)]
    ps += [stick(BURLAP, (0.20, 0.18, 0.92), (0.25, 1.70, 0.03), 0.04),                         # the rope paid out
           hull(IRON, [(0.18, 1.70, 0.0), (0.32, 1.70, 0.0), (0.18, 1.84, 0.0), (0.32, 1.84, 0.0), (0.25, 1.76, 0.12)]),
           stick(TIMBER, (-0.62, -0.20, 0.55), (-0.85, -0.55, 1.25), 0.05)]                        # brake lever
    return ps

GAUGE = 0.30     # half the rail gauge: rails 0.6 apart
RAIL_TOP = 0.17
def track(kind):
    """One 2.5 slice of narrow mine track along X: two flat-bottomed rails on rough sleepers in a bed of grey ballast.
    Sleepers are set by hand: each its own spacing, length and a little skew; one split, one sunk. Rails run seam to
    seam, so any mids butt. l: a buffer stop at its -X end. r: the rails run on 0.5 past the seam into a mine's mouth."""
    R = rnd({'mid_a': 3, 'mid_b': 7, 'l': 11, 'r': 17}[kind])
    x0 = -1.0 if kind == 'l' else -1.25
    x1 = 1.75 if kind == 'r' else 1.25
    ps = [hull(ROCK, [(x0, -0.55, 0.0), (x1, -0.55, 0.0), (x0, 0.55, 0.0), (x1, 0.55, 0.0), (x0, -0.42, 0.05), (x1, -0.42, 0.05), (x0, 0.42, 0.05), (x1, 0.42, 0.05)], 0)]
    x = x0 + 0.10 + 0.08 * R()
    while x < x1 - 0.12:
        L = 0.40 + 0.08 * R(); sk = (R() - 0.5) * 0.12; w = 0.07 + 0.02 * R(); sunk = 0.03 if R() < 0.15 else 0.0
        ps.append(hull(TIMBER, [(x - w + sk * sy, sy * L, zz) for sy in (-1, 1) for zz in (0.02 - sunk, 0.10 - sunk)] + [(x + w + sk * sy, sy * L, zz) for sy in (-1, 1) for zz in (0.02 - sunk, 0.10 - sunk)], 2))
        x += 0.40 + 0.12 * R()
    for sy in (-1, 1):
        y = sy * GAUGE
        ps += [(IRON, (x0, y - 0.04, 0.10), (x1, y + 0.04, 0.12), 'x'), (IRON, (x0, y - 0.018, 0.12), (x1, y + 0.018, RAIL_TOP), 'x')]
    if kind == 'l':   # the buffer stop: a heavy baulk across the rails on two posts, earth banked behind it
        ps += [(TIMBER, (-1.20, -0.55, 0.0), (-1.02, -0.37, 0.52), 'z'), (TIMBER, (-1.20, 0.37, 0.0), (-1.02, 0.55, 0.52), 'z'),
               (TIMBER, (-1.04, -0.62, 0.22), (-0.86, 0.62, 0.48), 'y'),
               hull('stone', [(-1.20, -0.70, 0.0), (-1.20, 0.70, 0.0), (-1.20, -0.50, 0.42), (-1.20, 0.50, 0.42), (-1.25, -0.80, 0.0), (-1.25, 0.80, 0.0)], 0)]
    if kind == 'mid_b':   # a dropped lump of ore and a lost shovel beside the rails
        ps += [blobp(ROCK, (0.40, 0.52, 0.06), 0.09, sq=0.7, seed=5), blobp(ROCK, (-0.70, -0.50, 0.05), 0.07, sq=0.7, seed=6)]
    return ps

def mine_cart(load):
    """A mine tub on the track: a tapered plank box strapped with iron on four small wheels at the track's gauge.
    Its origin is the ground under its middle, on the track's line, so it takes a track slice's origin and turn."""
    WZ = RAIL_TOP + 0.13                                     # wheel centres: the wheels' rims on the rails
    ps = []
    for x in (-0.30, 0.30):
        for sy in (-1, 1):
            ps.append(lathe(IRON, [(sy * GAUGE - 0.04, 0.13), (sy * GAUGE + 0.04, 0.13)], 8, axis='y', c=(x, 0, WZ), grain=0))
        ps.append(lathe(IRON, [(-GAUGE - 0.06, 0.03), (GAUGE + 0.06, 0.03)], 6, axis='y', c=(x, 0, WZ), grain=0))
    z0 = WZ + 0.06
    ps.append((TIMBER, (-0.42, -0.24, z0 - 0.06), (0.42, 0.24, z0), 'x'))                       # the frame under the tub
    ps.append(hull(STAVE, [(sx * 0.42, sy * 0.30, z0) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.56, sy * 0.40, z0 + 0.55) for sx in (-1, 1) for sy in (-1, 1)], 1))
    ps.append(hull('ink', [(sx * 0.49, sy * 0.33, z0 + 0.30) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.51, sy * 0.35, z0 + 0.551) for sx in (-1, 1) for sy in (-1, 1)], 0))   # the dark inside
    for x in (-0.36, 0.0, 0.36):                                                                 # iron straps round it
        ps.append(hull(IRON, [(x - 0.03, sy * (0.32 + 0.11 * t), z0 + 0.55 * t) for sy in (-1, 1) for t in (0.0, 1.0)] + [(x + 0.03, sy * (0.33 + 0.11 * t), z0 + 0.55 * t) for sy in (-1, 1) for t in (0.0, 1.0)], 0))
    ps += [(IRON, (-0.58, -0.42, z0 + 0.53), (0.58, -0.38, z0 + 0.59), 'x'), (IRON, (-0.58, 0.38, z0 + 0.53), (0.58, 0.42, z0 + 0.59), 'x')]
    if load:   # heaped with ore and rock
        R = rnd(91)
        ps.append(hull(ROCK, [(sx * 0.48, sy * 0.32, z0 + 0.48) for sx in (-1, 1) for sy in (-1, 1)] + [(0.05, 0.0, z0 + 0.78), (-0.25, 0.05, z0 + 0.70), (0.30, -0.06, z0 + 0.68)], 0))
        for k in range(9):
            ps.append(blobp(ROCK if k % 3 else 'stone', (-0.38 + 0.76 * R(), -0.24 + 0.48 * R(), z0 + 0.62 + 0.12 * R()), 0.06 + 0.05 * R(), sq=0.7, seed=120 + k))
    return ps

# ---------------------------------------------------------------- tavern
def cask(cx, cy, cz, k=1.0, tap=False, chalk=None):
    """A cask lying with its head to the front (+Y here, -Z in glTF): bulged staves, four hoops, the head's boards and
    a darker chime round it. k scales it; tap puts a spigot in the head; chalk a mark on the head."""
    L, R0, R1 = 0.46 * k, 0.26 * k, 0.32 * k
    pr = [(-L, R0), (0.0, R1), (L, R0)]
    ps = [lathe(STAVE, pr, 10, axis='y', c=(cx, cy, cz), grain=2)]
    for h in (-0.36, -0.22, 0.22, 0.36):
        r = barrel_r(pr, h * k) + 0.018 * k
        ps.append(lathe(IRON, [(h * k - 0.035 * k, r), (h * k + 0.035 * k, r)], 10, axis='y', c=(cx, cy, cz), grain=0))
    ps += [lathe(TIMBER, [(L - 0.01, R0 * 0.86), (L + 0.008, R0 * 0.86)], 10, axis='y', c=(cx, cy, cz), grain=1),   # the head
           lathe(TIMBER, [(-L - 0.008, R0 * 0.86), (-L + 0.01, R0 * 0.86)], 10, axis='y', c=(cx, cy, cz), grain=1)]
    if tap:
        ps += [(IRON, (cx - 0.025, cy + L, cz - R0 * 0.55), (cx + 0.025, cy + L + 0.12, cz - R0 * 0.45), None),
               (IRON, (cx - 0.02, cy + L + 0.09, cz - R0 * 0.75), (cx + 0.02, cy + L + 0.13, cz - R0 * 0.45), None),
               (TIMBER, (cx - 0.05, cy + L + 0.02, cz - R0 * 0.40), (cx + 0.05, cy + L + 0.06, cz - R0 * 0.32), 'x')]
    if chalk:   # a chalked mark on the head: a cross or a bar, pale
        x, z = chalk
        ps += [('bone', (cx + x - 0.07 * k, cy + L + 0.009, cz + z - 0.012), (cx + x + 0.07 * k, cy + L + 0.012, cz + z + 0.012), None)]
    return ps

def cask_stack(kind):
    """Casks on a stillage against an inn wall, heads out: a row on two timbers, the next row in the hollows, each
    cask its own size, one tapped with a jug under it. a: three, two and one; b: two and one, a keg on its end beside."""
    R = rnd(31 if kind == 'tall' else 47)
    ps = [(TIMBER, (-1.30 if kind == 'tall' else -0.95, y - 0.08, 0.0), (1.30 if kind == 'tall' else 0.95, y + 0.08, 0.16), 'x') for y in (-0.25, 0.25)]
    n0 = 3 if kind == 'tall' else 2
    rows, z = [], 0.16
    xs = [(-0.70, 0.0, 0.70) if kind == 'tall' else (-0.36, 0.36)][0]
    row = []
    for j, x in enumerate(xs):
        k = 1.0 + 0.10 * (R() - 0.5)
        r = 0.32 * k
        ps += cask(x + 0.04 * (R() - 0.5), 0.02 * (R() - 0.5), z + r, k, tap=(j == 1 if kind == 'tall' else j == 0), chalk=(0.08, 0.10) if R() < 0.5 else None)
        row.append((x, z + r, r))
    rows.append(row)
    while len(row) > 1:   # each next row sits in the hollows of the one below
        nxt = []
        for (xa, za, ra), (xb, zb, rb) in zip(row, row[1:]):
            k = 0.92 + 0.12 * R(); r = 0.32 * k
            x = (xa + xb) / 2; d = (xb - xa) / 2
            zc = max(za, zb) + math.sqrt(max(0.0, (ra + r) ** 2 - d ** 2)) - 0.04
            ps += cask(x + 0.03 * (R() - 0.5), -0.06 + 0.04 * R(), zc, k, chalk=(-0.06, 0.05) if R() < 0.4 else None)
            nxt.append((x, zc, r))
        row = nxt
    # chocks under the bottom row, a jug under the tap, a mallet on the stillage
    for x, zc, r in rows[0]:
        for sx in (-1, 1):
            ps.append(hull(TIMBER, [(x + sx * r * 0.62 + dx, y, z0) for dx in (-0.05, 0.05) for y in (-0.33, 0.33) for z0 in (0.16, 0.24)]))
    tx = rows[0][1 if kind == 'tall' else 0][0]
    ps += [lathe(CLAY, [(0.0, 0.07), (0.10, 0.09), (0.18, 0.06), (0.22, 0.05)], 8, c=(tx, 0.62, 0), grain=0)]
    if kind != 'tall':   # a keg on its end and a tankard on it
        ps += shift(barrel(k=0.66), 1.30, 0.05, 0) + [lathe(STAVE, [(0.555, 0.05), (0.675, 0.05)], 6, c=(1.32, 0.05, 0), grain=3)]
    return ps

def pergola(kind):
    """One 2.5 slice of a beer garden's pergola along X: posts at the slice's -X line (and +X for the r end), beams
    along both sides at 2.45, rafters across, a vine over the top in clumps (thicker in some bays, a gap in others),
    trailing down a post here and there. l carries a string of lanterns under its beams."""
    R = rnd({'l': 5, 'mid_a': 9, 'mid_b': 15, 'r': 21}[kind])
    Y, ZT = 1.10, 2.45
    ps = []
    xs = (-1.25, 1.25) if kind == 'r' else (-1.25,)
    for x in xs:
        for sy in (-1, 1):
            ps += [(TIMBER, (x - 0.07, sy * Y - 0.07, 0.0), (x + 0.07, sy * Y + 0.07, ZT), 'z'), (STONE, (x - 0.11, sy * Y - 0.11, 0.0), (x + 0.11, sy * Y + 0.11, 0.08), None)]
            d = 1 if x < 0 else -1
            ps.append(stick(TIMBER, (x + d * 0.40, sy * Y, ZT - 0.08), (x + d * 0.05, sy * Y, ZT - 0.45), 0.06))   # a knee brace
    for sy in (-1, 1):
        ps.append((TIMBER, (-1.25, sy * Y - 0.07, ZT), (1.25, sy * Y + 0.07, ZT + 0.16), 'x'))
    for k in range(4):   # rafters across, overhanging
        x = -1.25 + 0.3125 + 0.625 * k
        ps.append((TIMBER, (x - 0.04, -Y - 0.30, ZT + 0.16), (x + 0.04, Y + 0.30, ZT + 0.26), 'y'))
    # the vine: clumps along and across the top, by draw, so no two bays alike
    n = {'l': 20, 'mid_a': 28, 'mid_b': 13, 'r': 22}[kind]
    for k in range(n):
        x = -1.2 + 2.4 * R(); y = -1.35 + 2.7 * R(); w = 0.22 + 0.26 * R()
        ps.append(hull('grass' if k % 3 else 'pine', [(x + w * 0.5 * math.cos(a * 1.047), y + w * 0.45 * math.sin(a * 1.047), ZT + 0.20 + dz) for a in range(6) for dz in (0.0, 0.14 + 0.08 * R())], 0))
        if R() < 0.35:   # grapes hanging under it
            ps.append(lathe('purple', [(0.0, 0.0), (0.06, 0.05), (0.14, 0.03)], 6, c=(x, y, ZT - 0.02), grain=0))
    for k in range(2 if kind != 'mid_b' else 1):   # trailing down a post in leafy lumps, thinning toward the foot
        sy = 1 if R() < 0.5 else -1; x = xs[0]; z = ZT + 0.05; w = 0.26
        while z > 0.9 + 0.6 * R():
            ox, oy = (R() - 0.5) * 0.10, (R() - 0.5) * 0.10
            ps.append(hull('grass' if R() < 0.6 else 'pine', [(x + ox + w * 0.5 * math.cos(a * 1.257), sy * Y + oy + w * 0.5 * math.sin(a * 1.257), z + dz) for a in range(5) for dz in (-0.12, 0.10)], 0))
            z -= 0.20 + 0.06 * R(); w *= 0.92
    if kind == 'l':   # lanterns hung on the beams' insides
        for x in (-0.60, 0.65):
            for sy in (-1, 1):
                ps += [(IRON, (x - 0.01, sy * (Y - 0.10) - 0.01, ZT - 0.28), (x + 0.01, sy * (Y - 0.10) + 0.01, ZT), None),
                       ('glow', (x - 0.06, sy * (Y - 0.10) - 0.06, ZT - 0.44), (x + 0.06, sy * (Y - 0.10) + 0.06, ZT - 0.28), None),
                       (IRON, (x - 0.07, sy * (Y - 0.10) - 0.07, ZT - 0.30), (x + 0.07, sy * (Y - 0.10) + 0.07, ZT - 0.27), None)]
    return ps

# ---------------------------------------------------------------- threshing
def flail():
    """Two flails thrown down on the threshing floor's edge: a long hand-staff and a short, thicker swingle joined by a
    leather thong, one lying, one leant on a sheaf; a winnowing basket beside them. Long axis X."""
    ps = [stick(TIMBER, (-0.95, -0.10, 0.03), (0.40, 0.05, 0.03), 0.045),                         # the first flail, lying: staff
          stick(STAVE, (0.48, 0.07, 0.04), (1.18, 0.30, 0.04), 0.07),                              # its swingle, lying askew
          hull('wood.304', [(0.38, 0.0, 0.0), (0.50, 0.12, 0.0), (0.38, 0.0, 0.07), (0.50, 0.12, 0.07)])]   # the leather joint
    # a sheaf on end, the second flail leant on it
    ps += [lathe(FILL['hay'], [(0.0, 0.16), (0.40, 0.11), (0.48, 0.13), (0.80, 0.18)], 8, c=(-0.30, 0.55, 0), grain=3),
           lathe('wood', [(0.36, 0.125), (0.42, 0.125)], 8, c=(-0.30, 0.55, 0), grain=0),
           stick(TIMBER, (0.45, 0.85, 0.0), (-0.12, 0.62, 1.15), 0.045), stick(STAVE, (-0.14, 0.61, 1.14), (-0.20, 0.40, 0.48), 0.065)]
    # the winnowing basket: a shallow scoop of wicker, open at its front, grain in its bottom
    ps += [hull(WICKER, [(0.55 + 0.38 * math.cos(a * 0.785), -0.55 + 0.30 * math.sin(a * 0.785), z) for a in range(8) for z in (0.0, 0.03)], 1),
           hull(WICKER, [(0.17, -0.55 + 0.30 * s_, z) for s_ in (-1, 1) for z in (0.0, 0.22)] + [(0.30, -0.55 + 0.28 * s_, z) for s_ in (-1, 1) for z in (0.0, 0.20)], 1),
           hull(FILL['grain'], [(0.55 + 0.25 * math.cos(a * 1.0), -0.55 + 0.18 * math.sin(a * 1.0), 0.03) for a in range(6)] + [(0.52, -0.55, 0.08)], 0)]
    return ps

# ---------------------------------------------------------------- registering them
def trades_build(B):
    B('forge_b', forge_large()); B('forge_hood_a', forge_hood())
    B('trough_quench_a', trough_quench()); B('shoeing_frame_a', shoeing_frame()); B('coal_heap_a', coal_heap())
    B('spoil_heap_a', spoil_heap('fan')); B('spoil_heap_b', spoil_heap('tip')); B('mine_winch_a', mine_winch())
    B('mine_track_l', track('l')); B('mine_track_mid_a', track('mid_a')); B('mine_track_mid_b', track('mid_b')); B('mine_track_r', track('r'))
    B('mine_cart_a', mine_cart(True)); B('mine_cart_b', mine_cart(False))
    B('cask_stack_a', cask_stack('tall')); B('cask_stack_b', cask_stack('low'))
    for k in ('l', 'mid_a', 'mid_b', 'r'): B(f'pergola_{k}', pergola(k))
    B('flail_a', flail())
    B('saw_pit_a', saw_pit()); B('plank_stack_a', plank_stack('tall')); B('plank_stack_b', plank_stack('low')); B('log_deck_a', log_deck())

def trades_meta(M):
    def put(name, prop, trade, place, attach=('yard',), **kw):
        m = dict(slot='prop_ground', origin='bottom centre', prop=prop, state=prop, attach=list(attach), cluster=['yard'], place=place, trade=trade, states=[name])
        m.update(kw); M[name] = m
    SM = ['smithy']
    put('forge_b', 'forge', 'smith', SM, ('yard', 'wall_base'), front=True, state='large',
        lights=[{'at': g(0, 0.45, 0.85), 'color': '#ff8a3a', 'intensity': 10, 'distance': 6}],
        note='A big stone forge 2.2 wide and 1.4 deep: a raised hearth with an arched fire mouth glowing on its front (-Z in glTF), a stone hood and a square stack '
             'to 6.5, over a one-storey ridge. Bellows on its +X side. Stand its back against a wall, or 0.3 off a gable wall so the stack clears the verge; '
             'under forge_hood_a, with the anvil 1.2 in front of the mouth and a quench trough beside it.')
    put('forge_hood_a', 'forge hood', 'smith', SM, ('wall_base',), front=True, state='pent', set=['forge_hood_a', 'forge_b | forge_a against the wall under it'],
        origin='the host wall\'s outer face at ground, the hood\'s centre; it reaches 2.85 out (to its post line) along -Z in glTF',
        note='The smithy\'s open forge: a tiled pent roof on two posts, its back on a ledger fixed to a house wall at 3.15, falling 3.0 out to a beam at 2.45. '
             'Open at the front and both sides. Give it the house\'s style (own:forge_hood_a#<style>) so its roof covering and timber match the house. Put it against a gable or side wall of a one-storey house with forge_b under it; the forge\'s stack rises through it. '
             'Tongs, a hammer and horseshoes hang on its -X post.')
    put('trough_quench_a', 'quench trough', 'smith', SM, state='stone',
        note='The slack trough: a low stone trough 1.3 x 0.66 of black water, tongs and bars standing in it, clinker on the rim. Beside the anvil, within reach of the forge.')
    put('shoeing_frame_a', 'shoeing frame', 'smith', SM + ['farm_yard'], ('yard', 'street'), front=True, state='travis',
        note='A shoeing frame (travis): four oak posts 2.5 x 1.3 on sills, rails down both sides, yoke beams over each end, a windlass with a slack belly sling on its -Z side (glTF) '
             'and a hoof rest. Long axis X; horse_a stands in it at the same origin and turn, its head to +X. Out in the yard in front of the forge.')
    put('coal_heap_a', 'coal heap', 'smith', SM, ('yard', 'wall_base'), state='heap',
        note='The smith\'s coal tipped against a wall: three heaps run together, 2.8 x 1.4, 0.9 at the top, a shovel stuck in it and lumps round the foot. Long axis X.')
    LM = ['lumbermill', 'workshop']
    put('saw_pit_a', 'saw pit', 'sawyer', LM, state='baulk half sawn',
        note='A saw pit 3.8 x 1.1 in a timber kerb, its floor dark: two bearers across it, a squared baulk on them half sawn down its length (the kerf from +X), '
             'the pit saw standing in the cut, a ladder out of the -X end, sawdust heaped at the side. Long axis X. Under an open shed (two shed_open_end_a) or in the open.')
    put('plank_stack_a', 'plank stack', 'sawyer', LM + ['carpenter'], ('yard', 'wall_base'), state='tall', states=['plank_stack_a', 'plank_stack_b'],
        note='Sawn boards drying in a stickered stack 2.6 long and 1.3 wide on three bearers: seven layers of boards of differing widths and lengths, sticks between, '
             'offcuts weighting the top and a plank leant at the +X end. Long axis X.')
    put('plank_stack_b', 'plank stack', 'sawyer', LM + ['carpenter'], ('yard', 'wall_base'), state='low', variant_of='plank_stack_a',
        note='A lower stack of four layers, gaps in its top layer, a board cast across it and one leant at the -X end.')
    M['plank_stack_b'].pop('states', None)
    put('log_deck_a', 'log deck', 'sawyer', LM + ['woodcutter'], state='logs on skids',
        note='Felled logs on two skids, waiting for the pit: five in a row and two on top, each its own girth and length, chocked at the row\'s ends, '
             'a cant hook leant on the +X end. Long axis X.')
    MN = ['mine']
    put('spoil_heap_a', 'spoil heap', 'miner', MN, state='fan', states=['spoil_heap_a', 'spoil_heap_b'],
        note='Spoil tipped from the mine: a fan of grey rubble 3.6 x 2.6, high (1.1) at -X where the carts tip and spreading to +X, loose rock all over it, weeds on its old edge. '
             'Put the -X end at a track\'s buffer stop (mine_track_l) or a winch.')
    put('spoil_heap_b', 'spoil heap', 'miner', MN, state='tip', variant_of='spoil_heap_a', note='A rounded tip of rubble 2.1 across and 0.85 tall, lumps over it, one weed.')
    M['spoil_heap_b'].pop('states', None)
    put('mine_winch_a', 'mine winch', 'miner', MN, front=True, state='hand winch',
        note='A hand winch: a drum on two A-frames 1.4 wide and 1.4 tall to the crank handles, rope wound on and paid out forward (-Z in glTF) to a hook on the ground, a brake lever at the back. '
             'At the head of an incline or beside the track near the mouth, its front toward the track.')
    for k, v in (('l', 'the buffer stop: a baulk on two posts across the rails at -X, earth banked behind it'), ('mid_a', 'plain'), ('mid_b', 'a few lumps of ore dropped beside the rails'),
                 ('r', 'the end at a mine\'s mouth: the rails run on 0.5 past the +X seam into the adit (mine_adit_a\'s track point)')):
        put(f'mine_track_{k}', 'mine track', 'miner', MN, ('yard', 'street'), state=k, states=None,
            note=f'Narrow mine track (rails 0.6 apart, tops at {RAIL_TOP}) on rough sleepers in grey ballast, one 2.5 slice along X. Any length = mine_track_l + n x mine_track_mid_* + mine_track_r. This slice: {v}.',
            **slice_meta('mid' if k.startswith('mid') else k, 'mine_track', 2.5, 2.5))
        M[f'mine_track_{k}'].pop('states')
    put('mine_cart_a', 'mine cart', 'miner', MN, ('yard',), state='loaded', states=['mine_cart_a', 'mine_cart_b'], fits='mine_track',
        note='A mine tub heaped with ore: a tapered plank box strapped with iron, 1.1 x 0.8, on four small iron wheels 0.6 apart. Its origin is the ground under its middle on the track\'s line: '
             'place it on a mine_track_* slice at the slice\'s origin and turn (or anywhere along the rails), its long axis along the track.')
    put('mine_cart_b', 'mine cart', 'miner', MN, ('yard',), state='empty', variant_of='mine_cart_a', fits='mine_track', note='The tub empty, its dark inside showing. On the track like mine_cart_a.')
    M['mine_cart_b'].pop('states', None)
    TV = ['tavern_front', 'inn_yard']
    put('cask_stack_a', 'cask stack', 'innkeeper', TV + ['cellar'], ('wall_base', 'yard'), front=True, state='six', states=['cask_stack_a', 'cask_stack_b'],
        note='Six casks on a stillage, heads out (-Z in glTF): three on two timbers, two in the hollows, one on top, each its own size, the middle one tapped with a jug under it, '
             'chalk marks on some heads. 2.6 wide, 1.8 tall. Its back to an inn wall, beside the door or under the gallery.')
    put('cask_stack_b', 'cask stack', 'innkeeper', TV + ['cellar'], ('wall_base', 'yard'), front=True, state='three', variant_of='cask_stack_a',
        note='Two casks and one on top, the left one tapped, a keg on its end beside them with a tankard on it.')
    M['cask_stack_b'].pop('states', None)
    for k, v in (('l', 'posts at its -X end, lanterns hung under the beams (they glow at dusk)'), ('mid_a', 'a thick vine'), ('mid_b', 'a thin vine, sky through it'),
                 ('r', 'posts at both ends: the run\'s last bay')):
        put(f'pergola_{k}', 'pergola', 'innkeeper', TV + ['garden'], ('yard', 'street'), state=k,
            note=f'A beer garden\'s pergola, one 2.5 slice along X, 2.2 deep: oak posts, beams along both sides at 2.45, rafters across, a grape vine over the top in clumps. '
                 f'Any length = pergola_l + n x pergola_mid_* + pergola_r; set tavern tables under it. This slice: {v}.',
            **slice_meta('mid' if k.startswith('mid') else k, 'pergola', 2.5, 2.5))
        M[f'pergola_{k}'].pop('states')
    M['pergola_l']['lights'] = [{'at': g(0.0, 0.0, 2.08), 'color': '#ffb060', 'intensity': 4, 'distance': 5}]
    put('flail_a', 'flail', 'farm', ['farm_yard', 'threshing_floor'], ('yard',), state='thrown down',
        note='Two flails (a long hand-staff and a thick swingle on a leather joint): one lying, one leant on a sheaf stood on end, and a wicker winnowing basket with grain in it. '
             'At the edge of ground_threshing_floor_a or in a barn\'s doorway. Long axis X.')
