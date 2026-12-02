"""The motion library: rig48's clips (the snapshot in rig48_clips.json) plus the ones the 3D game needs that rig48's sprites
didn't (walk, turning on the spot, block, stun, the held corpse), as pose samples at the snapshot's rate (30 a second).
Each clip -> {samples: [pose], loop, dur, beats, speed?, root_motion?}. build.py bakes them into actions."""
import math
import rig
import town

HEROES = ['vanguard', 'lancer', 'warden', 'invoker', 'arcanist', 'mystic', 'lumen', 'bard', 'ebbkeeper']
FOES = ['wraith']
FPS = 30
RENAME = {'x-throw': 'throw', 'x-toss': 'toss'}
LOOP = {'idle', 'run', 'walk', 'channel', 'sit', 'work', 'hire', 'corpse', 'stun', 'talk'} | town.LOOP
# the order a library lists them in (the rest follow)
ORDER = ['idle', 'walk', 'run', 'turn_l', 'turn_r', 'attack', 'cast', 'channel', 'release', 'block', 'hurt', 'stagger', 'stun',
         'knockdown', 'getup', 'dead', 'corpse', 'revive', 'fidget', 'gesture', 'sit', 'work', 'talk', 'startle', 'ponder', 'nod',
         'sweep', 'hammer', 'carry', 'carry_idle', 'sell', 'wave', 'hire', 'pull', 'throw', 'toss']

def _broken(P):
    return any(v is None or (isinstance(v, list) and any(x is None for x in v)) for k, v in P.items() if k != 'lute')

def lerp_pose(a, b, t):
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k, rig.BASE.get(k)), b.get(k, rig.BASE.get(k))
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool): out[k] = x + (y - x) * t
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y): out[k] = [x[i] + (y[i] - x[i]) * t for i in range(len(x))]
        else: out[k] = x if t < 0.5 else y
    return out

def resample(samples, dur, new_dur):
    """the same motion over new_dur seconds"""
    n = max(1, round(new_dur * FPS)); out = []
    for i in range(n + 1):
        u = (i / n) * (len(samples) - 1); j = min(int(u), len(samples) - 2)
        out.append(lerp_pose(samples[j], samples[j + 1], u - j) if len(samples) > 1 else dict(samples[0]))
    return out

def keyed(keys, ease=None):
    """samples from (seconds, pose) keys, eased in and out between them"""
    T = keys[-1][0]; n = max(1, round(T * FPS)); out = []
    for i in range(n + 1):
        t = i / FPS; j = 0
        while j < len(keys) - 2 and keys[j + 1][0] <= t: j += 1
        (t0, a), (t1, b) = keys[j], keys[j + 1]
        u = max(0.0, min(1.0, (t - t0) / ((t1 - t0) or 1))); u = u * u * (3 - 2 * u)
        out.append(lerp_pose(a, b, u))
    return out

def nudge(P, d):
    Q = dict(P)
    for k, v in d.items():
        if isinstance(v, list): Q[k] = [(P.get(k) or [0] * len(v))[i] + v[i] for i in range(len(v))]
        elif isinstance(v, (int, float)): Q[k] = P.get(k, 0) + v
        else: Q[k] = v
    return Q

SEAT = 0.45   # world units: the top of the seat a sitting figure expects under it, 0.25 behind its origin
def seated(P):
    """rig48's sit, made to read from the game camera: the hips down on a seat and back, the thighs level and the knees
    forward, the hands on the knees, a shield set down beside the left leg, the trunk upright. Keeps rig48's breathing."""
    D = rig.DEG; Q = dict(P)
    Q['root'] = [0, 0, -3.4]; Q['squash'] = 7.3 - (P.get('breath') or 0) * 0.2
    Q['footL'] = [-3.3, 0, 4.6]; Q['footR'] = [3.3, 0, 4.9]; Q['footYawL'] = -14; Q['footYawR'] = 12; Q['toeL'] = 0; Q['toeR'] = 0
    Q['hipYaw'] = 0; Q['hipRoll'] = 0; Q['chestLean'] = -3 * D + (P.get('chestLean') or 0) * 0.3; Q['chestYaw'] = P.get('chestYaw', 0) * 0.5
    Q['handL'] = [-3.1, 9.9, 3.6]; Q['handR'] = [3.1, 9.9, 3.9]
    Q['offYaw'] = -80; Q['offTilt'] = 8; Q['offFace'] = 0
    return Q

