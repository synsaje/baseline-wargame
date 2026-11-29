"""numpy만으로 구현한 통계 검정 모음(scipy 미설치 환경용)."""
import math
import numpy as np


# ---------- 특수함수
def _betacf(a, b, x, itmax=300, eps=3e-14):
    qab, qap, qam = a + b, a + 1., a - 1.
    c, d = 1., 1. - qab * x / qap
    d = 1. / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1. + aa * d; d = 1e-300 if abs(d) < 1e-300 else d
        c = 1. + aa / c; c = 1e-300 if abs(c) < 1e-300 else c
        d = 1. / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1. + aa * d; d = 1e-300 if abs(d) < 1e-300 else d
        c = 1. + aa / c; c = 1e-300 if abs(c) < 1e-300 else c
        d = 1. / d; de = d * c; h *= de
        if abs(de - 1.) < eps:
            break
    return h


def betainc(a, b, x):
    if x <= 0: return 0.
    if x >= 1: return 1.
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    bt = math.exp(lbt)
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1. - bt * _betacf(b, a, 1 - x) / b


def gammainc(a, x):
    """정규화 하부 불완전 감마 P(a, x)."""
    if x <= 0: return 0.
    if x < a + 1:
        s, term, n = 1. / a, 1. / a, a
        for _ in range(1000):
            n += 1; term *= x / n; s += term
            if abs(term) < abs(s) * 1e-15: break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b, c, d = x + 1 - a, 1e300, 1. / (x + 1 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a); b += 2
        d = an * d + b; d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c; c = 1e-300 if abs(c) < 1e-300 else c
        d = 1. / d; de = d * c; h *= de
        if abs(de - 1) < 1e-15: break
    return 1. - math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def f_sf(F, d1, d2):
    if F <= 0: return 1.
    return betainc(d2 / 2, d1 / 2, d2 / (d2 + d1 * F))


def chi2_sf(x, k):
    return 1. - gammainc(k / 2., x / 2.)


def t_sf2(t, df):
    """양측 p값."""
    return betainc(df / 2, .5, df / (df + t * t))


def norm_sf2(z):
    return math.erfc(abs(z) / math.sqrt(2))


# ---------- 검정
def welch_t(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    t = (a.mean() - b.mean()) / math.sqrt(va + vb + 1e-300)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1) + 1e-300)
    return t, df, t_sf2(t, df)


