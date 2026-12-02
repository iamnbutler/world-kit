"""Pixel textures for world-kit, drawn as data.

Every stone, grain line, crack and glint below is placed by hand (coordinates chosen
by eye, not random); the only rules applied are the shading conventions a pixel artist
uses for each mark: a stone gets a lit top/left edge, a dark bottom edge and cut
corners; joints are the darkest step. Output is one PNG per material per density set,
in the material's palette ramp colours (step 0 dark .. 4 light), so Blender previews
the real look and the renderer quantises back onto the same steps.

  python3 tools/draw_textures.py   ->  textures/<set>/<name>.png
"""
import os, struct, zlib

RAMPS = {
    'wood':  ['#2a1a20', '#4c2c28', '#764632', '#a46c40', '#cc9a5c'],
    'stone': ['#28242e', '#46404c', '#6a646c', '#958d8a', '#c4baac'],
    'bone':  ['#463e4a', '#7a7074', '#b0a69c', '#d8cebc', '#f2ecdc'],
    'ink':   ['#120e18', '#1e1828', '#2c2438', '#3c3248', '#4e4458'],
}
OUT = os.path.join(os.path.dirname(__file__), '..', 'textures')

def png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d): c = struct.pack('>I', len(d)) + t + d; return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

def save(name, ramp, grid):
    h, w = len(grid), len(grid[0])
    cols = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in RAMPS[ramp]]
    rows = [[v for s in row for v in cols[s]] for row in grid]
    return w, h, rows

class Canvas:
    def __init__(s, n, base): s.n = n; s.g = [[base] * n for _ in range(n)]
    def set(s, x, y, v): s.g[y % s.n][x % s.n] = v
    def get(s, x, y): return s.g[y % s.n][x % s.n]
    def rect(s, x, y, w, h, v):
        for j in range(h):
            for i in range(w): s.set(x + i, y + j, v)

# ---------------------------------------------------------------- stone (rubble)
# Courses for a 2x2-unit tile: (y, height, [stone left edges...], [stone values]).
# Rubble: uneven course heights, uneven stone lengths, a few darker stones.
STONE_COURSES = [
    (0, 15, [0, 17, 30, 51], [2, 2, 1, 2]),
    (15, 17, [8, 22, 41, 54], [2, 1, 2, 2]),
    (32, 14, [3, 15, 36, 47], [1, 2, 2, 1]),
    (46, 18, [10, 27, 40, 58], [2, 2, 1, 2]),
]
def stone(n, joint):
    k = n / 64
    c = Canvas(n, 0)
    for y0, hh, xs, vals in STONE_COURSES:
        y0, hh = round(y0 * k), round(hh * k)
        xs = [round(x * k) for x in xs]
        for i, x0 in enumerate(xs):
            x1 = xs[i + 1] if i + 1 < len(xs) else xs[0] + n
            w, h = x1 - x0 - joint, hh - joint
            v = vals[i]
            c.rect(x0, y0, w, h, v)
            # lit top edge and left edge, dark bottom edge (light from top-left, as the sun)
            for i2 in range(1, w - 1): c.set(x0 + i2, y0, min(4, v + 1))
            for j2 in range(1, h - 1): c.set(x0, y0 + j2, min(4, v + 1))
            for i2 in range(1, w): c.set(x0 + i2, y0 + h - 1, max(0, v - 1))
            # rounded corners: cut into the joint
            for (cx, cy) in [(x0, y0), (x0 + w - 1, y0), (x0, y0 + h - 1), (x0 + w - 1, y0 + h - 1)]: c.set(cx, cy, 0)
    return c.g
# Rubble v2: rounded, irregular stones placed by hand as (cx, cy, rx, ry, value) on the
# 64 grid (wraps). Joints are step 1 (dark, not black); each stone gets a 1 px shadow
# under its lower edge and a lit rim along its upper-left edge.
RUBBLE = [
    (7, 6, 7, 5, 3), (21, 5, 6, 4, 2), (35, 7, 8, 6, 3), (50, 5, 6, 5, 3), (61, 8, 4, 5, 2),
    (4, 20, 6, 6, 2), (17, 18, 6, 5, 3), (30, 20, 6, 6, 3), (44, 18, 7, 5, 2), (57, 21, 6, 6, 3),
    (10, 33, 8, 6, 3), (25, 32, 6, 5, 2), (39, 34, 7, 6, 3), (53, 32, 6, 5, 3),
    (3, 46, 5, 6, 3), (16, 46, 7, 6, 2), (31, 47, 7, 6, 3), (46, 46, 7, 6, 3), (60, 47, 4, 5, 2),
    (8, 59, 7, 5, 2), (23, 59, 7, 5, 3), (38, 60, 7, 5, 2), (52, 59, 6, 5, 3),
]
def rubble(n):
    """Rubble to CRITIQUE.md §5: stones at steps 2 and 3 only (mostly 3), joints at step 1 under 20% (stones
    drawn 30% fuller so the joints are thin), each stone's lower edge one step below the stone (not joint-dark),
    and step 4 only as the lit top edge of one stone in three."""
    k = n / 64 * 1.3
    c = Canvas(n, 1)
    own = [[-1] * n for _ in range(n)]
    for idx, (cx, cy, rx, ry, v) in enumerate(RUBBLE):
        cx, cy, rx, ry = cx * n / 64, cy * n / 64, rx * k, ry * k
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if dx ** 4 + dy ** 4 <= 1.0 and own[y % n][x % n] < 0:
                    c.set(x, y, 2 if idx % 4 == 0 else 3); own[y % n][x % n] = idx
    g = [row[:] for row in c.g]
    for y in range(n):
        for x in range(n):
            i = own[y][x]
            if i < 0: continue
            up = own[(y - 1) % n][x] != i; down = own[(y + 1) % n][x] != i
            v = c.g[y][x]
            if down: g[y][x] = max(1, v - 1)
            elif up and i % 3 == 0 and v == 3: g[y][x] = 4
    return g

