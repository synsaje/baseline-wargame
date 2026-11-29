"""분석: 기준 전략 도출·재생성 분포·교차 후회·전략의 시뮬레이션 의미·정적 분석 대비·반응 강도·민감도·2턴 전환.
결과: ../results/a2.json
"""
import csv, json, math, os, sys
from collections import Counter, defaultdict
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
import sim2 as S
import table2 as TB
from core import *

RES = TB.RES
A1 = json.load(open(os.path.join(RES, 'a1.json'), encoding='utf-8'))
BASE = {s: A1[s]['base'] for s in S.SCN}
OUT = {'base': BASE}


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [(c - h) / d, (c + h) / d]


# ---------------------------------------------------------------- 1. 재생성 분포(표 17개)
tabs = [('A', TB.load(os.path.join(RES, 'A_table.csv'), 0)), ('V', TB.load(os.path.join(RES, 'V_table.csv'), 100))]
g = 1
while os.path.exists(os.path.join(RES, f'G{g}.csv')):
    tabs.append((f'G{g}', TB.load(os.path.join(RES, f'G{g}.csv'), 100 * (g + 1)))); g += 1
K = len(tabs); OUT['K'] = K
reg = {}
for si, s in enumerate(S.SCN):
    rec = []
    for ti, (nm, T) in enumerate(tabs):
        M = T[s]; mu = M.mean(1); pk = panel(M, 60, seed=5000 + 100 * si + ti)
        b, sh = plurality(pk, mu); lead, sub = best_subset(M)
        rec.append(dict(base=POLS[b], share=sh, lead=POLS[lead], in_sub=PI[BASE[s]] in sub, nsub=len(sub), eq_lead=(b == lead), eff=effn(pk)))
    pooled = np.concatenate([T[s] for _, T in tabs], 1); pm = pooled.mean(1); po = int(np.argmax(pm))
    cb = Counter(r['base'] for r in rec); n_ref = cb.get(BASE[s], 0)
    reg[s] = dict(base_counts=dict(cb), n_ref=n_ref, ref_ci=wilson(n_ref, K), n_in_sub=sum(r['in_sub'] for r in rec),
                  n_eq_lead=sum(r['eq_lead'] for r in rec), modal_mean=float(np.mean([r['share'] for r in rec])),
                  modal_min=float(min(r['share'] for r in rec)), modal_max=float(max(r['share'] for r in rec)),
                  effn=float(np.mean([r['eff'] for r in rec])), nsub=float(np.mean([r['nsub'] for r in rec])),
                  pooled_opt=POLS[po], pooled_npv=float(pm[po]), ref_pooled_npv=float(pm[PI[BASE[s]]]),
                  pooled_loss=float(pm[po] - pm[PI[BASE[s]]]),
                  sq_loss=float(pm[po] - pm[PI['mid|mid|attrit|dual|base']]), ad_loss=float(pm[po] - pm[PI['adaptive']]))
    print(s, 'ref', n_ref, '/', K, 'in_sub', reg[s]['n_in_sub'], 'eq_lead', reg[s]['n_eq_lead'], 'pooled', POLS[po], round(pm[po], 2),
          'ref', round(pm[PI[BASE[s]]], 2), dict(cb), flush=True)
    reg[s]['_pm'] = pm
OUT['regen'] = {s: {k: v for k, v in reg[s].items() if k != '_pm'} for s in S.SCN}
PM = {s: reg[s]['_pm'] for s in S.SCN}  # 풀링 평균(1,700회)

# ---------------------------------------------------------------- 2. 교차 후회와 최소최대 후회
cross = {}
for sa in S.SCN:
    for sb in S.SCN:
        p = BASE[sa]; cross[f'{sa}->{sb}'] = float(PM[sb].max() - PM[sb][PI[p]])
mm = np.maximum(PM['EC'].max() - PM['EC'], PM['BCS'].max() - PM['BCS'])
o = np.argsort(mm)[:6]
OUT['cross'] = dict(matrix=cross, minimax=[(POLS[i], float(mm[i]), float(PM['EC'].max() - PM['EC'][i]), float(PM['BCS'].max() - PM['BCS'][i])) for i in o],
                    base_max={s: float(mm[PI[BASE[s]]]) for s in S.SCN}, base_rank={s: int((mm < mm[PI[BASE[s]]]).sum() + 1) for s in S.SCN},
                    opt={s: dict(pol=POLS[int(np.argmax(PM[s]))], npv=float(PM[s].max())) for s in S.SCN})
print('minimax', OUT['cross']['minimax'][:3], 'cross', cross, flush=True)

# ---------------------------------------------------------------- 3. 전략의 시뮬레이션 의미
CMP = {'기준(EC)': BASE['EC'], '기준(BCS)': BASE['BCS'], '현상 유지': 'mid|mid|attrit|dual|base', '무인화 경주': 'mid|high|cut|CNint|base',
       '고용 수호': 'mid|low|retain|allied|base', '복원력 요새': 'mid|mid|attrit|allied|hard', '적응 전략': 'adaptive'}
