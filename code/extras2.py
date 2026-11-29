"""보강 실험: python extras.py V|G n|R|S|X|W
  V 독립 재생성 표 / G n 재생성 표 n개 / R 반응 강도·정적 분석 / S 민감도(모수 배수) / X 2턴 전략 전환 / W 정적(replay) 성과표
"""
import csv, os, sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sim2 as S
import table2 as TB
PS, POLS, RES = TB.PS, TB.POLS, TB.RES

_RP = {}
def _set(k, v): return lambda th: {**th, k: v}
def _scale(k, f): return lambda th: {**th, k: [min(1., x * f) if k == 'ctrl' else x for x in th[k]]}
MODS = {'levy=0': _set('levy', 0.), 'levy=.03': _set('levy', .03), 'unrest=0': _set('unrest', 0.), 'unrest=1.5': _set('unrest', 1.5),
        'S=.10': _set('S', .10), 'S=.50': _set('S', .50), 'trust=0': _set('trust', 0.), 'trust=1.2': _set('trust', 1.2),
        'gamma=.05': _set('gamma', .05), 'gamma=.30': _set('gamma', .30), 'BP=5': _set('BP', 5.), 'BP=8': _set('BP', 8.),
        'ctrl*.6': _scale('ctrl', .6), 'ctrl*1.4': _scale('ctrl', 1.4), 'defl=-.01': _set('defl', -.01), 'defl=.03': _set('defl', .03),
        'sev=.4': _set('sev', .4), 'sev=.9': _set('sev', .9), 'lab=.6': _set('lab', .6), 'lab=.9': _set('lab', .9)}
def xtask(a):
    kind, scn, pol, rep, par = a
    if kind == 'S':
        lab, _ = par; return (kind, scn, pol, rep, lab, round(S.run_one(scn, PS[pol], rep, mod=MODS[lab])['npv'], 5))
    if kind == 'R':
        return (kind, scn, pol, rep, f'lam={par}', round(S.run_one(scn, PS[pol], rep, lam=par)['npv'], 5))
    if kind == 'W':
        k = (scn, rep)
        if k not in _RP: _RP[k] = S.baseline_replay(scn, rep)
        return (kind, scn, pol, rep, 'static', round(S.run_one(scn, PS[pol], rep, mode='static', replay=_RP[k])['npv'], 5))
    if kind == 'X':   # pol = 'p1~p2'
        p1, p2 = pol.split('~')
        return (kind, scn, pol, rep, 'switch', round(S.run_one(scn, ('switch', (PS[p1][1], PS[p2][1]))  , rep)['npv'], 5))

def runx(tasks, fn, workers=14):
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        rows = list(ex.map(xtask, tasks, chunksize=max(1, len(tasks) // (workers * 10))))
    with open(fn + '.tmp', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['kind', 'scn', 'pol', 'rep', 'par', 'npv']); w.writerows(rows)
    os.replace(fn + '.tmp', fn); print(os.path.basename(fn), len(rows), f'{time.time()-t0:.0f}s', flush=True)

KEY = None
def keyset():
    import json
    return json.load(open(os.path.join(RES, 'keyset.json'), encoding='utf-8'))

if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'V':
        os.system(f'"{sys.executable}" table2.py V')
    elif k == 'G':
        for g in range(1, int(sys.argv[2]) + 1):
            fn = os.path.join(RES, f'G{g}.csv')
            if os.path.exists(fn): continue
            lo = 100 * (g + 1); TB.run([(s, p, r, 1.0) for s in S.SCN for p in POLS for r in range(lo, lo + 100)], fn)
    elif k == 'W':
        fn = os.path.join(RES, 'W_static.csv')
        if not os.path.exists(fn): runx([('W', s, p, r, None) for s in S.SCN for p in POLS for r in range(100)], fn)
    elif k == 'R':
        ks = keyset()['R']
        fn = os.path.join(RES, 'R_react.csv')
        if not os.path.exists(fn): runx([('R', s, p, r, l) for s in S.SCN for p in ks for l in (0., 2.) for r in range(100)], fn)
    elif k == 'S':
        fn = os.path.join(RES, 'S_sens.csv')
        pars = list(MODS)
        if not os.path.exists(fn): runx([('S', s, p, r, (par, None)) for par in pars for s in S.SCN for p in POLS for r in range(40)], fn)
    elif k == 'X':
        ks = keyset()['X']; fn = os.path.join(RES, 'X_switch.csv')
        if not os.path.exists(fn):
            runx([('X', s, f'{p1}~{p2}', r, None) for s in S.SCN for p1 in ks for p2 in POLS[:-1] for r in range(60)], fn)
