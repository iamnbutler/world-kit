"""Quiet budget: measure every drawing in textures/ against the large-surface budget (kit 1.4, quiet-audit;
CONVENTIONS.md "Quiet budget"; docs/design/style-guide.md).

  python3 shared/quiet.py                 # table of every drawing, worst first
  python3 shared/quiet.py --json out.json # the numbers, for the audit
  python3 shared/quiet.py textures/d32/style/tiles@clay.png ...

A drawing is a grid of ramp steps (0 dark .. 4 light) written in one ramp's five colours. Each PNG is read
back to steps by matching its colours against the palette (shared/draw.py RAMPS). Per drawing:
- body: the most common step; off: the share of texels not on it;
- away2: the share two or more steps from the body; span: lowest..highest step used (> 0.5% each);
- sd: the luma standard deviation (Rec.601, 0-255) of the drawing as coloured;
- mean: the mean step;
- band: how much the marks line up into stripes once the drawing tiles: the busiest row, column or
  diagonal (mod the tile) holds this many times the marks of an average one. 1 is even; brick courses
  and plank joints are 5-15 (that is what they are), scattered stones 2-3.
- large: whether the drawing is a large surface, held to the budget: on the hand list LARGE (style drawings, which
  aren't baked into GLBs), or laid over LARGE_AREA square units or more on one houses, lines or ground piece
  (drawing_areas reads every GLB), so a new wall, ground or roof drawing is caught without being listed.
- strip: for roof drawings (256 px), mark overlap at the 2.5 strip period (80 texels) against the mean
  overlap over all horizontal shifts (chance = 1).
"""
import os, sys, zlib, struct, json, math, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
from draw import RAMPS   # noqa: E402

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n', path
    i = 8; idat = b''; w = h = ct = bd = 0; plte = None
    while i < len(d):
        n, t = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', c[:10])
        elif t == b'PLTE': plte = [tuple(c[k:k + 3]) for k in range(0, len(c), 3)]
        elif t == b'IDAT': idat += c
    assert bd == 8, f'{path}: bit depth {bd}'
    bpp = {2: 3, 6: 4, 3: 1, 0: 1, 4: 2}[ct]
    raw = zlib.decompress(idat); stride = w * bpp; out = []; prev = bytearray(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]; line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0; b = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        if ct == 3: out.append([plte[v] for v in line])
        elif ct in (0, 4): out.append([(line[k], line[k], line[k]) for k in range(0, stride, bpp)])
        else: out.append([tuple(line[k:k + 3]) for k in range(0, stride, bpp)])
    return w, h, out

HEX = lambda s: tuple(int(s[k:k + 2], 16) for k in (1, 3, 5))
PAL = {r: [HEX(c) for c in cs] for r, cs in RAMPS.items()}
LUMA = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

def steps_of(rows, hint=None):
    """Read a coloured drawing back to ramp steps. The ramp is the one whose colours cover the most texels
    (the file name's @ramp first); colours off every ramp go to the nearest step of that ramp."""
    from collections import Counter
    cols = Counter(c for row in rows for c in row)
    def cover(r): return sum(n for c, n in cols.items() if c in PAL[r])
    order = sorted(PAL, key=lambda r: (-(r == hint), -cover(r)))
    ramp = max(order, key=lambda r: cover(r) + (0.5 if r == hint else 0))
    pal = PAL[ramp]
    def st(c):
        if c in pal: return pal.index(c)
        return min(range(5), key=lambda k: sum((a - b) ** 2 for a, b in zip(c, pal[k])))
    exact = cover(ramp) / sum(cols.values())
    return ramp, exact, [[st(c) for c in row] for row in rows]

