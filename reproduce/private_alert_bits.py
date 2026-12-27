"""Differentially private alert bits against the exact decision of C3-private (Table S25) and the delay of the station values,
from results/private_alert_bits/runs.csv and results/late_reference/station_delay.csv, compared with numbers.csv."""
import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V = {r['key']: r['value'] for r in csv.DictReader(open(ROOT / 'numbers.csv', encoding='utf-8', newline=''))}
T = {'de-filderstadt': 'de', 'nl-hilversum-j-gerardtsweg': 'nl'}
M = {'sample': 'samp', 'svt': 'svt', 'uniform': 'uni'}
d = pd.read_csv(ROOT / 'results/private_alert_bits/runs.csv')
d = d[d.eps < 10]
d['miss'] = 100 * (1 - d.kept / d.exact_alerts)
d['false'] = 100 * d['false'] / (d.kept + d['false'])
bad, n = [], 0


def same(key, got, spec):
    global n
    if key not in V:            # not printed in the article or the supplement
        return
    n += 1
    if format(got, spec) != V[key]:
        bad.append((key, got, V[key]))


for (p, r, m, e), g in d.groupby(['period', 'region', 'mechanism', 'eps']):
    if p != 'study year' and m != 'sample':
        continue
    k = f"v78.{'' if p == 'study year' else 'l.'}{M[m]}.{int(e)}.{T[r]}"
    same(k + '.miss', g.miss.mean(), '.0f')
    same(k + '.false', g['false'].mean(), '.0f')
    same(k + '.tog', 100 * (1 - g.kept_toggled.sum() / g.kept.sum()), '.1f')
s = pd.read_csv(ROOT / 'results/late_reference/station_delay.csv')
same('v79.n', len(s), 'd')
same('v79.pts', s.point.nunique(), 'd')
assert s.delay_h.max() <= float(V['v79.max']) and n == 42
print(f'Table S25 and station delay: {n} values compared, {len(bad)} differ')
assert not bad, bad
