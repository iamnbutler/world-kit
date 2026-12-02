"""The humanoid skeleton's pose solver: new-game's rig48 skel.mjs joints(), ported line for line, plus the bone frames
the figures family keys its actions with. Pure Python (no bpy), in rig48's own body space and units:
x = the figure's right, y up, z forward (the way it faces); one unit = UNIT world units.

A pose is rig48's: IK targets (feet, hands, the weapon's direction and roll, the off hand's) and hip / chest / head
yaw, lean and roll, a squash, and the whole body's rigid turn and shift (falls). joints(body, pose) solves it; frames()
turns the solved joints into one orthonormal frame per bone (Y along the bone, as Blender's bones run).
"""
import math

def add(a, b): return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
def sub(a, b): return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
def mul(a, k): return [a[0] * k, a[1] * k, a[2] * k]
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def length(a): return math.sqrt(dot(a, a))
def norm(a):
    l = length(a) or 1.0
    return [a[0] / l, a[1] / l, a[2] / l]
def lerp(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(3)]
DEG = math.pi / 180
def rotU(v, a): return [v[0] * math.cos(a) + v[2] * math.sin(a), v[1], -v[0] * math.sin(a) + v[2] * math.cos(a)]   # yaw
def rotF(v, a): return [v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2]]   # roll
def rotR(v, a): return [v[0], v[1] * math.cos(a) - v[2] * math.sin(a), v[1] * math.sin(a) + v[2] * math.cos(a)]   # pitch

# rig48 props.mjs: the reference adult (the Vanguard's body) and the kid, in model units (1.5 px each at 48 px)
ADULT = {'hip': 15.4, 'waist': 2.8, 'chest': 5.8, 'shoulder': 5.1, 'headUp': 4.3, 'hipW': 2.5, 'thigh': 7.3, 'shin': 7.0,
         'foot': 2.5, 'upper': 5.6, 'fore': 5.1, 'ankle': 1.5}
KID = {'hip': 9.4, 'waist': 2.0, 'chest': 3.9, 'shoulder': 3.1, 'headUp': 3.4, 'hipW': 1.6, 'thigh': 4.6, 'shin': 4.4,
       'foot': 1.7, 'upper': 3.5, 'fore': 3.2, 'ankle': 1.0}

BASE = {'root': [0, 0, 0], 'hipYaw': 0, 'hipRoll': 0, 'chestYaw': 0, 'chestLean': 0, 'chestRoll': 0, 'headYaw': 0,
        'headPitch': 0, 'headRoll': 0, 'footL': [-2.6, 0, 0], 'footR': [2.6, 0, 0], 'toeL': 0, 'toeR': 0,
        'footYawL': -10, 'footYawR': 10, 'handL': [-6.5, 15, 0.5], 'handR': [6.5, 15, 0.5], 'breath': 0,
        'sec': [0, 0, 0], 'hair': [0, 0, 0], 'wDir': [0, -1, 0.3], 'wRoll': 0, 'oDir': [0, -1, 0.3], 'oRoll': 0,
        'offYaw': 0, 'offTilt': 0, 'offFace': 0, 'staffAt': 16, 'squash': 0, 'twoHand': 0, 'blink': 0,
        'bodyYaw': 0, 'bodyPitch': 0, 'bodyRoll': 0, 'bodyShift': [0, 0, 0]}

def pose(over=None):
    P = dict(BASE)
    if over: P.update(over)
    return P

def ik(a, t, l1, l2, pole):
    """two-bone IK from a toward t, bending toward pole -> (mid, end, bend) with end clamped to reach; bend is the unit
    direction the joint bends toward, square to a->end (the hinge plane), so frames never flip when the limb is straight."""
    d = sub(t, a); dl = length(d)
    maxL = l1 + l2 - 0.01
    if dl > maxL: t = add(a, mul(d, maxL / dl)); d = sub(t, a); dl = maxL
    dl = max(dl, 1e-6)
    dn = norm(d); cosA = (l1 * l1 + dl * dl - l2 * l2) / (2 * l1 * dl); A = math.acos(max(-1, min(1, cosA)))
    pp = sub(pole, mul(dn, dot(pole, dn)))
    if length(pp) < 1e-4: pp = [0, 1, 0]
    pp = norm(pp)
    return add(a, add(mul(dn, l1 * math.cos(A)), mul(pp, l1 * math.sin(A)))), t, pp

