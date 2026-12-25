"""Figure 8: margin violations per attack with the anchored band, as a share of the decisions the attack changes. The
reference band has no violation in any run. Every value comes from numbers.csv (keys v33.att.*)."""
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S

S.setup()
import csv
VALUES = Path(__file__).resolve().parents[1] / 'numbers.csv'
V = {}
with open(VALUES, encoding='utf-8', newline='') as f:
    for row in csv.DictReader(f):
        try:
            V[row['key']] = float(row['value'].replace(',', ''))
        except ValueError:
            pass

ATT = [('a3bias', 'bias'), ('a3spike', 'spikes'), ('a3const', 'constant injection'), ('a4drift', 'drift'),
       ('a2k5', 'Sybil cloning'), ('a6band', 'adaptive, top of band'), ('a6low', 'adaptive, bottom of band'),
       ('a7silence', 'selective withdrawal')]
TOWN = {'de': 'Filderstadt (DE)', 'nl': 'Hilversum (NL)'}
COL = {'de': S.REGION_COL['DE'], 'nl': '#6F9FD0'}

fig = plt.figure(figsize=(S.W1, 66 * S.MM))
ax = fig.add_axes([0.40, 0.13, 0.56, 0.68])
H = 0.36
ymax = 0.0
for i, (k, lab) in enumerate(ATT):
    for j, r in enumerate(('de', 'nl')):
        fl = V[f'v33.att.{r}.{k}.anc.flips']
        vi = V[f'v33.att.{r}.{k}.anc.viol']
        share = 100 * vi / fl if fl else 0.0
        ymax = max(ymax, share)
        y = i + (-H / 2 if r == 'de' else H / 2)
        ax.barh(y, share, height=H, color=COL[r], label=TOWN[r] if i == 0 else None)
        ax.text(share + 0.15, y, f'{int(vi):,}', va='center', ha='left', fontsize=6, color=S.INK2)
ax.set_yticks(range(len(ATT)))
ax.set_yticklabels([lab for _, lab in ATT])
ax.invert_yaxis()
ax.set_xlim(0, ymax * 1.35 + 0.5)
ax.set_xlabel('Violations, anchored band (% of flips)')
ax.grid(axis='x', color=S.GRID, lw=0.5)
ax.set_axisbelow(True)
ax.text(-0.70, 1.16, 'Reference band: no violation in any run', transform=ax.transAxes, ha='left', va='bottom',
        fontsize=6.5, style='italic', color=S.INK2)
ax.legend(loc='lower left', bbox_to_anchor=(-0.72, 1.0), ncol=2, frameon=False, handlelength=1.2,
          columnspacing=1.0)
S.save(fig, 'fig8_violations')
