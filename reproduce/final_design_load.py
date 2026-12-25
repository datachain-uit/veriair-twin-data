"""Price and load of the final design on the classical path, derived from measured proving times:
python3 reproduce/final_design_load.py
C3-private commits every cell with a reading, so each of them needs an average proof. Times are medians in seconds.
"whole" gives every proof the whole server in turn, "packed" one proof to each of the 56 cores.
"even" spreads the hourly alert proofs over six windows, "closing" puts all of them in the window that closes the hour."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with open(ROOT / path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


COST = {(r['region'], r['component'], r['item']): float(r['central']) for r in rows('results/proving/classical_cost_parts.csv')}
W = {(r['region'], r['item']): float(r['value']) for r in rows('comparison/avecq_vs_veriair.csv') if r['scope'] == 'workload'}
pack = [float(r['core_s_per_proof']) for r in rows('results/proving/packed_core_seconds.csv')
        if r['circuit'] == 'C3-private' and r['workers'] == '56']
ratio = {(r['cores'], r['circuit']): r for r in rows('results/proving/c3private_m2_ratio.csv')}
C3_M2 = sum(pack) / len(pack) * float(ratio['N0C1', 'c3pm2_k144']['ratio_new_over_old'])
C2_16, C2_32, C2_MM = 1.3711, 2.4182, 1.010      # packed core-seconds of C2 at B = 16 and 32, and the ratio of C2-mm to C2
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
    c2 = (c2_old + n2 * (more - 1) * C2_16) * C2_MM
    c3 = n3 * max(1.0, SUPPORT[reg] / HOURS / pub) * C3_M2
    node = (COST[reg, 'settlement', 'usd'] + COST[reg, 'storage', 'usd']) * (more - 1)
    price = old - (c2_old + n3 * 5.3933) * usd + (c2 + c3) * usd + node
    p, a = W[reg, 'cells_pub_max'], W[reg, 'cells_all_max']
    print(f'{reg}: {price:.4f} USD per sensor-month, {price / old:.2f} times the mean rule on published cells')
    for name, share in (('even', 1 / 6), ('closing', 1.0)):
        witness = p * (C2_P + C2_W) + p * share * (C3_P + C3_W)
        whole = a * (C2_P * C2_MM + C2_W) + p * share * (M2_P + M2_W)
        packed = (a * C2_16 * C2_MM + p * share * C3_M2) / 56
        print(f'  busiest window, alerts {name}: published cells with witness {witness / 6:.1f} %, final design {whole / 6:.1f} % whole, '
              f'{packed / 6:.1f} % packed')
