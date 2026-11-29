# The hurdle line's kitchen-garden pieces: a third span, a short span, an end stake and a wattle wicket gate, so a vegetable plot
# can be closed with lineRun('hurdle', ...) on any length that's a multiple of 1.25, and entered by a wicket. Executed
# by families/lines/build.py into its own namespace (it uses the hurdle helpers), kept apart so other work on
# build.py doesn't collide with it.

def wicket_hurdle(x0, x1, top=0.86, foot=0.12):
    """A garden wicket: a light frame of split ash (two stiles, a top and a bottom rail, a brace) with a woven panel
    in it, hung on two withy rings, a wooden latch on the shutting stile. Lower than the hurdles round it."""
    y0, y1 = HY0 + 0.005, HY1 - 0.005
    p = [('wood', (x0, y0, foot), (x0 + 0.06, y1, top + 0.05), 'z'), ('wood', (x1 - 0.06, y0, foot), (x1, y1, top + 0.03), 'z'),
         ('wood', (x0 + 0.06, y0 - 0.01, top - 0.07), (x1 - 0.06, y1 + 0.01, top), 'x'), ('wood', (x0 + 0.06, y0 - 0.01, foot), (x1 - 0.06, y1 + 0.01, foot + 0.07), 'x'),
         ('pxz', 'wood.101', [(x0 + 0.06, foot + 0.07), (x1 - 0.06, foot + 0.07), (x1 - 0.06, top - 0.07), (x0 + 0.06, top - 0.07)], HY0 + 0.015, HY1 - 0.015, 3),
         ('beam', 'wood', (x0 + 0.12, foot + 0.10), (x1 - 0.12, top - 0.10), 0.05, (y1 + 0.005, y1 + 0.025))]
    p += [('wood', (x1 - 0.02, y1, 0.50), (x1 + 0.10, y1 + 0.04, 0.56), 'x')]                       # the latch bar, over the stake
    return p

def gate_wicket_parts():
    """gate_hurdle_wicket_a: two stakes at the short slot's ends, the wicket hung between them on withy rings, shut."""
    g_ = hurdle_post(-0.595, 1.12) + hurdle_post(0.595, 1.12) + wicket_hurdle(-0.52, 0.48)
    g_ += [('pxy', 'wood.101', octo(-0.56, HYC, 0.09, 0.06), z, z + 0.07) for z in (0.24, 0.74)]
    return g_

def garden_build(P):
    P.append(piece('hurdle_span_c', hurdle(-1.22, 1.22, top=1.01, tilt=-0.04, sails=11, hole=0.35)))   # new, the hazel still pale
    P.append(piece('hurdle_span_short_a', hurdle(-0.595, 0.595, sails=5, top=0.97)))
    P.append(piece('hurdle_end_a', hurdle_post(0.0, 1.12)))
    P.append(piece('gate_hurdle_wicket_a', gate_wicket_parts()))

def garden_meta(M):
    M['hurdle_span_c'] = span('hurdle', 2.5, 1.12, HD, HURDLE_FACES, base(0.0, -HD), variant_of='hurdle_span_a', note='a newer hurdle, eleven sails, a little taller, its top falling slightly to +X')
    M['hurdle_span_short_a'] = span('hurdle', 1.25, 1.06, HD, HURDLE_FACES, base(0.0, -HD), note='a half-length hurdle, five sails: fills the 1.25 left at a run\'s end')
    M['hurdle_end_a'] = {'slot': 'line_end', 'line': 'hurdle', 'size': [0.15, 1.12], 'origin': 'the run end on the panel line; symmetric, closes either end', 'faces': 'two-sided', 'decor': top(0, HYC, 1.12)}
    M['gate_hurdle_wicket_a'] = {'slot': 'line_gate', 'line': 'hurdle', 'size': [1.25, 1.12], 'depth': 0.20, 'open': ['left', 'right'], 'opening': 0.95, 'faces': 'two-sided',
        'decor': top(-0.595, HYC, 1.12) + top(0.595, HYC, 1.12),
        'note': 'replaces a short span: a garden wicket of split ash with a woven panel, hung on withy rings between two stakes, a latch on its +X stile, shut. For kitchen gardens fenced with hurdles'}
