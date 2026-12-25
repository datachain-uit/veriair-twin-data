"""Figure 7: share of alerts whose collusion margin is at least two, by sensors per cell, by thinning the dense
cells, and by rule. Every value comes from numbers.csv (keys v33.*)."""
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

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


def v(k):
    return V[k]


TOWN = {'de': 'Filderstadt (DE)', 'nl': 'Hilversum (NL)'}
COL = {'de': S.REGION_COL['DE'], 'nl': '#6F9FD0'}
MK = {'de': 'o', 'nl': 's'}

fig = plt.figure(figsize=(S.W2, 66 * S.MM))
B, H = 0.17, 0.66
ax_a = fig.add_axes([0.062, B, 0.255, H])
ax_b = fig.add_axes([0.392, B, 0.255, H])
ax_c = fig.add_axes([0.722, B, 0.268, H])
YMAX = 90
for ax in (ax_a, ax_b, ax_c):
    ax.set_ylim(0, YMAX)
    ax.set_yticks(range(0, YMAX + 1, 20))
    ax.grid(axis='y', color=S.GRID, lw=0.5)
    ax.set_axisbelow(True)
ax_a.set_ylabel('Alerts that survive one device (%)')

# (a) density bins with cell-cluster intervals
MIN_CELLS = 5
BINS = ['34', '56', '79', '10']
BLAB = ['3–4', '5–6', '7–9', '≥10']
for i, r in enumerate(('de', 'nl')):
    dx = -0.09 if r == 'de' else 0.09
    xs = [j + dx for j in range(4)]
    ys = [100 * v(f'v33.bin.{r}.{b}.r1') for b in BINS]
    lo = [100 * v(f'v33.bin.{r}.{b}.lo') for b in BINS]
    hi = [100 * v(f'v33.bin.{r}.{b}.hi') for b in BINS]
    ax_a.plot(xs, ys, color=COL[r], lw=0.9, zorder=2)
    for j, b in enumerate(BINS):
        n = int(v(f'v33.bin.{r}.{b}.cells'))
        if n >= MIN_CELLS:
            ax_a.errorbar([xs[j]], [ys[j]], yerr=[[ys[j] - lo[j]], [hi[j] - ys[j]]], fmt=MK[r], color=COL[r],
                          mfc=COL[r], mec='white', mew=0.5, ms=4.4, elinewidth=0.8, capsize=1.8, zorder=3)
        else:
            # fewer than MIN_CELLS cells: a case observation, no cluster interval
            ax_a.plot([xs[j]], [ys[j]], MK[r], color=COL[r], mfc='white', mec=COL[r], mew=1.0, ms=4.4, zorder=3)
            ax_a.annotate(f'{n} cells,\ncase', (xs[j], ys[j]), xytext=(0, -7) if r == 'de' else (-12, 14), textcoords='offset points',
                          fontsize=5.5, ha='center' if r == 'de' else 'right', va='top', color=COL[r])
        ax_a.text(j + (-0.16 if r == 'de' else 0.16), -0.115, str(n), transform=ax_a.get_xaxis_transform(),
                  ha='center', va='top', fontsize=7, color=COL[r], style='italic', weight='bold')
ax_a.set_xticks(range(4))
ax_a.set_xticklabels(BLAB)
ax_a.set_xlim(-0.45, 3.45)
ax_a.set_xlabel('Sensors in the cell', labelpad=11)
S.panel_label(ax_a, '(a)')
S.title(ax_a, 'Denser cells, more robust alerts')
ax_a.text(-0.55, -0.115, 'cells', transform=ax_a.get_xaxis_transform(), fontsize=7, style='italic',
          color=S.INK2, va='top', ha='right')

