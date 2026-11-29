"""v2.9: 전역 민감도 보강 - PRCC 부트스트랩 구간, 상위 k개 모수의 순위회귀 설명력. python global_boot.py → results2/v29_global_boot.json"""
import os, json, numpy as np
import global_sens as G   # 재계산(표·모수 읽기) 후 G.P 등 재사용
from global_sens import rankdata, S
out = {}
rng = np.random.default_rng(29)
for s in S.SCN:
    M = G.P[s]; bi = G.PI[G.BASE[s]]; qi = G.PI[G.SQ]; n = M.shape[1]
    X = [G.scalars(s, r) for r in range(n)]
    keys = [k for k in X[0] if np.std([x[k] for x in X]) > 0]; mat = np.array([[x[k] for k in keys] for x in X])
    y = {'gain': M[bi] - M[qi], 'regret': M.max(0) - M[bi]}
    def prcc(idx, yv):
        R = np.apply_along_axis(rankdata, 0, mat[idx]); ry = rankdata(yv[idx]); Z = np.column_stack([np.ones(len(idx)), R]); res = []
        for j in range(len(keys)):
            cols = [0] + [i + 1 for i in range(len(keys)) if i != j]
            bx = np.linalg.lstsq(Z[:, cols], R[:, j], rcond=None)[0]; by = np.linalg.lstsq(Z[:, cols], ry, rcond=None)[0]
            res.append(np.corrcoef(R[:, j] - Z[:, cols] @ bx, ry - Z[:, cols] @ by)[0, 1])
        return np.array(res)
    rec = {}
    for yn, yv in y.items():
        base = prcc(np.arange(n), yv); order = np.argsort(-np.abs(base))
        B = np.array([prcc(rng.integers(0, n, n), yv) for _ in range(200)])
        lo, hi = np.percentile(B, 2.5, 0), np.percentile(B, 97.5, 0)
        top = [(keys[j], float(base[j]), float(lo[j]), float(hi[j])) for j in order[:6]]
        # 상위 k개 모수만의 순위회귀 R2
        ry = rankdata(yv); R = np.apply_along_axis(rankdata, 0, mat); r2k = {}
        for k in (1, 3, 5):
            Z = np.column_stack([np.ones(n), R[:, order[:k]]]); b = np.linalg.lstsq(Z, ry, rcond=None)[0]; r2k[k] = float(1 - (ry - Z @ b).var() / ry.var())
        rec[yn] = dict(top=top, r2_topk=r2k, zero_share=float(np.mean(yv <= 1e-9)))
        print(s, yn, [(t[0], round(t[1], 2), round(t[2], 2), round(t[3], 2)) for t in top[:5]], r2k, 'zero', round(rec[yn]['zero_share'], 2))
    out[s] = rec
json.dump(out, open(os.path.join(G.RES, 'v29_global_boot.json'), 'w'), ensure_ascii=False, indent=1)
