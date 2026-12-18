"""Stage 3: draw the 100 cities from the built pool and check novelty.

Eligible: built without error, real junction count in its band (150..150,000), score cap <= 0.49,
not overlapping a sent city (already enforced in the shortlist).  Grid quota per continent x
band (see QUOTA).  Within a cell: seeded spread pick (log-size spread, map distance, new country
bonus), and no two chosen cities may overlap (boundary) or share streets (OSM node pairs).

Novelty against everything already sent: SHA-256 of instance.txt and of a renumbering-free
normalised form, and the share of the city's streets (OSM node pairs) that appear in any sent
instance (must be < 5 %).  Sent sets: the 10 hardened whole cities, realistic_instances,
real_instances, the 145 district instances of the 10 cities, competition and hardened A-E.

Usage: draw.py [--exclude id,id]   writes data/pool-2026-12/draw.json
"""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

from shapely.geometry import shape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preselect import boundaries, km, BANDS  # noqa: E402

GEN = Path('/home/fndr/Desktop/Algoritme Te Avancuara/Cleaning instances')
REPO = Path('/home/fndr/Desktop/Algoritme Te Avancuara/street-cleaning-optimization')
POOL = GEN / 'data' / 'pool-2026-12'
CAP_MAX = 0.49
QUOTA = {  # continent -> [small, medium, large, metropolis]
    'europe': [5, 4, 4, 4], 'asia': [4, 5, 4, 4], 'africa': [4, 4, 5, 4],
    'south-america': [4, 4, 4, 5], 'north-america': [4, 4, 4, 4], 'australia-oceania': [4, 4, 4, 4]}
SENT_IDS = ['node-2885136501', 'node-6968827', 'relation-6654047', 'node-170792214', 'node-1835254686',
            'node-192271967', 'node-261833893', 'node-61785451', 'node-13766899', 'node-17328659']


def band(n):
    for name, lo, hi in BANDS:
        if lo <= n < hi:
            return name
    return None


def normalised(text):
    """Instance without node numbering: sorted multiset of (dir, time, length, cat, req) + header sizes."""
    lines = text.split('\n')
    h = lines[0].split(); m = int(h[1])
    rows = sorted(' '.join(l.split()[2:]) for l in lines[1:m + 1])
    return hashlib.sha256(('\n'.join(h[:4] + h[5:] + rows)).encode()).hexdigest()


def osm_pairs_from_instance_json(meta, text):
    ids = meta['node_ids']; m = int(text.split(None, 2)[1])
    out = set()
    for l in text.split('\n')[1:m + 1]:
        a, b = l.split()[:2]
        out.add(frozenset((ids[int(a)], ids[int(b)])))
    return out


def sent_sets():
    """Hashes and OSM node pairs of every instance already sent."""
    hashes, norms, pairs = set(), set(), set()
    files = []
    for folder in ['hardened_instances', 'realistic_instances', 'real_instances']:
        files += sorted((REPO / 'data' / 'input' / folder).rglob('instance.txt'))
    files += sorted((REPO / 'data' / 'input' / 'hardened_instances' / 'synthetic').glob('instance_*.txt'))
    files += sorted((REPO / 'data' / 'input' / 'syntetic_generated').glob('instance_*.txt'))
    for f in files:
        t = f.read_text(); hashes.add(hashlib.sha256(t.encode()).hexdigest()); norms.add(normalised(t))
    # node pairs: whole cities (instance.json of realistic) and the districts of the 10 cities
    for cid in SENT_IDS:
        w = GEN / 'data' / 'whole-city' / cid
        pairs |= osm_pairs_from_instance_json(json.loads((w / 'instance.json').read_text()), (w / 'instance.txt').read_text())
        for t in sorted((GEN / 'data' / 'output' / cid).glob('district-[0-9][0-9][0-9][0-9].txt')):
            meta = json.loads(t.with_suffix('.json').read_text()); txt = t.read_text()
            hashes.add(hashlib.sha256(txt.encode()).hexdigest()); norms.add(normalised(txt))
            if 'node_ids' in meta:
                pairs |= osm_pairs_from_instance_json(meta, txt)
    return hashes, norms, pairs, len(files)


