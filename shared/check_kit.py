"""Check the exported kit against its conventions. Exit 1 on any failure.

  python3 tools/check_kit.py

Reads the index export/kit.json (python3 shared/merge_meta.py writes it) and every family's
export/<family>/*.glb (the JSON chunk and buffer). Every family is checked by the same rules. Checks, per piece:
- it has a metadata entry, and every metadata entry has a GLB;
- every material is named after a palette ramp ("stone", "stone.001", ...);
- its bounds fit its slot's origin convention (origin at ground: nothing below y=0, nothing
  above the storey; wall pieces have their outer
  face on z=0 with the body behind it, z in [0, 0.30], and nothing proud by more than 0.30;
  pieces stay inside their stated width);
- inserts fit a hole or piece that exists;
- decoration points have a name, a position and a unit facing vector;
- its faces point outward (positive signed volume);
- it has a `layer` (ground / upper / roof / crown / whole); `occludes` is true or absent; a `fade_box` is 6 numbers;
- every `sway` / `loop` spec has a known motion kind (a `flyoff` has its box);
- colourways (from families/<family>/colourways.json): unique names, the first is the piece as built (no
  ramps), every key is one of the piece's materials or a ramp it uses, every target is a palette ramp (not glow);
- kit.json carries a semver kit_version.
And once for the kit (not with a family argument): every large-surface drawing in textures/ is within the quiet budget
(CONVENTIONS.md "Quiet budget", shared/quiet.py; kit 1.4).
"""
import json, os, re, struct, sys, math

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ONLY = sys.argv[1] if len(sys.argv) > 1 else None   # check one family
EXP = os.path.join(ROOT, 'export')
RAMPS = {'ink', 'skin', 'wood', 'red', 'cloth', 'blue', 'purple', 'steel', 'stone', 'dirt', 'grass', 'pine', 'gold', 'bone', 'roof', 'autumn', 'clay', 'terra', 'ochre', 'woad', 'sage', 'rose',
         'glow', 'sand', 'wetsand', 'moss', 'shingle', 'shallows', 'straw', 'heath'}   # glow: the renderer's existing emissive slot (lamp glass, flames), not a new ramp
LEVEL_STEP = 1.2   # one level (CONVENTIONS "Levels"; rig/src/terrain.ts LEVEL_STEP, kit.json levels.step)
LEVEL_SLOTS = {'ground_edge', 'ground_edge_corner', 'ground_step', 'foundation', 'foundation_corner', 'line_footing', 'line_span'}
LAYERS = {'ground', 'upper', 'roof', 'crown', 'whole'}   # kitlib LAYERS (kit 1.3; visibility.md rule 4)
WALL_SLOTS = {'frame', 'frame_addon', 'infill', 'plinth', 'hole', 'wall_slice'}
EPS = 0.002
errors = []
MOTION = {'sway', 'lean', 'flutter', 'flick', 'peck', 'shift', 'hop', 'vane', 'flock', 'flyoff', 'bob', 'pour'}
def fail(piece, msg): errors.append(f'{piece}: {msg}')

def glb_json(path):
    with open(path, 'rb') as f:
        magic, ver, length = struct.unpack('<III', f.read(12))
        if magic != 0x46546C67: raise ValueError('not a GLB')
        clen, ctype = struct.unpack('<II', f.read(8))
        return json.loads(f.read(clen))

def glb_bin(path):
    with open(path, 'rb') as f:
        f.read(12); clen, _ = struct.unpack('<II', f.read(8)); f.read(clen)
        blen, _ = struct.unpack('<II', f.read(8)); return f.read(blen)

