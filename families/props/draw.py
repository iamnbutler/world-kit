"""The props family's own drawings -> textures/props/<name>.png.

  python3 families/props/draw.py

Drawn with shared/draw.py's helpers (Canvas, save, png, RAMPS). Every mark is placed by hand,
in the ramp's own steps (0 dark .. 4 light), 64 px per 2 units (32 texels per unit).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'shared'))
from draw import Canvas, save, png, RAMPS   # safe to import: shared/draw.py draws only when run
OUT = os.path.join(ROOT, 'textures', 'props')

N = 64

def burlap():
    """Sacking: step 3 cloth with a coarse horizontal weave (2-texel courses), a few seams and a patch."""
    c = Canvas(N, 3)
    for y in range(0, N, 4): c.rect(0, y, N, 1, 2)                    # weft lines, every 4 texels
    for y in range(2, N, 4):
        for x in range(((y // 4) % 2) * 3, N, 6): c.set(x, y, 4)     # lit nubs, offset each course
    for x in (13, 45): c.rect(x, 0, 1, N, 2)                          # vertical seams
    for y in range(1, N, 3): c.set(13, y, 1); c.set(45, y + 1, 1)    # stitches on the seams
    c.rect(24, 36, 10, 9, 2)                                          # a darker patch
    for x in range(24, 34): c.set(x, 36, 1); c.set(x, 44, 1)
    for y in range(36, 45): c.set(24, y, 1); c.set(33, y, 1)
    return c.g

def wicker():
    """Basket weave: courses 4 texels tall, each split into 5-texel strands, lit and shaded
    alternately and offset each course, with a dark gap between courses."""
    c = Canvas(N, 2)
    for row, y in enumerate(range(0, N, 4)):
        c.rect(0, y + 3, N, 1, 1)                                     # gap between courses
        off = (row % 2) * 3
        for i, x in enumerate(range(-off, N, 6)):
            v = 3 if i % 2 == 0 else 2
            c.rect(x, y, 5, 3, v)
            c.rect(x, y, 5, 1, v + 1)                                 # lit top of each strand
            c.set(x + 5, y, 1); c.set(x + 5, y + 1, 1); c.set(x + 5, y + 2, 1)   # upright between strands
    return c.g

def terracotta():
    """Fired clay: step 3 body, horizontal throwing rings (step 2) and one lit band."""
    c = Canvas(N, 3)
    for y in (5, 13, 22, 31, 38, 47, 55): c.rect(0, y, N, 1, 2)
    c.rect(0, 26, N, 2, 4)
    for x, y in ((9, 17), (40, 9), (52, 42), (21, 59)): c.rect(x, y, 2, 2, 2)   # chips
    return c.g

def produce():
    """Heaped round produce (apples, onions, cabbages by ramp): 7-texel fruit with a lit
    upper-left, a dark rim below, and step-0 gaps. Hand-placed centres on the 64 grid (wraps)."""
    c = Canvas(N, 0)
    pts = [(4, 4), (13, 3), (22, 5), (31, 3), (40, 5), (49, 4), (58, 5),
           (8, 12), (17, 13), (27, 12), (36, 13), (45, 12), (54, 13), (63, 12),
           (3, 21), (12, 20), (22, 21), (31, 20), (40, 22), (50, 20), (59, 21),
           (7, 29), (17, 28), (26, 30), (35, 28), (45, 29), (54, 30), (63, 28),
           (3, 37), (12, 36), (21, 38), (31, 37), (40, 36), (49, 38), (58, 37),
           (8, 45), (17, 46), (26, 45), (36, 44), (45, 46), (54, 45), (63, 46),
           (4, 53), (13, 54), (22, 52), (31, 54), (40, 53), (50, 54), (59, 52),
           (8, 61), (18, 61), (27, 62), (36, 61), (45, 62), (54, 61), (63, 62)]
    for i, (cx, cy) in enumerate(pts):
        body = 2 if i % 5 == 3 else 3                                 # a few darker ones
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10: c.set(cx + dx, cy + dy, body)
        for dx in range(-2, 3): c.set(cx + dx, cy + 3, 1)            # shadowed underside
        c.set(cx - 1, cy - 2, 4); c.set(cx - 2, cy - 1, 4); c.set(cx - 1, cy - 1, 4)   # highlight
    return c.g

def water():
    """Still water seen from above: step 1 with short step-3 ripples and a few step-4 glints."""
    c = Canvas(N, 1)
    for x, y, w in ((4, 6, 7), (30, 4, 5), (48, 11, 8), (12, 20, 5), (38, 25, 9), (2, 34, 6), (24, 40, 7),
                    (52, 37, 6), (10, 50, 8), (36, 54, 5), (55, 58, 6)):
        c.rect(x, y, w, 1, 2); c.rect(x + 1, y + 1, w - 2, 1, 3)
    for x, y in ((8, 7), (41, 26), (14, 51), (54, 12)): c.set(x, y, 4)
    return c.g

def liquor():
    """Dark tan liquor in a vat: water()'s ripples one step darker (step 0 ground, step 1-2 ripples, a few step-3 glints)."""
    c = Canvas(N, 0)
    for x, y, w in ((4, 6, 7), (30, 4, 5), (48, 11, 8), (12, 20, 5), (38, 25, 9), (2, 34, 6), (24, 40, 7),
                    (52, 37, 6), (10, 50, 8), (36, 54, 5), (55, 58, 6)):
        c.rect(x, y, w, 1, 1); c.rect(x + 1, y + 1, w - 2, 1, 2)
    for x, y in ((8, 7), (41, 26), (14, 51), (54, 12)): c.set(x, y, 3)
    return c.g

