"""Run all 11 team solvers on every drawn instance (15-minute cap each), resumable.

Usage: run_models.py <instances_root> <results.csv> [parallel]
Each instance is <instances_root>/<folder>/instance.txt.  Results are appended as they finish;
rows already in the CSV are skipped.  Small instances first.
"""
import csv
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALGOS = ['greedy', 'preprocessing', 'recursive', 'recursive-enum', 'dp-simple', 'dp-memo', 'dp-memo-ls',
         'greedy-lookahead', 'beam-search', 'divide-conquer', 'bidirectional']
CAP = 900
FIELDS = ['instance', 'algorithm', 'status', 'score', 'coverage', 'efficiency', 'seconds', 'note']


def run(job):
    folder, algo = job
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, str(HERE / 'run_one.py'), str(folder / 'instance.txt'), algo],
                           capture_output=True, text=True, timeout=CAP)
        line = (p.stdout.strip().splitlines() or [''])[-1]
        r = json.loads(line) if line.startswith('{') else {'status': 'FAILED', 'note': (p.stderr or p.stdout)[-300:]}
    except subprocess.TimeoutExpired:
        r = {'status': 'TIMEOUT', 'seconds': CAP}
    r.setdefault('seconds', round(time.time() - t0, 2))
    return {'instance': folder.name, 'algorithm': algo, **{k: r.get(k, '') for k in FIELDS[2:]}}


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    par = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    done = set()
    if out.exists():
        done = {(r['instance'], r['algorithm']) for r in csv.DictReader(open(out))}
    folders = sorted((p.parent for p in root.glob('*/instance.txt')), key=lambda f: os.path.getsize(f / 'instance.txt'))
    jobs = [(f, a) for f in folders for a in ALGOS if (f.name, a) not in done]
    new = not out.exists()
    with open(out, 'a', newline='') as fh, ThreadPoolExecutor(par) as ex:
        w = csv.DictWriter(fh, FIELDS)
        if new:
            w.writeheader()
        futs = [ex.submit(run, j) for j in jobs]
        for i, fut in enumerate(as_completed(futs), 1):
            row = fut.result(); w.writerow(row); fh.flush()
            print(i, len(jobs), row['instance'], row['algorithm'], row['status'], row['score'], flush=True)


if __name__ == '__main__':
    main()
