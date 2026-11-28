"""Drawings for the lines family. Writes textures/lines/*.png.

  python3 families/lines/draw.py     (build.py runs it first)

Drawn texel by texel with shared/draw.py's helpers, 64 px per 2 x 2 units (32 texels per unit),
in one ramp's five steps (0 dark .. 4 light). Every leaf clump and block below is placed by hand.
"""
import os, sys, io, contextlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
with contextlib.redirect_stdout(io.StringIO()):
    from draw import Canvas, save, png
OUT = os.path.join(HERE, '..', '..', 'textures', 'lines')

def write(name, ramp, grid):
    w, h, rows = save(name, ramp, grid)
    png(os.path.join(OUT, name + '.png'), w, h, rows)

# ---------------------------------------------------------------- hedge leaves (grass)
# Clipped box hedge: the mass is the mid step; clumps of leaves sit on it as rounded blobs with a
# lit upper-left rim and a one-texel shadow under each. A few dark hollows where the hedge is
# thin, a few single light leaves. (cx, cy, r) on the 64 grid, wrapping; drawn in list order.
# Clumps on a staggered 8 x 8 lattice, each nudged by a hand-written offset so no row lines up;
# about one in four is a lighter sprig (step 3 body). Drawn top to bottom, so lower clumps overlap
# the shadow edge of the ones above, like leaves lying over each other.
HEDGE_NUDGE = [(0, 1), (2, -1), (-1, 0), (1, 2), (-2, 1), (0, -2), (2, 1), (-1, -1),
               (1, 0), (-2, -1), (0, 2), (2, 0), (-1, 2), (1, -2), (-2, 0), (0, 0)]
