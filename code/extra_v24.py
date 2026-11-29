"""v2.4: 잔존가치 비중과 배수 고정 시 순위, 민감도 표의 쌍체 표준오차."""
import os, json, numpy as np, pandas as pd
import sim2 as S
import table2 as TB
RES = TB.RES; PS = TB.PS
x22 = json.load(open(os.path.join(RES, 'v22_extra.json'), encoding='utf-8'))
a2 = json.load(open(os.path.join(RES, 'a2.json'), encoding='utf-8'))
SQ = 'mid|mid|attrit|dual|base'


def setv(v):
    def m(th):
        th['tvm'] = v; return th
    return m


out = {'tv': {}, 'tvrank': {}}
for scn in ('EC', 'BCS'):
    pols = [p for p, _, _ in x22[scn]['top5']] + [SQ]
    base = pols[0]
    res = {}
    for p in pols:
        for tag, mod in (('0', setv(0.)), ('8', setv(8.)), ('14', setv(14.)), ('draw', None)):
            res[(p, tag)] = float(np.mean([S.run_one(scn, PS[p], r, mod=mod)['npv'] for r in range(100)]))
    out['tv'][scn] = dict(share=1 - res[(base, '0')] / res[(base, 'draw')], base_npv=res[(base, 'draw')], base_notv=res[(base, '0')],
                          sq_share=1 - res[(SQ, '0')] / res[(SQ, 'draw')])
    for tag in ('0', '8', '14'):
        order = sorted(pols, key=lambda p: -res[(p, tag)])
        out['tvrank'][f'{scn}|tvm={tag}'] = dict(leader=order[0], base_rank=order.index(base) + 1, gap=res[(order[0], tag)] - res[(base, tag)])
    print(scn, out['tv'][scn]); [print(k, v) for k, v in out['tvrank'].items() if k.startswith(scn)]

# 표 6 쌍체 표준오차
X = pd.read_csv(os.path.join(RES, 'S_sens.csv')); se = {}
for k, v in a2['sens'].items():
    par, scn = k.split('|')
    if v['ref_rank'] <= 1: continue
    base = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}[scn]
    d = X[(X.scn == scn) & (X.par == par)]
    a = d[d.pol == v['lead']].set_index('rep').npv; b = d[d.pol == base].set_index('rep').npv
    diff = (a - b); se[k] = float(diff.std(ddof=1) / np.sqrt(len(diff)))
out['sens_se'] = se
print(se)
json.dump(out, open(os.path.join(RES, 'v24_extra.json'), 'w'), ensure_ascii=False, indent=1)
