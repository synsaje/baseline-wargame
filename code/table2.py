"""성과표 생성: 전략 대안 244 x 시나리오 2 x 100회(워게임). python table.py A|V  (A: rep 0-99, V: rep 100-199)"""
import csv, os, sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sim2 as S
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', 'results2'); os.makedirs(RES, exist_ok=True)
PS = S.policy_space(); POLS = list(PS)

def task(a):
    scn, pol, rep, lam = a
    return (scn, pol, rep, lam, round(S.run_one(scn, PS[pol], rep, lam)['npv'], 5))

def run(tasks, fn, workers=14):
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        rows = list(ex.map(task, tasks, chunksize=max(1, len(tasks) // (workers * 10))))
    with open(fn + '.tmp', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['scn', 'pol', 'rep', 'lam', 'npv']); w.writerows(rows)
    os.replace(fn + '.tmp', fn); print(os.path.basename(fn), len(rows), f'{time.time()-t0:.0f}s', flush=True)

def load(fn, lo):
    T = {s: np.full((len(POLS), 100), np.nan) for s in S.SCN}; pi = {p: i for i, p in enumerate(POLS)}
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        T[r['scn']][pi[r['pol']], int(r['rep']) - lo] = float(r['npv'])
    return T

if __name__ == '__main__':
    k = sys.argv[1]; lo = {'A': 0, 'V': 100}[k]
    fn = os.path.join(RES, f'{k}_table.csv')
    if not os.path.exists(fn): run([(s, p, r, 1.0) for s in S.SCN for p in POLS for r in range(lo, lo + 100)], fn)
    T = load(fn, lo)
    for s in S.SCN:
        mu = T[s].mean(1); o = np.argsort(-mu)
        print(s, 'top8:'); [print('  ', POLS[i], round(mu[i], 2)) for i in o[:8]]
        print('   worst', POLS[o[-1]], round(mu[o[-1]], 2), ' status quo', round(mu[POLS.index('mid|mid|attrit|dual|base')], 2), ' adaptive', round(mu[POLS.index('adaptive')], 2))
        # 차원별 주변 평균
        for d, names in enumerate([S.PRICE, S.AUTO, S.WORK, S.SRC, S.RES]):
            m = [np.mean([mu[i] for i, p in enumerate(POLS[:-1]) if p.split('|')[d] == n]) for n in names]
            print('   dim', d, dict(zip(names, np.round(m, 2))))
