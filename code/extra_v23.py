import os, json, numpy as np
import table2 as TB
from core import *
RES = TB.RES
BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}
tabs = [('A', TB.load(os.path.join(RES, 'A_table.csv'), 0)), ('V', TB.load(os.path.join(RES, 'V_table.csv'), 100))]
for g in range(1, 16): tabs.append((f'G{g}', TB.load(os.path.join(RES, f'G{g}.csv'), 100 * (g + 1))))
out = {}
for si, s in enumerate(['EC', 'BCS']):
    cnt = []; sty = {st_: [] for st_ in STYLES}
    for sd in range(20):
        n = 0
        for ti, (nm, T) in enumerate(tabs):
            if ti == 0: continue
            M = T[s]; mu = M.mean(1); pk = panel(M, 60, seed=31000 + 1000 * sd + 100 * si + ti); b, sh = plurality(pk, mu); n += POLS[b] == BASE[s]
        cnt.append(n)
    for ti, (nm, T) in enumerate(tabs):
        M = T[s]; pk = panel(M, 60, seed=5000 + 100 * si + ti)
        for k, st_ in enumerate(STYLES):
            pp = pk[k * 60:(k + 1) * 60]; j = int(np.argmax(np.bincount(pp, minlength=NP))); sty[st_].append(POLS[j] == BASE[s])
    out[s] = dict(seeds_mean=float(np.mean(cnt)), seeds_min=int(min(cnt)), seeds_max=int(max(cnt)), style_hit={k: int(sum(v)) for k, v in sty.items()})
    print(s, out[s])
json.dump(out, open(os.path.join(RES, 'v23_extra.json'), 'w'), ensure_ascii=False, indent=1)
