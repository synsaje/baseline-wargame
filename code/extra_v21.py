import os, json, numpy as np
import table2 as TB
from core import *
RES = TB.RES
tabs = [('A', TB.load(os.path.join(RES, 'A_table.csv'), 0)), ('V', TB.load(os.path.join(RES, 'V_table.csv'), 100))]
for g in range(1, 16): tabs.append((f'G{g}', TB.load(os.path.join(RES, f'G{g}.csv'), 100 * (g + 1))))
out = {}
for si, s in enumerate(['EC', 'BCS']):
    # (1) 감축 금지: workforce != cut 인 대안만 (적응 전략 포함 제외)
    pooled = np.concatenate([T[s] for _, T in tabs], axis=1); mu = pooled.mean(1)
    idx = [i for i, p in enumerate(POLS) if p != 'adaptive' and p.split('|')[2] != 'cut']
    jb = idx[int(np.argmax(mu[idx]))]; ja = int(np.argmax(mu))
    # 감축 금지 기준 전략을 패널로도 확인(표 A)
    M = tabs[0][1][s]; pk = panel(M[idx], 60, seed=11000 + si); c = np.bincount(pk, minlength=len(idx)); jp = idx[int(np.argmax(c))]
    # (2) 효용 성향별 최빈 선택 (표 A, 시드 고정 패널)
    pk2 = panel(M, 60, seed=5000 + 100 * si); sty = {}
    for k, st_ in enumerate(STYLES):
        pp = pk2[k * 60:(k + 1) * 60]; cc = np.bincount(pp, minlength=NP); j = int(np.argmax(cc)); sty[st_] = (POLS[j], float(cc[j] / 60))
    out[s] = dict(nocut_opt=POLS[jb], nocut_npv=float(mu[jb]), full_opt=POLS[ja], full_npv=float(mu[ja]), nocut_loss=float(mu[ja] - mu[jb]), nocut_panel=POLS[jp], styles=sty)
    print(s, out[s])
json.dump(out, open(os.path.join(RES, 'v21_extra.json'), 'w'), ensure_ascii=False, indent=1)