def cohens_d(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    sp = math.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return (a.mean() - b.mean()) / (sp + 1e-300)


def cliffs_delta(a, b):
    a, b = np.asarray(a), np.asarray(b)
    gt = (a[:, None] > b[None, :]).sum(); lt = (a[:, None] < b[None, :]).sum()
    return (gt - lt) / (len(a) * len(b))


def rankdata(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind='mergesort')
    r = np.empty(len(x)); r[order] = np.arange(1, len(x) + 1)
    # 동점 평균 순위
    xs = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        if j > i:
            r[order[i:j + 1]] = (i + j + 2) / 2.
        i = j + 1
    return r


def kruskal(*groups):
    allv = np.concatenate(groups); n = len(allv)
    r = rankdata(allv)
    H, idx = 0., 0
    for g in groups:
        rg = r[idx: idx + len(g)]; idx += len(g)
        H += len(g) * (rg.mean() - (n + 1) / 2) ** 2
    H *= 12. / (n * (n + 1))
    k = len(groups)
    eps2 = H / ((n ** 2 - 1) / (n + 1))
    return H, k - 1, chi2_sf(H, k - 1), eps2


def friedman(M):
    """M: (블록 n, 처리 k)."""
    M = np.asarray(M, float); n, k = M.shape
    R = np.vstack([rankdata(row) for row in M])
    Rj = R.sum(0)
    Q = 12. / (n * k * (k + 1)) * (Rj ** 2).sum() - 3 * n * (k + 1)
    W = Q / (n * (k - 1))
    return Q, k - 1, chi2_sf(Q, k - 1), W


def kendall_w(M):
    """M: (평가자/배치 m, 대상 k) 점수. 높은 점수=높은 순위."""
    M = np.asarray(M, float); m, k = M.shape
    R = np.vstack([rankdata(row) for row in M])
    Rj = R.sum(0)
    S = ((Rj - Rj.mean()) ** 2).sum()
    W = 12 * S / (m ** 2 * (k ** 3 - k))
    chi = m * (k - 1) * W
    return W, chi2_sf(chi, k - 1)


def spearman(x, y):
    rx, ry = rankdata(x), rankdata(y)
    r = np.corrcoef(rx, ry)[0, 1]
    n = len(x)
    t = r * math.sqrt((n - 2) / max(1e-12, 1 - r * r))
    return r, t_sf2(t, n - 2)


def wilcoxon(x, y):
    d = np.asarray(x, float) - np.asarray(y, float)
    d = d[d != 0]; n = len(d)
    r = rankdata(np.abs(d))
    Wp = r[d > 0].sum()
    mu = n * (n + 1) / 4; sd = math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
    z = (Wp - mu) / sd
    return Wp, z, norm_sf2(z), z / math.sqrt(n)   # 효과크기 r


def two_way_anova(y, A, B):
    """균형 설계 이원 분산분석. y: 값, A·B: 범주 라벨."""
    y = np.asarray(y, float)
    a_lv, a_ix = np.unique(A, return_inverse=True)
    b_lv, b_ix = np.unique(B, return_inverse=True)
    a, b = len(a_lv), len(b_lv)
    gm = y.mean()
    cell = np.zeros((a, b)); cnt = np.zeros((a, b))
    np.add.at(cell, (a_ix, b_ix), y); np.add.at(cnt, (a_ix, b_ix), 1)
    cm = cell / cnt
    n = cnt.mean()
    ma, mb = cm.mean(1), cm.mean(0)
    ssa = b * n * ((ma - gm) ** 2).sum()
    ssb = a * n * ((mb - gm) ** 2).sum()
    ssab = n * ((cm - ma[:, None] - mb[None, :] + gm) ** 2).sum()
    sse = ((y - cm[a_ix, b_ix]) ** 2).sum()
    dfa, dfb, dfab, dfe = a - 1, b - 1, (a - 1) * (b - 1), len(y) - a * b
    out = {}
    for nm, ss, df in [('A', ssa, dfa), ('B', ssb, dfb), ('AxB', ssab, dfab)]:
        F = (ss / df) / (sse / dfe)
        out[nm] = dict(SS=ss, df=df, F=F, p=f_sf(F, df, dfe), eta2p=ss / (ss + sse))
    out['Error'] = dict(SS=sse, df=dfe)
    return out


def holm(pvals):
    p = np.asarray(pvals, float); m = len(p)
    order = np.argsort(p); adj = np.empty(m); run = 0.
    for i, j in enumerate(order):
        run = max(run, (m - i) * p[j]); adj[j] = min(1., run)
    return adj


def bootstrap_ci(x, stat=np.mean, B=5000, seed=1, alpha=.05):
    rng = np.random.default_rng(seed); x = np.asarray(x, float)
    bs = np.array([stat(x[rng.integers(0, len(x), len(x))]) for _ in range(B)])
    return np.quantile(bs, alpha / 2), np.quantile(bs, 1 - alpha / 2)


def perm_test_paired(x, y, B=10000, seed=2):
    rng = np.random.default_rng(seed)
    d = np.asarray(x, float) - np.asarray(y, float)
    obs = d.mean()
    s = rng.choice([-1, 1], size=(B, len(d)))
    null = (s * d).mean(1)
    return obs, (np.abs(null) >= abs(obs)).mean()


def cohen_kappa(a, b):
    a, b = list(a), list(b)
    labels = sorted(set(a) | set(b), key=str)
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return po, (po - pe) / (1 - pe + 1e-12)