def rubble_quiet(n, b=3, dark=(), K=1.3):
    """Quiet rubble (kit 1.3, after roof_quiet): the same hand-placed stones, all on the body step b. The gaps
    between stones are two steps down (b-2: the joint, 2-3 texels, which the pixel pass keeps), each stone's
    lower and right edge one step down (b-1, so neighbours don't run together into bands), and a lit upper
    rim (b+1) on one stone in four. No darker stones: the old drawing put one every fourth, which lined up
    into diagonal bands. 20% off-step (38% before), mean step 2.77 (2.59)."""
    k = n / 64 * K   # the stones' size: at the old 1.3 the gaps between them are real (2-3 texels), which the pixel pass keeps
    own = [[-1] * n for _ in range(n)]
    for idx, (cx, cy, rx, ry, v) in enumerate(RUBBLE):
        cx, cy, rx, ry = cx * n / 64, cy * n / 64, rx * k, ry * k
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if dx ** 4 + dy ** 4 <= 1.0 and own[y % n][x % n] < 0: own[y % n][x % n] = idx
    g = [[b] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            i = own[y][x]
            if i < 0: g[y][x] = b - 2                                                    # the joint: two steps down, so it survives shade
            elif own[(y + 1) % n][x] != i: g[y][x] = b - 1                               # the stone's lower edge
            elif own[y][(x + 1) % n] not in (i, -1): g[y][x] = b - 1                    # its right edge where it meets another stone, so stones don't run together into bands
            elif i in dark: g[y][x] = b - 1
            elif own[(y - 1) % n][x] != i and i % 4 == 1 and own[y][(x - 2) % n] == i and own[y][(x + 2) % n] == i: g[y][x] = min(4, b + 1)
    return g

def ashlar_quiet(n, b=1):
    """Quiet ashlar (kit 1.3): dressed blocks on one step b, 1-texel joints one step down (b-1), a lit top
    edge (b+1) on every other block. Body step 1, so dressed stone keeps the dark value it had (mean 0.90;
    the old drawing's 1.28 came from blocks at steps 1 and 2 with dark and lit edges, 57% off-step; 14% now)."""
    k = n / 64
    g = [[b - 1] * n for _ in range(n)]
    q = 0
    for y0, hh, xs, vals in STONE_COURSES:
        y0, hh = round(y0 * k), round(hh * k)
        xs = [round(x * k) for x in xs]
        for i, x0 in enumerate(xs):
            x1 = xs[i + 1] if i + 1 < len(xs) else xs[0] + n
            for yy in range(y0, y0 + hh - 1):
                for xx in range(x0, x1 - 1): g[yy % n][xx % n] = b
            if q % 2 == 0:
                for xx in range(x0 + 2, x1 - 3): g[y0 % n][xx % n] = min(4, b + 1)
            q += 1
    return g

# hand marks at 32/u: a chip and a crack on two stones (coordinates in the 64 grid)
STONE_MARKS = [((24, 6), 1), ((25, 7), 1), ((26, 7), 1), ((44, 37), 1), ((45, 38), 1), ((45, 39), 1), ((46, 40), 1),
               ((5, 52), 3), ((6, 52), 3), ((33, 21), 3)]

# ---------------------------------------------------------------- wood (timber)
# Vertical grain (UVs of horizontal beams are turned 90° in Blender). Lines are broken,
# never continuous, so a 6-texel-wide post shows one or two dashes, not stripes.
WOOD_GRAIN = [  # (x, y_start, length)
    (2, 0, 22), (2, 30, 26), (8, 10, 30), (8, 46, 12), (13, 0, 14), (13, 22, 34),
    (19, 4, 24), (19, 38, 22), (25, 14, 40), (31, 0, 18), (31, 28, 20), (36, 8, 34), (36, 50, 14),
    (42, 0, 30), (42, 40, 18), (48, 18, 36), (53, 2, 22), (53, 32, 26), (59, 10, 20), (59, 40, 20)]
WOOD_LIGHT = [(5, 6, 5), (16, 30, 4), (28, 4, 6), (39, 44, 5), (45, 20, 4), (56, 52, 6), (62, 26, 4)]
WOOD_KNOTS = [(23, 42), (50, 8)]
def wood(n):
    k = n / 64
    c = Canvas(n, 2)                      # palette pass 0.3: timber one step darker
    for x, y, l in WOOD_GRAIN:
        for j in range(round(l * k)): c.set(round(x * k), round(y * k) + j, 1)
    for x, y, l in WOOD_LIGHT:
        for j in range(max(1, round(l * k))): c.set(round(x * k), round(y * k) + j, 3)
    for x, y in WOOD_KNOTS:
        x, y = round(x * k), round(y * k)
        if n >= 64:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]: c.set(x + dx, y + dy, 1)
        c.set(x, y, 0)
    return c.g

# ---------------------------------------------------------------- plaster (bone)
# Calm: one flat value, a few hairline cracks and two spots where plaster has fallen
# and the darker render shows. Ground-floor grime is done by the rubble below, not here.
PLASTER_CRACKS = [[(10, 12), (11, 13), (12, 13), (13, 14), (13, 15), (14, 16)],
                  [(40, 30), (41, 31), (41, 32), (42, 33), (43, 33)],
                  [(54, 50), (55, 51), (55, 52), (56, 53)]]
PLASTER_SPOTS = [(22, 44, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2)]),
                 (48, 8, [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1)])]
def plaster(n):
    k = n / 64
    c = Canvas(n, 2)                      # palette pass 0.3: plaster one step down
    for cr in PLASTER_CRACKS:
        for x, y in cr: c.set(round(x * k), round(y * k), 1)
    for x0, y0, pts in PLASTER_SPOTS:
        for dx, dy in pts:
            c.set(round(x0 * k) + dx, round(y0 * k) + dy, 1)
        c.set(round(x0 * k), round(y0 * k) - 1, 3)  # lit lip above the hole in the plaster
    return c.g

