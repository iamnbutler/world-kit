"""Body builds and the folk generator: many varied townsfolk from a few parameters, so a town of a hundred people doesn't
repeat. Pure Python (no bpy).

Builds. A body is rig48's body parameters (rig.ADULT / rig.KID with a look's own over them). FRAMES are base bodies a
figure starts from (a man, a woman, an elder, a kid); BUILDS scale one: `height` scales the bone lengths (the head keeps
its size), `girth` the shoulders and hips and every garment's radii, so the clothes still fit the body under them.

The generator. Each folk figure takes one of the named townsfolk as its template (its cut of clothes, its stance and its
motion library), then varies it with a seeded draw:
  build     one of BUILDS that suits the template's frame
  dyes      every dyeable colour group of the outfit (the dress and skirt together, the hood, the apron ...) recoloured
            from DYES, a muted town set; leathers and darks mostly stay
  skin      the face and hands one to three steps down the skin ramp
  hair      its colour (HAIR, greys and whites for elders), sometimes another template's cut, and a beard on some men
  headwear  sometimes another template's hat, hood, cap or kerchief, or none
All colours are cells of the figures' palette atlas, so the variety is in the mesh and reads the same through the
pixel pass and at full resolution. The draw is seeded, so the build is the same everywhere."""
import copy, random

FRAMES = {
    'man': {},                                                   # rig.ADULT
    'woman': {'hip': 14.8, 'waist': 2.6, 'chest': 5.4, 'shoulder': 4.5, 'hipW': 2.7, 'thigh': 7.0, 'shin': 6.8,
              'upper': 5.3, 'fore': 4.8, 'foot': 2.3, 'headUp': 4.1},
    'elder': {'hip': 14.4, 'waist': 2.7, 'chest': 5.6, 'shoulder': 4.4, 'headUp': 3.6, 'headFwd': 0.6, 'hipW': 2.2,
              'thigh': 6.9, 'shin': 6.8, 'foot': 2.2, 'upper': 5.0, 'fore': 4.6, 'hunch': 18, 'neckUp': 0.9, 'ankle': 1.3},
    'kid': 'KID',                                                # rig.KID
}
BUILDS = {
    'average': {'height': 1.0, 'girth': 1.0},
    'tall': {'height': 1.07, 'girth': 0.97},
    'short': {'height': 0.93, 'girth': 1.0},
    'stout': {'height': 0.96, 'girth': 1.18},
    'thin': {'height': 1.03, 'girth': 0.85},
    'broad': {'height': 1.02, 'girth': 1.1, 'shoulder': 1.1},
}
LENGTHS = ('hip', 'waist', 'chest', 'thigh', 'shin', 'upper', 'fore', 'foot', 'ankle')

def frame(name):
    """a base body by frame name"""
    import rig
    f = FRAMES[name]
    return dict(rig.KID) if f == 'KID' else dict(rig.ADULT, **f)

def body(B, build):
    """body B in a build (a BUILDS name or {height, girth, shoulder?})"""
    b = BUILDS[build] if isinstance(build, str) else build
    h, g = b.get('height', 1.0), b.get('girth', 1.0)
    out = dict(B)
    for k in LENGTHS:
        if k in out: out[k] = round(out[k] * h, 3)
    out['shoulder'] = round(out['shoulder'] * g ** 0.5 * b.get('shoulder', 1.0), 3)
    out['hipW'] = round(out['hipW'] * g ** 0.7, 3)
    return out

# garment fields that are radii or girths, per kit (the rest are positions along the body, which follow its joints)
def _xs(v, g, n=None):
    if isinstance(v, (int, float)): return round(v * g, 3)
    if isinstance(v, list): return [(_xs(x, g) if (n is None or i < n) else x) for i, x in enumerate(v)]
    return v
RADII = {
    'trunk': {'r': None}, 'hips': {'r': None},
    'arms': {'upper': None, 'fore': None, 'elbowR': None, 'wristR': None},
    'legs': {'thigh': None, 'shin': None, 'kneeR': None},
    'robe': {'top': 2, 'bot': 2}, 'skirt': {'top': 2, 'bot': 2}, 'cowl': {'top': 2, 'bot': 2},
    'panel': {'w': None},
}
def fit(piece, g, h):
    """a garment piece refitted to a body g times as wide and h times as tall"""
    p = copy.deepcopy(piece); spec = RADII.get(p['kit'], {})
    for k, n in spec.items():
        if k in p: p[k] = _xs(p[k], g, n)
    for sub in ('belt', 'bell', 'cuff'):
        if isinstance(p.get(sub), dict) and 'r' in p[sub]: p[sub]['r'] = _xs(p[sub]['r'], g)
    if p['kit'] == 'legs' and isinstance(p.get('boot'), dict): p['boot']['r'] = _xs(p['boot']['r'], g ** 0.6)
    if p['kit'] == 'panel' and 'at' in p: p['at'] = [round(p['at'][0] * g, 3)] + p['at'][1:]
    if p['kit'] == 'robe':
        if 'hemY' in p: p['hemY'] = round(p['hemY'] * h, 3)
        if 'spread' in p: p['spread'] = [[round(s[0] * g, 3)] + s[1:] for s in p['spread']]
    if p['kit'] == 'skirt' and 'bot' in p and len(p['bot']) > 2: p['bot'][2] = round(p['bot'][2] * h, 3)
    return p

