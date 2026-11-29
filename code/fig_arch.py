"""그림 2(구조): 글자가 상자를 넘치지 않게 다시 그린다. python fig_arch.py → ../figures/fig1_design.png (v3.6)"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(figsize=(7.4, 3.9)); ax.axis('off'); ax.set_xlim(0, 10.6); ax.set_ylim(0, 5)
items = []
def box(x, y, w, h, t, fc='#eef2f7', bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05', fc=fc, ec='#445', lw=.8); ax.add_patch(p)
    tx = ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=6.6, fontweight='bold' if bold else 'normal', linespacing=1.25)
    items.append((p, tx, t))
box(.1, 3.6, 3.0, 1.1, 'Scenario manager\nEC / BCS (RAND, 2026)\nshared Turn 1, branch 2028', '#f6efe0')
box(.1, 1.9, 3.0, 1.3, 'Policy rules\nUS tariff, employment levy,\nChina export control,\nresilience-mandate fine', '#f6efe0')
box(.1, .1, 3.0, 1.4, 'Parameter register\n38 ranges, grades A/B/C\nuniform draw per run', '#f6efe0')
box(3.8, 3.2, 3.3, 1.5, 'Decision agents\nK (strategy alternative)\nC, J, U (personas:\naggression, noise, retaliation)', '#e3efe5')
box(3.8, 1.4, 3.3, 1.4, 'Market engine (adjudication)\nlogit demand, tariffs, capacity,\noutage, costs, NPV of K', '#dde6f3', True)
box(3.8, .1, 3.3, .9, 'Trial-wargame payoff table\n244 alternatives x 100 draws', '#eef2f7')
box(7.8, 2.6, 2.7, 2.1, 'Strategist panel\n240 rule-based agents\n(neutral, averse,\nloss-averse, optimist)\nscreen 3 + refine 3', '#e3efe5')
box(7.8, .1, 2.7, 2.0, 'Baseline strategy\nplurality choice,\nbest subset,\nregeneration over 16 tables', '#f3dede', True)
for a, b in [((3.2, 4.1), (3.8, 4.0)), ((3.2, 2.5), (3.8, 2.3)), ((3.2, .8), (3.8, 1.7)), ((5.45, 3.2), (5.45, 2.8)), ((5.45, 1.4), (5.45, 1.0)), ((7.2, .5), (7.8, 3.0)), ((9.15, 2.6), (9.15, 2.1))]:
    ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='->', lw=1, color='#445'))
fig.canvas.draw(); rd = fig.canvas.get_renderer(); bad = 0
for p, tx, t in items:
    tb = tx.get_window_extent(rd); pb = p.get_window_extent(rd)
    m = min(tb.x0 - pb.x0, pb.x1 - tb.x1, tb.y0 - pb.y0, pb.y1 - tb.y1)
    if m < 6: bad += 1; print('TIGHT', round(m, 1), t[:30])
fig.savefig('../figures/fig1_design.png', dpi=200, bbox_inches='tight'); print('ok, tight', bad)
