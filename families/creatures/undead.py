"""The humanoid undead on the figures family's `humanoid` skeleton: the bestiary's skeletons (rattlebones, bone archer,
shieldbearer, bonecaller, grave knight, the Marrowlord) and the Last Keeper. They are figures in every way a game cares
about (the skeleton, the sockets, the `figure_anims_humanoid` library, figure items), with a bone body instead of a
flesh one, and an `undead_anims` library of their own: a collapse into a bone pile and the reassembly out of it.

Pure Python, no bpy: it uses families/figures' solver (rig.py), part kit (kit.py, garments.py) and exact glTF writer
(gltf.py), so the GLBs are the same bytes on every machine. build.py runs it with Blender's own Python, because the
figures modules and this family's rig.py share a name:

    <python> families/creatures/undead.py OUT_DIR   ->  GLBs in OUT_DIR, their kit.json entries as JSON on stdout
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, '..', 'figures')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared')); sys.path.insert(0, FIG)
import rig
from rig import ADULT, BONES, frames, pose, add, sub, mul, norm, lerp, length, cross
from kit import Mesh, tube, ellip, entry
import garments
from garments import Ctx, one, along, hpt, head_axes, chest_axes
import gltf
import clips as cliplib
from palette import cell_uv

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
HERO = 2.4
def unit_for():
    F, J = frames(ADULT, pose())
    return HERO / (J['head'][1] + 4.1)   # as figures/build.py: the reference adult's bare head tops out at the hero's height
UNIT = unit_for()
PNG = open(os.path.join(ROOT, 'textures', 'figures', 'palette.png'), 'rb').read()
GLOW = ('glow', 0)

def body_of(k):
    return {n: v * k for n, v in ADULT.items()}

# ---------------------------------------------------------------- the bone body
def bones_body(M, J, k=1.0, ribs=3, eyes=GLOW, heart=None, skull=(3.0, 3.3, 3.2)):
    skull = tuple(x * k for x in skull)
    """skull, jaw, neck, spine, ribs, collarbones, pelvis and two-segment limbs: thin, so they never read as the Wraith's
    bulky stitched minions. Bones on the kit's steel ramp (new-game's stone: grey, not white; white is the Lumen's),
    the skull's lit crown a step of bone; flame eyes."""
    B2, B3, B4, GAP = entry('stone2'), entry('stone3'), entry('stone4'), entry('ink1')
    hx, hy, hz = skull; ax = head_axes(J)
    ellip(M, hpt(J, 0, 0.25, 0), [hx, hy, hz], ax, B3, one('head'), lon=9, lat=6)
    ellip(M, hpt(J, 0.4, hy * 0.62, hz * 0.15), [hx * 0.55, hy * 0.35, hz * 0.55], ax, B4, one('head'), lon=6, lat=3)
    for e in (-1, 1):
        ellip(M, hpt(J, e * hx * 0.38, 0.1, hz * 0.8), [0.85 * k, 0.8 * k, 0.6 * k], ax, GAP, one('head'), lon=6, lat=4)
        ellip(M, hpt(J, e * hx * 0.38, 0.1, hz * 0.97), [0.42 * k, 0.42 * k, 0.3 * k], ax, eyes, one('head'), lon=5, lat=3)
    ellip(M, hpt(J, 0, -hy * 0.82, hz * 0.32), [hx * 0.68, hy * 0.32, hz * 0.62], ax, B2, one('head'), lon=7, lat=4)   # the jaw
    tube(M, J['neck'], hpt(J, 0, -hy * 0.6, -hz * 0.2), 0.6 * k, 0.55 * k, B2, one('neck'), ref=J['cf'], sides=5)
    tube(M, add(J['pelvis'], mul(J['cu'], -0.6)), J['chestTop'], 0.75 * k, 0.7 * k, B2, along(J, J['pelvis'], J['chestTop'], 'spine', 'chest', 0.3, 0.7), ref=J['cf'], sides=5)
    mid = lerp(J['waist'], J['chestTop'], 0.55)
    for i in range(ribs):   # rib hoops, open at the back where the spine is
        y = ((i - (ribs - 1) / 2) * (4.2 / max(ribs, 3)) + 0.4) * k
        r = [(3.6 - 0.25 * abs(i - (ribs - 1) / 2)) * k, 0.5 * k, 2.6 * k]
        ellip(M, add(mid, mul(J['cu'], y)), r, chest_axes(J), B3, one('chest'), lon=12, lat=4, cut=lambda pu: abs(pu[1]) < 0.55 and pu[2] > -0.55, shell=0.6)
    if heart:
        ellip(M, add(mid, mul(J['cf'], 0.6 * k)), [1.2 * k, 1.4 * k, 1.0 * k], chest_axes(J), heart, one('chest'), lon=6, lat=4)
    for s in garments.SIDES:   # collarbones, shoulder, elbow and knee knobs
        a = J['arms'][s]; sl = s.lower()
        tube(M, add(J['chestTop'], mul(J['cu'], -0.4 * k)), a['sh'], 0.45 * k, 0.45 * k, B2, one('chest'), ref=J['cf'], sides=4)
        ellip(M, a['sh'], [0.9 * k] * 3, chest_axes(J), B3, one('upperarm_' + sl), lon=6, lat=4)
        tube(M, a['sh'], a['elbow'], 0.55 * k, 0.45 * k, B3, one('upperarm_' + sl), ref=J['cf'], sides=5)
        ellip(M, a['elbow'], [0.65 * k] * 3, chest_axes(J), B2, one('forearm_' + sl), lon=5, lat=3)
        tube(M, a['elbow'], a['hand'], 0.45 * k, 0.4 * k, B3, one('forearm_' + sl), ref=J['cf'], sides=5)
        d = norm(sub(a['hand'], a['elbow']))
        tube(M, a['hand'], add(a['hand'], mul(d, 1.4 * k)), [0.75 * k, 0.35 * k], [0.85 * k, 0.3 * k], B2, one('hand_' + sl), ref=J['cf'], sides=5)
    ellip(M, J['pelvis'], [2.7 * k, 1.3 * k, 1.8 * k], chest_axes(J), B2, one('hips'), lon=8, lat=4)
    for s in garments.SIDES:
        g = J['legs'][s]; sl = s.lower()
        tube(M, g['hip'], g['knee'], 0.65 * k, 0.55 * k, B3, one('thigh_' + sl), ref=J['cf'], sides=5)
        ellip(M, g['knee'], [0.8 * k] * 3, chest_axes(J), B2, one('shin_' + sl), lon=5, lat=3)
        tube(M, g['knee'], g['ankle'], 0.55 * k, 0.45 * k, B3, one('shin_' + sl), ref=J['cf'], sides=5)
        tube(M, g['ankle'], g['toe'], [0.9 * k, 0.5 * k], [1.0 * k, 0.4 * k], B2, one('foot_' + sl), ref=[0, 1, 0], sides=5)

