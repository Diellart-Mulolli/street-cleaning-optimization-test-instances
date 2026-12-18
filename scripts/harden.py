"""Hardening used for the "no team model above 0.5" instances, and the analytic score cap.

Rules (same as data/input/hardened_instances/README.md):
1. 75 % of the length of the cleanable streets (M + O) is mandatory.  Existing mandatory
   streets stay; others are promoted by OSM road class from the top (motorway, trunk, primary,
   secondary, tertiary, unclassified; *_link counts as its parent class), then residential in a
   fixed hashed order, then any remaining class in a fixed hashed order, until 75 % is reached.
2. T and C by scaling-policy-v3 (clipp_osm.scaling.scale) on the hardened instance.
3. Every vehicle is a large truck (L); alpha is 0.4.

Cap: the highest score any valid solution could reach, ignoring time and fleet: every mandatory
street plus every optional street whose cleaning raises the score (with L trucks a street of
requirement r wastes (30 - r) * km).  The score is linear in the chosen set, so this is exact
as an upper bound for every solver.
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, '/home/fndr/Desktop/Algoritme Te Avancuara/Cleaning instances')
from clipp_osm.scaling import scale  # noqa: E402

MANDATORY_SHARE = 0.75
ALPHA = 0.4
TOP = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified']


def _rank(highway):
    h = (highway or '').removesuffix('_link')
    if h in TOP:
        return TOP.index(h)
    return len(TOP) if h == 'residential' else len(TOP) + 1


def _key(i, highway, way, seed=42):
    h = int(hashlib.sha256(f'{seed}:harden:{way}:{i}'.encode()).hexdigest(), 16)
    r = _rank(highway)
    return (r, h if r >= len(TOP) else 0, i)


def cap_of(rows, alpha=ALPHA, capacity=30):
    """rows: list of (category, length, requirement)."""
    elig = [(c, l, r) for c, l, r in rows if c in ('M', 'O')]
    lmax = sum(l for _, l, _ in elig)
    wmax = sum((30 - r) * l / 1000 for _, l, r in elig)
    if lmax == 0:
        return None
    cov = eff_loss = 0.0
    for c, l, r in elig:
        dc = l / lmax
        dw = ((capacity - r) * l / 1000) / wmax if wmax else 0.0
        if c == 'M' or alpha * dc - (1 - alpha) * dw > 0:
            cov += dc; eff_loss += dw
    return alpha * cov + (1 - alpha) * (1 - eff_loss)


def harden(text, highways, ways, relaxed=True):
    """text: instance from the generator; highways/ways: OSM highway tag and way id per street."""
    lines = text.rstrip('\n').split('\n')
    head = lines[0].split()
    m = int(head[1])
    rows = [l.split() for l in lines[1:m + 1]]
    assert len(highways) == m == len(ways)
    total = sum(int(r[4]) for r in rows if r[5] in ('M', 'O'))
    have = sum(int(r[4]) for r in rows if r[5] == 'M')
    order = sorted((i for i, r in enumerate(rows) if r[5] == 'O'), key=lambda i: _key(i, highways[i], ways[i]))
    promoted = 0
    for i in order:
        if have >= MANDATORY_SHARE * total:
            break
        rows[i][5] = 'M'; have += int(rows[i][4]); promoted += 1
    body = '\n'.join(' '.join(r) for r in rows)
    staged = '\n'.join([' '.join(head), body, lines[m + 1]]) + '\n'
    scaled, _witness, meta = scale(staged, relaxed=relaxed)
    sl = scaled.rstrip('\n').split('\n')
    h = sl[0].split()
    c = int(h[3])
    h[5] = str(ALPHA)
    out = '\n'.join([' '.join(h), *sl[1:m + 1], ' '.join(['L'] * c)]) + '\n'
    cap = cap_of([(r[5], int(r[4]), int(r[6])) for r in rows])
    info = {'mandatory_share_length': have / total if total else None, 'promoted_streets': promoted,
            'mandatory_streets': sum(r[5] == 'M' for r in rows), 'time_limit': int(h[2]), 'vehicles': c,
            'alpha': ALPHA, 'fleet': 'all L', 'score_cap': cap,
            'scaling': {k: meta[k] for k in ('version', 'junctions', 'workload_hours', 'fleet_formula', 'time',
                                             'feasibility', 'feasibility_reason', 'within_standard_bounds')}}
    return out, info
