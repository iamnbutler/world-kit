"""The attachments family's own drawings -> textures/attachments/<name>.png.

  python3 families/attachments/draw.py

Uses the same helpers as families/props/draw.py (shared/draw.py's Canvas, save, png, loaded
without running its drawings). Marks placed by hand in the ramp's steps, 32 texels per unit.
"""
import importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('propsdraw', os.path.join(HERE, '..', 'props', 'draw.py'))
pd = importlib.util.module_from_spec(spec); spec.loader.exec_module(pd)
Canvas, save, png = pd.Canvas, pd.save, pd.png
OUT = os.path.join(HERE, '..', '..', 'textures', 'attachments')
N = 64

def leaves(base=2):
    """Ivy and herbs: overlapping 5-texel leaves, each lit on its upper left and dark below,
    on a step-0 shadow; hand-placed centres on the 64 grid (wraps)."""
    c = Canvas(N, 0)
    pts = [(3, 2), (11, 5), (19, 1), (27, 4), (36, 2), (44, 6), (52, 2), (60, 5),
           (6, 10), (15, 12), (23, 9), (31, 12), (40, 10), (48, 13), (56, 10),
           (2, 18), (10, 20), (19, 17), (28, 20), (35, 18), (44, 21), (53, 18), (61, 21),
           (6, 26), (14, 28), (23, 25), (32, 28), (40, 26), (49, 29), (57, 26),
           (2, 34), (11, 36), (19, 33), (27, 36), (36, 34), (45, 37), (53, 34), (61, 37),
           (6, 42), (15, 44), (24, 41), (32, 44), (41, 42), (49, 45), (57, 42),
           (2, 50), (10, 52), (19, 49), (28, 52), (36, 50), (45, 53), (53, 50), (61, 53),
           (6, 58), (14, 60), (23, 57), (31, 60), (40, 58), (48, 61), (57, 58)]
    for i, (cx, cy) in enumerate(pts):
        v = base + (1 if i % 3 == 0 else 0)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3: c.set(cx + dx, cy + dy, v)
        c.set(cx - 1, cy - 1, min(4, v + 1)); c.set(cx, cy - 2, min(4, v + 1))
        c.set(cx + 1, cy + 2, 1); c.set(cx, cy + 2, 1)
    return c.g

def endgrain():
    """Sawn log ends: step 4 with step-3 rings (squares, which read as rings at this size) every 12 texels."""
    c = Canvas(N, 4)
    for oy in range(0, N, 12):
        for ox in range((oy // 12 % 2) * 6, N, 12):
            for x in range(ox + 3, ox + 9): c.set(x, oy + 3, 3); c.set(x, oy + 8, 3)
            for y in range(oy + 3, oy + 9): c.set(ox + 3, y, 3); c.set(ox + 8, y, 3)
            c.set(ox + 5, oy + 5, 2); c.set(ox + 6, oy + 6, 2)
    return c.g

def blooms(base):
    """Massed small flowers: 3-texel blooms, lit on top, on a darker ground of the same ramp."""
    c = Canvas(N, max(0, base - 1))
    for oy in range(0, N, 5):
        for ox in range((oy // 5 % 2) * 3, N, 6):
            c.rect(ox, oy, 3, 3, base); c.set(ox + 1, oy, min(4, base + 1)); c.set(ox + 1, oy + 1, min(4, base + 2))
    return c.g

def moss():
    """Moss on a roof: soft step 2-3 clumps with step-4 tips and step-1 shadow between."""
    c = Canvas(N, 1)
    for oy in range(0, N, 6):
        for ox in range((oy // 6 % 2) * 4, N, 8):
            c.rect(ox, oy, 6, 4, 2); c.rect(ox + 1, oy, 4, 2, 3); c.set(ox + 2, oy, 4)
    return c.g

DRAWINGS = [
    ('canvas_red', 'red', pd.canvas()), ('canvas_blue', 'blue', pd.canvas()), ('canvas_cream', 'bone', pd.canvas()),
    ('terracotta', 'roof', pd.terracotta()), ('ivy', 'pine', leaves(2)), ('herbs', 'grass', leaves(2)), ('endgrain', 'wood', endgrain()), ('water', 'blue', pd.water()), ('moss', 'pine', moss()), ('wisteria', 'purple', blooms(2)), ('roses', 'red', blooms(3)),
]
if __name__ == '__main__':
    for name, ramp, grid in DRAWINGS:
        w, h, rows = save(name, ramp, grid); png(os.path.join(OUT, name + '.png'), w, h, rows)
    print('attachments drawings:', ', '.join(d[0] for d in DRAWINGS))
