"""Stage 2 selection: pick a balanced shortlist of real cities to build and harden.

From catalogue.jsonl (every real OSM city in the generator's regions), drop the 10 sent cities,
any city whose boundary overlaps a sent city, duplicate boundaries, and estimated sizes outside
150..150,000 junctions.  Then, per continent x size band cell, take up to PER_CELL cities in a
seeded spread order: each next pick maximises distance on the map and in log size from the
ones already picked, with a bonus for a country not yet used in the cell.

Writes data/pool-2026-12/shortlist.json.
"""
import json
import math
import random
import sqlite3
from pathlib import Path

from shapely.geometry import shape
from shapely.strtree import STRtree

GEN = Path('/home/fndr/Desktop/Algoritme Te Avancuara/Cleaning instances')
DATA = GEN / 'data'
POOL = DATA / 'pool-2026-12'
PER_CELL = 25
K, C = 0.8936, 0.8691          # log(junctions) = C + K log(ways), fitted on 1,005 built cities
BANDS = [('small', 150, 1000), ('medium', 1000, 5000), ('large', 5000, 10000), ('metropolis', 10000, 150000)]


def band(n):
    for name, lo, hi in BANDS:
        if lo <= n < hi:
            return name
    return None


def km(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    d = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(d))


def boundaries():
    out = {}
    db = sqlite3.connect(f"file:{DATA / 'jobs.sqlite'}?mode=ro", uri=True)
    for cid, meta in db.execute('SELECT id, meta FROM cities'):
        m = json.loads(meta)
        if m.get('boundary'):
            out[cid] = m['boundary']['geometry']
    for p in (DATA / 'regions').rglob('inventory.json'):
        for x in json.loads(p.read_text()):
            if x.get('boundary') and x['id'] not in out:
                out[x['id']] = x['boundary']['geometry']
    return out


def main():
    rows = [json.loads(l) for l in open(POOL / 'catalogue.jsonl')]
    geoms = boundaries()
    sent = [shape(geoms[r['id']]).buffer(0) for r in rows if r.get('sent')]
    tree = STRtree(sent)
    cells, seen_b = {}, set()
    dropped = {'sent': 0, 'overlaps_sent': 0, 'duplicate_boundary': 0, 'size': 0}
    for r in rows:
        if 'error' in r or r['ways_estimate'] == 0:
            dropped['size'] += 1; continue
        if r['sent']:
            dropped['sent'] += 1; continue
        if r['boundary_id'] in seen_b:
            dropped['duplicate_boundary'] += 1; continue
        seen_b.add(r['boundary_id'])
        g = shape(geoms[r['id']]).buffer(0)
        if any(g.intersection(sent[i]).area > 0.01 * min(g.area, sent[i].area) for i in tree.query(g)):
            dropped['overlaps_sent'] += 1; continue
        n = math.exp(C) * r['ways_estimate'] ** K
        b = band(n)
        if b is None:
            dropped['size'] += 1; continue
        r['junctions_estimate'] = round(n)
        cells.setdefault((r['continent'], b), []).append(r)
    rng = random.Random(20261217)
    short = []
    for (cont, b), cs in sorted(cells.items()):
        lo, hi = next((lo, hi) for name, lo, hi in BANDS if name == b)
        span = math.log(hi / lo)
        cs = sorted(cs, key=lambda r: r['id']); rng.shuffle(cs)
        chosen = [cs[0]]
        while len(chosen) < min(PER_CELL, len(cs)):
            used = {c['country'] for c in chosen}
            def gain(r):
                d = min(km((r['lon'], r['lat']), (c['lon'], c['lat'])) / 2000
                        + abs(math.log(r['junctions_estimate'] / c['junctions_estimate'])) / span for c in chosen)
                return d + (1.0 if r['country'] not in used else 0.0)
            rest = [r for r in cs if r not in chosen]
            chosen.append(max(rest, key=gain))
        for r in chosen:
            short.append({**r, 'band_estimate': b})
        print(f'{cont:18s} {b:11s} candidates {len(cs):5d} shortlisted {len(chosen):3d} countries {len({c["country"] for c in chosen})}')
    (POOL / 'shortlist.json').write_text(json.dumps({'dropped': dropped, 'cities': short}, ensure_ascii=False, indent=1))
    print(dropped, len(short))


if __name__ == '__main__':
    main()