# (b) thinning the dense cells
KS = ['3', '4', '5', '6', '7', '9']
XB = [3, 4, 5, 6, 7, 9]
XALL = 10.6
for r in ('de', 'nl'):
    ys = [100 * v(f'v33.thin.{r}.k{k}') for k in KS]
    dlo = [100 * v(f'v33.thin.{r}.k{k}.dlo') for k in KS]
    dhi = [100 * v(f'v33.thin.{r}.k{k}.dhi') for k in KS]
    xo = [x + (-0.12 if r == 'de' else 0.12) for x in XB]
    ax_b.errorbar(xo, ys, yerr=[[y - l for y, l in zip(ys, dlo)], [h - y for y, h in zip(ys, dhi)]], fmt='none',
                  ecolor=COL[r], elinewidth=0.8, capsize=1.6, zorder=2)
    ax_b.plot(xo, ys, color=COL[r], marker=MK[r], mfc=COL[r], mec='white', mew=0.5, lw=1.0, zorder=3)
    yall = 100 * v(f'v33.thin.{r}.kall')
    ax_b.plot([xo[-1], XALL], [ys[-1], yall], color=COL[r], lw=0.8, ls=(0, (2, 1.5)), zorder=2)
    ax_b.plot([XALL], [yall], marker=MK[r], color=COL[r], mfc='white', mec=COL[r], mew=1.0, zorder=3)
    n = int(v(f'v33.thin.cells.{r}'))
    lab_y = yall + (4 if r == 'nl' else -7)
    ax_b.text(XALL, lab_y, f'{n} cells', ha='center', va='bottom', fontsize=6, color=COL[r], style='italic')
ax_b.set_xticks(XB + [XALL])
ax_b.set_xticklabels(KS + ['all'])
ax_b.set_xlim(2.4, 11.3)
ax_b.set_xlabel('Sensors kept in the same dense cells')
S.panel_label(ax_b, '(b)')
S.title(ax_b, 'Same cells and hours, fewer sensors')

# (c) rule variants: robustness against recall
RULES = [  # key prefix, label
    ('agg.{r}.mean', 'mean'), ('agg.{r}.median', 'median'), ('agg.{r}.trim', 'trimmed'),
    ('band.{r}.k2d2', 'band ×2, ±2'), ('band.{r}.k1d5', 'band ±5'),
]
OFF = {  # label offsets in points (dx, dy, ha)
    ('de', 'mean'): (4, -2, 'left'), ('de', 'median'): (-4, 3, 'right'), ('de', 'trimmed'): (-4, -7, 'right'),
    ('de', 'band \u00d72, \u00b12'): (-4, 1, 'right'), ('de', 'band \u00b15'): (-4, 1, 'right'),
    ('nl', 'mean'): (4, -2, 'left'), ('nl', 'median'): (4, -2, 'left'), ('nl', 'trimmed'): (-4, -3, 'right'),
    ('nl', 'band \u00d72, \u00b12'): (4, 3, 'left'), ('nl', 'band \u00b15'): (4, 1, 'left'),
}
for r in ('de', 'nl'):
    for key, lab in RULES:
        k = 'v33.' + key.format(r=r)
        x = v(k + '.rec')
        y = 100 * v(k + '.r1')
        prec = v(k + '.prec')
        hollow = prec < 0.75
        star = lab == 'mean'
        ax_c.plot([x], [y], marker='*' if star else MK[r], ms=7.5 if star else 4.4, color=COL[r],
                  mfc='white' if hollow else COL[r], mec=COL[r] if hollow else 'white', mew=1.0 if hollow else 0.5,
                  zorder=3)
        dx, dy, ha = OFF[(r, lab)]
        ax_c.annotate(lab, (x, y), xytext=(dx, dy), textcoords='offset points', fontsize=6, ha=ha, va='center',
                      color=COL[r])
ax_c.set_xlim(0.35, 0.66)
ax_c.set_xticks([0.4, 0.5, 0.6])
ax_c.set_xlabel('Alert recall against honest sensors')
S.panel_label(ax_c, '(c)')
S.title(ax_c, 'Stricter rules trade recall or precision')

handles = [Line2D([], [], color=COL[r], marker=MK[r], mfc=COL[r], mec='white', lw=1.0, label=TOWN[r])
           for r in ('de', 'nl')]
handles += [Line2D([], [], color=S.INK2, marker='*', ms=7, lw=0, label='mean rule of VeriAir-Twin'),
            Line2D([], [], color=S.INK2, marker='o', mfc='white', mec=S.INK2, lw=0, label='precision below 0.75')]
fig.legend(handles=handles, loc='upper center', ncol=4, bbox_to_anchor=(0.53, 1.0), frameon=False,
           handlelength=1.8, columnspacing=1.6)
S.save(fig, 'fig7_margins')
