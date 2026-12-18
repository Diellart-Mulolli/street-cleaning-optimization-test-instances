"""Stage 1 of the city pool: a catalogue of every real OSM city the generator knows.

Sources: every region inventory (OSM place nodes with a wikidata identity and an OSM boundary
polygon) plus the cities already in jobs.sqlite.  For each city we record continent, country,
centre, boundary area and a fast size estimate (road ways whose bbox centre lies inside the
boundary, read from the region's R-tree index), calibrated later against built cities.

Writes <Cleaning instances>/data/pool-2026-12/catalogue.jsonl.  Read-only on everything else.
Run with the generator's venv python.
"""
import json
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pyproj import Geod
from shapely.geometry import shape, Point
from shapely.prepared import prep

GEN = Path('/home/fndr/Desktop/Algoritme Te Avancuara/Cleaning instances')
DATA = GEN / 'data'
OUT = DATA / 'pool-2026-12'
GEOD = Geod(ellps='WGS84')
SENT = {'node-2885136501': 'Prishtina', 'node-6968827': 'Ljubljana', 'relation-6654047': 'Presheva',
        'node-170792214': 'Shkupi', 'node-1835254686': 'Tirana', 'node-192271967': 'Ulqini',
        'node-261833893': 'Johannesburg', 'node-61785451': 'New-York', 'node-13766899': 'Sydney',
        'node-17328659': 'Vienna'}


def region_cities(region):
    inv = json.loads((DATA / 'regions' / region / 'inventory.json').read_text())
    return [c for c in inv if not c.get('gap') and c.get('boundary')]


def estimate(args):
    region, cities = args
    db = sqlite3.connect(f"file:{DATA / 'regions' / region / 'index.sqlite'}?mode=ro", uri=True)
    out = []
    for c in cities:
        try:
            poly = shape(c['boundary']['geometry'])
            if not poly.is_valid:
                poly = poly.buffer(0)
            pp = prep(poly)
            x0, y0, x1, y1 = poly.bounds
            rows = db.execute('SELECT minx,maxx,miny,maxy FROM road_bounds WHERE minx<=? AND maxx>=? AND miny<=? AND maxy>=?',
                              (x1, x0, y1, y0)).fetchall()
            ways = sum(1 for a, b, cmin, cmax in rows if pp.contains(Point((a + b) / 2, (cmin + cmax) / 2)))
            area = abs(GEOD.geometry_area_perimeter(poly)[0]) / 1e6
            out.append({'id': c['id'], 'name': c['name'], 'country': c['country'], 'region': region,
                        'continent': region.split('/')[0], 'identity': c.get('identity'), 'place': c.get('place'),
                        'lon': float(c['lon']), 'lat': float(c['lat']), 'boundary_id': c['boundary'].get('osm_id'),
                        'area_km2': round(area, 3), 'ways_estimate': ways, 'sent': c['id'] in SENT})
        except Exception as exc:  # broken boundary: record, never guess
            out.append({'id': c['id'], 'name': c.get('name'), 'region': region, 'error': repr(exc)[:200]})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    regions = sorted(str(p.parent.relative_to(DATA / 'regions')) for p in (DATA / 'regions').rglob('inventory.json'))
    db = sqlite3.connect(f"file:{DATA / 'jobs.sqlite'}?mode=ro", uri=True)
    known = {}
    for cid, region, meta in db.execute('SELECT id, region, meta FROM cities'):
        m = json.loads(meta)
        if m.get('boundary'):
            known[cid] = (region, m)
    jobs, seen = [], set()
    for region in regions:
        cs = [c for c in region_cities(region) if c['id'] not in seen]
        seen.update(c['id'] for c in cs)
        extra = [m for cid, (r, m) in known.items() if r == region and cid not in seen]
        seen.update(m['id'] for m in extra)
        allc = cs + extra
        for i in range(0, len(allc), 40):
            jobs.append((region, allc[i:i + 40]))
    # cities in jobs.sqlite whose region has no inventory
    for cid, (r, m) in known.items():
        if cid not in seen and (DATA / 'regions' / r / 'index.sqlite').exists():
            jobs.append((r, [m])); seen.add(cid)
    n = 0
    with open(OUT / 'catalogue.jsonl', 'w') as f, ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 12) as ex:
        for res in ex.map(estimate, jobs):
            for r in res:
                f.write(json.dumps(r, ensure_ascii=False) + '\n'); n += 1
            print(n, flush=True)


if __name__ == '__main__':
    main()
