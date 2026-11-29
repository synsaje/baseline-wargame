"""v2.6: 같은 100회에서 적응 구성 7개를 대조군과 비교(기준 전략 순위, 우위, 최선 집합 크기)."""
import os, csv, json, numpy as np
from core import POLS, PI, best_subset
import table2 as TB
R = '../results3'; BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}; SQ = PI['mid|mid|attrit|dual|base']
CF = [('exo', None), ('mimic50', 'A_mimic1.csv'), ('mimic85', 'A_mimic1.9.csv'), ('own', 'A_br.csv'), ('exo_l2', 'A_exo_lam2.csv'), ('mimic85_l2', 'A_mimic1.9_lam2.csv'), ('own_l2', 'A_br_lam2.csv')]
out = {}
for k, fn in CF:
    if fn is None: T = TB.load(os.path.join(TB.RES, 'A_table.csv'), 0)
    else:
        T = {s: np.full((len(POLS), 100), np.nan) for s in ('EC', 'BCS')}
        for r in csv.DictReader(open(os.path.join(R, fn), encoding='utf-8')): T[r['scn']][PI[r['pol']], int(r['rep'])] = float(r['npv'])
    out[k] = {}
    for s in ('EC', 'BCS'):
        M = T[s]; mu = M.mean(1); o = list(np.argsort(-mu)); b = PI[BASE[s]]; d = M[b] - M[SQ]
        lead, sub = best_subset(M)
        out[k][s] = dict(gain=float(d.mean()), se=float(d.std(ddof=1) / 10), rank=o.index(b) + 1, leader=POLS[o[0]], sub=len(sub), in_sub=bool(b in sub))
    print(k, {s: (round(out[k][s]['gain'], 2), out[k][s]['rank'], out[k][s]['sub'], out[k][s]['in_sub']) for s in out[k]})
json.dump(out, open(os.path.join(R, 'v26.json'), 'w'), ensure_ascii=False, indent=1)