def band_index(mask):
    """Busiest row/column/diagonal (mod the tile) over the average one, for a boolean mark mask."""
    h, w = len(mask), len(mask[0]); tot = sum(map(sum, mask))
    if not tot: return 1.0
    rows = [sum(r) for r in mask]; cols = [sum(mask[y][x] for y in range(h)) for x in range(w)]
    n = max(w, h); d1 = [0] * n; d2 = [0] * n
    for y in range(h):
        for x in range(w):
            if mask[y][x]: d1[(x + y) % n] += 1; d2[(x - y) % n] += 1
    best = 0.0
    for prof in (rows, cols, d1, d2):
        m = tot / len(prof); best = max(best, max(prof) / m)
    return best

def strip_index(mask, period=80):
    h, w = len(mask), len(mask[0])
    if w < 2 * period: return None
    def ov(s): return sum(1 for y in range(h) for x in range(w) if mask[y][x] and mask[y][(x + s) % w])
    shifts = [s for s in range(4, w - 4, 3)]
    mean = sum(ov(s) for s in shifts) / len(shifts)
    return ov(period) / mean if mean else 1.0

def measure(path):
    w, h, rows = read_png(path)
    hint = os.path.basename(path)[:-4].split('@')[1] if '@' in os.path.basename(path) else None
    ramp, exact, g = steps_of(rows, hint)
    N = w * h
    hist = [0] * 5
    for row in g:
        for v in row: hist[v] += 1
    body = max(range(5), key=lambda k: hist[k])
    share = [c / N for c in hist]
    used = [k for k in range(5) if share[k] > 0.005]
    lum = [LUMA(c) for row in rows for c in row]; mu = sum(lum) / N
    sd = math.sqrt(sum((l - mu) ** 2 for l in lum) / N)
    mask = [[v != body for v in row] for row in g]
    return {
        'drawing': os.path.relpath(path, os.path.join(ROOT, 'textures'))[:-4], 'size': w, 'ramp': ramp, 'exact': round(exact, 3),
        'body': body, 'off': round(1 - share[body], 4),
        'up': round(sum(share[k] for k in range(body + 1, 5)), 4), 'down': round(sum(share[k] for k in range(0, body)), 4),
        'away2': round(sum(share[k] for k in range(5) if abs(k - body) >= 2), 4),
        'span': [min(used) - body, max(used) - body], 'sd': round(sd, 1), 'mean': round(sum(k * share[k] for k in range(5)), 2),
        'band': round(band_index(mask), 1), 'strip': (lambda s: None if s is None else round(s, 2))(strip_index(mask) if w >= 160 else None),
        'hist': [round(s, 4) for s in share],
    }

# The budget (CONVENTIONS.md "Quiet budget", kit 1.4). Large surfaces are the drawings the area census found covering
# a large share of a town at the kit camera (docs/design/style-guide.md): walls, ground, fields, hedges, roofs.
# Lighter marks get the tightest cap: at the kit camera a light texel on a mid surface reads as a fleck, a dark joint
# as texture. Roofs keep their 1.3 rule (8%, one step either way, nothing at the strip period).
BUDGET = {'off': 0.25, 'up': 0.10, 'away2': 0.06, 'sd': 22.0, 'band': 8.0, 'band_from': 0.10}
ROOF_BUDGET = {'off': 0.08, 'away2': 0.0, 'strip': 1.3}
LARGE = [  # style drawings: picked per role at run time, never baked into a GLB, so drawing_areas can't see them
    'd32/style/rubble@', 'd32/style/ashlar@', 'd32/style/plaster', 'd32/style/timber@', 'd32/style/brick@', 'd32/style/boards@',
    'd32/style/thatch@', 'd32/style/tiles', 'd32/style/slate@', 'd32/style/shingle@',
    'ground/cobble_worn',   # a small decal, but gen scales it along whole streets (gen/wear.ts tracks)
]
ROOFS = ('d32/roof_tiles_big', 'd32/style/tiles', 'd32/style/slate@', 'd32/style/shingle@')
EXEMPT = {  # large, but their joints are the material: judged on lighter marks and two-step marks only
    'd32/style/brick@': 'brick: the mortar courses are the material',
    'd32/style/boards@': 'boards: the joints between boards are the material',
    'ground/square_herringbone': 'herringbone brick paving: the joints are the pattern',
    'ground/square_basket': 'basketweave brick paving: the joints are the pattern',
}

