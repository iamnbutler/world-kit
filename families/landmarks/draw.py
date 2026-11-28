"""The landmarks family's own drawings -> textures/landmarks/<name>.png.

  python3 families/landmarks/draw.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
from draw import Canvas, save, png, roof_quiet
OUT = os.path.join(HERE, '..', '..', 'textures', 'landmarks')
N = 64

def sailcloth():
    """Sail canvas: step 3 with a step-2 seam every 16 texels and faint step-4 weathering."""
    c = Canvas(N, 3)
    for x in range(0, N, 16): c.rect(x, 0, 1, N, 2)
    for x, y in ((5, 9), (22, 30), (40, 14), (53, 47), (12, 55), (30, 4)): c.rect(x, y, 4, 2, 4)
    return c.g

def boards():
    """A tarred boarded cap: vertical boards 6 texels wide, step-1 joints, step-3 lit edges."""
    c = Canvas(N, 2)
    for x in range(0, N, 6): c.rect(x, 0, 1, N, 1); c.rect(x + 1, 0, 1, N, 3)
    for x, y in ((9, 12), (27, 40), (45, 22), (57, 51)): c.rect(x, y, 2, 1, 1)
    return c.g

def slate_scales():
    """Spire slates: small staggered scales, 4 texels high, lit top edge, dark joints."""
    c = Canvas(N, 2)
    for row, y in enumerate(range(0, N, 4)):
        c.rect(0, y + 3, N, 1, 1)
        for x in range((row % 2) * 3, N, 6): c.set(x, y, 1); c.set(x, y + 1, 1); c.rect(x + 1, y, 4, 1, 3)
    return c.g

def slate_quiet():
    """The bell tower's slates, quiet (visibility.md rule 6): shared draw.py's roof_quiet units, narrower and
    shorter than the house slate so a small roof still shows courses."""
    return roof_quiet(256, 2, widths=(12, 20), uh=12, seed=11)

DRAWINGS = [('sailcloth', 'bone', sailcloth()), ('boards_tarred', 'wood', boards()), ('slate_scales', 'steel', slate_scales()), ('slate_quiet', 'steel', slate_quiet())]
if __name__ == '__main__':
    for name, ramp, grid in DRAWINGS:
        w, h, rows = save(name, ramp, grid); png(os.path.join(OUT, name + '.png'), w, h, rows)
    print('landmarks drawings:', ', '.join(d[0] for d in DRAWINGS))
