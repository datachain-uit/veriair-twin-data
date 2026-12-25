"""What sets the margin of a C3-private alert (Table S14), the expected shares of the days after the study year and the rows
of Table 2 that need no attack run: python3 reproduce/sensors_and_level.py"""
import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
with open(ROOT / 'numbers.csv', encoding='utf-8', newline='') as f:
    V = {r['key']: r['value'] for r in csv.DictReader(f)}
TOWNS = {'de': 'de-filderstadt', 'nl': 'nl-hilversum-j-gerardtsweg'}
BINS, LEVELS = {'3': (3, 3), '46': (4, 6), '79': (7, 9), '10': (10, 999)}, {'a': (-1, 20), 'b': (20, 30), 'c': (30, 1e9)}
n, bad = 0, []


def same(key, got):
    global n
    v = V[key].replace(',', '')
    n += 1
    if abs(got - float(v)) > 0.5 * 10 ** -(len(v.split('.')[1]) if '.' in v else 0) + 1e-9:
        bad.append(f'{key}: records {got:.5f}, numbers.csv {v}')


def groups(d):
    return [pd.cut(d.n_sensors, [2, 3, 4, 6, 9, 999]).astype(str), pd.cut(d.ref24, [-1, 15, 20, 25, 30, 40, 1000]).astype(str)]


for r, town in TOWNS.items():
    year = pd.read_parquet(ROOT / f'results/decisions/{town}_c3private_delay1h.parquet')
    late = pd.read_parquet(ROOT / f'results/later_months/{town}_c3private.parquet')
    A = {}
    for name, d in (('', year), ('n', late)):
        has, alert, ref = d['has'].astype(bool), d.alert.astype(bool), d.ref24 >= 15
        A[name] = d[alert & d.ref24.notna()].assign(robust=lambda x: x.m_alert >= 2)
        for t, col in (('st', 'eea24'), ('cl', 'clean24')):
            ok = has & d[col].notna()
            ev = ok & (d[col] >= 15)
            ours = {('', 'st'): ('v71.rec.st', 'v71.prec.st'), ('', 'cl'): ('v71.rec.cl', 'v71.prec.cl'),
                    ('n', 'st'): ('v59.eea', 'v71.prec.stn'), ('n', 'cl'): ('v59.rec', 'v59.prec')}[name, t]
            alone = ('v57.reg.rec', 'v57.reg.prec') if (name, t) == ('', 'st') else (f'v71.sr.{t}{name}', f'v71.sp.{t}{name}')
            for keys, x in ((ours, alert), (alone, ref)):
                same(f'{keys[0]}.{r}.t', (x & ev).sum() / ev.sum())
                same(f'{keys[1]}.{r}.t', (x & ev).sum() / (x & ok).sum())
    a = A['']
    for k, (lo, hi) in BINS.items():
        for b, (p, q) in LEVELS.items():
            x = a[a.n_sensors.between(lo, hi) & (a.ref24 >= p) & (a.ref24 < q)]
            for s, got in (('p', 100 * x.robust.mean()), ('c', x.cell_id.nunique()), ('n', len(x))):
                same(f'v71.t.{r}.{k}.{b}.{s}', got)
    rate = a.groupby(groups(a)).robust.mean()
    same(f'v71.exp.{r}', 100 * pd.MultiIndex.from_arrays(groups(A['n'])).map(rate).to_numpy(float).mean())
    need = (a.clean24 + 5 - (a.ref24 / 3 - 5).clip(lower=0)) / (a.clean24 - 15).where(a.clean24 > 15)
    met = (a.n_sensors >= need) & (a.n_sensors > 3)                          # density rule with m = M + 5
    same(f'v73.below.{r}', 100 * a.robust[~met].mean())
    same(f'v73.above.{r}', 100 * a.robust[met].mean())
    same(f'v73.cover.{r}', 100 * met[a.robust].mean())
    if r == 'de':
        same('v71.hi.new.de', 100 * (A['n'].ref24 >= 30).mean())
        same('v71.hi.djf.de', 100 * (a[a.block == 'djf'].ref24 >= 30).mean())
print(f'Table 2 and Table S14: {n} values compared, {len(bad)} differ')
if bad:
    raise SystemExit('\n'.join(bad))
