"""The kit's own changes to rig48's looks, applied over the snapshot (rig48_clips.json) before anything is built.

rig48 drew each look for a 48 px sprite. As 3D figures the game also shows them at its farthest zoom, about 17 px tall,
where four of them ran together: the Mystic's and Ebbkeeper's teals, the Arcanist's and Bard's purples. Each pair is now
apart by value and silhouette as well as hue (headgear and the weapon's shape help most at that size):
- Ebbkeeper: the shawl and sea-glass cowl in her class coral over the dark robe (rig48 had them in tide teal, the Mystic's
  colour); her water stays teal. A coral block on the shoulders over a dark column.
- Mystic: longer, brighter twin blades: two light diagonals off a light teal figure.
- Arcanist: a violet pointed hood over the light lilac mantle: the only peaked head in the roster.
- Bard: the doublet a step lighter and pinker, the beret wider, the feather longer: a light figure under a big pale hat,
  against the Arcanist's dark one.
Keep these small and say why; a change to a look itself belongs in new-game's rig48."""

def _mats(look, **ramps):
    for name, ramp in ramps.items():
        look['geom']['mats'][name] = dict(look['geom']['mats'].get(name, {}), ramp=ramp)
        for a in (look.get('armors') or {}).values():
            if name in (a.get('mats') or {}): a['mats'][name] = dict(a['mats'][name], ramp=ramp)

def _pieces(look, region, kit):
    for t in ('light', 'medium', 'heavy'):
        for p in ((look['regions'][region][t] or {}).get('geom') or {}).get('pieces', []):
            if p['kit'] == kit: yield t, p

def ebbkeeper(look):
    _mats(look, shawl=['ebbkeeper0', 'ebbkeeper1', 'ebbkeeper2', 'ebbkeeper3'], seaglass=['ebbkeeper1', 'ebbkeeper2', 'ebbkeeper3', 'ebbkeeper4'],
          slate=['ebbkeeper0', 'ebbkeeper0', 'ebbkeeper1', 'ebbkeeper2'])   # the heavy cowl: coral gone dark, not grey-teal

def mystic(look):
    look['items']['blade']['geom'].update(L=9.5, w=0.95)
    _mats(look, edge=['stone4', 'bone', 'bone', 'bone'])

def arcanist(look):
    _mats(look, hood=['arcanist0', 'arcanist1', 'arcanist2', 'arcanist3'])   # its own colour: the silk and starweave coats are near black
    hood = [{'kit': 'helm', 'm': 'hood', 'at': [0, 0.35, -0.3], 'grow': [0.5, 0.45, 0.55], 'k': 8, 'mask': {'window': {'z': 0, 'x': 0.75, 'y': 0.45}}},
            {'kit': 'tip', 'm': 'hood', 'at': [0, 0.85, -0.45], 'L': 5.0, 'r': 1.35, 'flop': 0.2}]
    for t in ('light', 'medium', 'heavy'):
        look['regions']['head'][t]['geom']['pieces'] = hood + look['regions']['head'][t]['geom']['pieces']

def bard(look):
    _mats(look, plum=['bard1', 'bard2', 'bard3', 'bard4'], sleeve=['bard1', 'bard2', 'bard3', 'bard3'])
    for t, p in _pieces(look, 'head', 'helm'):
        if p.get('m') == 'beret': p['grow'] = [p['grow'][0] + 0.6, p['grow'][1], p['grow'][2] + 0.6]
    for t, p in _pieces(look, 'head', 'tip'):
        if p.get('m') == 'feather': p['L'] = p.get('L', 3.2) * 1.4; p['r'] = p.get('r', 1.0) * 1.15

TUNE = {'ebbkeeper': ebbkeeper, 'mystic': mystic, 'arcanist': arcanist, 'bard': bard}

def apply(looks):
    for lk, fn in TUNE.items():
        if lk in looks: fn(looks[lk]['look'])
