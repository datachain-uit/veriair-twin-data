"""Recomputes the margin results of the article from the records in results/ and compares every value with numbers.csv:
Tables 2 and 3, Figure 7 without its intervals, Figure 8, the rules and blocks of the supplement, the margins under a late reference,
the toggle attack, the public bits, the attack runs of the final design with the alerts that they raise and remove, the
targeted attack and the months after the study year. A block that compares
fewer values than it should stops the script. Needs numpy, pandas and pyarrow. Run: python3 reproduce/from_records.py"""
import csv
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / 'results'
TOWN = {'de': 'de-filderstadt', 'nl': 'nl-hilversum-j-gerardtsweg'}
THETA = 15.0
with open(ROOT / 'numbers.csv', encoding='utf-8', newline='') as f:
    V = {r['key']: r['value'].replace(',', '') for r in csv.DictReader(f)}
bad, n, last = [], 0, 0
GOT = {}      # every recomputed value by key


def same(key, got):
    """Equal to the printed value at the printed number of decimals. Keys that the article does not print are skipped."""
    global n
    if key not in V:
        return
    n += 1
    GOT[key] = got
    dec = len(V[key].split('.')[1]) if '.' in V[key] else 0
    if not abs(got - float(V[key].replace(',', ''))) <= 0.5 * 10 ** -dec + 1e-9:
        bad.append(f'{key}: records {got:.5f}, numbers.csv {V[key]}')


def block(name, least):
    """Every block states how many values it must compare, so that a filter that matches nothing cannot pass unseen."""
    global last
    print(f'  {name}: {n - last} values')
    if n - last < least:
        sys.exit(f'{name}: {n - last} values compared, at least {least} expected')
    last = n


def interval(num, den, key, seed):
    """95 % percentile interval of a ratio of sums over 2,000 multinomial resamples of whole cells."""
    w = np.random.default_rng([seed, zlib.crc32(key.encode())]).multinomial(len(num), np.full(len(num), 1 / len(num)), size=2000)
    a, b = w @ num, w @ den
    return np.percentile(a[b > 0] / b[b > 0], [2.5, 97.5])


def load(r, design):
    return pd.read_parquet(REC / 'decisions' / f'{TOWN[r]}_{design}.parquet')


def metrics(d):
    al, cl = d.alert, d.has & ~d.alert
    out = {'r1': (al & (d.m_alert >= 2)).sum() / al.sum(), 'clr': (cl & (d.m_clear >= 2)).sum() / cl.sum()}
    for name, col in (('', 'clean24'), ('eea', 'eea24')):
        ok = d.has & d[col].notna()
        ev = ok & (d[col] >= THETA)
        out[name or 'rec'] = (al & ev).sum() / ev.sum()
        if not name:
            out['prec'] = (al & ev).sum() / (al & ok).sum()
    return out


# Table 3, decision rows, and Figure 7(c)
T2 = {'ref': 'reference_band', 'anc': 'anchored_band', 'qcref': 'filter_qc_reference_band', 'qcnone': 'filter_qc_no_band',
      'avecq': 'avecq_no_band', 'avecqref': 'avecq_reference_band'}
F7C = {'agg.{r}.mean': 'reference_band', 'agg.{r}.median': 'reference_band_median', 'agg.{r}.trim': 'reference_band_trimmed',
       'band.{r}.k2d2': 'band_half_to_double', 'band.{r}.k1d5': 'band_plus_minus_5'}
for r in TOWN:
    for k, design in T2.items():
        for q, x in metrics(load(r, design)).items():
            same(f'v34.dec.{k}.{r}.{q}', x)
    for k, design in F7C.items():
        for q, x in metrics(load(r, design)).items():
            same('v33.' + k.format(r=r) + '.' + q, x)
    # Figure 7(a): alerts by number of sensors in the cell
    d = load(r, 'reference_band')
    for b, lo, hi in (('34', 3, 4), ('56', 5, 6), ('79', 7, 9), ('10', 10, 999)):
        x = d[d.n_sensors.between(lo, hi) & d.alert]
        same(f'v33.bin.{r}.{b}.alerts', len(x))
        same(f'v33.bin.{r}.{b}.r1', (x.m_alert >= 2).mean())
        same(f'v33.bin.{r}.{b}.cells', x.cell_id.nunique())

