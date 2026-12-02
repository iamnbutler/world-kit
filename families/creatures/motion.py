"""Clip helpers shared by the creature builds: cycles, pose merging, the common beats.

A pose is {bone: {'r': (x, y, z), 't': (x, y, z), 's': k}} in the armature's axes (rig.py). +X rotation on a bone
pointing forward tips its end down (a head nods, a jaw opens); on a leg hanging down it swings the foot back."""
import math

TAU = 2 * math.pi
def S(p, off=0.0): return math.sin(TAU * (p + off))
def C(p, off=0.0): return math.cos(TAU * (p + off))

def cyc(dur, n, f):
    """A loop sampled at n evenly spaced keys: f(phase 0..1) -> pose. rig closes the loop with the first key."""
    return [(dur * i / n, f(i / n)) for i in range(n)]

def merge(*poses):
    """Poses added together, bone by bone: rotations and moves add, scales multiply."""
    out = {}
    for p in poses:
        for b, v in p.items():
            o = out.setdefault(b, {})
            for k, x in v.items():
                if k == 's':
                    a = o.get('s', 1.0); a = (a,) * 3 if not isinstance(a, (tuple, list)) else a
                    x = (x,) * 3 if not isinstance(x, (tuple, list)) else x
                    o['s'] = tuple(a[i] * x[i] for i in range(3))
                else:
                    a = o.get(k, (0, 0, 0)); o[k] = tuple(a[i] + x[i] for i in range(3))
    return out

def R(x=0.0, y=0.0, z=0.0): return {'r': (x, y, z)}
def T(x=0.0, y=0.0, z=0.0): return {'t': (x, y, z)}
def RT(r, t): return {'r': r, 't': t}

def keys(*ks):
    """keys((t, pose), ...) with pose dicts merged when a tuple of them is given."""
    return [(t, merge(*p) if isinstance(p, tuple) else p) for t, p in ks]

def held(pose, bones):
    """The same pose for every bone in bones (a whole leg stiff, say)."""
    return {b: pose for b in bones}
