"""그림 1: 수행 절차와 구현 상태. python fig_proc.py → ../figures/fig_proc.png"""
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
COL = {'done': ('#D8EBDD', '#2E7D4F'), 'manual': ('#FBEBCB', '#B7791F'), 'todo': ('#E6E8EC', '#6B7280')}
steps = [
    ('1. Scenario input', 'External narrative', 'manual', 'Done by hand\nfor 2 RAND scenarios\n(Table 1); time not\nmeasured'),
    ('2. Player derivation', 'Players fit to scenario\n(default set if no spec)', 'todo', 'Not implemented:\nplayers fixed by author;\nAI step proposed'),
    ('3. Player traits', 'Traits from internet\narticles + evidence log', 'todo', 'Not implemented:\ntyped personas;\nAI step proposed'),
    ('4. Ranges + draws', 'Variable ranges from\npast data; random draws', 'done', 'Implemented:\n38 parameters (A/B/C);\n39 s per payoff table\n(14 workers, median of 5)'),
    ('5. Baseline strategy', 'Panel plurality,\nbest subset, regret', 'done', 'Implemented:\n0.02 s analysis;\nbest subset 1-2 alternatives\nat 100 draws'),
]
fig, ax = plt.subplots(figsize=(7.2, 2.6)); ax.set_xlim(0, 100); ax.set_ylim(6, 49); ax.axis('off')
w, h, gap = 17.6, 11.5, 2.4; x0 = 1.2
for i, (t, sub, st, note) in enumerate(steps):
    x = x0 + i * (w + gap); fc, ec = COL[st]
    ax.add_patch(FancyBboxPatch((x, 31), w, h + 4, boxstyle='round,pad=0.25,rounding_size=1.2', fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, 31 + h + 1.3, t, ha='center', va='center', fontsize=5.3, fontweight='bold')
    ax.text(x + w / 2, 31 + 6.2, sub, ha='center', va='center', fontsize=5.2, linespacing=1.15)
    ax.text(x + w / 2, 23.2, note, ha='center', va='top', fontsize=5.2, color='#374151', linespacing=1.2)
    if i < 4: ax.add_patch(FancyArrowPatch((x + w + 0.35, 38.5), (x + w + gap - 0.35, 38.5), arrowstyle='-|>', mutation_scale=8, color='#374151', lw=1))
# 갱신 경로
ax.add_patch(FancyArrowPatch((x0 + 4 * (w + gap) + w / 2, 30.2), (x0 + 3 * (w + gap) + w / 2, 30.2), connectionstyle='arc3,rad=0', arrowstyle='-|>', mutation_scale=0.1, lw=0))
ax.annotate('', xy=(x0 + 3 * (w + gap) + w / 2, 28.6), xytext=(x0 + 4 * (w + gap) + w / 2, 28.6), arrowprops=dict(arrowstyle='-|>', color='#1D4ED8', lw=1.1))
ax.text(x0 + 3.5 * (w + gap) + w / 2, 26.9, 'new signal: update ranges and re-run steps 4-5', ha='center', va='top', fontsize=5.2, color='#1D4ED8')
for j, (k, lab) in enumerate((('done', 'Implemented and measured'), ('manual', 'Done by hand'), ('todo', 'Proposed, not implemented'))):
    fc, ec = COL[k]; xx = 12 + j * 30
    ax.add_patch(FancyBboxPatch((xx, 8.0), 3, 3, boxstyle='round,pad=0.1', fc=fc, ec=ec, lw=1)); ax.text(xx + 4.3, 9.5, lab, va='center', fontsize=5.6)
fig.canvas.draw(); rd = fig.canvas.get_renderer()
bx = [p for p in ax.patches if isinstance(p, FancyBboxPatch)][:5]
for p in bx:
    pb = p.get_window_extent(rd)
    for t in ax.texts:
        tb = t.get_window_extent(rd); cx = (tb.x0 + tb.x1) / 2
        if pb.x0 < cx < pb.x1 and pb.y0 < (tb.y0 + tb.y1) / 2 < pb.y1:
            m = min(tb.x0 - pb.x0, pb.x1 - tb.x1)
            if m < 4: print('TIGHT', round(m, 1), t.get_text()[:30])
for t in ax.texts:
    tb = t.get_window_extent(rd)
    if tb.x0 < 0 or tb.x1 > fig.bbox.x1: print('OUT', t.get_text()[:30])
plt.savefig(os.path.join(FIG, 'fig_proc.png'), dpi=300, bbox_inches='tight'); print('ok')
