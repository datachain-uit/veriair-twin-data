# VeriAir-Twin: data behind the article

This repository holds the measured results behind the article

> Khoa Tan Vo and Tu-Anh Nguyen-Hoang. *VeriAir-Twin: Verifiable, Privacy-Preserving Decentralised Computing with Quantum-Safe Proofs for Participatory Air-Quality Digital Twins.* Submitted to Future Generation Computer Systems, special issue "Future Generation Information Technology for Social Good".

It contains every number reported in the article and in its Supplementary Material S1, the data plotted in each figure, and the parameters a reader needs to check or re-derive the results. The implementation is not part of this repository: the article and Supplementary Material S1 describe the circuits, rules and parameters needed to re-implement it.

## Contents

| Path | What it holds |
|---|---|
| `RESULTS.md` | All measured and modelled results, table by table, with the setup, the hardware and software versions and the definitions of the labels (pipelines P1, P1QC, P2, proofs C1 to C3, attacks, alert models) |
| `tables/` | Every table of `RESULTS.md` as a CSV file. `tables/INDEX.md` maps each file to its section and to the figure or table of the article that uses it |
| `figures/` | The data plotted in each figure of the article (see below) |
| `checks/` | The statistics behind the checks of Section 5.1 (a band that ignores the station it is judged against, the hours that every pipeline publishes, a trusted operator that reads device histories, a lax registrar) and the price of moving C1 proofs of Supplementary Table S7, and `rq1_robustness_blocks.csv`, the RQ1 comparisons under bootstrap blocks of 7, 3 and 1 days, exact sign-flip tests and the Westfall and Young correction of Supplementary Section S1.8, and `a6_robustness_blocks.csv`, the same checks for the adaptive attack |
| `checks/review5/` | Additional runs: band terms (`stats_common_r1`), the release rule switched on in RQ1 (`stats_common_r3`), each change added to P1 (`stats_common_ba`), reference-cap hours (`r7_cap_hours`), station to cell map (`r8_station_cells_test`), forced withholding by toggling devices (`r4_toggle_*`), insider exposure (`r5_insider_*`) and the cost ratio with witness generation (`rq4_ratio_witness_compare`) |
| `checks/review6/` | The adaptive attacker at the bottom of the band of Section 5.1, paired on the hours that both pipelines publish (`stats_common_a6low`) and on all hours (`stats_a6low`), and the band, the release rule and the frozen 7/6 hierarchy combined over the whole year, Section 6.1 and Supplementary Section S1.3 (`r9_band_hier_*`) |
| `comparison/` | The re-runs of AVeCQ and HeRZ behind Table 5 and Section 5.5: the comparison with VeriAir-Twin per cell-window and per cell-day (`avecq_vs_veriair.csv`, `herz_vs_veriair.csv`), every timed repetition with its status, of which only `ok` rows count (`avecq_timings`, `herz_timings`), the gas of AVeCQ's contract (`avecq_gas*`) and the nowcast accuracy of AVeCQ's quality filter against P2 (`accuracy_stats*_avecq`). The code of AVeCQ and HeRZ belongs to their authors and is not included |
| `ledger_run/` | The two-hour run on four ledger nodes of Section 5.3, one summary row per settlement path (`e4b_summary.csv`) and every unit-window and alert with its timings (`e4b_windows_*`, `e4b_alerts_*`) |
| `parameters/regions.json`, `parameters/region_candidates.csv` | Region selection rule, the two selected regions and all candidate reference stations with their sensor counts |
| `parameters/calibration.md` | The calibration model of the citizen sensors and its coefficients for every split and seasonal fold, with a diagnostic comparison of candidate models |
| `parameters/cost_parameters.csv`, `parameters/cost_sources.csv` | Prices and constants of the cost model, each with its source, and the list of sources S1 to S23 with URLs and access dates |

## Figures

