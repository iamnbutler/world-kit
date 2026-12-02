"""Items as attachments: rig48's item kits (geom/items.mjs) built in the frame of the socket they hang from, so a game
parents the item's GLB to the socket bone with no offset. Socket frames (glTF, the GLB's own frame):
  socket_main / socket_off   the grip at the origin, the item along +Y (rig48's wDir / oDir), its flat facing +Z
  socket_shield              on the left forearm: the shield's face out along +Z, its top +Y
  socket_back                between the shoulder blades: +Y up the back, +Z forward (into the body), +X the figure's right
  socket_hip_l / _r          at the belt: +Y down, +Z forward
Built here in those local coordinates (model units); build.py scales them."""
import math
from rig import add, sub, mul, dot, cross, length, norm, lerp
from kit import Mesh, tube, ellip, plate, frustum, entry
from garments import Ctx

X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]
AX = (X, Y, Z)
W0 = {'socket': 1.0}

def flat_of(roll):
    """the flat of a blade along +Y rolled by roll (roll 0: facing +Z)"""
    return [math.sin(roll), 0, math.cos(roll)]

def sword(M, o, c, h=(0, 0, 0)):
    L, w = o.get('L', 12.5), o.get('w', 0.95); d = Y; flat = Z; ac = X; h = list(h)
    ellip(M, add(h, mul(d, -2.3)), [0.85, 0.85, 0.85], AX, c.col(o['pommel']), W0, lon=6, lat=4)
    tube(M, add(h, mul(d, -2.0)), add(h, mul(d, 1.4)), 0.5, 0.5, c.col(o['grip']), W0, ref=Z, sides=6)
    g = add(h, mul(d, 1.6)); tube(M, add(g, mul(ac, -2.3)), add(g, mul(ac, 2.3)), 0.55, 0.55, c.col(o['guard']), W0, ref=Z, sides=4)
    blade = c.col(o['blade'])
    def fn(x, y):
        t = (y + L / 2) / L; ww = w - t * 0.2 if t < 0.8 else ((1 - t) / 0.2) * (w - 0.16)
        return None if abs(x) > ww else blade
    plate(M, add(h, mul(d, 2.0 + L / 2)), ac, d, flat, w + 0.3, L / 2, fn, blade, W0, thick=0.3, rows=6)
    return {'release': add(h, mul(d, 2.0 + L)), 'edge': [add(h, mul(d, 2.0 + L * 0.45)), add(h, mul(d, 2.0 + L))]}

def axe(M, o, c):
    L, below, k = o.get('L', 10), o.get('below', 2), o.get('scale', 1); d = Y; flat = Z; out = X
    a = mul(d, -below); b = mul(d, L)
    tube(M, a, add(b, mul(d, 0.6)), 0.45, 0.42, c.col(o['haft']), W0, ref=X, sides=6)
    tube(M, add(b, mul(d, -0.2)), add(b, mul(d, 0.9)), 0.62, 0.62, c.col(o['head']), W0, ref=X, sides=4)
    Wd, top, drop = 3.6 * k, 1.3 * k, 3.4 * k; head = c.col(o['head']); edge = c.col(o.get('edge', o['head']))
    cc = add(b, mul(out, Wd / 2 + 0.3))
    def fn(x, y):
        t = (x + Wd / 2) / Wd
        if t < 0 or t > 1: return None
        yTop = top * (1 - 0.25 * t); yBot = -0.6 - drop * t ** 1.6
        if y > yTop or y < yBot: return None
        return edge if t > 0.86 else head
    plate(M, cc, out, d, flat, Wd / 2 + 0.2, top + drop, fn, head, W0, thick=0.45, rows=7)
    return {'release': add(cc, add(mul(out, Wd / 2), mul(d, -0.6 - drop))), 'edge': [mul(d, L * 0.5), add(cc, mul(out, Wd / 2))]}

