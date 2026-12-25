"""Price and load of the final design on the classical path, derived from measured proving times:
python3 reproduce/final_design_load.py
C3-private commits every cell with a reading, so each of them needs an average proof. Times are medians in seconds.
"whole" gives every proof the whole server in turn, "packed" one proof to each of the 56 cores.
"even" spreads the hourly alert proofs over six windows, "closing" puts all of them in the window that closes the hour."""
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with open(ROOT / path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


COST = {(r['region'], r['component'], r['item']): float(r['central']) for r in rows('results/proving/classical_cost_parts.csv')}
W = {(r['region'], r['item']): float(r['value']) for r in rows('comparison/avecq_vs_veriair.csv') if r['scope'] == 'workload'}
med = {}
for r in rows('results/proving/final_design_measured.csv'):
    med.setdefault((r['part'], r['name']), []).append(float(r['core_s_per_proof'] or r['wall_s']))
med = {k: statistics.median(v) for k, v in med.items()}
C2_NEW, C3_M2 = med['A', 'c2mm'], med['A', 'c3_private_m2']      # packed core-seconds of the final design, one session
C2_16, C2_32, C2_MM = 1.3711, 2.4182, 1.010      # earlier session: C2 at B = 16 and 32, and the ratio of C2-mm to C2
OLD = {'de-filderstadt': 0.0312, 'nl-hilversum-j-gerardtsweg': 0.0248}               # mean rule, published cells, USD
SUPPORT = {'de-filderstadt': 20436 + 247540, 'nl-hilversum-j-gerardtsweg': 18275 + 192226}     # decisions with support
HOURS = (90 + 92 + 92 + 61) * 24                 # hours of the four seasonal blocks
C2_P, C2_W = 0.1375, 0.27                        # Groth16 C2 at B = 16 on the whole server: proving, witness
C3_P, C3_W = 0.298112, 0.572                     # Groth16 C3-rule: the same
M2_P = 0.32814 * 1.2525                          # C3-private times the ratio measured on all cores in an earlier session
M2_W = C3_W * 123145 / 52536                     # witness of C3-private-m2 scaled by constraints, not measured

for reg, old in OLD.items():
    b32 = 0.052 if reg.startswith('nl') else 0.0
    pub, allc = W[reg, 'cells_pub_mean'], W[reg, 'cells_all_mean']
    n2 = COST[reg, 'proving', 'c2_core_s'] / ((1 - b32) * 7.700 + b32 * 9.985)
    n3 = COST[reg, 'proving', 'c3_core_s'] / 16.694
    usd = COST[reg, 'proving', 'c2_usd'] / COST[reg, 'proving', 'c2_core_s']
    c2_old = n2 * ((1 - b32) * C2_16 + b32 * C2_32)
    more = allc / pub
    c2 = n2 * more * C2_NEW * ((1 - b32 / more) + b32 / more * C2_32 / C2_16)
    c3 = n3 * max(1.0, SUPPORT[reg] / HOURS / pub) * C3_M2
    node = (COST[reg, 'settlement', 'usd'] + COST[reg, 'storage', 'usd']) * (more - 1)
    price = old - (c2_old + n3 * 5.3933) * usd + (c2 + c3) * usd + node
    alerts = max(1.0, SUPPORT[reg] / HOURS / pub) * pub / 6                          # alert proofs per window
    mean = (allc * C2_NEW * ((1 - b32 / more) + b32 / more * C2_32 / C2_16) + alerts * C3_M2) / 56
    print(f'  mean window, one proof per core: {mean:.1f} s')
    p, a = W[reg, 'cells_pub_max'], W[reg, 'cells_all_max']
    same = old + (n2 * ((1 - b32) + b32 * C2_32 / C2_16) * med['A', 'c2'] - c2_old + n3 * (med['A', 'c3_rule'] - 5.3933)) * usd
    print(f'{reg}: {price:.4f} USD per sensor-month, {price / same:.2f} times the mean rule on published cells at the times of '
          'the same session')
    for name, share in (('even', 1 / 6), ('closing', 1.0)):
        witness = p * (C2_P + C2_W) + p * share * (C3_P + C3_W)
        whole = a * (C2_P * C2_MM + C2_W) + p * share * (M2_P + M2_W)
        packed = (a * C2_NEW + p * share * C3_M2) / 56
        print(f'  busiest window, alerts {name}: published cells with witness {witness / 6:.1f} %, final design {whole / 6:.1f} % whole, '
              f'{packed / 6:.1f} % packed')
for (part, name), t in med.items():
    if part == 'B':
        print(f'  measured batch {name}: {t:.2f} s, {t / 6:.1f} % of a window')
