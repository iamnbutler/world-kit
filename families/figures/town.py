"""Town life the rig48 set doesn't have: work loops with a tool (sweep, hammer, carry, sell) and a wave, keyed in rig48's
pose language from each look's own stance and solved on its own body, plus the tools they hold.

A clip that needs a tool says so in its meta, `holds: {socket: piece}`: while it plays, hide the figure's own items on
those sockets and hang the tool there (figure_item_town_<tool>, built in the socket's frame like every item).

Positions below are authored for the reference adult (shoulders at about 22.8 units) and scaled by the look's height, so
a kid sweeps with its own short arms."""
import math
import rig
from rig import add, sub, mul, norm, dot, length, DEG
from kit import Mesh, tube, ellip, entry

FPS = 30
TOOLS = {'sweep': {'socket_main': 'figure_item_town_broom'}, 'hammer': {'socket_main': 'figure_item_town_hammer'},
         'carry': {'socket_main': 'figure_item_town_crate'}, 'carry_idle': {'socket_main': 'figure_item_town_crate'},
         'sell': {'socket_off': 'figure_item_town_basket'}}
LOOP = {'sweep', 'hammer', 'carry', 'carry_idle', 'sell'}
BROOM = 19.0   # grip to the middle of the bristles

def _scale(B):
    return (B['hip'] + B['waist'] + B['chest']) / (rig.ADULT['hip'] + rig.ADULT['waist'] + rig.ADULT['chest'])

def _sm(u): return u * u * (3 - 2 * u)

def _keyed(keys):
    """samples from (seconds, pose) keys, eased between them (clips.keyed, kept here so this module stands alone)"""
    from clips import lerp_pose
    T = keys[-1][0]; n = max(1, round(T * FPS)); out = []
    for i in range(n + 1):
        t = i / FPS; j = 0
        while j < len(keys) - 2 and keys[j + 1][0] <= t: j += 1
        (t0, a), (t1, b) = keys[j], keys[j + 1]
        out.append(lerp_pose(a, b, _sm(max(0.0, min(1.0, (t - t0) / ((t1 - t0) or 1))))))
    return out

def clips(B, idle0, walk):
    """the town clips for body B, from its idle's first pose and its walk -> {name: clip} (clips.py's clip shape)"""
    K = _scale(B); D = DEG
    def s(v): return [v[0] * K, v[1] * K, v[2] * K]
    lean0 = idle0.get('chestLean', 0)
    base = dict(idle0, sec=[0, 0, 0], twoHand=0, offYaw=0, offTilt=0)
    out = {}

    # sweep: the broom two-handed, the right hand high on the handle and the left lower, the bristles swept across the
    # ground in front from the right to the left and back, the chest turning with each stroke and the head down
    T = 1.6; sw = []
    for i in range(round(T * FPS) + 1):
        u = math.sin(2 * math.pi * i / (T * FPS))
        hR = s([2.4 + 1.4 * u, 17.2, 4.2])
        dx = (-1.0 + 6.0 * u) * K - hR[0]; dy = 0.5 - hR[1]
        dz = math.sqrt(max(1.0, BROOM ** 2 - dx * dx - dy * dy))
        d = norm([dx, dy, dz])
        P = dict(base, handR=hR, wDir=d, wRoll=0.0, twoHand=7.0 * K, chestLean=lean0 + 13 * D, squash=0.8 * K,
                 chestYaw=8 * u * D, hipYaw=3 * u * D, headPitch=-18, headYaw=6 * u, hipRoll=-1.5 * u * D)
        sw.append(P)
    out['sweep'] = {'samples': sw, 'loop': True, 'dur': T, 'beats': {}}

    # hammer: one-handed at a bench, the left hand steadying the piece: up past the shoulder, a hold, the blow (impact),
    # a small rebound, and back up
    bench = s([0.6, 11.6, 9.0])
    up = dict(base, handR=s([4.6, 22.0, 3.2]), wDir=norm([0.15, 0.85, -0.5]), wRoll=0.0, handL=s([-1.6, 12.2, 8.6]),
              chestLean=lean0 + 9 * D, squash=0.6 * K, headPitch=-20, chestYaw=-6 * D, hipYaw=-3 * D)
    top = dict(up, handR=s([4.8, 23.4, 2.2]), wDir=norm([0.15, 0.7, -0.7]), chestLean=lean0 + 6 * D)
    hit_h = s([2.8, 15.4, 7.2])
    hit = dict(up, handR=hit_h, wDir=norm(sub(add(bench, s([0, 1.0, 0])), hit_h)), chestLean=lean0 + 14 * D, squash=0.9 * K,
               chestYaw=-10 * D, headPitch=-24)
    reb = dict(hit, handR=s([3.2, 17.0, 6.4]), wDir=norm([-0.1, 0.1, 1.0]), chestLean=lean0 + 12 * D)
    out['hammer'] = {'samples': _keyed([(0.0, up), (0.26, top), (0.40, hit), (0.50, reb), (0.9, up)]), 'loop': True, 'dur': 0.9,
                     'beats': {'impact': 0.40, 'frames': [0.0, 0.26, 0.40, 0.50]}}

    # carry: a crate held in both hands at the chest, the weight leaning back a little; walking (at the walk's speed) and
    # standing
    def hold(P):
        bob = (P.get('root') or [0, 0, 0])[1]
        return dict(P, handR=s([3.5, 16.4, 5.4]) if not bob else add(s([3.5, 16.4, 5.4]), [0, bob, 0]),
                    handL=s([-3.5, 16.4, 5.4]) if not bob else add(s([-3.5, 16.4, 5.4]), [0, bob, 0]),
                    wDir=[-1.0, 0.0, 0.0], wRoll=0.0, twoHand=0, chestLean=P.get('chestLean', 0) - 3 * D, headPitch=-4,
                    sec=[0, 0, 0])
    out['carry'] = {'samples': [hold(P) for P in walk['samples']], 'loop': True, 'dur': walk['dur'], 'beats': {},
                    'speed': walk['speed'] * 0.9}
    ci = []
    for i in range(round(1.8 * FPS) + 1):
        b = 0.5 - 0.5 * math.cos(2 * math.pi * i / (1.8 * FPS))
        ci.append(hold(dict(base, breath=b, squash=(0.3 + 0.15 * b) * K)))
    out['carry_idle'] = {'samples': ci, 'loop': True, 'dur': 1.8, 'beats': {}}

    # sell: a basket on the left arm, the right hand offering and calling out to one side and then the other
    sb = dict(base, handL=s([-5.2, 14.6, 3.6]), oDir=norm([0.0, -1.0, 0.15]), oRoll=0.0, wDir=norm([0.1, 0.4, 1.0]))
    offer = lambda h, cy, hy, hp: dict(sb, handR=s(h), chestYaw=cy * D, headYaw=hy, headPitch=hp)
    out['sell'] = {'samples': _keyed([(0.0, offer([6.0, 17.6, 7.4], 8, 20, 2)), (0.5, offer([9.0, 24.0, 5.6], 14, 30, 10)),
                                      (0.9, offer([7.4, 19.4, 8.0], 8, 22, 4)), (1.4, offer([1.6, 19.0, 9.6], -10, -18, 2)),
                                      (1.9, offer([2.0, 23.6, 8.4], -14, -26, 10)), (2.4, offer([6.0, 17.6, 7.4], 8, 20, 2))]),
                   'loop': True, 'dur': 2.4, 'beats': {}}

    # wave: the right hand up over the shoulder, three waves, and down (one-shot; loop it for a long goodbye)
    wv = dict(base, wDir=norm([0.0, 1.0, 0.2]), headPitch=4, headYaw=6, chestRoll=-4 * D)
    a = dict(wv, handR=s([7.0, 28.6, 2.6])); b = dict(wv, handR=s([10.0, 27.4, 2.6]))
    out['wave'] = {'samples': _keyed([(0.0, dict(idle0)), (0.25, a), (0.45, b), (0.65, a), (0.85, b), (1.05, a), (1.35, dict(idle0))]),
                   'loop': False, 'dur': 1.35, 'beats': {}}
    for n, c in out.items():
        if n in TOOLS: c['holds'] = TOOLS[n]
    return out