# ---------------------------------------------------------------- the generator
# templates by frame: (look, weight); the guard, the priest and the crier wear uniforms that are their identity
TEMPLATES = {
    'man': [('carter', 2), ('courier', 2), ('dockworker', 2), ('merchant', 2), ('villager', 3), ('sailor', 2), ('traveler', 2),
            ('potboy', 2)],
    'woman': [('baker', 3), ('farmwife', 3), ('mother', 2), ('nurse', 3)],
    'elder': [('granny', 2), ('pedlar', 2), ('pilgrim', 2), ('elder', 2), ('hermit', 2), ('ropemaker', 2), ('veteran', 2)],
    'kid': [('kid', 3), ('mudlark', 3), ('farmgirl', 3)],
}
SEX = {'granny': 'f', 'pedlar': 'f', 'pilgrim': 'f', 'farmgirl': 'f', 'baker': 'f', 'farmwife': 'f', 'mother': 'f', 'nurse': 'f'}
BUILD_FOR = {'man': [('average', 4), ('tall', 2), ('short', 2), ('stout', 3), ('thin', 2), ('broad', 2)],
             'woman': [('average', 5), ('tall', 2), ('short', 2), ('stout', 2), ('thin', 2)],
             'elder': [('average', 4), ('thin', 3), ('short', 2), ('stout', 2)],
             'kid': [('average', 4), ('short', 2), ('tall', 2)]}
# a muted town: the kit ramps a dyer could get (each used at the outfit's own steps)
DYES = ['red', 'blue', 'cloth', 'woad', 'sage', 'rose', 'ochre', 'terra', 'clay', 'heath', 'straw', 'purple', 'shallows', 'grass', 'roof']
NEUTRAL = ['earth', 'clay', 'terra', 'ink', 'stone', 'sand']          # what a leather or a dark wool can become
DYEABLE = {'moss', 'ember', 'tide', 'sun', 'hex', 'flame', 'stone', 'earth'}
HAIR = {'black': ['ink0', 'ink1', 'ink1', 'earth0'], 'dark': ['ink1', 'earth0', 'earth0', 'earth1'],
        'brown': ['ink1', 'earth0', 'earth1', 'earth2'], 'fair': ['earth1', 'sun0', 'sun1', 'sun2'],
        'red': ['earth0', 'ember1', 'ember2', 'ember3'], 'grey': ['stone1', 'stone2', 'stone3', 'stone4'],
        'white': ['stone3', 'stone4', 'bone', 'bone']}
HAIR_FOR = {'man': [('black', 3), ('dark', 3), ('brown', 4), ('fair', 2), ('red', 1), ('grey', 1)],
            'woman': [('black', 3), ('dark', 3), ('brown', 4), ('fair', 2), ('red', 2)],
            'elder': [('grey', 4), ('white', 4), ('dark', 1)],
            'kid': [('black', 2), ('dark', 2), ('brown', 3), ('fair', 3), ('red', 2)]}
SKIN_DROP = [(0, 4), (1, 3), (2, 2), (3, 2)]
COUNT = 64
SEED = 1871

def _pick(rnd, opts):
    tot = sum(w for _, w in opts); x = rnd.uniform(0, tot)
    for v, w in opts:
        x -= w
        if x <= 0: return v
    return opts[-1][0]

def _split(name):
    i = len(name)
    while i and name[i - 1].isdigit(): i -= 1
    return name[:i], name[i:]

def _dominant(ramp):
    heads = [_split(x)[0] for x in ramp]
    return max(sorted(set(heads)), key=heads.count)   # sorted: a tie goes the same way on every run

def _walk_mats(o, rename):
    """rename material references in a garment piece (any string field that names one)"""
    if isinstance(o, dict): return {k: (rename.get(v, v) if isinstance(v, str) and k != 'kit' else _walk_mats(v, rename)) for k, v in o.items()}
    if isinstance(o, list): return [_walk_mats(v, rename) for v in o]
    return o

def _recolour(ramp, src, dst):
    out = []
    for x in ramp:
        h, n = _split(x)
        if h != src: out.append(x); continue
        if dst == 'ink': out.append(f'ink{min(1, int(n or 0))}')
        else: out.append(f'{dst}{n or 0}')
    return out

def _frame_of(t):
    for f, ts in TEMPLATES.items():
        if any(t == n for n, _ in ts): return f

