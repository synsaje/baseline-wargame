"""경쟁사 적응 분석: python a3.py  → results3/a3.json"""
import os, json, csv
import numpy as np
import sim3 as S
from core import panel, plurality, best_subset, effn, POLS, PI
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', 'results3')
BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}; SQ = 'mid|mid|attrit|dual|base'
MODES = [('exo', None), ('mimic1', 'mimic1'), ('mimic1.9', 'mimic1.9'), ('br', 'br')]


def load(fn, lo, n):
    T = {s: np.full((len(POLS), n), np.nan) for s in S.SCN}
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        T[r['scn']][PI[r['pol']], int(r['rep']) - lo] = float(r['npv'])
    return T


def tables(tag):
    if tag == 'exo':
        import table2 as TB
        A = TB.load(os.path.join(TB.RES, 'A_table.csv'), 0); pooled = {s: [A[s]] for s in S.SCN}
        for g, fn in [(100, 'V_table.csv')] + [(100 * (k + 1), f'G{k}.csv') for k in range(1, 16)]:
            p = os.path.join(TB.RES, fn)
            if os.path.exists(p):
                T = TB.load(p, g)
                for s in S.SCN: pooled[s].append(T[s])
        return A, {s: np.concatenate(pooled[s], 1) for s in S.SCN}
    A = load(os.path.join(RES, f'A_{tag}.csv'), 0, 100); big = os.path.join(RES, f'A_{tag}_r100.csv'); pooled = {s: [A[s]] for s in S.SCN}
    if os.path.exists(big):
        B = load(big, 100, 1600)
        for s in S.SCN: pooled[s].append(B[s])
    return A, {s: np.concatenate(pooled[s], 1) for s in S.SCN}


out = {}
for name, tag in MODES:
    A, P = tables('exo' if name == 'exo' else tag); rec = {}
    for si, s in enumerate(S.SCN):
        M = A[s]; mu = M.mean(1); pm = P[s].mean(1); lead = int(np.argmax(pm)); n = P[s].shape[1]
        pk = panel(M, 60, seed=5000 + 100 * si); b, sh = plurality(pk, mu); l1, sub = best_subset(M)
        bi = PI[BASE[s]]; qi = PI[SQ]; d = P[s][lead] - P[s][qi]
        o = np.argsort(-pm)
        rec[s] = dict(n=n, pooled_leader=POLS[lead], leader_npv=float(pm[lead]), orig_base_npv=float(pm[bi]), orig_base_rank=int(list(o).index(bi) + 1), orig_base_loss=float(pm[lead] - pm[bi]),
                      sq_npv=float(pm[qi]), base_vs_sq=float((P[s][bi] - P[s][qi]).mean()), base_vs_sq_se=float((P[s][bi] - P[s][qi]).std(ddof=1) / np.sqrt(n)),
                      panel_plurality=POLS[b], panel_share=sh, modal_in_table=POLS[int(np.argmax(mu))], best_subset=[POLS[i] for i in sub], effn=effn(pk),
                      top5=[(POLS[i], float(pm[i]), float(pm[lead] - pm[i])) for i in o[:5]],
                      leader_vs_sq=float(d.mean()))
    # 교차 후회(풀링 기준): EC 최적·BCS 최적 각각 상대
    Pe, Pb = P['EC'].mean(1), P['BCS'].mean(1)
    be, bb = rec['EC']['pooled_leader'], rec['BCS']['pooled_leader']
    rec['cross'] = {'EC->BCS': float(Pb.max() - Pb[PI[be]]), 'BCS->EC': float(Pe.max() - Pe[PI[bb]])}
    mx = np.maximum(Pe.max() - Pe, Pb.max() - Pb); j = int(np.argmin(mx)); rec['minimax'] = (POLS[j], float(mx[j]))
    # 경쟁사 행동: 원래 기준 전략을 쓸 때 2033년 경쟁사 자동화·고용·점유율(100회 평균)
    beh = {}
    if name == 'exo': kw = dict(riv='exo', riv_s=1.0)
    elif name == 'br': kw = dict(riv='br', riv_s=1.0)
    else: kw = dict(riv='mimic', riv_s=1.9 if name == 'mimic1.9' else 1.0)
    for s in S.SCN:
        acc = {f: dict(A=[], h=[], share=[]) for f in S.FIRMS}
        for r in range(100):
            w = S.World(s, ('fixed', tuple(BASE[s].split('|'))), r, **kw); w.run()
            for f in S.FIRMS:
                h = w.hist[f][-1]; acc[f]['A'].append(h['A']); acc[f]['h'].append(h['h']); acc[f]['share'].append(h['share'])
        beh[s] = {f: {k: float(np.mean(v)) for k, v in acc[f].items()} for f in S.FIRMS}
    rec['behavior'] = beh
    out[name] = rec
    print(name, {s: (rec[s]['pooled_leader'], round(rec[s]['orig_base_loss'], 2), rec[s]['orig_base_rank'], round(rec[s]['base_vs_sq'], 2), rec[s]['panel_plurality'], len(rec[s]['best_subset'])) for s in S.SCN}, rec['cross'], rec['minimax'], flush=True)
    print('   rivals A33:', {s: {f: round(beh[s][f]['A'], 2) for f in S.FIRMS} for s in S.SCN})
json.dump(out, open(os.path.join(RES, 'a3.json'), 'w'), ensure_ascii=False, indent=1)