block('Table 3 and Figure 7, decisions', 114)

# The other rules of Table S16, interim target 4 and the seasonal blocks with the default test period
MORE = {'agg.{r}.wins': 'reference_band_winsorised', 'band.{r}.k3d2': 'band_third_to_triple_2', 'band.{r}.k2d5': 'band_half_to_double_5',
        'band.{r}.k1d2': 'band_plus_minus_2'}
for r in TOWN:
    for k, design in MORE.items():
        for q, x in metrics(load(r, design)).items():
            same('v33.' + k.format(r=r) + '.' + q, x)
    for k in (4, 5):
        d = load(r, f'reference_band_kmin{k}')
        x = metrics(d)
        same(f'v33.kmin.{r}.{k}.r1', x['r1'])
        same(f'v33.kmin.{r}.{k}.events', (d.has & (d.clean24 >= THETA)).sum())
        same(f'v57.k{k}.prec.{r}', x['prec'])
        same(f'v57.k{k}.rec.{r}', x['rec'])
    d = load(r, 'reference_band_theta25')
    same(f'v57.t25.n.{r}', d.alert.sum())
    same(f'v57.t25.{r}', 100 * (d.alert & (d.m_alert >= 2)).sum() / d.alert.sum())
    d = pd.concat([load(r, 'reference_band').astype({'block': str}), load(r, 'reference_band_test_period').astype({'block': str})])
    for b_ in ('test', 'djf', 'mam', 'jja', 'son'):
        x = d[d.alert & (d.block == b_)]
        same(f'v33.n.{r}.{b_}', len(x))
        same(f'v33.blk.{r}.{b_}', (x.m_alert >= 2).mean())
        same(f'v33.blk2.{r}.{b_}', (x.m_alert >= 3).mean())
block('Rules, thresholds and blocks of the supplement', 70)

# Table 3, attack rows
m = pd.read_csv(REC / 'attack_runs' / 'modules.csv.gz')
b = pd.read_csv(REC / 'attack_runs' / 'bands.csv.gz')
value = b[(b.attack != 'A7_silence') & (b.seed == 0)]
for r, reg in TOWN.items():
    for k, design in T2.items():
        x = (value if k in ('ref', 'anc') else m)
        x = x[(x.region == reg) & (x.design == design)]
        same(f'v34.snd.{k}.{r}.vruns', (x.violations > 0).sum())
        same(f'v34.snd.{k}.{r}.viol', x.violations.sum())
        same(f'v34.snd.{k}.{r}.flips', x.flips.sum())
    # Figure 8
    for a, k in (('A3_bias', 'a3bias'), ('A3_spike', 'a3spike'), ('A3_const', 'a3const'), ('A4_drift', 'a4drift'),
                 ('A2_k5', 'a2k5'), ('A6_band', 'a6band'), ('A6_low', 'a6low'), ('A7_silence', 'a7silence')):
        x = b[(b.region == reg) & (b.design == 'anchored_band') & (b.attack == a)]
        same(f'v33.att.{r}.{k}.anc.flips', x.flips.sum())
        same(f'v33.att.{r}.{k}.anc.viol', x.violations.sum())
same('v33.sound.flips.ref', b[b.design == 'reference_band'].flips.sum())
same('v33.sound.viol.anchor', b[b.design == 'anchored_band'].violations.sum())

block('Table 3 and Figure 8, attack runs', 70)

