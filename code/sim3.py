"""
[sim3: 경쟁사 적응 모드 추가] riv=exo(기본, sim2와 동일) | mimic(경쟁사가 K의 전년도 선택을 확률적으로 모방) | br(자동화·고용을 비용편익 최적반응으로 정하고 복원력은 K를 벤치마킹)
RAND 'Infinite Potential' 두 시나리오 기반 비즈니스 워게임 시뮬레이터 v2 (실측 보정 + 몬테카를로).

모든 모수는 params_agi.py의 대장(범위·등급·출처)에서 뽑는다. 반복(rep)마다 범위 안에서 모수 벡터 th를 추출하고
(공통 난수: 전략과 무관), 그 th로 244개 전략 대안을 같은 세계에서 평가한다.
초점 기업 K(한국계 제조 수출기업), 경쟁 C(중국 무인공장형), J(일본·독일형), U(미국 리쇼어링형).
시나리오: EC(경제 위기), BCS(기업·시민사회: 2028 사이버 충격, 책임 소재 분기).
금액 $M. 연도 2027~2033.
"""
import numpy as np
from params_agi import draw, NT, T0

REG = ['NA', 'CN', 'RW']
D0 = np.array([100000., 130000., 120000.])
FIRMS = ['K', 'C', 'J', 'U']; RIV = ['C', 'J', 'U']
FRINGE = np.array([.60, .55, .70])
S0 = {'K': [.033, .0254, .079], 'C': [.03, .35, .13], 'J': [.03, .03, .15], 'U': [.20, .01, .04]}
FIX = .10
CAP_SLACK = 1.30
TAU0 = .35                                   # 2026 미국의 중국산 실효관세
TAU_BASE = {'K': .15, 'J': .125}             # 한·미(15%)·일·미 합의 기준 관세

PRICE = ['low', 'mid', 'high']; PMULT = {'low': .93, 'mid': 1.0, 'high': 1.07}
AUTO = ['low', 'mid', 'high']; A_INC = {'low': .02, 'mid': .06, 'high': .11}
CAPEX_RATE = {'low': .01, 'mid': .03, 'high': .06}
WORK = ['retain', 'attrit', 'cut']
SRC = ['CNint', 'dual', 'allied']
SRC_EXPO = {'CNint': 1.0, 'dual': .40, 'allied': .10}
SRC_CC = {'CNint': .50, 'dual': .25, 'allied': .05}
SRC_CAPEX = {'CNint': .90, 'dual': 1.0, 'allied': 1.18}
SRC_COST = {'CNint': -.015, 'dual': 0., 'allied': .025}
RES = ['base', 'enh', 'hard']; RES_TGT = {'base': .25, 'enh': .55, 'hard': .85}
RES_COST = {'base': .003, 'enh': .010, 'hard': .020}
STATUS_QUO = ('mid', 'mid', 'attrit', 'dual', 'base')
PERSONAS = {
    'C': dict(alpha=.60, tau=.30, retal=.7, auto=[.0, .2, .8], wk='cut', res=.30, src_expo=.0, cc=1.0),
    'J': dict(alpha=.20, tau=.45, retal=.2, auto=[.2, .6, .2], wk='attrit', res=.45, src_expo=.35, cc=.20),
    'U': dict(alpha=.45, tau=.50, retal=.3, auto=[.1, .4, .5], wk='attrit', res=.40, src_expo=.45, cc=.0),
}
SCN = ['EC', 'BCS']


def policy_space():
    out = {}
    for pr in PRICE:
        for au in AUTO:
            for wk in WORK:
                for sr in SRC:
                    for rs in RES:
                        out[f'{pr}|{au}|{wk}|{sr}|{rs}'] = ('fixed', (pr, au, wk, sr, rs))
    out['adaptive'] = ('adaptive', None)
    return out


def seed_of(key, rep):
    return sum(ord(c) * (i + 1) for i, c in enumerate(key)) * 1000 + rep


