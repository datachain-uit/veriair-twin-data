"""Shared style of the figures.

One sans-serif font, sizes at print scale (>= 7 pt), Okabe-Ito colours fixed per
proof system, and marker shapes so every series also reads in greyscale.
"""
import os
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)

MM = 1 / 25.4
W2 = 174.4 * MM   # two-column width: CAS text width 494.5 pt
W1 = 84.9 * MM    # one-column width: CAS column 240.9 pt

FONT = 'Liberation Sans'   # Arial/Helvetica metrics; embedded as TrueType (Type 42)
for f in font_manager.findSystemFonts():
    if 'LiberationSans' in f:
        font_manager.fontManager.addfont(f)

INK = '#1a1a1a'
INK2 = '#4d4d4d'     # secondary text, axes
GRID = '#e3e3e3'
MUTED = '#9a9a9a'

# Fixed colour and marker per proof system (Okabe-Ito); variants: hollow + broken line
SYS = {
    'Groth16':   dict(color='#0072B2', marker='o'),
    'UltraHonk': dict(color='#D55E00', marker='s'),
    'Plonky3':   dict(color='#009E73', marker='^'),
    'ProveKit':  dict(color='#E69F00', marker='D'),
    'RISC Zero': dict(color='#CC79A7', marker='v'),
}
BACKEND = {  # backend id in the result files -> (system, variant label or None, linestyle)
    'groth16-rapidsnark':        ('Groth16', None, '-'),
    'ultrahonk-bb-evm':          ('UltraHonk', None, '-'),
    'plonky3-zk':                ('Plonky3', None, '-'),
    'plonky3-nozk-ref':          ('Plonky3', 'no ZK (reference)', (0, (4, 1.6))),
    'plonky3-zk-p100':           ('Plonky3', 'proven 100-bit', (0, (1, 1.4))),
    'provekit-v1.0.3-poseidon':  ('ProveKit', None, '-'),
    'provekit-v1.0.3-poseidon2': ('ProveKit', 'Poseidon2', (0, (4, 1.6))),
    'risc0-3.1.0-cpu':           ('RISC Zero', None, '-'),
}
VARIANT_MARKER = {'proven 100-bit': 'p'}

REGION = {'de-filderstadt': 'DE', 'nl-hilversum-j-gerardtsweg': 'NL'}
REGION_LONG = {'DE': 'Filderstadt (DE)', 'NL': 'Hilversum (NL)'}
REGION_COL = {'DE': '#3C5488', 'NL': '#8DB3D9'}   # dark / light: separable in greyscale

DEADLINE_S = 600.0
DEADLINE_COL = '#B2182B'


def setup():
    mpl.rcParams.update({
        'font.family': 'sans-serif', 'font.sans-serif': [FONT, 'Arial', 'Helvetica', 'DejaVu Sans'],
        'font.size': 7, 'axes.titlesize': 7.5, 'axes.labelsize': 7.5,
        'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 7,
        'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': INK2,
        'xtick.color': INK2, 'ytick.color': INK2, 'xtick.labelcolor': INK, 'ytick.labelcolor': INK,
        'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
        'xtick.minor.width': 0.4, 'ytick.minor.width': 0.4,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'xtick.minor.size': 1.5, 'ytick.minor.size': 1.5,
        'xtick.major.pad': 2, 'ytick.major.pad': 2,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.grid': False, 'grid.color': GRID, 'grid.linewidth': 0.5,
        'lines.linewidth': 1.1, 'lines.markersize': 4.2,
        'legend.frameon': False, 'legend.handlelength': 2.2, 'legend.borderaxespad': 0.2,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
        'savefig.dpi': 600, 'axes.unicode_minus': True,
        'mathtext.default': 'regular',
    })


def panel_label(ax, s, x=-0.02, y=1.02, **kw):
    """Bold (a) label at the top-left of an axes, outside the plot area."""
    ax.text(x, y, s, transform=ax.transAxes, fontsize=8, fontweight='bold', va='bottom', ha='right', **kw)


def title(ax, s, x=0.0, y=1.02, **kw):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=7.5, va='bottom', ha='left', color=INK, **kw)


def fmt_s(v):
    """Seconds with 2-3 significant figures, thousands separator."""
    if v >= 10: return f'{v:,.0f}'
    if v >= 1: return f'{v:.1f}'
    if v >= 0.1: return f'{v:.2f}'
    return f'{v:.2g}'


def log_fmt(v, _=None):
    if v >= 1e6: return f'{v/1e6:g}M'
    if v >= 1e4: return f'{v/1e3:g}k'
    if v >= 1: return f'{v:,.0f}'
    return f'{v:g}'


def check_layout(fig, name):
    """Report text that leaves the canvas or overlaps other text (print-size check)."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    # tick labels outside the view interval exist as Text objects but are never drawn: skip them
    hidden = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            drawn = set()
            for tk in axis._update_ticks():
                drawn.update((id(tk.label1), id(tk.label2)))
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                for lab in (tk.label1, tk.label2):
                    if id(lab) not in drawn:
                        hidden.add(id(lab))
    txt = []
    for t in fig.findobj(mpl.text.Text):
        if not t.get_visible() or not t.get_text().strip() or id(t) in hidden:
            continue
        bb = t.get_window_extent(r)
        if bb.width <= 0:
            continue
        txt.append((t.get_text().replace('\n', ' | ')[:40], bb))
    issues = []
    for s, bb in txt:
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > W + 0.5 or bb.y1 > H + 0.5:
            issues.append(f'OUTSIDE {s!r} {bb.x0:.0f},{bb.y0:.0f},{bb.x1:.0f},{bb.y1:.0f} of {W:.0f}x{H:.0f}')
    for i in range(len(txt)):
        for j in range(i + 1, len(txt)):
            a, b = txt[i][1], txt[j][1]
            ox = min(a.x1, b.x1) - max(a.x0, b.x0); oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 0.5 and oy > 0.5:
                issues.append(f'OVERLAP {txt[i][0]!r} x {txt[j][0]!r} ({ox:.1f}x{oy:.1f} px)')
    return issues


def save(fig, name):
    check_layout(fig, name)
    OUT.mkdir(parents=True, exist_ok=True)
    pdf = OUT / f'{name}.pdf'
    fig.savefig(pdf, metadata={'Creator': 'matplotlib', 'Title': name, 'CreationDate': None})
    fig.savefig(OUT / f'{name}.png', dpi=300)
    plt.close(fig)
    return pdf