def peat():
    """Cut peat turves drying: a dark step-1 body, short step-2 fibre dashes along the cut (horizontal, 3-6 texels),
    a few step-0 shrinkage cracks across them and a handful of step-3 root flecks. Hand-placed by a fixed hash."""
    c = Canvas(N, 1)
    h = lambda a, b: ((a * 73856093) ^ (b * 19349663)) & 0xffff
    for y in range(1, N, 3):
        x = h(y, 1) % 9
        while x < N:
            w = 3 + h(x, y) % 4
            if h(x, y + 7) % 3: c.rect(x, y, w, 1, 2)
            x += w + 3 + h(y, x) % 6
    for x, y, l in ((7, 3, 4), (22, 15, 3), (41, 6, 5), (55, 27, 4), (13, 38, 4), (33, 46, 3), (49, 52, 5), (3, 57, 3)):
        for k in range(l): c.set(x + (k % 2), y + k, 0)
    for x, y in ((18, 9), (46, 21), (29, 33), (8, 47), (58, 60)): c.set(x, y, 3); c.set(x + 1, y, 3)
    return c.g

def canvas():
    """Stall cloth: flat step 3 with a 2-texel lit hem line every 16 texels and faint creases."""
    c = Canvas(N, 3)
    for y in range(0, N, 16): c.rect(0, y, N, 1, 4)
    for x in (10, 31, 50):
        for y in range(N):
            if (y // 3) % 3 == 0: c.set(x, y, 2)
    return c.g

def grain():
    """Loose grain heaped in an open sack: step 3 with step-4 and step-2 grains, 1 texel each."""
    c = Canvas(N, 3)
    for y in range(N):
        for x in range((y * 3) % 5, N, 5): c.set(x, y, 4 if (x + y) % 3 else 2)
    return c.g

def straw():
    """Hay load: long horizontal stalks, lit and shaded, with dark gaps."""
    c = Canvas(N, 3)
    for y in range(0, N, 3):
        off = (y * 37) % 11
        for x in range(off, N, 11): c.rect(x, y, 6, 1, 4)
        for x in ((y * 29) % 23, (y * 29) % 23 + 31): c.rect(x, y + 1, 4, 1, 1)
    return c.g

def dressed():
    """Smooth dressed stone for shafts and columns: step 3 with faint step-2 tooling marks and a
    joint (step 1) every 24 texels."""
    c = Canvas(N, 3)
    for y in range(0, N, 24): c.rect(0, y, N, 1, 1)
    for y, x0 in ((6, 5), (11, 30), (17, 48), (30, 12), (38, 40), (45, 22), (55, 52), (60, 3)): c.rect(x0, y, 7, 1, 2)
    for x, y in ((9, 3), (44, 27), (20, 51)): c.set(x, y, 4)
    return c.g

def crust():
    """Baked crust: step 3 with step-4 floury patches and step-2 score lines."""
    c = Canvas(N, 3)
    for y in range(4, N, 10):
        for x in range((y // 10 % 2) * 5, N, 10): c.rect(x, y, 6, 1, 2)
    for x, y in ((3, 1), (17, 7), (40, 3), (55, 13), (9, 25), (33, 21), (50, 33), (21, 41), (45, 47), (6, 55), (30, 59)): c.rect(x, y, 3, 2, 4)
    return c.g

def endgrain():
    """Sawn log ends: step 4 with step-3 rings every 12 texels."""
    c = Canvas(N, 4)
    for oy in range(0, N, 12):
        for ox in range((oy // 12 % 2) * 6, N, 12):
            for x in range(ox + 3, ox + 9): c.set(x, oy + 3, 3); c.set(x, oy + 8, 3)
            for y in range(oy + 3, oy + 9): c.set(ox + 3, y, 3); c.set(ox + 8, y, 3)
            c.set(ox + 5, oy + 5, 2)
    return c.g

def weathered_wood():
    """Old timber gone grey in the weather (stone ramp), vertical grain like the shared wood drawings (V runs along
    the grain): a step-2 body with long step-1 checks down the grain (6-20 texels, every 4 columns), a few short
    step-3 streaks where the grain stands up, and two dark knots. Hand-placed by a fixed hash."""
    c = Canvas(N, 2)
    h = lambda a, b: ((a * 73856093) ^ (b * 19349663)) & 0xffff
    for x in range(1, N, 4):
        y = h(x, 3) % 11
        while y < N:
            l = 6 + h(y, x) % 15
            c.rect(x + h(y, x + 5) % 2, y, 1, l, 1)
            y += l + 5 + h(x, y) % 9
    for x, y, l in ((3, 5, 4), (10, 27, 3), (18, 48, 5), (26, 14, 3), (34, 38, 4), (42, 57, 3), (50, 9, 5), (58, 31, 4)):
        c.rect(x, y, 1, l, 3)
    for x, y in ((14, 20), (47, 44)): c.rect(x, y, 2, 2, 0)
    return c.g

def meat():
    """Raw red meat (request stall_goods_meat_a), red ramp: a step-2 body with wavy step-3 marbling every 8 rows, a few
    2x1 step-4 flecks of fat and short step-1 seams between the muscles. Placed by a fixed hash."""
    c = Canvas(N, 2)
    h = lambda a, b: ((a * 73856093) ^ (b * 19349663)) & 0xffff
    for y0 in range(3, N, 8):
        for x in range(N):
            c.set(x, y0 + (1 if (x + y0) % 16 < 8 else 0) + (h(x // 4, y0) % 2), 3 if h(x, y0) % 5 else 2)
    for x, y in ((5, 6), (19, 14), (37, 2), (52, 21), (11, 30), (29, 37), (46, 44), (60, 53), (8, 50), (24, 58), (40, 27), (56, 9)):
        c.rect(x, y, 2, 1, 4)
    for x, y, l in ((14, 9, 4), (33, 18, 5), (49, 34, 4), (3, 41, 5), (21, 47, 4), (43, 59, 5)):
        c.rect(x, y, l, 1, 1)
    return c.g

def fur(base, seed=3):
    """Short fur: base step with short step+1 strokes and step-1 shadows, laid along X."""
    c = Canvas(N, base); st = [seed]
    def r(n):
        st[0] = (st[0] * 1103515245 + 12345) & 0x7fffffff
        return st[0] % n
    for _ in range(70):
        x, y = r(N), r(N); c.rect(x, y, 3 + r(3), 1, min(4, base + 1))
        c.set(r(N), r(N), max(0, base - 1))
    return c.g

def rug():
    """A knotted rug (request rug_a), drawn centred on texel (0, 0) so it lands on a 1.8 x 1.2 rug whose middle is the
    piece's origin (world-scale UVs: 57.6 x 38.4 texels). From the edge in: a dark binding, a light guard stripe, a dark
    border band with light diamonds along it, a light inner guard, then the red field with a stepped lozenge medallion
    (light, dark ring, light, a dark heart) and a small light diamond in each corner of the field. Every mark is 2 texels
    or more, and 3 across the short side, which the camera foreshortens most."""
    c = Canvas(N, 2)
    W, H = 28.8, 19.2
    for j in range(-32, 32):
        for i in range(-32, 32):
            x, y = i + 0.5, j + 0.5
            dx, dy = W - abs(x), H - abs(y)
            d = min(dx, dy)
            if d < 0: continue
            if d < 2: v = 0                                  # binding
            elif d < 4: v = 3                                # outer guard
            elif d < 8:                                      # border band, diamonds along it
                t = x if dy < dx else y
                v = 3 if abs((t + 3) % 6 - 3) + abs(d - 6) <= 1.6 else 1
            elif d < 10: v = 3                               # inner guard
            else:                                            # the field
                m = abs(x) * 0.62 + abs(y)
                if m <= 2.5: v = 0
                elif m <= 5: v = 4
                elif m <= 7.5: v = 1
                elif m <= 9.5: v = 3
                else:
                    v = 2
                    if abs(abs(x) - 15) + abs(abs(y) - 5.5) <= 2.2: v = 3
            c.set(i, j, v)
    return c.g


DRAWINGS = [   # (file, ramp, grid)
    ('burlap', 'dirt', burlap()),
    ('wicker', 'wood', wicker()),
    ('terracotta', 'roof', terracotta()),
    ('apples', 'red', produce()),
    ('oranges', 'autumn', produce()),
    ('cabbages', 'grass', produce()),
    ('water', 'blue', water()),
    ('liquor', 'dirt', liquor()),
    ('canvas_red', 'red', canvas()),
    ('canvas_blue', 'blue', canvas()),
    ('canvas_cream', 'bone', canvas()),
    ('grain', 'gold', grain()),
    ('hay', 'gold', straw()),
    ('stone_dressed', 'stone', dressed()),
    ('crust', 'autumn', crust()),
    ('endgrain', 'wood', endgrain()),
    ('fur_ginger', 'autumn', fur(2)), ('fur_grey', 'steel', fur(2, 5)), ('fur_brown', 'dirt', fur(2, 7)), ('fur_white', 'bone', fur(3, 9)),
    ('hide_pink', 'skin', fur(3, 11)), ('hide_chestnut', 'wood', fur(2, 13)), ('fur_black', 'ink', fur(2, 15)), ('fur_dun', 'dirt', fur(3, 17)),
    ('rug', 'red', rug()),
    ('peat', 'dirt', peat()),
    ('weathered_wood', 'stone', weathered_wood()),
    ('meat', 'red', meat()),
]

if __name__ == '__main__':
    for name, ramp, grid in DRAWINGS:
        w, h, rows = save(name, ramp, grid)
        png(os.path.join(OUT, name + '.png'), w, h, rows)
    print('props drawings:', ', '.join(d[0] for d in DRAWINGS))