def horns(M, J, c, L=4.0, r=0.8):
    k = L / 4.0
    for e in (-1, 1):
        b = hpt(J, e * 2.6 * k, 1.6 * k, 0.4 * k); m1 = add(b, [e * 0.6 * L, 0.45 * L, -0.1 * L]); t = add(m1, [e * 0.1 * L, 0.5 * L, 0.35 * L])
        tube(M, b, m1, r, r * 0.65, c, one('head'), ref=J['hf'], sides=5); tube(M, m1, t, r * 0.65, 0.12, c, one('head'), ref=J['hf'], sides=5)

def crown(M, J, c, n=4, L=3.0, k=1.0):
    """a crown of bone spikes round the skull"""
    for i in range(n):
        a = math.pi * (i + 0.5) / n - math.pi / 2
        b = hpt(J, 2.4 * k * math.sin(a), 2.6 * k, 2.2 * k * math.cos(a)); t = add(b, [0.5 * k * math.sin(a), L, 0.4 * k * math.cos(a)])
        tube(M, b, t, 0.55 * k, 0.1 * k, c, one('head'), ref=J['hf'], sides=4)
    tube(M, hpt(J, 0, 2.3 * k, 0), hpt(J, 0, 3.0 * k, 0), [3.0 * k, 2.8 * k], [3.1 * k, 2.9 * k], c, one('head'), ref=J['hf'], sides=10)

def rib_pauldrons(M, J, c, k=1.0):
    """the Marrowlord's pauldrons: bigger ribs lashed on as shoulder plates"""
    for s in garments.SIDES:
        a = J['arms'][s]; out = norm(sub(a['sh'], J['chestTop']))
        for i in range(3):
            p0 = add(add(a['sh'], mul(J['cu'], (1.8 - 0.8 * i) * k)), mul(J['cf'], 2.0 * k)); p2 = add(add(a['sh'], mul(J['cu'], (1.6 - 0.8 * i) * k)), mul(J['cf'], -2.0 * k))
            p1 = add(add(a['sh'], mul(out, (2.4 - 0.2 * i) * k)), mul(J['cu'], (1.2 - 0.8 * i) * k))
            tube(M, p0, p1, 0.45 * k, 0.4 * k, c, one('upperarm_' + s.lower()), ref=J['cu'], sides=4)
            tube(M, p1, p2, 0.4 * k, 0.35 * k, c, one('upperarm_' + s.lower()), ref=J['cu'], sides=4)