class World:
    def __init__(self, scn, policy, rep, lam=1.0, mode='wargame', replay=None, mod=None, riv='exo', riv_s=1.0):
        self.key, self.policy, self.lam, self.mode, self.replay = scn, policy, lam, mode, replay
        self.riv, self.riv_s, self.kprev = riv, riv_s, None
        rng = np.random.default_rng(seed_of(scn, rep)); self.rng = rng
        th = draw(scn, rng)                                   # 모수 벡터(공통 난수)
        if mod: th = mod(th)
        self.th = th
        self.dnoise = rng.normal(0, 1, (NT, 3)); self.u_r = rng.random((NT, 3, 3)); self.bg = rng.random(NT) < .05
        self.u_m = rng.random((NT, 3))                       # sim3 전용(기존 난수열 뒤에 뽑아 exo 결과를 보존)
        self.P = {f: dict(PERSONAS[f]) for f in RIV}
        for f in RIV:
            for q in ('alpha', 'tau', 'retal'): self.P[f][q] = PERSONAS[f][q] * th['pm_' + f]
            self.P[f]['alpha'] = min(.95, self.P[f]['alpha'])
        self.D = D0.copy(); self.t = 0
        self.A0 = {f: th['A0_' + f] for f in FIRMS}
        self.c = {f: 1 - th['m_' + f] - FIX for f in FIRMS}      # 2026 단위원가율(가격=1)
        self.st = {f: dict(A=self.A0[f], h=1.0, R=th['R0_' + f], stance='mid') for f in FIRMS}
        self.vol0 = {f: sum(D0[r] * S0[f][r] for r in range(3)) for f in FIRMS}
        self.out_carry = {f: 0. for f in FIRMS}
        self.kfcf, self.kh = [], []
        self.attack_seen = False
        self.hist = {f: [] for f in FIRMS}

    def clear(self, price, tau, qual, cap, D):
        BP = self.th['BP']; vol = np.zeros((4, 3)); share = np.zeros((4, 3)); fr = np.zeros(3)
        for r in range(3):
            v = np.array([np.log(S0[f][r]) - BP * (price[i] * (1 + tau[i][r]) - 1) + qual[i][r] for i, f in enumerate(FIRMS)])
            vf = np.log(FRINGE[r]); m = max(v.max(), vf); e = np.exp(v - m); ef = np.exp(vf - m); z = e.sum() + ef
            share[:, r] = e / z; fr[r] = ef / z
        vol = share * D[None, :]; tot = vol.sum(1)
        for i in range(4):
            if tot[i] > cap[i] > 0:
                s = cap[i] / tot[i]; short = vol[i] * (1 - s); vol[i] *= s
                free = share.copy(); free[i] = 0
                for r in range(3):
                    base = free[:, r].sum() + fr[r]
                    if base > 0: vol[:, r] += free[:, r] / base * short[r]
        return vol

    def k_decide(self):
        kind, p = self.policy; t = self.t; th = self.th
        if kind == 'fixed': return p
        if kind == 'switch': return p[0] if t < 1 else p[1]
        pr, au, wk, sr, rs = ('mid', 'mid', 'attrit', 'dual', 'enh')
        if th['ctrl'][t] >= .7: sr = 'allied'
        elif th['ctrl'][t] >= .5: sr = 'dual'
        if self.attack_seen: rs, wk = 'hard', 'retain'
        if th['levy'] >= .02 and th['theta'][t] > 0: wk, au = 'retain', 'mid'
        if th['tar'][t] >= .5 and th['defl'] > .02: pr = 'low'
        return (pr, au, wk, sr, rs)

    def _br(self, f, t, dec, ctrl, gam, cdef):
        th = self.th; P = self.P[f]; s = self.st[f]; rho = 1 - ctrl * P['src_expo']; H = 3.; rev_ref = self.vol0[f]; hp = s['h']

        def ucf(A, h):
            nl = (1 - th['sL']) * (1 - th['gamma'] * A * (gam / th['gamma'])) / (1 - th['gamma'] * self.A0[f]) * (1 + (.015 if f in ('J', 'U') else 0.) + ctrl * .05 * P['src_expo'])
            return self.c[f] * (nl + th['sL'] * h)
        u0 = ucf(s['A'], hp); us = []; cands = []
        for au in AUTO:
            if th['levy'] >= .02 and th['theta'][t] > 0 and f != 'C' and au == 'high': continue
            An = min(.92, s['A'] + A_INC[au] * rho)
            for wk in WORK:
                hn = (1 - th['lab'] * An) / (1 - th['lab'] * self.A0[f])
                if wk == 'retain': h2 = max(hn, .90) if hp > .9 else hp
                elif wk == 'attrit': h2 = max(hn, hp * .93)
                else: h2 = hn
                ben = H * rev_ref * (u0 - ucf(An, h2)) * cdef
                cost = CAPEX_RATE[au] * th['capx'] * rev_ref * rho + (th['sev'] * th['sL'] * self.c[f] * rev_ref * cdef * max(0., hp - h2) if wk != 'retain' else 0.)
                us.append((ben - cost) / rev_ref); cands.append((au, wk))
        us = np.array(us) / max(P['tau'] * .10, 1e-6); pz = np.exp(us - us.max()); pz /= pz.sum(); c = np.cumsum(pz)
        j = min(len(cands) - 1, int(np.searchsorted(c, self.u_m[t, RIV.index(f)])))
        dec[f]['auto'], dec[f]['wk'] = cands[j]

    def rival_auto(self, f, t):
        pa = self.P[f]['auto']; u = self.u_r[t, RIV.index(f), 0]
        a = 0 if u < pa[0] else (1 if u < pa[0] + pa[1] else 2)
        if self.th['levy'] >= .02 and self.th['theta'][t] > 0 and f != 'C': a = min(a, 1)
        return AUTO[a]

    def step(self):
        t = self.t; th = self.th; yr = T0 + t
        for r in range(3): self.D[r] *= 1 + th['g'][r][t] + th['sd'][r] * self.dnoise[t, r]
        d = th['defl']; pref = (1 - d) ** (t + 1); cdef = (1 - .5 * d) ** (t + 1)
        gam = th['gamma'] * (th['gam_mult'] if t >= 2 else 1.0)
        ctrl = min(1., th['ctrl'][t]); tcn = th['tar'][t]
        kd = self.k_decide(); dec = {'K': dict(price=kd[0], auto=kd[1], wk=kd[2], src=kd[3], res=kd[4])}
        for f in RIV:
            P = self.P[f]; res_t = P['res'] + (.35 if (self.attack_seen and f != 'C') else (.15 if self.attack_seen else 0))
            dec[f] = dict(auto=self.rival_auto(f, t), wk=P['wk'], res=min(.9, res_t), price=self.st[f]['stance'], src=None)
        if self.riv == 'mimic' and self.kprev is not None:
            for ri, f in enumerate(RIV):
                if self.u_m[t, ri] < min(.95, .5 * self.riv_s * th['pm_' + f]):
                    dec[f]['auto'] = self.kprev[1]; dec[f]['wk'] = self.kprev[2]; dec[f]['res'] = RES_TGT[self.kprev[4]]
        elif self.riv == 'br':
            for ri, f in enumerate(RIV):
                self._br(f, t, dec, ctrl, gam, cdef)
                if t >= 1: dec[f]['res'] = min(.9, dec[f]['res'] + .5 * max(0., self.st['K']['R'] - dec[f]['res']))
        for f in FIRMS:
            s = self.st[f]; dd = dec[f]
            if f == 'K':
                rho = 1 - ctrl * SRC_EXPO[dd['src']]; capm = SRC_CAPEX[dd['src']]; cc = SRC_CC[dd['src']]; rt = RES_TGT[dd['res']]
            else:
                rho = 1 - ctrl * self.P[f]['src_expo']; capm = 1.0; cc = self.P[f]['cc']; rt = dd['res']
            s['rho'], s['capm'], s['cc'] = rho, capm, cc
            s['A'] = min(.92, s['A'] + A_INC[dd['auto']] * rho)
            s['R'] = s['R'] + .6 * (rt - s['R'])
            hn = (1 - th['lab'] * s['A']) / (1 - th['lab'] * self.A0[f]); hp = s['h']
            if dd['wk'] == 'retain': s['h'] = max(hn, .90) if hp > .9 else hp
            elif dd['wk'] == 'attrit': s['h'] = max(hn, hp * .93)
            else: s['h'] = hn
            s['sev'] = max(0., hp - s['h']); s['d'] = dd
        att = np.zeros(4)
        if th['attack'] and t == 1:
            self.attack_seen = True
            for i, f in enumerate(FIRMS):
                s = self.st[f]; hr = {'retain': 1., 'attrit': .5, 'cut': 0.}[s['d']['wk']]
                att[i] = min(.9, th['S'] * (.2 + .8 * s['A']) * (1 - .85 * s['R']) * (1 - .3 * hr))
                self.out_carry[f] = att[i] * .4
        elif th['attack'] and t >= 2:
            for i, f in enumerate(FIRMS): att[i] = self.out_carry[f]; self.out_carry[f] = 0.
        elif self.bg[t]:
            for i, f in enumerate(FIRMS):
                s = self.st[f]; att[i] = min(.3, .08 * (.2 + .8 * s['A']) * (1 - .85 * s['R']))
        uc = {}; qual = np.zeros((4, 3)); tau = np.zeros((4, 3)); cap = np.zeros(4); prc = np.zeros(4)
        for i, f in enumerate(FIRMS):
            s = self.st[f]; dd = s['d']
            add = SRC_COST[dd['src']] if f == 'K' else (.015 if f in ('J', 'U') else 0.)
            ex = SRC_EXPO[dd['src']] if f == 'K' else self.P[f]['src_expo']
            nl = (1 - th['sL']) * (1 - th['gamma'] * s['A'] * (gam / th['gamma'])) / (1 - th['gamma'] * self.A0[f]) * (1 + add + ctrl * .05 * ex)
            uc[f] = self.c[f] * (nl + th['sL'] * s['h'])
            prc[i] = PMULT[dd['price']]
            for r in range(3):
                q = 0.
                if r == 0:
                    if f == 'C': tau[i][r] = (1 + tcn) / (1 + TAU0) - 1
                    elif f == 'K': tau[i][r] = (1 + TAU_BASE['K'] + s['cc'] * max(0., tcn - TAU0)) / (1 + TAU_BASE['K']) - 1
                    elif f == 'J': tau[i][r] = (1 + TAU_BASE['J'] + s['cc'] * max(0., tcn - TAU0)) / (1 + TAU_BASE['J']) - 1
                    q -= th['unrest'] * max(0., .80 - s['h']) * (1 if t >= 1 else 0)
                    if f == 'K' and dd['wk'] == 'retain' and t >= 1: q += .17 * th['unrest']
                if r == 2:
                    q -= .5 * th['unrest'] * max(0., .80 - s['h']) * (1 if t >= 1 else 0)
                    if f == 'K' and dd['wk'] == 'retain' and t >= 1: q += .08 * th['unrest']
                if r == 1 and f != 'C':
                    q -= th['buycn'][t]
                    if f == 'K':
                        loc = min(1., th['buycn'][t] * 3 + .2)
                        q += {'CNint': .5 * (loc - .2), 'dual': 0., 'allied': -.15 * loc}[dd['src']]
                if self.attack_seen and th['attack'] and t >= 2: q += th['trust'] * (s['R'] - .45)
                qual[i][r] = q
            cap[i] = self.vol0[f] * CAP_SLACK * (1 + .25 * s['A']) * (1 + .02 * t) * (1 - att[i])
        for ri, f in enumerate(RIV):
            i = FIRMS.index(f); P = self.P[f]; us = []; rev_ref = max(self.vol0[f], 1.)
            for sn in PRICE:
                pp = prc.copy(); pp[i] = PMULT[sn]
                v = self.clear(pp, tau, qual, cap, self.D)
                prof = (v[i] * (pp[i] * pref - uc[f] * cdef)).sum(); shr = v[i].sum() / self.D.sum()
                u = prof / rev_ref + P['alpha'] * shr * 1.2
                if sn == 'low' and self.st['K']['stance'] == 'low': u += P['retal'] * self.lam * .08
                us.append(u)
            us = np.array(us) / max(P['tau'] * .10, 1e-6)
            if self.mode == 'static' and self.replay is not None: sn = self.replay[t][f]
            else:
                pz = np.exp(us - us.max()); pz /= pz.sum(); c = np.cumsum(pz); sn = PRICE[min(2, int(np.searchsorted(c, self.u_r[t, ri, 1])))]
            prc[i] = PMULT[sn]; self.st[f]['d']['price'] = sn
        vol = self.clear(prc, tau, qual, cap, self.D)
        s = self.st['K']; dd = s['d']
        revr = vol[0] * prc[0] * pref; rev = revr.sum()
        costv = vol[0].sum() * uc['K'] * cdef
        fixed = FIX * self.vol0['K'] * (1 - .5 * d) ** (t + 1)
        op = rev - costv - fixed
        capex = CAPEX_RATE[dd['auto']] * th['capx'] * max(rev, 5000.) * s['capm'] * s['rho']
        res_sp = RES_COST[dd['res']] * th['rcost'] * rev
        retrain = (.012 * rev) if dd['wk'] == 'retain' else 0.
        sever = th['sev'] * th['sL'] * self.c['K'] * vol[0].sum() * cdef * s['sev'] if dd['wk'] != 'retain' else 0.
        shortfall = max(0., th['theta'][t] - s['h'])
        levy = th['levy'] * (revr[0] + revr[2]) * min(1., shortfall / .30)
        fine = th['mand'] * (revr[0] + revr[2]) * max(0., .5 - s['R']) / .5 if (th['mand'] > 0 and t >= 2) else 0.
        fcf = op - capex - res_sp - retrain - sever - levy - fine
        self.kfcf.append(fcf); self.last_op = op; self.kprev = kd
        for ri, f in enumerate(FIRMS):
            st = self.st[f]; st['stance'] = st['d']['price']
            self.hist[f].append(dict(yr=yr, share=float(vol[ri].sum() / self.D.sum()), A=float(st['A']), h=float(st['h']), R=float(st['R']),
                                     out=float(att[ri]), price=st['d']['price']))
        self.kh.append(dict(yr=yr, rev=float(rev), op=float(op), fcf=float(fcf), capex=float(capex), levy=float(levy), fine=float(fine),
                            res=float(res_sp), retrain=float(retrain), sever=float(sever), out=float(att[0]), A=float(s['A']), h=float(s['h']),
                            R=float(s['R']), share=float(vol[0].sum() / self.D.sum()), vol=[float(x) for x in vol[0]]))
        self.t += 1

    def run(self):
        rec = []
        for _ in range(NT):
            self.step(); rec.append({f: self.st[f]['d']['price'] for f in RIV})
        return rec

    def payoff(self):
        th = self.th; n = sum(x / (1 + th['disc']) ** (i + 1) for i, x in enumerate(self.kfcf))
        tv = max(self.last_op, 0) * th['tvm'] / (1 + th['disc']) ** NT
        return dict(npv=(n + tv) / 1000., share=self.kh[-1]['share'])


def run_one(scn, pol, rep, lam=1.0, mode='wargame', replay=None, mod=None, riv='exo', riv_s=1.0):
    w = World(scn, pol, rep, lam, mode, replay, mod, riv, riv_s); w.run(); return w.payoff()


def baseline_replay(scn, rep, lam=1.0):
    return World(scn, ('fixed', STATUS_QUO), rep, lam).run()
