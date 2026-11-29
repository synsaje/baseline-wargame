"""경쟁사 적응 성과표: python table3.py <mode> [riv_s]   mode = exo | mimic | br  → results3/A_<tag>.csv (rep 0-99)"""
import csv, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import sim3 as S
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', 'results3'); os.makedirs(RES, exist_ok=True)
PS = S.policy_space(); POLS = list(PS)


def task(a):
    scn, pol, rep, riv, rs, lam = a
    return (scn, pol, rep, lam, round(S.run_one(scn, PS[pol], rep, lam=lam, riv=riv, riv_s=rs)['npv'], 5))


if __name__ == '__main__':
    riv = sys.argv[1]; rs = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    tag = riv if riv != 'mimic' else f'mimic{rs:g}'
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0; hi = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    lam = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    if lo: tag += f'_r{lo}'
    if lam != 1.0: tag += f'_lam{lam:g}'
    fn = os.path.join(RES, f'A_{tag}.csv'); t0 = time.time()
    tasks = [(s, p, r, riv, rs, lam) for s in S.SCN for p in POLS for r in range(lo, hi)]
    with ProcessPoolExecutor(14) as ex: rows = list(ex.map(task, tasks, chunksize=200))
    with open(fn, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['scn', 'pol', 'rep', 'lam', 'npv']); w.writerows(rows)
    print(tag, len(rows), f'{time.time()-t0:.0f}s', flush=True)