# ---------------------------------------------------------------- the looks
def look_of(mats, skin='stone3', k=1.0):
    return {'face': {'hx': 3.0 * k, 'hy': 3.3 * k, 'hz': 3.2 * k, 'skin': skin}, 'geom': {'mats': mats}, 'armors': {}, 'regions': {}}

RAG = {'rag': {'ramp': ['ink1', 'earth0', 'earth0', 'earth1']}}
HOOD = {'hood': {'ramp': ['ink1', 'stone0', 'stone1', 'stone1']}}
DARK = {'robe': {'ramp': ['ink1', 'ink1', 'earth0', 'earth0']}, 'hood': {'ramp': ['ink0', 'ink1', 'ink1', 'earth0']}}
STEEL = {'helm': {'ramp': ['stone0', 'stone1', 'stone2', 'stone3']}, 'plate': {'ramp': ['stone0', 'stone1', 'stone1', 'stone2']}}
CLOAK = {'cloak': {'ramp': ['ink0', 'ink1', 'ink1', 'earth0']}}

def rag(front=True, back=True, L=4.6):
    p = []
    if front: p.append({'kit': 'panel', 'at': [1.7, -0.2], 'w': 1.5, 'L': L, 'm': 'rag', 'hemW': 0.3})
    if back: p.append({'kit': 'panel', 'back': True, 'at': [1.6, -0.2], 'w': 1.6, 'L': L * 0.9, 'm': 'rag', 'hemW': 0.3})
    return p

FOES = {
    # id: (k, ribs, mats, pieces, extras, eyes, items, foes, note)
    'undead_rattlebones_a': (1.0, 3, RAG, rag(), None, GLOW, ['undead_item_rustblade_a'], ['rattlebones'], 'reassembles once: play spawn where it fell'),
    'undead_bonearcher_a': (1.0, 3, dict(RAG, **HOOD), rag(back=False) + [{'kit': 'helm', 'm': 'hood', 'grow': [0.7, 0.6, 0.8], 'k': 8, 'shell': 0.15,
                            'mask': {'window': {'x': 0.78, 'y': 0.6, 'z': -0.15}}}, {'kit': 'cowl', 'm': 'hood', 'top': [2.2, 2.0, 0.4], 'bot': [4.2, 3.0, 2.2]}],
                            None, GLOW, ['figure_item_warden_bow'], ['bone-archer'], 'reassembles once'),
    'undead_shieldbearer_a': (1.0, 3, dict(RAG, **STEEL), rag(back=False) + [{'kit': 'helm', 'm': 'helm', 'grow': [0.45, 0.4, 0.45], 'k': 8, 'mask': {'top': 0.1, 'backZ': -0.25, 'nape': -0.55}},
                              {'kit': 'nasal', 'm': 'helm'}], None, GLOW, ['undead_item_rustblade_a', 'undead_item_roundshield_a'], ['shieldbearer'], None),
    'undead_bonecaller_a': (1.0, 3, dict(DARK), [{'kit': 'robe', 'm': 'robe', 'top': [3.2, 2.4, 0.2], 'bot': [4.6, 3.6], 'spread': [[3.6, 0.2], [2.8, 0.1]], 'hemY': 1.2,
                            'folds': [6, 0.6, 0.3, 0.7]}, {'kit': 'helm', 'm': 'hood', 'grow': [0.8, 0.7, 0.9], 'k': 8, 'shell': 0.15, 'mask': {'window': {'x': 0.78, 'y': 0.6, 'z': -0.15}}},
                            {'kit': 'cowl', 'm': 'hood', 'top': [2.3, 2.0, 0.4], 'bot': [4.6, 3.2, 2.6]}], None, entry('moss4'), ['undead_item_skullstaff_a'], ['bonecaller'],
                            'never reassembles; its staff\'s skull eyes are the cast tell'),
    'undead_graveknight_a': (1.15, 3, dict(RAG, **STEEL), rag(front=False) + [{'kit': 'trunk', 'r': [[3.4, 2.5], [4.6, 2.9]], 'm': 'plate', 'k': 8},
                             {'kit': 'pauldrons', 'm': 'plate', 'r': [2.0, 1.6, 2.0], 'k': 6}, {'kit': 'helm', 'm': 'helm', 'grow': [0.5, 0.45, 0.5], 'k': 8,
                             'mask': {'top': 0.15, 'backZ': -0.25, 'nape': -0.7, 'cheeks': {'x': 0.7, 'low': -0.55, 'z': -0.05}}}], 'horns', GLOW,
                             ['undead_item_greatsword_a'], ['grave-knight'], 'elite, 1.15x: motion_scale 1.15; reassembles twice'),
    'undead_marrowlord_a': (2.1, 5, dict(CLOAK, **RAG), rag(front=False) + [{'kit': 'cowl', 'm': 'cloak', 'top': [2.6, 2.2, 0.3], 'bot': [5.0, 3.6, 3.0], 'folds': [5, 0.3]},
                            {'kit': 'panel', 'back': True, 'at': [2.4, 3.0], 'w': 3.0, 'L': 13.0, 'm': 'cloak', 'hemW': 0.8}], 'marrow',
                            GLOW, ['undead_item_femur_a'], ['marrowlord'], 'boss, 2.1x: motion_scale 2.1; at 0 HP plays dead (the collapse), then spawn (the rise) 6 s later'),
    'undead_lastkeeper_a': (1.0, 3, dict(DARK), [{'kit': 'robe', 'm': 'robe', 'top': [3.2, 2.4, 0.2], 'bot': [5.0, 3.8], 'spread': [[3.6, 0.2], [2.8, 0.1]], 'hemY': 0.8,
                            'folds': [7, 0.6, 0.3, 0.8]}, {'kit': 'helm', 'm': 'hood', 'grow': [0.8, 0.7, 0.9], 'k': 8, 'shell': 0.15, 'mask': {'window': {'x': 0.78, 'y': 0.6, 'z': -0.15}}},
                            {'kit': 'cowl', 'm': 'hood', 'top': [2.3, 2.0, 0.4], 'bot': [4.8, 3.4, 3.0]}], None, GLOW, ['undead_item_lamp_a'], ['last-keeper'],
                            'boss: a dead lamp-keeper tending her lamp (Spilled Oil, Lamp Swing)'),
}

