"""The figures' palette atlas: one row per palette ramp (the kit's ramps, then the class ramps), one 4 x 4 px cell per
step, 32 x 256 px. A figure is one material, `palette`, and each face's UVs sit in the middle of its colour's cell, so a
figure is one draw. A renderer can recolour a figure by moving a ramp's row (a colourway) or read each vertex's ramp and
step back from the cell (the rig's pixel pass does)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared'))
from draw import RAMPS, png

CELL, COLS, ROWS = 4, 8, 64
# the order rows are laid out in; new ramps go at the end so every cell stays put
ATLAS = ['ink', 'skin', 'wood', 'red', 'cloth', 'blue', 'purple', 'steel', 'stone', 'dirt', 'grass', 'pine', 'gold', 'bone',
         'roof', 'autumn', 'clay', 'terra', 'ochre', 'woad', 'sage', 'rose', 'sand', 'wetsand', 'moss', 'shingle', 'shallows',
         'straw', 'heath',
         'vanguard', 'lancer', 'wraith', 'mystic', 'warden', 'bard', 'arcanist', 'lumen', 'invoker', 'ebbkeeper']

def cell_uv(col):
    ramp, step = col
    if ramp == 'glow': return (0.5 / COLS * 7 + 0.5 / COLS, 0.5)
    r = ATLAS.index(ramp)
    return ((step * CELL + CELL / 2) / (COLS * CELL), 1 - (r * CELL + CELL / 2) / (ROWS * CELL))

def draw(path):
    W, H = COLS * CELL, ROWS * CELL
    rows = [[0, 0, 0] * W for _ in range(H)]
    for r, name in enumerate(ATLAS):
        for s, hx in enumerate(RAMPS[name]):
            rgb = [int(hx[i:i + 2], 16) for i in (1, 3, 5)]
            for y in range(r * CELL, r * CELL + CELL):
                for x in range(s * CELL, s * CELL + CELL):
                    rows[y][x * 3:x * 3 + 3] = rgb
    png(path, W, H, rows)