OPENINGS = ('d32/blue_glass', 'd32/ink_glass', 'd32/wood_planks', 'd32/red_planks', 'd32/blue_planks', 'd32/style/planks@')
# doors, shutters and window glass: openings, where contrast belongs, even on a piece big enough to pass LARGE_AREA (a
# covered bridge in door planks is a piece to redraw with boards, not a reason to quiet every door)

def judge(m, large=None):
    """None if the drawing isn't a large surface; else a list of what's over the budget (empty: within it).
    large: whether it is one (from drawing_areas); by default, only the hand list LARGE decides."""
    d = m['drawing']
    if d.startswith(OPENINGS): return None
    if not (large if large is not None else any(d.startswith(p) for p in LARGE)): return None
    out = []
    if d.startswith(ROOFS):
        b = ROOF_BUDGET
        if m['off'] > b['off'] + 0.005: out.append(f"off-step {m['off']:.1%} > {b['off']:.0%} (roof)")
        if m['away2'] > 0.002: out.append(f"{m['away2']:.1%} two steps away (roof: one step either way)")
        if m['strip'] is not None and m['strip'] > b['strip']: out.append(f"marks repeat at the strip period ({m['strip']}x)")
        return out
    b = BUDGET
    ex = any(d.startswith(p) for p in EXEMPT)
    if not ex and m['off'] > b['off']: out.append(f"off-step {m['off']:.0%} > {b['off']:.0%}")
    if m['up'] > b['up']: out.append(f"lighter {m['up']:.0%} > {b['up']:.0%}")
    if m['away2'] > b['away2']: out.append(f"two steps away {m['away2']:.1%} > {b['away2']:.0%}")
    if not ex and m['sd'] > b['sd']: out.append(f"luma sd {m['sd']} > {b['sd']}")
    if not ex and m['off'] >= b['band_from'] and m['band'] > b['band']: out.append(f"marks line up ({m['band']}x the average row) > {b['band']}")
    return out

# ---------------------------------------------------------------- which drawings are large surfaces, from the GLBs
# A drawing is a large surface if some piece lays it over a lot of area: walls, ground tiles, roofs, fields, hedges and
# drystone or town walls all do, a barrel's staves or a sign's board never do. Measured from the exported GLBs (every
# primitive's triangle area by the drawing its material samples), so a new wall or ground drawing is caught
# without anyone adding it to a list. Style drawings (d32/style) aren't embedded in GLBs: they stay in LARGE.
LARGE_FAMILIES = ('houses', 'lines', 'ground')   # walls, roofs, ground and fields; props, attachments, vegetation and landmarks are objects
LARGE_AREA = 4.0   # square units of one drawing on one piece: a 2 x 2 wall face, a 2.5 x 2.5 ground tile at 64%

def _glb(path):
    with open(path, 'rb') as f:
        f.read(12); clen, _ = struct.unpack('<II', f.read(8)); doc = json.loads(f.read(clen))
        try: blen, _ = struct.unpack('<II', f.read(8)); binc = f.read(blen)
        except struct.error: binc = b''
    return doc, binc

def _acc(doc, binc, i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; fmt = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}[a['componentType']]
    return struct.unpack_from('<' + fmt * (a['count'] * n), binc, off)