def joints(B, P):
    """rig48 joints(): the posed skeleton in body space (before the body's rigid turn, which frames() applies)."""
    if P.get('twoHand'): P = dict(P, handL=add(P['handR'], mul(norm(P['wDir']), P['twoHand'])))   # engine gripPose
    Rt = P['root']
    lean = P['chestLean'] + B.get('hunch', 0) * DEG
    pelvis = add(Rt, [0, B['hip'] - P['squash'], 0])
    pr = rotU(rotF([1, 0, 0], P['hipRoll']), P['hipYaw']); pf = rotU([0, 0, 1], P['hipYaw'])
    cu = rotU(rotR(rotF([0, 1, 0], P['chestRoll']), lean), P['chestYaw'])
    cr = rotU(rotR(rotF([1, 0, 0], P['chestRoll']), lean), P['chestYaw'])
    cf = norm(cross(cr, cu))
    waist = add(pelvis, mul(cu, B['waist']))
    # rig48 lifts the chest one whole pixel per breath; in 3D the breath is a small swell, not a jump
    chestTop = add(add(waist, mul(cu, B['chest'])), [0, P['breath'] * 0.35, 0])
    def sh(s): return add(add(chestTop, mul(cr, s * B['shoulder'])), mul(cu, -B.get('shDrop', 1.2)))
    neck = add(chestTop, mul(cu, 0.6))
    neckDir = norm(add(cu, [0, B.get('neckUp', 1.4), 0]))
    hfl = norm([cf[0], 0, cf[2]])
    head = add(add(neck, mul(neckDir, B['headUp'])), mul(hfl, B.get('headFwd', 0)))
    hfH = rotU(hfl, P['headYaw'] * DEG)
    pitch = -P.get('headPitch', 0) * DEG
    hf = norm(add(mul(hfH, math.cos(pitch)), [0, -math.sin(pitch), 0]))
    hr = norm(cross([0, 1, 0], hf)); hu = cross(hf, hr)
    if P.get('headRoll'):   # rig48 keys a head roll; tip the head's up and right about its forward
        a = P['headRoll'] * DEG
        hu, hr = norm(add(mul(hu, math.cos(a)), mul(hr, -math.sin(a)))), norm(add(mul(hr, math.cos(a)), mul(hu, math.sin(a))))
    def hip(s): return add(pelvis, mul(pr, s * B['hipW']))
    legs = {}
    for s, side in ((-1, 'L'), (1, 'R')):
        foot = P['foot' + side]; ank = B.get('ankle', 1.5)
        ankle = add(foot, [0, ank, 0])
        yaw = P['footYaw' + side] * DEG; fwd = rotU([0, 0, 1], yaw * 0.5 + P['hipYaw'] * 0.6)
        kneePole = norm(add(fwd, [s * B.get('bow', 0.25), 0, 0]))
        knee, end, bend = ik(hip(s), ankle, B['thigh'], B['shin'], kneePole)
        tp = P['toe' + side]
        toe = add(end, add(mul(fwd, B['foot'] * math.cos(tp)), [0, -ank * 0.8 - B['foot'] * math.sin(tp), 0]))
        legs[side] = {'hip': hip(s), 'knee': knee, 'ankle': end, 'toe': toe, 'fwd': fwd, 'bend': bend, 's': s}
    arms = {}
    for s, side in ((-1, 'L'), (1, 'R')):
        Sh = sh(s); hand = P['hand' + side]
        pole = norm(add(add(mul(cr, s * 0.6), mul(cf, -1)), [0, -0.4, 0]))
        elbow, end, bend = ik(Sh, hand, B['upper'], B['fore'], pole)
        arms[side] = {'sh': Sh, 'elbow': elbow, 'hand': end, 'bend': bend, 's': s}
    return {'pelvis': pelvis, 'pr': pr, 'pf': pf, 'cu': cu, 'cr': cr, 'cf': cf, 'waist': waist, 'chestTop': chestTop,
            'neck': neck, 'neckDir': neckDir, 'head': head, 'hf': hf, 'hr': hr, 'hu': hu, 'legs': legs, 'arms': arms}

def across(d, roll):
    """rig48 items.mjs across(): the flat of a blade along d, rolled by roll"""
    f = cross(d, [0, 1, 0])
    if length(f) < 0.2: f = [1, 0, 0]
    f = norm(f); b = norm(cross(d, f))
    return norm(add(mul(f, math.cos(roll)), mul(b, math.sin(roll))))

