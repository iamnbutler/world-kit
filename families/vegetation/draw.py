"""The vegetation test's drawings -> textures/vegetation/<name>.png.

  python3 families/vegetation/draw.py

Drawn with shared/draw.py's helpers, in each ramp's own steps, 32 texels per unit. Marks are
placed by small hand-written loops (a test, not production drawings).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
from draw import Canvas, save, png
OUT = os.path.join(HERE, '..', '..', 'textures', 'vegetation')
N = 64

def lcg(seed):
    s = [seed]
    def r(n):
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return s[0] % n
    return r

def leaves(base, seed=3, size=3):
    """Foliage: overlapping leaf clusters, lit on the upper left, shadowed below, on a darker ground."""
    c = Canvas(N, max(0, base - 1)); r = lcg(seed)
    for _ in range(150):
        cx, cy = r(N), r(N); v = base + (1 if r(4) == 0 else 0)
        for dy in range(-size, size + 1):
            for dx in range(-size, size + 1):
                if abs(dx) + abs(dy) <= size: c.set(cx + dx, cy + dy, v)
        c.set(cx - 1, cy - size + 1, min(4, v + 1)); c.set(cx, cy - size + 1, min(4, v + 1)); c.set(cx - 1, cy - size + 2, min(4, v + 1))
        for dx in (-1, 0, 1): c.set(cx + dx, cy + size, max(0, base - 2))
    return c.g

def needles(seed=5):
    """Conifer: short horizontal needle dashes in step 2-3, step 1 between, a few step-4 tips."""
    c = Canvas(N, 1); r = lcg(seed)
    for y in range(0, N, 2):
        x = r(5)
        while x < N:
            w = 3 + r(4); c.rect(x, y, w, 1, 2 if r(3) else 3); x += w + 1 + r(3)
    for _ in range(40): c.set(r(N), r(N), 4)
    return c.g

def bark(seed=7):
    """Bark: vertical furrows (step 1) between ridges (step 2-3), broken up every few texels."""
    c = Canvas(N, 2); r = lcg(seed)
    for x in range(0, N, 5):
        y = 0
        while y < N:
            h = 4 + r(10); c.rect(x + r(2), y, 1, h, 1); y += h + 1 + r(3)
        c.rect(x + 2, r(N), 1, 6, 3)
    return c.g

def bark_birch(seed=81):
    """Birch bark: pale (step 3) with dark lenticels, horizontal dashes 2-5 texels long (step 1, a few step 0),
    and a few step-2 bands, so it stays bark, not plaster, on a 1 px twig and a 10 px trunk."""
    c = Canvas(N, 3); r = lcg(seed)
    for _ in range(46):
        x, y, w = r(N), r(N), 2 + r(4); c.rect(x, y, w, 1, 0 if r(5) == 0 else 1)
    for _ in range(10):
        x, y, w = r(N), r(N), 4 + r(8); c.rect(x, y, w, 1, 2)
    return c.g

def rock(seed=11):
    """Weathered stone: mottled step 2-3 patches, a few step-1 cracks and step-4 chips."""
    c = Canvas(N, 2); r = lcg(seed)
    for _ in range(40):
        x, y, w, h = r(N), r(N), 4 + r(9), 3 + r(6); c.rect(x, y, w, h, 3 if r(3) else 2)
    for _ in range(6):
        x, y = r(N), r(N)
        for k in range(8 + r(8)): c.set(x + k, y + (k // 3) * (1 if r(2) else -1), 1)
    for _ in range(25): c.set(r(N), r(N), 4)
    return c.g

def straw(seed=13):
    """Hay: long horizontal stalks, lit and shaded, with dark gaps."""
    c = Canvas(N, 3); r = lcg(seed)
    for y in range(0, N, 2):
        x = r(8)
        while x < N:
            w = 4 + r(8); c.rect(x, y, w, 1, 4 if r(2) else 2); x += w + 2 + r(4)
        c.rect(r(N), y + 1, 3, 1, 1)
    return c.g

def endgrain():
    c = Canvas(N, 4)
    for oy in range(0, N, 12):
        for ox in range((oy // 12 % 2) * 6, N, 12):
            for x in range(ox + 3, ox + 9): c.set(x, oy + 3, 3); c.set(x, oy + 8, 3)
            for y in range(oy + 3, oy + 9): c.set(ox + 3, y, 3); c.set(ox + 8, y, 3)
            c.set(ox + 5, oy + 5, 2)
    return c.g

def burlap():
    c = Canvas(N, 3)
    for y in range(0, N, 4): c.rect(0, y, N, 1, 2)
    for y in range(2, N, 4):
        for x in range(((y // 4) % 2) * 3, N, 6): c.set(x, y, 4)
    return c.g

def mottle(base, seed=17):
    """Flat colour with a little life: for petals and kit parts with no drawing of their own."""
    c = Canvas(N, base); r = lcg(seed)
    for _ in range(30): c.set(r(N), r(N), max(0, min(4, base + (1 if r(2) else -1))))
    return c.g

def spiny(seed=51):
    """Gorse: a mid ground (step 2) bristling with short spines, step 3 strokes and step 1 shadows leaning both
    ways, a few step-4 tips: darker and harsher than leaves, but not a hole in the grass."""
    c = Canvas(N, 2); r = lcg(seed)
    for _ in range(300):
        x, y = r(N), r(N); d = 1 if r(2) else -1; v = 3 if r(5) < 3 else 1
        for k in range(2 + r(2)): c.set(x + k * d, y - k, v)
    for _ in range(30): c.set(r(N), r(N), 4)
    return c.g

def bloom(seed=53):
    """Gorse flowers: bright pea-flowers, step 3 with step 4 lights and a few step 2 shadows below them."""
    c = Canvas(N, 3); r = lcg(seed)
    for _ in range(70):
        x, y = r(N), r(N); c.set(x, y, 4); c.set(x + 1, y, 4); c.set(x, y + 2, 2)
    return c.g

def heather(seed=57):
    """Heather in flower: a step-1 ground of stems under dense step-2 bells, step-3 flower spikes in short
    upright dashes (2 texels, so they survive the squash) and a few step-4 lights."""
    c = Canvas(N, 1); r = lcg(seed)
    for _ in range(520): c.set(r(N), r(N), 2)
    for _ in range(90):
        x, y = r(N), r(N); c.set(x, y, 3); c.set(x, y + 1, 3)
    for _ in range(160): c.set(r(N), r(N), 0)
    for _ in range(12): c.set(r(N), r(N), 4)
    return c.g

def heather_heath(seed=57):
    """Heather as a mat (CONVENTIONS.md "Quiet budget"), on the `heath` ramp:
    a step-1 ground of brown-purple stems, step-2 bells in short upright dashes, step-0 hollows, and the bloom as sparse
    step-4 flecks, each 2 x 2 so it survives the squash (about 3%). The `bloom` colourway re-inks it onto `purple`."""
    c = Canvas(N, 1); r = lcg(seed)
    for _ in range(260):
        x, y = r(N), r(N); c.set(x, y, 2); c.set(x, y + 1, 2)
    for _ in range(110): c.set(r(N), r(N), 0)
    for _ in range(30):
        x, y = r(N), r(N); c.rect(x, y, 2, 2, 4)
    return c.g

def wet_rock(seed=61):
    """Wet granite at the waterline: dark (step 1) with step-0 cracks and a few step-2 glints."""
    c = Canvas(N, 1); r = lcg(seed)
    for _ in range(30):
        x, y, w, h = r(N), r(N), 3 + r(7), 2 + r(4); c.rect(x, y, w, h, 2 if r(4) == 0 else 1)
    for _ in range(8):
        x, y = r(N), r(N)
        for k in range(6 + r(8)): c.set(x + k, y + (k // 3) * (1 if r(2) else -1), 0)
    for _ in range(30): c.set(r(N), r(N), 2)
    return c.g

def strands(base, seed):
    """Weed hanging off a rock at the tide line: vertical strands in steps base-1 .. base+1, 1 texel wide, 3-8 long."""
    c = Canvas(N, base); r = lcg(seed)
    for x in range(N):
        y = r(N)
        for _ in range(2):
            h = 3 + r(6); v = base + (1 if r(3) == 0 else -1 if r(2) else 0)
            for k in range(h): c.set(x, y + k, max(0, min(4, v)))
            y += h + 2 + r(10)
    return c.g

def barnacles(seed=67):
    """Barnacle-crusted rock tops: pale (step 2) crowded with step-3 and step-4 shells, step-1 pits between."""
    c = Canvas(N, 2); r = lcg(seed)
    for _ in range(240): c.set(r(N), r(N), 3)
    for _ in range(90):
        x, y = r(N), r(N); c.set(x, y, 4); c.set(x + 1, y + 1, 1)
    return c.g

def florets(base, seed):
    """Flower spikes seen close: base step with crowded florets a step lighter (2x1, so they survive the squash), step-1 throats."""
    c = Canvas(N, base); r = lcg(seed)
    for _ in range(170):
        x, y = r(N), r(N); c.set(x, y, min(4, base + 1)); c.set(x + 1, y, min(4, base + 1))
    for _ in range(60): c.set(r(N), r(N), max(0, base - 1))
    return c.g

# autumn leaves: russet (autumn ramp from step 1, orange only in the lit leaves) and ochre (gold ramp), not neon orange
DRAWINGS = [
    ('leaves', 'grass', leaves(2)), ('leaves_light', 'grass', leaves(3, 9)), ('needles', 'pine', needles()), ('ivy', 'pine', leaves(2, 21, 2)),
    ('bark', 'wood', bark()), ('endgrain', 'wood', endgrain()), ('rock', 'stone', rock()), ('hay', 'gold', straw()),
    ('burlap', 'dirt', burlap()), ('soil', 'dirt', mottle(2)), ('petals_red', 'red', mottle(3)), ('petals_white', 'bone', mottle(3)),
    ('leaves_autumn', 'autumn', leaves(1, 33)), ('leaves_autumn_light', 'gold', leaves(2, 35)), ('blossom_white', 'bone', leaves(3, 37, 2)),
    ('blossom_pink', 'red', leaves(3, 39, 2)), ('grass_dry', 'gold', leaves(2, 41, 2)), ('snow', 'bone', mottle(4, 43)),
    ('petals_blue', 'blue', mottle(3)), ('petals_purple', 'purple', mottle(3)), ('fruit', 'autumn', mottle(3)), ('moss', 'pine', mottle(2)),
    ('gorse', 'pine', spiny()), ('gorse_flowers', 'gold', bloom()),
    ('heather', 'purple', heather()), ('heather_heath', 'heath', heather_heath()),
    ('rock_wet', 'stone', wet_rock()), ('seaweed', 'pine', strands(1, 63)), ('wrack', 'dirt', strands(1, 65)), ('barnacles', 'bone', barnacles()),
    ('lily', 'grass', mottle(3, 71)), ('lily_dark', 'pine', mottle(3, 73)),
    ('larkspur', 'blue', florets(2, 75)), ('larkspur_pale', 'blue', florets(3, 77)),
    ('thrift', 'red', mottle(4, 79)), ('bark_birch', 'bone', bark_birch()),
]
if __name__ == '__main__':
    for name, ramp, grid in DRAWINGS:
        w, h, rows = save(name, ramp, grid); png(os.path.join(OUT, name + '.png'), w, h, rows)
    print('vegetation drawings:', ', '.join(d[0] for d in DRAWINGS))
