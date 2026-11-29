"""v3.3: (1) 패널 크기·효용 구성 민감도, (2) 표 8 경계의 격자 측정. python v33_extra.py panel | grid → results2/v33_panel.json, v33_grid.json"""
import os, sys, csv, json, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
import sim2 as S
import table2 as TB
from core import util, plurality, POLS, PI
RES = TB.RES; BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}


def panel2(M, styles, n_per_style, seed, k1=3, top=5, k2=3):
    rng = np.random.default_rng(seed); R = M.shape[1]; picks = []; ar = np.arange(M.shape[0])[:, None]
    for s_ in styles:
        for _ in range(n_per_style):
            X1 = M[ar, rng.integers(0, R, (M.shape[0], k1))]
            t = np.argsort(-util(s_, X1))[:top]
            X2 = np.concatenate([X1[t], M[t[:, None], rng.integers(0, R, (top, k2))]], 1)
            picks.append(int(t[np.argmax(util(s_, X2))]))
    return np.array(picks)


_SET = lambda k, v: (lambda th: {**th, k: v})
_SCALE = lambda f: (lambda th: {**th, 'ctrl': [min(1., x * f) for x in th['ctrl']]})
GRID = {'BP': [5., 5.75, 6.5, 7.25, 8.], 'defl': [-.01, 0., .01, .02, .03], 'gamma': [.05, .10, .15, .20, .30], 'trust': [0., .3, .6, .9, 1.2], 'ctrl': [.6, .8, 1.0, 1.2, 1.4]}


def mod_of(par, v): return _SCALE(v) if par == 'ctrl' else _SET(par, v)


def task(a):
    scn, pol, rep, par, v = a
    return (scn, pol, rep, par, v, S.run_one(scn, S.policy_space()[pol], rep, mod=mod_of(par, v))['npv'])


if __name__ == '__main__':
    if sys.argv[1] == 'panel':
        A = TB.load(os.path.join(RES, 'A_table.csv'), 0); blocks = {s: [A[s]] for s in S.SCN}
        for g, fn in [(100, 'V_table.csv')] + [(100 * (k + 1), f'G{k}.csv') for k in range(1, 16)]:
            T = TB.load(os.path.join(RES, fn), g)
            for s in S.SCN: blocks[s].append(T[s])
        V = {'size15': (['neutral', 'averse', 'lossavs', 'optimist'], 15), 'size60 (main)': (['neutral', 'averse', 'lossavs', 'optimist'], 60), 'size240': (['neutral', 'averse', 'lossavs', 'optimist'], 240),
             'no optimist': (['neutral', 'averse', 'lossavs'], 80), 'neutral+averse': (['neutral', 'averse'], 120), 'neutral only': (['neutral'], 240), 'lossavs+optimist': (['lossavs', 'optimist'], 120)}
        out = {}
        for s in S.SCN:
            out[s] = {}
            for name, (st, n) in V.items():
                hit = []; share = []; effn = []
                for ti, M in enumerate(blocks[s]):
                    mu = M.mean(1); pk = panel2(M, st, n, 9000 + ti); b, sh = plurality(pk, mu); c = np.bincount(pk, minlength=len(POLS)) / len(pk)
                    hit.append(POLS[b] == BASE[s]); share.append(sh); effn.append(1 / np.sum(c ** 2))
                out[s][name] = dict(hit=int(sum(hit)), n=len(hit), share=float(np.mean(share)), effn=float(np.mean(effn)))
                print(s, name, out[s][name], flush=True)
        json.dump(out, open(os.path.join(RES, 'v33_panel.json'), 'w'), ensure_ascii=False, indent=1)
    else:
        G = json.load(open(os.path.join(RES, 'v33_cand.json'), encoding='utf-8')) if os.path.exists(os.path.join(RES, 'v33_cand.json')) else None
        if G is None:
            import global_sens as GS
            G = {s: [POLS[i] for i in np.argsort(-GS.P[s].mean(1))[:30]] for s in S.SCN}
            for s in S.SCN:
                if BASE[s] not in G[s]: G[s].append(BASE[s])
            json.dump(G, open(os.path.join(RES, 'v33_cand.json'), 'w'), ensure_ascii=False)
        tasks = [(s, p, r, par, v) for s in S.SCN for p in G[s] for r in range(100) for par, vs in GRID.items() for v in vs]
        t0 = time.time()
        with ProcessPoolExecutor(14) as ex: rows = list(ex.map(task, tasks, chunksize=500))
        with open(os.path.join(RES, 'v33_grid.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(['scn', 'pol', 'rep', 'par', 'v', 'npv']); w.writerows(rows)
        print('grid', len(rows), f'{time.time()-t0:.0f}s')