# ---------------------------------------------------------------- the tools (socket-local model units: the grip at the
# origin, the tool along +Y, socket Z across it; see items.py)
W0 = {'socket': 1.0}
X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]

def broom(M):
    wood, band, straw = entry('earth2'), entry('ink1'), entry('straw3')
    tube(M, [0, -2.2, 0], [0, BROOM - 2.0, 0], 0.42, 0.42, wood, W0, ref=Z, sides=6)
    tube(M, [0, BROOM - 2.4, 0], [0, BROOM - 1.4, 0], [0.75, 1.3], [0.85, 1.6], band, W0, ref=Z, sides=6)
    tube(M, [0, BROOM - 1.5, 0], [0, BROOM + 1.8, 0], [0.9, 1.7], [1.1, 2.9], straw, W0, ref=Z, sides=6)
    return {'release': [0, BROOM + 1.8, 0]}

def hammer(M):
    wood, iron = entry('earth2'), entry('stone1')
    tube(M, [0, -1.4, 0], [0, 7.0, 0], 0.45, 0.45, wood, W0, ref=Z, sides=6)
    tube(M, [-2.4, 6.8, 0], [1.8, 6.8, 0], [1.2, 1.2], [1.1, 1.1], iron, W0, ref=Y, sides=4)
    return {'release': [-2.4, 6.8, 0]}

def crate(M):
    wood, slat = entry('earth2'), entry('earth0')
    tube(M, [0, 0.4, 0], [0, 6.6, 0], 3.2, 3.2, wood, W0, ref=Z, sides=4, bands=5,
         matFn=lambda t, al, n: slat if (t < 0.12 or t > 0.88 or abs(t - 0.5) < 0.08) else None)
    return {'release': [0, 3.5, 0]}

def basket(M):
    wicker, dark, bread = entry('straw2'), entry('earth1'), entry('sun2')
    for sx in (-1, 1): tube(M, [0, -0.2, 0], [sx * 2.2, 2.4, 0], 0.32, 0.32, dark, W0, ref=Z, sides=4)
    tube(M, [0, 2.2, 0], [0, 4.9, 0], [2.7, 2.0], [2.2, 1.6], wicker, W0, ref=Z, sides=8, bands=2,
         matFn=lambda t, al, n: dark if t < 0.2 else None)
    ellip(M, [0.6, 2.2, 0], [1.4, 0.8, 1.0], (X, Y, Z), bread, W0, lon=6, lat=4)
    ellip(M, [-1.0, 2.3, 0.2], [1.0, 0.7, 0.9], (X, Y, Z), bread, W0, lon=6, lat=4)
    return {'release': [0, 2.0, 0]}

ITEMS = [('figure_item_town_broom', 'broom', 'socket_main', 'main', broom),
         ('figure_item_town_hammer', 'hammer', 'socket_main', 'main', hammer),
         ('figure_item_town_crate', 'crate', 'socket_main', 'main', crate),
         ('figure_item_town_basket', 'basket', 'socket_off', 'off', basket)]

def items():
    """-> [(piece, item, socket, hand, Mesh)]"""
    out = []
    for name, iid, socket, hand, fn in ITEMS:
        M = Mesh(); M.info = fn(M); out.append((name, iid, socket, hand, M))
    return out
