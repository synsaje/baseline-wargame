"""손익분기 가중치 p*와 표집 95% 구간. 두 기준 전략(EC, BCS)의 시나리오별 평균 NPV(합산 1,700회)에서
p* = (a - c) / ((a - c) + (d - b)), a = EC 기준의 EC NPV, b = EC 기준의 BCS NPV, c = BCS 기준의 EC NPV, d = BCS 기준의 BCS NPV.
구간은 1,700회를 복원 추출하는 부트스트랩 2,000번. python pstar_ci.py → results2/v31_pstar.json (표 4 합산 평균 avg_bcsbase 포함)"""
import csv, json, os
import numpy as np
import sim2 as S
import table2 as TB
RES = TB.RES; POLS = TB.POLS; ECB, BCB = 'low|high|cut|dual|base', 'low|high|cut|dual|hard'
tabs = [('A_table.csv', 0), ('V_table.csv', 100)] + [(f'G{g}.csv', 100 * (g + 1)) for g in range(1, 16)]
X = {s: np.concatenate([TB.load(os.path.join(RES, fn), lo)[s] for fn, lo in tabs], axis=1) for s in S.SCN}
ie, ib = POLS.index(ECB), POLS.index(BCB)
a, b, c, d = X['EC'][ie], X['BCS'][ie], X['EC'][ib], X['BCS'][ib]
pstar = lambda a, b, c, d: (a.mean() - c.mean()) / ((a.mean() - c.mean()) + (d.mean() - b.mean()))
rng = np.random.default_rng(31); n = len(a)
bs = [pstar(*(v[i] for v in (a, b, c, d))) for i in (rng.integers(0, n, n) for _ in range(2000))]
out = dict(pstar=float(pstar(a, b, c, d)), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], avg_bcsbase=float((c.mean() + d.mean()) / 2))
print(out); json.dump(out, open(os.path.join(RES, 'v31_pstar.json'), 'w'), indent=1)