def spear(M, o, c):
    below, above = o.get('below', 12), o.get('above', 30); d = Y
    a = mul(d, -below); b = mul(d, above)
    tube(M, a, b, 0.4, 0.4, c.col(o['shaft']), W0, ref=X, sides=6)
    flat = flat_of(1.2); ac = norm(cross(d, flat)); pt = c.col(o['point'])
    tube(M, add(b, mul(d, -0.6)), add(b, mul(d, 0.8)), 0.55, 0.5, c.col(o['socket']), W0, ref=X, sides=6)
    cc = add(b, mul(d, 3.2)); Lh = 2.6
    def fn(x, y):
        t = (y + Lh) / (2 * Lh); w = 0.8 * math.sin(math.pi * max(0, t) ** 0.75)
        return None if abs(x) > w else pt
    plate(M, cc, ac, d, flat, 1.3, Lh + 0.2, fn, pt, W0, thick=0.3, rows=6)
    return {'release': add(cc, mul(d, Lh)), 'edge': [add(b, mul(d, 0.5)), add(cc, mul(d, Lh))]}

def rod(M, o, c):
    L, below = o.get('L', 6.5), o.get('below', 1.6); d = Y; fwd = Z
    tube(M, mul(d, -below), mul(d, L), 0.42, 0.48, c.col(o['haft']), W0, ref=X, sides=6)
    b = mul(d, L)
    if o.get('cord'): tube(M, add(b, mul(d, -0.9)), add(b, mul(d, 0.2)), 0.65, 0.65, c.col(o['cord']), W0, ref=X, sides=6)
    hr = o.get('head', 1.75); hc = add(b, mul(d, hr * 0.95)); rock = c.col(o['rock']); rune = c.col(o['rune'])
    tube(M, add(hc, mul(d, -hr)), add(hc, mul(d, hr * 0.85)), hr * 1.05, hr, rock, W0, ref=fwd, sides=4, bands=3,
         matFn=lambda t, al, n: rune if abs(t - 0.5) < 0.24 and dot(n, fwd) > 0.82 else None, phase=0.0)
    tube(M, add(hc, mul(d, hr * 0.85)), add(hc, mul(d, hr * 1.55)), hr, 0.25, rock, W0, ref=fwd, sides=4, phase=0.0)
    tube(M, add(hc, mul(d, -hr - 0.5)), add(hc, mul(d, -hr)), 0.55, hr * 0.9, rock, W0, ref=fwd, sides=4, phase=0.0)
    return {'release': add(hc, mul(fwd, hr * 1.05)), 'edge': [mul(d, L * 0.6), add(hc, mul(d, hr * 1.5))]}

def scythe(M, o, c):
    below, above, k = o.get('below', 10), o.get('above', 18), o.get('scale', 1); d = Y; flat = Z; out = X
    a = mul(d, -below); b = mul(d, above)
    tube(M, a, b, 0.42, 0.42, c.col(o['snath']), W0, ref=X, sides=6)
    tube(M, add(b, mul(d, -0.8)), add(b, mul(d, 0.3)), 0.62, 0.62, c.col(o.get('ferrule', o['blade'])), W0, ref=X, sides=4)
    Lb, bend = o.get('len', 10) * k, o.get('sweep', 0.55); blade = c.col(o['blade']); edge = c.col(o.get('edge', o['blade'])); N = 6
    def at(t): return add(b, add(mul(out, Lb * t), mul(d, -Lb * bend * t * t)))
    inner = None
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N; p0, p1 = at(t0), at(t1); seg = norm(sub(p1, p0))
        w0, w1 = 1.25 * (1 - t0 * 0.85), 1.25 * (1 - t1 * 0.85); cc = lerp(p0, p1, 0.5); Lh = length(sub(p1, p0)) / 2 + 0.15
        back = norm(cross(seg, flat))
        def fn(x, y, w0=w0, w1=w1, Lh=Lh):
            w = w0 + (w1 - w0) * (y + Lh) / (2 * Lh)
            if abs(x) > w / 2: return None
            return edge if x > w / 2 - 0.42 else blade
        plate(M, add(cc, mul(back, -(w0 + w1) / 4)), back, seg, flat, (w0 + w1) / 2 + 0.2, Lh, fn, blade, W0, thick=0.3, rows=1)
        if i == N // 2: inner = add(cc, mul(back, 0.2))
    return {'release': inner, 'edge': [mul(d, above * 0.6), at(0.75)]}