def shield_normal(P):
    """the heater's face normal (rig48 items.mjs heater, without A's turn-to-camera cheat offFace)"""
    return norm(rotU(rotR([0, 0, 1], P['offTilt'] * DEG), P['offYaw'] * DEG))

def _frame(y, z_hint):
    """an orthonormal frame with Y along y and Z as near z_hint as it can be: (x, y, z), right-handed in rig space"""
    y = norm(y); z = sub(z_hint, mul(y, dot(z_hint, y)))
    if length(z) < 1e-5: z = sub([0, 0, 1], mul(y, y[2])) if abs(y[2]) < 0.9 else sub([0, 1, 0], mul(y, y[1]))
    z = norm(z); x = cross(y, z)
    return x, y, z

# the skeleton: bone -> (parent, head joint, tail joint); every humanoid figure shares these names (docs/figures.md)
BONES = [
    ('root', None), ('hips', 'root'), ('spine', 'hips'), ('chest', 'spine'), ('neck', 'chest'), ('head', 'neck'),
    ('upperarm_l', 'chest'), ('forearm_l', 'upperarm_l'), ('hand_l', 'forearm_l'),
    ('upperarm_r', 'chest'), ('forearm_r', 'upperarm_r'), ('hand_r', 'forearm_r'),
    ('thigh_l', 'hips'), ('shin_l', 'thigh_l'), ('foot_l', 'shin_l'),
    ('thigh_r', 'hips'), ('shin_r', 'thigh_r'), ('foot_r', 'shin_r'),
    # sockets (no skin): items and gear hang here
    ('socket_main', 'hand_r'), ('socket_off', 'hand_l'), ('socket_shield', 'forearm_l'), ('socket_head', 'head'),
    ('socket_back', 'chest'), ('socket_hip_l', 'hips'), ('socket_hip_r', 'hips'),
    # motion helpers (appended, so every joint before them keeps its index): rig48's secondary lag and the bow's draw
    ('cloth', 'hips'), ('hair', 'head'), ('socket_nock', 'hand_l'),
]
PARENT = dict(BONES)
SOCKETS = [b for b, _ in BONES if b.startswith('socket_')]
HELPERS = ['cloth', 'hair']   # no skin of their own: parts lean on them for lag

