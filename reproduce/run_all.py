"""One command for the main margin results: python3 reproduce/run_all.py
Recomputes the values from the records in results/, writes reproduce/out/table3.csv, figure 7 and figure 8, and runs the
tests of the printed formulas."""
import csv
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
with open(HERE.parent / 'numbers.csv', encoding='utf-8', newline='') as f:
    V = {r['key']: r['value'] for r in csv.DictReader(f)}

GOT = runpy.run_path(str(HERE / 'from_records.py'), run_name='__main__')['GOT']
runpy.run_path(str(HERE / 'sensors_and_level.py'), run_name='__main__')
runpy.run_path(str(HERE / 'private_alert_bits.py'), run_name='__main__')

DESIGNS = [('ref', 'VeriAir-Twin checks, reference band'), ('anc', 'VeriAir-Twin checks, anchored band'),
           ('qcref', 'with FILTER QC, reference band'), ('qcnone', 'with FILTER QC, no band'),
           ('avecq', 'AVeCQ checks, no band'), ('avecqref', 'AVeCQ checks, reference band')]
ROWS = [('Runs with a margin violation', 'snd', 'vruns'), ('Margin violations', 'snd', 'viol'),
        ('Decisions changed by attacks', 'snd', 'flips'), ('Alerts that withstand one compromised sensor', 'dec', 'r1'),
        ('Clear decisions that withstand one compromised sensor', 'dec', 'clr'), ('Alert recall', 'dec', 'rec'),
        ('Alert precision', 'dec', 'prec'), ('Recall of EEA exceedances', 'dec', 'eea')]
with open(OUT / 'table3.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Quantity (Filderstadt / Hilversum)'] + [d for _, d in DESIGNS])
    for name, a, b in ROWS:
        spec = ',.0f' if a == 'snd' else '.3f'
        w.writerow([name] + [' / '.join(format(GOT[f'v34.{a}.{k}.{r}.{b}'], spec) for r in ('de', 'nl')) for k, _ in DESIGNS])
print('table3.csv')
for s in ('figure7_margins.py', 'figure8_violations.py'):
    runpy.run_path(str(HERE / s), run_name='__main__')
    print(s)
runpy.run_path(str(HERE.parent / 'checks/formulas/test_margin.py'), run_name='__main__')