def signed_volume(doc, binc):
    """Divergence-theorem volume. Positive when faces point outward; an inside-out part makes
    it drop or go negative (open-ended roof strips still come out positive when right)."""
    def acc(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
        off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        n = {'SCALAR': 1, 'VEC3': 3}[a['type']]; fmt = {5126: 'f', 5123: 'H', 5125: 'I'}[a['componentType']]
        return struct.unpack_from('<' + fmt * (a['count'] * n), binc, off)
    vol = 0.0
    for m in doc.get('meshes', []):
        for p in m['primitives']:
            P = acc(p['attributes']['POSITION']); I = acc(p['indices'])
            for t in range(0, len(I), 3):
                a, b, c = (P[3 * I[t + k]:3 * I[t + k] + 3] for k in range(3))
                vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return vol

def bounds(doc):
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for m in doc.get('meshes', []):
        for p in m['primitives']:
            acc = doc['accessors'][p['attributes']['POSITION']]
            for k in range(3):
                lo[k] = min(lo[k], acc['min'][k]); hi[k] = max(hi[k], acc['max'][k])
    # a skinned piece's joints (and the armature node over them) carry its rest pose; every other node, meshes
    # included, has none (creatures, figures: CONVENTIONS "Skinned pieces")
    rigged = {j for sk in doc.get('skins', []) for j in sk['joints']}
    rigged |= {i for i, n in enumerate(doc.get('nodes', [])) if any(c in rigged for c in n.get('children', [])) and 'mesh' not in n}
    for i, n in enumerate(doc.get('nodes', [])):
        if i in rigged: continue
        if any(abs(v) > EPS for v in n.get('translation', [0, 0, 0])) or 'rotation' in n or 'scale' in n:
            raise ValueError('node has a transform; pieces must export in their own frame')
    return lo, hi

meta = json.load(open(os.path.join(EXP, 'kit.json')))
HG = meta.get('storeys', {}).get('ground', 3.30)   # kit 1.0: the ground storey (3.90 before)
if not re.fullmatch(r'\d+\.\d+\.\d+', str(meta.get('kit_version', ''))): fail('kit.json', 'missing or non-semver kit_version')
pieces = meta.get('pieces', {})
glbs, path = set(), {}
for fam in meta.get('families', {}):
    for f in os.listdir(os.path.join(EXP, fam)):
        if f.endswith('.glb'): glbs.add(f[:-4]); path[f[:-4]] = os.path.join(EXP, fam, f)
for name in sorted(glbs - set(pieces)): fail(name, 'GLB has no metadata entry')
for name in sorted(set(pieces) - glbs): fail(name, 'metadata entry has no GLB')
if ONLY: glbs = {n for n in glbs if pieces.get(n, {}).get('family') == ONLY}
holes = set(meta.get('holes', {}))

for name in sorted(glbs & set(pieces)):
    m = pieces[name]
    try:
        doc = glb_json(path[name])
        lo, hi = bounds(doc)
    except Exception as e:
        fail(name, f'unreadable: {e}'); continue
    vol = signed_volume(doc, glb_bin(path[name]))
    if vol <= 0: fail(name, f'inside-out geometry (signed volume {vol:.3f}); faces must point outward')
    for mat in doc.get('materials', []):
        base = mat.get('name', '').split('.')[0]
        # a figure is one atlas material, `palette` (textures/figures/palette.png: a cell per ramp step; CONVENTIONS "Figures")
        if base not in RAMPS and not (base == 'palette' and m.get('slot', '').startswith('figure')): fail(name, f'material "{mat.get("name")}" is not a palette ramp name')
    slot = m.get('slot', '')
    if not slot: fail(name, 'no slot')
    # origin at ground: wall pieces never go below y=0 or above the storey (HG, caps to HG + 0.08)
    if slot in WALL_SLOTS | {'wall_end', 'corner_outside'}:
        if lo[1] < -EPS: fail(name, f'goes below the ground (y={lo[1]:.3f}); origin must be at ground level')
        if hi[1] > HG + 0.08 + EPS: fail(name, f'rises to y={hi[1]:.3f}, above the {HG:.2f} storey (caps to {HG + 0.08:.2f})')
    if slot in WALL_SLOTS:
        if hi[2] > 0.32 + EPS: fail(name, f'body reaches z={hi[2]:.3f}; wall is 0.30 thick behind the outer face (z=0)')
        if lo[2] < -0.30 - EPS: fail(name, f'proud by {-lo[2]:.3f}; max 0.30 in front of the outer face')
        w = (m.get('size') or [None])[0]
        if w and (lo[0] < -w / 2 - EPS or hi[0] > w / 2 + EPS):
            fail(name, f'x {lo[0]:.3f}..{hi[0]:.3f} is outside its width {w}')
    if slot in ('insert', 'insert_addon'):
        fits = m.get('fits')
        if not fits or (fits not in holes and fits not in pieces): fail(name, f'fits "{fits}", which is no hole or piece')
        if lo[2] < -0.30 - EPS or hi[2] > 0.32 + EPS: fail(name, f'z {lo[2]:.3f}..{hi[2]:.3f} leaves the wall depth')
    for d in m.get('decor', []):
        if not d.get('name') or len(d.get('at', [])) != 3 or len(d.get('facing', [])) != 3:
            fail(name, f'decoration point {d} needs name, at[3], facing[3]'); continue
        if abs(math.hypot(*d['facing']) - 1) > 0.01: fail(name, f'decoration "{d["name"]}" facing is not a unit vector')
    if m.get('layer') not in LAYERS: fail(name, f'layer "{m.get("layer")}" is not one of {sorted(LAYERS)}; the family build\'s layer() sets it')
    for field in ('sway', 'loop'):   # motion specs (rig/src/anim.ts; CONVENTIONS, Motion)
        for sp in (m[field] if isinstance(m.get(field), list) else [m[field]] if field in m else []):
            if sp.get('kind', 'sway') not in MOTION: fail(name, f'{field} kind "{sp.get("kind")}" is not one of {sorted(MOTION)}')
            if sp.get('box') is not None and len(sp['box']) != 6: fail(name, f'{field} box {sp["box"]} needs 6 numbers')
            if sp.get('kind') == 'flyoff' and not sp.get('box'): fail(name, f'{field} flyoff needs a box round its one bird (flock moves the whole piece)')
    if 'occludes' in m and m['occludes'] is not True: fail(name, f'occludes is {m["occludes"]!r}: true or absent')
    fb = m.get('fade_box')
    if fb is not None and (len(fb) != 6 or any(fb[k] > fb[k + 3] for k in range(3))): fail(name, f'fade_box {fb} needs [x0, y0, z0, x1, y1, z1], min before max')
    cws = m.get('colourways')
    if cws is not None:
        mats = {mat.get('name', '') for mat in doc.get('materials', [])}
        names = [c.get('name') for c in cws]
        if len(cws) < 2: fail(name, 'colourways: needs the as-built one and at least one more')
        if len(set(names)) != len(names) or not all(names): fail(name, f'colourways: names must be unique and non-empty ({names})')
        if cws and cws[0].get('ramps'): fail(name, f'colourways: the first ("{names[0]}") is the piece as built, so it has no ramps')
        for c in cws:
            for k, to in (c.get('ramps') or {}).items():
                if k not in mats and k not in {x.split('.')[0] for x in mats}: fail(name, f'colourway "{c.get("name")}": "{k}" is none of its materials ({", ".join(sorted(mats))})')
                if to not in RAMPS or to == 'glow': fail(name, f'colourway "{c.get("name")}": "{to}" is not a palette ramp')
    for lp in m.get('lights', []):
        if len(lp.get('at', [])) != 3: fail(name, f'light point {lp} needs at[3]')
    wr = m.get('water')   # the water a piece carries: a list of regions (CONVENTIONS "Inland water"); a lone surface height is `water_surface`
    if wr is not None:
        if not isinstance(wr, list) or not wr: fail(name, f'water must be a list of regions {{poly, y, ...}}, not {type(wr).__name__} (a surface height is water_surface)')
        else:
            for r in wr:
                poly = r.get('poly') if isinstance(r, dict) else None
                if not poly or len(poly) < 3 or any(len(q) != 2 for q in poly) or not isinstance(r.get('y'), (int, float)):
                    fail(name, 'water: each region needs a poly of 3+ [x, z] points and a y'); continue
                if 'flow' in r and (not isinstance(r['flow'], list) or len(r['flow']) != 2): fail(name, f'water: flow {r["flow"]!r} must be [x, z]')
    if 'water_surface' in m and not isinstance(m['water_surface'], (int, float)): fail(name, f'water_surface {m["water_surface"]!r} must be a number')
    for c in m.get('lawn_cut', []):   # the lawn a land piece replaces with its own turf (CONVENTIONS "Land")
        poly = c.get('poly') or []
        if len(poly) < 3 or any(len(q) != 2 for q in poly) or not isinstance(c.get('y'), (int, float)):
            fail(name, f'lawn_cut needs a poly of 3+ [x, z] points and a y'); continue
        if lo[1] - EPS > c['y'] or c['y'] > hi[1] + 0.3: fail(name, f'lawn_cut at y {c["y"]} is outside the piece ({lo[1]:.2f}..{hi[1]:.2f})')
    # levels (CONVENTIONS "Levels"): a map's levels are 1.20 apart, so a piece that carries the ground from one level
    # to another rises a whole number of them. Rises under a level (kerbs, a dais, a 0.60 slope) stay inside one.
    # Quays stand 1.50 over the ground (1.80 over still water) and are the one named exception.
    r = m.get('rise')
    if m.get('slot') in LEVEL_SLOTS and isinstance(r, (int, float)) and r >= LEVEL_STEP - EPS and not str(m.get('edge', '')).startswith('quay'):
        if abs(r / LEVEL_STEP - round(r / LEVEL_STEP)) > 1e-3: fail(name, f'rise {r} is not a whole number of {LEVEL_STEP} levels')

# slices (kit 1.5; CONVENTIONS "Spanning pieces: slices"): every slice names its set, module and run; a mid
# covers exactly one module; a set has a mid and both ends; an assembly is made of its own set's slices
SLICES = {'l', 'r', 'lr', 'mid', 'key', 'cap_l', 'cap_r'}
sets = {}
for name, m in pieces.items():
    if ONLY and m.get('family') != ONLY: continue
    sl = m.get('slice')
    if sl is None: continue
    if sl not in SLICES: fail(name, f'slice "{sl}" is not one of {sorted(SLICES)}'); continue
    if not m.get('slice_set') or not m.get('module') or m.get('run') is None: fail(name, 'a slice needs slice_set, module and run'); continue
    if sl in ('mid', 'key') and abs(m['run'] - m['module']) > EPS: fail(name, f'a {sl} covers one module ({m["module"]}), not {m["run"]}')
    if sl in ('l', 'r', 'lr') and (m['run'] <= 0 or abs(m['run'] / (m['module'] / 2) - round(m['run'] / (m['module'] / 2))) > 1e-3): fail(name, f'an end covers whole half-modules, not {m["run"]}')
    sets.setdefault(m['slice_set'], set()).add(sl)
for st, parts in sets.items():
    if 'mid' not in parts: fail(st, 'slice set has no mid')
    if not ({'l', 'r'} <= parts or 'lr' in parts or {'cap_l', 'cap_r'} <= parts): fail(st, 'slice set needs an l and an r (or an lr, or two caps)')
for name, m in pieces.items():
    if ONLY and m.get('family') != ONLY: continue
    for a in m.get('assembly', []):
        q = pieces.get(a.get('piece'))
        if not q or q.get('slice_set') != m.get('slice_set'): fail(name, f'assembly piece {a.get("piece")} is not a slice of {m.get("slice_set")}')

# the quiet budget (kit 1.4): large-surface drawings only, whole kit (python3 shared/quiet.py prints the table)
if not ONLY:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from quiet import over_budget
    for d, probs in over_budget():
        fail(f'textures/{d}.png', 'over the quiet budget (CONVENTIONS.md "Quiet budget"): ' + '; '.join(probs))

if errors:
    print('\n'.join('FAIL ' + e for e in errors)); print(f'{len(errors)} problem(s) in {len(glbs)} pieces'); sys.exit(1)
print(f'ok: {len(glbs)} pieces, kit {meta["kit_version"]}')