| Figure of the article | File(s) in `figures/` |
|---|---|
| Fig. 3, nowcast under attack | `fig03_attack_statistics.csv.gz`, `fig03_adaptive_attack_statistics.csv.gz`, `fig03_nowcast_under_attack_summary.json`, `fig03_common_hours_statistics.csv.gz` (panel (c): the cell-hours that P1, P1QC and P2 all publish) |
| Fig. 4, privacy of per-cell publication | `fig04_privacy_utility.json`, `fig04_release_combinations.json` |
| Fig. 5, proving load of one server | `fig05_server_aggregation_and_alert_proofs.json`, `figS2_window_demand.json` |
| Fig. 6, contribution proof on the device | `fig06_device_contribution_proof.json` |
| Fig. 7, cost of quantum safety | `fig07_post_quantum_cost.json`, `fig07_pq_premium_by_retention_and_tier.csv` |
| Fig. S1, H3 resolution and minimum count | `figS1_h3_grid.json` |
| Fig. S2, demand per ten-minute window | `figS2_window_demand.json` |
| Fig. S3, gas on the EVM | `figS3_gas.json` |

Figures 1 and 2 are diagrams and carry no data. The attack statistics hold one row per region, attack, share of compromised sensors, model, horizon, truth, metric and baseline, with the value of the baseline and of P2, their paired difference and its 95 % cluster-bootstrap confidence interval.

## Conventions

- Regions: `de-filderstadt` is Filderstadt (Germany), `nl-hilversum-j-gerardtsweg` is Hilversum (Netherlands). Study window 2025-11-01 to 2026-10-31, UTC.
- Concentrations in ug/m3 (micrograms per cubic metre), times in seconds unless stated, costs in USD per sensor-month at central prices with the low to high range where given.
- MODEL marks values computed from measured costs, not measured directly.

## Codes used in the tables

Section 0.1 of `RESULTS.md` defines the pipelines (P0, an unverified reference that the article does not use, P1, P1QC, P2 and the ablations), the attack codes (A1 to A6), the alert models and the two truths (`ref`, the EEA stations, and `cleanmed`, the median of the honest sensors). The remaining codes are:

| Code | Meaning |
|---|---|
| C1, C2, C3 | contribution proof, aggregation proof and alert proof (C3-rule, C3-persistence, C3-AR, C3-GRU) |
| C56, N0C1 | all 56 cores of the server, and the single core that stands in for the device |
| B | batch capacity of one aggregation proof, in readings |
| CL-native, PQ-native-P3, PQ-native-P3-p100, PQ-native-PK, PQ-native-R0 | proof paths verified natively by the four consortium nodes: classical Groth16 with ECDSA, Plonky3 with conjectured or proven (p100) 100-bit FRI parameters, ProveKit with RISC Zero alerts, RISC Zero |
| CL-EVM, UH-EVM, L1, L2 | paths settled by a verifier contract on Ethereum layer 1 or an OP-Stack layer 2, with Groth16 (CL) or UltraHonk (UH) |
| nozk, icicle-cold, icicle-warm | reference runs without zero knowledge, and the GPU Groth16 prover for the first and for a later proof in one process |
| D-2 | the plausibility band of the article: interval around the latest verified aggregate intersected with the interval around the reference of the previous hour |
| History rule, Parity rule | the two variants of the release rule of the article. Last publication rule compares each release only with the last published count |
| VN tariff | prices at the Vietnamese electricity tariff and the exchange rates of `parameters/cost_sources.csv` |
| E1 to E9 | experiment groups: E1 proving times, E2 verification of client proofs, E3 gas, E4 end-to-end replay, E5 robustness, E7 privacy, E9 cost |
| djf, mam, jja, son | seasonal test folds: December to February, March to May, June to August, September to November |

## What is not included

- The source code of the circuits, the prover harness, the analysis and the plots.
- Raw sensor and reference data, which are public at their sources (below). Per-sensor tables are not republished, to protect the contributors of the citizen network. Published values are aggregates over H3 cells or regions.

## Data sources and attribution

- Contains data from Sensor.Community (https://sensor.community), contributors of the citizen-science network, archive at https://archive.sensor.community.
- European Environment Agency (EEA), Air Quality e-Reporting, verified E1a and up-to-date E2a hourly data, from the EEA Air Quality Download Service, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), copyright holder European Environment Agency. E2a data are unverified.
- OpenAQ (https://openaq.org) and its original providers, through the OpenAQ archive on AWS Open Data, for the Ho Chi Minh City scenario.

## Licence

Open Database License v1.0 (ODbL), with the contents under the Database Contents License v1.0 (DbCL). See `LICENSE.md`.

## How to cite

Cite the article above, and this dataset as given in `CITATION.cff`. Questions go to the corresponding author of the article.
