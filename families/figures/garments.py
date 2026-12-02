"""The base body and rig48's garment kits (geom/kit.mjs), built on the rest pose's joints and skinned to the skeleton.
A look (rig48 look schema: face, regions[head|torso|legs][light|medium|heavy].geom.pieces, geom.mats, armors) is
data; these functions turn it into one Mesh. See kit.py for the primitives."""
import math
from rig import add, sub, mul, dot, cross, length, norm, lerp, rotU, rotR, rotF, DEG
from kit import Mesh, tube, ellip, plate, frustum, entry

SIDES = ('L', 'R')

class Ctx:
    """a look's materials (geom.mats with an armour's colourway over them) -> palette colours"""
    def __init__(self, look, armor=None):
        mats = dict((look.get('geom') or {}).get('mats') or {})
        over = ((look.get('armors') or {}).get(armor) or {}).get('mats') or {}
        for k, v in over.items(): mats[k] = dict(mats.get(k, {}), **v)
        self.mats = mats; self.face = look['face']; self.look = look
    def col(self, name, lift=0):
        if name is None: return None
        m = self.mats.get(name)
        if m is None: raise KeyError(f'no material {name!r}')
        ramp = m['ramp']; i = min(len(ramp) - 1, max(0, len(ramp) // 2 + lift))
        return entry(ramp[i])

def hpt(J, x, y, z): return add(J['head'], add(mul(J['hr'], x), add(mul(J['hu'], y), mul(J['hf'], z))))
def head_axes(J, roll=0, pitch=0):
    hr, hu, hf = J['hr'], J['hu'], J['hf']
    if roll:
        hu, hr = norm(add(mul(hu, math.cos(roll)), mul(hr, -math.sin(roll)))), norm(add(mul(hr, math.cos(roll)), mul(hu, math.sin(roll))))
    if pitch:
        hu, hf = norm(add(mul(hu, math.cos(pitch)), mul(hf, -math.sin(pitch)))), norm(add(mul(hf, math.cos(pitch)), mul(hu, math.sin(pitch))))
    return hr, hu, hf
def chest_axes(J): return J['cr'], J['cu'], J['cf']

def shell_mask(o=None):
    o = o or {}
    top, backZ, nape = o.get('top', 0.2), o.get('backZ', -0.25), o.get('nape', -0.62)
    cheeks, window = o.get('cheeks'), o.get('window')
    if window:
        return lambda pu: not (pu[2] > window.get('z', 0) and abs(pu[0]) < window['x'] and pu[1] < window['y'])
    def f(pu):
        if pu[1] > top: return True
        if pu[2] < backZ: return pu[1] > nape
        if cheeks and pu[1] > cheeks['low'] and abs(pu[0]) > cheeks['x'] and pu[2] < cheeks['z']: return True
        return False
    return f

def tri(x): return 2 * abs(2 * (x / (2 * math.pi) - math.floor(x / (2 * math.pi) + 0.5))) - 1

def sides_of(k, small=False):
    if k and k >= 3: return int(k)
    return 6 if small else 8

# ---------------------------------------------------------------- weights
def one(b): return {b: 1.0}
def blend(a, b, t):
    t = max(0.0, min(1.0, t))
    if t <= 0.001: return {a: 1.0}
    if t >= 0.999: return {b: 1.0}
    return {a: 1 - t, b: t}
def along(J, a, b, ba, bb, lo=0.0, hi=1.0):
    """weights that slide from bone ba at a to bb at b (between lo and hi of the way)"""
    d = sub(b, a); L2 = dot(d, d) or 1
    def w(p):
        t = dot(sub(p, a), d) / L2
        return blend(ba, bb, (t - lo) / max(1e-6, hi - lo))
    return w
def legs_w(J, top_bone='hips'):
    """a skirt's or robe's weights: the waist on the trunk, the hem shared between the legs by side"""
    pr = J['pr']
    def w(p, al, t):
        if t <= 0.01: return {top_bone: 1.0}
        s = math.sin(al)                       # +1 the figure's right, -1 its left
        side_r = max(0.0, s) ** 1.5; side_l = max(0.0, -s) ** 1.5
        leg = 0.55 * t
        wr, wl = leg * (0.5 * (1 - side_l) + 0.5 * side_r), leg * (0.5 * (1 - side_r) + 0.5 * side_l)
        out = {'hips': 1 - wr - wl}
        bl, br = ('shin_l', 'shin_r') if t > 0.75 else ('thigh_l', 'thigh_r')
        if wl > 0.001: out[bl] = wl
        if wr > 0.001: out[br] = wr
        return out
    return w

def lag(w, bone, a):
    """weights w with a share a moved onto a lag bone (cloth: rig48's P.sec; hair: P.hair): the vertex then trails by a
    times the lag, as rig48 offsets that point by lag x P.sec"""
    a = max(0.0, min(0.95, a))
    if a <= 0.001: return w
    out = {k: v * (1 - a) for k, v in w.items()}
    out[bone] = out.get(bone, 0) + a
    return out
def lag_along(base, a0, a1, bone, amt, power=1.0):
    """base weights, with a lag share growing from 0 at a0 to amt at a1 (by projection onto a0 -> a1)"""
    d = sub(a1, a0); L2 = dot(d, d) or 1
    bw = base if callable(base) else (lambda p: base)
    return lambda p: lag(bw(p), bone, amt * max(0.0, min(1.0, dot(sub(p, a0), d) / L2)) ** power)

# ---------------------------------------------------------------- the body (body-owned in rig48: head, face, hair, hands)
def head(M, J, f, c):
    hx, hy, hz = f['hx'], f['hy'], f['hz']; skin = c.col(f['skin'])
    ax = head_axes(J)
    tube(M, J['neck'], hpt(J, 0, -hy * 0.55, -hz * 0.1), f.get('neckR', 1.5), f.get('neckR', 1.4), skin, one('neck'), ref=J['cf'], sides=6)
    ellip(M, J['head'], [hx, hy, hz], ax, skin, one('head'), lon=10, lat=7)
    if f.get('jaw', True) is not False:
        ellip(M, hpt(J, 0, -hy * 0.42, hz * 0.22), [hx * f.get('jawW', 0.78), hy * 0.52, hz * 0.7], ax, skin, one('head'), lon=8, lat=5)
    if f.get('ears', True) is not False:
        for e in (-1, 1): ellip(M, hpt(J, e * hx * 0.93, -hy * 0.12, -hz * 0.05), [0.55, 0.85, 0.6], ax, skin, one('head'), lon=6, lat=4)
    # the face: rig48 stamps it in pixels; here a nose and two eyes, all that reads at the game's zoom
    nose = hpt(J, 0, -hy * 0.18, hz * 0.98)
    ellip(M, nose, [0.45, 0.6, 0.45], ax, skin, one('head'), lon=5, lat=3)
    eye = entry(f.get('eyes', 'ink0')) if isinstance(f.get('eyes', 'ink0'), str) else ('ink', 0)
    for e in (-1, 1):
        ec = hpt(J, e * hx * 0.36, hy * 0.06, hz * 0.92)
        tube(M, add(ec, mul(J['hf'], -0.3)), add(ec, mul(J['hf'], 0.35)), [0.32, 0.5], [0.32, 0.5], eye, one('head'), ref=J['hu'], sides=4)
    if f.get('browC'):
        bc = entry(f['browC'])
        for e in (-1, 1):
            b0 = hpt(J, e * hx * 0.12, hy * 0.34, hz * 0.9); b1 = hpt(J, e * hx * 0.62, hy * 0.3, hz * 0.78)
            tube(M, b0, b1, 0.22, 0.2, bc, one('head'), ref=J['hf'], sides=4)

def hair(M, J, P, f, h, c):
    if not h or h.get('style') == 'none': return
    g = h.get('grow', [0.3, 0.25, 0.3]); at = h.get('at', [0, 0.3, -0.1])
    m = c.col(h['m'])
    ellip(M, hpt(J, *at), [f['hx'] + g[0], f['hy'] + g[1], f['hz'] + g[2]], head_axes(J), m, one('head'),
          lon=max(8, h.get('k', 7) + 1), lat=12, cut=shell_mask(h.get('mask')), shell=0.35)   # rig48 cuts per pixel; fine bands keep the hairline above the eyes
    if h.get('style') == 'long':
        Lh = h.get('len', 1.3); lk = h.get('lock', 0.85)
        top = hpt(J, 0, f['hy'] * 0.1, -f['hz'] * 0.55); bot = hpt(J, 0, -f['hy'] * (1 + Lh), -f['hz'] * 0.75)
        tube(M, top, bot, [f['hx'] + 0.25, f['hz'] * 0.55], [f['hx'] + 0.45, f['hz'] * 0.45], m, lag_along(along(J, top, bot, 'head', 'neck', 0.4, 1.4), top, bot, 'hair', 0.5), ref=J['hf'], sides=8, bands=2)
        for e in (-1, 1):
            t0 = hpt(J, e * f['hx'] * 0.92, f['hy'] * 0.15, f['hz'] * 0.15); t1 = hpt(J, e * (f['hx'] + 0.35), -f['hy'] * (0.8 + Lh * 0.8), -f['hz'] * 0.05)
            tube(M, t0, t1, lk, lk * 0.7, m, one('head'), ref=J['hf'], sides=5)

def beard(M, J, f, b, c):
    if not b: return
    hx, hy, hz = f['hx'], f['hy'], f['hz']; m = c.col(b['m']); ax = head_axes(J)
    if b.get('full', True) is not False:
        ellip(M, hpt(J, 0, -hy * 0.62, hz * 0.32), [hx * 0.74, hy * 0.5, hz * 0.62], ax, m, one('head'), lon=7, lat=5,
              cut=lambda pu: pu[1] < 0.55 and pu[2] > -0.3, shell=0.3)
    if b.get('moustache', True) is not False:
        for e in (-1, 1): ellip(M, hpt(J, e * hx * 0.22, -hy * 0.48, hz * 0.86), [hx * 0.3, 0.55, 0.6], ax, m, one('head'), lon=5, lat=3)

def hands(M, J, c, mat):
    m = c.col(mat)
    for s in SIDES:
        a = J['arms'][s]; d = norm(sub(a['hand'], a['elbow']))
        h = add(a['hand'], mul(d, 0.35))
        bone = 'hand_' + s.lower()
        tube(M, add(a['hand'], mul(d, -0.3)), add(h, mul(d, 0.8)), [0.85, 0.75], [0.95, 0.7], m, one(bone), ref=J['cf'], sides=6)

# ---------------------------------------------------------------- garment kits
def k_legs(M, J, P, L, c):
    for s in SIDES:
        g = J['legs'][s]; sl = s.lower(); k = L.get('k', 0)
        if L.get('thigh'): tube(M, g['hip'], g['knee'], L['thigh'][0], L['thigh'][1], c.col(L['mThigh']), one('thigh_' + sl), ref=g['fwd'], sides=sides_of(k))
        if L.get('mKnee'):
            kr = L['kneeR']; ellip(M, g['knee'], [kr, kr * 0.9, kr], (J['pr'], [0, 1, 0], g['fwd']), c.col(L['mKnee']), one('shin_' + sl), lon=sides_of(k), lat=5)
        elif L.get('thigh'):
            r = L['thigh'][1] * 0.95; ellip(M, g['knee'], [r, r, r], (J['pr'], [0, 1, 0], g['fwd']), c.col(L['mThigh']), one('shin_' + sl), lon=sides_of(k), lat=4)
        bt = (L.get('boot') or {}).get('top', 1); kneeTo = lerp(g['knee'], g['ankle'], bt)
        if bt > 0 and L.get('shin'):
            r1 = L['shin'][0] + (L['shin'][1] - L['shin'][0]) * bt
            tube(M, g['knee'], kneeTo, L['shin'][0], r1, c.col(L['mShin']), one('shin_' + sl), ref=g['fwd'], sides=sides_of(k))
        if L.get('boot'):
            B = L['boot']
            tube(M, kneeTo, g['ankle'], B['r'][0], B['r'][1], c.col(B['m']), one('shin_' + sl), ref=g['fwd'], sides=sides_of(B.get('k', 0)))
            if B.get('cuff'):
                dd = norm(sub(g['ankle'], kneeTo))
                tube(M, add(kneeTo, mul(dd, -0.2)), add(kneeTo, mul(dd, 0.7)), B['r'][0] + 0.25, B['r'][0] + 0.2, c.col(B['cuff']), one('shin_' + sl), ref=g['fwd'])
        if L.get('foot'):
            F = L['foot']; tube(M, g['ankle'], g['toe'], F['r'][0], F['r'][1], c.col(F['m']), one('foot_' + sl), ref=[0, 1, 0], sides=4, phase=0.0)

def k_hips(M, J, P, T, c):
    a = add(J['pelvis'], mul(J['cu'], -T.get('drop', 1.6))); b = J['waist']
    tube(M, a, b, T['r'][0], T['r'][1], c.col(T['m']), along(J, a, b, 'hips', 'spine', 0.3, 1.0), ref=J['pf'], sides=sides_of(T.get('k', 0)), bands=2)

def k_trunk(M, J, P, T, c):
    m = c.col(T['m']); fr = T.get('front'); bd = T.get('bands'); sp = T.get('split')
    cf, cr = J['cf'], J['cr']
    def mf(t, al, n):
        if fr:
            dd = abs(dot(n, cf)) if fr.get('back') else dot(n, cf)
            if dd > fr.get('dot', 0.42) and abs(dot(n, cr)) < fr.get('side', 0.82) and t < fr.get('below', 0.88): return c.col(fr['m'])
        if bd and any(a <= t < b for a, b in bd['at']): return c.col(bd['m'])
        if sp and dot(n, cr) * (1 if sp['side'] == 'R' else -1) > 0: return c.col(sp['m'])
        return None
    k = T.get('k', 0)
    tube(M, J['waist'], J['chestTop'], T['r'][0], T['r'][1], m, one('chest'), ref=cf, sides=sides_of(k), bands=8 if (fr or bd) else 2,
         matFn=mf if (fr or bd or sp) else None)
    top = c.col(T.get('mTop')) or m
    sgn = 1 if (sp or {}).get('side') == 'R' else -1
    ellip(M, add(J['chestTop'], mul(J['cu'], -0.6)), [T['r'][1][0] * 0.98, 1.6, T['r'][1][1] * 0.95], chest_axes(J), top, one('chest'),
          lon=sides_of(k), lat=4, matFn=(lambda pu: c.col(sp['m']) if pu[0] * sgn > 0 else m) if (sp and not T.get('mTop')) else None)
    if T.get('belt'):
        B = T['belt']
        tube(M, add(J['waist'], mul(J['cu'], -0.45)), add(J['waist'], mul(J['cu'], 0.45)), B['r'], B['r'], c.col(B['m']), one('spine'), ref=cf, sides=sides_of(k))

def k_panel(M, J, P, o, c):
    back = o.get('back'); fwd = mul(J['cf'], -1) if back else J['cf']
    at = o.get('at') or [2.6, -0.4]
    top = add(add(J['waist'], mul(fwd, at[0])), mul(J['cu'], at[1]))
    hang = [0, -1, 0]; m = c.col(o['m']); trim = c.col(o.get('trim')); w, L, hemW = o['w'], o['L'], o.get('hemW', 0)
    sr = mul(J['cr'], -1) if back else J['cr']
    def fn(x, y):
        t = (L / 2 - y) / L; ww = w + hemW * t
        if abs(x) > ww or t < 0 or t > 1: return None
        return trim if (trim and t > 0.84) else m
    plate(M, add(top, mul(hang, L / 2)), sr, mul(hang, -1), fwd, w + hemW + 0.3, L / 2, fn, m,
          lag_along(one('hips'), top, add(top, mul(hang, L)), 'cloth', o.get('lag', 0.12) * L * 0.8), thick=o.get('thick', 0.4), rows=4)

def k_arms(M, J, P, A, c):
    for s in SIDES:
        a = J['arms'][s]; sl = s.lower(); spl = (A.get('split') or {}).get('side') == s; k = A.get('k', 0)
        def F(n):
            if n is None: return None
            if spl and n != A.get('mWrist') and n != (A.get('cuff') or {}).get('m'): n = A['split']['m']
            return c.col(n)
        tube(M, a['sh'], a['elbow'], A['upper'][0], A['upper'][1], F(A['mUpper']), one('upperarm_' + sl), ref=J['cf'], sides=sides_of(k))
        er = A.get('elbowR', A['upper'][1])
        ellip(M, a['elbow'], [er, er, er], chest_axes(J), F(A.get('mElbow', A['mUpper'])), one('forearm_' + sl), lon=sides_of(k), lat=4)
        ca = A.get('cuffAt', 1); cuffP = lerp(a['elbow'], a['hand'], ca)
        if ca <= 0 and not A.get('mWrist'):
            # rolled to the elbow (the baker, the potboy): a bare forearm, the sleeve's own size, in mFore
            tube(M, a['elbow'], a['hand'], A['fore'][0], A['fore'][1] * 0.85, F(A['mFore']), one('forearm_' + sl), ref=J['cf'], sides=sides_of(k))
        else:
            tube(M, a['elbow'], cuffP, A['fore'][0], A['fore'][1], F(A['mFore']), one('forearm_' + sl), ref=J['cf'], sides=sides_of(k))
            if ca < 1: tube(M, cuffP, a['hand'], A.get('wristR', 0.75), A.get('wristR', 0.75), F(A.get('mWrist') or A['mFore']), one('forearm_' + sl), ref=J['cf'], sides=6)
        if A.get('bell'):
            Bl = A['bell']; tube(M, a['elbow'], lerp(a['elbow'], a['hand'], Bl['at']), A['fore'][0], Bl['r'], F(Bl.get('m', A['mFore'])), one('forearm_' + sl), ref=J['cf'], sides=8)
        if A.get('cuff'):
            Cf = A['cuff']; tube(M, lerp(a['elbow'], a['hand'], 0.72), lerp(a['elbow'], a['hand'], 0.95), Cf['r'], Cf['r'], F(Cf['m']), one('forearm_' + sl), ref=J['cf'], sides=sides_of(k))

def k_pauldrons(M, J, P, o, c):
    for s in o.get('sides', SIDES):
        a = J['arms'][s]; out = norm(sub(a['sh'], J['chestTop'])); m = c.col(o['m'])
        ce = add(a['sh'], add(mul(out, o.get('out', 0.8)), mul(J['cu'], o.get('up', 0.6))))
        cutv = o.get('cut', -0.35)
        ellip(M, ce, o['r'], chest_axes(J), m, one('chest'), lon=sides_of(o.get('k', 6)), lat=5, cut=lambda pu, cv=cutv: pu[1] > cv, shell=0.4)
        if o.get('top'):
            tp = o['top']; sn = norm(add(J['cu'], mul(out, 0.35))); sr = norm(cross(J['cf'], sn)); su = norm(cross(sn, sr)); ra, rb = tp['r']
            tm = c.col(tp['m'])
            def fn(x, y, ra=ra, rb=rb, tm=tm, m=m):
                e = (x / ra) ** 2 + (y / rb) ** 2
                if e > 1: return None
                return m if e > 0.62 else tm
            plate(M, add(ce, mul(J['cu'], o['r'][1] * tp.get('lift', 0.78))), sr, su, sn, ra + 0.2, rb + 0.2, fn, m, one('chest'), thick=0.45, rows=4)
        if o.get('lame'):
            lm = c.col(o['lame'].get('m')) or m; lc = o['lame'].get('cut', -0.2)
            ellip(M, add(ce, add(mul(J['cu'], -o['lame'].get('drop', 1.4)), mul(out, 0.35))), o['lame']['r'], chest_axes(J), lm, one('chest'),
                  lon=sides_of(o.get('k', 6)), lat=5, cut=lambda pu, cv=lc: pu[1] > cv, shell=0.35)

def k_robe(M, J, P, o, c):
    fm = lerp(J['legs']['L']['ankle'], J['legs']['R']['ankle'], 0.5)
    spread = length(sub(J['legs']['L']['ankle'], J['legs']['R']['ankle']))
    n, ph, fa0, fa1 = o.get('folds', [6, 0.6, 0.35, 0.8]); hv, hn = o.get('hemVar', [0.05, 5])
    m = c.col(o['m']); trim = o.get('trim')
    top = {'c': add(J['waist'], mul(J['cu'], o['top'][2] if len(o['top']) > 2 else 0.3)), 'rx': o['top'][0], 'rf': o['top'][1]}
    bot = {'c': [fm[0], P['root'][1] + o['hemY'], fm[2]],
           'rx': max(o['bot'][0], o['spread'][0][0] + spread * o['spread'][0][1]), 'rf': max(o['bot'][1], o['spread'][1][0] + spread * o['spread'][1][1])}
    mf = (lambda al, t: c.col(trim['m']) if t > trim['from'] * (1 - hv * abs(tri(al * hn + ph))) else None) if trim else None
    lw = legs_w(J, 'spine'); lg = o.get('lag', 0.35)
    frustum(M, top, bot, J['pr'], J['pf'], m, lambda p, al, t: lag(lw(p, al, t), 'cloth', lg * t), sides=14, rings=4 if trim else 2,
            fold=lambda al, t: tri(al * n + ph) * (fa0 + fa1 * t), hem=lambda al: 1 - hv * abs(tri(al * hn + ph)), matFn=mf)

def k_skirt(M, J, P, o, c):
    m = c.col(o['m']); seam = o.get('seam')
    top = {'c': add(J['waist'], mul(J['cu'], o['top'][2] if len(o['top']) > 2 else 0.2)), 'rx': o['top'][0], 'rf': o['top'][1]}
    bot = {'c': add(J['pelvis'], [0, -o['bot'][2], 0]), 'rx': o['bot'][0], 'rf': o['bot'][1]}
    mf = (lambda al, t: c.col(seam['m']) if abs(math.sin(al)) < seam['w'] and math.cos(al) > 0 else None) if seam else None
    lw = legs_w(J, 'spine'); lg = o.get('lag', 0.25)
    frustum(M, top, bot, J['pr'], J['pf'], m, lambda p, al, t: lag(lw(p, al, t), 'cloth', lg * t), sides=12, rings=2, matFn=mf)

def k_brim(M, J, P, o, c):
    f = c.face; z = o.get('z', -0.25)
    top = {'c': hpt(J, 0, f['hy'] * o['y'][0], z), 'rx': f['hx'] + o['r'][0], 'rf': f['hz'] + o['r'][0]}
    bot = {'c': hpt(J, 0, f['hy'] * o['y'][1], z), 'rx': f['hx'] + o['r'][1], 'rf': f['hz'] + o['r'][1]}
    frustum(M, top, bot, J['hr'], J['hf'], c.col(o['m']), one('head'), sides=12, rings=1)

def k_cowl(M, J, P, o, c):
    n, amp = o.get('folds', [4, 0.25]); hb, ha = o.get('hem', [0.85, 0.15])
    top = {'c': add(J['neck'], mul(J['cu'], o['top'][2] if len(o['top']) > 2 else 0.6)), 'rx': o['top'][0], 'rf': o['top'][1]}
    bot = {'c': add(J['chestTop'], mul(J['cu'], -(o['bot'][2] if len(o['bot']) > 2 else 2.0))), 'rx': o['bot'][0], 'rf': o['bot'][1]}
    frustum(M, top, bot, J['cr'], J['cf'], c.col(o['m']), {'chest': 1.0}, sides=12, rings=2,
            fold=lambda al, t: tri(al * n) * amp * t * 4, hem=lambda al: hb + ha * math.cos(al))

def k_knot(M, J, P, o, c):
    kp = add(J['waist'], add(mul(J['cr'], o['at'][0]), mul(J['cf'], o['at'][1])))
    end = add(kp, [0, -o.get('L', 5), 0])
    tube(M, kp, end, [0.8, 0.4], [0.7, 0.35], c.col(o['m']), lag_along(one('hips'), kp, end, 'cloth', 0.6), ref=J['cf'], sides=5, bands=2)

def k_boots(M, J, P, o, c):
    for s in SIDES:
        g = J['legs'][s]; sl = s.lower()
        tube(M, lerp(g['knee'], g['ankle'], o.get('from', 0.5)), g['ankle'], o['r'][0], o['r'][1], c.col(o['m']), one('shin_' + sl), ref=g['fwd'])
        tube(M, g['ankle'], g['toe'], o['foot']['r'][0], o['foot']['r'][1], c.col(o['foot'].get('m', o['m'])), one('foot_' + sl), ref=[0, 1, 0], sides=4, phase=0.0)

def k_slab(M, J, P, o, c):
    k = o.get('scale', 1); kw = o.get('widen', 1)
    shL = add(add(J['waist'], mul(J['cu'], 0)), [0, 0, 0])
    a = J['arms']['L']['sh']
    sl = add(a, add(add(mul(J['cf'], -1.0), mul(J['cr'], -0.9)), mul(J['cu'], o.get('up', 0.6))))
    su = norm(add(J['cu'], mul(J['cr'], -0.12))); sn = norm(add(mul(J['cf'], 0.7), mul(J['cr'], -0.7)))
    m = c.col(o['m']); cr = c.col(o['crack'])
    def fn(x, y):
        x /= k * kw; y /= k; w = 2.1 - max(0, y - 3.0) * 0.4 + math.sin(y * 2.1) * 0.14
        if abs(x) > w or y < -5.6: return None
        crack = abs(x - math.sin(y * 1.3) * 0.5) < 0.28 and -3 < y < 3.2
        return cr if crack else m
    plate(M, add(sl, mul(su, 5.2 * k)), norm(cross(su, sn)), su, sn, 2.3 * k * kw, 6.2 * k, fn, m, one('chest'), thick=o.get('thick', 2.2) * k, rows=8)
    if o.get('strap'):
        tube(M, add(sl, mul(su, 0.5)), add(J['arms']['R']['sh'], mul(J['cf'], 1.2)), 0.42, 0.42, c.col(o['strap']), one('chest'), ref=J['cf'], sides=4)

def k_tassets(M, J, P, o, c):
    m = c.col(o['m']); lm = c.col(o.get('lame')) or m; n = o.get('lames', 3); L = o['L']; w = o['w']
    for a in o['at']:
        al = a * DEG; out = norm(add(mul(J['pr'], math.sin(al)), mul(J['pf'], math.cos(al))))
        top = add(add(J['waist'], mul(J['cu'], -o.get('drop', 0.5))), add(mul(J['pr'], math.sin(al) * o['ring'][0]), mul(J['pf'], math.cos(al) * o['ring'][1])))
        hang = norm(add([0, -1, 0], mul(out, o.get('flare', 0.32)))); sr = norm(cross(hang, out)); su = mul(hang, -1); sn = norm(cross(sr, su))
        def fn(x, y, L=L, w=w):
            t = (L / 2 - y) / L
            if t < 0 or t > 1: return None
            ww = w * (1 + 0.2 * t)
            if abs(x) > ww: return None
            band = (t * n) % 1
            return lm if (band > 0.78) else m
        side = 'thigh_r' if a > 30 else 'thigh_l' if a < -30 else None
        wgt = {'hips': 0.6, side: 0.4} if side else one('hips')
        plate(M, add(top, mul(hang, L / 2)), sr, su, sn, w * 1.25 + 0.2, L / 2 + 0.2, fn, m, wgt, thick=0.4, rows=max(3, n * 2))

def k_helm(M, J, P, o, c):
    f = c.face; g = o.get('grow', [0.4, 0.35, 0.4]); tr, tp = o.get('tilt', [0, 0])
    ax = head_axes(J, tr * DEG, tp * DEG)
    at = o.get('at', [0, 0.3, -0.1])
    ellip(M, hpt(J, *at), [f['hx'] + g[0], (f['hy'] + g[1]) * o.get('sy', 1), f['hz'] + g[2]], ax, c.col(o['m']), one('head'),
          lon=max(8, sides_of(o.get('k', 8))), lat=6, cut=shell_mask(o.get('mask')), shell=max(0.3, o.get('shell', 0.1) * 3))

def k_nasal(M, J, P, o, c):
    f = c.face; z = o.get('z', 0.4); r = o.get('r', [0.38, 0.32])
    tube(M, hpt(J, 0, f['hy'] * o.get('top', 0.2), f['hz'] + z + 0.05), hpt(J, 0, -f['hy'] * o.get('bottom', 0.32), f['hz'] + z - 0.05), r[0], r[1], c.col(o['m']), one('head'), ref=J['hf'], sides=4)

def k_crest(M, J, P, o, c):
    f = c.face; l = o.get('lift', 0.6); r = o.get('r', [0.75, 0.55])
    a, b = hpt(J, 0, f['hy'] + l, f['hz'] * o.get('front', 0.45)), hpt(J, 0, f['hy'] + l + 0.3, -f['hz'] * o.get('back', 0.9))
    tube(M, a, b, [r[0] * 0.8, r[0] * 1.3], [r[1] * 0.8, r[1] * 1.3], c.col(o['m']), lag_along(one('head'), a, b, 'hair', 0.4), ref=J['hu'], sides=6)

def k_tip(M, J, P, o, c):
    f = c.face; x, y, z = o.get('at', [0, 0.9, -0.55]); base = hpt(J, x * f['hx'], y * f['hy'], z * f['hz']); L = o.get('L', 3.2); r = o.get('r', 1.0)
    mid = add(add(base, mul(J['hu'], L * 0.6)), mul(J['hf'], -L * 0.15))
    end = add(add(mid, mul(J['hf'], L * o.get('flop', 0.55))), mul(J['hu'], -L * 0.25))
    tw = lag_along(one('head'), base, end, 'hair', 0.5, power=1.5)
    tube(M, base, mid, r, r * 0.6, c.col(o['m']), tw, ref=J['hf'], sides=6)
    tube(M, mid, end, r * 0.6, 0.2, c.col(o['m']), tw, ref=J['hf'], sides=5)

def k_tail(M, J, P, o, c):
    rt, fw = o.get('at', [2.2, 0.6]); L = o.get('L', 6); w = o.get('w', 1.4); N = 3; m = c.col(o['m'])
    root = add(J['waist'], add(mul(J['cr'], rt * (1 + o.get('out', 0.35))), mul(J['cf'], fw)))
    down = norm(o.get('down', [0, -1, 0])); prev = root
    for i in range(1, N + 1):
        t = i / N; q = add(root, mul(down, L * t))
        seg = norm(sub(q, prev)); side = norm(cross(seg, J['cf'])); cc = lerp(prev, q, 0.5); half = length(sub(q, prev)) / 2 + 0.12; ww = w * (1 - t * 0.35)
        plate(M, cc, side, seg, norm(cross(side, seg)), ww / 2 + 0.1, half, lambda x, y, ww=ww: None if abs(x) > ww / 2 else m, m,
              lag_along(one('hips'), root, add(root, mul(down, L)), 'cloth', o.get('lag', 0.9) * 1.2, power=2.0), thick=0.3, rows=1)
        prev = q

def k_bun(M, J, P, o, c):
    f = c.face; x, y, z = o.get('at', [0, 0.95, -0.35]); r = o.get('r', 1.5)
    cc = hpt(J, x * f['hx'], y * f['hy'] + r * 1.25, z * f['hz'])
    ellip(M, cc, [r, r * 0.9, r], head_axes(J), c.col(o['m']), one('head'), lon=7, lat=5)
    if o.get('tie'):
        t0 = add(cc, mul(J['hu'], -r * 0.92)); tr = o['tie'].get('r', r * 0.78)
        tube(M, add(t0, mul(J['hu'], -0.45)), add(t0, mul(J['hu'], 0.35)), tr, tr * 0.92, c.col(o['tie']['m']), one('head'), ref=J['hf'], sides=6)

JOINT_BONE = {'pelvis': 'hips', 'waist': 'spine', 'chest': 'chest', 'neck': 'neck', 'hipL': 'hips', 'hipR': 'hips',
              'shoulderL': 'chest', 'shoulderR': 'chest', 'handL': 'hand_l', 'handR': 'hand_r', 'hands': 'hand_r'}
def k_prop(M, J, P, o, c):
    A = o.get('from') or {'joint': o.get('joint'), 'at': o.get('at')}
    j = A['joint']; at = A.get('at') or [0, 0, 0]
    base = {'pelvis': J['pelvis'], 'waist': J['waist'], 'chest': J['chestTop'], 'neck': J['neck'], 'hipL': J['legs']['L']['hip'],
            'hipR': J['legs']['R']['hip'], 'shoulderL': J['arms']['L']['sh'], 'shoulderR': J['arms']['R']['sh'], 'handL': J['arms']['L']['hand'],
            'handR': J['arms']['R']['hand'], 'hands': lerp(J['arms']['L']['hand'], J['arms']['R']['hand'], 0.5)}.get(j, J['waist'])
    cc = add(base, add(mul(J['cr'], at[0]), add(mul(J['cu'], at[1]), mul(J['cf'], at[2]))))
    m = c.col(o['m']); shape = o.get('shape', 'ellip'); w = one(JOINT_BONE.get(j, 'spine'))
    up = J['cu']
    if shape == 'urn':
        r = o.get('r', 1.6); body = add(cc, mul(up, r * 0.15))
        ellip(M, body, [r, r * 1.05, r], chest_axes(J), m, w, lon=8, lat=6)
        n0 = add(body, mul(up, r * 0.85)); n1 = add(n0, mul(up, r * 0.55))
        tube(M, n0, n1, r * 0.48, r * 0.42, m, w, ref=J['cf'], sides=8)
        tube(M, n1, add(n1, mul(up, 0.35)), r * 0.62, r * 0.62, c.col(o.get('rim', o['m'])), w, ref=J['cf'], sides=8)
        return
    if shape == 'knot':
        r = o.get('r', 0.7); ellip(M, cc, [r, r, r], chest_axes(J), m, w, lon=6, lat=4)
        for e in (-1, 1): tube(M, cc, add(cc, [e * 0.5, -o.get('L', 2.6), 0]), r * 0.6, r * 0.3, m, w, sides=4)
        return
    r = o.get('r', 1); rr = r if isinstance(r, list) else [r, r, r]
    ellip(M, cc, rr, chest_axes(J), m, w, lon=sides_of(o.get('k', 0)), lat=5)

def k_collar(M, J, P, o, c):
    a = add(J['chestTop'], mul(J['cu'], -o.get('low', 0.4))); b = add(J['neck'], mul(J['cu'], o.get('high', 1.2)))
    tube(M, a, b, o['r0'], o['r1'], c.col(o['m']), along(J, a, b, 'chest', 'neck', 0.4, 1.0), ref=J['cf'], sides=sides_of(o.get('k', 0)))

KITS = {'legs': k_legs, 'hips': k_hips, 'trunk': k_trunk, 'panel': k_panel, 'arms': k_arms, 'pauldrons': k_pauldrons,
        'robe': k_robe, 'skirt': k_skirt, 'brim': k_brim, 'cowl': k_cowl, 'knot': k_knot, 'boots': k_boots, 'slab': k_slab,
        'tassets': k_tassets, 'helm': k_helm, 'nasal': k_nasal, 'crest': k_crest, 'tip': k_tip, 'tail': k_tail, 'bun': k_bun,
        'prop': k_prop, 'collar': k_collar}

def garment(M, J, P, g, c):
    for p in (g or {}).get('pieces', []):
        KITS[p['kit']](M, J, P, p, c)

REGIONS = ('legs', 'torso', 'head')

def garment_of(look, armor, r, t):
    a = ((look.get('armors') or {}).get(armor) or {}).get('regions') or {}
    return (a.get(r) or {}).get(t) or look['regions'][r][t]

def body(M, J, P, look, c):
    """the body rig48 owns: head, face, hair, beard, hands"""
    f = look['face']
    head(M, J, f, c)
    hair(M, J, P, f, f.get('hair'), c)
    beard(M, J, f, f.get('beard'), c)
    hands(M, J, c, look['geom'].get('hands', f['skin']))

def figure(J, P, look, tiers, armor=None, regions=REGIONS, with_body=True):
    """one figure's mesh: the body and each region's garment at its tier (tiers: {region: tier})"""
    M = Mesh(); c = Ctx(look, armor)
    if with_body: body(M, J, P, look, c)
    for r in regions:
        g = garment_of(look, armor, r, tiers[r])
        garment(M, J, P, (g or {}).get('geom'), c)
    return M