RUN_SPEED = 6.0   # world units a second: Dawnmere's SimConstants.RunSpeed
def run_cycle(jog, B, speed=RUN_SPEED, T=0.62, duty=0.25):
    """a run at `speed`: each foot is down for duty x T, sweeping back at the ground's speed, then flies forward knee-high;
    both feet are off the ground between contacts. The trunk leans in and bobs (lowest at mid-stance); the arms and the held
    item keep the look's own carry from rig48's run (its hands, weapon and off-hand by phase)."""
    from build_unit import UNIT_OF
    D = rig.DEG; U = UNIT_OF(B)
    S = speed / U * duty * T / 2                     # half the stance sweep, model units
    n = round(T * FPS); out = []
    for i in range(n + 1):
        ph = i / n
        J = jog['samples'][min(len(jog['samples']) - 1, round(ph * (len(jog['samples']) - 1)))]
        P = dict(J)
        for side, off in (('L', 0.0), ('R', 0.5)):
            q = (ph + off) % 1.0
            if q < duty:   # stance: the foot planted, the body passing over it
                f = S - 2 * S * q / duty; u = 0.0; toe = -0.25 if q < 0.15 * duty else (0.5 if q > 0.85 * duty else 0.0)
            else:          # swing: up behind, the knee drives through, reaching forward to land
                w = (q - duty) / (1 - duty); e = w * w * (3 - 2 * w)
                f = -S + 2 * S * e; u = math.sin(math.pi * w) * (5.2 if w < 0.5 else 4.2) + (1.8 * (1 - w) * w * 4 if w < 0.4 else 0)
                toe = 0.7 if w < 0.35 else (-0.2 if w > 0.85 else 0.2)
            x = -2.2 if side == 'L' else 2.2
            P['foot' + side] = [x, u, f]; P['toe' + side] = toe; P['footYaw' + side] = -4 if side == 'L' else 4
        c = math.cos(4 * math.pi * ph - math.pi * duty)   # twice a cycle: low at each mid-stance
        P['root'] = [0, 0.9 * (1 - c) / 2, 0]; P['squash'] = 1.2 + 1.0 * c
        P['chestLean'] = 14 * D; P['headPitch'] = 6
        sw = math.cos(2 * math.pi * (ph - duty / 2))
        P['hipYaw'] = -11 * D * sw; P['chestYaw'] = 9 * D * sw
        P['sec'] = [0, 0.3 * c, -2.4 - 0.6 * c]; P['hair'] = [0, 0.4 * c, -2.0 - 0.5 * c]
        out.append(P)
    return {'samples': out, 'loop': True, 'dur': n / FPS, 'beats': {}, 'speed': 2 * S / (duty * T)}   # model units a second, as every clip's speed (meta() scales it)

def stride_speed(samples, dur):
    """the ground speed (model units a second) at which the planted foot doesn't slide: it travels front to back over half
    the cycle, so the body moves twice that range per cycle"""
    zs = [s.get('footL', rig.BASE['footL'])[2] for s in samples]
    return 2 * (max(zs) - min(zs)) / dur