SIZED = ('at', 'w', 'L', 'hemW', 'top', 'bot', 'r', 'r0', 'r1', 'spread', 'hemY', 'grow', 'thick')
def scaled(p, k):
    """a garment piece for a body k times the adult's: its lengths and radii k times (sides, folds, masks unchanged)"""
    if k == 1.0: return p
    def sc(v): return [sc(x) for x in v] if isinstance(v, list) else v * k if isinstance(v, (int, float)) else v
    return {n: (sc(v) if n in SIZED else v) for n, v in p.items()}

def figure_mesh(fid):
    k, ribs, mats, pieces, extra, eyes, items, foes, note = FOES[fid]
    B = body_of(k); P = pose(); F, J = frames(B, P)
    M = Mesh(); c = Ctx(look_of(mats, k=k))
    bones_body(M, J, k, ribs=ribs, eyes=eyes, heart=entry('flame1') if extra == 'marrow' else None)
    garments.garment(M, J, P, {'pieces': [scaled(p, k) for p in pieces]}, c)
    if extra == 'horns': horns(M, J, entry('stone1'), L=4.0 * k, r=0.8 * k)
    if extra == 'marrow':
        crown(M, J, entry('stone3'), L=3.0 * k, k=k); rib_pauldrons(M, J, entry('stone3'), k)
    return M, F

