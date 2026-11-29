"""v2.2 추가 분석: (1) 독립 재생성 16개 기준 재현·최선 집합 크기 (2) 상위 5개 대안 (3) 시험 횟수별 패널 (4) 사이버 확률 손익분기 (5) 전환 경로의 하방."""
import os, json, numpy as np, pandas as pd
import table2 as TB
from core import *
RES = TB.RES
BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}
tabs = [('A', TB.load(os.path.join(RES, 'A_table.csv'), 0)), ('V', TB.load(os.path.join(RES, 'V_table.csv'), 100))]
for g in range(1, 16): tabs.append((f'G{g}', TB.load(os.path.join(RES, f'G{g}.csv'), 100 * (g + 1))))
out = {}
for si, s in enumerate(['EC', 'BCS']):
    rec = []
    for ti, (nm, T) in enumerate(tabs):
        M = T[s]; mu = M.mean(1); pk = panel(M, 60, seed=5000 + 100 * si + ti); b, sh = plurality(pk, mu); lead, sub = best_subset(M)
        rec.append(dict(ti=ti, ref=POLS[b] == BASE[s], sub_n=len(sub), in_sub=PI[BASE[s]] in sub, eq_lead=(b == lead), share=sh, lead_is_base=(POLS[lead] == BASE[s])))
    ind = [r for r in rec if r['ti'] >= 1]; n = len(ind)
    k = sum(r['ref'] for r in ind)
    z = 1.96; p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    out[s] = dict(n=n, n_ref=k, ci=[(c - h) / d, (c + h) / d], in_sub=sum(r['in_sub'] for r in ind), lead_base=sum(r['lead_is_base'] for r in ind),
                  sub_mean=float(np.mean([r['sub_n'] for r in ind])), sub_min=min(r['sub_n'] for r in ind), sub_max=max(r['sub_n'] for r in ind),
                  sub_A=rec[0]['sub_n'])
    pooled = np.concatenate([T[s] for _, T in tabs], axis=1); mu = pooled.mean(1); order = np.argsort(-mu)[:5]
    out[s]['top5'] = [(POLS[i], float(mu[i]), float(mu[order[0]] - mu[i])) for i in order]
    # 시험 횟수별 패널(17개 표 평균)
    sweep = {}
    for kk in (1, 3, 10, 30):
        sh_, ef_, hit = [], [], []
        for ti, (nm, T) in enumerate(tabs):
            M = T[s]; mu_t = M.mean(1); pk = panel(M, 60, seed=21000 + 100 * si + ti, k1=kk, k2=kk); b, sh = plurality(pk, mu_t)
            sh_.append(sh); ef_.append(effn(pk)); hit.append(POLS[b] == BASE[s])
        sweep[kk] = dict(share=float(np.mean(sh_)), effn=float(np.mean(ef_)), hit=int(sum(hit)))
    out[s]['sweep'] = sweep
    print(s, out[s])
cn = json.load(open(os.path.join(RES, 'a2.json'), encoding='utf-8'))['cross_npv']
a, b, c, d = cn['EC->EC'], cn['EC->BCS'], cn['BCS->EC'], cn['BCS->BCS']
out['pstar'] = float((a - c) / ((a - c) + (d - b)))
# 전환 경로의 하방(60회 평균 기준 p10, 시나리오 평균)
X = pd.read_csv(os.path.join(RES, 'X_switch.csv')); A = pd.read_csv(os.path.join(RES, 'A_table.csv')); A = A[A.lam == 1.0]
p1 = 'mid|high|cut|CNint|base'; c_star = BASE['BCS']
def best_p2(s):
    g = X[(X.scn == s) & (X.pol.str.startswith(p1 + '~'))].groupby('pol').npv.mean(); return g.idxmax()
sw = {}; cm = {}
for s in ['EC', 'BCS']:
    sw[s] = X[(X.scn == s) & (X.pol == best_p2(s))].set_index('rep').npv
    cm[s] = A[(A.scn == s) & (A.pol == c_star) & (A.rep < 60)].set_index('rep').npv
swm = (sw['EC'] + sw['BCS']) / 2; cmm = (cm['EC'] + cm['BCS']) / 2
out['switch_tail'] = dict(sw_p10=float(np.percentile(swm, 10)), cm_p10=float(np.percentile(cmm, 10)), sw_min=float(swm.min()), cm_min=float(cmm.min()),
                          worse_share=float((swm < cmm).mean()), ec_sw_minus_cm=float((sw['EC'] - cm['EC']).mean()), bcs_sw_minus_cm=float((sw['BCS'] - cm['BCS']).mean()))
print(out['pstar'], out['switch_tail'])
json.dump(out, open(os.path.join(RES, 'v22_extra.json'), 'w'), ensure_ascii=False, indent=1)