def twin_one(M, o, c):
    L, w, cv = o.get('L', 7.5), o.get('w', 0.8), o.get('curve', 0.18); d = Y; flat = Z; ac = X
    tube(M, mul(d, -1.3), mul(d, 0.9), 0.42, 0.42, c.col(o['grip']), W0, ref=X, sides=6)
    if o.get('guard'): tube(M, add(mul(d, 1.0), mul(ac, -0.9)), add(mul(d, 1.0), mul(ac, 0.9)), 0.35, 0.35, c.col(o['guard']), W0, sides=4)
    spine, edge = c.col(o['spine']), c.col(o['edge'])
    def fn(x, y):
        t = (y + L / 2) / L; off = cv * L * t * t; ww = w if t < 0.75 else w * (1 - t) / 0.25; xx = x - off
        if xx < -ww / 2 or xx > ww / 2: return None
        return edge if xx > ww / 2 - 0.38 else spine
    plate(M, mul(d, 1.2 + L / 2), ac, d, flat, w + cv * L + 0.3, L / 2, fn, spine, W0, thick=0.25, rows=6)
    tip = add(mul(d, 1.2 + L), mul(ac, cv * L))
    return {'release': tip, 'edge': [mul(d, 1.2 + L * 0.5), tip]}

def staff(M, o, c, staffAt=16):
    d = Y; T = o.get('len', 30); a = mul(d, -staffAt); b = mul(d, T - staffAt); wood = c.col(o['wood'])
    tube(M, a, b, 0.48, 0.55, wood, W0, ref=X, sides=6)
    if o.get('shoe'): tube(M, a, add(a, mul(d, 1.0)), 0.55, 0.55, c.col(o['shoe']), W0, ref=X, sides=6)
    out = X; head = add(b, mul(d, 0.8))
    if o.get('top', 'knob') == 'crook':
        r = 2.2; cc = add(b, mul(out, r)); prev = b
        for i in range(1, 7):
            t = (i / 6) * math.pi * 0.95; q = add(cc, add(mul(out, -r * math.cos(t)), mul(d, r * math.sin(t))))
            tube(M, prev, q, 0.5, 0.5, wood, W0, ref=Z, sides=6); prev = q
        head = prev
        if o.get('lantern'):
            Ln = o['lantern']; z = Ln.get('size', 1); hang = add(prev, [0, -1.6 * z, 0]); cage = c.col(Ln['cage'])
            tube(M, prev, hang, 0.18, 0.18, cage, W0, sides=4)
            ellip(M, add(hang, [0, -1.5 * z, 0]), [1.22 * z, 1.2 * z, 1.22 * z], AX, c.col(Ln['glow']), W0, lon=6, lat=4)
            for ang in (0, math.pi / 2, math.pi, math.pi * 1.5):
                rv = [math.cos(ang + math.pi / 4) * 1.3 * z, 0, math.sin(ang + math.pi / 4) * 1.3 * z]
                tube(M, add(hang, add(rv, [0, -0.2 * z, 0])), add(hang, add(rv, [0, -2.8 * z, 0])), 0.16, 0.16, cage, W0, sides=4)
            tube(M, add(hang, [0, -0.1 * z, 0]), add(hang, [0, -0.5 * z, 0]), 1.25 * z, 1.25 * z, cage, W0, ref=Z, sides=4)
            tube(M, add(hang, [0, -2.7 * z, 0]), add(hang, [0, -3.1 * z, 0]), 1.25 * z, 1.25 * z, cage, W0, ref=Z, sides=4)
            head = add(hang, [0, -1.5 * z, 0])
    else:
        ellip(M, head, [0.95, 1.1, 0.95], AX, c.col(o.get('knob', o['wood'])), W0, lon=6, lat=4)
    return {'release': head, 'edge': [mul(d, (T - staffAt) * 0.6), head]}

def wand(M, o, c):
    d = Y; L = o.get('L', 5.5); b = mul(d, L)
    tube(M, mul(d, -1.2), b, 0.42, 0.26, c.col(o['wood']), W0, ref=X, sides=6)
    tip = add(b, mul(d, 0.5)); ellip(M, tip, [0.45, 0.6, 0.45], AX, c.col(o.get('tip', o['wood'])), W0, lon=5, lat=4)
    return {'release': tip, 'edge': [mul(d, L * 0.5), tip]}

