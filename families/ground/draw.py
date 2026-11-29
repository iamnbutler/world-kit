"""Drawings for the ground family. Writes textures/ground/*.png.

  python3 families/ground/draw.py     (build.py runs it first)

Ground tiles are 2.5 x 2.5, so these drawings are 80 x 80 texels: one drawing per tile at 32
texels per unit, seamless on every edge, so any tile meets any other. Variants _b and _c are the
base drawing with hand edits kept clear of the border, so their edges match _a's exactly.
Calm on purpose: bodies on the mid step, joints one step down, light used sparingly.
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
from draw import Canvas, save, png
OUT = os.path.join(HERE, '..', '..', 'textures', 'ground')
N = 80

def write(name, ramp, grid):
    w, h, rows = save(name, ramp, grid)
    png(os.path.join(OUT, name + '.png'), w, h, rows)

def courses(heights, widths, offsets, values):
    """Stones in courses: each course a height; its stones take widths from `widths`, starting
    at that course's offset into the list and at its x offset, the last stone stretched or cut so
    the course wraps exactly. Returns (canvas of body values, owner map)."""
    c = Canvas(N, 1); own = [[-1] * N for _ in range(N)]
    y0, sid = 0, 0
    for r, hh in enumerate(heights):
        k, x = offsets[r][0], offsets[r][1]
        start = x
        while x < start + N:
            w = widths[k % len(widths)]; k += 1
            if start + N - x < w + 3: w = start + N - x            # last stone closes the course
            v = values[(sid * 7 + r * 3) % len(values)]
            for yy in range(y0, y0 + hh):
                for xx in range(x, x + w):
                    c.set(xx, yy, v); own[yy % N][xx % N] = sid
            x += w; sid += 1
        y0 += hh
    return c, own

def shade(c, own, lit=True, rim=1):
    """Joints and light from the owner map: a texel whose left or lower neighbour belongs to
    another stone is joint (step 1); the top row of each stone is lit one step; its corners cut."""
    g = [[c.get(x, y) for x in range(N)] for y in range(N)]
    for y in range(N):
        for x in range(N):
            o = own[y][x]
            left = own[y][(x - 1) % N] != o; down = own[(y + 1) % N][x] != o
            up = own[(y - 1) % N][x] != o; right = own[y][(x + 1) % N] != o
            v = c.get(x, y)
            if left or down: g[y][x] = rim
            elif up and lit and not right: g[y][x] = min(3, v + 1)
            if (up or down) and (left or right): g[y][x] = rim          # all four corners cut: rounded stones
    return g

# ---------------------------------------------------------------- cobbles (stone)
# Setts in ragged courses: 9 rows of 8-9 texels, stones 10-14 wide (about 0.37 x 0.28 u), each
# course offset from the last so joints never line up. Every sett's lower edge drops or rises a
# texel against its neighbours', so the courses wander and don't read as brick lines.
# Calm by rule: bodies step 2 (over 75%), joints step 1 one texel wide (under 20%), a few whole
# setts at step 3 in small groups (under 10% of the setts), nothing else.
COB_ROWS = [9, 9, 9, 9, 8, 9, 9, 9, 9]
COB_W = [12, 11, 13, 10, 14, 12, 11, 13, 12, 10, 13, 11, 14, 12]
COB_OFF = [(0, 0), (3, 6), (7, 2), (1, 9), (10, 4), (5, 11), (12, 1), (8, 7), (2, 3)]   # (index into COB_W, x start)
COB_DROP = [0, 1, 0, -1, 1, 0, -1, 0, 1, -1, 0, 0, 1]    # each sett's lower edge, texels against its course line
COB_LIGHT = []   # quiet audit (kit 1.4): no lighter setts in _a, the tile most streets use. Fixed light setts repeat once per
                 # 2.5 tile and read as regular flecks down a street; _b and _c keep a small group each (variants vary them)
def cobble_layout():
    """Owner map (sett id per texel, wrapping) and the setts' (row, nth) by id."""
    N_ = N
    rows = []                                  # per row: list of (x0, w, sid)
    sid = 0; meta = {}
    for r in range(len(COB_ROWS)):
        k, x = COB_OFF[r]; start = x; row = []; n = 0
        while x < start + N_:
            w = COB_W[k % len(COB_W)]; k += 1
            if start + N_ - x < w + 8: w = start + N_ - x          # last sett closes the course
            row.append((x, w, sid)); meta[sid] = (r, n); sid += 1; n += 1; x += w
        rows.append(row)
    tops = [sum(COB_ROWS[:r]) for r in range(len(COB_ROWS))]
    def stone_at(r, x):
        for x0, w, s in rows[r]:
            if (x - x0) % N_ < w: return s
    def bottom(r, x):                          # the course line under row r at column x, wandering per sett
        s = stone_at(r, x)
        return tops[r] + COB_ROWS[r] + COB_DROP[s % len(COB_DROP)]
    own = [[-1] * N_ for _ in range(N_)]
    for x in range(N_):
        for r in range(len(COB_ROWS)):
            y0 = bottom(r - 1, x) - (N_ if r == 0 else 0)
            y1 = bottom(r, x)
            for y in range(y0, y1): own[y % N_][x] = stone_at(r, x)
    return own, meta

