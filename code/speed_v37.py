"""v3.7: (gen) 새 독립 대국 N8-N23(rep 2800-4399) 생성, (time) 성과표 1개 병렬 시간 5회 반복, (conv) 겹치지 않는 블록으로 R별 재현율·최선 집합 크기.
python speed_v37.py gen | time | conv"""
import os, sys, json, time, platform, numpy as np
import sim2 as S
import table2 as TB
from core import panel, plurality, best_subset, POLS, PI
RES = TB.RES; BASE = {'EC': 'low|high|cut|dual|base', 'BCS': 'low|high|cut|dual|hard'}
if __name__ != '__main__': pass
elif sys.argv[1] == 'gen':
    for k in range(8, 24):
        lo = 2000 + 100 * k; fn = os.path.join(RES, f'N{k}.csv')
        if not os.path.exists(fn): TB.run([(s, p, r, 1.0) for s in S.SCN for p in POLS for r in range(lo, lo + 100)], fn)
elif sys.argv[1] == 'time':
    out = dict(workers=14, logical_cpus=os.cpu_count(), cpu=platform.processor(), py=platform.python_version(), walls=[])
    for i in range(5):
        lo = 6000 + 100 * i; fn = os.path.join(RES, f'T37_{i}.csv')
        tasks = [(s, p, r, 1.0) for s in S.SCN for p in POLS for r in range(lo, lo + 100)]
        t0 = time.perf_counter(); TB.run(tasks, fn, workers=14); out['walls'].append(time.perf_counter() - t0); out['runs'] = len(tasks)
    PS = S.policy_space(); t0 = time.perf_counter(); n = 0
    for p in list(PS)[:20]:
        for r in range(5): S.run_one('BCS', PS[p], r); n += 1
    out['serial_s_per_run'] = (time.perf_counter() - t0) / n
    w = np.array(out['walls']); out.update(median=float(np.median(w)), min=float(w.min()), max=float(w.max()), speedup=float(out['serial_s_per_run'] * out['runs'] / np.median(w)))
    print(out); json.dump(out, open(os.path.join(RES, 'v37_timing.json'), 'w'), indent=1)
else:
    T = {s: [] for s in S.SCN}
    for k in range(24):
        t = TB.load(os.path.join(RES, f'N{k}.csv'), 2000 + 100 * k)
        for s in S.SCN: T[s].append(t[s])
    P = {s: np.concatenate(T[s], 1) for s in S.SCN}; N = P['EC'].shape[1]; rng = np.random.default_rng(37); out = {'N': N}
    for s in S.SCN:
        out[s] = {}
        for R in (20, 40, 60, 80, 100, 200):
            nb = N // R; hit = []; lead = []; ins = []; size = []
            for b in range(nb):
                M = P[s][:, b * R:(b + 1) * R]; mu = M.mean(1)
                l1, ss = best_subset(M); lead.append(int(np.argmax(mu)) == PI[BASE[s]]); ins.append(PI[BASE[s]] in ss); size.append(len(ss))
                bb, _ = plurality(panel(M, 60, seed=int(rng.integers(1e9))), mu); hit.append(POLS[bb] == BASE[s])
            f = lambda a: float(np.mean(a)); se = lambda a: float(np.sqrt(np.mean(a) * (1 - np.mean(a)) / nb))
            out[s][R] = dict(blocks=nb, hit=f(hit), hit_se=se(hit), leader=f(lead), leader_se=se(lead), in_subset=f(ins), size_mean=f(size), size_max=int(max(size)), size_le3=f(np.array(size) <= 3))
            print(s, R, out[s][R], flush=True)
    json.dump(out, open(os.path.join(RES, 'v37_conv.json'), 'w'), indent=1)