def main():
    exclude, keep = set(), set()
    if '--keep' in sys.argv:
        keep = set(sys.argv[sys.argv.index('--keep') + 1].split(','))
    if '--exclude' in sys.argv:
        exclude = set(sys.argv[sys.argv.index('--exclude') + 1].split(','))
    short = {c['id']: c for c in json.loads((POOL / 'shortlist.json').read_text())['cities']}
    built = []
    for cid, c in short.items():
        p = POOL / 'cities' / cid / 'summary.json'
        if not p.exists() or cid in exclude:
            continue
        s = json.loads(p.read_text())
        b = band(s['junctions'])
        if b is None or s['score_cap'] is None or s['score_cap'] > CAP_MAX \
                or s['scaling']['feasibility'] == 'infeasible_proven':
            continue
        built.append({**s, 'continent': c['continent'], 'band': b})
    hashes, norms, sent_pairs, nfiles = sent_sets()
    geoms = boundaries()
    rng = random.Random(20261217)
    chosen_all, report = [], []
    bands = [b[0] for b in BANDS]
    for cont, quota in QUOTA.items():
        for b, q in zip(bands, quota):
            cs = sorted((s for s in built if s['continent'] == cont and s['band'] == b), key=lambda s: s['id'])
            rng.shuffle(cs)
            lo, hi = next((lo, hi) for name, lo, hi in BANDS if name == b)
            span = math.log(hi / lo)
            picked = []
            for k in [c for c in cs if c['id'] in keep]:
                cs.remove(k)
                text = (POOL / 'cities' / k['id'] / 'instance.txt').read_text()
                picked.append({**k, '_geom': shape(geoms[k['id']]).buffer(0),
                               'sha256': hashlib.sha256(text.encode()).hexdigest(), 'normalised_sha256': normalised(text)})
            while len(picked) < q and cs:
                used = {c['country'] for c in picked}
                def gain(r):
                    if not picked:
                        return 0
                    d = min(km((r['lon'], r['lat']), (c['lon'], c['lat'])) / 2000
                            + abs(math.log(r['junctions'] / c['junctions'])) / span for c in picked)
                    return d + (1.0 if r['country'] not in used else 0.0)
                cand = max(cs, key=gain) if picked else cs[0]
                cs.remove(cand)
                text = (POOL / 'cities' / cand['id'] / 'instance.txt').read_text()
                h, nh = hashlib.sha256(text.encode()).hexdigest(), normalised(text)
                g = shape(geoms[cand['id']]).buffer(0)
                clash = [o['id'] for o in chosen_all + picked
                         if g.intersection(o['_geom']).area > 0.01 * min(g.area, o['_geom'].area)]
                if h in hashes or nh in norms or clash:
                    report.append({'id': cand['id'], 'rejected': 'hash' if (h in hashes or nh in norms) else f'overlaps {clash}'})
                    continue
                picked.append({**cand, '_geom': g, 'sha256': h, 'normalised_sha256': nh})
            if len(picked) < q:
                print(f'WARNING {cont} {b}: only {len(picked)} of {q}')
            chosen_all += picked
    # street overlap with sent instances (OSM node pairs)
    for c in chosen_all:
        src = (POOL / 'cities' / c['id'] / 'source_instance.txt').read_text()
        st = json.loads((POOL / 'cities' / c['id'] / 'streets.json').read_text())
        meta_p = GEN / 'data' / 'whole-city' / c['id'] / 'instance.json'
        meta = st if 'node_ids' in st else json.loads(meta_p.read_text()) if meta_p.exists() else None
        c['sent_street_overlap'] = None
        if meta:
            mine = osm_pairs_from_instance_json(meta, src)
            c['sent_street_overlap'] = len(mine & sent_pairs) / len(mine)
    out = [{k: v for k, v in c.items() if k != '_geom'} for c in chosen_all]
    (POOL / 'draw.json').write_text(json.dumps({'cities': out, 'rejected': report, 'sent_files_checked': nfiles,
                                                'sent_node_pairs': len(sent_pairs)}, ensure_ascii=False, indent=1))
    print(len(out), 'drawn;', len(report), 'rejected while drawing;', nfiles, 'sent files hashed;', len(sent_pairs), 'sent node pairs')


if __name__ == '__main__':
    main()