def cobble():
    own, meta = cobble_layout()
    inner = {o for row in own for o in row}
    inner = {o for o in inner if all(own[y][x] != o for y in range(N) for x in (0, N - 1)) and all(own[y][x] != o for y in (0, N - 1) for x in range(N))}
    light = {s for s, rn in meta.items() if rn in COB_LIGHT and s in inner}   # clear of the border, so b and c meet a cleanly
    g = [[2] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            o = own[y][x]
            right = own[y][(x + 1) % N] != o; down = own[(y + 1) % N][x] != o
            if right or down: g[y][x] = 1                          # the joint: one texel, right and below each sett
            elif o in light: g[y][x] = 3
    return g, own

def stones_in(own, x0, y0, x1, y1):
    """Owner ids of stones lying wholly inside a box (so edits never touch the tile border)."""
    inside = {}
    for y in range(N):
        for x in range(N):
            o = own[y][x]
            if o < 0: continue
            ok = x0 <= x < x1 and y0 <= y < y1
            inside[o] = inside.get(o, True) and ok
    return {o for o, ok in inside.items() if ok}

def recolour(g, own, ids, f):
    for y in range(N):
        for x in range(N):
            if own[y][x] in ids and g[y][x] >= 2: g[y][x] = f(g[y][x], x, y)
    return g

def cobble_b():
    """b: the same setts with one small group of two lighter ones (quiet audit, kit 1.4: was two groups), clear of the border."""
    g, own = cobble()
    _, meta = cobble_layout()
    g = [[2 if v == 3 else v for v in row] for row in g]
    ids = {s for s, rn in meta.items() if rn in ((3, 1), (3, 2))} & stones_in(own, 1, 1, N - 1, N - 1)
    return recolour(g, own, ids, lambda v, x, y: 3)

def cobble_c():
    """c: a repaired patch: a group of newer setts a step lighter, nothing else lighter."""
    g, own = cobble()
    g = [[2 if v == 3 else v for v in row] for row in g]
    new = sorted(stones_in(own, 38, 30, 72, 60))[:3]   # quiet audit (kit 1.4): three newer setts (was five)
    return recolour(g, own, set(new), lambda v, x, y: 3)

# ---------------------------------------------------------------- flagstones (stone)
# Big slabs in four courses (20, 16, 24, 20 texels), lengths 14-30, a couple of cracks.
FLAG_H = [20, 16, 24, 20]
FLAG_W = [22, 16, 28, 14, 26, 18, 30, 20]
FLAG_OFF = [(0, 0), (3, 9), (5, 4), (1, 15)]
FLAG_V = [2, 3, 2, 2, 3, 2, 2]
FLAG_CRACKS = [[(30, 6), (31, 7), (31, 8), (32, 9), (33, 9), (34, 10)], [(60, 44), (61, 45), (61, 46), (62, 47), (62, 48)],
               [(14, 63), (15, 64), (16, 64), (17, 65)]]
def flag():
    c, own = courses(FLAG_H, FLAG_W, FLAG_OFF, FLAG_V)
    g = shade(c, own)
    for cr in FLAG_CRACKS:
        for x, y in cr: g[y][x] = 1
    return g

# ---------------------------------------------------------------- packed earth path (dirt)
# Flat mid step; worn darker patches (soft blobs of step 1), pebbles (2-3 texels of step 3 with a
# step-1 shadow under), and a few hairline cracks. Placed by hand on the 80 grid.
PATH_WORN = [(14, 22, 9, 5), (52, 12, 7, 4), (38, 50, 11, 6), (68, 62, 8, 5), (8, 66, 6, 4)]
PATH_PEBBLES = [(6, 6, 2), (25, 9, 3), (44, 4, 2), (63, 8, 2), (73, 18, 3), (33, 24, 2), (58, 28, 2), (11, 37, 3),
                (27, 41, 2), (49, 36, 3), (70, 42, 2), (19, 55, 2), (60, 54, 3), (4, 50, 2), (36, 66, 2), (52, 72, 3), (75, 74, 2), (22, 75, 2)]
PATH_CRACKS = [[(30, 30), (31, 31), (32, 31), (33, 32)], [(64, 36), (65, 37), (65, 38)], [(12, 48), (13, 48), (14, 49)]]
def path(worn=PATH_WORN, pebbles=PATH_PEBBLES, extra=()):
    # a sparse 1-in-4 darker texel over the whole tile: the earth averages darker than the
    # cobbles' mid step, so a path no longer glows under the dusk light
    c = Canvas(N, 2)
    for y in range(N):
        for x in range(N):
            # quiet audit (kit 1.4): 1 in 8 (was 1 in 4), still darker on average than the cobbles' mid step
            if (x % 2 == 0) and ((y + x // 2) % 4 == 0): c.set(x, y, 1)
    for cx, cy, rx, ry in worn:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < 1 and (x + y) % 2 and (d < 0.45 or (x * 3 + y) % 4 == 1): c.set(x, y, 1)   # dithered: worn, not a hole
    for x, y, w in pebbles:
        for i in range(w): c.set(x + i, y, 3)
        if w == 3: c.set(x + 1, y - 1, 3)
        for i in range(w): c.set(x + i, y + 1, 1)
    for cr in PATH_CRACKS:
        for x, y in cr: c.set(x, y, 1)
    for x, y, v in extra: c.set(x, y, v)
    return c.g

def path_b():
    """b: a hollow worn by feet down the middle (a long soft band of step 1), fewer pebbles."""
    return path(worn=PATH_WORN + [(40, 20, 6, 12), (40, 46, 7, 14)], pebbles=PATH_PEBBLES[::2])

def path_c():
    """c: stonier: more pebbles and two half-buried stones."""
    extra = []
    for (x0, y0, w, h) in [(22, 28, 7, 5), (55, 60, 6, 4)]:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w): extra.append((x, y, 3 if y == y0 else 2))
        for x in range(x0, x0 + w): extra.append((x, y0 + h, 1))
    more = [(16, 14, 2), (46, 20, 3), (66, 24, 2), (30, 58, 2), (8, 28, 2), (72, 58, 2)]
    return path(pebbles=PATH_PEBBLES + more, extra=extra)

# ---------------------------------------------------------------- grass tufts (grass)
# Tufts lap over path edges: a step lighter than the lawn, with blades as 1-texel light strokes
# and a dark root here and there. A 64 px tile at the usual 2 u.
TUFT_BLADES = [(3, 4), (11, 9), (19, 2), (27, 12), (36, 5), (44, 10), (52, 3), (60, 8), (7, 20), (15, 26), (24, 18), (33, 24), (41, 19),
               (49, 27), (57, 21), (2, 36), (12, 41), (21, 34), (30, 40), (39, 35), (47, 42), (56, 37), (6, 52), (16, 57), (26, 50), (35, 56),
               (43, 51), (53, 58), (62, 50)]
def tuft(n=64):
    c = Canvas(n, 3)
    for x, y in TUFT_BLADES:
        c.set(x, y, 4); c.set(x, y + 1, 4); c.set(x + 1, y + 3, 2)
    return c.g

# ---------------------------------------------------------------- verge turf (grass)
# The verge has to pass for the lawn shader's grass beside it: mid step, short light blade
# strokes, the shader's pale dashes, a darker root line here and there. 64 px at 2 u.
VERGE_BLADES = [(4, 6), (13, 3), (22, 9), (31, 4), (40, 8), (49, 2), (58, 7), (8, 17), (18, 21), (27, 15), (36, 20), (45, 16), (54, 22),
                (63, 18), (2, 30), (11, 34), (21, 28), (30, 33), (39, 29), (48, 35), (57, 30), (6, 44), (16, 47), (25, 41), (34, 46),
                (43, 42), (52, 48), (61, 43), (9, 57), (19, 60), (29, 55), (38, 59), (47, 54), (56, 61)]
VERGE_DASH = [(15, 11), (44, 25), (5, 38), (33, 51), (58, 56), (24, 63)]
def verge(n=64):
    c = Canvas(n, 2)
    for x, y in VERGE_BLADES:
        c.set(x, y, 3); c.set(x, y + 1, 3); c.set(x + 1, y + 2, 1)
    for x, y in VERGE_DASH:
        c.set(x, y, 4); c.set(x + 1, y, 4)
    return c.g

# ---------------------------------------------------------------- tilled earth (dirt)
# Ploughed soil, a step darker than a path: base step 1 with clods (2 texels of step 2, a lit
# texel of step 3 on a few) and a scatter of small stones. 80 px = one 2.5 field tile, seamless.
TILL_CLODS = [(4, 3), (17, 6), (29, 2), (42, 7), (55, 4), (68, 8), (9, 15), (23, 18), (36, 13), (49, 17), (62, 14), (75, 19),
              (2, 27), (15, 30), (28, 25), (41, 29), (54, 26), (67, 31), (8, 39), (21, 42), (34, 37), (47, 41), (60, 38), (73, 43),
              (5, 51), (18, 54), (31, 49), (44, 53), (57, 50), (70, 55), (11, 63), (24, 66), (37, 61), (50, 65), (63, 62), (76, 67),
              (3, 75), (16, 78), (30, 73), (43, 77), (56, 74), (69, 79)]
def tilled():
    c = Canvas(N, 1)
    for i, (x, y) in enumerate(TILL_CLODS):
        c.set(x, y, 2); c.set(x + 1, y, 2); c.set(x, y + 1, 0)
        if i % 3 == 0: c.set(x + 1, y - 1, 3)
    return c.g

# ---------------------------------------------------------------- ripe wheat (gold)
# Stalks as vertical strokes of two steps, ears as short light dashes in the upper rows; a 64 px
# tile at 2 u, so on a 0.8-tall crop the ears band sits near the top.
def cobble_worn():
    """Setts worn smooth (the wheel tracks, ground_wear_smooth_a), quiet audit (kit 1.4). Was the cobbles a step lighter
    throughout (setts at 3, joints at 2): along a street the two tracks read as pale dashed lines, the loudest thing on
    the road. Now worn means polished, not paler: the same setts and joints as cobble_a (the decal lies exactly over
    them), and about one sett in sixteen a step lighter, so a track is a loose scatter of polished setts along the axis."""
    g, own = cobble()
    for y in range(N):
        for x in range(N):
            if g[y][x] == 2 and _hh(own[y][x], 11) % 16 == 0: g[y][x] = 3
    return g

def _hh(*a):
    h = 2166136261
    for v in a: h = ((h ^ (v & 0xffffffff)) * 16777619) & 0xffffffff
    return h

def wheat(n=64):
    """Standing wheat (quiet audit, kit 1.4): body step 2; short stalk shadows one step down and a few ears one step up,
    placed by hash, not by a repeating rule (the old drawing's diagonal and every-third-column ears at step 4 read as a
    screen of dots across a field). About 15% off the body, one step either way."""
    import random
    R = random.Random(64)
    c = Canvas(n, 2)
    for k in range(110):                                      # stalk shadows: 2-4 texel vertical dashes
        x, y, L = R.randrange(n), R.randrange(n), 2 + R.randrange(3)
        for t in range(L): c.set(x, y + t, 1)
    for k in range(60):                                       # ears: 2 texels across, 1-2 tall
        x, y = R.randrange(n), R.randrange(n)
        for dx in (0, 1):
            if c.get(x + dx, y) == 2: c.set(x + dx, y, 3)
        if R.randrange(2) and c.get(x, y + 1) == 2: c.set(x, y + 1, 3)
    return c.g

# ---------------------------------------------------------------- square paving (stone)
# Banded setts: small square setts (6 px, about 0.19 u) in rows, every fifth row a band of long
# dressed stones a step lighter. 80 px = one 2.5 tile, seamless. Bands run along X.
def square_setts():
    # groups of 40 px: four rows of 8 px setts (8 wide, alternate rows offset), then an 8 px band of
    # dressed stones 20 long; two groups to the 80 px tile, so it repeats exactly
    c = Canvas(N, 1)
    for gy in (0, 40):
        for row in range(4):
            y, off = gy + row * 8, 4 if row % 2 else 0
            for x0 in range(-off, N, 8):
                # quiet audit (kit 1.4): every sett on the body step; the lit corner texel per sett and the odd light sett
                # read as a dotted screen across a square, so they're gone
                for yy in range(y, y + 7):
                    for xx in range(x0 + 1, x0 + 8): c.set(xx, yy, 2)
        y, off = gy + 32, (gy // 40) * 10
        for x0 in range(-off, N, 20):
            # the band: long dressed stones on the body step, told by their shape (fewer joints) alone (was a whole row a
            # step lighter, a stripe every 1.25 units)
            for yy in range(y, y + 7):
                for xx in range(x0 + 1, x0 + 20): c.set(xx, yy, 2)
            pass   # no lit edge: a dashed light line across the square every 1.25 units
    return c.g

# Radial setts round a centre, for the square's centre pieces: rings 7 px deep, each ring cut into
# setts about 8 px long, alternate rings offset. Drawn round the image corner (0, 0) with wrap,
# because a piece's UVs put its origin at texture coordinate 0. n px for the piece's width.
import math as _m
def radial(n):
    c = Canvas(n, 1)
    for y in range(n):
        for x in range(n):
            dx = ((x + n // 2) % n) - n // 2 + 0.5; dy = ((y + n // 2) % n) - n // 2 + 0.5
            r = _m.hypot(dx, dy); ring = int(r // 7)
            segs = max(6, round(2 * _m.pi * (ring * 7 + 3.5) / 8))
            a = (_m.atan2(dy, dx) / (2 * _m.pi) + 0.5 + (0.5 / segs if ring % 2 else 0)) % 1.0
            seg = int(a * segs)
            fr = a * segs - seg; rr = r - ring * 7
            v = 2   # quiet audit (kit 1.4): no scattered light setts (1 in 19 read as flecks round the centre); rings by joints alone
            if rr < 1.0 or fr < 0.12: v = 1                  # joints
            c.set(x, y, v)
    return c.g

# ---------------------------------------------------------------- quiet square paving (stone, roof)
# For the body of a big square (request ground_square_paving_a): 500+ tiles side by side, so
# nothing may line up from tile to tile. Two adjacent steps only: bodies on one, joints one below.
# Flags in random bond: rectangles packed on a 4 px grid round the wrapping 80 px tile, 3-6 cells
# a side, so no joint runs straight for more than a slab or two. A seeded LCG keeps it fixed.
def _lcg(seed):
    s = [seed]
    def r(n):
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return (s[0] >> 8) % n
    return r

FLAG_COURSES = [3, 2, 3, 2, 3, 2, 3, 2]       # cells of 4 px: courses 8-12 px, summing to the 80 px tile
def _pack(seed, m, lo=2, hi=6):
    """Random-bond packing on an m x m wrapping cell grid. Uneven courses; every course line is
    crossed every few cells by a slab two courses tall, so no horizontal joint runs on; the rest of
    each course is cut into slabs lo..hi cells long at random. None if a gap came out 1 cell thin."""
    r = _lcg(seed); C = FLAG_COURSES; n = len(C); tops = [sum(C[:k]) for k in range(n)]
    own = [[-1] * m for _ in range(n)]          # slab id per (course, x)
    sid = 0
    for k in range(n):                          # doubles across the line under course k
        k2 = (k + 1) % n
        def gap_ok(row, x, d):                  # the free run beside a new slab: none, or lo cells or more
            g = 0
            while g < lo and row[(x + d * g) % m] < 0: g += 1
            return g == 0 or g >= lo
        for _ in range(16):
            x, w = r(m), 3 + r(3)
            if all(own[c][(x + i) % m] < 0 for c in (k, k2) for i in range(w)) and \
               all(gap_ok(own[c], x - 1, -1) and gap_ok(own[c], x + w, 1) for c in (k, k2)):
                for i in range(w): own[k][(x + i) % m] = sid; own[k2][(x + i) % m] = sid
                sid += 1
    for k in range(n):                          # singles in what's left of each course
        row = own[k]
        if all(v < 0 for v in row): return None
        start = next(i for i in range(m) if row[i] >= 0)
        i = start + 1
        while i < start + m:
            if row[i % m] >= 0: i += 1; continue
            g = 0
            while row[(i + g) % m] < 0: g += 1
            if g < lo: return None
            while g:
                ws = [w for w in range(lo, min(hi, g) + 1) if g - w == 0 or g - w >= lo]
                w = ws[r(len(ws))]
                for j in range(w): row[(i + j) % m] = sid
                sid += 1; i += w; g -= w
    occ = [[-1] * m for _ in range(m)]
    for k in range(n):
        for y in range(tops[k], tops[k] + C[k]):
            occ[y] = list(own[k])
    return occ

def _longest_joint(occ):
    """The longest straight joint, in cells, along any grid line (wrapping)."""
    m = len(occ); best = 0
    for vert in (0, 1):
        for k in range(m):
            cut = [occ[i][k] != occ[i][(k + 1) % m] if vert else occ[k][i] != occ[(k + 1) % m][i] for i in range(m)]
            if all(cut): return m
            run = 0
            for c in cut + cut:
                run = run + 1 if c else 0; best = max(best, run)
    return best

def random_bond(cell=4):
    """Owner map of slabs (8-24 px, 0.25-0.75 u) in random bond, wrapping on the N px tile: of the
    seeds that pack, the one whose longest straight joint is shortest, so no line crosses a tile."""
    m = N // cell; best = None
    for seed in range(1, 3000):
        occ = _pack(seed, m)
        if occ is None: continue
        k = _longest_joint(occ)
        if best is None or k < best[0]: best = (k, seed, occ)
    occ = best[2]
    return [[occ[(y // cell)][(x // cell)] for x in range(N)] for y in range(N)]

def square_flags():
    own = random_bond()
    g = [[2] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            o = own[y][x]
            if own[y][(x + 1) % N] != o or own[(y + 1) % N][x] != o: g[y][x] = 1   # joint: right and below each slab
    return g

# Herringbone brick (roof ramp, like Siena's Campo): bricks 10 x 5 px (0.31 x 0.16 u), a horizontal and
# a vertical brick per step of the staircase (a, a); staircases repeat by (2a, -2a). Both lattice
# vectors divide 80, so the tile wraps exactly. A brick in twelve a step lighter, scattered.
def herringbone(a=5):
    g = [[2] * N for _ in range(N)]; own = [[None] * N for _ in range(N)]
    for n in range(-2 * N // a, 2 * N // a):
        for q in range(-2 * N // a, 2 * N // a):
            ox, oy = n * a + q * 2 * a, n * a - q * 2 * a
            for k, (x0, y0, w, h) in enumerate(((ox, oy, 2 * a, a), (ox, oy + a, a, 2 * a))):
                if x0 >= N or y0 >= N or x0 + w <= 0 or y0 + h <= 0: continue
                for yy in range(y0, y0 + h):
                    for xx in range(x0, x0 + w):
                        if 0 <= xx < N and 0 <= yy < N:
                            assert own[yy][xx] is None, 'herringbone overlap'
                            own[yy][xx] = ((n % (N // a)) * 2 + k, q % (N // (2 * a)))
    assert all(o is not None for row in own for o in row), 'herringbone gap'
    for y in range(N):
        for x in range(N):
            o = own[y][x]
            if own[y][(x + 1) % N] != o or own[(y + 1) % N][x] != o: g[y][x] = 1
    return g

# Dressed stone for the strips that cut a square into sections: one step above the paving, plain
# but for a sparse speckle a step down (tooling), so a line of it reads as pale stone, not ticks.
def square_strip():
    c = Canvas(N, 3)
    for i in range(0, N * N, 37):
        x, y = (i * 7) % N, (i * 13 // N) % N
        c.set(x, y, 2)
    return c.g

# ---------------------------------------------------------------- sea sand (dirt), request edge_shore_a
# Dry sand: the dirt ramp's light end (body 3), a sparse scatter of lit grains and shell bits (4)
# and a few darker grains (2). Wet sand: body 2 dithered with 1, ripple marks as short lit dashes in
# step 3 running along X (parallel to the waterline). Foam: bone's top step. Shallows: steel, a step
# over the renderer's sea. 80 px per 2.5, seamless.
def sand_dry():
    c = Canvas(N, 3)
    for i in range(0, N * N, 29):
        x, y = (i * 11) % N, (i * 17 // N) % N
        c.set(x, y, 4)
    for i in range(0, N * N, 53):
        x, y = (i * 7 + 3) % N, (i * 23 // N + 5) % N
        c.set(x, y, 2)
    for x, y in ((9, 14), (47, 30), (70, 61), (24, 68), (58, 8)):   # shell bits: a lit pair over a dark texel
        c.set(x, y, 4); c.set(x + 1, y, 4); c.set(x + 1, y + 1, 2)
    return c.g

def sand_wet():
    c = Canvas(N, 2)
    for y in range(N):
        for x in range(N):
            if (x + 2 * y) % 7 == 0: c.set(x, y, 1)
    for k in range(5):   # ripple marks: short lit dashes along X, a few rows, not strata
        y0 = k * 16 + 5
        for x in range(N):
            if (x + k * 13) % 11 < 5: c.set(x, y0 + (1 if (x // 11 + k) % 2 else 0), 3)
    return c.g

def foam():
    """Surf: the bone ramp's top step, a texel of step 3 here and there so it isn't a flat white bar."""
    c = Canvas(N, 4)
    for i in range(0, N * N, 13):
        c.set((i * 7) % N, (i * 11 // N) % N, 3)
    return c.g

def falls():
    """Falling water (the shallows ramp, 64 px = 2 units, seamless): a light body (3) with runs of the top step a
    texel wide down it and a few darker threads (2). Kept within the quiet budget (it covers a sheet's face): the
    pour streaks that move over it carry the rest of the brightness."""
    n = 64; c = Canvas(n, 3)
    for x in range(0, n, 3):
        y0 = (x * 37 + (x * x) % 17) % n; L = 5 + (x * 7) % 9
        for y in range(y0, y0 + L): c.set(x, y % n, 4)
    for x in range(1, n, 5):
        y0 = (x * 13) % n
        for y in range(y0, y0 + 10 + x % 11): c.set(x, y % n, 2)
    return c.g

def shallows():
    """Shallow water over sand (steel, a step over the renderer's sea): body 2 with lit glints of 3 in short runs along X."""
    c = Canvas(N, 2)
    for i in range(0, N * N, 23):
        x, y = (i * 5) % N, (i * 9 // N) % N
        c.set(x, y, 3); c.set(x + 1, y, 3)
    return c.g

# ---------------------------------------------------------------- wet rock (stone), request tide_pool_a
# Sea rock below the tide line: the stone ramp's dark end. Body step 1, a sparse dither of 0 in
# short vertical runs (water draining down the joints), and a few step-2 glints where the wet
# catches the light. 64 px per 2.0 units, seamless (no feature crosses the border unbroken).
def rock_wet(n=64):
    c = Canvas(n, 1)
    for i in range(0, n * n, 37):
        x, y = (i * 13) % n, (i * 19 // n) % n
        c.set(x, y, 0); c.set(x, y + 1, 0)
    for i in range(0, n * n, 97):
        x, y = (i * 5 + 7) % n, (i * 29 // n + 3) % n
        c.set(x, y, 2)
    return c.g

# ---------------------------------------------------------------- jointed granite (stone), request cliff_sea_h24_a
# A sea cliff's face: granite split into tall blocks by vertical joints (a dark texel with a shadow
# texel beside it, wandering a texel now and then), each block crossed by one or two short sheeting
# joints. Bodies on the mid step, a few blocks a step paler, a lit texel on the joint's far side
# only here and there. A sparse grain of dark and pale specks. 80 px = 2.5 u, seamless.
GRAN_W = [9, 13, 11, 15, 10, 12, 10]                 # block widths, summing to 80
def granite():
    """Quiet budget (kit 1.4, main): was 44% off the body step with 24% lighter (two whole pale blocks per tile, pale specks)
    and 9% two steps down (every joint a texel of step 0). Now every block on the body step, joints one step down with the
    deep crack (step 0) on a third of each, a lit lip only here and there, and dark specks only: about 18% off-step."""
    c = Canvas(N, 2)
    x0s = [sum(GRAN_W[:i]) for i in range(len(GRAN_W))]
    for k, x0 in enumerate(x0s):
        for y in range(N):
            dx = 1 if ((y + 7 * k) // 11) % 3 == 1 else 0      # the joint wanders a texel
            c.set(x0 + dx, y, 0 if ((y + 13 * k) // 9) % 3 == 0 else 1)
            if (y + 5 * k) % 29 < 3: c.set(x0 + dx + 1, y, 3)   # lit lip, sparingly
    for k, (x0, w) in enumerate(zip(x0s, GRAN_W)):     # sheeting joints: short, across one block
        for j in range(1 + k % 2):
            y = (13 + 29 * k + 37 * j) % N
            for x in range(x0 + 2, x0 + w - 1 - (k + j) % 3): c.set(x, y, 1)
    for i in range(0, N * N, 37):
        x, y = (i * 13) % N, (i * 19 // N) % N
        if c.get(x, y) == 2: c.set(x, y, 1)
    return c.g

# ---------------------------------------------------------------- dressed granite blocks (stone), request edge_quay_h18_a
# The tall quay's squared blocks: the joints are the model's (each block is its own prism with chamfered
# arrises), so the drawing is only the stone: the rubble's light body step (3), a sparse grain of dark specks
# (2) in short clusters and a pale crystal (4) here and there. 80 px = 2.5 u, seamless. wet: the same a step
# darker, for the courses at the waterline.
def granite_block():
    c = Canvas(N, 3)
    for i in range(0, N * N, 23):
        x, y = (i * 17 + (i // 91)) % N, (i * 7 // N + (i % 5)) % N
        c.set(x, y, 2)
        if i % 3 == 0: c.set((x + 1) % N, y, 2)
    for i in range(0, N * N, 149):
        x, y = (i * 11 + 5) % N, (i * 31 // N + 2) % N
        c.set(x, y, 4)
    return c.g

# ---------------------------------------------------------------- sea pinks (red), request cliff_sea_h24_a
# Thrift cushions' heads: the red ramp's light end (body 3), a pale floret every few texels (4) and
# a dark gap or stem (1). 32 px = 1 u.
def thrift(n=32):
    c = Canvas(n, 3)
    for i in range(0, n * n, 5):
        x, y = (i * 7) % n, (i * 13 // n) % n
        c.set(x, y, 4)
    for i in range(0, n * n, 23):
        x, y = (i * 11 + 2) % n, (i * 3 // n + 1) % n
        c.set(x, y, 1)
    return c.g

# ---------------------------------------------------------------- dead barnacles (bone), request wrack_line_a
# The Stilling's mark: a crust of dead, bleached barnacles. Bone's mid step for the crust, each
# barnacle a lit texel over a dark one (its open crown), packed in clusters with bare patches a step
# down between them, so the band reads as a rough crust and not paint. No step 4. 80 px = 2.5 u.
# Kelp wrack (dirt): dark olive-brown blades, body step 1, a lighter midrib now and then, dark folds.
def barnacles():
    c = Canvas(N, 2)
    h = lambda a, b: ((a * 73856093) ^ (b * 19349663)) & 0xffff
    for i in range(0, N * N, 3):                          # the crust: a barnacle wherever the hash says, denser in clusters
        x, y = (i * 17 + (i // N) * 5) % N, (i * 29 // N) % N
        dense = ((x // 9 + y // 7) % 3) != 1
        if h(x, y) % 100 < (55 if dense else 15):
            c.set(x, y, 3); c.set(x + 1, y + 1, 1)
    for k in range(16):                                   # bare patches: weathered rock showing through
        cx, cy = (k * 37 + 11) % N, (k * 23 + 5 + k // 5) % N
        for dy in range(-2, 3):
            for dx in range(-3 + abs(dy), 4 - abs(dy)):
                if h(cx + dx, cy + dy) % 4: c.set(cx + dx, cy + dy, 1)
    return c.g

def kelp(n=32):
    c = Canvas(n, 1)
    for i in range(0, n * n, 7):
        x, y = (i * 11) % n, (i * 5 // n) % n
        c.set(x, y, 2); c.set(x, y + 1, 2)
    for i in range(0, n * n, 19):
        x, y = (i * 13 + 3) % n, (i * 7 // n + 2) % n
        c.set(x, y, 0)
    return c.g

def kelp_bed(n=32):
    """Kelp lying on the sea bed (tide_weed_bed_a): the wrack's brown, quiet enough for a big patch.
    Blades a step darker in short diagonal strokes; a very few lit tips, never two together."""
    c = Canvas(n, 1)
    for i in range(0, n * n, 9):
        x, y = (i * 11) % n, (i * 5 // n) % n
        c.set(x, y, 0); c.set(x + 1, y + 1, 0)
    for i in range(0, n * n, 37):
        x, y = (i * 13 + 3) % n, (i * 7 // n + 2) % n
        c.set(x, y, 2)
    return c.g

if True:   # build.py runs this file to draw
    write('cobble_a', 'stone', cobble()[0])
    write('cobble_b', 'stone', cobble_b())
    write('cobble_c', 'stone', cobble_c())
    write('flag_a', 'stone', flag())
    write('path_a', 'dirt', path())
    write('path_b', 'dirt', path_b())
    write('path_c', 'dirt', path_c())
    write('tuft_grass', 'grass', tuft())
    write('verge_grass', 'grass', verge())
    write('tilled', 'dirt', tilled())
    write('wheat', 'gold', wheat())
    write('square_setts', 'stone', square_setts())
    # setts worn smooth: flatter than the street, not brighter in contrast: setts a step up (3), joints a step up (2)
    write('cobble_worn', 'stone', cobble_worn())
    write('square_flags', 'stone', square_flags())
    write('square_herringbone', 'dirt', herringbone())   # weathered brick: a square is the biggest flat area in a town, so its brick sits back
    write('square_strip', 'stone', square_strip())
    write('square_radial_5', 'stone', radial(160))
    write('square_radial_10', 'stone', radial(320))
    write('sand_dry', 'dirt', sand_dry())
    write('sand_wet', 'dirt', sand_wet())
    write('foam', 'bone', foam())
    write('shallows', 'steel', shallows())
    write('falls', 'shallows', falls())

    write('rock_wet', 'stone', rock_wet())
    write('granite', 'stone', granite())
    write('granite_wet', 'stone', [[max(0, v - 1) for v in row] for row in granite()])   # the wet foot: a step darker
    write('granite_block', 'stone', granite_block())
    write('granite_block_wet', 'stone', [[max(0, v - 1) for v in row] for row in granite_block()])   # the waterline courses: a step darker
    write('thrift', 'red', thrift())
    write('barnacles', 'bone', barnacles())
    write('kelp', 'dirt', kelp())
    write('kelp_bed', 'dirt', kelp_bed())