def clips_for(look_id, L):
    """every clip of one look: its rig48 clips and the derived ones"""
    D = rig.DEG; out = {}
    for name, c in L['clips'].items():
        if '@' in name: continue   # grip variants: the same frames for another grip; one per look here
        n = RENAME.get(name, name)
        samples = [rig.pose(f) for f in c['frames']]
        # a poseAt that reads past its last frame (the kid's wave) gives nulls at the end: those samples are the clip's home
        samples = [samples[0] if _broken(s) else s for s in samples]
        dur = c['total'] / 1000
        beats = {'frames': [s / 1000 for s in c['starts']]}
        if c.get('impact') is not None: beats['impact'] = c['starts'][c['impact']] / 1000
        if n == 'attack': beats['release'] = beats['impact']
        if n == 'release': beats['release'] = c['starts'][1] / 1000 if len(c['starts']) > 1 else 0.0
        if n in ('throw', 'toss') and 'impact' in beats: beats['release'] = beats['impact']
        out[n] = {'samples': samples, 'loop': n in LOOP, 'dur': dur, 'beats': beats}
    if 'sit' in out: out['sit']['samples'] = [seated(P) for P in out['sit']['samples']]
    # rig48's run is a quick march (about 1.4 units a second): it stays as `jog`; `run` is a real run with flight phases
    # for the game's run speed (Dawnmere's sim moves units at 6 a second)
    out['jog'] = out['run']; out['jog']['speed'] = stride_speed(out['jog']['samples'], out['jog']['dur'])
    out['run'] = run_cycle(out['jog'], L['body'])
    run = out['jog']
    if L['kind'] == 'townsfolk':   # townsfolk walk and turn; they don't fight or fall
        derive = ('walk', 'turn')
    else:
        derive = ('walk', 'turn', 'block', 'stun', 'corpse')
    idle0 = out['idle']['samples'][0]
    # walk: rig48's run is a quick march; the walk is the same steps 1.45 times slower, upright, with a smaller bob
    k = 1.45; walk = []
    if 'walk' not in derive: return out
    for s in resample(run['samples'], run['dur'], run['dur'] * k):
        w = dict(s); w['chestLean'] = s.get('chestLean', 0) * 0.35
        w['root'] = [s['root'][0], s['root'][1] * 0.5, s['root'][2]]; w['squash'] = s.get('squash', 0) * 0.5
        walk.append(w)
    out['walk'] = {'samples': walk, 'loop': True, 'dur': run['dur'] * k, 'beats': {}, 'speed': run['speed'] / k}
    # turning on the spot: the body turns a quarter about the feet, stepping the near foot then the far
    for name, sgn in (('turn_l', -1), ('turn_r', 1)):
        lead, trail = ('footL', 'footR') if sgn < 0 else ('footR', 'footL')
        keys = [(0.0, dict(idle0)),
                (0.15, nudge(dict(idle0, bodyYaw=sgn * 35 * D), {lead: [0, 1.4, 0], 'squash': 0.5})),
                (0.3, nudge(dict(idle0, bodyYaw=sgn * 70 * D), {trail: [0, 1.4, 0], 'squash': 0.3})),
                (0.42, dict(idle0, bodyYaw=sgn * 90 * D))]
        out[name] = {'samples': keyed(keys), 'loop': False, 'dur': 0.42, 'beats': {}, 'root_motion': {'yaw': sgn * -90}}
    if L['kind'] == 'townsfolk': out.update(town.clips(L['body'], idle0, out['walk']))
    if 'block' not in derive: return {k2: out[k2] for k2 in sorted(out, key=lambda n: (ORDER.index(n) if n in ORDER else 99, n))}
    # block: the guard up (a shield turned square in front, or the weapon held across), set in 0.12 s and held
    has_shield = any(it['family'] == 'shield' for it in L['look']['items'].values())
    guard = nudge(idle0, {'squash': 0.9, 'chestLean': 5 * D})
    guard.update({'handR': [4.2, 19.5, 5.2], 'wDir': [-0.85, 0.4, 0.35], 'wRoll': 1.2, 'handL': [-2.2, 17.6, 6.2],
                  'offYaw': 0, 'offTilt': 0, 'headPitch': -6})
    if has_shield: guard.update({'handR': [6.6, 13.0, -1.6], 'wDir': [0.35, -0.85, -0.45], 'wRoll': 0.9, 'handL': [-0.8, 17.6, 6.4]})
    out['block'] = {'samples': keyed([(0.0, dict(idle0)), (0.12, guard), (0.6, nudge(guard, {'squash': 0.2}))]), 'loop': False, 'dur': 0.6,
                    'beats': {'impact': 0.12}}
    # stun: dazed, swaying on its feet, the head lolling: a 1.2 s loop
    st = []
    for i in range(36 + 1):
        t = i / FPS; s = math.sin(2 * math.pi * t / 1.2); c2 = math.cos(2 * math.pi * t / 1.2)
        P = nudge(idle0, {'squash': 1.2, 'chestLean': (12 + 2 * c2) * D, 'chestRoll': 5 * s * D, 'hipRoll': -2 * s * D,
                          'handR': [0, -2.2, -1.0], 'handL': [0, -2.0, -1.4], 'root': [0.5 * s, 0, 0]})
        P['headPitch'] = -14 + 4 * c2; P['headRoll'] = 14 * s; P['headYaw'] = 8 * s
        st.append(P)
    out['stun'] = {'samples': st, 'loop': True, 'dur': 1.2, 'beats': {}}
    # the corpse: the fall's last frame, held
    last = out['dead']['samples'][-1]
    out['corpse'] = {'samples': [dict(last), dict(last)], 'loop': True, 'dur': 1 / FPS, 'beats': {}}
    return {k: out[k] for k in sorted(out, key=lambda n: (ORDER.index(n) if n in ORDER else 99, n))}

