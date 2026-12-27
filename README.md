# VeriAir-Twin: data and checks

VeriAir-Twin is a verification layer for participatory air-quality digital twins. Zero-knowledge proofs check every anonymous sensor reading, cell average and alert, and each alert carries a collusion margin, a lower bound on the number of compromised sensors that could change it.

This repository holds the data behind the article "VeriAir-Twin: Verifiable Digital Twins for Participatory Air-Quality Alerts with a Bound on Compromised Sensors": the measured results, the parameters and the scripts that recompute the main margin results from them.

## Where to find what the article shows

| Article | Files |
|---|---|
| Table 2, final design | `results/decisions/`, `results/later_months/`, `results/attack_runs/five_seeds.csv.gz`, `results/toggle/`, `reproduce/sensors_and_level.py` |
| Table 3, module comparison | `results/decisions/`, `results/attack_runs/modules.csv.gz`, `results/attack_runs/bands.csv.gz` |
| Figure 6, proving load | Panel (a) `figures/figS2_window_demand.json`, panels (b) and (c) `figures/fig05_server_aggregation_and_alert_proofs.json`, with the RISC Zero point of (c) under `s1.alert.rule.prove.r0` in `numbers.csv` |
| Figure 7, margins | `results/decisions/`, `results/thinning/`, `reproduce/figure7_margins.py` |
| Figure 8, violations | `results/attack_runs/bands.csv.gz`, `reproduce/figure8_violations.py` |
| Figure 9, privacy and coverage | `figures/fig04_privacy_utility.json`, `figures/fig04_release_combinations.json` |
| Price and load of the final design | `results/proving/`, `reproduce/final_design_load.py` |

Table 1 and Figures 1 to 5 hold no measured data. `coverage.csv` gives the same for every table and figure of the supplement. The numbers in the names of the JSON files are those of an earlier version of the article.

## Reproduce the main margin results

```
pip install matplotlib pandas pyarrow
python3 reproduce/run_all.py
```

The command recomputes the main margin results from the records in `results/`, one row per alert decision and one per attack run, and compares them with the values in `numbers.csv` that the article prints: the module comparison (Table 3), the margins by sensors and regional level (Table S14), the margins by density, thinning and rule (Figure 7), the violations per attack (Figure 8), the rules and blocks of the supplement, the final design with C3-private, its attack runs and the alerts that they raise and remove, the late reference, the toggle attack, the public bits, the targeted attack, the attacker that posts the edges of an open band, the thresholds of 25 and 50, the differentially private alert bits (Table S25), the readings with natural faults, the accuracy and episodes of the alerts and the months after the study year. Each block states how many values it compared and stops the script if it compared fewer than it should. Once every value agrees it writes Table 3 from the recomputed values and Figures 7 and 8 to `reproduce/out/` and runs the brute-force tests of the printed formulas. The records start from the decisions of the evaluated cells, not from the raw sensor archive. Not recomputed here: the bootstrap intervals of Figure 7(a) and of the tables of the supplement (that of the final design over cells and weeks is), exposure counts, supporter counts, proving times and costs.

## Contents