HEDGE_LIGHT = {(1, 0), (5, 1), (2, 2), (7, 3), (3, 4), (6, 5), (0, 6), (4, 7), (6, 2), (2, 6)}
HEDGE_HOLLOWS = [(30, 27), (31, 27), (9, 41), (51, 14), (52, 14), (44, 55)]
HEDGE_GLINTS = [(4, 2), (17, 5), (44, 6), (10, 16), (37, 15), (18, 32), (45, 32), (11, 44), (39, 43), (32, 57), (57, 46), (2, 56)]
def hedge(n=64):
    c = Canvas(n, 2)
    own = [[-1] * n for _ in range(n)]
    body = {}
    clumps = []
    for j in range(8):
        for i in range(8):
            dx, dy = HEDGE_NUDGE[(i * 3 + j * 5) % 16]
            clumps.append((i * 8 + (4 if j % 2 else 0) + dx, j * 8 + dy, 4.6 if (i + j) % 3 else 5.2, (i, j) in HEDGE_LIGHT))
    for idx, (cx, cy, r, light) in enumerate(clumps):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                ddx, ddy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / (r * 0.8)
                if ddx * ddx + ddy * ddy <= 1.0:
                    own[y % n][x % n] = idx; body[idx] = 3 if light else 2
    g = [[2] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            o = own[y][x]
            if o < 0: continue
            v = body[o]
            up = own[(y - 1) % n][x] != o; down = own[(y + 1) % n][x] != o
            # quiet audit (kit 1.4): the sprig clumps sit on the body step too, the lit rim only on part of a clump's
            # top, no single glints and hollows one step down (not two): 29% off the body step -> about 18%
            lt = v == 3; v = 2
            if down and (x + y) % 3: v = 1                  # broken shadow line under the clump
            elif up and lt and (x * 5 + y) % 3: v = 3    # lit rim on the sprigs only, a texel or two missing
            g[y][x] = v
    for x, y in HEDGE_HOLLOWS: g[y % n][x % n] = 1
    # one step lighter than the lawn it stands on, so a hedge never sinks into the grass at dusk;
    # the hollows keep their dark step
    return [[v if v == 0 else min(4, v + 1) for v in row] for row in g]

# ---------------------------------------------------------------- town wall blocks (stone)
# Dressed blocks in courses about 11 texels (0.33 u) tall, the plinth ashlar's course,, lengths varied by hand per course, joints
# one step dark, a lit top edge and a shadowed lower edge per block. A few blocks a step darker
# (weathered), one with a crack. Larger than the plinth ashlar, so the wall reads as masonry at scale.
TW_COURSES = [  # (y, height, [block left edges], [values]): six courses of about 0.33 u (the plinth
    # ashlar's course), blocks 19-45 texels (0.6-1.4 u), offset course to course; mostly one value
    (0, 11, [0, 27, 47], [2, 2, 3]),
    (11, 10, [12, 34, 56], [2, 2, 2]),
    (21, 11, [5, 30, 50], [2, 3, 2]),
    (32, 11, [18, 40, 60], [2, 2, 2]),
    (43, 10, [8, 28, 53], [3, 2, 2]),
    (53, 11, [2, 22, 44], [2, 2, 2]),
]
TW_CRACK = [(36, 24), (37, 25), (37, 26), (38, 27)]
def townwall(n=64):
    c = Canvas(n, 1)
    for y0, hh, xs, vals in TW_COURSES:
        for i, x0 in enumerate(xs):
            x1 = xs[i + 1] if i + 1 < len(xs) else xs[0] + n
            w, h = x1 - x0 - 1, hh - 1
            v = vals[i]
            c.rect(x0, y0, w, h, v)
            for k in range(w): c.set(x0 + k, y0, min(4, v + 1))          # lit top edge
            for k in range(1, w): c.set(x0 + k, y0 + h - 1, max(0, v - 1))   # shadowed lower edge
            c.set(x0, y0, 1); c.set(x0 + w - 1, y0 + h - 1, 0)              # cut corners
    for x, y in TW_CRACK: c.set(x, y, 1)
    return c.g

# ---------------------------------------------------------------- wall redesign: calm faces
# One value across the face; course lines every 0.66 u as broken one-texel dashes (so the face reads
# as built stone, not as a pattern); a few vertical joints, never aligned. Detail lives at the edges
# (quoins, slits, arches), so the face itself stays almost blank.
CALM_COURSES = [0, 21, 42]
CALM_JOINTS = [(9, 0), (37, 0), (23, 21), (55, 21), (4, 42), (41, 42)]
def calm(n=64, base=2):
    c = Canvas(n, base)
    for y in CALM_COURSES:
        for x in range(n):
            if (x * 7 + y) % 13 != 0: c.set(x, y, base - 1)
    for x, y0 in CALM_JOINTS:
        for y in range(y0 + 1, y0 + 21):
            c.set(x, y, base - 1)
    return c.g
def dress(n=64):
    # dressed stone (quoins, coping, string courses): a step lighter, joints every 0.5 u
    c = Canvas(n, 3)
    for y in range(0, n, 16):
        for x in range(n): c.set(x, y, 2)
    for y0 in range(0, n, 16):
        for x in ((y0 * 3) % 32, (y0 * 3) % 32 + 32):
            for y in range(y0, y0 + 16): c.set(x, y, 2)
    return c.g

# ---------------------------------------------------------------- dry-stone wall: rounded fieldstones (stone)
# Request drystone_wall_span_a. Granite fieldstones laid dry in rough courses: each stone a rounded
# lump (superellipse, power 2.4) on the body step, the gaps between them one step down (no mortar, so
# the gaps are the joints), a dark void (two down) only where three stones leave a hole, a shadowed lower
# edge on every stone and a lit upper rim on one in three. Courses 6-9 texels tall (0.19-0.28 u), stones
# 7-15 texels long, each course offset; sizes and nudges from a fixed hash so nothing lines up.
def _dh(a, b, c=0): return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 0xffff
def drystone(n=64, b=3):
    own = [[-1] * n for _ in range(n)]
    stones = []
    y = 0; row = 0
    heights = [8, 7, 9, 7, 8, 6, 9, 10]          # 64 texels in eight courses
    for hh in heights:
        x = (_dh(row, 1) % 11) - 5; i = 0
        while x < n - 3:
            w = 7 + _dh(row, i, 2) % 9
            if x + w > n - 3 + (x % 3): w = max(6, n - x - 1)   # the last stone closes the wrap
            cy = y + hh / 2 + ((_dh(row, i, 3) % 3) - 1) * 0.5
            stones.append((x + w / 2, cy, w / 2 + 0.6, hh / 2 + 0.7))
            x += w; i += 1
        y += hh; row += 1
    for idx, (cx, cy, rx, ry) in enumerate(stones):
        for yy in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for xx in range(int(cx - rx) - 1, int(cx + rx) + 2):
                dx, dy = abs(xx + 0.5 - cx) / rx, abs(yy + 0.5 - cy) / ry
                if dx ** 2.4 + dy ** 2.4 <= 1.0 and own[yy % n][xx % n] < 0: own[yy % n][xx % n] = idx
    g = [[b] * n for _ in range(n)]
    for yy in range(n):
        for xx in range(n):
            i = own[yy][xx]
            if i < 0:
                nb = sum(own[(yy + dy) % n][(xx + dx) % n] < 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                g[yy][xx] = b - 2 if nb >= 3 else b - 1          # a void where the gap opens, else the joint
            elif own[(yy + 1) % n][xx] != i: g[yy][xx] = b - 1   # the stone's shadowed lower edge
            elif own[(yy - 1) % n][xx] != i and i % 3 == 0 and own[yy][(xx - 2) % n] == i and own[yy][(xx + 2) % n] == i:
                g[yy][xx] = b + 1                                 # lit upper rim, one stone in three
    return g

# ---------------------------------------------------------------- wattle hurdle (wood)
# Request hurdle_span_a (sandbox-hamlet-edge). Hazel rods woven through upright sails: every rod row is
# 2 texels tall (0.0625, so it survives the squash), and the rods pass in front of and behind the sails
# by turns, in a checker of 8-texel cells (sails every 0.25 u). Where a rod goes behind a sail the sail
# shows as a dark texel pair; a rod in front is the body step with a two-texel lit crown where it bellies
# out. Every fourth rod lies in shadow under the one above, a near-continuous dark line every 8 texels,
# so the panel reads as horizontal bands at game scale. Kept to the quiet budget (the panel, both faces,
# is over 4 square units).
def wattle(n=64, b=2):
    g = [[b] * n for _ in range(n)]
    for row in range(n // 2):
        y = row * 2
        if row % 4 == 3:                                         # the course's lowest rod sits in shadow: the band line
            for x in range(n): g[y + 1][x] = b - 1 if (x * 5 + row) % 11 else b
            continue
        for x in range(n):
            front = (x // 8 + row) % 2 == 0
            if front:
                if x % 8 in (3, 4) and (x // 8 + row * 3) % 5: g[y][x] = b + 1     # lit crown, not on every rod
            elif x % 8 == 0: g[y][x] = g[y + 1][x] = b - 1        # the sail, where the rod goes behind it
    return g

if True:   # build.py imports this module to draw
    write('wattle', 'wood', wattle())
    write('drystone', 'stone', drystone())
    write('hedge_leaves', 'grass', hedge())
    write('townwall_blocks', 'stone', townwall())
    write('wall_calm', 'stone', calm())
    write('wall_calm_base', 'stone', calm(base=1))
    write('wall_dress', 'stone', dress())
