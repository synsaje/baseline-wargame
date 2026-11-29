"""v3.0: (1) 민감도 영 대조(교란 없는 40회 표의 최빈 이탈 기저율), (2) 표 6 선택-평가 분리 손실, (3) 표 5b 쌍체 표준오차.
python v30_extra.py → results2/v30_extra.json"""
import os, csv, json, numpy as np, pandas as pd
import global_sens as G
from global_sens import S
from core import panel, plurality, POLS, PI
RES = G.RES; BASE = G.BASE; SQ = PI[G.SQ]
out = {}
# (1) 영 대조
rng = np.random.default_rng(30); null = {}
for s in S.SCN:
    M = G.P[s]; bi = PI[BASE[s]]; pl = []; rk = []; both = []
    for t in range(300):
        idx = rng.choice(M.shape[1], 40, replace=False); m = M[:, idx]; mu = m.mean(1)
        b, _ = plurality(panel(m, 60, seed=int(rng.integers(1e9))), mu)
        a = POLS[b] != BASE[s]; c = int(np.argmax(mu)) != bi
        pl.append(a); rk.append(c); both.append(a or c)
    null[s] = dict(plurality_diff=float(np.mean(pl)), leader_diff=float(np.mean(rk)), either=float(np.mean(both)), n=300)
    print('null', s, null[s])
out['null'] = null
# (2) 선택-평가 분리
X = pd.read_csv(os.path.join(RES, 'S_sens.csv')); ho = {}
for (par, s), g in X.groupby(['par', 'scn']):
    piv = g.pivot(index='rep', columns='pol', values='npv'); reps = piv.index.values
    base = BASE[s]; A_ = piv.loc[reps[::2]]; B_ = piv.loc[reps[1::2]]; ds = []
    for sel, ev in ((A_, B_), (B_, A_)):
        lead = sel.mean().idxmax(); ds.append((ev[lead] - ev[base]).values)
    d = np.concatenate(ds); ho[f'{par}|{s}'] = dict(loss=float(d.mean()), se=float(d.std(ddof=1) / np.sqrt(len(d))))
out['heldout'] = ho
# (3) 표 5b 쌍체 표준오차
import table2 as TB
R3 = os.path.join(HERE := os.path.dirname(os.path.abspath(__file__)), '..', 'results3')
def load(fn):
    T = {s: np.full((len(POLS), 100), np.nan) for s in S.SCN}
    for r in csv.DictReader(open(os.path.join(R3, fn), encoding='utf-8')): T[r['scn']][PI[r['pol']], int(r['rep'])] = float(r['npv'])
    return T
CF = [('exo', None, None), ('mimic50', 'A_mimic1.csv', 'exo'), ('mimic85', 'A_mimic1.9.csv', 'exo'), ('own', 'A_br.csv', 'exo'), ('exo_l2', 'A_exo_lam2.csv', None), ('mimic85_l2', 'A_mimic1.9_lam2.csv', 'exo_l2'), ('own_l2', 'A_br_lam2.csv', 'exo_l2')]
gain = {}
for k, fn, ref in CF:
    T = TB.load(os.path.join(TB.RES, 'A_table.csv'), 0) if fn is None and k == 'exo' else load(fn)
    gain[k] = {s: T[s][PI[BASE[s]]] - T[s][SQ] for s in S.SCN}
pe = {}
for k, fn, ref in CF:
    if ref:
        pe[k] = {}
        for s in S.SCN:
            d = gain[k][s] - gain[ref][s]; pe[k][s] = dict(diff=float(d.mean()), se=float(d.std(ddof=1) / 10), rel=float(d.mean() / gain[ref][s].mean()))
        print('5b', k, {s: (round(pe[k][s]['diff'], 2), round(pe[k][s]['se'], 2)) for s in S.SCN})
out['pair5b'] = pe
json.dump(out, open(os.path.join(RES, 'v30_extra.json'), 'w'), ensure_ascii=False, indent=1)