def generate(LOOKS, count=COUNT, seed=SEED):
    """-> [(name, L, template, desc)]: L in the snapshot's look shape ({kind, body, look}); desc says how it was drawn"""
    rnd = random.Random(seed)
    pool = [(t, w) for f in TEMPLATES for t, w in TEMPLATES[f] if t in LOOKS]
    out = []; bag = []
    for i in range(count):
        # a shuffled bag of templates by weight, refilled when empty, so each comes round evenly
        if not bag:
            bag = [x for x, w in pool for _ in range(w)]; rnd.shuffle(bag)
            if out and bag[-1] == out[-1][2]: bag.insert(0, bag.pop())
        t = bag.pop()
        fr = _frame_of(t); T = LOOKS[t]; look = copy.deepcopy(T['look'])
        sex = SEX.get(t, 'm')
        # build
        bn = _pick(rnd, BUILD_FOR[fr]); b = BUILDS[bn]; g, h = b.get('girth', 1.0), b.get('height', 1.0)
        B = body(T['body'], bn)
        # headwear from a template of the same frame and sex (or none), with its own materials
        mats = look['geom']['mats']
        donors = [x for x, _ in TEMPLATES[fr] if x in LOOKS and SEX.get(x, 'm') == sex]
        hw = None
        if rnd.random() < 0.5:
            hw = rnd.choice(donors)
            D = LOOKS[hw]['look']; pieces = D['regions']['head']['medium']['geom']['pieces']
            used = set()
            def collect(o):
                if isinstance(o, dict):
                    for k, v in o.items():
                        if isinstance(v, str) and k != 'kit' and v in D['geom']['mats']: used.add(v)
                        else: collect(v)
                elif isinstance(o, list):
                    for v in o: collect(v)
            collect(pieces)
            ren = {m: 'hw_' + m for m in sorted(used)}
            for m in sorted(used): mats['hw_' + m] = copy.deepcopy(D['geom']['mats'][m])
            new = _walk_mats(copy.deepcopy(pieces), ren)
            for tier in ('light', 'medium', 'heavy'): look['regions']['head'][tier] = {'geom': {'pieces': new}}
        # every garment refitted to the build
        for r in ('torso', 'legs'):
            ps = [fit(p, g, h) for p in look['regions'][r]['medium']['geom']['pieces']]
            for tier in ('light', 'medium', 'heavy'): look['regions'][r][tier] = {'geom': {'pieces': ps}}
        # dyes: one per colour group (materials sharing a ramp change together)
        skip = {'skin', 'hair'}
        groups = {}
        for m, d in mats.items():
            if m in skip or not d.get('ramp'): continue
            groups.setdefault(_dominant(d['ramp']), []).append(m)
        dyes = {}
        for src, ms in sorted(groups.items()):
            if src not in DYEABLE: continue
            if src in ('earth', 'stone'):
                if rnd.random() < 0.6: continue
                dst = rnd.choice([n for n in NEUTRAL if n != src])
            else:
                dst = rnd.choice(DYES)
            dyes[src] = dst
            for m in ms: mats[m] = dict(mats[m], ramp=_recolour(mats[m]['ramp'], src, dst))
        # skin
        drop = _pick(rnd, SKIN_DROP)
        def darker(x):
            h_, n = _split(x)
            return f'skin{max(0, int(n or 0) - drop)}' if h_ == 'skin' else x
        for m, d in mats.items():
            if d.get('ramp') and _dominant(d['ramp']) == 'skin': mats[m] = dict(d, ramp=[darker(x) for x in d['ramp']])
        face = look['face']
        if face.get('cheek'): face['cheek'] = darker(face['cheek'])
        # hair: its colour, sometimes another cut; a beard on some men
        hc = _pick(rnd, HAIR_FOR[fr])
        mats['hair'] = dict(mats.get('hair') or {'id': 'hair'}, ramp=list(HAIR[hc]))
        cut = None
        if rnd.random() < 0.4:
            cands = [x for x in donors if LOOKS[x]['look']['face'].get('hair')]
            if cands:
                cut = rnd.choice(cands); face['hair'] = dict(copy.deepcopy(LOOKS[cut]['look']['face']['hair']), m='hair')
        if face.get('hair'): face['hair']['m'] = 'hair'
        if sex == 'm' and fr != 'kid':
            if face.get('beard'): face['beard'] = dict(face['beard'], m='hair')
            elif rnd.random() < 0.35: face['beard'] = {'m': 'hair', 'full': rnd.random() < 0.6}
        name = f'figure_folk_{i + 1:02d}'
        desc = {'template': t, 'frame': fr, 'build': bn, 'dyes': dyes, 'skin': drop, 'hair': hc}
        if hw: desc['headwear'] = hw
        if cut: desc['cut'] = cut
        out.append((name, {'kind': 'townsfolk', 'body': B, 'look': look, 'clips': T['clips']}, t, desc))
    return out