PS = TB.PS


def traj(scn, pol, reps=100):
    acc = defaultdict(list); riv = defaultdict(list); byattr = defaultdict(list); comp = defaultdict(list); npvs = []
    for r in range(reps):
        w = S.World(scn, PS[pol], r); w.run(); pf = w.payoff(); npvs.append(pf['npv'])
        for j, h in enumerate(w.kh):
            for k in ('rev', 'op', 'A', 'h', 'R', 'share', 'out', 'levy', 'fine', 'capex', 'res', 'retrain', 'sever', 'fcf'): acc[(k, j)].append(h[k])
            for ri, f in enumerate(S.RIV):
                hh = w.hist[f][j]
                riv[(f, 'share', j)].append(hh['share']); riv[(f, 'low', j)].append(1. if hh['price'] == 'low' else 0.)
                riv[(f, 'A', j)].append(hh['A']); riv[(f, 'out', j)].append(hh['out'])
        byattr[bool(w.th.get('state', False))].append(pf['npv'])
        pv = lambda key: sum(h[key] / (1 + w.th['disc']) ** (j + 1) for j, h in enumerate(w.kh))
        tv = max(w.last_op, 0) * w.th['tvm'] / (1 + w.th['disc']) ** S.NT
        opv = sum(h['op'] / (1 + w.th['disc']) ** (j + 1) for j, h in enumerate(w.kh)) + tv
        comp['operating'].append(opv / 1000.)
        for k in ('capex', 'res', 'retrain', 'sever', 'levy', 'fine'): comp[k].append(-pv(k) / 1000.)
    m = lambda k: [float(np.mean(acc[(k, j)])) for j in range(S.NT)]
    return dict(npv=float(np.mean(npvs)), npv_sd=float(np.std(npvs, ddof=1)), npv_p10=float(np.percentile(npvs, 10)), npv_p90=float(np.percentile(npvs, 90)),
                npv_arr=[float(x) for x in npvs],
                rev=m('rev'), op=m('op'), A=m('A'), h=m('h'), R=m('R'), share=m('share'), out=m('out'), levy=m('levy'), fine=m('fine'),
                comp={k: float(np.mean(v)) for k, v in comp.items()},
                comp_arr={k: [float(x) for x in v] for k, v in comp.items()},
                riv={f: dict(share=[float(np.mean(riv[(f, 'share', j)])) for j in range(S.NT)], low=[float(np.mean(riv[(f, 'low', j)])) for j in range(S.NT)],
                             A=[float(np.mean(riv[(f, 'A', j)])) for j in range(S.NT)], out=[float(np.mean(riv[(f, 'out', j)])) for j in range(S.NT)]) for f in S.RIV},
                attr={('state' if k else 'rogue'): float(np.mean(v)) for k, v in byattr.items()} if scn == 'BCS' else None)


MEAN = {}
for s in S.SCN:
    MEAN[s] = {nm: traj(s, p) for nm, p in CMP.items()}
    print(s, {nm: round(v['npv'], 2) for nm, v in MEAN[s].items()}, flush=True)
# 쌍대 분해: 기준 전략 - 현상 유지 (같은 난수)
dec = {}
for s in S.SCN:
    b = MEAN[s]['기준(EC)' if s == 'EC' else '기준(BCS)']; q = MEAN[s]['현상 유지']
    d = {k: float(np.mean(np.array(b['comp_arr'][k]) - np.array(q['comp_arr'][k]))) for k in b['comp_arr']}
    d['total'] = float(np.mean(np.array(b['npv_arr']) - np.array(q['npv_arr'])))
    dd = np.array(b['npv_arr']) - np.array(q['npv_arr']); d['se'] = float(dd.std(ddof=1) / math.sqrt(len(dd)))
    d['win'] = float((dd > 0).mean())
    dec[s] = d
OUT['dec'] = dec
OUT['mean'] = {s: {nm: {k: v for k, v in d.items() if not k.endswith('_arr')} for nm, d in MEAN[s].items()} for s in S.SCN}
print('dec', dec, flush=True)

# 교차 적용(각 시나리오의 기준 전략을 다른 시나리오에서)
OUT['cross_npv'] = {f'{sa}->{sb}': float(PM[sb][PI[BASE[sa]]]) for sa in S.SCN for sb in S.SCN}

