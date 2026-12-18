"""Stage 2 of the pool: build one whole-city CLIPP instance for a real OSM city and harden it.

Same generator path as scripts/build-whole-city-instances.py in the generator repo (extract ->
main strongly connected network -> one whole-city part -> generate with seed 42, alpha 0.5,
20 % mandatory, scaling-policy-v3), then harden.harden().  Cities already built in
data/whole-city/ are reused as they are (their roads.geojson gives the OSM tags).

Usage: build_city.py <city_id> [<city_id> ...]   (writes data/pool-2026-12/cities/<id>/)
"""
import json
import sqlite3
import sys
import time
import traceback
from pathlib import Path

GEN = Path('/home/fndr/Desktop/Algoritme Te Avancuara/Cleaning instances')
sys.path.insert(0, str(GEN))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clipp_osm.connectivity import ensure_connected  # noqa: E402
from clipp_osm.graph import districts, extract  # noqa: E402
from clipp_osm.scenario import generate  # noqa: E402
from harden import harden  # noqa: E402

DATA = GEN / 'data'
POOL = DATA / 'pool-2026-12'
UNBOUNDED = 10 ** 9


def city_record(cid):
    db = sqlite3.connect(f"file:{DATA / 'jobs.sqlite'}?mode=ro", uri=True)
    row = db.execute('SELECT meta FROM cities WHERE id=?', (cid,)).fetchone()
    if row:
        return json.loads(row[0])
    for p in sorted((DATA / 'regions').rglob('inventory.json')):
        for x in json.loads(p.read_text()):
            if x['id'] == cid and not x.get('gap'):
                x.setdefault('region', str(p.parent.relative_to(DATA / 'regions')))
                return x
    raise KeyError(cid)


def existing(cid):
    w = DATA / 'whole-city' / cid
    roads = DATA / 'output' / cid / 'roads.geojson'
    if not (w / 'instance.txt').exists() or not roads.exists():
        return None
    meta = json.loads((w / 'instance.json').read_text())
    feats = {f['properties']['id']: f['properties'] for f in json.loads(roads.read_text())['features']}
    if any(r not in feats for r in meta['road_ids']):
        return None
    text = (w / 'instance.txt').read_text()
    hw = [feats[r]['tags'].get('highway') for r in meta['road_ids']]
    ways = [feats[r]['way'] for r in meta['road_ids']]
    return text, hw, ways, meta['road_ids'], 'data/whole-city (built 2026-11, reused)', meta['node_ids']


def fresh(city):
    graph = ensure_connected(extract(city, DATA, 20.0), 'remove', speed=20.0)
    parts = list(districts(graph, target=UNBOUNDED, max_nodes=UNBOUNDED, max_edges=UNBOUNDED, max_service=UNBOUNDED))
    if len(parts) != 1:
        raise RuntimeError(f'expected one connected network, got {len(parts)}')
    text, _sol, meta = generate(graph, parts[0], 42, .5, 28800, .2,
                                {'max_vehicles': 10000, 'relaxed_scaling': True, 'scaling_mode': 'auto', 'strict_budget': False})
    roads = graph['roads']
    hw = [roads[i].get('tags', {}).get('highway') for i in meta['road_ids']]
    ways = [roads[i]['way'] for i in meta['road_ids']]
    return text, hw, ways, meta['road_ids'], 'built 2026-12 from the cached Geofabrik extract', meta['node_ids']


def build(cid):
    out = POOL / 'cities' / cid
    if (out / 'summary.json').exists():
        return json.loads((out / 'summary.json').read_text())
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    city = city_record(cid)
    got = existing(cid) or fresh(city)
    text, hw, ways, road_ids, origin, node_ids = got
    hard, info = harden(text, hw, ways)
    n, m = map(int, hard.split(None, 2)[:2])
    classes = {}
    for h in hw:
        k = (h or 'unknown').removesuffix('_link'); classes[k] = classes.get(k, 0) + 1
    (out / 'instance.txt').write_text(hard, encoding='ascii')
    (out / 'source_instance.txt').write_text(text, encoding='ascii')
    (out / 'streets.json').write_text(json.dumps({'road_ids': road_ids, 'ways': ways, 'highway': hw, 'node_ids': node_ids}))
    summary = {'id': cid, 'name': city.get('name'), 'country': city.get('country'), 'region': city.get('region'),
               'lon': float(city['lon']), 'lat': float(city['lat']), 'osm_url': city.get('osm_url'),
               'boundary_id': (city.get('boundary') or {}).get('osm_id'), 'identity': city.get('identity'),
               'junctions': n, 'streets': m, 'road_classes': classes, 'origin': origin, **info,
               'seconds': round(time.time() - t0, 1)}
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    return summary


if __name__ == '__main__':
    for cid in sys.argv[1:]:
        try:
            s = build(cid)
            print(cid, s['junctions'], round(s['score_cap'] or 0, 4), s['seconds'], flush=True)
        except Exception as exc:
            (POOL / 'cities' / cid).mkdir(parents=True, exist_ok=True)
            (POOL / 'cities' / cid / 'error.txt').write_text(traceback.format_exc())
            print(cid, 'ERROR', repr(exc)[:200], flush=True)