# ---------------------------------------------------------------- the undead library
def undead_clips():
    """collapse into a bone pile (dead, and the Marrowlord's collapse) and the reassembly out of it (spawn; rise):
    the bestiary's 1080 ms death (legs first, the skull last) and 890 ms reassembly (the pile rattles, bones fly up,
    a jolt). Rigid bones can't scatter, so the pile is the body folded down onto itself."""
    stand = pose()
    sag = pose({'squash': 5.0, 'chestLean': 25, 'headPitch': 20, 'handL': [-6.0, 9.0, 2.5], 'handR': [6.0, 9.0, 2.5]})
    fold = pose({'squash': 10.5, 'chestLean': 60, 'headPitch': 35, 'headRoll': 15, 'handL': [-6.5, 1.5, 4.5], 'handR': [6.0, 1.5, 5.0],
                 'footL': [-4.0, 0, -0.5], 'footR': [4.2, 0, 0.6], 'footYawL': -40, 'footYawR': 35})
    pile = pose({'squash': 12.0, 'chestLean': 80, 'chestRoll': 12, 'headPitch': 50, 'headRoll': 30, 'handL': [-7.0, 0.8, 5.0], 'handR': [6.5, 0.8, 6.0],
                 'footL': [-4.5, 0, -1.0], 'footR': [4.6, 0, 1.0], 'footYawL': -60, 'footYawR': 55, 'bodyShift': [0, -0.6, 0]})
    rattle = cliplib.nudge(pile, {'chestRoll': -5, 'headRoll': -12})
    dead = cliplib.keyed([(0.0, stand), (0.12, cliplib.nudge(stand, {'headPitch': -15})), (0.4, sag), (0.7, fold), (0.92, pile), (1.0, cliplib.nudge(pile, {'headRoll': 8})), (1.08, pile)])
    spawn = cliplib.keyed([(0.0, pile), (0.2, rattle), (0.29, pile), (0.41, rattle), (0.48, fold), (0.62, sag), (0.74, cliplib.nudge(stand, {'squash': -0.6, 'headPitch': -12})),
                           (0.82, cliplib.nudge(stand, {'squash': 0.8})), (0.89, stand)])
    corpse = cliplib.keyed([(0.0, pile), (0.5, pile)])
    return {'dead': {'samples': dead, 'loop': False, 'dur': 1.08, 'beats': {}},
            'corpse': {'samples': corpse, 'loop': True, 'dur': 0.5, 'beats': {}},
            'spawn': {'samples': spawn, 'loop': False, 'dur': 0.89, 'beats': {}}}

# ---------------------------------------------------------------- the bog folk (living humanoid foes)
# new-game's mire shaman and bog archer (its old HD humanoid generator): a hero look's body and garments, re-dressed in
# the bog's colours (moss skin, grey cloth, leather), so they are figures like the heroes and play their libraries.
DATA = json.load(open(os.path.join(FIG, 'rig48_clips.json')))['looks']
GREY = ['stone0', 'stone1', 'stone1', 'stone2']
BOG_ARCHER = {'skin': ['moss0', 'moss1', 'moss2', 'moss2'], 'hood': GREY, 'shell': GREY, 'band': ['ink1', 'stone0', 'stone0', 'stone0'],
              'sleeve': ['ink1', 'earth0', 'earth1', 'earth1'], 'jerkin': ['stone1', 'stone2', 'stone2', 'stone3'], 'jerkinSide': GREY,
              'breech': ['ink0', 'ink1', 'ink1', 'earth0'], 'trap': ['ink1', 'earth0', 'earth1', 'earth1'], 'scarf': ['earth0', 'earth1', 'earth1', 'earth2']}
MIRE_SHAMAN = {'skin': ['moss0', 'moss1', 'stone2', 'stone2'], 'robe': ['ink1', 'moss0', 'moss1', 'moss1'], 'robeLeg': ['ink1', 'moss0', 'moss1', 'moss2'],
               'hem': ['ink1', 'ink1', 'moss0', 'moss0'], 'sleeve': ['ink1', 'moss0', 'moss1', 'moss1'], 'linen': ['moss0', 'moss1', 'moss2', 'moss2'],
               'crack': ['moss3', 'moss4', 'moss4', 'moss4'], 'stone': ['earth0', 'earth1', 'earth1', 'earth2'], 'felt': ['ink1', 'earth0', 'earth1', 'earth1'],
               'hair': ['ink0', 'ink0', 'ink1', 'ink1']}
FOLK = {
    'bogfolk_archer_a': ('warden', BOG_ARCHER, 'moss3', ['figure_item_warden_bow'], ['bog-archer'], 'ranged (Drawn Shot, Evasive Roll): plays the warden\'s bow clips'),
    'bogfolk_shaman_a': ('invoker', MIRE_SHAMAN, 'flame1', ['undead_item_skullstaff_a'], ['mire-shaman'], 'caster and healer (Mend, Sunlance, Warm Light); an antlered skull mask'),
}

