"""전략가 패널·최선 집합 (v1.6 분석 함수를 새 전략 공간에 맞게 이식)."""
import math, numpy as np
import stats_np as st
import table2 as TB
POLS = TB.POLS; NP = len(POLS); PI = {p: i for i, p in enumerate(POLS)}
STYLES = ['neutral', 'averse', 'lossavs', 'optimist']
ARCH = {'현상 유지': 'mid|mid|attrit|dual|base', '무인화 경주': 'mid|high|cut|CNint|base', '고용 수호': 'mid|low|retain|allied|base',
        '복원력 요새': 'mid|mid|attrit|allied|hard', '적응 전략': 'adaptive'}

def util(style, X):
    if style == 'neutral': return X.mean(1)
    if style == 'averse': return X.mean(1) - 0.75 * (X.std(1, ddof=1) if X.shape[1] > 1 else 0.0)
    if style == 'lossavs': return np.maximum(X, 0).mean(1) + 2 * np.minimum(X, 0).mean(1)
    return X.max(1)

def panel(M, n_per_style=60, seed=0, k1=3, top=5, k2=3):
    rng = np.random.default_rng(seed); R = M.shape[1]; picks = []; ar = np.arange(M.shape[0])[:, None]
    for s_ in STYLES:
        for _ in range(n_per_style):
            X1 = M[ar, rng.integers(0, R, (M.shape[0], k1))]
            t = np.argsort(-util(s_, X1))[:top]
            X2 = np.concatenate([X1[t], M[t[:, None], rng.integers(0, R, (top, k2))]], 1)
            picks.append(int(t[np.argmax(util(s_, X2))]))
    return np.array(picks)

def plurality(picks, mu):
    c = np.bincount(picks, minlength=NP); cand = np.where(c == c.max())[0]
    if len(cand) > 1: cand = cand[[int(np.argmax(mu[cand]))]]
    return int(cand[0]), float(c.max() / len(picks))

def best_subset(M, alpha=.05, pol_n=None):
    n = M.shape[0]; mu = M.mean(1); lead = int(np.argmax(mu)); R = M.shape[1]; ok = [lead]
    for i in range(n):
        if i == lead: continue
        d = M[lead] - M[i]; sd = d.std(ddof=1); t = d.mean() / (sd / math.sqrt(R) + 1e-12)
        if st.t_sf2(t, R - 1) >= alpha / (n - 1): ok.append(i)
    return lead, sorted(ok)

def effn(picks):
    p = np.bincount(picks, minlength=NP) / len(picks); p = p[p > 0]; return float(math.exp(-(p * np.log(p)).sum()))
