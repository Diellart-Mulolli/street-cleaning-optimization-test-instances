"""Run one team solver on one instance; print one JSON line (status, score, coverage, efficiency)."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from clipp.parser import parse_instance  # noqa: E402
from clipp.scoring import calculate_score  # noqa: E402
from clipp.validator import validate_solution  # noqa: E402


def solver(name):
    from clipp import (beam_search, bidirectional_search, divide_conquer, greedy_lookahead,
                       preprocessing_solver, recursive, recursive_enum)
    from clipp.dp import memo, memo_ls, simple
    from clipp.solver import solve
    return {'greedy': solve, 'preprocessing': preprocessing_solver.solve, 'recursive': recursive.solve,
            'recursive-enum': recursive_enum.solve, 'dp-simple': simple.solve, 'dp-memo': memo.solve,
            'dp-memo-ls': memo_ls.solve, 'greedy-lookahead': greedy_lookahead.solve,
            'beam-search': beam_search.solve, 'divide-conquer': divide_conquer.solve,
            'bidirectional': bidirectional_search.solve}[name]


def main():
    path, name = sys.argv[1], sys.argv[2]
    t0 = time.time()
    inst = parse_instance(path)
    try:
        sol = solver(name)(inst)
    except Exception as exc:
        print(json.dumps({'status': 'FAILED', 'note': f'{type(exc).__name__}: {exc}'[:300], 'seconds': round(time.time() - t0, 2)}))
        return
    errors = validate_solution(inst, sol)
    if errors:
        print(json.dumps({'status': 'INVALID', 'note': '; '.join(errors)[:300], 'seconds': round(time.time() - t0, 2)}))
        return
    s = calculate_score(inst, sol)
    print(json.dumps({'status': 'VALID', 'score': s.score, 'coverage': s.coverage, 'efficiency': s.efficiency,
                      'seconds': round(time.time() - t0, 2)}))


if __name__ == '__main__':
    main()