| Path | What it holds |
|---|---|
| `numbers.csv` | Every measured or computed number that the article and its supplement print from the record of the experiments, with its key, value and meaning |
| `coverage.csv` | Every figure and table of the article and its supplement by number, with the files here that hold its data |
| `article_tables/` | One CSV file per table, with the values it prints |
| `reproduce/` | The command above and its scripts |
| `checks/formulas/` | Brute-force tests of the alert decision, the collusion margin, the margin of C3-private, the release rule and Propositions 4, 5 and 6 |
| `checks/counterexample/` | The two margin circuits on three sensors that read 22 all day under an equal reference: the bit zero is accepted, the bit one rejected |
| `figures/` | The data plotted in the figures on proving load, privacy, grid, demand and gas |
| `results/decisions/` | One row per cell and hour with support or a reference mean: alert, margin (`m_alert`, `m_clear`), and the daily means of the honest sensors, the regional reference and the station of the cell, for every design of Table 3, every rule of Table S16, interim target 4, the default test period and C3-private with a reference one to five hours late |
| `results/attack_runs/` | One row per attack run with the decisions it changes and the margin violations. A run whose search limit of ten devices left changes undecided is replaced by its repeat with a limit of 24. `c3private.csv.gz` holds the runs of the final design and of the mean rule with a reference one to five hours late, `c3private_withdrawal.csv` the runs in which compromised devices stay silent, `open_band.csv` the adaptive attacker that also posts 1,000 or 0 in windows without a reference, where the adaptive runs of the other files stay honest, `five_seeds.csv.gz` holds the value attacks on the final design and the mean rule under seeds 0 to 4, `false_alerts_with_bit.csv` counts, for the same seeds, the false alerts whose margin bit is set, by the number of compromised sensors of the cell over the day, `targeted.csv` the attack on single cells by the distance `rel` between the number of compromised sensors and the margin |
| `results/thinning/` | Alerts and margins of the dense cells after thinning, per draw |
| `results/late_reference/` | Summary of the margins under a late reference with intervals. Its `local_alerts` also count hours without a reference mean, which the article leaves out. `station_delay.csv` holds the delay of every hourly station value over one day of polls every 15 minutes, with the end of the hour in UTC+01 |
| `results/toggle/` | The toggle attack on the release rule and the private alert proof. `r35_all_cells.csv` holds the runs of the article over every cell with at least three sensors, `r35_by_cell.csv` the same per cell, `r37_presence_only.csv` the strongest device that acts on C3-private by its presence alone, `later_months.csv` the same attacks on the days after the study year, `r39_presence_by_cell.csv` the same per cell and `r39_interval.csv` its intervals over cells, and `r30_reference_band.csv` the cells with a reference station, with and without the reference band. The `r11` files hold the earlier runs without the band at two thresholds |
| `results/later_months/` | Decisions and attack runs of the frozen method on 3 November to 23 December 2026, after the study year |
| `results/thresholds/` | Margins at 25 and 50 micrograms per cubic metre, honest and under one attack, per block |
| `results/natural_faults/` | Decisions that change when the readings that FILTER's checks flag as constant or outlying are dropped from the honest data |
| `results/private_alert_bits/` | Three differentially private releases of the alert bit against the exact decision of C3-private, on the cells of the toggle attack: `runs.csv` one row per seed (hours that both raise, hours that only the release raises, and the former with the toggling device), `chosen_settings.csv` their means with the regional reference alone, `all_settings.csv` the 220 settings per budget tried on the study year. Rows with `eps` 1e9 are without noise |
| `results/public_bits/` | How often the public bits of C3-private change when one device is removed, summed per town and block |
| `results/agreement/` | Agreement of the calibrated citizen sensors with the reference stations |
| `results/review_checks/` | Linkability of readings, persistence margins, held-out station, bootstrap, local calibration and tariff. `capped` counts flips whose margin and attacker count both exceed the search limit of ten. `persistence_limit24.csv` repeats the persistence runs that held such flips with a limit of 24 |
| `comparison/` | The re-runs of AVeCQ and HeRZ. Their code belongs to their authors and is not included |
| `ledger_run/` | The first two-hour replay on four ledger nodes, one row per window and alert with its timings. `second_replay/` holds the two hours with raised alerts. Both ran the anchored band and the mean-rule alert on a history that starts with the replay |
| `results/proving/` | Inputs of the price and load of the final design: the proofs of the final design measured in one session and its busiest window as one batch (`final_design_measured.csv`), earlier packed core-seconds of C3-private and C3-rule, the ratio of C3-private-m2 to C3-private in two sessions (`c3private_m2_ratio.csv`, `c3private_m2_ratio_earlier.csv`, the latter with turbo on), the packed core-seconds of the classical and the quantum-safe path (`packed_both_paths.csv`) with the prices derived from them for published cells (`price_both_paths.csv`), the parts of the classical price and the 540 real decisions run through the C3-private-m2 circuit. `python3 reproduce/final_design_load.py` derives the price and the load from them, with the constants that it states |
| `parameters/` | Region selection, calibration model and coefficients, prices and constants with their sources |
| `RESULTS.md`, `tables/`, `checks/` | The record of the earlier design and its experiments, written before the collusion margin existed: proving times, costs, nowcast accuracy under attack and robustness checks. The supplement uses parts of it |
| `MANIFEST.sha256` | Checksum of every file |

## Conventions

- `m_alert` and `m_clear` stop at the search limit, 4 in the C3-private files, 6 in the other files of `results/decisions/` and 11 in the `daily_mean` files of `results/later_months/`. A value at the limit means at least that margin.

- Regions: `de-filderstadt` is Filderstadt (Germany), `nl-hilversum-j-gerardtsweg` is Hilversum (Netherlands). Study window 2025-11-01 to 2026-10-31, UTC.
- Concentrations in micrograms per cubic metre, times in seconds unless stated, costs in USD per sensor-month at central prices.
- MODEL marks values computed from measured costs, not measured directly. The load of a whole year is such a value.
- C1, C2 and C3 are the reading, average and alert proofs. C3-private is the alert proof over every committed window. P2-refband in the result files is the twin with the reference band, the design of the article. P2 is the anchored band that serves as a comparison.
- `kanon`, `history` and `private_eqm` in `results/toggle/` are k-anonymity alone, the history variant of the release rule and C3-private. `honest_alert_hours` are alert hours that the honest sensors support without the attacker.

Section 0.1 of `RESULTS.md` defines the remaining codes.

## What is not included

- Raw sensor and reference data, which are public at the sources below. Per-sensor tables are not republished, to protect the contributors of the citizen network.
- The source code of the circuits, the prover harness and the analysis. It goes to the editor and reviewers with the submission and will be released here upon acceptance.

## Data sources

- Sensor.Community (https://sensor.community), archive at https://archive.sensor.community.
- European Environment Agency, Air Quality e-Reporting, verified E1a and up-to-date E2a hourly data, from the EEA Air Quality Download Service, CC BY 4.0. E2a data are unverified.
- OpenAQ (https://openaq.org) and its original providers, through the OpenAQ archive on AWS Open Data, for the Ho Chi Minh City projection.

## Licence

Open Database License v1.0 (ODbL), with the contents under the Database Contents License v1.0 (DbCL). See `LICENSE.md`.