def humanoid(LOOKS):
    """the shared library every humanoid can play: the Vanguard's clips as the neutral set, and each weapon family's attack
    (attack_<family>) from the look that wields it"""
    base = clips_for('vanguard', LOOKS['vanguard'])
    out = dict(base)
    for look_id in HEROES + FOES:
        L = LOOKS[look_id]; fam = L['look']['items'][L['look']['loadout']['main']]['family']
        cl = clips_for(look_id, L) if look_id != 'vanguard' else base
        out['attack_' + fam] = cl['attack']
    # rig48's Vanguard attack is keyed as its sword's (the axe swings the same chop)
    out['attack_sword'] = out['attack_axe']
    out.update(authored_attacks(base['idle']['samples'][0]))
    out.update(town.clips(LOOKS['vanguard']['body'], base['idle']['samples'][0], base['walk']))
    return {k: out[k] for k in sorted(out, key=lambda n: (ORDER.index(n) if n in ORDER else 99, n))}

def authored_attacks(idle0):
    """the weapon families no rig48 look wields yet, keyed in rig48's pose language on the beat standard (guard, coil,
    strike, impact, follow-through, recover): knife and wand 5 beats, the two-handed hammer 8"""
    D = rig.DEG
    G = dict(idle0, footL=[-2.4, 0, 3.4], footR=[2.6, 0, -2.6], footYawL=-8, footYawR=24, hipYaw=-12 * D, chestYaw=-16 * D,
             chestLean=4 * D, headYaw=10, offYaw=40, sec=[0, 0, 0])
    def clip(ms, impact, poses):
        t, keys = 0, []
        for m, P in zip(ms + [0], poses):
            keys.append((t / 1000, P)); t += m
        T = sum(ms) / 1000
        starts = [sum(ms[:i]) / 1000 for i in range(len(ms))]
        return {'samples': keyed(keys), 'loop': False, 'dur': T, 'beats': {'frames': starts, 'impact': starts[impact], 'release': starts[impact]}}
    out = {}
    # knife: a short coil and a straight thrust, the weight going in with it
    kg = dict(G, handR=[5.0, 17.0, 5.0], wDir=[0.1, 0.2, 1.0], wRoll=1.5, handL=[-4.5, 16.0, 3.0])
    out['attack_knife'] = clip([60, 70, 50, 90, 80], 2, [
        kg,
        dict(kg, handR=[6.2, 17.5, 0.2], chestYaw=8 * D, squash=0.6, root=[0, 0, -0.6]),
        dict(kg, handR=[2.0, 17.0, 11.5], wDir=[-0.1, 0.1, 1.0], chestYaw=-24 * D, chestLean=12 * D, root=[0, 0, 1.6], footL=[-2.4, 0, 5.6], squash=1.0),
        dict(kg, handR=[2.4, 16.6, 11.0], wDir=[-0.1, 0.05, 1.0], chestYaw=-24 * D, chestLean=13 * D, root=[0, 0, 1.7], footL=[-2.4, 0, 5.6], squash=1.1),
        dict(kg, handR=[4.0, 16.8, 7.0], chestLean=7 * D, root=[0, 0, 0.6], footL=[-2.4, 0, 4.4], squash=0.5),
        kg])
    # wand: raise, flick forward (release at the tip), follow through, back
    wg = dict(G, handR=[5.5, 17.0, 4.0], wDir=[0.1, 0.5, 0.85], wRoll=0.2, handL=[-4.6, 15.6, 2.4])
    out['attack_wand'] = clip([70, 90, 50, 100, 90], 2, [
        wg,
        dict(wg, handR=[6.0, 24.0, 1.0], wDir=[0.1, 1.0, -0.2], chestLean=-4 * D, headPitch=6),
        dict(wg, handR=[3.5, 19.0, 9.0], wDir=[-0.1, -0.1, 1.0], chestLean=8 * D, chestYaw=-22 * D, root=[0, 0, 0.8]),
        dict(wg, handR=[2.6, 16.0, 8.0], wDir=[-0.2, -0.5, 0.8], chestLean=9 * D, chestYaw=-24 * D, root=[0, 0, 0.9]),
        dict(wg, handR=[4.5, 16.5, 5.5], chestLean=5 * D),
        wg])
    # hammer, two-handed (the left hand five units down the haft): over the shoulder, a heavy hold, the smash into the ground
    hg = dict(G, handR=[4.5, 16.0, 5.0], wDir=[0.1, 0.7, 0.6], wRoll=0.0, twoHand=-5.0, offYaw=0)
    out['attack_hammer'] = clip([70, 90, 130, 40, 120, 100, 80, 70], 4, [
        hg,
        dict(hg, handR=[3.5, 24.0, 0.5], wDir=[0.1, 0.8, -0.5], chestLean=-5 * D, chestYaw=10 * D, squash=0.5, root=[0, 0, -0.6]),
        dict(hg, handR=[2.0, 27.0, -1.0], wDir=[0.1, 0.55, -0.85], chestLean=-9 * D, chestYaw=16 * D, squash=0.8, root=[0, 0, -1.0], headPitch=4),
        dict(hg, handR=[1.0, 19.0, 9.0], wDir=[0.0, 0.25, 1.0], chestLean=12 * D, chestYaw=-6 * D, squash=1.2, root=[0, 0, 1.4], footL=[-2.4, 0, 6.0]),
        dict(hg, handR=[0.5, 12.5, 10.0], wDir=[0.0, -0.6, 0.8], chestLean=22 * D, chestYaw=-8 * D, squash=2.2, root=[0, 0, 2.0], footL=[-2.4, 0, 6.4]),
        dict(hg, handR=[0.6, 12.0, 10.2], wDir=[0.0, -0.65, 0.76], chestLean=21 * D, chestYaw=-8 * D, squash=2.1, root=[0, 0, 2.0], footL=[-2.4, 0, 6.4]),
        dict(hg, handR=[3.0, 15.0, 7.0], wDir=[0.05, 0.3, 0.95], chestLean=9 * D, squash=1.0, root=[0, 0, 0.9], footL=[-2.4, 0, 4.6]),
        dict(hg, chestLean=5 * D, squash=0.3),
        hg])
    return out