def drawing_areas(export=None):
    """{drawing path (relative to textures/, no .png): (largest area on one piece, that piece)} from export/*/*.glb."""
    export = export or os.path.join(ROOT, 'export'); tex = os.path.join(ROOT, 'textures')
    by_name = {}
    for d in all_drawings():
        rel = os.path.relpath(d, tex)[:-4]; by_name.setdefault(os.path.basename(rel), []).append(rel)
    best = {}
    for fam in sorted(os.listdir(export)):
        fd = os.path.join(export, fam)
        if not os.path.isdir(fd) or fam not in LARGE_FAMILIES: continue
        for f in sorted(os.listdir(fd)):
            if not f.endswith('.glb'): continue
            doc, binc = _glb(os.path.join(fd, f)); area = collections.Counter()
            for m in doc.get('meshes', []):
                for pr in m['primitives']:
                    mat = doc['materials'][pr['material']] if 'material' in pr else {}
                    t = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
                    if t is None: continue
                    img = doc['images'][doc['textures'][t['index']]['source']]
                    name = os.path.splitext(os.path.basename(img.get('name') or img.get('uri') or ''))[0]
                    cands = by_name.get(name, [])
                    rel = next((c for c in cands if c.startswith(fam + '/')), None) or next((c for c in cands if c.startswith('d32/') and '/style/' not in c), None) or (cands[0] if cands else None)
                    if rel is None: continue
                    P = _acc(doc, binc, pr['attributes']['POSITION']); I = _acc(doc, binc, pr['indices']) if 'indices' in pr else range(len(P) // 3)
                    a_ = 0.0
                    for k in range(0, len(I) - 2, 3):
                        a, b, c = (P[3 * I[k + j]:3 * I[k + j] + 3] for j in range(3))
                        u = [b[q] - a[q] for q in range(3)]; v = [c[q] - a[q] for q in range(3)]
                        a_ += 0.5 * math.sqrt((u[1] * v[2] - u[2] * v[1]) ** 2 + (u[2] * v[0] - u[0] * v[2]) ** 2 + (u[0] * v[1] - u[1] * v[0]) ** 2)
                    area[rel] += a_
            for rel, a_ in area.items():
                if a_ > best.get(rel, (0, ''))[0]: best[rel] = (round(a_, 2), f[:-4])
    return best

def is_large(drawing, areas):
    return any(drawing.startswith(p) for p in LARGE) or areas.get(drawing, (0,))[0] >= LARGE_AREA

def over_budget(paths=None):
    """[(drawing, [problems])] for every large-surface drawing over the budget (shared/check_kit.py)."""
    res = []; areas = drawing_areas(); tex = os.path.join(ROOT, 'textures')
    for p in paths or all_drawings():
        j = judge(measure(p), is_large(os.path.relpath(p, tex)[:-4], areas))
        if j: res.append((os.path.relpath(p, os.path.join(ROOT, 'textures'))[:-4], j))
    return res

def all_drawings():
    out = []
    for dp, _, fs in os.walk(os.path.join(ROOT, 'textures')):
        for f in sorted(fs):
            if f.endswith('.png'): out.append(os.path.join(dp, f))
    return sorted(out)

if __name__ == '__main__':
    args = sys.argv[1:]; js = None
    if '--json' in args: js = args[args.index('--json') + 1]; args = [a for a in args if a not in ('--json', js)]
    paths = args or all_drawings()
    ms = [measure(p) for p in paths]; areas = drawing_areas()
    if js: json.dump(ms, open(js, 'w'), indent=1)
    print(f"{'drawing':38} {'ramp':7} body  off  up   down away2  span    sd  mean band strip  budget")
    for m in sorted(ms, key=lambda m: -m['off']):
        j = judge(m, is_large(m['drawing'], areas))
        print(f"{m['drawing']:38} {m['ramp']:7} {m['body']}  {m['off']:.0%} {m['up']:4.0%} {m['down']:4.0%} {m['away2']:4.0%}  {str(m['span']):7} {m['sd']:5} {m['mean']:4} {m['band']:4} {m['strip'] if m['strip'] is not None else '':5}  "
              + ('' if j is None else 'ok' if not j else 'OVER: ' + '; '.join(j)))