# Figure 7(b): dense cells thinned to k sensors, four seasonal blocks and the default test period, 20 draws pooled
t = pd.read_csv(REC / 'thinning' / 'thinned_cells.csv', dtype={'k': str})
for r, reg in TOWN.items():
    for k in ('3', '4', '5', '6', '7', '9', 'all'):
        y = t[(t.region == reg) & (t.k == k)]
        same(f'v33.thin.{r}.k{k}', y.robust_alerts.sum() / y.alerts.sum())
block('Figure 7(b), thinning', 14)

# Margins of C3-private with a reference one to five hours late
for r in TOWN:
    for h in (1, 2, 3, 5):
        d = load(r, f'c3private_delay{h}h')
        x = metrics(d)
        same(f'v55.p.{r}.d{h}.alerts', int(d.alert.sum()))
        same(f'v55.p.{r}.d{h}.m2', 100 * x['r1'])
        for k in ('rec', 'prec', 'eea'):
            same(f'v55.p.{r}.d{h}.{k}', x[k])

block('Late reference', 40)

# The final design: attack runs, station scoring, three-sensor cells and the share of alerts that are local
c = pd.read_csv(REC / 'attack_runs' / 'c3private.csv.gz')
p = c[c.rule == 'C3-private']
for r, reg in TOWN.items():
    same(f'v39.priv.flips.{r}', p[(p.region == reg) & (p.delay_h == 1)].flips.sum())
same('v39.priv.runs', (p.delay_h == 1).sum())
same('v55.runs', (p.delay_h > 1).sum())
same('v55.flips', p[p.delay_h > 1].flips.sum())
if c.violations_all.sum():
    bad.append('c3private.csv.gz holds a margin violation')
