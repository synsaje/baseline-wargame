"""v3.1: 영 대조용 독립 성과표(rep 2000-2799, 기준 전략을 정한 0-1699와 겹치지 않음). python new_null.py gen | an"""
import os, sys, numpy as np
import table2 as TB
import sim2 as S
from core import panel, plurality, POLS, PI
BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}
if __name__ != '__main__': pass
elif sys.argv[1] == 'gen':
    for k in range(8):
        lo = 2000 + 100 * k; fn = os.path.join(TB.RES, f'N{k}.csv')
        if not os.path.exists(fn): TB.run([(s, p, r, 1.0) for s in S.SCN for p in POLS for r in range(lo, lo + 100)], fn)
else:
    import json
    T = {s: [] for s in S.SCN}
    for k in range(8):
        t = TB.load(os.path.join(TB.RES, f'N{k}.csv'), 2000 + 100 * k)
        for s in S.SCN: T[s].append(t[s])
    P = {s: np.concatenate(T[s], 1) for s in S.SCN}; rng = np.random.default_rng(31); out = {}
    for s in S.SCN:
        M = P[s]; bi = PI[BASE[s]]; pl = []; rk = []; either = []; tabs = 0
        for t in range(20):                       # 서로 겹치지 않는 40회 표 20개
            m = M[:, 40 * t:40 * t + 40]; mu = m.mean(1); lead = int(np.argmax(mu)); tabs += 1
            for _ in range(10):                   # 표마다 패널 시드 10개
                b, _ = plurality(panel(m, 60, seed=int(rng.integers(1e9))), mu)
                a = POLS[b] != BASE[s]; c = lead != bi; pl.append(a); rk.append(c); either.append(a or c)
        # 표 단위 구간: 표 20개의 비율 분산
        tab_ei = [float(np.mean(either[10 * i:10 * i + 10])) for i in range(20)]; tab_pl = [np.mean(pl[10 * i:10 * i + 10]) for i in range(20)]; tab_rk = [float(np.mean(rk[10 * i:10 * i + 10])) for i in range(20)]
        out[s] = dict(plurality_diff=float(np.mean(pl)), leader_diff=float(np.mean(rk)), either=float(np.mean(either)), n_tables=20, either_se=float(np.std(tab_ei, ddof=1) / np.sqrt(20)),
                      pl_se=float(np.std(tab_pl, ddof=1) / np.sqrt(20)), rk_se=float(np.std(tab_rk, ddof=1) / np.sqrt(20)))
        print(s, out[s])
    json.dump(out, open(os.path.join(TB.RES, 'v31_null.json'), 'w'), indent=1)