def deck(M, o, c):
    d = Y; n = o.get('n', 3); spread = o.get('spread', 22) * math.pi / 180; w, h = o.get('w', 1.5), o.get('h', 2.2); flat = Z; ac = X
    tip = [0, 0, 0]
    for i in range(n):
        a = (i - (n - 1) / 2) * spread; dd = norm(add(mul(d, math.cos(a)), mul(ac, math.sin(a)))); sr = norm(cross(dd, flat))
        cc = add(mul(dd, h * 0.75), mul(flat, 0.18 * i))
        face, edge, back = c.col(o['face']), c.col(o.get('edge', o['face'])), c.col(o['back'])
        def fn(x, y):
            if abs(x) > w / 2 or abs(y) > h / 2: return None
            return edge if (abs(x) > w / 2 - 0.3 or abs(y) > h / 2 - 0.3) else face
        plate(M, cc, sr, dd, flat, w / 2 + 0.1, h / 2 + 0.1, fn, back, W0, thick=0.18, rows=3)
        if i == n - 1: tip = add(cc, mul(dd, h / 2))
    return {'release': tip, 'edge': [[0, 0, 0], tip]}

def ribbon(M, o, c, coil=False):
    core, glint = c.col(o['core']), c.col(o.get('glint', o['core'])); r0 = o.get('r', 0.62); N = 10
    if coil:
        R = o.get('coilR', 1.5); cc = [0, 0, 0]; up = Y
        # the coil turns above the open palm; in the hand's frame the palm's up is the item's -Z... rig48 builds it in
        # world up, so the coil is built round +Y, a little out from the grip along +Y
        cc = [0, o.get('coilUp', 2.0), 0]; span = o.get('turns', 0.85) * 2 * math.pi; rise = o.get('coilRise', 1.6)
        pts = [add(cc, [math.cos(t * span) * R * (1 - 0.18 * t), -rise * 0.55 + t * rise, math.sin(t * span) * R * (1 - 0.18 * t)]) for t in [i / N for i in range(N + 1)]]
        pts[0] = [0, 0.4, 0]
    else:
        d = Y; side = X; L, amp, wv = o.get('L', 12), o.get('amp', 1.1), o.get('waves', 1.25)
        pts = [add(mul(d, L * t), mul(side, math.sin(t * math.pi * 2 * wv) * amp * t)) for t in [i / N for i in range(N + 1)]]
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        tube(M, pts[i], pts[i + 1], r0 * (1 - 0.45 * t0), r0 * (1 - 0.45 * t1), core, W0, ref=Z, sides=5)
    tip = pts[N]; dr = norm(sub(pts[N], pts[N - 1])); head = add(tip, mul(dr, 0.55))
    ellip(M, head, [0.75, 0.75, 0.75], AX, core, W0, lon=6, lat=4)
    ellip(M, add(head, [-0.25, 0.35, 0.3]), [0.22, 0.22, 0.22], AX, glint, W0, lon=4, lat=3)
    return {'release': head, 'edge': [pts[N // 2], head]}

def bow(M, o, c):
    """in socket_off with the bow frame: the stave along +Y, its belly toward +Z (the way the figure faces)"""
    H, bend = o.get('H', 9), o.get('bend', 1.6); up = Y; back = Z
    def at(t): return add(mul(up, t * H), mul(back, bend * (1 - t * t) - ((abs(t) - 0.8) * 3.5 if abs(t) > 0.8 else 0)))
    wood = c.col(o['wood']); N = 8; prev = at(-1)
    for i in range(1, N + 1):
        t = -1 + 2 * i / N; q = at(t); r = 0.42 - abs(t) * 0.18
        tube(M, prev, q, r, r, c.col(o.get('tips', o['wood'])) if abs(t) > 0.85 else wood, W0, ref=X, sides=5); prev = q
    t0, t1 = at(-0.97), at(0.97); mid = lerp(t0, t1, 0.5)
    # the string in two halves meeting at the nock, which is skinned to socket_nock (the drawing hand, by P.draw)
    def sw(p):
        u = 1 - min(length(sub(p, t0)), length(sub(p, t1))) / (length(sub(mid, t0)) or 1)
        u = max(0.0, min(1.0, u)) ** 2
        return {'socket': 1 - u, 'nock': u} if u > 0.001 else W0
    tube(M, t0, mid, 0.14, 0.14, c.col(o['string']), sw, ref=X, sides=3, bands=3)
    tube(M, mid, t1, 0.14, 0.14, c.col(o['string']), sw, ref=X, sides=3, bands=3)
    M.skinned = True
    return {'release': mid, 'edge': [[0, 0, 0], at(0.9)], 'nock': mid}

def arrow(M, A, c):
    L = A.get('L', 9.5); d = Y
    tube(M, [0, 0, 0], mul(d, L - 1.0), 0.16, 0.16, c.col(A['shaft']), W0, ref=X, sides=4)
    tube(M, mul(d, L - 1.1), mul(d, L), 0.38, 0.06, c.col(A['point']), W0, ref=X, sides=4)
    if A.get('fletch'): tube(M, mul(d, 0.3), mul(d, 1.8), 0.36, 0.2, c.col(A['fletch']), W0, ref=X, sides=3)
    return {'release': mul(d, L)}

def heater(M, o, c):
    k = o.get('scale', 1); H, Lo, Wd = 5 * k, 7.2 * k, 4.4 * k
    face, rim, charge = c.col(o['face']), c.col(o['rim']), c.col(o['charge'])
    def fn(x, y):
        if y > H or y < -Lo: return None
        half = Wd if y >= 0 else Wd * math.sqrt(max(0, 1 - (y / -Lo) ** 1.6)); e = half - abs(x)
        if e < 0: return None
        if e < 0.9 or y > H - 0.9: return rim
        if abs(abs(x) * 0.9 - (y + 1.0)) < 0.7 and -2 < y < 2.6: return charge
        return face
    plate(M, [0, (H - Lo) / 2, 0], X, Y, Z, Wd + 0.3, (H + Lo) / 2, fn, c.col(o['back']), W0, thick=0.9, rows=10)
    return {'release': [0, 0, 0.5]}

def round_shield(M, o, c):
    R = o.get('r', 3.6); face, rim, boss = c.col(o['face']), c.col(o['rim']), c.col(o.get('boss', o['rim']))
    def fn(x, y):
        e = R - math.hypot(x, y)
        if e < 0: return None
        return boss if math.hypot(x, y) < 0.95 else rim if e < 0.75 else face
    # the shield sits 1.2 out from the hand where the heater sits 1.4, and 0.8 back along the forearm: the socket is the heater's
    plate(M, [0, -0.5, -0.2], X, Y, Z, R + 0.2, R + 0.2, fn, c.col(o.get('back', o['face'])), W0, thick=0.8, rows=8)
    ellip(M, [0, -0.5, 0.25], [0.8, 0.8, 0.55], AX, boss, W0, lon=6, lat=4)
    return {'release': [0, 0, 0.5]}

def focus(M, o, c):
    if o.get('style', 'orb') == 'case':
        tube(M, [0, -1.1, 0], [0, 1.1, 0], [1.1, 0.6], [1.1, 0.6], c.col(o['m']), W0, ref=Z, sides=4)
        return {'release': [0, 0, 0]}
    cc = [0, 1.2, 0]; ellip(M, cc, [0.95, 1.2, 0.95], AX, c.col(o['m']), W0, lon=6, lat=5)
    if o.get('glow'): ellip(M, add(cc, [0, 0.1, 0.35]), [0.4, 0.5, 0.4], AX, c.col(o['glow']), W0, lon=5, lat=3)
    return {'release': cc}

def lute(M, o, c, played=None):
    """slung on the back (rig48's P.lute = "back"), in socket_back's frame (+X the figure's right, +Y up, +Z forward); or
    played (played = (up, face) in socket_main's frame: the neck toward the fretting hand, the board out)"""
    k = o.get('scale', 1); bowl, board, hole = c.col(o['bowl']), c.col(o['board']), c.col(o['hole'])
    neckM, peg = c.col(o.get('neck', o['bowl'])), c.col(o.get('peg', o.get('neck', o['bowl'])))
    if played:
        up, face = played; cc = add(mul(up, -1.6 * k), mul(face, 0.6))
    else:
        cc = [1.4, -1.1, -0.9]; up = norm([-0.5, 1, 0]); face = [0, 0, -1]
    side = norm(cross(up, face)); R = 2.6 * k
    ellip(M, add(cc, mul(face, -0.9 * k)), [R, R * 1.25, 1.3 * k], (side, up, face), bowl, W0, lon=8, lat=5)
    def fn(x, y):
        e = (x / R) ** 2 + (y / (R * 1.25)) ** 2
        if e > 1: return None
        return hole if x * x + (y - R * 0.15) ** 2 < (0.75 * k) ** 2 else board
    plate(M, add(cc, mul(face, 0.15)), side, up, face, R + 0.2, R * 1.25 + 0.2, fn, bowl, W0, thick=0.35, rows=6)
    n0 = add(cc, mul(up, R * 1.1)); n1 = add(n0, mul(up, (o.get('neckLen', 6.2) if played else o.get('neckBack', 10.5)) * k))
    tube(M, n0, n1, 0.5 * k, 0.42 * k, neckM, W0, ref=face, sides=4)
    pb = add(n1, add(mul(up, 1.0 * k), mul(face, -0.9 * k))); tube(M, n1, pb, 0.45 * k, 0.4 * k, peg, W0, ref=face, sides=4)
    return {'release': add(cc, add(mul(up, R * 0.15), mul(face, 0.3)))}

GLOW_MATS = ('glow',)

class ItemCtx(Ctx):
    def col(self, name, lift=0):
        if name in GLOW_MATS: return ('glow', 0)
        return Ctx.col(self, name, lift)

def glow_cols(look): return {('glow', 0)}

def stance(L, key, default):
    f = (L['clips'].get('idle') or {}).get('frames') or [{}]
    return f[0].get(key, default)

def played_frame(L, clip):
    """the lute's neck and face in socket_main's frame at the middle of a played clip: the neck toward the left hand"""
    import rig
    f = L['clips'][clip]['frames']; P = rig.pose(f[len(f) // 2])
    F, J = rig.frames(L['body'], P)
    h, (x, y, z) = F['hand_r'][0], F['hand_r'][2]
    def loc(v): return [-dot(v, x), dot(v, y), dot(v, z)]   # the bone's X turns over with the reflection into the GLB's frame
    up = norm(sub(J['arms']['L']['hand'], h)); face = norm(cross(up, cross(J['cf'], up)))
    if dot(face, J['cf']) < 0: face = mul(face, -1)
    return norm(loc(up)), norm(loc(face))

def build(look_id, iid, it, L):
    """-> [(piece name, Mesh in socket-local coords, socket)]"""
    c = ItemCtx(L['look'], L['look']['loadout']['armor']); o = it['geom']; kit = o['kit']; out = []
    base = f'figure_item_{look_id}_{iid}'
    def one(name, socket, fn, *a):
        M = Mesh(); info = fn(M, *a); M.info = info; out.append((name, M, socket))
    if kit == 'axe': one(base, 'socket_main', axe, o, c)
    elif kit == 'sword': one(base, 'socket_main', lambda M, o, c: sword(M, o, c), o, c)
    elif kit == 'spear': one(base, 'socket_main', spear, o, c)
    elif kit == 'rod': one(base, 'socket_main', rod, o, c)
    elif kit == 'scythe': one(base, 'socket_main', scythe, o, c)
    elif kit == 'staff': one(base, 'socket_main', staff, o, c, stance(L, 'staffAt', 16))
    elif kit == 'wand': one(base, 'socket_main', wand, o, c)
    elif kit == 'deck': one(base, 'socket_main', deck, o, c)
    elif kit == 'twin':
        one(base, 'socket_main', twin_one, o, c); one(base + '_off', 'socket_off', twin_one, o, c)
    elif kit == 'ribbon':
        one(base, 'socket_main', ribbon, o, c, False); one(base + '_coil', 'socket_main', ribbon, o, c, True)
    elif kit == 'bow':
        one(base, 'socket_off', bow, o, c)
        if o.get('arrow'): one(base + '_arrow', 'socket_main', arrow, o['arrow'], c)
        if o.get('knife'):
            K = o['knife']
            one(base + '_knife', 'socket_main', lambda M, K, c: sword(M, {'L': K.get('L', 4.2), 'w': K.get('w', 0.65), 'pommel': K['grip'], 'grip': K['grip'], 'guard': K.get('guard', K['grip']), 'blade': K['blade']}, c), K, c)
    elif kit == 'heater': one(base, 'socket_shield', heater, o, c)
    elif kit == 'round': one(base, 'socket_shield', round_shield, o, c)
    elif kit == 'focus': one(base, 'socket_hip_l' if o.get('style') == 'case' else 'socket_off', focus, o, c)
    elif kit == 'lute':
        one(base, 'socket_back', lute, o, c)
        one(base + '_played', 'socket_main', lute, o, c, played_frame(L, 'attack'))
    else: raise KeyError(f'{look_id}: no item kit {kit!r}')
    return out