for r in TOWN:
    d, m = load(r, 'c3private_delay1h'), load(r, 'reference_band')
    al, m2, three = d.alert, d.alert & (d.m_alert >= 2), d.alert & (d.n_sensors == 3)
    same(f'v39.priv.rob1.{r}', m2.sum())
    same(f'v57.three.{r}', 100 * three.sum() / al.sum())
    same(f'v57.else.{r}', 100 * (m2 & ~three).sum() / (al & ~three).sum())
    same(f'v57.recall.all.{r}', 100 * (al & (d.clean24 >= THETA)).sum() / (d.clean24 >= THETA).sum())
    same(f'v57.local.{r}', (m.alert & (m.ref24 < THETA)).sum())
    same(f'v57.noref.{r}', (m.alert & m.ref24.isna()).sum())
    ok = m.has & m.eea24.notna()
    ev, reg_alert = ok & (m.eea24 >= THETA), m.ref24 >= THETA
    same(f'v57.reg.rec.{r}', (reg_alert & ev).sum() / ev.sum())
    same(f'v57.reg.prec.{r}', (reg_alert & ev).sum() / (reg_alert & ok).sum())
    for k, design in (('k1', 'band_plus_minus_5'), ('k2', 'band_half_to_double')):
        b_ = load(r, design)
        ok = b_.has & b_.eea24.notna()
        ev = ok & (b_.eea24 >= THETA)
        same(f'v57.{k}.eea.{r}', (b_.alert & ev).sum() / ev.sum())
        same(f'v57.{k}.eprec.{r}', (b_.alert & ev).sum() / (b_.alert & ok).sum())
        same(f'v57.{k}.local.{r}', 100 * (b_.alert & (b_.ref24 < THETA)).sum() / b_.alert.sum())
    # interval over cells and seven-day blocks
    x = d[al]
    cu, ci = np.unique(x.cell_id.astype(str), return_inverse=True)
    day = x.hour.to_numpy() // 24
    wu, wi = np.unique((day - day.min()) // 7, return_inverse=True)
    W = [np.random.default_rng([20261220, zlib.crc32(f'{TOWN[r]}|year|{u}'.encode())]).multinomial(q, np.full(q, 1 / q), size=2000)
         for u, q in (('cell', len(cu)), ('week7', len(wu)))]
    N, D = np.zeros((len(cu), len(wu))), np.zeros((len(cu), len(wu)))
    np.add.at(N, (ci, wi), x.m_alert.to_numpy() >= 2)
    np.add.at(D, (ci, wi), 1)
    a_, b_ = (np.einsum('bc,cu,bu->b', W[0], M, W[1]) for M in (N, D))
    lo, hi = np.percentile(100 * a_[b_ > 0] / b_[b_ > 0], [2.5, 97.5])
    same(f'v57.wk.lo.{r}', lo)
    same(f'v57.wk.hi.{r}', hi)
x = b[b.design == 'reference_band']
same('v57.flips.blocks', x[x.block != 'test'].flips.sum())
block('Final design', 33)

# The toggle attack over every cell with at least three sensors, and the public bits
g = pd.read_csv(REC / 'toggle' / 'r35_all_cells.csv')
for r, reg in TOWN.items():
    q = g[(g.region == reg) & (g.release_rule == 'history')].set_index(['knowledge', 'policy'])
    h = g[(g.region == reg) & (g.release_rule == 'parity') & (g.knowledge == 'oracle') & (g.policy == 'history')].iloc[0]
    o, z, kan = q.loc[('oracle', 'history')], q.loc[('oracle', 'private_eqm')], q.loc[('oracle', 'kanon')]
    for key, got in (('cells', o.cells), ('tog', o.honest_alert_hours_lost), ('base', o.honest_alert_hours),
                     ('st', q.loc[('stale', 'history')].honest_alert_hours_lost), ('togp', h.honest_alert_hours_lost),
                     ('basep', h.honest_alert_hours), ('kan', kan.honest_alert_hours_lost), ('kanb', kan.honest_alert_hours),
                     ('pl', z.honest_alert_hours_lost), ('pb', z.honest_alert_hours), ('pa', z.alert_hours_lost),
                     ('pab', z.base_alert_hours)):
        same(f'v58.{key}.{r}', got)
z = pd.read_csv(REC / 'toggle' / 'r37_presence_only.csv').set_index('region')
for r, reg in TOWN.items():
    same(f'v61.n.{r}', z.loc[reg, 'lost_to_presence'])
    same(f'v58.pb.{r}', z.loc[reg, 'honest_alert_hours'])
    same(f'v61.up.{r}', z.loc[reg, 'raised_by_presence'])
    q = g[(g.region == reg) & (g.release_rule == 'history') & (g.knowledge == 'oracle') & (g.policy == 'private_eqm')].iloc[0]
    same(f'v61.uns.{r}', q.base_alert_hours - q.honest_alert_hours)
block('Toggle attack', 32)
l = pd.read_csv(REC / 'public_bits' / 'removed_device.csv').groupby('region').sum(numeric_only=True)
for r, reg in TOWN.items():
    for key, col in (('def', 'support_lost'), ('alert', 'alert_flips'), ('robust', 'margin_bit_flips')):
        same(f'v56.{key}.{r}', 100 * l.loc[reg, col] / l.loc[reg, 'device_hours'])
block('Public bits', 6)

w = pd.read_csv(REC / 'attack_runs' / 'c3private_withdrawal.csv')
same('v62.runs', len(w))
same('v62.flips', w.flips.sum())
if w.violations_all.sum():
    bad.append('c3private_withdrawal.csv holds a margin violation')
for r in TOWN:
    d = load(r, 'c3private_delay1h')
    same(f'v61.two.{r}', 100 * (d.alert & (d.m_alert == 2)).sum() / (d.alert & (d.m_alert >= 2)).sum())
block('Selective withdrawal and bit', 2)

# Where the recall is lost, what the robust alerts cover, and the alerts of the final design under attack
for r, reg in TOWN.items():
    d, ref, nob = load(r, 'c3private_delay1h'), load(r, 'reference_band'), load(r, 'avecq_no_band')
    low, rob, hon = d.ref24 < THETA, d.alert & (d.m_alert >= 2), d.clean24 >= THETA
    st = ref.has & (ref.eea24 >= THETA)
    for key, got in (('nob', st & nob.alert), ('ref', st & ref.alert), ('rem', st & nob.alert & ~ref.alert), ('add', st & ~nob.alert & ref.alert)):
        same(f'v64.cap.{key}.{r}', got.sum())
    ok = d.has & d.eea24.notna() & d.ref24.notna()
    see = d.eea24 >= THETA
    same(f'v64.loc.n.{r}', (d.alert & ok & low).sum())
    same(f'v64.loc.y.{r}', (d.alert & ok & low & see).sum())
    same(f'v64.reg.prec.{r}', 100 * (d.alert & ok & ~low & see).sum() / (d.alert & ok & ~low).sum())
    same(f'v64.conf.n.{r}', (ok & low & hon).sum())
    same(f'v64.conf.y.{r}', (ok & low & hon & see).sum())
    ev = hon & d.ref24.notna()
    same(f'v64.ev.loc.{r}', 100 * (ev & low).sum() / ev.sum())
    same(f'v64.rec.loc.{r}', 100 * (ev & low & d.alert).sum() / (ev & low).sum())
    same(f'v64.rec.reg.{r}', 100 * (ev & ~low & d.alert).sum() / (ev & ~low).sum())
    same(f'v64.cov.{r}', 100 * (rob & hon).sum() / hon.sum())
    same(f'v64.cov.st.{r}', 100 * (rob & see & d.has).sum() / (d.has & see).sum())
    if r == 'de':
        same('v64.floor.n', (rob & (d.clean24 < THETA)).sum())
        same('v64.wint.pct', 100 * (rob & (d.block == 'djf')).sum() / rob.sum())
    for a, k in (('A3_bias', 'bias'), ('A3_spike', 'spike'), ('A3_const', 'const'), ('A4_drift', 'drift'), ('A2_k5', 'sybil'), ('A6_band', 'top'), ('A6_low', 'low')):
        for q in (0.1, 0.2, 0.4):
            x = p[(p.region == reg) & (p.delay_h == 1) & (p.attack == a) & (p.frac == q)][['flips', 'alerts', 'honest_alerts']].sum()
            lost = (x.flips - x.alerts + x.honest_alerts) / 2
            same(f'v64.at.{k}.{q * 100:.0f}.{r}', 100 * (lost / x.honest_alerts if k == 'low' else (x.flips - lost) / x.alerts))
    for a, k in (('like_a7', 'wa'), ('tuned', 'wt')):
        for q in (0.1, 0.2, 0.4):
            x = w[(w.region == reg) & (w.withdrawal == a) & (w.frac == q)][['flips', 'alerts', 'honest_alerts', 'flips_of_alerts']].sum()
            same(f'v64.at.{k}.lost.{q * 100:.0f}.{r}', 100 * x.flips_of_alerts / x.honest_alerts)
            same(f'v64.at.{k}.false.{q * 100:.0f}.{r}', 100 * (x.flips - x.flips_of_alerts) / x.alerts)
block('Lost recall and alerts under attack', 78)

# The adaptive attacker that also posts the edges of an open band, higher thresholds and natural faults
o = pd.read_csv(REC / 'attack_runs' / 'open_band.csv')
p = o[o.rule == 'C3-private']
same('v66.open.runs', len(p))
same('v66.open.flips', p.flips.sum())
if o.violations_all.sum():
    bad.append('open_band.csv holds a margin violation')
u = pd.read_csv(REC / 'thresholds' / 'theta25_theta50.csv')
if u.violations_all.sum():
    bad.append('theta25_theta50.csv holds a margin violation')
u = u[(u.attack == 'none') & (u.rule == 'C3-private')]
z = pd.read_csv(REC / 'natural_faults' / 'flagged_readings_dropped.csv')
same('v66.nat.flips', z.flips.sum())
if z.violations.sum():
    bad.append('flagged_readings_dropped.csv holds a margin violation')
i = pd.read_csv(REC / 'toggle' / 'r39_interval.csv').set_index('region')
c = pd.read_csv(REC / 'toggle' / 'r39_presence_by_cell.csv')
for r, reg in TOWN.items():
    for a, k in (('adaptive_top_open_band', 'top'), ('adaptive_bottom_open_band', 'low')):
        for q in (0.1, 0.2, 0.4):
            x = p[(p.region == reg) & (p.attack == a) & (p.frac == q)][['alerts', 'honest_alerts', 'flips']].sum()
            lost = (x.flips - x.alerts + x.honest_alerts) / 2
            same(f'v66.at.{k}.{q * 100:.0f}.{r}', 100 * (lost / x.honest_alerts if k == 'low' else (x.flips - lost) / x.alerts))
    for th in (25, 50):
        x = u[(u.region == reg) & (u.theta == th)][['alerts', 'alerts_m2']].sum()
        same(f'v66.t{th}.n.{r}', x.alerts)
        same(f'v66.t{th}.{r}', 100 * x.alerts_m2 / x.alerts)
        if th == 50 and x.alerts_m2:
            bad.append('an alert at 50 withstands one compromised sensor')
    y = z[z.region == reg].sum(numeric_only=True)
    same(f'v66.nat.r.{r}', 100 * y.flagged_readings / y.readings)
    same(f'v66.nat.a.{r}', 100 * y.alerts_gone / y.alerts)
    same('v66.nat.rob', y.robust_alerts_gone)
    same(f'v66.pres.lo.{r}', i.loc[reg].lo)
    same(f'v66.pres.hi.{r}', i.loc[reg].hi)
    y = c[c.region == reg].sum(numeric_only=True)
    same(f'v61.lost.{r}', 100 * y.lost / y.honest_alert_hours)
    same(f'v61.up.{r}', y.raised)
block('Open band, thresholds, natural faults and presence', 30)

# False alerts that carry the margin bit
z = pd.read_csv(REC / 'attack_runs' / 'false_alerts_with_bit.csv', dtype={'compromised': str})
if z[z.compromised.isin(['0', '1'])].false_bit.sum():
    bad.append('a false alert carries the bit with at most one compromised sensor')
z = z[z.attack == 'adaptive_top_open_band']
for r, reg in TOWN.items():
    for q in (0.1, 0.2, 0.4):
        x = z[(z.region == reg) & (z.frac == q)].groupby('seed')[['alerts', 'false', 'bit', 'false_bit']].sum()
        same(f'v69.fb.{q * 100:.0f}.{r}', (100 * x.false_bit / x.bit).mean())
        same(f'v69.bf.{q * 100:.0f}.{r}', (100 * x.false_bit / x.false).mean())
        same(f'v72.top.{q * 100:.0f}.{r}', (100 * x.false / x.alerts).mean())
        same(f'v72.topsd.{q * 100:.0f}.{r}', (100 * x.false / x.alerts).std())
    x = z[(z.region == reg) & (z.frac == 0.1) & (z.block == 'jja')].groupby('seed')[['bit', 'false_bit']].sum()
    same(f'v70.fb.max.{r}', (100 * x.false_bit / x.bit).mean())
    for c in ('2', '3', '4+'):
        x = z[(z.region == reg) & (z.frac == 0.4) & (z.compromised == c)].groupby('seed')[['honest_clear', 'false_bit']].sum()
        same(f'v69.n{c[0]}.{r}', (100 * x.false_bit / x.honest_clear).mean())
z = pd.read_csv(REC / 'attack_runs' / 'five_seeds.csv.gz')
z = z[z.rule == 'c3private']
same('v72.runs', len(z))
same('v72.flips', z.flips.sum())
if z.violations_all.sum():
    bad.append('a run of the final design violates its margin')
for r, reg in TOWN.items():
    same('v72.runs.town', (z.region == reg).sum())
    for q in (0.1, 0.2, 0.4):
        x = z[(z.region == reg) & (z.frac == q) & (z.attack == 'A6_low')].groupby('seed')[['flips', 'honest_alerts']].sum()
        same(f'v72.low.{q * 100:.0f}.{r}', (100 * x.flips / x.honest_alerts).mean())
        same(f'v72.lowsd.{q * 100:.0f}.{r}', (100 * x.flips / x.honest_alerts).std())
block('Final design under five seeds', 40)

# Margin and accuracy, alert episodes, the switch by cell and the stations in the later months
b = pd.read_csv(REC / 'toggle' / 'r35_by_cell.csv')
for r, reg in TOWN.items():
    d = load(r, 'c3private_delay1h')
    a = d[d.alert].sort_values(['block', 'cell_id', 'hour'])
    new = (a.cell_id.astype(str) != a.cell_id.astype(str).shift()) | (a.block.astype(str) != a.block.astype(str).shift()) | (a.hour != a.hour.shift() + 1)
    e = a.groupby(new.cumsum()).m_alert.max()
    same(f'v65.ep.n.{r}', len(e))
    same(f'v65.ep.r.{r}', (e >= 2).sum())
    s = a[a.has & a.eea24.notna()]
    for k, x in (('one', s[s.m_alert < 2]), ('rob', s[s.m_alert >= 2])):
        same(f'v65.sp.{k}.{r}', 100 * (x.eea24 >= THETA).mean())
        same(f'v65.spr.{k}.{r}', 100 * (x[x.ref24 >= THETA].eea24 >= THETA).mean())
    x = b[(b.region == reg) & (b.policy == 'history') & (b.honest_alert_hours > 0)]
    same(f'v65.cell.max.{r}', 100 * x.honest_alert_hours_lost.max() / x.honest_alert_hours.sum())
    if (100 * x.honest_alert_hours_lost / x.honest_alert_hours).min() < float(V['v65.cell.min']):
        bad.append('a cell loses a smaller share of its alert hours than the article says')
    d = pd.read_parquet(REC / 'later_months' / f'{reg}_c3private.parquet')
    a = d[d.alert]
    same(f'v65.lat.l.{r}', (a.ref24 < THETA).sum())
    same(f'v65.lat.lr.{r}', ((a.ref24 < THETA) & (a.m_alert >= 2)).sum())
    same(f'v65.lat.r.{r}', (a.m_alert >= 2).sum())
    same(f'v65.lat.also.{r}', ((a.ref24 >= THETA) & (a.m_alert >= 2)).sum())
block('Accuracy, episodes and the switch by cell', 17)

# The targeted attack, and the months after the study year
t = pd.read_csv(REC / 'attack_runs' / 'targeted.csv')
t = t[t.attacker == 'strongest']
for r, reg in TOWN.items():
    for kind in ('alert', 'clear'):
        for rule, k in (('c3rule', 'rule'), ('c3private', 'priv')):
            q = t[(t.region == reg) & (t.kind == kind) & (t.rule == rule)]
            for key, z in (('ge', q[q.rel >= 0]), ('eq', q[q.rel == 0])):
                same(f'v42.t.{kind}.{r}.{key}.{k}', z.flips.sum() / z.n.sum())
            if q[q.rel < 0].flips.sum():
                bad.append('targeted.csv holds a flip below the margin')
block('Targeted attack', 16)
e = pd.read_csv(REC / 'later_months' / 'attack_runs.csv')
same('v59.runs', (e.rule == 'C3-private').sum())
if e.violations_all.sum():
    bad.append('later_months holds a margin violation')
for r, reg in TOWN.items():
    d = pd.read_parquet(REC / 'later_months' / f'{reg}_c3private.parquet')
    same(f'v59.alerts.{r}', d.alert.sum())
    same(f'v59.m2.{r}', 100 * (d.alert & (d.m_alert >= 2)).sum() / d.alert.sum())
block('Later months', 5)

print(f'{n} values compared, {len(bad)} differ')
for x in bad:
    print('  ' + x)
if bad:
    sys.exit(1)