def skull_mask(M, J, f):
    """the mire shaman's mask: a skull over the face, flame eyes, antlers branching up and back, a bead necklace"""
    hx, hy, hz = f['hx'], f['hy'], f['hz']; ax = head_axes(J)
    ellip(M, hpt(J, 0, 0.1, hz * 0.35), [hx * 0.95, hy * 0.95, hz * 0.8], ax, entry('stone3'), one('head'), lon=8, lat=5, cut=lambda pu: pu[2] > -0.1, shell=0.4)
    for e in (-1, 1):
        ellip(M, hpt(J, e * hx * 0.36, 0.2, hz * 1.12), [0.55, 0.5, 0.3], ax, entry('flame1'), one('head'), lon=5, lat=3)
        b = hpt(J, e * hx * 0.7, hy * 0.75, 0.2); m1 = add(b, [e * 2.0, 3.2, -0.8]); t1 = add(m1, [e * 1.6, 2.4, -1.6]); t2 = add(m1, [e * 0.2, 2.2, 1.0])
        for p0, p1, r0 in ((b, m1, 0.45), (m1, t1, 0.35), (m1, t2, 0.3)):
            tube(M, p0, p1, r0, r0 * 0.5, entry('earth3'), one('head'), ref=J['hf'], sides=4)
    for i in range(7):   # bone beads round the neck
        a = math.pi * (i / 6) - math.pi / 2
        c = add(add(J['chestTop'], mul(J['cr'], 2.6 * math.sin(a))), add(mul(J['cf'], 2.0 * math.cos(a) + 0.4), mul(J['cu'], -1.0 - 0.9 * math.cos(a))))
        ellip(M, c, [0.45, 0.45, 0.45], chest_axes(J), entry('bone'), one('chest'), lon=5, lat=3)

def folk_mesh(fid):
    base, mats, eyes, items, foes, note = FOLK[fid]
    L = json.loads(json.dumps(DATA[base])); look = L['look']
    for n, r in mats.items(): look['geom']['mats'].setdefault(n, {})['ramp'] = r
    look['face']['eyes'] = eyes
    if fid == 'bogfolk_shaman_a': look['face'].pop('beard', None)
    B = L['body']; P = pose(); F, J = frames(B, P)
    M = garments.figure(J, P, look, {'head': 'light', 'torso': 'light', 'legs': 'light'}, look['loadout']['armor'])
    if fid == 'bogfolk_shaman_a': skull_mask(M, J, look['face'])
    return M, F, B

def main(out):
    entries = {}
    C = undead_clips()
    F, J = frames(ADULT, pose())
    M, _ = figure_mesh('undead_rattlebones_a')
    acts = {n: [frames(ADULT, P)[0] for P in c['samples']] for n, c in C.items()}
    gltf.write_figure(os.path.join(out, 'undead_anims.glb'), 'undead_anims', M, BONES, F, UNIT, cell_uv, PNG, clips=acts)
    entries['undead_anims'] = {'slot': 'figure_anims', 'look': 'undead', 'skeleton': 'humanoid', 'clips': cliplib.meta(C, UNIT),
                               'note': 'the skeletons\' own clips over figure_anims_humanoid: dead collapses into a bone pile, spawn reassembles out of it'}
    for fid, (k, ribs, mats, pieces, extra, eyes, items, foes, note) in FOES.items():
        M, F = figure_mesh(fid)
        gltf.write_figure(os.path.join(out, fid + '.glb'), fid, M, BONES, F, UNIT, cell_uv, PNG)
        e = {'slot': 'figure', 'kind': 'foe', 'skeleton': 'humanoid', 'clips': ['figure_anims_humanoid', 'undead_anims'], 'items': items, 'foes': foes,
             'tris': sum(len(f) - 2 for f, _ in M.f), 'height': round(HERO * k, 2), 'facing': [0, 0, 1]}
        if k != 1.0: e['motion_scale'] = k
        if note: e['note'] = note
        if any(f in ('marrowlord',) for f in foes): e['rank'] = 'boss'
        if 'last-keeper' in foes: e['rank'] = 'boss'
        if 'grave-knight' in foes: e['rank'] = 'elite'
        entries[fid] = e
    for fid, (base, mats, eyes, items, foes, note) in FOLK.items():
        M, F, B = folk_mesh(fid)
        gltf.write_figure(os.path.join(out, fid + '.glb'), fid, M, BONES, F, UNIT, cell_uv, PNG)
        entries[fid] = {'slot': 'figure', 'kind': 'foe', 'skeleton': 'humanoid', 'look': base, 'clips': ['figure_anims_humanoid', f'figure_anims_{base}'],
                        'items': items, 'foes': foes, 'tris': sum(len(f) - 2 for f, _ in M.f), 'height': HERO, 'facing': [0, 0, 1], 'note': note}
    print(json.dumps(entries))

if __name__ == '__main__':
    main(sys.argv[1])
