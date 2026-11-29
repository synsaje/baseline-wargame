"""v2.7 전역 민감도: 1,700회 모수 추출 전체에서 기준 전략의 이득·후회와 모수의 순위상관(PRCC 근사)을 계산한다.
python global_sens.py  → results2/v27_global.json"""
import os, json, numpy as np
import sim2 as S
import table2 as TB
def rankdata(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    xs = np.asarray(x)[o]; i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]: j += 1
        if j > i: r[o[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearmanr(a, b): return (np.corrcoef(rankdata(a), rankdata(b))[0, 1],)
RES = TB.RES; POLS = TB.POLS; PI = {p: i for i, p in enumerate(POLS)}
BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}; SQ = 'mid|mid|attrit|dual|base'

# 성과표 1,700회 합치기
A = TB.load(os.path.join(RES, 'A_table.csv'), 0); pooled = {s: [A[s]] for s in S.SCN}
for g, fn in [(100, 'V_table.csv')] + [(100 * (k + 1), f'G{k}.csv') for k in range(1, 16)]:
    p = os.path.join(RES, fn)
    if os.path.exists(p):
        T = TB.load(p, g)
        for s in S.SCN: pooled[s].append(T[s])
P = {s: np.concatenate(pooled[s], 1) for s in S.SCN}
n = P['EC'].shape[1]; print('draws', n)


def scalars(scn, rep):
    from params_agi import draw
    th = draw(scn, np.random.default_rng(S.seed_of(scn, rep)))
    v = {}
    for k, x in th.items():
        if k in ('sd', 'g', 'tar', 'ctrl', 'buycn', 'theta', 'attack'): continue
        v[k] = float(x)
    v['g_NA'] = th['g'][0][0] if scn == 'EC' else th['g'][0][0] + .02
    v['tar_end'] = th['tar'][-1]; v['ctrl_end'] = th['ctrl'][-1]; v['buycn_end'] = th['buycn'][-1]
    v['g_CN'] = th['g'][1][0]; v['g_RW'] = th['g'][2][0]
    if scn == 'EC': v['EC_drop'] = (th['g'][0][0] - th['g'][0][1]) / .4 if False else (th['g'][0][0] - th['g'][0][1]) / .4
    else: v['BCS_shock'] = th['g'][0][0] - .02 - th['g'][0][1]
    return v


out = {}
for s in S.SCN:
    M = P[s]; bi = PI[BASE[s]]; qi = PI[SQ]
    best = M.max(0); regret = best - M[bi]; gain = M[bi] - M[qi]
    X = [scalars(s, r) for r in range(n)]
    keys = [k for k in X[0] if np.std([x[k] for x in X]) > 0]
    mat = np.array([[x[k] for k in keys] for x in X])
    # 순위상관 + 편순위상관(PRCC): 순위 변환 후 다른 모수 선형 효과 제거
    R = np.apply_along_axis(rankdata, 0, mat); ry = {'gain': rankdata(gain), 'regret': rankdata(regret)}
    res = {}
    for yname, y in ry.items():
        rho = [float(spearmanr(mat[:, j], y)[0]) for j in range(len(keys))]
        # PRCC
        Z = np.column_stack([np.ones(n), R]); pr = []
        for j in range(len(keys)):
            idx = [0] + [i + 1 for i in range(len(keys)) if i != j]
            bx = np.linalg.lstsq(Z[:, idx], R[:, j], rcond=None)[0]; by = np.linalg.lstsq(Z[:, idx], y, rcond=None)[0]
            ex = R[:, j] - Z[:, idx] @ bx; ey = y - Z[:, idx] @ by
            pr.append(float(np.corrcoef(ex, ey)[0, 1]))
        res[yname] = dict(zip(keys, zip(rho, pr)))
    # 기준 전략이 선두인 비율, 후회 분포, 손실이 큰 반복의 특징(후회 상위 10%에서 모수 평균의 위치)
    lead_share = float(np.mean(M[bi] >= best - 1e-9))
    top = regret >= np.quantile(regret, .9)
    pos = {k: float(np.mean(rankdata(mat[:, j])[top]) / n) for j, k in enumerate(keys)}
    # 이득이 음수인 비율
    neg = float(np.mean(gain < 0))
    # 모수 전부를 쓴 순위 회귀의 설명력(R2)
    Zf = np.column_stack([np.ones(n), R])
    r2 = {}
    for yname, y in ry.items():
        b = np.linalg.lstsq(Zf, y, rcond=None)[0]; e = y - Zf @ b; r2[yname] = float(1 - e.var() / y.var())
    out[s] = dict(n=n, keys=keys, lead_share=lead_share, regret_mean=float(regret.mean()), regret_p90=float(np.quantile(regret, .9)),
                  gain_mean=float(gain.mean()), gain_neg=neg, r2=r2, corr=res, top_decile_rank=pos)
    for yname in ('gain', 'regret'):
        o = sorted(res[yname].items(), key=lambda kv: -abs(kv[1][1]))[:8]
        print(s, yname, 'R2', round(r2[yname], 3), [(k, round(v[1], 2)) for k, v in o])
    print(s, 'lead_share', round(lead_share, 3), 'regret mean', round(regret.mean(), 2), 'p90', round(float(np.quantile(regret, .9)), 2), 'gain<0', round(neg, 3))
json.dump(out, open(os.path.join(RES, 'v27_global.json'), 'w'), ensure_ascii=False, indent=1)
