import sys, json, numpy as np
sys.stdout.reconfigure(encoding='utf-8')
import sim2 as S, table2 as TB
from core import *
T = TB.load('../results2/A_table.csv', 0)
out = {}
for si, s in enumerate(S.SCN):
    M = T[s]; mu = M.mean(1); pk = panel(M, 60, seed=11 + si)
    b, sh = plurality(pk, mu); lead, sub = best_subset(M)
    c = np.bincount(pk, minlength=NP); o = np.argsort(-c)[:5]
    print(s, 'baseline', POLS[b], 'share', round(sh, 3), 'NPV', round(mu[b], 2), '| NPV leader', POLS[lead], round(mu[lead], 2), '| subset n', len(sub), '| effN', round(effn(pk), 1))
    print('   panel top5', [(POLS[i], int(c[i])) for i in o]); print('   subset', [POLS[i] for i in sub][:12])
    out[s] = dict(base=POLS[b], lead=POLS[lead], sub=[POLS[i] for i in sub], top5=[POLS[i] for i in np.argsort(-mu)[:5]])
json.dump(out, open('../results2/a1.json', 'w', encoding='utf-8'), ensure_ascii=False)
