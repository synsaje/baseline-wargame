import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
A = json.load(open('../results2/a2.json', encoding='utf-8')); OUT = '../figures/'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
NM = {'기준(EC)': 'EC baseline', '기준(BCS)': 'BCS baseline', '현상 유지': 'Status quo', '무인화 경주': 'Lights-out race', '고용 수호': 'Job guardian', '복원력 요새': 'Resilience fortress', '적응 전략': 'Adaptive'}
COL = {'EC': '#3a6ea5', 'BCS': '#c0504d'}
# Fig 1 design
fig, ax = plt.subplots(figsize=(7.2, 3.6)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
def box(x, y, w, h, t, fc='#eef2f7', bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05', fc=fc, ec='#445', lw=.8))
    ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=7.4, fontweight='bold' if bold else 'normal')
box(.1, 3.6, 2.6, 1.1, 'Scenario manager\nEC / BCS (RAND, 2026)\nshared Turn 1, branch in 2028', '#f6efe0')
box(.1, 1.9, 2.6, 1.2, 'Policy rules\nUS tariff, employment levy,\nChina export control,\nresilience-mandate fine', '#f6efe0')
box(.1, .1, 2.6, 1.3, 'Parameter register\n38 ranges, grades A/B/C\nuniform draw per run', '#f6efe0')
box(3.4, 3.2, 3.0, 1.5, 'Decision agents\nK (strategy alternative)\nC, J, U (personas: aggression,\nnoise, retaliation)', '#e3efe5')
box(3.4, 1.4, 3.0, 1.4, 'Market engine (adjudication)\nlogit demand, tariffs, capacity,\noutage, costs, NPV of K', '#dde6f3', True)
box(3.4, .1, 3.0, .9, 'Trial-wargame payoff table\n244 alternatives x 100 draws', '#eef2f7')
box(7.1, 2.6, 2.7, 2.1, 'Strategist panel\n240 rule-based agents\n(neutral, averse, loss-averse,\noptimist) screen 3 + refine 3', '#e3efe5')
box(7.1, .1, 2.7, 2.0, 'Baseline strategy\nplurality choice,\nbest subset, regeneration\nover 16 tables', '#f3dede', True)
for a, b in [((2.8, 4.1), (3.4, 4.0)), ((2.8, 2.5), (3.4, 2.3)), ((2.8, .8), (3.4, 1.7)), ((4.9, 3.2), (4.9, 2.8)), ((4.9, 1.4), (4.9, 1.0)), ((6.5, .5), (7.1, 3.0)), ((8.4, 2.6), (8.4, 2.1))]:
    ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='->', lw=1, color='#445'))
fig.savefig(OUT + 'fig1_design.png', dpi=200, bbox_inches='tight'); plt.close()
# Fig 2 NPV by strategy
fig, ax = plt.subplots(figsize=(7.2, 3.4)); names = list(NM); x = np.arange(len(names)); w = .38
for i, s in enumerate(['EC', 'BCS']):
    m = [A['mean'][s][n]['npv'] for n in names]; lo = [A['mean'][s][n]['npv'] - A['mean'][s][n]['npv_p10'] for n in names]; hi = [A['mean'][s][n]['npv_p90'] - A['mean'][s][n]['npv'] for n in names]
    ax.bar(x + (i - .5) * w, m, w, color=COL[s], label=s, yerr=[lo, hi], capsize=2, error_kw=dict(lw=.7))