def frames(B, P):
    """Solve P on body B -> {bone: (head, tail, (x, y, z))} in rig space, the body's rigid turn and shift applied.
    head/tail are points; (x, y, z) the bone's axes (y along it). Bones point along their limb; the trunk and head
    bones carry the chest and head frames, so a yaw or lean in the pose is a rotation of that bone."""
    J = joints(B, P)
    F = {}
    # root: on the ground under the figure, Y forward, Z up; the body's rigid turn and shift are its motion
    x, y, z = _frame([0, 0, 1], [0, 1, 0]); F['root'] = ([0, 0, 0], [0, 0, 3.0], (x, y, z))
    pu = cross(J['pf'], J['pr'])   # the hip frame's up
    x, y, z = _frame(pu, J['pf']); F['hips'] = (J['pelvis'], add(J['pelvis'], mul(y, 2.0)), (x, y, z))
    x, y, z = _frame(J['cu'], J['cf']); F['spine'] = (J['pelvis'], J['waist'], (x, y, z))
    F['chest'] = (J['waist'], J['chestTop'], (x, y, z))
    x, y, z = _frame(J['neckDir'], J['cf']); F['neck'] = (J['neck'], J['head'], (x, y, z))
    x, y, z = _frame(J['hu'], J['hf']); F['head'] = (J['head'], add(J['head'], mul(J['hu'], 4.0)), (x, y, z))
    for side, s in (('L', 'l'), ('R', 'r')):
        a = J['arms'][side]
        up = norm(sub(a['elbow'], a['sh'])); lo = norm(sub(a['hand'], a['elbow']))
        dn = norm(sub(a['hand'], a['sh'])); hinge = norm(cross(dn, a['bend']))
        # Z square to the hinge: the side the joint bends away from, so the elbow folds about X
        F['upperarm_' + s] = (a['sh'], a['elbow'], _frame(up, cross(hinge, up)))
        F['forearm_' + s] = (a['elbow'], a['hand'], _frame(lo, cross(hinge, lo)))
        if side == 'R':
            d = norm(P['wDir']); F['hand_r'] = (a['hand'], add(a['hand'], mul(d, 1.6)), _frame(d, across(d, P['wRoll'])))
        else:
            d = norm(P['oDir']); F['hand_l'] = (a['hand'], add(a['hand'], mul(d, 1.6)), _frame(d, across(d, P['oRoll'])))
        g = J['legs'][side]
        up = norm(sub(g['knee'], g['hip'])); lo = norm(sub(g['ankle'], g['knee']))
        dn = norm(sub(g['ankle'], g['hip'])); hinge = norm(cross(dn, g['bend']))
        F['thigh_' + s] = (g['hip'], g['knee'], _frame(up, cross(hinge, up)))
        F['shin_' + s] = (g['knee'], g['ankle'], _frame(lo, cross(hinge, lo)))
        fd = norm(sub(g['toe'], g['ankle'])); F['foot_' + s] = (g['ankle'], g['toe'], _frame(fd, [0, 1, 0]))
    # sockets: main along the weapon (Y) with its flat (Z); off the same for the left hand; the shield on the forearm,
    # Y up the shield's face and Z out of it; head on the crown; back between the shoulder blades; hips at the belt
    h = F['hand_r']; F['socket_main'] = (h[0], add(h[0], mul(h[2][1], 1.0)), h[2])
    h = F['hand_l']; F['socket_off'] = (h[0], add(h[0], mul(h[2][1], 1.0)), h[2])
    a = J['arms']['L']; fa = norm(sub(a['hand'], a['elbow'])); sn = shield_normal(P)
    sx, sy, sz = _frame([0, 1, 0], sn)
    c = add(add(a['hand'], mul(sn, 1.4)), add(mul(fa, -1.0), [0, 0.5, 0]))
    F['socket_shield'] = (c, add(c, mul(sy, 1.0)), (sx, sy, sz))
    hd = F['head']; top = add(J['head'], mul(J['hu'], 3.6)); F['socket_head'] = (top, add(top, mul(J['hu'], 1.0)), hd[2])
    ch = F['chest']; bk = add(J['chestTop'], add(mul(J['cf'], -3.0), mul(J['cu'], -2.5)))
    F['socket_back'] = (bk, add(bk, mul(J['cu'], 1.0)), ch[2])
    for s, sg in (('l', -1), ('r', 1)):
        p = add(J['waist'], add(mul(J['cr'], sg * 3.6), mul(J['cu'], -0.6)))
        F['socket_hip_' + s] = (p, add(p, [0, -1.0, 0]), _frame([0, -1, 0], J['cf']))
    # cloth: the hips' frame moved by rig48's secondary lag P.sec (hems, panels, tails take part of it); hair: the head's
    # moved by P.hair (crests, feathers, hood tips); socket_nock: where the bow's string is pulled to, from the bow hand
    # (rest) to the drawing hand by P.draw
    hx = F['hips']; sec = P.get('sec') or [0, 0, 0]
    F['cloth'] = (add(hx[0], sec), add(hx[1], sec), hx[2])
    hd = F['head']; hr_ = P.get('hair') or [0, 0, 0]
    F['hair'] = (add(hd[0], hr_), add(hd[1], hr_), hd[2])
    dr = P.get('draw') or 0; nk = lerp(J['arms']['L']['hand'], J['arms']['R']['hand'], max(0.0, min(1.0, dr)))
    F['socket_nock'] = (nk, add(nk, mul(F['hand_l'][2][1], 1.0)), F['hand_l'][2])
    # the body's rigid turn and shift (falls, knockdowns, lying): rig48 sdf.mjs setBody, about the feet
    yv, pv, rv, T = P.get('bodyYaw', 0), P.get('bodyPitch', 0), P.get('bodyRoll', 0), P.get('bodyShift', [0, 0, 0])
    if yv or pv or rv or any(T):
        def rot(v): return rotU(rotR(rotF(v, rv), pv), yv)
        out = {}
        for b, (hd_, tl, (x, y, z)) in F.items():
            if b == 'root':
                out[b] = (T, add(T, rot(sub(tl, hd_))), (rot(x), rot(y), rot(z)))
            else:
                out[b] = (add(rot(hd_), T), add(rot(tl), T), (rot(x), rot(y), rot(z)))
        F = out
    return F, J
