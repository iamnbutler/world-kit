# Draws world-kit's project icon, .reforge/icon.svg (24x24, the kit's palette):
#   python3 .reforge/icon.py .reforge/icon.svg
# The accent in .reforge/config.json, #c26846, is the roof ramp's mid value ('m' below).
import sys, os
out = sys.argv[1]
P = {'.':'#1e1828', ':':'#2c2438', 'R':'#984232', 'h':'#e09868', 'm':'#c26846', 'd':'#682a28',
     'B':'#d8cebc', 'b':'#b0a69c', 'W':'#4c2c28', 'G':'#fae68a', 'g':'#e2bc42', 's':'#6a646c', 'S':'#958d8a',
     'k':'#46404c', 'n':'#3e6436', 'N':'#62843e', 'D':'#2a1a20', 'y':'#f2ecdc'}
rows = """
........................
......................y.
................ss......
................Ss......
...........hR...Ss......
..........hmmR..Ss......
.........hmmmmR.Ss......
........hmmBBmmRSs......
.......hmmBWWBmmR.......
......hmmBWBBWBmmR......
.....hmmBWBggBWBmmR.....
....hmmBWBBggBBWBmmR....
...hmmWWWWWWWWWWWWWWmR..
..dRRRRRRRRRRRRRRRRRRRd.
...WWWWWWWWWWWWWWWWWWW..
...WBBWggWBWBBWBWggWBW..
...WBBWGgWBWBBWBWGgWBW..
...WBWBWWWBWDDWBWWWBWW..
...WWBBBWBWBDDBWBBBWWW..
...WBWBBWWBWDDWBBWBWBW..
...WWWWWWWWWDDWWWWWWWW..
.nNnNnNkSkSkSSkSkSnNnNn.
nnnnnnkskskskskskssnnnnn
:::::::::::::::::::::::: 
""".strip('\n').split('\n')
rows = [r.rstrip() for r in rows]
assert len(rows) == 24 and all(len(r) == 24 for r in rows), [len(r) for r in rows]
rects = [f'<rect x="{x}" y="{y}" width="1" height="1" fill="{P[c]}"/>' for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.']
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="512" height="512" shape-rendering="crispEdges"><rect width="24" height="24" fill="{P["."]}"/>' + ''.join(rects) + '</svg>\n'
open(out, 'w').write(svg)