ax.set_xticks(x); ax.set_xticklabels([NM[n] for n in names], rotation=20, ha='right'); ax.set_ylabel('Mean NPV of K (USD bn)\nbars: 10th-90th percentile')
ax.legend(frameon=False); fig.savefig(OUT + 'fig2_npv.png', dpi=200, bbox_inches='tight'); plt.close()
# Fig 3 trajectories
fig, axs = plt.subplots(2, 4, figsize=(7.6, 4.0), sharex=True); yrs = list(range(2027, 2034))
for r, s in enumerate(['EC', 'BCS']):
    bn = '기준(EC)' if s == 'EC' else '기준(BCS)'
    for c, (k, t, sc) in enumerate([('rev', 'Revenue (USD bn)', 1e-3), ('A', 'Automation', 1), ('h', 'Employment index', 1), ('share', 'Market share', 1)]):
        ax = axs[r, c]
        for n, ls, col in [(bn, '-', COL[s]), ('현상 유지', '--', '#777')]:
            ax.plot(yrs, [v * sc for v in A['mean'][s][n][k]], ls, color=col, lw=1.4, label=NM[n])
        ax.set_title(f'{s}: {t}', fontsize=8)
        if k == 'share': ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 1))
        ax.tick_params(labelsize=7)
axs[0, 0].legend(frameon=False, fontsize=7); fig.tight_layout(); fig.savefig(OUT + 'fig3_traj.png', dpi=200, bbox_inches='tight'); plt.close()
# Fig 4 BCS 2028 outage and attribution, plus regret/switch
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2))
ax = axs[0]; ns = ['기준(EC)', '기준(BCS)', '현상 유지', '무인화 경주', '고용 수호', '복원력 요새']; x = np.arange(len(ns))
ax.bar(x - .2, [A['mean']['BCS'][n]['attr']['state'] for n in ns], .4, color='#8c2d2a', label='Hostile state')
ax.bar(x + .2, [A['mean']['BCS'][n]['attr']['rogue'] for n in ns], .4, color='#e0a19f', label='Autonomous AI')
ax.set_xticks(x); ax.set_xticklabels([NM[n] for n in ns], rotation=30, ha='right', fontsize=7); ax.set_ylabel('Mean NPV in BCS (USD bn)'); ax.legend(frameon=False, fontsize=7); ax.set_title('(a) Attribution branch of the 2028 attack', fontsize=8)
import json as _j, os as _o
_h5 = _j.load(open(_o.path.join(_o.path.dirname(OUT.rstrip('/\\')), 'results2', 'h5_split.json'), encoding='utf-8')); _h5b = _j.load(open(_o.path.join(_o.path.dirname(OUT.rstrip('/\\')), 'results2', 'h5_split2.json'), encoding='utf-8'))
_k = list(_h5.keys())[:2]
vals = [np.mean([_h5[k]['commit'] for k in _k]), np.mean([_h5b[k]['nobranch'] for k in _k]), np.mean([_h5[k]['switch'] for k in _k])]
ax = axs[1]
ax.bar(['Best single\nstrategy', 'Best two-stage path,\nno branch info', 'Common Turn 1,\nswitch after branch'], vals, color=['#999', '#7fa6cf', '#3a6ea5'])
for i, v in enumerate(vals): ax.text(i, v + .1, f'{v:.2f}', ha='center', fontsize=8)
ax.set_ylim(18, 22); ax.set_ylabel('Average NPV over EC and BCS (USD bn)'); ax.set_title('(b) Value of switching at the branch', fontsize=8); ax.tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(OUT + 'fig4_branch.png', dpi=200, bbox_inches='tight'); plt.close()
# Fig 5 sensitivity
S = A['sens']; ks = sorted(set(k.split('|')[0] for k in S)); M = np.array([[S[f'{k}|{s}']['ref_loss'] for s in ['EC', 'BCS']] for k in ks])
fig, ax = plt.subplots(figsize=(4.6, 5.0)); im = ax.imshow(M, cmap='Reds', vmin=0, vmax=4, aspect='auto')
ax.set_xticks([0, 1]); ax.set_xticklabels(['EC', 'BCS']); ax.set_yticks(range(len(ks))); ax.set_yticklabels(ks, fontsize=7)
for i in range(len(ks)):
    for j in range(2): ax.text(j, i, f'{M[i, j]:.1f}', ha='center', va='center', fontsize=7, color='white' if M[i, j] > 2.5 else 'black')
plt.colorbar(im, ax=ax, label='NPV loss of the original baseline (USD bn)'); fig.savefig(OUT + 'fig5_sens.png', dpi=200, bbox_inches='tight'); plt.close()
print('figs ok')
