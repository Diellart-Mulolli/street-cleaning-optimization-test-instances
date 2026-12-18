"""Stage 4: copy the 100 drawn cities to data/input/hardened_100_cities/<Country>-<City>/."""
import json
import re
import shutil
import unicodedata
from pathlib import Path

GEN = Path('/home/fndr/Desktop/Algoritme Te Avancuara/Cleaning instances')
POOL = GEN / 'data' / 'pool-2026-12'
DEST = Path('/home/fndr/Desktop/Algoritme Te Avancuara/street-cleaning-optimization/data/input/hardened_100_cities')


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-')


def main():
    draw = json.loads((POOL / 'draw.json').read_text())
    DEST.mkdir(parents=True, exist_ok=True)
    index = []
    for c in draw['cities']:
        folder = DEST / f"{c['country']}-{slug(c['name'])}"
        folder.mkdir(exist_ok=True)
        shutil.copyfile(POOL / 'cities' / c['id'] / 'instance.txt', folder / 'instance.txt')
        st = json.loads((POOL / 'cities' / c['id'] / 'streets.json').read_text())
        meta = {k: c[k] for k in ('id', 'name', 'country', 'continent', 'band', 'lon', 'lat', 'osm_url', 'boundary_id',
                                  'identity', 'junctions', 'streets', 'vehicles', 'time_limit', 'alpha', 'fleet',
                                  'mandatory_share_length', 'mandatory_streets', 'promoted_streets', 'score_cap',
                                  'road_classes', 'origin', 'scaling', 'sha256', 'normalised_sha256', 'sent_street_overlap')}
        meta['osm_node_ids'] = st.get('node_ids') or json.loads((GEN / 'data' / 'whole-city' / c['id'] / 'instance.json').read_text())['node_ids']; meta['osm_way_per_street'] = st['ways']; meta['highway_per_street'] = st['highway']
        meta['attribution'] = '© OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright'
        (folder / 'instance.json').write_text(json.dumps(meta, ensure_ascii=False))
        index.append({'folder': folder.name, **{k: meta[k] for k in ('id', 'name', 'country', 'continent', 'band', 'lon', 'lat',
                                                                       'junctions', 'streets', 'vehicles', 'time_limit',
                                                                       'score_cap', 'sent_street_overlap', 'osm_url')}})
    (DEST / 'catalog.json').write_text(json.dumps({'cities': index}, ensure_ascii=False, indent=1))
    print(len(index), len({i['folder'] for i in index}))


if __name__ == '__main__':
    main()