# ---------------------------------------------------------------- glass (ink)
def glass_blue(n):
    """Window glass by day (CRITIQUE.md §5): blue at step 1, its lower part a step darker (the room behind), no
    speckle; the glint is geometry (two texels of steel step 3 in window_grid_a)."""
    c = Canvas(n, 1)
    for y in range(n):
        for x in range(n):
            if (y % (n // 2)) > (n // 2) * 0.62 + ((x * 7 + y * 3) % 5 - 2) * 0.4: c.set(x, y, 0)
    return c.g
def fill(n, v):
    c = Canvas(n, v); return c.g
def glass(n):
    c = Canvas(n, 1)
    k = n / 64
    # one diagonal glint per pane-sized area, top left
    for x0, y0, L in [(4, 30, 22), (36, 62, 22)]:      # two diagonal reflection bands per tile
        for i in range(round(L * k)):
            c.set(round(x0 * k) + i, round(y0 * k) - i, 2); c.set(round(x0 * k) + i + 1, round(y0 * k) - i, 3)
            c.set(round(x0 * k) + i + 2, round(y0 * k) - i, 2)
    for x, y in [(10, 8), (11, 8), (10, 9), (44, 40), (45, 40), (44, 41)]: c.set(round(x * k), round(y * k), 4)
    return c.g

# ---------------------------------------------------------------- painted planks (shutters)
# Vertical boards 8 texels (0.25 u) wide: a dark gap at the board's left, a lit stripe beside
# it, paint worn back to a darker step in a few hand-placed spots near edges and the foot.
PLANK_WEAR = [(5, 60, 1), (6, 61, 1), (13, 3, 1), (22, 58, 1), (23, 59, 1), (30, 30, 1), (45, 62, 1), (46, 62, 1), (53, 12, 1), (60, 44, 1)]
def planks(n):
    k = n / 64
    c = Canvas(n, 2)
    for x in range(0, n, max(1, round(8 * k))):
        for y in range(n): c.set(x, y, 0)
        if n >= 64:
            for y in range(n): c.set(x + 1, y, 3)
    for x, y, v in PLANK_WEAR: c.set(round(x * k), round(y * k), v)
    return c.g
def boards_quiet(n=64):
    """Boarded walls (lean-tos, barns, sheds; the `boards` style drawing), quiet audit (kit 1.4). planks() is for doors and
    shutters, which should lead: a joint two steps down and a lit stripe beside it on every board, so a boarded wall read as
    regular vertical stripes (25% off-step, 12% two steps away, luma sd 22-27). Here: boards 8 texels wide on the body step,
    joints one step down, a lit edge on one board in three and only along part of it, and a few worn spots."""
    k = n / 64; c = Canvas(n, 2); w = max(1, round(8 * k))
    for i, x in enumerate(range(0, n, w)):
        for y in range(n): c.set(x, y, 1)
        if n >= 64 and _h(i, 3, 41) % 3 == 0:
            y0 = _h(i, 5, 41) % n; L = n // 3 + _h(i, 7, 41) % (n // 3)
            for y in range(y0, y0 + L): c.set(x + 1, y, 3)
    for x, y, v in PLANK_WEAR: c.set(round(x * k), round(y * k), v)
    return c.g

# ---------------------------------------------------------------- roof tiles
# Courses 8 texels (0.25 u) tall, read top (ridge) to bottom (eave) in the image. In each
# course: a shadow row cast by the course above, the tile body, and a lit lower edge (the
# light rim the reference puts on every roof edge, repeated per course). Tiles 8 texels wide,
# joints offset half a tile on alternate courses. A few tiles are weathered a step darker or
# chipped, placed by hand.
TILE_DARK = [(2, 5), (6, 1)]                             # (course, tile) one step darker, sparingly
TILE_CHIP = []                                          # none: at this scale chips read as noise
def tiles(n):
    k = n / 64
    c = Canvas(n, 3)
    ch = max(2, round(8 * k)); tw = max(2, round(8 * k))
    for course in range(n // ch):
        y0 = course * ch; off = (tw // 2) if course % 2 else 0
        for t in range(n // tw):
            x0 = t * tw + off
            body = 3 if (course, t) in TILE_DARK else 4   # roof tops are the lightest building faces
            for y in range(y0, y0 + ch):
                for x in range(x0, x0 + tw): c.set(x, y, body)
            for x in range(x0, x0 + tw): c.set(x, y0, 2)              # shadow under the course above
            for x in range(x0, x0 + tw): c.set(x, y0 + 1, 2 if body == 4 else 1)  # shadow, 2 rows: survives the squash
            for x in range(x0, x0 + tw): c.set(x, y0 + ch - 1, 4)     # lit lower edge
            for y in range(y0 + 1, y0 + ch - 1): c.set(x0, y, body - 1)  # joint
            if (course, t) in TILE_CHIP:
                c.set(x0 + tw - 1, y0 + ch - 1, 2); c.set(x0 + tw - 2, y0 + ch - 1, 3)
    return c.g
# Patches over the 32 x 32-tile sheet (tile units: course, tile). Each is a few overlapping
# circles: a weathered area one step darker, a very old area two steps darker at its heart,
# a re-roofed strip of slightly lighter-edged tiles. Odd tiles: single dark or slipped tiles,
# placed by eye, never on a grid.
ROOF_PATCHES = [  # (course, tile, radius, darken)
    (5, 6, 2.6, 1), (6, 8, 1.8, 1), (6, 7, 0.9, 2),
    (19, 22, 3.0, 1), (20, 25, 2.0, 1), (21, 23, 1.0, 2),
    (26, 4, 2.2, 1), (12, 27, 1.6, 1), (29, 15, 1.4, 1),
]
ROOF_ODD = [(2, 17), (3, 29), (9, 2), (10, 19), (14, 11), (15, 30), (17, 6), (23, 13), (24, 31), (27, 21), (30, 9), (31, 26), (8, 13)]
ROOF_SLIP = [(11, 23), (22, 3), (28, 18)]        # tile slipped down 2 rows: a dark gap above it
# Wear placed along the courses, by hand: runs of darker tiles (course, first tile, length),
# patched areas of newer tiles (a block of courses x tiles, one step lighter), slipped tiles.
ROOF_RUNS = [(3, 4, 6), (4, 21, 4), (9, 12, 7), (13, 2, 3), (16, 24, 5), (18, 8, 4), (22, 15, 8), (25, 27, 4), (28, 3, 6), (30, 18, 3)]
ROOF_NEW = [(6, 9, 3, 5), (20, 20, 4, 4)]        # (course, tile, courses, tiles): re-roofed patch
ROOF_SLIP2 = [(11, 23), (22, 3), (28, 18), (7, 30)]
ROOF_DARK1 = [(2, 17), (10, 19), (14, 11), (17, 6), (24, 31), (27, 21), (31, 26)]
def tiles_v2(n=256, body0=3):
    """Tile courses with wear that follows them. body0: the tile body step (3 = calmer)."""
    c = Canvas(n, body0); ch, tw = 8, 8
    rows, cols = n // ch, n // tw
    for course in range(rows):
        y0 = course * ch; off = (tw // 2) if course % 2 else 0
        for t in range(cols):
            x0 = t * tw + off
            body = body0
            if any(course == rc and rt <= t < rt + rl for rc, rt, rl in ROOF_RUNS): body = body0 - 1
            if (course, t) in ROOF_DARK1: body = body0 - 1
            if any(nc <= course < nc + nr and nt <= t < nt + ntl for nc, nt, nr, ntl in ROOF_NEW): body = min(4, body0 + 1)
            slip = 2 if (course, t) in ROOF_SLIP2 else 0
            for y in range(y0, y0 + ch):
                for x in range(x0, x0 + tw): c.set(x, y, body)
            for x in range(x0, x0 + tw):
                c.set(x, y0, max(0, body - 2)); c.set(x, y0 + 1, max(0, body - 2))
                for sy in range(slip): c.set(x, y0 + 2 + sy, 0)
                c.set(x, y0 + ch - 1, 4)                                  # light rim on every course
            for y in range(y0 + 2, y0 + ch - 1): c.set(x0, y, max(0, body - 1))
    return c.g

def tiles_v3(n=256, body0=3, ch=8):
    """Tiles with no unbroken course line (reviewer, 0.8): each tile's lower edge is drawn on its
    own, stepped up or down a texel against its neighbours; the course shadow is one ramp step and
    the vertical joints carry the same weight, so after the pixel filter the roof reads as tiles,
    not as stripes that line up from house to house. ch: course height (8 or 10 per style)."""
    c = Canvas(n, body0); tw = 8
    rows, cols = n // ch + 1, n // tw + 1
    h = lambda a, b: ((a * 73856093) ^ (b * 19349663)) & 0xffff
    for course in range(rows):
        y0 = course * ch; off = (tw // 2) if course % 2 else 0
        for t in range(-1, cols):
            x0 = t * tw + off
            body = body0
            if any(course % (256 // 8) == rc and rt <= t < rt + rl for rc, rt, rl in ROOF_RUNS): body = body0 - 1
            if (course % (256 // 8), t) in ROOF_DARK1: body = body0 - 1
            if any(nc <= course % (256 // 8) < nc + nr and nt <= t < nt + ntl for nc, nt, nr, ntl in ROOF_NEW): body = min(4, body0 + 1)
            dy = (h(course, (t + course * 3) // 4) % 3) - 1   # -1, 0 or +1, shared by runs of 4 tiles: the line drifts, never jitters
            for y in range(y0, y0 + ch + 1):
                for x in range(x0, x0 + tw):
                    if 0 <= x < n and 0 <= y < n: c.set(x, y, body)
            for x in range(x0 + 1, x0 + tw):                 # shadow under the course above: one step, its own height
                yy = y0 + 1 + dy
                if 0 <= x < n and 0 <= yy < n: c.set(x, yy, max(0, body - 1))
            for y in range(y0 + 1 + dy, y0 + ch):            # the joint, same weight as the shadow
                if 0 <= x0 < n and 0 <= y < n: c.set(x0, y, max(0, body - 1))
    return c.g

# ---- Chunky roofs (user, 0.10): big elements read one by one at the game camera; value broken into
# soft low-frequency patches; never a thin line running the length of a course. All periods divide
# 256, so the drawings tile without seams.
import math as _m
def _patch(x, y, seed=0, scale=1):
    """-1, 0 or +1 in broad soft areas (tens of texels across), wrap-safe on 256; scale 2 halves them."""
    t = 2 * _m.pi * scale / 256
    v = _m.sin(t * (2 * x) + seed) + _m.cos(t * (3 * y) + seed * 1.7) + 0.8 * _m.sin(t * (x + 2 * y) + seed * 0.6)
    return -1 if v < -1.3 else (1 if v > 1.4 else 0)
def _h(a, b, c=0): return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 0xffff

def tiles_chunky(n=256, body0=3, tw=16, ch=16, seed=0):
    """Clay tiles 0.5 x 0.5: each tile its own value (most at the body, some a step either way,
    plus the soft patches), a rounded highlight down its left third, a lit lip on part of its lower
    edge, and a 1-texel shade at its right joint. No course line: tiles read by value against their
    neighbours."""
    c = Canvas(n, body0)
    for course in range(n // ch):
        y0 = course * ch; off = (tw // 2) if course % 2 else 0
        for t in range(n // tw + 1):
            x0 = t * tw + off; hh = _h(course, t, seed) % 20
            b = body0 + (-1 if hh < 2 else (1 if hh > 17 else 0)) + _patch(x0 + tw // 2, y0 + ch // 2, seed)
            b = max(1, min(4, b))
            for y in range(y0, y0 + ch):
                for x in range(x0, x0 + tw): c.set(x, y, b)
            for y in range(y0 + 3, y0 + ch - 3):                       # rounded highlight
                for x in range(x0 + 3, x0 + 6): c.set(x, y, min(4, b + 1))
            for y in range(y0 + 2, y0 + ch - 1): c.set(x0 + tw - 1, y, max(0, b - 1))   # joint shade
            if _h(t, course, seed + 5) % 4:                                # lit lip on most tiles, not all
                for x in range(x0 + 2, x0 + tw - 3): c.set(x, y0 + ch - 1, min(4, b + 1))
    return c.g

def slate_chunky(n=256, seed=0):
    """Large irregular slate plates: courses of 16, plates 18-32 wide, each its own value, a rough
    lighter lower edge along most of its width, a dark 1-texel joint on its left."""
    c = Canvas(n, 2)
    for course in range(n // 16):
        y0 = course * 16; x = (course * 11) % 24 - 24; k = course * 5
        while x < n + 32:
            w = 18 + _h(course, k, seed) % 15; k += 1
            hh = _h(k, course, seed + 3) % 20
            # half-strength patches: a dark patch darkens about half its plates a step, a light one only
            # makes the odd lighter plate more likely; most plates stay on 2, the odd one 1 or 3
            p = _patch(x + w // 2, y0 + 8, seed + 2)
            b = 1 if hh < 1 or (p < 0 and hh % 2) else (3 if hh > 18 or (p > 0 and hh > 16) else 2)
            for y in range(y0, y0 + 16):
                for xx in range(x, x + w): c.set(xx, y, b)
            for xx in range(x + 2, x + w - 2):
                if _h(xx, course, seed) % 3 == 0: c.set(xx, y0 + 15, min(4, b + 1))   # rough lit edge, broken
            for y in range(y0 + 2, y0 + 15): c.set(x, y, max(0, b - 1))          # joint
            x += w
    return c.g

def shingle_chunky(n=256, seed=0):
    """Wood shingles 0.3-0.5 wide in courses of 16 (0.5): each its own value, a lit butt on part of
    its lower edge, a dark joint, now and then a split down the middle."""
    c = Canvas(n, 2)
    for course in range(n // 16):
        y0 = course * 16; x = (course * 7) % 12 - 12; k = course * 3
        while x < n + 16:
            w = 10 + _h(course, k, seed) % 7; k += 1
            hh = _h(k, course, seed + 9) % 20
            # weathering only darkens, in half-size patches and only about half the shingles in one,
            # so the shingles read rather than blocks
            b = 1 if hh < 2 or (_patch(x + w // 2, y0 + 8, seed + 4, 2) < 0 and hh % 2) else 2
            for y in range(y0, y0 + 16):
                for xx in range(x, x + w): c.set(xx, y, b)
            for xx in range(x + 1, x + w - 1): c.set(xx, y0 + 15, min(4, b + 1))
            for y in range(y0 + 1, y0 + 15): c.set(x, y, max(0, b - 1))
            if _h(course, k, seed + 1) % 9 == 0:
                for y in range(y0 + 5, y0 + 15): c.set(x + w // 2, y, max(0, b - 1))
            x += w
    return c.g

def roof_units(n=256, b=3, widths=(16, 16), uh=16, seed=0, joint=8, shadow=8, singles=6, clusters=(3, 5), csize=(3, 8)):
    """Roof units (tiles, shingles, slate plates) to CRITIQUE.md's value budget: body step b for >= 75%;
    b+1 only as a lit lower lip and a few single units (<= 10%); b-1 as 3-5 clusters of 3-8 touching units
    plus short joints (<= 12%); b-2 only as the short shadow line under each lip (< 5%). No course lines,
    no isolated dark units. widths: unit width range; uh: course height; courses stagger by half a unit."""
    c = Canvas(n, b)
    courses = n // uh
    units = []                     # (course, x0, w)
    for k in range(courses):
        x = -((k * 7 + seed * 3) % widths[1]) if widths[0] != widths[1] else -(k % 2) * (widths[0] // 2)
        i = 0
        while x < n:
            w = widths[0] + (_h(k, i, seed) % (widths[1] - widths[0] + 1)) if widths[1] > widths[0] else widths[0]
            if x + w > n: w = n - x                 # the last unit of a course closes on the wrap
            units.append((k, x, w)); x += w; i += 1
    # clusters of darker units: grow from a seed unit through touching units (same course or the next)
    idx = {u: j for j, u in enumerate(units)}
    def touching(u):
        k, x0, w = u
        return [v for v in units if (v[0] == k and (v[1] + v[2] == x0 or x0 + w == v[1])) or (abs(v[0] - k) == 1 and v[1] < x0 + w and v[1] + v[2] > x0)]
    # clusters grow as weathering does, not as stamps: each step adds a touching unit chosen at random from
    # the whole cluster's edge, a step along the course as likely as a step to the next, and that step
    # drifts to one side (it takes the neighbour overlapping the unit's left or right end, not the middle),
    # so clusters stretch along the courses and lean diagonally instead of forming boxes and crosses
    dark, part = set(), {}
    nclu = clusters[0] + _h(seed, 99, 1) % (clusters[1] - clusters[0] + 1)
    for q in range(nclu):
        start = units[_h(q, seed, 7) % len(units)]
        grp, want, step = [start], csize[0] + _h(q, seed, 9) % (csize[1] - csize[0] + 1), 0
        while len(grp) < want and step < 60:
            step += 1
            u = grp[_h(q, step, seed + 31) % len(grp)]
            nb = [v for v in touching(u) if v not in grp and v not in dark]
            if not nb: continue
            same = [v for v in nb if v[0] == u[0]]
            side = (_h(q, step, seed + 37) % 2)
            other = sorted([v for v in nb if v[0] != u[0]], key=lambda v: v[1] if side else -v[1])
            if sum(1 for g in grp if g[0] == u[0]) >= 2: same = []        # at most two units of a cluster in one course: no dominoes
            pool = same + other[:1] * 2                      # as likely to climb a course as to run along it; a climb takes the neighbour at one end (diagonal drift)
            if pool: grp.append(pool[_h(q, step, seed + 41) % len(pool)])
        dark |= set(grp)
        # ragged outline: a cluster's end units (one dark neighbour or none) are darkened only in part,
        # from a random side, so the edge doesn't follow the tile grid
        # (only on clusters of 4 or more, and the dark part always on the side that touches the cluster, so
        # nothing breaks off as an isolated dark square)
        for v in grp if len(grp) >= 4 else []:
            nbs = [o for o in touching(v) if o in grp]
            if len(nbs) == 1 and _h(v[0], v[1], seed + 43) % 3:
                o = nbs[0]; fromleft = (o[1] + o[2] / 2) < (v[1] + v[2] / 2)
                part[v] = (0.45 + (_h(v[1], v[0], seed + 47) % 35) / 100, fromleft)
    light = set(units[_h(q, seed, 13) % len(units)] for q in range(singles)) - dark
    for (k, x0, w) in units:
        u = (k, x0, w); body = b - 1 if u in dark else (b + 1 if u in light else b)
        y0 = k * uh
        c.rect(x0, y0, w, uh, b if u in part else body)
        if u in part:                                                                  # only part of an end unit weathers
            f, fromleft = part[u]; pw = max(3, int(w * f))
            c.rect(x0 if fromleft else x0 + w - pw, y0 + (_h(x0, k, seed + 59) % 3), pw, uh - (_h(k, x0, seed + 61) % 4), body)
        # the lit lower lip covers about half the unit, at its own offset, so neighbouring lips never join into
        # a course line; the shadow under the lip above is one short dash away from it
        lip = min(4, b + 1) if u not in dark else b
        ll = max(3, (w * (45 + _h(k, x0, seed + 21) % 25)) // 100); lo = 1 + _h(x0, k, seed + 22) % max(1, w - ll - 1)
        for xx in range(x0 + lo, x0 + lo + ll): c.set(xx, y0 + uh - 1, lip)
        jl = min(joint, uh - 4)                                                        # a short joint on the right edge
        for yy in range(y0 + 2, y0 + 2 + jl): c.set(x0 + w - 1, yy, max(0, body - 1))
        so = 2 + _h(k, x0, seed + 23) % max(1, w - 8)
        for xx in range(x0 + so, x0 + so + min(4, shadow, w - 4)): c.set(xx, y0, max(0, b - 2))
    return c.g

def roof_quiet(n=256, b=3, widths=(14, 18), uh=16, seed=0, budget=0.075, weather=(2, 3)):
    """Quiet roof units (kit 1.3, visibility.md rule 6: tiles, slate, shingle): the body step b on >= 92%
    of texels; marks only one step either side (b-1 joints, shadows and a few weathered units, b+1 lit
    lips), together at most `budget` of the drawing. Unit widths and course offsets are irregular, so
    nothing repeats at the 2.5 strip period (80 texels) and no joint stacks on the one a course below.
    Marks are placed in priority order (joints, lips, weathering, shadows) until the budget is spent."""
    N = n * n; c = Canvas(n, b); left = int(N * budget)
    units = []; prev_joints = set()
    for k in range(n // uh):
        off = _h(k, seed, 71) % widths[1]; x = -off; i = 0; joints = set()
        while x < n - off:
            w = widths[0] + _h(k, i, seed) % (widths[1] - widths[0] + 1)
            for d in (0, 2, -2, 3, -3):                      # move a joint off the one in the course below
                if widths[0] - 3 <= w + d and not any(abs(((x + w + d - 1) % n) - j) <= 2 for j in prev_joints): w += d; break
            if x + w > n - off - widths[0] + 2: w = n - off - x   # the last unit closes on the wrap
            units.append((k, x, w)); joints.add((x + w - 1) % n); x += w; i += 1
        prev_joints = joints
    marks = []                                               # (priority, list of (x, y, value))
    for (k, x0, w) in units:
        y0 = k * uh
        jl = uh // 2 - 1 + _h(k, x0, seed + 3) % 3; jy = y0 + 2 + _h(x0, k, seed + 4) % 3
        marks.append((0, [(x0 + w - 1, y, b - 1) for y in range(jy, jy + jl)]))                # a short joint
        if _h(k, x0, seed + 5) % 10 < 7:                                                     # a lit lip on most units
            ll = max(3, (w * (35 + _h(k, x0, seed + 6) % 25)) // 100); lo = 1 + _h(x0, k, seed + 7) % max(1, w - ll - 1)
            marks.append((1, [(x, y0 + uh - 1, b + 1) for x in range(x0 + lo, x0 + lo + ll)]))
        if _h(k, x0, seed + 8) % 2:                                                          # a short shadow under the lip above
            so = 2 + _h(x0, k, seed + 9) % max(1, w - 6)
            marks.append((3, [(x, y0, b - 1) for x in range(x0 + so, x0 + so + 3)]))
    # weathering: a couple of small runs of whole units a step darker, each two or three units along a
    # course and up one, never more (the dark blotches of the 1.2 drawings were the loudest marks on a roof)
    for q in range(weather[0] + _h(seed, 5, 1) % (weather[1] - weather[0] + 1)):
        u = units[_h(q, seed, 11) % len(units)]; run = [u]
        nxt = [v for v in units if v[0] == u[0] and v[1] == u[1] + u[2]]
        if nxt: run.append(nxt[0])
        up = [v for v in units if v[0] == u[0] + 1 and v[1] <= u[1] + u[2] and v[1] + v[2] > u[1] + u[2]]
        if up and q % 2: run.append(up[0])
        marks.append((2, [(x, y, b - 1) for (k, x0, w) in run for x in range(x0, x0 + w - 1) for y in range(k * uh + 1, k * uh + uh - 1)]))
    done = set()
    for pri, pts in sorted(marks, key=lambda m: m[0]):
        new_ = [(x % n, y % n, v) for (x, y, v) in pts if (x % n, y % n) not in done]
        if len(new_) > left: continue
        for (x, y, v) in new_: c.set(x, y, v); done.add((x, y))
        left -= len(new_)
    return c.g

def thatch_budget(n=256, b=2, seed=0):
    """Thatch near one value: body b; 3-5 soft darker patches (b-1, <= 12%); short lighter straw strands
    (b+1, <= 10%); nothing two steps away."""
    c = Canvas(n, b)
    for q in range(4):
        cx, cy, rx, ry = _h(q, 1, seed) % n, _h(q, 2, seed) % n, 18 + _h(q, 3, seed) % 14, 10 + _h(q, 4, seed) % 8
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1 and _h(cx + dx, cy + dy, seed) % 7: c.set(cx + dx, cy + dy, b - 1)
    for k in range(260):
        x, y, L = _h(k, 5, seed) % n, _h(k, 6, seed) % n, 3 + _h(k, 7, seed) % 4
        for t in range(L):
            if c.get(x, y + t) == b: c.set(x, y + t, b + 1)
    return c.g

def thatch_combed(n=256, b=2, seed=0):
    """Thatch near one value, combed: body b; short streaks a step darker running down the slope (the drawing's V
    runs up it), one texel wide, some with a shorter second strand beside them, scattered at random so no shape repeats
    or can be counted (thatch_budget's big soft patches read as the same stamp on every roof); short lighter straw
    strands (b+1). About 4% dark and 2% light, inside the roof budget (<= 8% off the body, one step either way).
    Seeded random, not _h(): _h's x and y from one index always fall on one diagonal."""
    import random
    r = random.Random(4101 + seed)
    c = Canvas(n, b)
    for k in range(250):
        x, y, L = r.randrange(n), r.randrange(n), 5 + r.randrange(9)
        for t in range(L): c.set(x, y + t, b - 1)
        if r.randrange(3) == 0:
            for t in range(L // 2): c.set(x + 1, y + 1 + t, b - 1)
    for k in range(260):
        x, y, L = r.randrange(n), r.randrange(n), 3 + r.randrange(4)
        for t in range(L):
            if c.get(x, y + t) == b: c.set(x, y + t, b + 1)
    return c.g

def thatch_chunky(n=256, seed=0):
    """Thatch as a smooth mass with a few clumps: broad soft patches a step either way, a scatter of
    clumps (rounded blobs a step lighter with a darker underside), and sparse straw strands."""
    c = Canvas(n, 2)
    for y in range(n):
        for x in range(n): c.set(x, y, 2 + _patch(x, y, seed + 7))
    for k in range(26):
        cx, cy, r = _h(k, 1, seed) % n, _h(k, 2, seed) % n, 5 + _h(k, 3, seed) % 5
        for dy in range(-r, r + 1):
            for dx in range(-r - 2, r + 3):
                if (dx / (r + 2)) ** 2 + (dy / r) ** 2 <= 1:
                    v = c.get(cx + dx, cy + dy)
                    c.set(cx + dx, cy + dy, max(0, min(4, v + (1 if dy < r * 0.4 else -1))))
    for k in range(n * n // 60):
        x, y, L = _h(k, 7, seed) % n, _h(k, 8, seed) % n, 2 + _h(k, 9, seed) % 3
        for i in range(L): c.set(x, y + i, min(4, c.get(x, y + i) + 1))
    return c.g

# Slate: thin courses (6 texels), narrow slates of hand-varied widths, dark joints, a pale
# lower edge; a few slates a step lighter. Cool, quiet.
SLATE_W = [5, 7, 6, 5, 8, 6, 7, 5, 6, 6, 7, 5]   # widths repeat across a course, offset per course
def slate(n=256):
    c = Canvas(n, 2); ch = 6
    for course in range(n // ch + 1):
        y0 = course * ch; x = (course * 3) % 7
        k = course
        while x < n + 8:
            w = SLATE_W[k % len(SLATE_W)]; k += 1
            body = 3 if (course * 7 + k) % 11 == 0 else 2
            for y in range(y0, min(n, y0 + ch)):
                for xx in range(x, x + w): c.set(xx, y, body)
            for xx in range(x, x + w): c.set(xx, y0, 0); c.set(xx, min(n - 1, y0 + ch - 1), 3)
            for y in range(y0 + 1, min(n, y0 + ch - 1)): c.set(x, y, 1)
            x += w
    return c.g

# Wood shingle: short courses of narrow shingles, weathered unevenly: a few runs a step
# darker, an occasional split (one dark texel line down a shingle).
def shingle(n=256):
    """Coarse enough to hold on a slope at 34 px per unit: 8-texel courses of 6-8-texel
    shingles, weathering in runs along a course (never single flickering shingles), a 2-row
    shadow under each course and a lit lower edge, and an occasional split."""
    c = Canvas(n, 2); ch = 8; widths = [7, 8, 6, 8, 7, 6, 8]
    runs = {3: (2, 9), 7: (14, 20), 12: (5, 10), 17: (22, 29), 22: (1, 6), 27: (11, 18), 30: (24, 30)}   # course: (first, last shingle) weathered
    for course in range(n // ch):
        y0 = course * ch; x = (course * 5) % 8; k = course * 3; idx = 0
        while x < n + 8:
            w = widths[k % len(widths)]; k += 1
            lo, hi = runs.get(course, (-1, -2))
            body = 1 if lo <= idx <= hi else 2
            for y in range(y0, y0 + ch):
                for xx in range(x, x + w): c.set(xx, y, body)
            for xx in range(x, x + w):
                c.set(xx, y0, 0); c.set(xx, y0 + 1, max(0, body - 1)); c.set(xx, y0 + ch - 1, 3)
            for y in range(y0 + 2, y0 + ch - 1): c.set(x, y, 0)
            if (k * 7 + course) % 13 == 0: [c.set(x + w // 2, y, 0) for y in range(y0 + 3, y0 + ch - 1)]
            x += w; idx += 1
    return c.g

# Thatch: layers (courses 16 texels, about 0.5 u) of straw combed down the slope: short
# vertical strands of three values, the layer's lower edge lit, a dark band under it.
def thatch(n=256):
    """Thatch as one smooth mass (reviewer, 0.8): no courses. Straw runs down the slope (texture
    V), so the marks are short vertical strands, sparse and low-contrast, with broad patches a step
    darker where the straw is older and a step lighter where it was patched. Nothing lines up
    across the roof, so the pixel filter keeps a soft surface instead of corrugated stripes."""
    c = Canvas(n, 2)
    h = lambda a, b: ((a * 2654435761) ^ (b * 40503)) & 0xffffffff
    # broad weathering patches, 24-48 texels across
    patches = []   # no stains: broad dark patches read as blotches at game scale
    for y in range(n):
        for x in range(n):
            v = 2
            for px, py, r, pv in patches:
                dx = min(abs(x - px), n - abs(x - px)); dy = min(abs(y - py), n - abs(y - py))
                if dx * dx + (dy * 0.6) ** 2 < r * r: v = pv; break
            c.set(x, y, v)
    # strands: short vertical runs, one texel wide, 3-6 long, a step off the ground value
    for k in range(n * n // 40):
        x = h(k, 7) % n; y = h(k, 8) % n; L = 2 + h(k, 9) % 3
        d = 1
        for i in range(L):
            yy = (y + i) % n; base = c.g[yy][x] if hasattr(c, 'g') else 2
            c.set(x, yy, max(0, min(4, base + d)))
    return c.g

# Brick infill: stretcher bond, courses 4 texels (0.125 u), bricks 8 long, lime mortar a
# light step; a few bricks darker (overfired). Between timbers it reads as warm texture.
BRICK_DARK = [(1, 3), (4, 6), (6, 1), (9, 4), (11, 7), (13, 2), (15, 5)]
def brick(n=64):
    """Brick to CRITIQUE.md §5: body at step 2 (~70%), a few single bricks at step 3, no step 4, mortar at step 1
    one texel wide. Courses of 5 texels (one of 4 so they sum to the tile) in half-bond; bricks 13 or 12 wide
    (five to a course, summing to the tile), so the drawing tiles without a seam."""
    c = Canvas(n, 1)
    k = n / 64
    heights = [round(5 * k)] * 12 + [n - 12 * round(5 * k)]
    widths = [round(13 * k)] * 4 + [n - 4 * round(13 * k)]
    y0 = 0
    for course, hh in enumerate(heights):
        x0 = (course % 2) * round(6 * k)
        for b, w in enumerate(widths):
            body = 3 if _h(course, b, 17) % 9 == 0 else 2
            for y in range(y0, y0 + hh - 1):
                for x in range(x0, x0 + w - 1): c.set(x, y, body)
            x0 += w
        y0 += hh
    return c.g

def plaster_at(n, base):
    """The plaster drawing at another base step (tints use different ramps and steps)."""
    g = plaster(n); d = base - 2
    return [[max(0, min(4, v + d)) for v in row] for row in g]

def tiles_big(n=256):
    c = Canvas(n, 4); ch, tw = 8, 8
    rows, cols = n // ch, n // tw
    def dark(course, t):
        d = 0
        for pc, pt, r, dd in ROOF_PATCHES:
            dt = min(abs(t - pt), cols - abs(t - pt)); dc = min(abs(course - pc), rows - abs(course - pc))
            if dc * dc + dt * dt <= r * r: d = max(d, dd)
        if (course, t) in ROOF_ODD: d = max(d, 1)
        return d
    for course in range(rows):
        y0 = course * ch; off = (tw // 2) if course % 2 else 0
        for t in range(cols):
            x0 = t * tw + off
            body = 4 - dark(course, t)
            slip = 2 if (course, t) in ROOF_SLIP else 0
            for y in range(y0, y0 + ch):
                for x in range(x0, x0 + tw): c.set(x, y, body)
            for x in range(x0, x0 + tw):
                c.set(x, y0, max(0, body - 2)); c.set(x, y0 + 1, max(0, body - 2))   # shadow under the course above
                for sy in range(slip): c.set(x, y0 + 2 + sy, 1)                       # slipped: gap above the tile
                c.set(x, y0 + ch - 1, min(4, body + 1) if body < 4 else 4)            # lit lower edge
            for y in range(y0 + 2, y0 + ch - 1): c.set(x0, y, body - 1)               # joint
    return c.g
RAMPS.update({  # the renderer's full palette (viewer/src/palette.ts)
    'skin': ['#5a2f34', '#8e4c44', '#c47a5a', '#e8a77c', '#f8d4ac'], 'cloth': ['#16262a', '#1e463a', '#2c6a44', '#52984c', '#94c860'],
    'purple': ['#24163c', '#3e2a64', '#5e428e', '#8664b2', '#b698d6'], 'steel': ['#1e2030', '#383e52', '#5e6678', '#929aa8', '#cdd2d8'],
    'dirt': ['#36262a', '#5a4034', '#806048', '#a8865c', '#d0b482'], 'grass': ['#1a2c26', '#284630', '#3e6436', '#62843e', '#98aa52'],
    'pine': ['#122226', '#1a3a32', '#245438', '#3a7440', '#6a9a4c'], 'gold': ['#3c2818', '#78501c', '#b48626', '#e2bc42', '#fae68a'],
    'autumn': ['#3c1c1c', '#7a3220', '#b85a24', '#e08a34', '#f6c25a']})
RAMPS['roof'] = ['#381a22', '#682a28', '#984232', '#c26846', '#e09868']
RAMPS['blue'] = ['#181a3c', '#24366a', '#34589a', '#4c86c2', '#8abee0']
RAMPS['red'] = ['#3a1428', '#6c1e30', '#a6303a', '#d6584a', '#f08e6a']
# quiet roof ramps (rig/src/palette.ts): roof and red at the same lightness and hue, chroma <= 0.06
RAMPS['clay'] = ['#311f23', '#553835', '#7b564e', '#a27a6b', '#c5a38e']
RAMPS['terra'] = ['#301d26', '#543438', '#7e5453', '#a77972', '#caa192']
# quiet plaster ramps (rig/src/palette.ts, kit 1.4): gold, blue, cloth and red at the same lightness and hue, chroma <= 0.065
RAMPS['ochre'] = ['#3c2818', '#6f5433', '#a38b61', '#cfbf90', '#f0e6b9']
RAMPS['woad'] = ['#1a1c33', '#2c3959', '#465a7f', '#6585a8', '#93bdd9']
RAMPS['sage'] = ['#16262a', '#1e463a', '#3d664b', '#6e8f6b', '#a8be96']
RAMPS['rose'] = ['#341a27', '#5a3137', '#825251', '#aa7870', '#cea08f']
# terrain ramps (rig/src/palette.ts, kit 1.7; CONVENTIONS.md "Quiet budget"): natural ground for the coastal set,
# quiet by default (chroma <= 0.05 on sand, wet sand and shingle, <= 0.09 on moss); kit albedo never snaps to them
RAMPS['sand'] = ['#4e3d46', '#7d6259', '#a78c76', '#ccb395', '#ead8bc']
RAMPS['wetsand'] = ['#24222e', '#4c3735', '#665445', '#807262', '#8fa2a9']
RAMPS['moss'] = ['#1a2517', '#363b1e', '#555625', '#787536', '#a19755']
RAMPS['shingle'] = ['#282e3a', '#4e4a5b', '#7d6860', '#978375', '#b3a595']
RAMPS['shallows'] = ['#1a3040', '#1e5561', '#317f81', '#5da7a2', '#96cec4']
RAMPS['straw'] = ['#2a311a', '#575129', '#86723b', '#ae965a', '#cfbd85']
# heath: heather's mat, dull brown-purple (steps 0-3, chroma <= 0.046); step 4 the bloom, mauve, for sparse flecks
RAMPS['heath'] = ['#211c2b', '#473345', '#6b4e5e', '#8e6c79', '#b984ad']
# figure ramps (rig/src/palette.ts, kit 1.9): Dawnmere's class colours (new-game tools/art/palette.mjs), one per hero
# profession, for the figures family's people; kit albedo never snaps to them
RAMPS.update({
    'vanguard': ['#420106', '#913a32', '#bc7163', '#e7a999', '#ffe9e2'], 'lancer': ['#361304', '#764831', '#bb8464', '#e2b597', '#ffeadc'],
    'wraith': ['#102321', '#3c5550', '#6e8c85', '#a5c8bd', '#daf6eb'], 'mystic': ['#0a222d', '#2d4e5b', '#547f8e', '#7db3c3', '#a9ebfa'],
    'warden': ['#132501', '#355003', '#627d1f', '#a4b86e', '#eaf6bb'], 'bard': ['#2f1132', '#70366c', '#ae5f9d', '#eb9ecf', '#fee7f2'],
    'arcanist': ['#201544', '#5d4e8a', '#8d7eb2', '#c0b2dc', '#f3eaff'], 'lumen': ['#291d02', '#584b26', '#8b7e4f', '#c0b67b', '#f8f1ab'],
    'invoker': ['#011a4e', '#204e8f', '#4588d4', '#81befd', '#e1f1ff'], 'ebbkeeper': ['#370f18', '#6c373d', '#a66264', '#e3918e', '#fee9e6'],
})

def stripes(n=64):
    c = Canvas(n, 4)
    for x in range(n):
        if (x // 8) % 2: [c.set(x, y, 2) for y in range(n)]
    return c.g

PLASTER_COLOURS = ['gold', 'blue', 'pine', 'red', 'cloth',   # request plaster_colours_a, at full ramp colour: an accent house
                   'ochre', 'woad', 'sage', 'rose']         # the quiet plaster ramps (kit 1.4): a street can wear these

def main():
    """Write every shared drawing to textures/d32/ (make textures)."""
    SETS = {'d32': 64, 'd16': 32}
    w_, h_, rows_ = save('roof_tiles_big', 'roof', roof_quiet(256, 3, seed=1))   # the roof role's default drawing, quiet too
    png(os.path.join(OUT, 'd32', 'roof_tiles_big.png'), w_, h_, rows_)
    # Style drawings, each written in every ramp a style uses: <drawing>@<ramp>.png
    w_, h_, rows_ = save('cloth_stripes', 'cloth', stripes(64)); png(os.path.join(OUT, 'd32', 'cloth_stripes.png'), w_, h_, rows_)
    STYLE_DRAWINGS = {
        'stripes': (lambda: stripes(64), ['cloth', 'red', 'blue', 'gold']),
        # roofs: quiet units (roof_quiet, kit 1.3: <= 8% off-step, one step either way) and thatch to the budget;
        # tiles and tiles_dark also in the quiet roof ramps clay and terra, which the styles' roof role uses
        'tiles': (lambda: roof_quiet(256, 3), ['roof', 'red', 'autumn', 'clay', 'terra']),
        'tiles_dark': (lambda: roof_quiet(256, 2, seed=3), ['roof', 'clay']),
        'slate': (lambda: roof_quiet(256, 2, widths=(18, 30), uh=16, seed=5), ['steel', 'stone']),
        'shingle': (lambda: roof_quiet(256, 2, widths=(10, 14), uh=16, seed=7), ['wood', 'stone']),
        'thatch': (lambda: thatch_combed(256, 2), ['gold', 'autumn', 'dirt']),   # combed streaks: thatch_budget's soft patches read as one stamp on every roof
        'timber': (lambda: wood(64), ['wood', 'stone', 'ink', 'dirt']),
        # plaster colours (request plaster_colours_a, kit 1.4): the same quiet drawing (1% off-step) in the colours towns were
        # painted: gold (ochre yellow), blue (sky blue), pine (sage green), red (rose at 3, oxblood at 1-2), cloth (green).
        # Pick them with a swatch (p=gold:plaster3) or a style; the styles' defaults stay bone and dirt (CRITIQUE.md section 2)
        'plaster3': (lambda: plaster_at(64, 3), ['bone', 'dirt'] + PLASTER_COLOURS),
        'plaster2': (lambda: plaster_at(64, 2), ['bone', 'dirt', 'skin', 'steel'] + PLASTER_COLOURS),
        'plaster1': (lambda: plaster_at(64, 1), ['bone', 'dirt', 'skin', 'steel'] + PLASTER_COLOURS),   # stains on plaster2 walls (CRITIQUE §5.3)
        'rubble': (lambda: rubble_quiet(64), ['stone', 'dirt']),      # quiet stone (kit 1.3): rubble 20%, ashlar 14% off-step
        'ashlar': (lambda: ashlar_quiet(64), ['stone']),
        'brick': (lambda: brick(64), ['red', 'roof', 'autumn']),
        'boards': (lambda: boards_quiet(64), ['wood', 'stone', 'dirt']),   # quiet audit (kit 1.4): boarded walls; planks stays for doors
        'planks': (lambda: planks(64), ['wood', 'blue', 'red', 'cloth', 'purple', 'pine', 'steel', 'gold', 'skin']),
    }
    for dname, (fn, ramps) in STYLE_DRAWINGS.items():
        grid = fn()
        for rmp in ramps:
            w_, h_, rows_ = save(dname, rmp, grid)
            png(os.path.join(OUT, 'd32', 'style', f'{dname}@{rmp}.png'), w_, h_, rows_)
    for set_, n in SETS.items():
        g = rubble_quiet(n)
        ash = ashlar_quiet(n)   # dressed blocks for the plinth
        for name, ramp, grid in [('stone_ashlar', 'stone', ash), ('stone_rubble', 'stone', g), ('wood_timber', 'wood', wood(n)),
                                 ('bone_plaster', 'bone', plaster(n)),
                                 ('blue_planks', 'blue', planks(n)), ('wood_planks', 'wood', planks(n)), ('roof_tiles', 'roof', tiles(n)), ('red_planks', 'red', planks(n)), ('ink_glass', 'ink', glass(n)), ('blue_glass', 'blue', glass_blue(n)), ('steel_glint', 'steel', fill(n, 3)), ('bone_stain', 'bone', plaster_at(n, 2))]:
            w, h, rows = save(name, ramp, grid)
            png(os.path.join(OUT, set_, name + '.png'), w, h, rows)
    print('ok')


if __name__ == '__main__':
    main()