# ---------------------------------------------------------------- 4. 정적 분석 대비
fn = os.path.join(RES, 'W_static.csv')
if os.path.exists(fn):
    Wt = {s: np.full((NP, 100), np.nan) for s in S.SCN}
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        Wt[r['scn']][PI[r['pol']], int(r['rep'])] = float(r['npv'])
    stat = {}
    A_t = tabs[0][1]
    for si, s in enumerate(S.SCN):
        M = Wt[s]; mu = M.mean(1); pk = panel(M, 60, seed=9000 + si); b, sh = plurality(pk, mu); lead, sub = best_subset(M)
        muw = A_t[s].mean(1)
        import stats_np as st
        rho = float(st.spearman(mu, muw)[0])
        stat[s] = dict(base=POLS[b], share=sh, lead=POLS[lead], same_as_wargame=(POLS[b] == BASE[s]), npv_static_of_base=float(mu[PI[BASE[s]]]),
                       npv_war_of_base=float(muw[PI[BASE[s]]]), static_npv_of_static_base=float(mu[b]), war_npv_of_static_base=float(muw[b]),
                       loss_if_static=float(muw[PI[BASE[s]]] - muw[b]), rank_corr=rho, mean_bias=float((mu - muw).mean()),
                       static_rank_of_war_base=int((mu > mu[PI[BASE[s]]]).sum() + 1))
        print('static', s, stat[s], flush=True)
    OUT['static'] = stat

# ---------------------------------------------------------------- 5. 반응 강도
fn = os.path.join(RES, 'R_react.csv')
if os.path.exists(fn):
    d = defaultdict(list)
    for r in csv.DictReader(open(fn, encoding='utf-8')): d[(r['scn'], r['pol'], r['par'])].append(float(r['npv']))
    A_t = tabs[0][1]
    rr = {}
    for s in S.SCN:
        for p in sorted(set(k[1] for k in d if k[0] == s)):
            rr[f'{s}|{p}'] = {'lam0': float(np.mean(d[(s, p, 'lam=0.0')])), 'lam1': float(A_t[s][PI[p]].mean()), 'lam2': float(np.mean(d[(s, p, 'lam=2.0')]))}
    OUT['react'] = rr
    print('react', json.dumps(rr, ensure_ascii=False)[:400], flush=True)

# ---------------------------------------------------------------- 6. 민감도
fn = os.path.join(RES, 'S_sens.csv')
if os.path.exists(fn):
    d = defaultdict(list)
    for r in csv.DictReader(open(fn, encoding='utf-8')): d[(r['par'], r['scn'], r['pol'])].append(float(r['npv']))
    pars = sorted(set(k[0] for k in d))
    sens = {}
    for pi_, par in enumerate(pars):
        for si, s in enumerate(S.SCN):
            M = np.array([d[(par, s, p)] for p in POLS]); mu = M.mean(1)
            pk = panel(M, 60, seed=7000 + 10 * pi_ + si); b, sh = plurality(pk, mu); lead = int(np.argmax(mu))
            sens[f'{par}|{s}'] = dict(base=POLS[b], lead=POLS[lead], share=sh, ref_loss=float(mu[lead] - mu[PI[BASE[s]]]),
                                      ref_rank=int((mu > mu[PI[BASE[s]]]).sum() + 1), lead_npv=float(mu[lead]))
    OUT['sens'] = sens
    for k, v in sens.items(): print('sens', k, v['base'], 'loss', round(v['ref_loss'], 2), 'rank', v['ref_rank'])

# ---------------------------------------------------------------- 7. 2턴 전략 전환
fn = os.path.join(RES, 'X_switch.csv')
if os.path.exists(fn):
    d = defaultdict(list)
    for r in csv.DictReader(open(fn, encoding='utf-8')): d[(r['scn'], r['pol'])].append(float(r['npv']))
    ks = sorted(set(k[1].split('~')[0] for k in d))
    P2 = POLS[:-1]
    xs = {}
    for s in S.SCN:
        for p1 in ks:
            mu = np.array([np.mean(d[(s, f'{p1}~{p2}')]) for p2 in P2]); j = int(np.argmax(mu))
            xs[f'{s}|{p1}'] = dict(best_p2=P2[j], npv=float(mu[j]), keep=float(mu[P2.index(p1)]) if p1 in P2 else None)
    cand = {}
    for p1 in ks:
        cand[p1] = (xs[f'EC|{p1}']['npv'] + xs[f'BCS|{p1}']['npv']) / 2
    p1_star = max(cand, key=cand.get)
    # 분기를 모르고 한 전략을 끝까지 쓰는 경우의 최선(풀링 평균 기준)
    commit = {p: (PM['EC'][PI[p]] + PM['BCS'][PI[p]]) / 2 for p in POLS}
    cb = max(commit, key=commit.get)
    OUT['switch'] = dict(table=xs, p1_cand_avg=cand, p1_star=p1_star, commit_best=cb, commit_avg=float(commit[cb]),
                         known_avg=float((PM['EC'].max() + PM['BCS'].max()) / 2),
                         switch_avg=float(cand[p1_star]))
    print('switch p1*', p1_star, 'commit', cb, round(commit[cb], 2), 'switch', round(cand[p1_star], 2), 'known', round((PM['EC'].max() + PM['BCS'].max()) / 2, 2), flush=True)

json.dump(OUT, open(os.path.join(RES, 'a2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved')