def item_state(samples):
    """what the held items should look like through a clip, from rig48's pose keys (items are rigid, so a state is another
    piece): ribbon 'coil' (figure_item_ebbkeeper_rod_coil) or 'whip'; arrow true while one is nocked (_arrow on socket_main);
    knife false while the Warden's right hand draws or the knife is away; lute 'back' (slung) or 'played'"""
    out = {}
    rb = [s.get('ribbon') for s in samples if s.get('ribbon')]
    if rb: out['ribbon'] = 'coil' if rb.count('coil') * 2 >= len(rb) else 'whip'
    if any('arrow' in s for s in samples): out['arrow'] = any((s.get('arrow', 1) or 0) > 0 and (s.get('draw', 0) or 0) > 0 for s in samples)
    if any('knife' in s for s in samples): out['knife'] = all((s.get('knife', 1) or 0) > 0 and not (s.get('draw', 0) or 0) > 0 for s in samples)
    lt = [s.get('lute') for s in samples if 'lute' in s]
    if lt: out['lute'] = 'back' if lt.count('back') * 2 >= len(lt) else 'played'
    return out

def meta(clips, unit):
    m = {}
    for n, c in clips.items():
        e = {'dur': round(c['dur'], 4), 'loop': c['loop']}
        b = {k: round(v, 4) for k, v in c['beats'].items() if k != 'frames'}
        if b: e['beats'] = b
        if c['beats'].get('frames'): e['frames'] = [round(x, 4) for x in c['beats']['frames']]   # rig48's authored frame starts
        if 'speed' in c: e['speed'] = round(c['speed'] * unit, 4)
        if 'root_motion' in c: e['root_motion'] = c['root_motion']
        if c.get('holds'): e['holds'] = c['holds']
        st = item_state(c['samples'])
        if st: e['items'] = st
        m[n] = e
    return m

def skeleton_meta(unit):
    return {'name': 'humanoid', 'bones': [b for b, _ in rig.BONES if not b.startswith('socket_')],
            'sockets': rig.SOCKETS, 'parents': {b: p for b, p in rig.BONES}, 'unit': round(unit, 6), 'height': 2.4,
            'facing': [0, 0, 1], 'armature': 'rig', 'fps': FPS}
