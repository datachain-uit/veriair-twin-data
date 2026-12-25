# VeriAir-Twin: measured results of the earlier design

This record predates the collusion margin. It calls the anchored band P2 and numbers its questions differently from the article. Its costs charge the whole server for each proof and leave witness generation out, which gives other cost ratios than the packed basis of the article.

The record of the experiments on proving time, cost, accuracy under attack and privacy, with the setup they were measured in. The numbers that the current article prints are in `numbers.csv`. Tables are also provided as CSV files in `tables/` (see `tables/INDEX.md`). MODEL marks values computed from measured costs, not measured directly. Regions: `de-filderstadt` is Filderstadt (DE), `nl-hilversum-j-gerardtsweg` is Hilversum (NL). Units: ug/m3 is micrograms per cubic metre, USD per sensor-month at the central prices unless a range is given.

## 0. Setup

| Machine | Role | Hardware |
|---|---|---|
| server | all timed CPU measurements of the main tables | 2 x Intel(R) Xeon(R) Platinum 8173M CPU @ 2.00GHz, 56 physical cores, turbo off, governor performance, Ubuntu 24.04.3 LTS, kernel 6.14.0-29-generic |
| one core of the server | device proxy for C1 (constrained-device proxy on x86, not a phone) | 1 physical core, SMT sibling idle |
| shared GPU machine | GPU discussion table only | NVIDIA RTX PRO 6000 Blackwell Workstation Edition, 8 P-cores of Intel(R) Core(TM) Ultra 9 285K (22 Nov 2026) |

| Tool | Version |
|---|---|
| circom | 2.2.3 |
| snarkjs | 0.7.6 |
| rapidsnark commit | 2921b0eb33369f4d329a6902e97959246b802e6c |
| nargo | 1.0.0 |
| bb | 6.0.0 |
| provekit commit | 00cbd7daba13e6ee1ee05d0b4a096a9ea0427ac4 |
| plonky3 revision | 0d803737b681774186cd283b1fd2d8e493655c82 |
| r0vm | 3.1.0 |
| liboqs | 0.16.0 |
| rust | 1.100.0 |
| node | 26.13.1 |
| python | 3.12.16 |

| Region | Sensors | Ten-minute windows | Published cells per window, mean (max) | Readings per window, mean (max) | Largest count in one cell-window |
|---|---|---|---|---|---|
| Filderstadt (DE) | 397 | 52,560 | 31.71 (37) | 298.1 (328) | 12 |
| Hilversum (NL) | 419 | 52,560 | 25.12 (30) | 270.1 (289) | 23 |

Demand at the design point H3 resolution 7, k_min = 3 (a cell-window is published only with at least 3 readings). Readings per window counts all readings, published or not, which is the number of client proofs to verify.

Between-session stability of the configurations measured in more than one session (17 configurations): largest coefficient of variation of the session medians 6.02 %, 0 configurations above 10 %. Medians therefore pool all clean repetitions of all sessions.

Timing resolution: the harness runs every phase (witness, prove, verify) as one process and polls it for exit every 10 ms, so each wall time is the true time rounded up to the next poll, by up to about 10 ms. Phases shorter than about 0.1 s, which include most verifications and the Plonky3 proofs at the sizes used, therefore read up to 10 ms high, and ratios between such short times are not reported. Section 2 gives E9 with every wall time 10 ms lower.

### 0.1 Data, splits and codes used in the tables

| Region id | Country | Centre (EEA station id) | Radius (km) | Sources | Use |
|---|---|---|---|---|---|
| de-filderstadt | DE | DEBW042 | 25 | sensor.community+eea | main region (accuracy, attacks, privacy, cost) |
| nl-hilversum-j-gerardtsweg | NL | NL00547 | 25 | sensor.community+eea | main region (accuracy, attacks, privacy, cost) |
| vn-hcmc | VN | city centre | 25 | openaq | costed deployment scenario only |

Study window 2025-11-01 to 2026-10-31 inclusive (UTC). Regions chosen by a fixed rule before any result: at least 200 Sensor.Community PM sensors and 3 EEA PM2.5 stations within 25 km of a central EEA station, counting sensors and stations with data on at least 70 % of the days of a pilot week, ranked by sensor-days, regions in different countries, preferring DE. de-filderstadt is called Filderstadt (DE) and nl-hilversum-j-gerardtsweg Hilversum (NL) in the tables.

Data sources: Sensor.Community archive (archive.sensor.community, low-cost citizen PM sensors, Database Contents License v1.0); EEA Air Quality Download Service, verified E1a and up-to-date E2a hourly data of the reference stations (E2a data are unverified); OpenAQ archive on AWS Open Data for Ho Chi Minh City (per-provider licences). Citizen readings are averaged per sensor and 10-minute window and calibrated with one public linear model in the raw value and relative humidity, fitted on training data of Filderstadt and applied unchanged to Hilversum.

Default split (UTC): training 2025-11-01 to 2026-07-01, validation 2026-07-01 to 2026-09-01, test 2026-09-01 to 2026-11-01 (exclusive ends). Seasonal folds: test block djf = 2025-12-01 to 2026-03-01, mam = 2026-03-01 to 2026-06-01, jja = 2026-06-01 to 2026-09-01, son = 2026-09-01 to 2026-11-01 (exclusive ends); each fold validates on the 4 weeks before its test block and trains on the rest of the window with a 48-hour gap on both sides of the validation and test blocks. djf = winter, mam = spring, jja = summer, son = autumn.

| Pipeline | Definition |
|---|---|
| P0 | unverified: every posted reading, raw mean, no minimum count |
| P1 | signature-only, the design of existing blockchain air-quality systems: registered credential (open registration, so every Sybil copy is registered) and a signed timestamp, no binding of the location to the registered cell, no plausibility check, no nullifier, no minimum count |
| P1QC | P1 with non-cryptographic quality control after FILTER steps 1 to 3 (range check, constant-value check over the trailing 8 hours, outlier check against the credential's own last 360 hours at 10 MAD), no proofs and no reference-station data |
| P2 | the verified pipeline of this paper (C1 and C2): credential in the registry, claimed cell equal to the registered cell, reading bound to its window, value range, one contribution per credential and window (nullifier), every accepted value clipped to the public plausibility band, cell published only with at least 3 accepted readings |
| P2-band | ablation: P2 with the static range [0, vMax] instead of the plausibility band |
| P2-clip | ablation: P2 without any value check (no clipping and no range check) |
| P2-reg | ablation: P2 without the registration binding of the cell |
| P2-null | ablation: P2 without the nullifier |
| P2-carry | P2 with the regional reference of the band carried forward for up to 24 hours |

Plausibility band of P2 (rule D-2, integers in 0.1 ug/m3): anchor term a plus or minus max(5 ug/m3, a/2) around the latest verified aggregate a of the cell within the last 24 hours, intersected with the reference term [R/3 minus 5, 3R plus 5] ug/m3 from the mean R of the regional reference stations in the previous hour. If the intersection is empty the reference term wins, if only one term exists it alone applies, and with neither only the range check applies. Grid: H3 resolution 7.

| Attack code | What the compromised sensors do |
|---|---|
| A1_hot / A1_clean | location spoofing after registration: claim the most polluted / cleanest cell of the training period, values unchanged |
| A2_k5 / A2_k20 | Sybil: the stream gets a +50 % bias and 5 / 20 noisy copies (noise sd 0.05 relative) are posted for the same cell and window |
| A3_bias | injection: value x 1.5 |
| A3_spike | injection: value x 5 on each reading with probability 0.1 |
| A3_const | injection: constant 150 ug/m3 |
| A4_drift | drift: value x (1 + min(1, t / 30 days)) from the start of the test period |
| A5_ext | replay of recorded messages: the message of 7 days earlier is re-posted with its original binding |
| A5_dev | replay by a compromised device: it re-proves its old values for the new window |
| A6_band | adaptive attacker: every compromised sensor reports the top of its cell's public band in every window |

Attacker share = fraction of the sensors active in the test period: 0, 0.05, 0.1, 0.2, 0.3, 0.4; 5 seeds. The ten variants A1 to A5 form the main grid; A6_band is the adaptive attacker of section 3.4.

| Model code | Model |
|---|---|
| none | no forecast: nowcast rows |
| persistence | alert when the last hour with data reaches the threshold (circuit C3-persistence, code c3p) |
| rule | alert when the 24-hour mean of the verified aggregates reaches the threshold (circuit C3-rule, code c3r) |
| ar | AR(24), quantised (circuit C3-AR, code c3a) |
| gru | GRU with 16 hidden units, quantisation-aware training, integer export (circuit C3-GRU, code c3g) |
| lgbm | LightGBM, not provable, accuracy reference |
| tsfm | time-series foundation model Chronos-Bolt, amazon/chronos-bolt-small revision 772f3d2, zero-shot, package chronos-forecasting 2.3.2, not provable, accuracy reference |

Truths: ref = the EEA reference stations (hourly); cleanmed = the median, per cell and hour, of the hourly means of the honest sensors, used to judge alerts under attack. Alert thresholds: WHO AQG 2021 24-hour guideline 15 ug/m3 and interim target 4 25 ug/m3.

## 1. Finding 1: real time on one commodity CPU server (RQ1)

### 1.1 C1 contribution proof on one core (device proxy)

| Backend | Registry depth | Clean reps | Prove time median (s) | IQR (s) | Constraints, cycles or trace rows (as recorded) |
|---|---|---|---|---|---|
| Groth16 (rapidsnark) | 16 | 30 | 0.6034 | 0.6032 to 0.6035 | 4,764 |
| Groth16 (rapidsnark) | 20 | 30 | 0.654 | 0.6538 to 0.664 | 5,736 |
| Groth16 (rapidsnark) | 24 | 30 | 0.7148 | 0.7147 to 0.715 | 6,708 |
| UltraHonk (bb, EVM target) | 16 | 30 | 1.526 | 1.525 to 1.526 | 20,933 |
| UltraHonk (bb, EVM target) | 20 | 30 | 1.779 | 1.779 to 1.779 | 24,665 |
| UltraHonk (bb, EVM target) | 24 | 30 | 2.021 | 2.02 to 2.022 | 28,397 |
| Plonky3 (zero knowledge) | 16 | 30 | 0.06544 | 0.06532 to 0.07302 | 128 |
| Plonky3 (zero knowledge) | 20 | 30 | 0.06614 | 0.06598 to 0.0761 | 128 |
| Plonky3 (zero knowledge) | 24 | 30 | 0.06543 | 0.06536 to 0.0656 | 128 |
| Plonky3 without zero knowledge (reference) | 16 | 30 | 0.03511 | 0.03507 to 0.03519 | 32 |
| Plonky3 without zero knowledge (reference) | 20 | 30 | 0.04588 | 0.04583 to 0.04591 | 32 |
| Plonky3 without zero knowledge (reference) | 24 | 30 | 0.04514 | 0.0451 to 0.04519 | 32 |
| ProveKit (Poseidon) | 16 | 30 | 0.7449 | 0.7448 to 0.7548 | 6,333 |
| ProveKit (Poseidon) | 20 | 30 | 0.764 | 0.7638 to 0.765 | 7,629 |
| ProveKit (Poseidon) | 24 | 30 | 0.7855 | 0.7854 to 0.7855 | 8,925 |
| ProveKit (Poseidon2) | 16 | 30 | 0.7447 | 0.7446 to 0.7448 | 5,493 |
| ProveKit (Poseidon2) | 20 | 30 | 0.7635 | 0.7537 to 0.7637 | 6,585 |
| ProveKit (Poseidon2) | 24 | 30 | 0.7787 | 0.7785 to 0.7789 | 7,677 |
| RISC Zero 3.1 (CPU, succinct receipt) | 16 | 10 | 247.8 | 247.4 to 247.8 | 65,536 |
| RISC Zero 3.1 (CPU, succinct receipt) | 20 | 10 | 355.6 | 355.6 to 355.7 | 131,072 |
| RISC Zero 3.1 (CPU, succinct receipt) | 24 | 10 | 355.4 | 355.2 to 355.5 | 131,072 |

| Backend | C1 proof size (bytes) | Note |
|---|---|---|
| Groth16 (rapidsnark) | 256 | by construction |
| UltraHonk (bb, EVM target) | 8,384 | |
| Plonky3 (zero knowledge) | 101,810 | |
| Plonky3 without zero knowledge (reference) | 52,276 | |
| ProveKit (Poseidon) | 571,513 | |
| ProveKit (Poseidon2) | 571,625 | |
| RISC Zero 3.1 (CPU, succinct receipt) | 223,610 | |

| Backend (C1, depth 20, one core) | Prove time per fully active sensor-month (h) | Dynamic energy per sensor-month (kWh, RAPL) | Peak RSS (MB) |
|---|---|---|---|
| Groth16 (rapidsnark) | 0.7848 | 0.03636 | 14.09 |
| Plonky3 (zero knowledge) | 0.07937 | 0.003299 | 14.13 |
| ProveKit (Poseidon) | 0.9168 | 0.03947 | 28.94 |
| RISC Zero 3.1 (CPU, succinct receipt) | 426.7 | 19.03 | 1,420 |
| UltraHonk (bb, EVM target) | 2.134 | 0.09309 | 58.09 |

Prove time: 4,320 ten-minute windows per month (30-day accounting month), a fully active sensor. Energy: the average sensor at the measured demand, as every E9 component.

| Backend | C1 proof size (bytes) | Client proof volume sent per fully active sensor-month (MB) |
|---|---|---|
| Groth16 (rapidsnark) | 256 | 1.106 |
| UltraHonk (bb, EVM target) | 8,384 | 36.22 |
| Plonky3 (zero knowledge) | 101,810 | 439.8 |
| Plonky3 without zero knowledge (reference) | 52,276 | 225.8 |
| ProveKit (Poseidon) | 571,513 | 2,469 |
| ProveKit (Poseidon2) | 571,625 | 2,469 |
| RISC Zero 3.1 (CPU, succinct receipt) | 223,610 | 966 |

Derived: proof size x 4,320 windows. The cost model verifies client proofs on arrival and keeps only C2 and C3 proofs and batch-root signatures, and it does not price the transfer of client proofs.

### 1.2 C2 aggregation and C3 alert proofs on the 56-core server

| Backend | B (readings per proof) | Clean reps | Prove time median (s) | IQR (s) | Witness median (s) | Constraints, cycles or trace rows (as recorded) |
|---|---|---|---|---|---|---|
| groth16-icicle-cold | 16 | 30 | 0.5445 | 0.5439 to 0.5476 | 0.269 | 9,880 |
| groth16-icicle-cold | 32 | 30 | 0.5949 | 0.5939 to 0.5959 | 0.299 | 19,592 |
| groth16-icicle-cold | 64 | 30 | 0.6879 | 0.687 to 0.6961 | 0.362 | 39,016 |
| groth16-icicle-cold | 256 | 30 | 1.255 | 1.253 to 1.263 | 0.715 | 155,560 |
| groth16-icicle-cold | 1024 | 30 | 3.6 | 3.584 to 3.606 | 2.06 | 621,736 |
| groth16-icicle-warm | 16 | 30 | 0.8635 | 0.8598 to 0.8682 | 0.269 | 9,880 |
| groth16-icicle-warm | 32 | 30 | 0.9414 | 0.9389 to 0.9482 | 0.299 | 19,592 |
| groth16-icicle-warm | 64 | 30 | 1.114 | 1.112 to 1.122 | 0.36 | 39,016 |
| groth16-icicle-warm | 256 | 30 | 2.201 | 2.196 to 2.206 | 0.716 | 155,560 |
| groth16-icicle-warm | 1024 | 30 | 6.421 | 6.367 to 6.424 | 2.05 | 621,736 |
| Groth16 (rapidsnark) | 16 | 60 | 0.1375 | 0.1361 to 0.1377 | 0.27 | 9,880 |
| Groth16 (rapidsnark) | 32 | 60 | 0.1783 | 0.1772 to 0.1867 | 0.301 | 19,592 |
| Groth16 (rapidsnark) | 64 | 60 | 0.2691 | 0.2678 to 0.2775 | 0.361 | 39,016 |
| Groth16 (rapidsnark) | 256 | 60 | 0.7244 | 0.7155 to 0.7454 | 0.714 | 155,560 |
| Groth16 (rapidsnark) | 1024 | 60 | 2.708 | 2.683 to 2.735 | 2.05 | 621,736 |
| Groth16 (rapidsnark) | 4096 | 30 | 10.3 | 10.08 to 10.49 | 7.26 | |
| Plonky3 without zero knowledge (reference) | 16 | 30 | 0.04464 | 0.04457 to 0.04469 | 0.0144 | 32 |
| Plonky3 without zero knowledge (reference) | 32 | 30 | 0.05468 | 0.05466 to 0.05475 | 0.0144 | 64 |
| Plonky3 without zero knowledge (reference) | 64 | 30 | 0.05462 | 0.05459 to 0.05468 | 0.0143 | 128 |
| Plonky3 without zero knowledge (reference) | 256 | 30 | 0.06475 | 0.06467 to 0.06484 | 0.0144 | 512 |
| Plonky3 without zero knowledge (reference) | 1024 | 30 | 0.0851 | 0.08502 to 0.08515 | 0.0347 | 2,048 |
| Plonky3 without zero knowledge (reference) | 4096 | 30 | 0.1664 | 0.1566 to 0.1668 | 0.106 | 8,192 |
| Plonky3 (zero knowledge) | 16 | 30 | 0.06482 | 0.06477 to 0.06549 | 0.0144 | 128 |
| Plonky3 (zero knowledge) | 32 | 30 | 0.06483 | 0.06478 to 0.06583 | 0.0144 | 128 |
| Plonky3 (zero knowledge) | 64 | 30 | 0.06472 | 0.06467 to 0.06482 | 0.0143 | 128 |
| Plonky3 (zero knowledge) | 256 | 30 | 0.09518 | 0.09502 to 0.1052 | 0.0144 | 512 |
| Plonky3 (zero knowledge) | 1024 | 30 | 0.166 | 0.1658 to 0.1662 | 0.0347 | 2,048 |
| Plonky3 (zero knowledge) | 4096 | 30 | 0.3145 | 0.3086 to 0.3488 | 0.106 | 8,192 |
| Plonky3 (proven 100-bit FRI) | 16 | 30 | 0.09508 | 0.08513 to 0.09517 | 0.0144 | 256 |
| Plonky3 (proven 100-bit FRI) | 32 | 30 | 0.09515 | 0.09503 to 0.09521 | 0.0144 | 256 |
| Plonky3 (proven 100-bit FRI) | 256 | 30 | 0.1154 | 0.1153 to 0.1254 | 0.0144 | 512 |
| Plonky3 (proven 100-bit FRI) | 1024 | 30 | 0.1965 | 0.1962 to 0.2364 | 0.0348 | 2,048 |
| Plonky3 (proven 100-bit FRI) | 4096 | 30 | 0.4303 | 0.4299 to 0.4489 | 0.106 | 8,192 |
| ProveKit (Poseidon) | 16 | 30 | 0.4599 | 0.459 to 0.4604 | | 12,476 |
| ProveKit (Poseidon) | 32 | 30 | 0.5821 | 0.5817 to 0.5822 | | 24,723 |
| ProveKit (Poseidon) | 256 | 30 | 2.709 | 2.699 to 2.719 | | 195,019 |
| ProveKit (Poseidon) | 1024 | 30 | 9.688 | 9.671 to 9.701 | | 778,699 |
| ProveKit (Poseidon2) | 256 | 30 | 2.284 | 2.275 to 2.295 | | 145,278 |
| ProveKit (Poseidon2) | 1024 | 30 | 8.317 | 8.26 to 8.403 | | 578,430 |
| RISC Zero 3.1 (CPU, succinct receipt) | 16 | 30 | 11.43 | 11.4 to 11.47 | 0.0451 | 131,072 |
| RISC Zero 3.1 (CPU, succinct receipt) | 32 | 30 | 11.48 | 11.43 to 11.51 | 0.0451 | 131,072 |
| RISC Zero 3.1 (CPU, succinct receipt) | 64 | 30 | 17.39 | 17.3 to 17.42 | 0.0551 | 262,144 |
| RISC Zero 3.1 (CPU, succinct receipt) | 256 | 30 | 55.98 | 55.87 to 56.2 | 0.0856 | 1,048,576 |
| RISC Zero 3.1 (CPU, succinct receipt) | 1024 | 10 | 193.9 | 193.7 to 194.5 | 0.197 | 3,178,496 |
| RISC Zero 3.1 (CPU, succinct receipt) | 4096 | 10 | 763.8 | 763.3 to 764.6 | 0.673 | 12,845,056 |
| UltraHonk (bb, EVM target) | 16 | 30 | 0.5663 | 0.5611 to 0.5714 | 0.967 | 38,196 |
| UltraHonk (bb, EVM target) | 32 | 30 | 0.9254 | 0.9156 to 0.9257 | 1.2 | 73,269 |
| UltraHonk (bb, EVM target) | 64 | 30 | 1.553 | 1.543 to 1.554 | 1.65 | 143,416 |
| UltraHonk (bb, EVM target) | 256 | 30 | 5.739 | 5.729 to 5.751 | 4.7 | 564,296 |
| UltraHonk (bb, EVM target) | 1024 | 30 | 23.36 | 23.28 to 23.44 | 17.6 | 2,247,816 |
| UltraHonk (bb, EVM target) | 4096 | 10 | 95.47 | 95.13 to 96.2 | 68.3 | 8,981,896 |

Points measured in two sessions pool both (median of all clean repetitions), as in the cost model. RISC Zero includes guest execution.

| Alert circuit (K = 144 windows) | Backend | Clean reps | Prove time median (s) | Witness median (s) | Constraints, cycles or trace rows (as recorded) |
|---|---|---|---|---|---|
| C3-AR | Groth16 (rapidsnark) | 30 | 0.3096 | 0.582 | 61,694 |
| C3-AR | UltraHonk (bb, EVM target) | 30 | 2.303 | 2.2 | 210,799 |
| C3-GRU | Groth16 (rapidsnark) | 30 | 1.18 | 1.26 | 290,863 |
| C3-GRU | UltraHonk (bb, EVM target) | 30 | 4.634 | 3.62 | 424,595 |
| C3-persistence | Groth16 (rapidsnark) | 60 | 0.2939 | 0.572 | 52,669 |
| C3-persistence | Plonky3 (zero knowledge) | 60 | 0.08491 | 0.0143 | 256 |
| C3-persistence | UltraHonk (bb, EVM target) | 60 | 2.131 | 2.04 | 186,311 |
| C3-rule | Groth16 (rapidsnark) | 60 | 0.2981 | 0.572 | 52,536 |
| C3-rule | Plonky3 (zero knowledge) | 60 | 0.08002 | 0.0143 | 256 |
| C3-rule | UltraHonk (bb, EVM target) | 60 | 2.121 | 2.03 | 185,837 |

| Path (C2 / C3 backend) | Busy share of the 600 s window, mean (max window), Filderstadt | Hilversum |
|---|---|---|
| CL-native | 0.01003 (0.0117) | 0.00805 (0.009599) |
| UH-EVM-L2 | 0.04876 (0.05687) | 0.03941 (0.04706) |
| PQ-native-P3 | 0.00445 (0.005171) | 0.003561 (0.004217) |
| PQ-native-R0 | 0.7574 (0.8836) | 0.6 (0.7165) |
| PQ-native-PK | 0.178 (0.2076) | 0.1414 (0.1687) |

One server; C2 per published cell-window with the smallest measured B at least the cell's count, one C3 alert proof per cell per hour, plus C1 verification and signatures. Paths: CL-native = Groth16, UH = UltraHonk, P3 = Plonky3, PK = ProveKit C2 with RISC Zero C3, R0 = RISC Zero.

### 1.3 End-to-end replay of real sensors (E4, Filderstadt, 292 sensors, 2 hours, Groth16)

| Replay speed | Runs | Published windows late (all runs) | Reading to verified aggregate p50 (s) | p95 (s) | Reading to verified alert p50 (s) | p95 (s) |
|---|---|---|---|---|---|---|
| x1 | 3 | 0 of 1137 | 388.5 | 657.2 | 468.2 | 726.4 |
| x10 | 3 | 1107 of 1137 | 608.7 | 1,101 | 1,415 | 1,587 |
| x60 | 3 | 1137 of 1137 | 808.4 | 1,527 | 1,796 | 1,885 |

Median over the runs of each run's percentile. Latencies include waiting for the 10-minute window to close. One rapidsnark worker, B = 1024, anvil with 12 s blocks.

### 1.4 Recursive aggregation versus verifying each client receipt (E2, RISC Zero, server)

| Mode | N receipts | Cores | Clean reps | Time median (s) | Total cycles |
|---|---|---|---|---|---|
| E2-V1 | N=10 | C56 | 10 | 0.227 | |
| E2-V1 | N=10 | N0C1 | 10 | 0.2277 | |
| E2-V2 | N=10 | C56 | 5 | 76.9 | 262,144 |
| E2-V2+C2 | N=10 | C56 | 5 | 82.99 | 262,144 |
| E2-V1 | N=100 | C56 | 10 | 2.152 | |
| E2-V1 | N=100 | N0C1 | 10 | 2.144 | |
| E2-V2 | N=100 | C56 | 5 | 677.8 | 1,310,720 |
| E2-V2+C2 | N=100 | C56 | 5 | 703.4 | 1,572,864 |
| E2-V1 | N=1000 | C56 | 10 | 21.37 | |
| E2-V1 | N=1000 | N0C1 | 10 | 21.39 | |
| E2-V2 | N=1000 | C56 | 5 | 6,757 | 13,107,200 |
| E2-V2+C2 | N=1000 | C56 | 5 | 6,980 | 15,204,352 |

V1 verifies each C1 receipt; V2 proves one recursive aggregate of N receipts; V2+C2 adds the C2 computation inside the same proof.

### 1.5 Scale MODEL, 10^2 to 10^5 sensors (not a measurement)

| Machine, path | Filderstadt template, spread | Filderstadt, dense | Hilversum, spread | Hilversum, dense |
|---|---|---|---|---|
| server CPU, CL-native | 39,570 | more than 100,000 | 52,048 | more than 100,000 |
| server CPU, PQ-native-P3 | 89,204 | more than 100,000 | more than 100,000 | more than 100,000 |
| server CPU, UH-EVM-L2 | 8,142 | 12,704 | 10,631 | 20,431 |
| server CPU, PQ-native-PK | 2,230 | 4,234 | 2,963 | 13,408 |
| server CPU, PQ-native-R0 | 524 | 595 | 698 | 628 |
| GPU, RISC Zero C2 + C3 | 11,661 | more than 100,000 | 15,527 | more than 100,000 |
| GPU, Groth16 ICICLE | 48,958 | more than 100,000 | 64,907 | more than 100,000 |

MODEL: largest number of sensors that one machine keeps up with (busy share <= 1). Per-proof times are measured medians; demand is modelled: spread = the city grows in area at the measured density; dense = the same area gets denser, larger cells split at the largest measured B. Proofs counted one after another on all cores (conservative for Plonky3).

### 1.6 Thread scaling of C2 at B = 256 on the server (not reported in the article)

| Backend | Cores | Clean reps | Prove time median (s) | Speed-up vs one core | Source |
|---|---|---|---|---|---|
| Groth16 (rapidsnark) | N0C1 | 10 | 11.7 | 1 | thread session |
| Groth16 (rapidsnark) | N0C8 | 10 | 1.577 | 7.417 | thread session |
| Groth16 (rapidsnark) | N0C28 | 10 | 0.7544 | 15.5 | thread session |
| Groth16 (rapidsnark) | C56 | 10 | 0.7182 | 16.29 | thread session |
| Plonky3 (zero knowledge) | N0C1 | 30 | 0.1366 | 1 | thread session |
| Plonky3 (zero knowledge) | N0C8 | 30 | 0.06549 | 2.085 | thread session |
| Plonky3 (zero knowledge) | N0C28 | 30 | 0.06542 | 2.087 | thread session |
| Plonky3 (zero knowledge) | C56 | 30 | 0.09523 | 1.434 | thread session |
| RISC Zero 3.1 (CPU, succinct receipt) | N0C1 | 10 | 2,017 | 1 | thread session |
| RISC Zero 3.1 (CPU, succinct receipt) | N0C8 | 10 | 264.7 | 7.619 | thread session |
| RISC Zero 3.1 (CPU, succinct receipt) | N0C28 | 10 | 90.55 | 22.27 | thread session |
| RISC Zero 3.1 (CPU, succinct receipt) | C56 | 30 | 55.98 | 36.03 | main table |
| UltraHonk (bb, EVM target) | N0C1 | 10 | 39.21 | 1 | thread session |
| UltraHonk (bb, EVM target) | N0C8 | 10 | 8.599 | 4.56 | thread session |
| UltraHonk (bb, EVM target) | N0C28 | 10 | 5.984 | 6.553 | thread session |
| UltraHonk (bb, EVM target) | C56 | 10 | 5.732 | 6.841 | thread session |

## 2. Finding 2: post-quantum security costs storage, not computation (RQ2)

| Region | Path | USD per sensor-month (VN tariff) | Low to high price scenario |
|---|---|---|---|
| Filderstadt (DE) | CL-native | 0.1068 | 0.05403 to 0.1595 |
| Filderstadt (DE) | PQ-native-P3 | 0.1056 | 0.05284 to 0.1583 |
| Filderstadt (DE) | PQ-native-P3-p100 | 0.1549 | 0.07762 to 0.2323 |
| Filderstadt (DE) | PQ-native-PK | 2.004 | 1.003 to 3.006 |
| Filderstadt (DE) | PQ-native-R0 | 9.643 | 5.158 to 14.1 |
| Filderstadt (DE) | CL-EVM-L1 | 231.2 | 29.75 to 2,995 |
| Filderstadt (DE) | CL-EVM-L2 | 1.548 | 1.401 to 3.012 |
| Filderstadt (DE) | UH-EVM-L2 | 17.81 | 14.2 to 36.07 |
| Filderstadt (DE) | G16+MLDSA-onchain-L1 | 4,538 | 583.1 to 58,790 |
| Filderstadt (DE) | G16+Falcon-onchain-L1 | 2,262 | 290.7 to 29,307 |
| Filderstadt (DE) | PQ-R0-wrapped-L1 | 265.9 | 38.04 to 3,335 |
| Hilversum (NL) | CL-native | 0.08197 | 0.04154 to 0.1223 |
| Hilversum (NL) | PQ-native-P3 | 0.08063 | 0.04037 to 0.1209 |
| Hilversum (NL) | PQ-native-P3-p100 | 0.1178 | 0.05902 to 0.1766 |
| Hilversum (NL) | PQ-native-PK | 1.511 | 0.7561 to 2.266 |
| Hilversum (NL) | PQ-native-R0 | 7.471 | 4.025 to 10.89 |
| Hilversum (NL) | CL-EVM-L1 | 173.5 | 22.33 to 2,247 |
| Hilversum (NL) | CL-EVM-L2 | 1.163 | 1.053 to 2.263 |
| Hilversum (NL) | UH-EVM-L2 | 13.37 | 10.66 to 27.08 |
| Hilversum (NL) | G16+MLDSA-onchain-L1 | 3,406 | 437.6 to 44,119 |
| Hilversum (NL) | G16+Falcon-onchain-L1 | 1,698 | 218.2 to 21,994 |
| Hilversum (NL) | PQ-R0-wrapped-L1 | 199.7 | 28.7 to 2,503 |

CL = classical (ECDSA P-256 + Groth16), PQ = post-quantum path (P3 Plonky3 for C1-C3, PK ProveKit C1-C2 with RISC Zero C3, R0 RISC Zero), native = verified natively by 4 consortium nodes, EVM-L1/L2 = settled on Ethereum L1 or an OP-Stack L2, wrapped = RISC Zero receipts wrapped in Groth16 for the EVM. Server time priced as rented core-hours (AWS m5.24xlarge, 0.096 USD per physical core-hour), device energy at the Vietnamese household tariff; every price has a dated source in `parameters/cost_sources.csv`.
| Region | Path | USD as measured | USD, every wall time 10 ms lower | Ratio to CL-native as measured | Ratio to CL-native, 10 ms lower |
|---|---|---|---|---|---|
| Filderstadt (DE) | CL-native | 0.1068 | 0.09687 | 1 | 1 |
| Filderstadt (DE) | PQ-native-P3 | 0.1056 | 0.09567 | 0.9888 | 0.9876 |
| Filderstadt (DE) | PQ-native-P3-p100 | 0.1549 | 0.145 | 1.451 | 1.497 |
| Hilversum (NL) | CL-native | 0.08197 | 0.07416 | 1 | 1 |
| Hilversum (NL) | PQ-native-P3 | 0.08063 | 0.07283 | 0.9837 | 0.982 |
| Hilversum (NL) | PQ-native-P3-p100 | 0.1178 | 0.11 | 1.437 | 1.483 |

Sensitivity to the timing resolution (section 0): --timing-shift-ms 10 subtracts 10 ms from every prove, witness and verify median, the lower bound under the 10 ms polling. Central prices.

| Region | Component | Plonky3 path minus classical, same venue (USD per sensor-month; ratio for total ratio) | Low to high |
|---|---|---|---|
| Filderstadt (DE) | device usd | -0.00373 | -0.00245 to -0.004954 |
| Filderstadt (DE) | proving c2_usd | -0.03745 | -0.01873 to -0.05618 |
| Filderstadt (DE) | proving c3_usd | -0.01873 | -0.009366 to -0.0281 |
| Filderstadt (DE) | proving verify_sig_usd | 0.007032 | 0.003516 to 0.01055 |
| Filderstadt (DE) | settlement usd | 0.0008603 | 0.0004301 to 0.00129 |
| Filderstadt (DE) | storage usd | 0.05083 | 0.02541 to 0.07624 |
| Filderstadt (DE) | total usd | -0.001199 | -0.001185 to -0.001158 |
| Filderstadt (DE) | total ratio | 0.9888 | 0.9781 to 0.9927 |
| Hilversum (NL) | device usd | -0.003203 | -0.002104 to -0.004254 |
| Hilversum (NL) | proving c2_usd | -0.02892 | -0.01446 to -0.04339 |
| Hilversum (NL) | proving c3_usd | -0.01406 | -0.007029 to -0.02109 |
| Hilversum (NL) | proving verify_sig_usd | 0.006038 | 0.003019 to 0.009057 |
| Hilversum (NL) | settlement usd | 0.0006452 | 0.0003226 to 0.0009678 |
| Hilversum (NL) | storage usd | 0.03817 | 0.01908 to 0.05725 |
| Hilversum (NL) | total usd | -0.001335 | -0.00117 to -0.001453 |
| Hilversum (NL) | total ratio | 0.9837 | 0.9718 to 0.9881 |

| Region | Post-quantum path | Storage tier | Proofs kept (months) | Post-quantum USD per sensor-month | Classical USD per sensor-month | Ratio | Break-even retention (months) |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | PQ-native-P3 | standard object storage (S3 Standard) | 1 | 0.05885 | 0.1066 | 0.552 | 12.3 |
| Filderstadt (DE) | PQ-native-P3 | standard object storage (S3 Standard) | 6 | 0.08009 | 0.1067 | 0.751 | 12.3 |
| Filderstadt (DE) | PQ-native-P3 | standard object storage (S3 Standard) | 12 | 0.1056 | 0.1068 | 0.989 | 12.3 |
| Filderstadt (DE) | PQ-native-P3 | standard object storage (S3 Standard) | 24 | 0.1565 | 0.1069 | 1.46 | 12.3 |
| Filderstadt (DE) | PQ-native-P3 | standard object storage (S3 Standard) | 60 | 0.3094 | 0.1073 | 2.88 | 12.3 |
| Filderstadt (DE) | PQ-native-P3 | standard object storage (S3 Standard) | 120 | 0.5643 | 0.108 | 5.22 | 12.3 |
| Filderstadt (DE) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 1 | 0.0557 | 0.1066 | 0.522 | 285 |
| Filderstadt (DE) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 6 | 0.0557 | 0.1066 | 0.522 | 285 |
| Filderstadt (DE) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 12 | 0.0568 | 0.1066 | 0.533 | 285 |
| Filderstadt (DE) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 24 | 0.05899 | 0.1066 | 0.553 | 285 |
| Filderstadt (DE) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 60 | 0.06557 | 0.1067 | 0.615 | 285 |
| Filderstadt (DE) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 120 | 0.07654 | 0.1067 | 0.717 | 285 |
| Filderstadt (DE) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 1 | 0.05885 | 0.1066 | 0.552 | 263 |
| Filderstadt (DE) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 6 | 0.05995 | 0.1066 | 0.562 | 263 |
| Filderstadt (DE) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 12 | 0.06086 | 0.1066 | 0.571 | 263 |
| Filderstadt (DE) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 24 | 0.06306 | 0.1067 | 0.591 | 263 |
| Filderstadt (DE) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 60 | 0.06964 | 0.1067 | 0.653 | 263 |
| Filderstadt (DE) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 120 | 0.08061 | 0.1067 | 0.755 | 263 |
| Filderstadt (DE) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 1 | 0.07961 | 0.1066 | 0.747 | 4.95 |
| Filderstadt (DE) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 6 | 0.1139 | 0.1067 | 1.07 | 4.95 |
| Filderstadt (DE) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 12 | 0.1549 | 0.1068 | 1.45 | 4.95 |
| Filderstadt (DE) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 24 | 0.2371 | 0.1069 | 2.22 | 4.95 |
| Filderstadt (DE) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 60 | 0.4837 | 0.1073 | 4.51 | 4.95 |
| Filderstadt (DE) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 120 | 0.8946 | 0.108 | 8.28 | 4.95 |
| Filderstadt (DE) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 1 | 0.07453 | 0.1066 | 0.699 | 115 |
| Filderstadt (DE) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 6 | 0.07453 | 0.1066 | 0.699 | 115 |
| Filderstadt (DE) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 12 | 0.0763 | 0.1066 | 0.716 | 115 |
| Filderstadt (DE) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 24 | 0.07984 | 0.1066 | 0.749 | 115 |
| Filderstadt (DE) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 60 | 0.09045 | 0.1067 | 0.848 | 115 |
| Filderstadt (DE) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 120 | 0.1081 | 0.1067 | 1.01 | 115 |
| Filderstadt (DE) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 1 | 0.07961 | 0.1066 | 0.747 | 92.8 |
| Filderstadt (DE) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 6 | 0.08138 | 0.1066 | 0.763 | 92.8 |
| Filderstadt (DE) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 12 | 0.08285 | 0.1066 | 0.777 | 92.8 |
| Filderstadt (DE) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 24 | 0.08639 | 0.1067 | 0.81 | 92.8 |
| Filderstadt (DE) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 60 | 0.097 | 0.1067 | 0.909 | 92.8 |
| Filderstadt (DE) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 120 | 0.1147 | 0.1067 | 1.07 | 92.8 |
| Hilversum (NL) | PQ-native-P3 | standard object storage (S3 Standard) | 1 | 0.04555 | 0.08187 | 0.556 | 12.4 |
| Hilversum (NL) | PQ-native-P3 | standard object storage (S3 Standard) | 6 | 0.0615 | 0.08191 | 0.751 | 12.4 |
| Hilversum (NL) | PQ-native-P3 | standard object storage (S3 Standard) | 12 | 0.08063 | 0.08197 | 0.984 | 12.4 |
| Hilversum (NL) | PQ-native-P3 | standard object storage (S3 Standard) | 24 | 0.1189 | 0.08207 | 1.45 | 12.4 |
| Hilversum (NL) | PQ-native-P3 | standard object storage (S3 Standard) | 60 | 0.2337 | 0.08239 | 2.84 | 12.4 |
| Hilversum (NL) | PQ-native-P3 | standard object storage (S3 Standard) | 120 | 0.4251 | 0.08292 | 5.13 | 12.4 |
| Hilversum (NL) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 1 | 0.04318 | 0.08186 | 0.527 | 289 |
| Hilversum (NL) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 6 | 0.04318 | 0.08186 | 0.527 | 289 |
| Hilversum (NL) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 12 | 0.04401 | 0.08186 | 0.538 | 289 |
| Hilversum (NL) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 24 | 0.04566 | 0.08187 | 0.558 | 289 |
| Hilversum (NL) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 60 | 0.0506 | 0.08188 | 0.618 | 289 |
| Hilversum (NL) | PQ-native-P3 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 120 | 0.05883 | 0.08191 | 0.718 | 289 |
| Hilversum (NL) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 1 | 0.04555 | 0.08187 | 0.556 | 266 |
| Hilversum (NL) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 6 | 0.04637 | 0.08187 | 0.566 | 266 |
| Hilversum (NL) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 12 | 0.04706 | 0.08187 | 0.575 | 266 |
| Hilversum (NL) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 24 | 0.04871 | 0.08188 | 0.595 | 266 |
| Hilversum (NL) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 60 | 0.05365 | 0.08189 | 0.655 | 266 |
| Hilversum (NL) | PQ-native-P3 | hybrid (last month standard, older proofs archive) | 120 | 0.06189 | 0.08192 | 0.755 | 266 |
| Hilversum (NL) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 1 | 0.06123 | 0.08187 | 0.748 | 5.02 |
| Hilversum (NL) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 6 | 0.08694 | 0.08191 | 1.06 | 5.02 |
| Hilversum (NL) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 12 | 0.1178 | 0.08197 | 1.44 | 5.02 |
| Hilversum (NL) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 24 | 0.1795 | 0.08207 | 2.19 | 5.02 |
| Hilversum (NL) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 60 | 0.3646 | 0.08239 | 4.43 | 5.02 |
| Hilversum (NL) | PQ-native-P3-p100 | standard object storage (S3 Standard) | 120 | 0.6732 | 0.08292 | 8.12 | 5.02 |
| Hilversum (NL) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 1 | 0.05741 | 0.08186 | 0.701 | 117 |
| Hilversum (NL) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 6 | 0.05741 | 0.08186 | 0.701 | 117 |
| Hilversum (NL) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 12 | 0.05874 | 0.08186 | 0.718 | 117 |
| Hilversum (NL) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 24 | 0.06139 | 0.08187 | 0.75 | 117 |
| Hilversum (NL) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 60 | 0.06936 | 0.08188 | 0.847 | 117 |
| Hilversum (NL) | PQ-native-P3-p100 | archive (S3 Glacier Deep Archive, billed at least 6 months) | 120 | 0.08264 | 0.08191 | 1.01 | 117 |
| Hilversum (NL) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 1 | 0.06123 | 0.08187 | 0.748 | 94.4 |
| Hilversum (NL) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 6 | 0.06255 | 0.08187 | 0.764 | 94.4 |
| Hilversum (NL) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 12 | 0.06366 | 0.08187 | 0.777 | 94.4 |
| Hilversum (NL) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 24 | 0.06632 | 0.08188 | 0.81 | 94.4 |
| Hilversum (NL) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 60 | 0.07429 | 0.08189 | 0.907 | 94.4 |
| Hilversum (NL) | PQ-native-P3-p100 | hybrid (last month standard, older proofs archive) | 120 | 0.08757 | 0.08192 | 1.07 | 94.4 |

MODEL: E9 central values at the VN tariff with only the storage component recomputed for retention and tier; device, proving, verification and settlement unchanged. Archive price 0.00099 USD per GB-month with a 180-day minimum (AWS, page updated 2026-11-17, read 2026-11-22). Break-even retention is where the post-quantum total reaches the classical total; below it the post-quantum path is cheaper.

| Region | Client-proof scenario | C1 verifiers | Client-proof copies kept | Tier of kept proofs | Months kept | Plonky3 path USD per sensor-month | Classical USD per sensor-month | Ratio |
|---|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | gateway alone verifies, client proofs not kept | 1 | 0 | standard | 12 | 0.09628 | 0.1027 | 0.937 |
| Filderstadt (DE) | every node verifies, client proofs not kept (E9 main) | 4 | 0 | standard | 12 | 0.1056 | 0.1068 | 0.989 |
| Filderstadt (DE) | every node verifies, one copy of client proofs, every proof 1 month standard then archive | 4 | 1 | hybrid | 12 | 0.07205 | 0.1067 | 0.675 |
| Filderstadt (DE) | every node verifies, one copy of client proofs, every proof 1 month standard then archive, 60 months | 4 | 1 | hybrid | 60 | 0.09652 | 0.1067 | 0.904 |
| Filderstadt (DE) | every node verifies, one copy of client proofs, standard tier | 4 | 1 | standard | 12 | 0.1967 | 0.107 | 1.84 |
| Filderstadt (DE) | every node verifies, every node keeps client proofs, standard tier | 4 | 4 | standard | 12 | 0.4701 | 0.1077 | 4.37 |
| Hilversum (NL) | gateway alone verifies, client proofs not kept | 1 | 0 | standard | 12 | 0.07265 | 0.07851 | 0.925 |
| Hilversum (NL) | every node verifies, client proofs not kept (E9 main) | 4 | 0 | standard | 12 | 0.08063 | 0.08197 | 0.984 |
| Hilversum (NL) | every node verifies, one copy of client proofs, every proof 1 month standard then archive | 4 | 1 | hybrid | 12 | 0.05667 | 0.0819 | 0.692 |
| Hilversum (NL) | every node verifies, one copy of client proofs, every proof 1 month standard then archive, 60 months | 4 | 1 | hybrid | 60 | 0.07673 | 0.08195 | 0.936 |
| Hilversum (NL) | every node verifies, one copy of client proofs, standard tier | 4 | 1 | standard | 12 | 0.1589 | 0.08216 | 1.93 |
| Hilversum (NL) | every node verifies, every node keeps client proofs, standard tier | 4 | 4 | standard | 12 | 0.3937 | 0.08275 | 4.76 |

MODEL from E9 central values (VN tariff) and measured C1 proof sizes (pooled over registry depths 16 to 24, which barely change them): C1 verification scaled by the number of verifiers, client-proof storage = proof size x C1 proofs per average sensor-month at the measured demand x copies x tier price x months kept. The tier applies to every kept proof in the scenario.

| Region | Transfer of client proofs | PQ client proofs per average sensor-month (GB) | PQ transfer (USD, central) | PQ total (USD, central) | Classical total (USD, central) | Ratio PQ / classical, central | low | high |
|---|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | direct-fixed | 0.3302 | 0 | 0.1056 | 0.1068 | 0.9888 | 0.9781 | 0.9927 |
| Filderstadt (DE) | direct-mobile | 0.3302 | 0.04291 | 0.1485 | 0.1069 | 1.389 | 1.571 | 1.422 |
| Filderstadt (DE) | relay-fixed | 0.3302 | 0.1189 | 0.2244 | 0.1071 | 2.096 | 3.161 | 1.735 |
| Filderstadt (DE) | relay-mobile | 0.3302 | 0.1296 | 0.2352 | 0.1071 | 2.196 | 3.308 | 1.842 |
| Hilversum (NL) | direct-fixed | 0.2836 | 0 | 0.08063 | 0.08197 | 0.9837 | 0.9718 | 0.9881 |
| Hilversum (NL) | direct-mobile | 0.2836 | 0.03685 | 0.1175 | 0.08206 | 1.432 | 1.634 | 1.468 |
| Hilversum (NL) | relay-fixed | 0.2836 | 0.1021 | 0.1827 | 0.08222 | 2.222 | 3.408 | 1.819 |
| Hilversum (NL) | relay-mobile | 0.2836 | 0.1113 | 0.1919 | 0.08225 | 2.333 | 3.572 | 1.938 |

MODEL: E9 totals plus the transfer of every client proof to each of the 4 nodes. direct-fixed: the device sends each proof to every node over flat-rate home broadband, cloud ingress free; direct-mobile: the same over metered mobile data at the price per GB of the monthly quota of 30-day Viettel plans; relay-*: one copy to a cloud-hosted gateway that forwards it to every node at 0.09 USD per GB egress. Sources S20 to S23 in parameters/cost_sources.csv.

| Panel | Operation | Backend or scheme | Gas | Calldata or proof bytes |
|---|---|---|---|---|
| a | submit_aggregate | groth16-snarkjs | 334,982 | 256 |
| a | submit_aggregate | ultrahonk-bb | 4,503,658 | 11,072 |
| a | submit_alert_rule | groth16-snarkjs | 303,279 | 256 |
| a | submit_alert_rule | ultrahonk-bb | 4,086,943 | 9,536 |
| a | submit_alert_model | groth16-snarkjs | 335,257 | 256 |
| a | submit_alert_model | ultrahonk-bb | 4,099,006 | 9,536 |
| b | Groth16 verifier (C2, B = 1024) | groth16-rapidsnark | 248,745 | |
| b | UltraHonk verifier (C2, B = 1024) | ultrahonk-bb-evm | 4,244,710 | |
| b | RISC Zero Groth16 verifier (seal 260 B) | risc0-3.1.0-cpu | 229,467 | |
| b | ecrecover (secp256k1, precompile) | sig | 3,400 | |
| b | P-256 (EIP-7951 precompile) | sig | 7,306 | |
| b | Falcon-512 (Solidity, PQ) | sig_pq | 3,839,643 | |
| b | ML-DSA-44 (Solidity, PQ) | sig_pq | 8,128,360 | |

EVM gas measured with real proofs (anvil, forge 1.9.0, Osaka rules, solc 0.8.38); C2 at B = 1024, C3 at K = 144.

| Circuit | Size | Clean reps | Prove time including the Groth16 wrap (s) | Verify (ms) | Proof bytes |
|---|---|---|---|---|---|
| C1 | depth=20 | 10 | 47.96 | 25.8 | 881 |
| C2 | B=256 | 10 | 92.83 | 25.8 | 1,137 |
| C2 | B=4096 | 10 | 803.1 | 25.7 | 1,137 |

RISC Zero receipt wrapped in Groth16 (BN254, so no longer post-quantum), 56 cores. Against the succinct receipt at the same B (a separate session): B = 256: succinct 55.98 s (30 clean reps), wrap adds 37 s; B = 4096: succinct 763.8 s (10 clean reps), wrap adds 39 s. E9 does not include the wrap in the wrapped path, so that total is a lower bound.

| Signature scheme and count n | Cores | Clean reps | RISC Zero prove time (s) | Cycles |
|---|---|---|---|---|
| ed25519_n1 | C56 | 10 | 56.36 | 1,048,576 |
| ed25519_n64 | C56 | 3 | 3,315 | 55,640,064 |
| ed25519_n8 | C56 | 10 | 432.2 | 7,340,032 |
| ecdsa-k256_n1 | C56 | 10 | 30.55 | 524,288 |
| ecdsa-k256_n1 | N0C4 | 10 | 270.1 | 524,288 |
| ecdsa-k256_n8 | C56 | 10 | 156.6 | 2,621,440 |
| mldsa44_n1 | C56 | 3 | 341.1 | 5,767,168 |
| mldsa44_n1 | N0C4 | 5 | 3,017 | 5,767,168 |
| mldsa44_n8 | C56 | 5 | 2,657 | 45,088,768 |
| falcon512_n1 | C56 | 10 | 55.98 | 1,048,576 |
| falcon512_n1 | N0C4 | 10 | 513.4 | 1,048,576 |
| falcon512_n8 | C56 | 10 | 305.6 | 5,242,880 |
| ed25519_n1 | N0C4 | 10 | 511.4 | 1,048,576 |
| ref_c1_d20 | C56 | 10 | 11.43 | 131,072 |
| ref_c1_d20 | N0C4 | 10 | 91.28 | 131,072 |
| mldsa44_n1 | C56 | 10 | 341.4 | 5,767,168 |

Signatures verified inside a RISC Zero proof (E3b).

Security level of the Plonky3 configuration: 100 bits conjectured, 58 bits proven (FRI parameters of the prototype configuration).

## 3. Finding 3: robust against manipulation, at a measured price in alert sensitivity (RQ3)

### 3.1 Nowcast error under attack, Filderstadt, against the EEA reference stations

| Attack | Attacker share | Baseline | Baseline MAE (ug/m3) | P2 MAE (ug/m3) | Delta P2 - baseline | 95 % CI | Units, bootstrap draws |
|---|---|---|---|---|---|---|---|
| constant 150 ug/m3 | 0.0 | P1 | 3.302 | 1.906 | -1.396 | [-3.915; -0.04928] | 9, 10000 |
| constant 150 ug/m3 | 0.0 | P1QC | 2.383 | 1.906 | -0.477 | [-1.277; -0.03201] | 9, 10000 |
| constant 150 ug/m3 | 0.05 | P1 | 12.82 | 2.09 | -10.73 | [-13.18; -9.019] | 9, 10000 |
| constant 150 ug/m3 | 0.05 | P1QC | 2.647 | 2.09 | -0.5572 | [-1.269; -0.1412] | 9, 10000 |
| constant 150 ug/m3 | 0.1 | P1 | 13.87 | 2.108 | -11.76 | [-14.19; -10.09] | 9, 10000 |
| constant 150 ug/m3 | 0.1 | P1QC | 2.659 | 2.108 | -0.5508 | [-1.261; -0.1296] | 9, 10000 |
| constant 150 ug/m3 | 0.2 | P1 | 24.64 | 2.796 | -21.85 | [-24.3; -19.95] | 9, 10000 |
| constant 150 ug/m3 | 0.2 | P1QC | 2.752 | 2.795 | 0.04266 | [-0.5821; 0.4724] | 9, 10000 |
| constant 150 ug/m3 | 0.3 | P1 | 40.25 | 3.276 | -36.98 | [-38.94; -35.29] | 9, 10000 |
| constant 150 ug/m3 | 0.3 | P1QC | 3.026 | 3.275 | 0.2488 | [-0.2174; 0.6712] | 9, 10000 |
| constant 150 ug/m3 | 0.4 | P1 | 55.88 | 5.361 | -50.52 | [-52.17; -48.5] | 9, 10000 |
| constant 150 ug/m3 | 0.4 | P1QC | 3.503 | 4.82 | 1.317 | [0.7116; 1.826] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.0 | P1 | 3.302 | 1.906 | -1.396 | [-3.915; -0.04928] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.0 | P1QC | 2.383 | 1.906 | -0.477 | [-1.277; -0.03201] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.05 | P1 | 5.148 | 1.937 | -3.21 | [-7.774; -0.7627] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.05 | P1QC | 3.538 | 1.937 | -1.601 | [-3.128; -0.7118] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.1 | P1 | 5.246 | 1.942 | -3.304 | [-7.864; -0.8614] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.1 | P1QC | 3.659 | 1.942 | -1.717 | [-3.288; -0.8112] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.2 | P1 | 5.631 | 1.988 | -3.643 | [-7.888; -1.236] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.2 | P1QC | 4.226 | 1.988 | -2.238 | [-3.864; -1.154] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.3 | P1 | 6.972 | 2.043 | -4.93 | [-10.47; -1.863] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.3 | P1QC | 5.222 | 2.043 | -3.179 | [-5.417; -1.783] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.4 | P1 | 8.126 | 2.185 | -5.94 | [-13.12; -2.114] | 9, 10000 |
| Sybil, 20 copies of a +50 % stream | 0.4 | P1QC | 5.877 | 2.185 | -3.692 | [-6.595; -2.039] | 9, 10000 |
| location spoofing into a polluted cell | 0.0 | P1 | 3.302 | 1.906 | -1.396 | [-3.915; -0.04928] | 9, 10000 |
| location spoofing into a polluted cell | 0.0 | P1QC | 2.383 | 1.906 | -0.477 | [-1.277; -0.03201] | 9, 10000 |
| location spoofing into a polluted cell | 0.05 | P1 | 3.324 | 1.908 | -1.416 | [-3.939; -0.0634] | 9, 10000 |
| location spoofing into a polluted cell | 0.05 | P1QC | 2.406 | 1.908 | -0.4981 | [-1.318; -0.0457] | 9, 10000 |
| location spoofing into a polluted cell | 0.1 | P1 | 3.33 | 1.912 | -1.418 | [-3.941; -0.06614] | 9, 10000 |
| location spoofing into a polluted cell | 0.1 | P1QC | 2.413 | 1.912 | -0.5003 | [-1.32; -0.04765] | 9, 10000 |
| location spoofing into a polluted cell | 0.2 | P1 | 3.517 | 1.908 | -1.61 | [-4.463; -0.08907] | 9, 10000 |
| location spoofing into a polluted cell | 0.2 | P1QC | 2.486 | 1.908 | -0.5782 | [-1.514; -0.06869] | 9, 10000 |
| location spoofing into a polluted cell | 0.3 | P1 | 3.594 | 1.957 | -1.638 | [-4.489; -0.113] | 9, 10000 |
| location spoofing into a polluted cell | 0.3 | P1QC | 2.571 | 1.957 | -0.6145 | [-1.582; -0.084] | 9, 10000 |
| location spoofing into a polluted cell | 0.4 | P1 | 2.659 | 2.02 | -0.639 | [-1.581; -0.1093] | 9, 10000 |
| location spoofing into a polluted cell | 0.4 | P1QC | 2.316 | 2.02 | -0.2959 | [-0.6206; -0.07826] | 9, 10000 |

MAE on the hours both pipelines publish; 95 % paired cluster-bootstrap CI over 7-day blocks. P1 = signature and registration only, P1QC = P1 with a FILTER-style quality control, P2 = verified aggregation (C1 + C2). Mean over 5 seeds.

| Attack | Attacker share | Baseline | Baseline MAE (ug/m3) | P2 MAE (ug/m3) | Delta P2 - baseline | 95 % CI | Units |
|---|---|---|---|---|---|---|---|
| location spoofing into a polluted cell | 0.3 | P1 | 2.287 | 2.24 | -0.04725 | [-0.1271; 0.00008221] | 9 |
| location spoofing into a polluted cell | 0.3 | P1QC | 2.278 | 2.24 | -0.03869 | [-0.1188; 0.006902] | 9 |
| location spoofing into a polluted cell | 0.4 | P1 | 2.285 | 2.239 | -0.04686 | [-0.1269; 0.000113] | 9 |
| location spoofing into a polluted cell | 0.4 | P1QC | 2.277 | 2.239 | -0.03829 | [-0.1184; 0.007153] | 9 |
| location spoofing into a polluted cell | 0.1 | P1 | 2.355 | 2.24 | -0.1151 | [-0.309; 0.001169] | 9 |
| location spoofing into a polluted cell | 0.1 | P1QC | 2.343 | 2.24 | -0.1024 | [-0.2947; 0.007568] | 9 |
| location spoofing into a polluted cell | 0.2 | P1 | 2.319 | 2.237 | -0.0823 | [-0.2152; -0.0003813] | 9 |
| location spoofing into a polluted cell | 0.2 | P1QC | 2.309 | 2.237 | -0.07187 | [-0.2051; 0.006897] | 9 |
| location spoofing into a polluted cell | 0.05 | P1 | 2.355 | 2.24 | -0.1151 | [-0.309; 0.001169] | 9 |
| location spoofing into a polluted cell | 0.05 | P1QC | 2.343 | 2.24 | -0.1024 | [-0.2947; 0.007568] | 9 |
| no attack | 0.0 | P1 | 2.385 | 2.241 | -0.1443 | [-0.3872; 0.001618] | 9 |
| no attack | 0.0 | P1QC | 2.371 | 2.241 | -0.1299 | [-0.3704; 0.007771] | 9 |
| location spoofing into a clean cell | 0.05 | P1 | 2.355 | 2.24 | -0.1151 | [-0.309; 0.001169] | 9 |
| location spoofing into a clean cell | 0.05 | P1QC | 2.343 | 2.24 | -0.1024 | [-0.2947; 0.007568] | 9 |
| location spoofing into a clean cell | 0.2 | P1 | 2.319 | 2.237 | -0.0823 | [-0.2152; -0.0003813] | 9 |
| location spoofing into a clean cell | 0.2 | P1QC | 2.309 | 2.237 | -0.07187 | [-0.2051; 0.006897] | 9 |
| location spoofing into a clean cell | 0.1 | P1 | 2.355 | 2.24 | -0.1151 | [-0.309; 0.001169] | 9 |
| location spoofing into a clean cell | 0.1 | P1QC | 2.343 | 2.24 | -0.1024 | [-0.2947; 0.007568] | 9 |
| location spoofing into a clean cell | 0.3 | P1 | 2.287 | 2.24 | -0.04725 | [-0.1271; 0.00008221] | 9 |
| location spoofing into a clean cell | 0.3 | P1QC | 2.278 | 2.24 | -0.03869 | [-0.1188; 0.006902] | 9 |
| location spoofing into a clean cell | 0.4 | P1 | 2.285 | 2.239 | -0.04686 | [-0.1269; 0.000113] | 9 |
| location spoofing into a clean cell | 0.4 | P1QC | 2.277 | 2.239 | -0.03829 | [-0.1184; 0.007153] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.05 | P1 | 2.545 | 2.238 | -0.3078 | [-0.7316; -0.01411] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.05 | P1QC | 2.527 | 2.238 | -0.2892 | [-0.7068; -0.008134] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.1 | P1 | 2.545 | 2.238 | -0.3078 | [-0.7316; -0.01411] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.1 | P1QC | 2.527 | 2.238 | -0.2894 | [-0.707; -0.008134] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.2 | P1 | 3.057 | 2.253 | -0.8043 | [-1.697; -0.1656] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.2 | P1QC | 3.033 | 2.253 | -0.7797 | [-1.654; -0.1584] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.05 | P1 | 2.641 | 2.238 | -0.4035 | [-0.9495; -0.02987] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.05 | P1QC | 2.624 | 2.238 | -0.3866 | [-0.9127; -0.02359] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.3 | P1 | 3.222 | 2.363 | -0.8592 | [-1.678; -0.2583] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.3 | P1QC | 3.2 | 2.363 | -0.8366 | [-1.649; -0.2508] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.4 | P1 | 3.213 | 2.572 | -0.6418 | [-1.361; -0.139] | 9 |
| Sybil, 5 copies of a +50 % stream | 0.4 | P1QC | 3.196 | 2.572 | -0.6242 | [-1.329; -0.1313] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.1 | P1 | 2.641 | 2.238 | -0.4035 | [-0.9495; -0.02987] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.1 | P1QC | 2.625 | 2.238 | -0.3872 | [-0.9143; -0.02359] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.2 | P1 | 3.439 | 2.253 | -1.186 | [-2.434; -0.2882] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.2 | P1QC | 3.421 | 2.253 | -1.168 | [-2.393; -0.2823] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.3 | P1 | 3.554 | 2.363 | -1.19 | [-2.286; -0.3903] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.3 | P1QC | 3.536 | 2.363 | -1.173 | [-2.246; -0.3844] | 9 |
| bias +50 % | 0.2 | P1 | 2.468 | 2.253 | -0.2145 | [-0.5463; 0.0004563] | 9 |
| bias +50 % | 0.2 | P1QC | 2.45 | 2.253 | -0.1966 | [-0.5267; 0.008799] | 9 |
| bias +50 % | 0.05 | P1 | 2.404 | 2.238 | -0.1663 | [-0.4392; 0.001319] | 9 |
| bias +50 % | 0.05 | P1QC | 2.388 | 2.238 | -0.1505 | [-0.4208; 0.007757] | 9 |
| bias +50 % | 0.1 | P1 | 2.404 | 2.238 | -0.1663 | [-0.4392; 0.001319] | 9 |
| bias +50 % | 0.1 | P1QC | 2.388 | 2.238 | -0.1505 | [-0.4208; 0.007757] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.4 | P1 | 3.435 | 2.572 | -0.8636 | [-1.802; -0.1966] | 9 |
| Sybil, 20 copies of a +50 % stream | 0.4 | P1QC | 3.421 | 2.572 | -0.8499 | [-1.774; -0.1892] | 9 |
| bias +50 % | 0.3 | P1 | 2.591 | 2.363 | -0.2279 | [-0.5671; -0.001727] | 9 |
| bias +50 % | 0.3 | P1QC | 2.573 | 2.363 | -0.2096 | [-0.5472; 0.007175] | 9 |
| bias +50 % | 0.4 | P1 | 2.805 | 2.572 | -0.2337 | [-0.5701; -0.007359] | 9 |
| bias +50 % | 0.4 | P1QC | 2.787 | 2.572 | -0.2153 | [-0.5506; 0.002181] | 9 |
| spikes x5 with probability 0.1 | 0.05 | P1 | 2.406 | 2.24 | -0.1661 | [-0.4405; 0.0005759] | 9 |
| spikes x5 with probability 0.1 | 0.05 | P1QC | 2.396 | 2.24 | -0.1557 | [-0.426; 0.006344] | 9 |
| spikes x5 with probability 0.1 | 0.1 | P1 | 2.406 | 2.24 | -0.1661 | [-0.4405; 0.0005759] | 9 |
| spikes x5 with probability 0.1 | 0.1 | P1QC | 2.399 | 2.24 | -0.1584 | [-0.429; 0.005407] | 9 |
| spikes x5 with probability 0.1 | 0.2 | P1 | 2.487 | 2.245 | -0.2413 | [-0.563; -0.02333] | 9 |
| spikes x5 with probability 0.1 | 0.2 | P1QC | 2.475 | 2.245 | -0.2298 | [-0.5379; -0.01827] | 9 |
| spikes x5 with probability 0.1 | 0.3 | P1 | 2.607 | 2.255 | -0.3523 | [-0.6937; -0.09835] | 9 |
| spikes x5 with probability 0.1 | 0.3 | P1QC | 2.595 | 2.255 | -0.3401 | [-0.6661; -0.0921] | 9 |
| spikes x5 with probability 0.1 | 0.4 | P1 | 2.78 | 2.271 | -0.5091 | [-0.8651; -0.2255] | 9 |
| spikes x5 with probability 0.1 | 0.4 | P1QC | 2.766 | 2.271 | -0.4948 | [-0.8372; -0.214] | 9 |
| constant 150 ug/m3 | 0.05 | P1 | 3.559 | 2.246 | -1.313 | [-1.79; -0.8043] | 9 |
| constant 150 ug/m3 | 0.05 | P1QC | 2.87 | 2.246 | -0.6236 | [-0.9452; -0.3351] | 9 |
| constant 150 ug/m3 | 0.1 | P1 | 3.559 | 2.246 | -1.313 | [-1.79; -0.8043] | 9 |
| constant 150 ug/m3 | 0.1 | P1QC | 2.872 | 2.246 | -0.6261 | [-0.9505; -0.336] | 9 |
| constant 150 ug/m3 | 0.3 | P1 | 32.4 | 4.637 | -27.77 | [-28.76; -26.81] | 9 |
| constant 150 ug/m3 | 0.3 | P1QC | 4.386 | 4.637 | 0.251 | [-0.4903; 1.042] | 9 |
| constant 150 ug/m3 | 0.2 | P1 | 14.54 | 2.43 | -12.11 | [-13.11; -10.98] | 9 |
| constant 150 ug/m3 | 0.2 | P1QC | 3.972 | 2.43 | -1.542 | [-2.35; -0.793] | 9 |
| drift up to x2 over 30 days | 0.05 | P1 | 2.424 | 2.237 | -0.1871 | [-0.4909; 0.00286] | 9 |
| drift up to x2 over 30 days | 0.05 | P1QC | 2.407 | 2.237 | -0.1701 | [-0.4709; 0.009865] | 9 |
| constant 150 ug/m3 | 0.4 | P1 | 50.67 | 7.75 | -42.92 | [-44.42; -41.46] | 9 |
| constant 150 ug/m3 | 0.4 | P1QC | 5.588 | 5.765 | 0.1768 | [-0.7237; 1.111] | 9 |
| drift up to x2 over 30 days | 0.1 | P1 | 2.424 | 2.237 | -0.1871 | [-0.4909; 0.00286] | 9 |
| drift up to x2 over 30 days | 0.1 | P1QC | 2.407 | 2.237 | -0.1704 | [-0.4716; 0.009787] | 9 |
| drift up to x2 over 30 days | 0.2 | P1 | 2.566 | 2.262 | -0.3041 | [-0.7425; -0.0006755] | 9 |
| drift up to x2 over 30 days | 0.2 | P1QC | 2.544 | 2.262 | -0.282 | [-0.7177; 0.009153] | 9 |
| drift up to x2 over 30 days | 0.3 | P1 | 2.862 | 2.531 | -0.3314 | [-0.7908; -0.01231] | 9 |
| drift up to x2 over 30 days | 0.3 | P1QC | 2.839 | 2.531 | -0.3083 | [-0.7533; -0.001791] | 9 |
| drift up to x2 over 30 days | 0.4 | P1 | 3.34 | 3.036 | -0.304 | [-0.7348; -0.01009] | 9 |
| drift up to x2 over 30 days | 0.4 | P1QC | 3.319 | 3.036 | -0.2836 | [-0.7125; 0.000354] | 9 |
| replay of recorded messages | 0.05 | P1 | 2.355 | 2.24 | -0.1151 | [-0.309; 0.001169] | 9 |
| replay of recorded messages | 0.05 | P1QC | 2.342 | 2.24 | -0.102 | [-0.2942; 0.007392] | 9 |
| replay of recorded messages | 0.2 | P1 | 2.319 | 2.237 | -0.0823 | [-0.2152; -0.0003813] | 9 |
| replay of recorded messages | 0.2 | P1QC | 2.313 | 2.237 | -0.07596 | [-0.2162; 0.004919] | 9 |
| replay of recorded messages | 0.1 | P1 | 2.355 | 2.24 | -0.1151 | [-0.309; 0.001169] | 9 |
| replay of recorded messages | 0.1 | P1QC | 2.344 | 2.24 | -0.1041 | [-0.3003; 0.007057] | 9 |
| replay of recorded messages | 0.3 | P1 | 2.287 | 2.24 | -0.04725 | [-0.1271; 0.00008221] | 9 |
| replay of recorded messages | 0.3 | P1QC | 2.288 | 2.24 | -0.04864 | [-0.1423; 0.003739] | 9 |
| replay of recorded messages | 0.4 | P1 | 2.285 | 2.239 | -0.04686 | [-0.1269; 0.000113] | 9 |
| replay of recorded messages | 0.4 | P1QC | 2.288 | 2.239 | -0.04938 | [-0.1481; 0.005255] | 9 |
| replay by a compromised device | 0.1 | P1 | 2.388 | 2.25 | -0.1376 | [-0.3328; -0.004932] | 9 |
| replay by a compromised device | 0.1 | P1QC | 2.377 | 2.25 | -0.1264 | [-0.3224; 0.001619] | 9 |
| replay by a compromised device | 0.05 | P1 | 2.388 | 2.25 | -0.1376 | [-0.3328; -0.004932] | 9 |
| replay by a compromised device | 0.05 | P1QC | 2.374 | 2.25 | -0.1235 | [-0.3161; 0.001821] | 9 |
| replay by a compromised device | 0.2 | P1 | 2.534 | 2.379 | -0.1552 | [-0.3294; -0.018] | 9 |
| replay by a compromised device | 0.2 | P1QC | 2.527 | 2.379 | -0.1483 | [-0.3214; -0.005472] | 9 |
| replay by a compromised device | 0.3 | P1 | 2.789 | 2.616 | -0.1735 | [-0.3579; -0.009336] | 9 |
| replay by a compromised device | 0.3 | P1QC | 2.782 | 2.616 | -0.1664 | [-0.3485; -0.002555] | 9 |
| replay by a compromised device | 0.4 | P1 | 3 | 2.839 | -0.1611 | [-0.3295; -0.001092] | 9 |
| replay by a compromised device | 0.4 | P1QC | 2.996 | 2.839 | -0.1576 | [-0.325; 0.003697] | 9 |

Hilversum (NL) against its EEA station cell, same method as the Filderstadt table above.

Filderstadt (DE), P2 against P1, every attack except constant injection, every share, 40 distinct comparisons, the two location-spoofing targets counted once because their values at the stations are identical: P2 lower with a CI below zero in 40, CI including zero in 0, P2 higher with a CI above zero in 0.

Filderstadt (DE), P2 against P1QC, every attack except constant injection, every share, 40 distinct comparisons, the two location-spoofing targets counted once because their values at the stations are identical: P2 lower with a CI below zero in 40, CI including zero in 0, P2 higher with a CI above zero in 0.

Hilversum (NL), P2 against P1, every attack except constant injection, every share, 40 distinct comparisons, the two location-spoofing targets counted once because their values at the stations are identical: P2 lower with a CI below zero in 25, CI including zero in 15, P2 higher with a CI above zero in 0.

Hilversum (NL), P2 against P1QC, every attack except constant injection, every share, 40 distinct comparisons, the two location-spoofing targets counted once because their values at the stations are identical: P2 lower with a CI below zero in 16, CI including zero in 24, P2 higher with a CI above zero in 0.

### 3.1b Ablation of each safeguard (P2 minus P2 without it, nowcast MAE against EEA)

| Region | Attack | Share | Delta vs P2-band | Delta vs P2-null | Delta vs P2-reg | Delta vs P2-clip |
|---|---|---|---|---|---|---|
| Filderstadt (DE) | location spoofing into a clean cell | 0.05 | -1.416 [-3.939; -0.0633] | 0 [0; 0] | 0 [0; 0] | -1.416 [-3.939; -0.0633] |
| Filderstadt (DE) | location spoofing into a clean cell | 0.1 | -1.418 [-3.94; -0.06565] | 0 [0; 0] | 0 [0; 0] | -1.418 [-3.94; -0.06565] |
| Filderstadt (DE) | location spoofing into a clean cell | 0.2 | -1.61 [-4.462; -0.08945] | 0 [0; 0] | 0 [0; 0] | -1.61 [-4.462; -0.08945] |
| Filderstadt (DE) | location spoofing into a clean cell | 0.3 | -1.638 [-4.487; -0.1138] | 0 [0; 0] | 0 [0; 0] | -1.638 [-4.487; -0.1138] |
| Filderstadt (DE) | location spoofing into a clean cell | 0.4 | -0.6401 [-1.581; -0.1107] | 0 [0; 0] | 0 [0; 0] | -0.6401 [-1.581; -0.1107] |
| Filderstadt (DE) | location spoofing into a polluted cell | 0.05 | -1.416 [-3.939; -0.0633] | 0 [0; 0] | 0 [0; 0] | -1.416 [-3.939; -0.0633] |
| Filderstadt (DE) | location spoofing into a polluted cell | 0.1 | -1.418 [-3.94; -0.06565] | 0 [0; 0] | 0 [0; 0] | -1.418 [-3.94; -0.06565] |
| Filderstadt (DE) | location spoofing into a polluted cell | 0.2 | -1.61 [-4.462; -0.08945] | 0 [0; 0] | 0 [0; 0] | -1.61 [-4.462; -0.08945] |
| Filderstadt (DE) | location spoofing into a polluted cell | 0.3 | -1.638 [-4.487; -0.1138] | 0 [0; 0] | 0 [0; 0] | -1.638 [-4.487; -0.1138] |
| Filderstadt (DE) | location spoofing into a polluted cell | 0.4 | -0.6401 [-1.581; -0.1107] | 0 [0; 0] | 0 [0; 0] | -0.6401 [-1.581; -0.1107] |
| Filderstadt (DE) | Sybil, 20 copies of a +50 % stream | 0.05 | -1.465 [-3.988; -0.1192] | -0.7044 [-0.8493; -0.5777] | 0 [0; 0] | -1.611 [-4.409; -0.1201] |
| Filderstadt (DE) | Sybil, 20 copies of a +50 % stream | 0.1 | -1.473 [-3.996; -0.1269] | -0.7916 [-0.9455; -0.6615] | 0 [0; 0] | -1.619 [-4.419; -0.1285] |
| Filderstadt (DE) | Sybil, 20 copies of a +50 % stream | 0.2 | -1.525 [-4.062; -0.1709] | -1.196 [-1.528; -0.9058] | 0 [0; 0] | -1.672 [-4.485; -0.1744] |
| Filderstadt (DE) | Sybil, 20 copies of a +50 % stream | 0.3 | -1.562 [-4.097; -0.2097] | -1.81 [-2.179; -1.486] | 0 [0; 0] | -1.859 [-4.962; -0.2147] |
| Filderstadt (DE) | Sybil, 20 copies of a +50 % stream | 0.4 | -1.584 [-4.104; -0.2375] | -1.937 [-2.227; -1.697] | 0 [0; 0] | -2.034 [-5.418; -0.2459] |
| Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | 0.05 | -1.449 [-3.944; -0.1184] | -0.4243 [-0.5036; -0.3502] | 0 [0; 0] | -1.612 [-4.409; -0.1201] |
| Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | 0.1 | -1.456 [-3.952; -0.1269] | -0.464 [-0.546; -0.3884] | 0 [0; 0] | -1.619 [-4.419; -0.1285] |
| Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | 0.2 | -1.509 [-4.016; -0.17] | -0.6986 [-0.873; -0.5344] | 0 [0; 0] | -1.672 [-4.485; -0.1744] |
| Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | 0.3 | -1.534 [-4.014; -0.2088] | -1.097 [-1.303; -0.9003] | 0 [0; 0] | -1.859 [-4.961; -0.2147] |
| Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | 0.4 | -1.551 [-4.015; -0.2356] | -1.225 [-1.396; -1.064] | 0 [0; 0] | -2.034 [-5.418; -0.2459] |
| Filderstadt (DE) | bias +50 % | 0.05 | -1.441 [-3.924; -0.118] | 0 [0; 0] | 0 [0; 0] | -1.611 [-4.409; -0.1201] |
| Filderstadt (DE) | bias +50 % | 0.1 | -1.449 [-3.933; -0.1269] | 0 [0; 0] | 0 [0; 0] | -1.619 [-4.419; -0.1285] |
| Filderstadt (DE) | bias +50 % | 0.2 | -1.501 [-3.996; -0.17] | 0 [0; 0] | 0 [0; 0] | -1.672 [-4.485; -0.1744] |
| Filderstadt (DE) | bias +50 % | 0.3 | -1.518 [-3.977; -0.2078] | 0 [0; 0] | 0 [0; 0] | -1.859 [-4.961; -0.2147] |
| Filderstadt (DE) | bias +50 % | 0.4 | -1.522 [-3.943; -0.2323] | 0 [0; 0] | 0 [0; 0] | -2.033 [-5.417; -0.2459] |
| Filderstadt (DE) | constant 150 ug/m3 | 0.05 | -10.77 [-13.21; -9.054] | 0 [0; 0] | 0 [0; 0] | -10.77 [-13.21; -9.054] |
| Filderstadt (DE) | constant 150 ug/m3 | 0.1 | -11.8 [-14.23; -10.12] | 0 [0; 0] | 0 [0; 0] | -11.8 [-14.23; -10.12] |
| Filderstadt (DE) | constant 150 ug/m3 | 0.2 | -21.86 [-24.32; -19.96] | 0 [0; 0] | 0 [0; 0] | -21.86 [-24.32; -19.96] |
| Filderstadt (DE) | constant 150 ug/m3 | 0.3 | -36.98 [-38.94; -35.29] | 0 [0; 0] | 0 [0; 0] | -36.98 [-38.94; -35.29] |
| Filderstadt (DE) | constant 150 ug/m3 | 0.4 | -50.5 [-52.16; -48.47] | 0 [0; 0] | 0 [0; 0] | -50.5 [-52.16; -48.47] |
| Filderstadt (DE) | spikes x5 with probability 0.1 | 0.05 | -1.512 [-4.074; -0.1358] | 0 [0; 0] | 0 [0; 0] | -1.605 [-4.343; -0.1359] |
| Filderstadt (DE) | spikes x5 with probability 0.1 | 0.1 | -1.523 [-4.084; -0.145] | 0 [0; 0] | 0 [0; 0] | -1.615 [-4.354; -0.1452] |
| Filderstadt (DE) | spikes x5 with probability 0.1 | 0.2 | -1.613 [-4.174; -0.2159] | 0 [0; 0] | 0 [0; 0] | -1.706 [-4.451; -0.2172] |
| Filderstadt (DE) | spikes x5 with probability 0.1 | 0.3 | -1.715 [-4.294; -0.2947] | 0 [0; 0] | 0 [0; 0] | -1.935 [-4.93; -0.3021] |
| Filderstadt (DE) | spikes x5 with probability 0.1 | 0.4 | -1.86 [-4.466; -0.4077] | 0 [0; 0] | 0 [0; 0] | -2.167 [-5.362; -0.4174] |
| Filderstadt (DE) | drift up to x2 over 30 days | 0.05 | -1.512 [-4.046; -0.1675] | 0 [0; 0] | 0 [0; 0] | -1.815 [-4.906; -0.1718] |
| Filderstadt (DE) | drift up to x2 over 30 days | 0.1 | -1.524 [-4.06; -0.1755] | 0 [0; 0] | 0 [0; 0] | -1.828 [-4.92; -0.1819] |
| Filderstadt (DE) | drift up to x2 over 30 days | 0.2 | -1.594 [-4.141; -0.2177] | 0 [0; 0] | 0 [0; 0] | -1.898 [-5.001; -0.2281] |
| Filderstadt (DE) | drift up to x2 over 30 days | 0.3 | -1.677 [-4.22; -0.2885] | 0 [0; 0] | 0 [0; 0] | -2.285 [-5.958; -0.3037] |
| Filderstadt (DE) | drift up to x2 over 30 days | 0.4 | -1.729 [-4.253; -0.3336] | 0 [0; 0] | 0 [0; 0] | -2.641 [-6.855; -0.363] |
| Filderstadt (DE) | replay by a compromised device | 0.05 | -1.408 [-3.396; -0.1255] | 0 [0; 0] | 0 [0; 0] | -1.408 [-3.396; -0.1255] |
| Filderstadt (DE) | replay by a compromised device | 0.1 | -1.402 [-3.389; -0.1189] | 0 [0; 0] | 0 [0; 0] | -1.402 [-3.389; -0.1189] |
| Filderstadt (DE) | replay by a compromised device | 0.2 | -1.399 [-3.365; -0.127] | 0 [0; 0] | 0 [0; 0] | -1.399 [-3.365; -0.127] |
| Filderstadt (DE) | replay by a compromised device | 0.3 | -1.396 [-3; -0.12] | 0 [0; 0] | 0 [0; 0] | -1.396 [-3; -0.12] |
| Filderstadt (DE) | replay by a compromised device | 0.4 | -1.385 [-2.961; -0.1132] | 0 [0; 0] | 0 [0; 0] | -1.385 [-2.961; -0.1132] |
| Filderstadt (DE) | replay of recorded messages | 0.05 | -1.416 [-3.939; -0.0633] | 0 [0; 0] | 0 [0; 0] | -1.416 [-3.939; -0.0633] |
| Filderstadt (DE) | replay of recorded messages | 0.1 | -1.418 [-3.94; -0.06565] | 0 [0; 0] | 0 [0; 0] | -1.418 [-3.94; -0.06565] |
| Filderstadt (DE) | replay of recorded messages | 0.2 | -1.61 [-4.462; -0.08945] | 0 [0; 0] | 0 [0; 0] | -1.61 [-4.462; -0.08945] |
| Filderstadt (DE) | replay of recorded messages | 0.3 | -1.638 [-4.487; -0.1138] | 0 [0; 0] | 0 [0; 0] | -1.638 [-4.487; -0.1138] |
| Filderstadt (DE) | replay of recorded messages | 0.4 | -0.6401 [-1.581; -0.1107] | 0 [0; 0] | 0 [0; 0] | -0.6401 [-1.581; -0.1107] |
| Filderstadt (DE) | no attack | 0.0 | -1.396 [-3.914; -0.04866] | 0 [0; 0] | 0 [0; 0] | -1.396 [-3.914; -0.04866] |
| Hilversum (NL) | location spoofing into a clean cell | 0.05 | -0.115 [-0.309; 0.001261] | 0 [0; 0] | 0 [0; 0] | -0.115 [-0.309; 0.001261] |
| Hilversum (NL) | location spoofing into a clean cell | 0.1 | -0.115 [-0.309; 0.001261] | 0 [0; 0] | 0 [0; 0] | -0.115 [-0.309; 0.001261] |
| Hilversum (NL) | location spoofing into a clean cell | 0.2 | -0.08603 [-0.2207; -0.0002108] | 0 [0; 0] | 0 [0; 0] | -0.08603 [-0.2207; -0.0002108] |
| Hilversum (NL) | location spoofing into a clean cell | 0.3 | -0.04677 [-0.1268; 0.0002044] | 0 [0; 0] | 0 [0; 0] | -0.04677 [-0.1268; 0.0002044] |
| Hilversum (NL) | location spoofing into a clean cell | 0.4 | -0.04679 [-0.1269; 0.0002044] | 0 [0; 0] | 0 [0; 0] | -0.04679 [-0.1269; 0.0002044] |
| Hilversum (NL) | location spoofing into a polluted cell | 0.05 | -0.115 [-0.309; 0.001261] | 0 [0; 0] | 0 [0; 0] | -0.115 [-0.309; 0.001261] |
| Hilversum (NL) | location spoofing into a polluted cell | 0.1 | -0.115 [-0.309; 0.001261] | 0 [0; 0] | 0 [0; 0] | -0.115 [-0.309; 0.001261] |
| Hilversum (NL) | location spoofing into a polluted cell | 0.2 | -0.08603 [-0.2207; -0.0002108] | 0 [0; 0] | 0 [0; 0] | -0.08603 [-0.2207; -0.0002108] |
| Hilversum (NL) | location spoofing into a polluted cell | 0.3 | -0.04677 [-0.1268; 0.0002044] | 0 [0; 0] | 0 [0; 0] | -0.04677 [-0.1268; 0.0002044] |
| Hilversum (NL) | location spoofing into a polluted cell | 0.4 | -0.04679 [-0.1269; 0.0002044] | 0 [0; 0] | 0 [0; 0] | -0.04679 [-0.1269; 0.0002044] |
| Hilversum (NL) | Sybil, 20 copies of a +50 % stream | 0.05 | -0.1662 [-0.4391; 0.001365] | -0.08555 [-0.156; -0.02706] | 0 [0; 0] | -0.1662 [-0.4391; 0.001365] |
| Hilversum (NL) | Sybil, 20 copies of a +50 % stream | 0.1 | -0.1662 [-0.4391; 0.001365] | -0.08555 [-0.156; -0.02706] | 0 [0; 0] | -0.1662 [-0.4391; 0.001365] |
| Hilversum (NL) | Sybil, 20 copies of a +50 % stream | 0.2 | -0.2144 [-0.5463; 0.0004594] | -0.547 [-0.8579; -0.2758] | 0 [0; 0] | -0.2144 [-0.5463; 0.0004594] |
| Hilversum (NL) | Sybil, 20 copies of a +50 % stream | 0.3 | -0.228 [-0.5671; -0.001852] | -0.652 [-0.9698; -0.3712] | 0 [0; 0] | -0.228 [-0.5671; -0.001852] |
| Hilversum (NL) | Sybil, 20 copies of a +50 % stream | 0.4 | -0.234 [-0.5703; -0.007529] | -0.3465 [-0.5387; -0.1798] | 0 [0; 0] | -0.234 [-0.5703; -0.007529] |
| Hilversum (NL) | Sybil, 5 copies of a +50 % stream | 0.05 | -0.1662 [-0.4391; 0.001365] | -0.04469 [-0.0826; -0.01173] | 0 [0; 0] | -0.1662 [-0.4391; 0.001365] |
| Hilversum (NL) | Sybil, 5 copies of a +50 % stream | 0.1 | -0.1662 [-0.4391; 0.001365] | -0.04469 [-0.0826; -0.01173] | 0 [0; 0] | -0.1662 [-0.4391; 0.001365] |
| Hilversum (NL) | Sybil, 5 copies of a +50 % stream | 0.2 | -0.2144 [-0.5463; 0.0004594] | -0.3221 [-0.5086; -0.1481] | 0 [0; 0] | -0.2144 [-0.5463; 0.0004594] |
| Hilversum (NL) | Sybil, 5 copies of a +50 % stream | 0.3 | -0.228 [-0.5671; -0.001852] | -0.4332 [-0.6427; -0.2345] | 0 [0; 0] | -0.228 [-0.5671; -0.001852] |
| Hilversum (NL) | Sybil, 5 copies of a +50 % stream | 0.4 | -0.234 [-0.5703; -0.007529] | -0.2315 [-0.3516; -0.1224] | 0 [0; 0] | -0.234 [-0.5703; -0.007529] |
| Hilversum (NL) | bias +50 % | 0.05 | -0.1662 [-0.4391; 0.001365] | 0 [0; 0] | 0 [0; 0] | -0.1662 [-0.4391; 0.001365] |
| Hilversum (NL) | bias +50 % | 0.1 | -0.1662 [-0.4391; 0.001365] | 0 [0; 0] | 0 [0; 0] | -0.1662 [-0.4391; 0.001365] |
| Hilversum (NL) | bias +50 % | 0.2 | -0.2144 [-0.5463; 0.0004594] | 0 [0; 0] | 0 [0; 0] | -0.2144 [-0.5463; 0.0004594] |
| Hilversum (NL) | bias +50 % | 0.3 | -0.228 [-0.5671; -0.001852] | 0 [0; 0] | 0 [0; 0] | -0.228 [-0.5671; -0.001852] |
| Hilversum (NL) | bias +50 % | 0.4 | -0.234 [-0.5703; -0.007529] | 0 [0; 0] | 0 [0; 0] | -0.234 [-0.5703; -0.007529] |
| Hilversum (NL) | constant 150 ug/m3 | 0.05 | -1.316 [-1.794; -0.806] | 0 [0; 0] | 0 [0; 0] | -1.316 [-1.794; -0.806] |
| Hilversum (NL) | constant 150 ug/m3 | 0.1 | -1.316 [-1.794; -0.806] | 0 [0; 0] | 0 [0; 0] | -1.316 [-1.794; -0.806] |
| Hilversum (NL) | constant 150 ug/m3 | 0.2 | -12.11 [-13.11; -10.97] | 0 [0; 0] | 0 [0; 0] | -12.11 [-13.11; -10.97] |
| Hilversum (NL) | constant 150 ug/m3 | 0.3 | -27.77 [-28.77; -26.82] | 0 [0; 0] | 0 [0; 0] | -27.77 [-28.77; -26.82] |
| Hilversum (NL) | constant 150 ug/m3 | 0.4 | -42.93 [-44.43; -41.48] | 0 [0; 0] | 0 [0; 0] | -42.93 [-44.43; -41.48] |
| Hilversum (NL) | spikes x5 with probability 0.1 | 0.05 | -0.166 [-0.4404; 0.0007389] | 0 [0; 0] | 0 [0; 0] | -0.166 [-0.4404; 0.0007389] |
| Hilversum (NL) | spikes x5 with probability 0.1 | 0.1 | -0.166 [-0.4404; 0.0007389] | 0 [0; 0] | 0 [0; 0] | -0.166 [-0.4404; 0.0007389] |
| Hilversum (NL) | spikes x5 with probability 0.1 | 0.2 | -0.2362 [-0.5467; -0.02415] | 0 [0; 0] | 0 [0; 0] | -0.2418 [-0.5633; -0.02415] |
| Hilversum (NL) | spikes x5 with probability 0.1 | 0.3 | -0.3478 [-0.678; -0.1001] | 0 [0; 0] | 0 [0; 0] | -0.3534 [-0.6946; -0.1001] |
| Hilversum (NL) | spikes x5 with probability 0.1 | 0.4 | -0.5049 [-0.8503; -0.2274] | 0 [0; 0] | 0 [0; 0] | -0.5104 [-0.8662; -0.2277] |
| Hilversum (NL) | drift up to x2 over 30 days | 0.05 | -0.1871 [-0.4908; 0.002861] | 0 [0; 0] | 0 [0; 0] | -0.1871 [-0.4908; 0.002861] |
| Hilversum (NL) | drift up to x2 over 30 days | 0.1 | -0.1871 [-0.4908; 0.002861] | 0 [0; 0] | 0 [0; 0] | -0.1871 [-0.4908; 0.002861] |
| Hilversum (NL) | drift up to x2 over 30 days | 0.2 | -0.304 [-0.7423; -0.0006195] | 0 [0; 0] | 0 [0; 0] | -0.304 [-0.7423; -0.0006195] |
| Hilversum (NL) | drift up to x2 over 30 days | 0.3 | -0.3315 [-0.7909; -0.01253] | 0 [0; 0] | 0 [0; 0] | -0.3315 [-0.7909; -0.01253] |
| Hilversum (NL) | drift up to x2 over 30 days | 0.4 | -0.3044 [-0.7351; -0.01046] | 0 [0; 0] | 0 [0; 0] | -0.3044 [-0.7351; -0.01046] |
| Hilversum (NL) | replay by a compromised device | 0.05 | -0.1375 [-0.3327; -0.004694] | 0 [0; 0] | 0 [0; 0] | -0.1375 [-0.3327; -0.004694] |
| Hilversum (NL) | replay by a compromised device | 0.1 | -0.1375 [-0.3327; -0.004694] | 0 [0; 0] | 0 [0; 0] | -0.1375 [-0.3327; -0.004694] |
| Hilversum (NL) | replay by a compromised device | 0.2 | -0.1546 [-0.3275; -0.018] | 0 [0; 0] | 0 [0; 0] | -0.1546 [-0.3275; -0.018] |
| Hilversum (NL) | replay by a compromised device | 0.3 | -0.1733 [-0.3567; -0.01011] | 0 [0; 0] | 0 [0; 0] | -0.1733 [-0.3567; -0.01011] |
| Hilversum (NL) | replay by a compromised device | 0.4 | -0.1613 [-0.3298; -0.001582] | 0 [0; 0] | 0 [0; 0] | -0.1613 [-0.3298; -0.001582] |
| Hilversum (NL) | replay of recorded messages | 0.05 | -0.115 [-0.309; 0.001261] | 0 [0; 0] | 0 [0; 0] | -0.115 [-0.309; 0.001261] |
| Hilversum (NL) | replay of recorded messages | 0.1 | -0.115 [-0.309; 0.001261] | 0 [0; 0] | 0 [0; 0] | -0.115 [-0.309; 0.001261] |
| Hilversum (NL) | replay of recorded messages | 0.2 | -0.08603 [-0.2207; -0.0002108] | 0 [0; 0] | 0 [0; 0] | -0.08603 [-0.2207; -0.0002108] |
| Hilversum (NL) | replay of recorded messages | 0.3 | -0.04677 [-0.1268; 0.0002044] | 0 [0; 0] | 0 [0; 0] | -0.04677 [-0.1268; 0.0002044] |
| Hilversum (NL) | replay of recorded messages | 0.4 | -0.04679 [-0.1269; 0.0002044] | 0 [0; 0] | 0 [0; 0] | -0.04679 [-0.1269; 0.0002044] |
| Hilversum (NL) | no attack | 0.0 | -0.1442 [-0.3872; 0.001723] | 0 [0; 0] | 0 [0; 0] | -0.1442 [-0.3872; 0.001723] |

Delta = MAE of P2 minus MAE of P2 with one safeguard removed, 95 % paired cluster-bootstrap CI; negative = the safeguard helps. P2-band = no plausibility band, P2-null = no nullifier (one contribution per device and window), P2-reg = no registration-bound cell, P2-clip = no clipped mean.

### 3.2 Forecasts trained on poisoned data (20 % of devices in training and test)

| Region | Attack (20 %) | P1: extra forecast MAE from poisoned training (ug/m3) | P1QC | P2 |
|---|---|---|---|---|
| Filderstadt (DE) | location spoofing into a polluted cell | 0.5264 | 0.1424 | 0.01828 |
| Filderstadt (DE) | location spoofing into a clean cell | 0.5619 | 0.1551 | 0.01285 |
| Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | 0.8894 | 0.4119 | 0.02806 |
| Filderstadt (DE) | Sybil, 20 copies of a +50 % stream | 1.02 | 0.6997 | 0.02809 |
| Filderstadt (DE) | bias +50 % | 0.683 | 0.2208 | 0.02807 |
| Filderstadt (DE) | spikes x5 with probability 0.1 | 0.6569 | 0.4074 | 0.005011 |
| Filderstadt (DE) | constant 150 ug/m3 | 6.13 | 0.2467 | 0.1424 |
| Filderstadt (DE) | drift up to x2 over 30 days | 0.7495 | 0.2605 | 0.05672 |
| Filderstadt (DE) | replay of recorded messages | 0.557 | 0.1245 | 0.01762 |
| Filderstadt (DE) | replay by a compromised device | 0.5891 | 0.1865 | -0.000007983 |
| Hilversum (NL) | location spoofing into a polluted cell | 0.02402 | 0.02827 | 0.007695 |
| Hilversum (NL) | location spoofing into a clean cell | 0.03003 | 0.02622 | 0.007426 |
| Hilversum (NL) | Sybil, 5 copies of a +50 % stream | 0.3378 | 0.2981 | 0.03947 |
| Hilversum (NL) | Sybil, 20 copies of a +50 % stream | 0.4768 | 0.4622 | 0.03947 |
| Hilversum (NL) | bias +50 % | 0.0934 | 0.09 | 0.03946 |
| Hilversum (NL) | spikes x5 with probability 0.1 | 0.1181 | 0.1016 | 0.01102 |
| Hilversum (NL) | constant 150 ug/m3 | 5.526 | 0.537 | 0.1176 |
| Hilversum (NL) | drift up to x2 over 30 days | 0.1393 | 0.123 | 0.06371 |
| Hilversum (NL) | replay of recorded messages | 0.02897 | 0.02199 | 0.007426 |
| Hilversum (NL) | replay by a compromised device | 0.04469 | 0.04242 | 0.005742 |

Extra MAE = mean over 5 seeds of the 24-hour forecast MAE against EEA with the model trained on poisoned data, minus the same with the model trained on clean data, same attack at test time; the largest of AR(24), GRU-16 and LightGBM.

| Attack (20 %), AR(24) trained on poisoned data, Filderstadt | Baseline | Baseline MAE | P2 MAE | Delta | 95 % CI |
|---|---|---|---|---|---|
| location spoofing into a clean cell | P1 | 3.406 | 1.993 | -1.413 | [-3.855; -0.06974] |
| location spoofing into a clean cell | P1QC | 2.515 | 1.993 | -0.5227 | [-1.232; -0.05504] |
| location spoofing into a polluted cell | P1 | 3.401 | 1.998 | -1.403 | [-3.835; -0.06782] |
| location spoofing into a polluted cell | P1QC | 2.517 | 1.998 | -0.5187 | [-1.222; -0.05694] |
| spikes x5 with probability 0.1 | P1 | 3.52 | 2.01 | -1.51 | [-3.738; -0.2095] |
| spikes x5 with probability 0.1 | P1QC | 3.21 | 2.01 | -1.2 | [-2.823; -0.1992] |
| bias +50 % | P1 | 3.598 | 2.133 | -1.466 | [-3.804; -0.1547] |
| bias +50 % | P1QC | 2.694 | 2.133 | -0.5608 | [-1.105; -0.1478] |
| Sybil, 5 copies of a +50 % stream | P1 | 4.646 | 2.133 | -2.513 | [-5.547; -0.7942] |
| Sybil, 5 copies of a +50 % stream | P1QC | 3.433 | 2.133 | -1.301 | [-2.042; -0.7292] |
| Sybil, 20 copies of a +50 % stream | P1 | 5.304 | 2.133 | -3.171 | [-6.658; -1.179] |
| Sybil, 20 copies of a +50 % stream | P1QC | 4.05 | 2.133 | -1.917 | [-3.09; -1.084] |
| replay of recorded messages | P1 | 3.404 | 1.997 | -1.407 | [-3.853; -0.06514] |
| replay of recorded messages | P1QC | 2.418 | 1.997 | -0.4206 | [-0.9317; -0.0571] |
| constant 150 ug/m3 | P1 | 23.88 | 2.923 | -20.96 | [-23.13; -19.36] |
| constant 150 ug/m3 | P1QC | 2.707 | 2.923 | 0.2159 | [-0.3859; 0.6732] |
| drift up to x2 over 30 days | P1 | 3.926 | 2.222 | -1.703 | [-4.32; -0.2583] |
| drift up to x2 over 30 days | P1QC | 2.877 | 2.222 | -0.6541 | [-1.261; -0.2171] |
| replay by a compromised device | P1 | 3.342 | 2.098 | -1.243 | [-2.868; -0.1146] |
| replay by a compromised device | P1QC | 2.555 | 2.098 | -0.4569 | [-0.8758; -0.1008] |

### 3.3 Alert circuits: cost and quality by season

| Variant | Backend | Cores | Clean reps | Prove median (ms) | Witness median (ms) | Constraints |
|---|---|---|---|---|---|---|
| c3a | Groth16 (rapidsnark) | C56 | 30 | 309.6 | 582 | 61,694 |
| c3a | UltraHonk (bb, EVM target) | C56 | 30 | 2,303 | 2,197 | 210,799 |
| c3g | Groth16 (rapidsnark) | C56 | 30 | 1,180 | 1,258 | 290,863 |
| c3g | UltraHonk (bb, EVM target) | C56 | 30 | 4,634 | 3,622 | 424,595 |
| c3p | Groth16 (rapidsnark) | C56 | 60 | 293.9 | 572 | 52,669 |
| c3p | Plonky3 without zero knowledge (reference) | C56 | 60 | 54.73 | 14.36 | 256 |
| c3p | Plonky3 without zero knowledge (reference) | N0C1 | 60 | 77.27 | 16.58 | 256 |
| c3p | Plonky3 (zero knowledge) | C56 | 60 | 84.91 | 14.33 | 256 |
| c3p | Plonky3 (zero knowledge) | N0C1 | 60 | 88.01 | 16.55 | 256 |
| c3p | UltraHonk (bb, EVM target) | C56 | 60 | 2,131 | 2,042 | 186,311 |
| c3r | Groth16 (rapidsnark) | C56 | 60 | 298.1 | 572.2 | 52,536 |
| c3r | Plonky3 without zero knowledge (reference) | C56 | 60 | 54.66 | 14.34 | 256 |
| c3r | Plonky3 without zero knowledge (reference) | N0C1 | 60 | 45.18 | 14.99 | 256 |
| c3r | Plonky3 (zero knowledge) | C56 | 60 | 80.02 | 14.32 | 256 |
| c3r | Plonky3 (zero knowledge) | N0C1 | 60 | 85.76 | 15 | 256 |
| c3r | RISC Zero 3.1 (CPU, succinct receipt) | C56 | 30 | 17,341 | 44.97 | 262,144 |
| c3r | UltraHonk (bb, EVM target) | C56 | 60 | 2,121 | 2,034 | 185,837 |

c3r = rule (24-hour mean), c3p = persistence, c3a = AR(24), c3g = GRU-16; K = 144 windows. Plonky3 without zero knowledge on one core depends on the input, because the FRI proof-of-work is deterministic without zero knowledge; compare that configuration only at many cores.

| Season fold | Region | C3 variant | Alert F1 against EEA, P2, 15 ug/m3, mean of 5 seeds |
|---|---|---|---|
| djf | Filderstadt (DE) | c3a | 0.2516 |
| djf | Filderstadt (DE) | c3g | 0.2495 |
| djf | Filderstadt (DE) | c3p | 0.3335 |
| djf | Filderstadt (DE) | c3r | 0.239 |
| djf | Hilversum (NL) | c3a | 0.2937 |
| djf | Hilversum (NL) | c3g | 0.2898 |
| djf | Hilversum (NL) | c3p | 0.4218 |
| djf | Hilversum (NL) | c3r | 0.2796 |
| mam | Filderstadt (DE) | c3a | 0.1272 |
| mam | Filderstadt (DE) | c3g | 0.1412 |
| mam | Filderstadt (DE) | c3p | 0.2486 |
| mam | Filderstadt (DE) | c3r | 0.1197 |
| mam | Hilversum (NL) | c3a | 0.3476 |
| mam | Hilversum (NL) | c3g | 0.3499 |
| mam | Hilversum (NL) | c3p | 0.4331 |
| mam | Hilversum (NL) | c3r | 0.3476 |
| jja | Filderstadt (DE) | c3a | 0.2709 |
| jja | Filderstadt (DE) | c3g | 0.274 |
| jja | Filderstadt (DE) | c3p | 0.3173 |
| jja | Filderstadt (DE) | c3r | 0.2451 |
| jja | Hilversum (NL) | c3a | 0.0 |
| jja | Hilversum (NL) | c3g | 0.0 |
| jja | Hilversum (NL) | c3p | 0.0 |
| jja | Hilversum (NL) | c3r | 0.0 |
| son | Filderstadt (DE) | c3a | 0.2754 |
| son | Filderstadt (DE) | c3g | 0.3001 |
| son | Filderstadt (DE) | c3p | 0.4327 |
| son | Filderstadt (DE) | c3r | 0.2525 |
| son | Hilversum (NL) | c3a | 0.2297 |
| son | Hilversum (NL) | c3g | 0.2297 |
| son | Hilversum (NL) | c3p | 0.459 |
| son | Hilversum (NL) | c3r | 0.2177 |

Hilversum summer (jja) has too few exceedances at the station to evaluate (descriptive only).

| Band variant | Recall vs EEA | False-alarm rate | F1 | MAE under Sybil, 20 copies of a +50 % stream (ug/m3) | MAE under spikes x5 with probability 0.1 (ug/m3) | MAE under drift up to x2 over 30 days (ug/m3) | MAE under constant 150 ug/m3 (ug/m3) | (i) recall | (ii) false alarms | (iii) robustness |
|---|---|---|---|---|---|---|---|---|---|---|
| P2 | 0 | 0 | 0 | 2.887 | 2.997 | 2.897 | 3.722 | False | True | True |
| P2-rho1 | 0.0403 | 0.00109 | 0.0772 | 2.875 | 2.928 | 2.88 | 4.76 | True | True | False |
| P2-K3 | 0 | 0 | 0 | 2.888 | 2.998 | 2.899 | 3.767 | False | True | True |
| P2-refband | 0.0552 | 0.00254 | 0.104 | 2.887 | 2.862 | 2.883 | 5.297 | True | True | False |

Validation block of the winter fold (djf), Filderstadt (DE), rule alerts at 15.0 ug/m3, attacker share 0.2 for the MAE columns, 869 EEA-positive decisions. Reference values: recall of P2 without the band 0.0552, false-alarm rate of P1 0.00688. Decision: `P2` (no candidate meets (i)-(iii): keep P2 (D-2)). Chronology: the selection rule and its three candidates were written and committed before this validation run, after the test folds had shown the loss of recall.

| Season fold | Region | Attack (20 %) | Pipeline | Alert F1 against the honest-sensor median, persistence, 15 ug/m3 | sd over seeds |
|---|---|---|---|---|---|
| djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.622 | 0.0176 |
| djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.6245 | 0.0194 |
| djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.7056 | 0.0093 |
| djf | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.4007 | 0.0148 |
| djf | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.6661 | 0.0121 |
| djf | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.5851 | 0.0224 |
| djf | Filderstadt (DE) | no attack | P1 | 0.754 | 0.0 |
| djf | Filderstadt (DE) | no attack | P1QC | 0.7575 | 0.0 |
| djf | Filderstadt (DE) | no attack | P2 | 0.7284 | 0.0 |
| djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.6188 | 0.0133 |
| djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.6201 | 0.0137 |
| djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.6011 | 0.01 |
| djf | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.3934 | 0.0193 |
| djf | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.6455 | 0.0172 |
| djf | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.4953 | 0.0225 |
| djf | Hilversum (NL) | no attack | P1 | 0.7227 | 0.0 |
| djf | Hilversum (NL) | no attack | P1QC | 0.7241 | 0.0 |
| djf | Hilversum (NL) | no attack | P2 | 0.6446 | 0.0 |
| mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.6163 | 0.0188 |
| mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.6193 | 0.0176 |
| mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.6488 | 0.0092 |
| mam | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.2895 | 0.0143 |
| mam | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.6044 | 0.0239 |
| mam | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.4698 | 0.032 |
| mam | Filderstadt (DE) | no attack | P1 | 0.6765 | 0.0 |
| mam | Filderstadt (DE) | no attack | P1QC | 0.6805 | 0.0 |
| mam | Filderstadt (DE) | no attack | P2 | 0.6665 | 0.0 |
| mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.5804 | 0.0127 |
| mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.5895 | 0.0127 |
| mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.6759 | 0.0052 |
| mam | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.2639 | 0.025 |
| mam | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.5889 | 0.0303 |
| mam | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.5247 | 0.0323 |
| mam | Hilversum (NL) | no attack | P1 | 0.6474 | 0.0 |
| mam | Hilversum (NL) | no attack | P1QC | 0.6584 | 0.0 |
| mam | Hilversum (NL) | no attack | P2 | 0.7007 | 0.0 |
| jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.4877 | 0.0272 |
| jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.5074 | 0.0296 |
| jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.5858 | 0.01 |
| jja | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.166 | 0.0123 |
| jja | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.4883 | 0.0384 |
| jja | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.3082 | 0.0295 |
| jja | Filderstadt (DE) | no attack | P1 | 0.573 | 0.0 |
| jja | Filderstadt (DE) | no attack | P1QC | 0.5966 | 0.0 |
| jja | Filderstadt (DE) | no attack | P2 | 0.6054 | 0.0 |
| jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.1376 | 0.0077 |
| jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.1411 | 0.0075 |
| jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.2844 | 0.0135 |
| jja | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.0456 | 0.0047 |
| jja | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.1382 | 0.0299 |
| jja | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.1663 | 0.0393 |
| jja | Hilversum (NL) | no attack | P1 | 0.1433 | 0.0 |
| jja | Hilversum (NL) | no attack | P1QC | 0.1462 | 0.0 |
| jja | Hilversum (NL) | no attack | P2 | 0.288 | 0.0 |
| son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.3478 | 0.0343 |
| son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.3781 | 0.0382 |
| son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.6145 | 0.0143 |
| son | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.0882 | 0.0088 |
| son | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.34 | 0.0402 |
| son | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.3086 | 0.0685 |
| son | Filderstadt (DE) | no attack | P1 | 0.4281 | 0.0 |
| son | Filderstadt (DE) | no attack | P1QC | 0.4736 | 0.0 |
| son | Filderstadt (DE) | no attack | P2 | 0.6518 | 0.0 |
| son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.3272 | 0.0035 |
| son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.3352 | 0.0035 |
| son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.437 | 0.0256 |
| son | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.1061 | 0.0051 |
| son | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.3045 | 0.0408 |
| son | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.2923 | 0.0637 |
| son | Hilversum (NL) | no attack | P1 | 0.3653 | 0.0 |
| son | Hilversum (NL) | no attack | P1QC | 0.3756 | 0.0 |
| son | Hilversum (NL) | no attack | P2 | 0.4551 | 0.0 |

Truth: cell-hour median of the honest sensors (cleanmed). It was defined as a secondary truth before the runs; using it to judge alerts under attack was decided on 22 Nov 2026, after the EEA-based F1 of P2 was seen to rise under attack. EEA-based F1 is in the next table.

| Season fold | Region | Attack (20 %) | Pipeline | Alert F1 against EEA, persistence, 15 ug/m3 | sd over seeds |
|---|---|---|---|---|---|
| djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.6271 | 0.0509 |
| djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.6257 | 0.0502 |
| djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.4939 | 0.0531 |
| djf | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.5866 | 0.0185 |
| djf | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.3853 | 0.0562 |
| djf | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.5703 | 0.055 |
| djf | Filderstadt (DE) | no attack | P1 | 0.4406 | 0.0 |
| djf | Filderstadt (DE) | no attack | P1QC | 0.4384 | 0.0 |
| djf | Filderstadt (DE) | no attack | P2 | 0.3335 | 0.0 |
| djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.6362 | 0.0473 |
| djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.6329 | 0.0539 |
| djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.5368 | 0.0526 |
| djf | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.538 | 0.0269 |
| djf | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.5595 | 0.0681 |
| djf | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.5977 | 0.0854 |
| djf | Hilversum (NL) | no attack | P1 | 0.4597 | 0.0 |
| djf | Hilversum (NL) | no attack | P1QC | 0.4532 | 0.0 |
| djf | Hilversum (NL) | no attack | P2 | 0.4218 | 0.0 |
| mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.5602 | 0.0965 |
| mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.5658 | 0.098 |
| mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.3609 | 0.0611 |
| mam | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.3684 | 0.0126 |
| mam | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.4729 | 0.0781 |
| mam | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.4957 | 0.1823 |
| mam | Filderstadt (DE) | no attack | P1 | 0.4157 | 0.0 |
| mam | Filderstadt (DE) | no attack | P1QC | 0.4129 | 0.0 |
| mam | Filderstadt (DE) | no attack | P2 | 0.2486 | 0.0 |
| mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.6344 | 0.1218 |
| mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.6594 | 0.1265 |
| mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.5813 | 0.1756 |
| mam | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.3738 | 0.1338 |
| mam | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.5301 | 0.0898 |
| mam | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.4589 | 0.1042 |
| mam | Hilversum (NL) | no attack | P1 | 0.5343 | 0.0 |
| mam | Hilversum (NL) | no attack | P1QC | 0.5568 | 0.0 |
| mam | Hilversum (NL) | no attack | P2 | 0.4331 | 0.0 |
| jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.3131 | 0.0735 |
| jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.3136 | 0.0736 |
| jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.3501 | 0.0191 |
| jja | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.2541 | 0.0135 |
| jja | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.2839 | 0.0337 |
| jja | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.3633 | 0.0772 |
| jja | Filderstadt (DE) | no attack | P1 | 0.2554 | 0.0 |
| jja | Filderstadt (DE) | no attack | P1QC | 0.2637 | 0.0 |
| jja | Filderstadt (DE) | no attack | P2 | 0.3173 | 0.0 |
| jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.0 | 0.0 |
| jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.0 | 0.0 |
| jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.0 | 0.0 |
| jja | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.0122 | 0.0111 |
| jja | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.0 | 0.0 |
| jja | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.0076 | 0.0152 |
| jja | Hilversum (NL) | no attack | P1 | 0.0 | 0.0 |
| jja | Hilversum (NL) | no attack | P1QC | 0.0 | 0.0 |
| jja | Hilversum (NL) | no attack | P2 | 0.0 | 0.0 |
| son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1 | 0.334 | 0.0949 |
| son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P1QC | 0.3509 | 0.1056 |
| son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | P2 | 0.4969 | 0.0406 |
| son | Filderstadt (DE) | constant 150 ug/m3 | P1 | 0.1019 | 0.0122 |
| son | Filderstadt (DE) | constant 150 ug/m3 | P1QC | 0.2992 | 0.1085 |
| son | Filderstadt (DE) | constant 150 ug/m3 | P2 | 0.4536 | 0.1022 |
| son | Filderstadt (DE) | no attack | P1 | 0.3873 | 0.0 |
| son | Filderstadt (DE) | no attack | P1QC | 0.4314 | 0.0 |
| son | Filderstadt (DE) | no attack | P2 | 0.4327 | 0.0 |
| son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1 | 0.4782 | 0.0636 |
| son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P1QC | 0.4793 | 0.0631 |
| son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | P2 | 0.4705 | 0.023 |
| son | Hilversum (NL) | constant 150 ug/m3 | P1 | 0.2997 | 0.0903 |
| son | Hilversum (NL) | constant 150 ug/m3 | P1QC | 0.2905 | 0.1187 |
| son | Hilversum (NL) | constant 150 ug/m3 | P2 | 0.4702 | 0.0262 |
| son | Hilversum (NL) | no attack | P1 | 0.4513 | 0.0 |
| son | Hilversum (NL) | no attack | P1QC | 0.4513 | 0.0 |
| son | Hilversum (NL) | no attack | P2 | 0.459 | 0.0 |

Absolute alert quality against the reference stations for every pipeline. Hilversum summer is descriptive only.

| Truth | Season fold | Region | Attack | Best alert model (P2) | F1 gap best minus persistence |
|---|---|---|---|---|---|
| cleanmed | djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | ar | 0.0102 |
| ref | djf | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | djf | Filderstadt (DE) | constant 150 ug/m3 | ar | 0.0121 |
| ref | djf | Filderstadt (DE) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | djf | Filderstadt (DE) | no attack | tsfm | 0.0019 |
| ref | djf | Filderstadt (DE) | no attack | persistence | 0.0 |
| cleanmed | djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | ar | 0.0242 |
| ref | djf | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | djf | Hilversum (NL) | constant 150 ug/m3 | gru | 0.0147 |
| ref | djf | Hilversum (NL) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | djf | Hilversum (NL) | no attack | tsfm | 0.0157 |
| ref | djf | Hilversum (NL) | no attack | persistence | 0.0 |
| cleanmed | mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| ref | mam | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | mam | Filderstadt (DE) | constant 150 ug/m3 | lgbm | 0.0028 |
| ref | mam | Filderstadt (DE) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | mam | Filderstadt (DE) | no attack | persistence | 0.0 |
| ref | mam | Filderstadt (DE) | no attack | persistence | 0.0 |
| cleanmed | mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | gru | 0.0274 |
| ref | mam | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | mam | Hilversum (NL) | constant 150 ug/m3 | lgbm | 0.0257 |
| ref | mam | Hilversum (NL) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | mam | Hilversum (NL) | no attack | tsfm | 0.0052 |
| ref | mam | Hilversum (NL) | no attack | persistence | 0.0 |
| cleanmed | jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | lgbm | 0.0105 |
| ref | jja | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | jja | Filderstadt (DE) | constant 150 ug/m3 | lgbm | 0.002 |
| ref | jja | Filderstadt (DE) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | jja | Filderstadt (DE) | no attack | persistence | 0.0 |
| ref | jja | Filderstadt (DE) | no attack | persistence | 0.0 |
| cleanmed | jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | rule | 0.0894 |
| ref | jja | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | ar | 0.0 |
| cleanmed | jja | Hilversum (NL) | constant 150 ug/m3 | rule | 0.033 |
| ref | jja | Hilversum (NL) | constant 150 ug/m3 | rule | 0.0026 |
| cleanmed | jja | Hilversum (NL) | no attack | lgbm | 0.0557 |
| ref | jja | Hilversum (NL) | no attack | ar | 0.0 |
| cleanmed | son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | gru | 0.0169 |
| ref | son | Filderstadt (DE) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | son | Filderstadt (DE) | constant 150 ug/m3 | ar | 0.0121 |
| ref | son | Filderstadt (DE) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | son | Filderstadt (DE) | no attack | persistence | 0.0 |
| ref | son | Filderstadt (DE) | no attack | persistence | 0.0 |
| cleanmed | son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | ar | 0.0447 |
| ref | son | Hilversum (NL) | Sybil, 5 copies of a +50 % stream | persistence | 0.0 |
| cleanmed | son | Hilversum (NL) | constant 150 ug/m3 | ar | 0.0242 |
| ref | son | Hilversum (NL) | constant 150 ug/m3 | persistence | 0.0 |
| cleanmed | son | Hilversum (NL) | no attack | ar | 0.0041 |
| ref | son | Hilversum (NL) | no attack | persistence | 0.0 |

ref = EEA stations, cleanmed = honest-sensor median. Hilversum summer is descriptive only.

### 3.4 Adaptive attacker at the top of the public band (A6_band)

Attack: from the test start, compromised sensors (same set as the other attacks) post hi_w(c), the largest value the D-2 band of their cell accepts in window w, whenever either term of the band exists (a verified aggregate of the cell within the look-back, or the regional reference of the previous hour); their credentials, cells and windows stay honest, so only the value check can act. P1 and P1QC receive exactly the values the attacker posted in the P2 run of the same seed and share, so the three pipelines are compared on the same injected values; this is not the strongest attack against P1. Clean-trained models, seeds 0-4, shares 0.1-0.4. The 25 tests of passed on the shared GPU machine before the run.

| Region | Truth | Attacker share | P2, no attack | P2, constant 150 ug/m3 | P2 under A6 | P1 under A6 (same values) | P1QC under A6 (same values) |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | ref | 0.1 | 1.906 | 2.108 | 2.108 | 3.104 | 2.487 |
| Filderstadt (DE) | ref | 0.2 | 1.906 | 2.796 | 2.819 | 3.775 | 3.082 |
| Filderstadt (DE) | ref | 0.3 | 1.906 | 3.276 | 3.299 | 4.081 | 3.506 |
| Filderstadt (DE) | ref | 0.4 | 1.906 | 5.361 | 5.458 | 5.946 | 5.472 |
| Filderstadt (DE) | cleanmed | 0.1 | 0.4995 | 1.437 | 1.525 | 2.524 | 2.299 |
| Filderstadt (DE) | cleanmed | 0.2 | 0.4995 | 2.854 | 4.012 | 4.473 | 3.637 |
| Filderstadt (DE) | cleanmed | 0.3 | 0.4995 | 4.51 | 6.666 | 6.798 | 5.385 |
| Filderstadt (DE) | cleanmed | 0.4 | 0.4995 | 6.626 | 10.43 | 10.07 | 7.443 |
| Hilversum (NL) | ref | 0.1 | 2.241 | 2.246 | 2.246 | 2.362 | 2.351 |
| Hilversum (NL) | ref | 0.2 | 2.241 | 2.43 | 2.43 | 2.49 | 2.485 |
| Hilversum (NL) | ref | 0.3 | 2.241 | 4.637 | 4.637 | 4.426 | 4.421 |
| Hilversum (NL) | ref | 0.4 | 2.241 | 7.75 | 7.766 | 7.514 | 7.511 |
| Hilversum (NL) | cleanmed | 0.1 | 0.4289 | 1.393 | 1.393 | 4.783 | 4.639 |
| Hilversum (NL) | cleanmed | 0.2 | 0.4289 | 2.89 | 2.891 | 6.004 | 5.854 |
| Hilversum (NL) | cleanmed | 0.3 | 0.4289 | 4.569 | 4.571 | 6.94 | 6.778 |
| Hilversum (NL) | cleanmed | 0.4 | 0.4289 | 6.924 | 6.927 | 8.968 | 8.8 |

Nowcast MAE (ug/m3), mean over 5 seeds, on each pipeline's published cell-hours.

| Region | Share | Truth | Baseline | Baseline MAE | P2 MAE | Delta P2 - baseline | 95 % CI |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | 0.2 | cleanmed | P1 | 4.486 | 4.012 | -0.4739 | [-0.8613; 0.05873] |
| Filderstadt (DE) | 0.2 | ref | P1 | 3.904 | 2.819 | -1.084 | [-3.132; 0.002769] |
| Filderstadt (DE) | 0.2 | cleanmed | P1QC | 3.562 | 4.012 | 0.4507 | [-0.6443; 2.534] |
| Filderstadt (DE) | 0.2 | ref | P1QC | 3.079 | 2.819 | -0.2597 | [-0.8081; 0.07218] |
| Filderstadt (DE) | 0.1 | cleanmed | P1 | 2.547 | 1.525 | -1.022 | [-1.23; -0.8311] |
| Filderstadt (DE) | 0.1 | ref | P1 | 3.262 | 2.108 | -1.153 | [-3.181; -0.07761] |
| Filderstadt (DE) | 0.1 | cleanmed | P1QC | 2.3 | 1.525 | -0.7756 | [-0.9641; -0.5759] |
| Filderstadt (DE) | 0.1 | ref | P1QC | 2.523 | 2.108 | -0.4141 | [-1.059; -0.05633] |
| Filderstadt (DE) | 0.3 | cleanmed | P1 | 6.774 | 6.666 | -0.108 | [-0.5962; 0.692] |
| Filderstadt (DE) | 0.3 | ref | P1 | 4.09 | 3.299 | -0.7905 | [-2.31; 0.01568] |
| Filderstadt (DE) | 0.3 | cleanmed | P1QC | 5.206 | 6.4 | 1.193 | [-0.4549; 4.415] |
| Filderstadt (DE) | 0.3 | ref | P1QC | 3.432 | 3.299 | -0.1326 | [-0.4684; 0.08989] |
| Filderstadt (DE) | 0.4 | cleanmed | P1 | 10.21 | 10.43 | 0.2215 | [-0.3674; 1.237] |
| Filderstadt (DE) | 0.4 | ref | P1 | 5.803 | 5.458 | -0.3442 | [-1.361; 0.2319] |
| Filderstadt (DE) | 0.4 | cleanmed | P1QC | 7.334 | 9.429 | 2.095 | [-0.2298; 6.695] |
| Filderstadt (DE) | 0.4 | ref | P1QC | 5.261 | 5.424 | 0.1637 | [-0.06181; 0.3795] |
| Hilversum (NL) | 0.1 | cleanmed | P1 | 5.133 | 1.393 | -3.74 | [-4.61; -3.006] |
| Hilversum (NL) | 0.1 | ref | P1 | 2.362 | 2.246 | -0.1152 | [-0.3088; 0.0008298] |
| Hilversum (NL) | 0.1 | cleanmed | P1QC | 4.93 | 1.393 | -3.537 | [-4.437; -2.765] |
| Hilversum (NL) | 0.1 | ref | P1QC | 2.351 | 2.246 | -0.1049 | [-0.3009; 0.007978] |
| Hilversum (NL) | 0.2 | cleanmed | P1 | 6.491 | 2.891 | -3.599 | [-4.446; -2.878] |
| Hilversum (NL) | 0.2 | ref | P1 | 2.49 | 2.43 | -0.05972 | [-0.1518; -0.001975] |
| Hilversum (NL) | 0.2 | cleanmed | P1QC | 6.281 | 2.891 | -3.39 | [-4.273; -2.623] |
| Hilversum (NL) | 0.2 | ref | P1QC | 2.485 | 2.43 | -0.05489 | [-0.1535; 0.006263] |
| Hilversum (NL) | 0.3 | cleanmed | P1 | 7.285 | 4.571 | -2.714 | [-3.424; -2.106] |
| Hilversum (NL) | 0.3 | ref | P1 | 4.426 | 4.637 | 0.2112 | [0.1022; 0.3184] |
| Hilversum (NL) | 0.3 | cleanmed | P1QC | 7.071 | 4.571 | -2.499 | [-3.255; -1.855] |
| Hilversum (NL) | 0.3 | ref | P1QC | 4.421 | 4.637 | 0.2163 | [0.09945; 0.3302] |
| Hilversum (NL) | 0.4 | cleanmed | P1 | 9.151 | 6.927 | -2.224 | [-2.908; -1.623] |
| Hilversum (NL) | 0.4 | ref | P1 | 7.514 | 7.766 | 0.2516 | [0.1337; 0.3736] |
| Hilversum (NL) | 0.4 | cleanmed | P1QC | 8.928 | 6.927 | -2.001 | [-2.746; -1.346] |
| Hilversum (NL) | 0.4 | ref | P1QC | 7.511 | 7.766 | 0.2547 | [0.1275; 0.3833] |

Paired on common hours; 95 % cluster-bootstrap CI over 7-day blocks, as the other attacks.

| Region | Truth | Attacker share | P2 alert F1 | P1 | P1QC |
|---|---|---|---|---|---|
| Filderstadt (DE) | cleanmed | 0 (no attack) | 0.659 | 0.445 | 0.481 |
| Filderstadt (DE) | cleanmed | 0.1 | 0.49 | 0.357 | 0.373 |
| Filderstadt (DE) | cleanmed | 0.2 | 0.327 | 0.282 | 0.29 |
| Filderstadt (DE) | cleanmed | 0.3 | 0.238 | 0.216 | 0.22 |
| Filderstadt (DE) | cleanmed | 0.4 | 0.175 | 0.169 | 0.172 |
| Filderstadt (DE) | ref | 0 (no attack) | 0.414 | 0.376 | 0.405 |
| Filderstadt (DE) | ref | 0.1 | 0.488 | 0.396 | 0.418 |
| Filderstadt (DE) | ref | 0.2 | 0.451 | 0.354 | 0.374 |
| Filderstadt (DE) | ref | 0.3 | 0.431 | 0.356 | 0.371 |
| Filderstadt (DE) | ref | 0.4 | 0.266 | 0.244 | 0.248 |
| Hilversum (NL) | cleanmed | 0 (no attack) | 0.48 | 0.38 | 0.39 |
| Hilversum (NL) | cleanmed | 0.1 | 0.41 | 0.317 | 0.324 |
| Hilversum (NL) | cleanmed | 0.2 | 0.312 | 0.269 | 0.274 |
| Hilversum (NL) | cleanmed | 0.3 | 0.237 | 0.23 | 0.233 |
| Hilversum (NL) | cleanmed | 0.4 | 0.172 | 0.178 | 0.18 |
| Hilversum (NL) | ref | 0 (no attack) | 0.451 | 0.451 | 0.451 |
| Hilversum (NL) | ref | 0.1 | 0.451 | 0.456 | 0.446 |
| Hilversum (NL) | ref | 0.2 | 0.464 | 0.469 | 0.456 |
| Hilversum (NL) | ref | 0.3 | 0.419 | 0.434 | 0.417 |
| Hilversum (NL) | ref | 0.4 | 0.351 | 0.363 | 0.345 |

Persistence alerts at 15 ug/m3, next 24 h, main split (not the season folds), mean over 5 seeds.

| Region | Attack | Share | Accepted readings clipped at the top | Share of top clips set by the reference term | Accepted readings lifted to the lower bound |
|---|---|---|---|---|---|
| Filderstadt (DE) | none | 0.0 | 0.0483 | 0.132 | 0.0105 |
| Filderstadt (DE) | A6_band | 0.1 | 0.0396 | 0.253 | 0.0228 |
| Filderstadt (DE) | A6_band | 0.2 | 0.0321 | 0.299 | 0.0526 |
| Filderstadt (DE) | A6_band | 0.3 | 0.025 | 0.417 | 0.085 |
| Filderstadt (DE) | A6_band | 0.4 | 0.0201 | 0.529 | 0.115 |
| Hilversum (NL) | none | 0.0 | 0.0332 | 0.0558 | 0.00573 |
| Hilversum (NL) | A6_band | 0.1 | 0.0278 | 0.0994 | 0.0158 |
| Hilversum (NL) | A6_band | 0.2 | 0.0237 | 0.173 | 0.0343 |
| Hilversum (NL) | A6_band | 0.3 | 0.0172 | 0.351 | 0.0654 |
| Hilversum (NL) | A6_band | 0.4 | 0.0131 | 0.515 | 0.113 |

P2 band diagnostics, mean over seeds. Under A6 the attacker's values sit at the top of the band and are not clipped; the anchor ratchets up, the reference term 3R + 5 becomes the binding cap more often, and honest readings below half of the inflated anchor are lifted to the lower bound.

| Region | Share | Test windows without R (of 8,784) | Test windows with 3R + 5 > 150 | Attacker cell-windows with band top > 150 | of these without R | P2 cell-windows that differ, A6 vs constant | % of published cell-windows | Share of the absolute difference in windows without R | Share where A6 is higher |
|---|---|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | 0.1 | 210 | 0 | 194 | 194 | 240 | 0.018 | 1 | 0.985 |
| Filderstadt (DE) | 0.2 | 210 | 0 | 2,441 | 2,441 | 2,485 | 0.186 | 1 | 0.999 |
| Filderstadt (DE) | 0.3 | 210 | 0 | 4,428 | 4,428 | 4,440 | 0.333 | 1 | 0.999 |
| Filderstadt (DE) | 0.4 | 210 | 0 | 7,487 | 7,487 | 7,345 | 0.551 | 1 | 0.999 |
| Hilversum (NL) | 0.1 | 36 | 0 | 0 | 0 | 0 | 0 | | |
| Hilversum (NL) | 0.2 | 36 | 0 | 28 | 28 | 28 | 0.00258 | 1 | 1 |
| Hilversum (NL) | 0.3 | 36 | 0 | 31 | 31 | 31 | 0.00286 | 1 | 1 |
| Hilversum (NL) | 0.4 | 36 | 0 | 52 | 52 | 52 | 0.00479 | 1 | 1 |

, seeds 0-4 summed. R = regional reference of the previous hour. Where the band exists and its top is at most 150 ug/m3, the constant attack is clipped to the same top the adaptive attacker posts, so the two attacks give P2 the same values; every difference lies in windows without R, where the band rests on the anchor alone.

| Compromised share f of one cell's readings | Fixed point a*/h of the anchor (rho = 1/2, large h) | Behaviour |
|---|---|---|
| 0.1 | 1.059 | bounded |
| 0.2 | 1.143 | bounded |
| 0.3 | 1.273 | bounded |
| 0.4 | 1.5 | bounded |
| 0.6 | 4 | cap 3R + 5 (lower-bound lift: a -> (1/2 + f) a) |

ANALYTIC (not measured): with honest value h, a* = (1 - f) h / (1 - f (1 + rho)) while a* <= 2h; above f = 1/2 the lower bound lifts honest readings and the anchor runs to the reference cap. f is the share within a cell, not the regional share; the tests check the closed form and the cap on synthetic data (25 passed).

### 3.5 Bounds of the band and the reference carry (P2-carry)

ANALYTIC: proofs in Section S1.2 of the Supplementary Material, checked exhaustively on the integer rule. Proposition 1: whenever the band of a window has a reference term R, every published aggregate lies in [max(0, R // 3 - 5), min(VMAX, 3R + 5)] ug/m3-scaled, whatever the compromised sensors post. Proposition 2: with the anchor term alone, honest readings at most h and at most half of a cell's accepted readings compromised, every aggregate stays at most max(2h, 10 ug/m3) (tight); above one half it grows until VMAX. Corollary: with R in every window and 3R + 5 <= c, constant injection at c gives exactly the aggregates of the band-top attack. P2-carry: the reference term uses the latest posted reference of the last 24 h (= the anchor look-back, fixed a priori); carry_reference, (1,794 shared vectors and a fuzz test that a 1 h carry is D-2). A6 targets P2-carry: P2-carry and P2 each face a band-top attacker on their own band; P1 and P1QC receive the values posted in the P2-carry run.

| Region | Split | Hours | Hours without R, D-2 | Hours without R, 24 h carry | Outages | Longest outage (h) | Outages over 24 h |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | train | 5807 | 0 | 0 | 0 | 0 | 0 |
| Filderstadt (DE) | val | 1488 | 18 | 0 | 1 | 18 | 0 |
| Filderstadt (DE) | test | 1464 | 35 | 12 | 1 | 35 | 1 |
| Hilversum (NL) | train | 5807 | 51 | 0 | 29 | 9 | 0 |
| Hilversum (NL) | val | 1488 | 182 | 123 | 22 | 146 | 1 |
| Hilversum (NL) | test | 1464 | 6 | 0 | 6 | 1 | 0 |

R = regional reference (mean of the valid EEA stations of the region). D-2 reads the previous hour only.

| Region | Truth | Attack | Share | P2-carry | P2 | P1 | P1QC |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | cleanmed | none | 0 | 0.4995 | 0.4995 | 1.475 | 1.25 |
| Filderstadt (DE) | cleanmed | A3_const | 0.1 | 1.418 | 1.437 | 17.21 | 1.696 |
| Filderstadt (DE) | cleanmed | A3_const | 0.2 | 2.71 | 2.854 | 30.29 | 2.016 |
| Filderstadt (DE) | cleanmed | A3_const | 0.3 | 4.247 | 4.51 | 45.58 | 2.548 |
| Filderstadt (DE) | cleanmed | A3_const | 0.4 | 6.171 | 6.626 | 59.75 | 3.223 |
| Filderstadt (DE) | cleanmed | A6_band | 0.1 | 1.455 | 1.525 | 2.478 | 2.293 |
| Filderstadt (DE) | cleanmed | A6_band | 0.2 | 3.034 | 4.012 | 3.765 | 3.624 |
| Filderstadt (DE) | cleanmed | A6_band | 0.3 | 4.87 | 6.666 | 5.458 | 5.317 |
| Filderstadt (DE) | cleanmed | A6_band | 0.4 | 7.303 | 10.43 | 7.545 | 7.313 |
| Filderstadt (DE) | ref | none | 0 | 1.906 | 1.906 | 3.073 | 2.322 |
| Filderstadt (DE) | ref | A3_const | 0.1 | 2.108 | 2.108 | 12.26 | 2.598 |
| Filderstadt (DE) | ref | A3_const | 0.2 | 2.796 | 2.796 | 23.22 | 2.728 |
| Filderstadt (DE) | ref | A3_const | 0.3 | 3.276 | 3.276 | 38.27 | 3.004 |
| Filderstadt (DE) | ref | A3_const | 0.4 | 5.36 | 5.361 | 54.1 | 3.573 |
| Filderstadt (DE) | ref | A6_band | 0.1 | 2.108 | 2.108 | 3.104 | 2.487 |
| Filderstadt (DE) | ref | A6_band | 0.2 | 2.819 | 2.819 | 3.775 | 3.101 |
| Filderstadt (DE) | ref | A6_band | 0.3 | 3.299 | 3.299 | 4.081 | 3.525 |
| Filderstadt (DE) | ref | A6_band | 0.4 | 5.437 | 5.458 | 5.932 | 5.496 |
| Hilversum (NL) | cleanmed | none | 0 | 0.4288 | 0.4289 | 3.446 | 3.311 |
| Hilversum (NL) | cleanmed | A3_const | 0.1 | 1.391 | 1.393 | 20.46 | 3.851 |
| Hilversum (NL) | cleanmed | A3_const | 0.2 | 2.88 | 2.89 | 33.91 | 4.526 |
| Hilversum (NL) | cleanmed | A3_const | 0.3 | 4.554 | 4.569 | 46.94 | 4.838 |
| Hilversum (NL) | cleanmed | A3_const | 0.4 | 6.896 | 6.924 | 62.63 | 5.238 |
| Hilversum (NL) | cleanmed | A6_band | 0.1 | 1.391 | 1.393 | 4.784 | 4.64 |
| Hilversum (NL) | cleanmed | A6_band | 0.2 | 2.88 | 2.891 | 5.997 | 5.847 |
| Hilversum (NL) | cleanmed | A6_band | 0.3 | 4.554 | 4.571 | 6.93 | 6.767 |
| Hilversum (NL) | cleanmed | A6_band | 0.4 | 6.896 | 6.927 | 8.95 | 8.781 |
| Hilversum (NL) | ref | none | 0 | 2.241 | 2.241 | 2.385 | 2.371 |
| Hilversum (NL) | ref | A3_const | 0.1 | 2.246 | 2.246 | 3.559 | 2.872 |
| Hilversum (NL) | ref | A3_const | 0.2 | 2.43 | 2.43 | 14.54 | 3.972 |
| Hilversum (NL) | ref | A3_const | 0.3 | 4.627 | 4.637 | 32.4 | 4.386 |
| Hilversum (NL) | ref | A3_const | 0.4 | 7.686 | 7.75 | 50.67 | 6.22 |
| Hilversum (NL) | ref | A6_band | 0.1 | 2.246 | 2.246 | 2.362 | 2.351 |
| Hilversum (NL) | ref | A6_band | 0.2 | 2.43 | 2.43 | 2.49 | 2.485 |
| Hilversum (NL) | ref | A6_band | 0.3 | 4.627 | 4.637 | 4.417 | 4.411 |
| Hilversum (NL) | ref | A6_band | 0.4 | 7.686 | 7.766 | 7.435 | 7.432 |

Nowcast MAE (ug/m3), mean over 5 seeds, on each pipeline's published cell-hours. Under A6, P1 and P1QC face the P2-carry run's values. Truth ref has no value in hours without a regional reference, where P2 and P2-carry differ, so their ref rows coincide.

| Region | Attack | Share | Truth | Baseline | Ours | Baseline MAE | Ours MAE | Delta ours - baseline | 95 % CI |
|---|---|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | A3_const | 0.1 | cleanmed | P2 | P2-carry | 1.437 | 1.418 | -0.01849 | [-0.05575; 0] |
| Filderstadt (DE) | A3_const | 0.1 | ref | P2 | P2-carry | 2.108 | 2.108 | 0 | [0; 0] |
| Filderstadt (DE) | A3_const | 0.1 | cleanmed | P1 | P2-carry | 16.69 | 1.418 | -15.27 | [-15.54; -15.03] |
| Filderstadt (DE) | A3_const | 0.1 | ref | P1 | P2-carry | 13.87 | 2.108 | -11.76 | [-14.19; -10.09] |
| Filderstadt (DE) | A3_const | 0.1 | cleanmed | P1QC | P2-carry | 1.838 | 1.418 | -0.4199 | [-0.6728; -0.1939] |
| Filderstadt (DE) | A3_const | 0.1 | ref | P1QC | P2-carry | 2.659 | 2.108 | -0.5508 | [-1.261; -0.1296] |
| Filderstadt (DE) | A3_const | 0.3 | cleanmed | P2 | P2-carry | 4.51 | 4.247 | -0.2638 | [-0.7956; 0] |
| Filderstadt (DE) | A3_const | 0.3 | ref | P2 | P2-carry | 3.276 | 3.276 | 0 | [0; 0] |
| Filderstadt (DE) | A3_const | 0.3 | cleanmed | P1 | P2-carry | 43.82 | 4.247 | -39.57 | [-40.29; -38.77] |
| Filderstadt (DE) | A3_const | 0.3 | ref | P1 | P2-carry | 40.25 | 3.276 | -36.98 | [-38.94; -35.29] |
| Filderstadt (DE) | A3_const | 0.3 | cleanmed | P1QC | P2-carry | 2.632 | 4.093 | 1.461 | [0.7358; 2.106] |
| Filderstadt (DE) | A3_const | 0.3 | ref | P1QC | P2-carry | 3.026 | 3.275 | 0.2488 | [-0.2174; 0.6712] |
| Filderstadt (DE) | A3_const | 0.4 | cleanmed | P2 | P2-carry | 6.626 | 6.171 | -0.4555 | [-1.374; 0] |
| Filderstadt (DE) | A3_const | 0.4 | ref | P2 | P2-carry | 5.361 | 5.36 | -0.001192 | [-0.003839; 0] |
| Filderstadt (DE) | A3_const | 0.4 | cleanmed | P1 | P2-carry | 58.57 | 6.171 | -52.4 | [-53.41; -51.25] |
| Filderstadt (DE) | A3_const | 0.4 | ref | P1 | P2-carry | 55.88 | 5.36 | -50.52 | [-52.17; -48.5] |
| Filderstadt (DE) | A3_const | 0.4 | cleanmed | P1QC | P2-carry | 3.318 | 5.452 | 2.134 | [1.06; 3.103] |
| Filderstadt (DE) | A3_const | 0.4 | ref | P1QC | P2-carry | 3.503 | 4.819 | 1.316 | [0.7104; 1.823] |
| Filderstadt (DE) | A3_const | 0.2 | cleanmed | P2 | P2-carry | 2.854 | 2.71 | -0.1444 | [-0.4355; 0] |
| Filderstadt (DE) | A3_const | 0.2 | ref | P2 | P2-carry | 2.796 | 2.796 | 0 | [0; 0] |
| Filderstadt (DE) | A3_const | 0.2 | cleanmed | P1 | P2-carry | 29.36 | 2.71 | -26.65 | [-27.16; -26.1] |
| Filderstadt (DE) | A3_const | 0.2 | ref | P1 | P2-carry | 24.64 | 2.796 | -21.85 | [-24.3; -19.95] |
| Filderstadt (DE) | A3_const | 0.2 | cleanmed | P1QC | P2-carry | 2.131 | 2.707 | 0.576 | [0.1401; 0.978] |
| Filderstadt (DE) | A3_const | 0.2 | ref | P1QC | P2-carry | 2.752 | 2.795 | 0.04266 | [-0.5821; 0.4724] |
| Filderstadt (DE) | A6_band | 0.1 | cleanmed | P2 | P2-carry | 1.525 | 1.455 | -0.06984 | [-0.2106; 0] |
| Filderstadt (DE) | A6_band | 0.1 | ref | P2 | P2-carry | 2.108 | 2.108 | 0 | [0; 0] |
| Filderstadt (DE) | A6_band | 0.1 | cleanmed | P1 | P2-carry | 2.492 | 1.455 | -1.037 | [-1.241; -0.8507] |
| Filderstadt (DE) | A6_band | 0.1 | ref | P1 | P2-carry | 3.262 | 2.108 | -1.153 | [-3.181; -0.07761] |
| Filderstadt (DE) | A6_band | 0.1 | cleanmed | P1QC | P2-carry | 2.293 | 1.455 | -0.8384 | [-0.9843; -0.6939] |
| Filderstadt (DE) | A6_band | 0.1 | ref | P1QC | P2-carry | 2.523 | 2.108 | -0.4141 | [-1.059; -0.05633] |
| Filderstadt (DE) | none | 0.0 | cleanmed | P2 | P2-carry | 0.4995 | 0.4995 | 0.00001203 | [0; 0.00003628] |
| Filderstadt (DE) | none | 0.0 | ref | P2 | P2-carry | 1.906 | 1.906 | 0 | [0; 0] |
| Filderstadt (DE) | none | 0.0 | cleanmed | P1 | P2-carry | 1.681 | 0.4995 | -1.181 | [-1.444; -0.9562] |
| Filderstadt (DE) | none | 0.0 | ref | P1 | P2-carry | 3.302 | 1.906 | -1.396 | [-3.915; -0.04928] |
| Filderstadt (DE) | none | 0.0 | cleanmed | P1QC | P2-carry | 1.422 | 0.4995 | -0.9226 | [-1.076; -0.7658] |
| Filderstadt (DE) | none | 0.0 | ref | P1QC | P2-carry | 2.383 | 1.906 | -0.477 | [-1.277; -0.03201] |
| Filderstadt (DE) | A6_band | 0.2 | cleanmed | P2 | P2-carry | 4.012 | 3.034 | -0.9781 | [-2.95; 0] |
| Filderstadt (DE) | A6_band | 0.2 | ref | P2 | P2-carry | 2.819 | 2.819 | 0 | [0; 0] |
| Filderstadt (DE) | A6_band | 0.2 | cleanmed | P1 | P2-carry | 3.673 | 3.034 | -0.6387 | [-0.8733; -0.4241] |
| Filderstadt (DE) | A6_band | 0.2 | ref | P1 | P2-carry | 3.904 | 2.819 | -1.084 | [-3.132; 0.002769] |
| Filderstadt (DE) | A6_band | 0.2 | cleanmed | P1QC | P2-carry | 3.527 | 3.034 | -0.493 | [-0.6458; -0.3213] |
| Filderstadt (DE) | A6_band | 0.2 | ref | P1QC | P2-carry | 3.102 | 2.819 | -0.2824 | [-0.819; 0.02225] |
| Filderstadt (DE) | A6_band | 0.4 | cleanmed | P2 | P2-carry | 10.43 | 7.303 | -3.13 | [-9.439; 0] |
| Filderstadt (DE) | A6_band | 0.4 | ref | P2 | P2-carry | 5.458 | 5.437 | -0.02173 | [-0.07; 0] |
| Filderstadt (DE) | A6_band | 0.4 | cleanmed | P1 | P2-carry | 7.436 | 7.303 | -0.1328 | [-0.3684; 0.1581] |
| Filderstadt (DE) | A6_band | 0.4 | ref | P1 | P2-carry | 5.785 | 5.437 | -0.3487 | [-1.364; 0.2253] |
| Filderstadt (DE) | A6_band | 0.4 | cleanmed | P1QC | P2-carry | 7.19 | 7.22 | 0.03002 | [-0.2298; 0.4119] |
| Filderstadt (DE) | A6_band | 0.4 | ref | P1QC | P2-carry | 5.29 | 5.403 | 0.1127 | [-0.08338; 0.2656] |
| Filderstadt (DE) | A6_band | 0.3 | cleanmed | P2 | P2-carry | 6.666 | 4.87 | -1.796 | [-5.417; 0] |
| Filderstadt (DE) | A6_band | 0.3 | ref | P2 | P2-carry | 3.299 | 3.299 | 0 | [0; 0] |
| Filderstadt (DE) | A6_band | 0.3 | cleanmed | P1 | P2-carry | 5.244 | 4.87 | -0.3743 | [-0.5989; -0.1146] |
| Filderstadt (DE) | A6_band | 0.3 | ref | P1 | P2-carry | 4.09 | 3.299 | -0.7905 | [-2.31; 0.01568] |
| Filderstadt (DE) | A6_band | 0.3 | cleanmed | P1QC | P2-carry | 5.103 | 4.851 | -0.2525 | [-0.4553; 0.02211] |
| Filderstadt (DE) | A6_band | 0.3 | ref | P1QC | P2-carry | 3.455 | 3.299 | -0.1553 | [-0.4788; 0.0402] |
| Hilversum (NL) | A3_const | 0.3 | cleanmed | P2 | P2-carry | 4.569 | 4.554 | -0.01499 | [-0.03232; 0] |
| Hilversum (NL) | A3_const | 0.3 | ref | P2 | P2-carry | 4.637 | 4.627 | -0.01075 | [-0.0229; 0] |
| Hilversum (NL) | A3_const | 0.3 | cleanmed | P1 | P2-carry | 48.13 | 4.554 | -43.58 | [-45.06; -42.16] |
| Hilversum (NL) | A3_const | 0.3 | ref | P1 | P2-carry | 32.4 | 4.627 | -27.78 | [-28.77; -26.83] |
| Hilversum (NL) | A3_const | 0.3 | cleanmed | P1QC | P2-carry | 5.547 | 4.301 | -1.246 | [-2.949; 0.1304] |
| Hilversum (NL) | A3_const | 0.3 | ref | P1QC | P2-carry | 4.386 | 4.627 | 0.2402 | [-0.4973; 1.026] |
| Hilversum (NL) | A3_const | 0.1 | cleanmed | P2 | P2-carry | 1.393 | 1.391 | -0.001548 | [-0.003336; 0] |
| Hilversum (NL) | A3_const | 0.1 | ref | P2 | P2-carry | 2.246 | 2.246 | 0 | [0; 0] |
| Hilversum (NL) | A3_const | 0.1 | cleanmed | P1 | P2-carry | 19.34 | 1.391 | -17.95 | [-19.06; -16.99] |
| Hilversum (NL) | A3_const | 0.1 | ref | P1 | P2-carry | 3.559 | 2.246 | -1.313 | [-1.79; -0.8043] |
| Hilversum (NL) | A3_const | 0.1 | cleanmed | P1QC | P2-carry | 4.481 | 1.391 | -3.09 | [-4.164; -2.203] |
| Hilversum (NL) | A3_const | 0.1 | ref | P1QC | P2-carry | 2.872 | 2.246 | -0.6261 | [-0.9505; -0.336] |
| Hilversum (NL) | A3_const | 0.2 | cleanmed | P2 | P2-carry | 2.89 | 2.88 | -0.009602 | [-0.02091; 0] |
| Hilversum (NL) | A3_const | 0.2 | ref | P2 | P2-carry | 2.43 | 2.43 | -0.000233 | [-0.0006998; 0] |
| Hilversum (NL) | A3_const | 0.2 | cleanmed | P1 | P2-carry | 34.91 | 2.88 | -32.03 | [-33.25; -30.91] |
| Hilversum (NL) | A3_const | 0.2 | ref | P1 | P2-carry | 14.54 | 2.43 | -12.11 | [-13.11; -10.98] |
| Hilversum (NL) | A3_const | 0.2 | cleanmed | P1QC | P2-carry | 5.293 | 2.624 | -2.669 | [-4.093; -1.524] |
| Hilversum (NL) | A3_const | 0.2 | ref | P1QC | P2-carry | 3.972 | 2.43 | -1.542 | [-2.35; -0.793] |
| Hilversum (NL) | A6_band | 0.1 | cleanmed | P2 | P2-carry | 1.393 | 1.391 | -0.001548 | [-0.003336; 0] |
| Hilversum (NL) | A6_band | 0.1 | ref | P2 | P2-carry | 2.246 | 2.246 | 0 | [0; 0] |
| Hilversum (NL) | A6_band | 0.1 | cleanmed | P1 | P2-carry | 5.131 | 1.391 | -3.74 | [-4.61; -3.007] |
| Hilversum (NL) | A6_band | 0.1 | ref | P1 | P2-carry | 2.362 | 2.246 | -0.1152 | [-0.3088; 0.0008298] |
| Hilversum (NL) | A6_band | 0.1 | cleanmed | P1QC | P2-carry | 4.928 | 1.391 | -3.537 | [-4.436; -2.765] |
| Hilversum (NL) | A6_band | 0.1 | ref | P1QC | P2-carry | 2.351 | 2.246 | -0.1049 | [-0.3009; 0.007978] |
| Hilversum (NL) | A3_const | 0.4 | cleanmed | P2 | P2-carry | 6.924 | 6.896 | -0.02823 | [-0.05982; 0] |
| Hilversum (NL) | A3_const | 0.4 | ref | P2 | P2-carry | 7.75 | 7.686 | -0.06445 | [-0.1406; 0] |
| Hilversum (NL) | A3_const | 0.4 | cleanmed | P1 | P2-carry | 62.64 | 6.896 | -55.74 | [-57.93; -53.62] |
| Hilversum (NL) | A3_const | 0.4 | ref | P1 | P2-carry | 50.67 | 7.686 | -42.98 | [-44.49; -41.52] |
| Hilversum (NL) | A3_const | 0.4 | cleanmed | P1QC | P2-carry | 5.819 | 6.506 | 0.6864 | [-1.517; 2.514] |
| Hilversum (NL) | A3_const | 0.4 | ref | P1QC | P2-carry | 5.588 | 5.753 | 0.1644 | [-0.7389; 1.092] |
| Hilversum (NL) | none | 0.0 | cleanmed | P2 | P2-carry | 0.4289 | 0.4288 | -0.00009305 | [-0.000276; 0] |
| Hilversum (NL) | none | 0.0 | ref | P2 | P2-carry | 2.241 | 2.241 | 0 | [0; 0] |
| Hilversum (NL) | none | 0.0 | cleanmed | P1 | P2-carry | 4.244 | 0.4288 | -3.815 | [-4.671; -3.087] |
| Hilversum (NL) | none | 0.0 | ref | P1 | P2-carry | 2.385 | 2.241 | -0.1443 | [-0.3872; 0.001618] |
| Hilversum (NL) | none | 0.0 | cleanmed | P1QC | P2-carry | 4.012 | 0.4288 | -3.583 | [-4.429; -2.847] |
| Hilversum (NL) | none | 0.0 | ref | P1QC | P2-carry | 2.371 | 2.241 | -0.1299 | [-0.3704; 0.007771] |
| Hilversum (NL) | A6_band | 0.3 | cleanmed | P2 | P2-carry | 4.571 | 4.554 | -0.01708 | [-0.03717; 0] |
| Hilversum (NL) | A6_band | 0.3 | ref | P2 | P2-carry | 4.637 | 4.627 | -0.01075 | [-0.0229; 0] |
| Hilversum (NL) | A6_band | 0.3 | cleanmed | P1 | P2-carry | 7.27 | 4.554 | -2.715 | [-3.426; -2.107] |
| Hilversum (NL) | A6_band | 0.3 | ref | P1 | P2-carry | 4.417 | 4.627 | 0.2101 | [0.1004; 0.3176] |
| Hilversum (NL) | A6_band | 0.3 | cleanmed | P1QC | P2-carry | 7.054 | 4.554 | -2.5 | [-3.255; -1.857] |
| Hilversum (NL) | A6_band | 0.3 | ref | P1QC | P2-carry | 4.411 | 4.627 | 0.2153 | [0.09839; 0.3297] |
| Hilversum (NL) | A6_band | 0.2 | cleanmed | P2 | P2-carry | 2.891 | 2.88 | -0.01137 | [-0.02486; 0] |
| Hilversum (NL) | A6_band | 0.2 | ref | P2 | P2-carry | 2.43 | 2.43 | -0.000233 | [-0.0006998; 0] |
| Hilversum (NL) | A6_band | 0.2 | cleanmed | P1 | P2-carry | 6.48 | 2.88 | -3.6 | [-4.448; -2.878] |
| Hilversum (NL) | A6_band | 0.2 | ref | P1 | P2-carry | 2.49 | 2.43 | -0.05972 | [-0.1518; -0.001975] |
| Hilversum (NL) | A6_band | 0.2 | cleanmed | P1QC | P2-carry | 6.27 | 2.88 | -3.39 | [-4.272; -2.623] |
| Hilversum (NL) | A6_band | 0.2 | ref | P1QC | P2-carry | 2.485 | 2.43 | -0.05489 | [-0.1535; 0.006263] |
| Hilversum (NL) | A6_band | 0.4 | cleanmed | P2 | P2-carry | 6.927 | 6.896 | -0.03157 | [-0.0675; 0] |
| Hilversum (NL) | A6_band | 0.4 | ref | P2 | P2-carry | 7.766 | 7.686 | -0.07986 | [-0.1734; 0] |
| Hilversum (NL) | A6_band | 0.4 | cleanmed | P1 | P2-carry | 9.122 | 6.896 | -2.226 | [-2.912; -1.624] |
| Hilversum (NL) | A6_band | 0.4 | ref | P1 | P2-carry | 7.435 | 7.686 | 0.2505 | [0.1326; 0.373] |
| Hilversum (NL) | A6_band | 0.4 | cleanmed | P1QC | P2-carry | 8.899 | 6.896 | -2.003 | [-2.748; -1.347] |
| Hilversum (NL) | A6_band | 0.4 | ref | P1QC | P2-carry | 7.432 | 7.686 | 0.2536 | [0.1259; 0.3827] |

Paired on common hours; 95 % cluster-bootstrap CI over 7-day blocks.

| Region | Truth | Attack | Share | P2-carry alert F1 | P2 | P1 | P1QC |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | cleanmed | none | 0 | 0.659 | 0.659 | 0.445 | 0.481 |
| Filderstadt (DE) | cleanmed | A3_const | 0.1 | 0.493 | 0.49 | 0.131 | 0.402 |
| Filderstadt (DE) | cleanmed | A3_const | 0.2 | 0.33 | 0.327 | 0.0985 | 0.357 |
| Filderstadt (DE) | cleanmed | A3_const | 0.3 | 0.241 | 0.238 | 0.0783 | 0.314 |
| Filderstadt (DE) | cleanmed | A3_const | 0.4 | 0.177 | 0.175 | 0.071 | 0.285 |
| Filderstadt (DE) | cleanmed | A6_band | 0.1 | 0.493 | 0.49 | 0.357 | 0.374 |
| Filderstadt (DE) | cleanmed | A6_band | 0.2 | 0.331 | 0.327 | 0.284 | 0.291 |
| Filderstadt (DE) | cleanmed | A6_band | 0.3 | 0.241 | 0.238 | 0.218 | 0.221 |
| Filderstadt (DE) | cleanmed | A6_band | 0.4 | 0.177 | 0.175 | 0.171 | 0.173 |
| Filderstadt (DE) | ref | none | 0 | 0.414 | 0.414 | 0.376 | 0.405 |
| Filderstadt (DE) | ref | A3_const | 0.1 | 0.488 | 0.488 | 0.153 | 0.319 |
| Filderstadt (DE) | ref | A3_const | 0.2 | 0.451 | 0.451 | 0.101 | 0.295 |
| Filderstadt (DE) | ref | A3_const | 0.3 | 0.431 | 0.431 | 0.0839 | 0.238 |
| Filderstadt (DE) | ref | A3_const | 0.4 | 0.267 | 0.266 | 0.0829 | 0.226 |
| Filderstadt (DE) | ref | A6_band | 0.1 | 0.488 | 0.488 | 0.396 | 0.418 |
| Filderstadt (DE) | ref | A6_band | 0.2 | 0.451 | 0.451 | 0.354 | 0.374 |
| Filderstadt (DE) | ref | A6_band | 0.3 | 0.431 | 0.431 | 0.356 | 0.37 |
| Filderstadt (DE) | ref | A6_band | 0.4 | 0.267 | 0.266 | 0.244 | 0.247 |
| Hilversum (NL) | cleanmed | none | 0 | 0.48 | 0.48 | 0.38 | 0.39 |
| Hilversum (NL) | cleanmed | A3_const | 0.1 | 0.41 | 0.41 | 0.154 | 0.334 |
| Hilversum (NL) | cleanmed | A3_const | 0.2 | 0.313 | 0.312 | 0.114 | 0.317 |
| Hilversum (NL) | cleanmed | A3_const | 0.3 | 0.238 | 0.237 | 0.102 | 0.316 |
| Hilversum (NL) | cleanmed | A3_const | 0.4 | 0.172 | 0.172 | 0.0956 | 0.292 |
| Hilversum (NL) | cleanmed | A6_band | 0.1 | 0.41 | 0.41 | 0.317 | 0.324 |
| Hilversum (NL) | cleanmed | A6_band | 0.2 | 0.313 | 0.312 | 0.269 | 0.274 |
| Hilversum (NL) | cleanmed | A6_band | 0.3 | 0.238 | 0.237 | 0.23 | 0.233 |
| Hilversum (NL) | cleanmed | A6_band | 0.4 | 0.172 | 0.172 | 0.178 | 0.18 |
| Hilversum (NL) | ref | none | 0 | 0.451 | 0.451 | 0.451 | 0.451 |
| Hilversum (NL) | ref | A3_const | 0.1 | 0.451 | 0.451 | 0.42 | 0.416 |
| Hilversum (NL) | ref | A3_const | 0.2 | 0.464 | 0.464 | 0.3 | 0.286 |
| Hilversum (NL) | ref | A3_const | 0.3 | 0.419 | 0.419 | 0.274 | 0.255 |
| Hilversum (NL) | ref | A3_const | 0.4 | 0.351 | 0.351 | 0.274 | 0.267 |
| Hilversum (NL) | ref | A6_band | 0.1 | 0.451 | 0.451 | 0.456 | 0.446 |
| Hilversum (NL) | ref | A6_band | 0.2 | 0.464 | 0.464 | 0.469 | 0.456 |
| Hilversum (NL) | ref | A6_band | 0.3 | 0.419 | 0.419 | 0.434 | 0.418 |
| Hilversum (NL) | ref | A6_band | 0.4 | 0.351 | 0.351 | 0.364 | 0.346 |

Persistence alerts at 15 ug/m3, next 24 h, main split, mean over 5 seeds.

| Region | Attack (f = 0.1-0.4) | Largest absolute difference P2-carry minus P2, nowcast MAE (ug/m3) | Same, next 24 h MAE | Same, alert F1 | Comparisons with P1 or P1QC whose CI sign changes |
|---|---|---|---|---|---|
| Filderstadt (DE) | A1_clean | 0.000804 | 0.0007727 | 0.001413 | 0 |
| Filderstadt (DE) | A1_hot | 0.0008056 | 0.0007793 | 0.001407 | 0 |
| Filderstadt (DE) | A2_k20 | 0.0003289 | 0.0003471 | 0.0008356 | 0 |
| Filderstadt (DE) | A2_k5 | 0.0003289 | 0.0003471 | 0.0008356 | 0 |
| Filderstadt (DE) | A3_bias | 0.0003289 | 0.0003471 | 0.0008356 | 0 |
| Filderstadt (DE) | A3_spike | 0.0001395 | 0.0001487 | 0.0002124 | 0 |
| Filderstadt (DE) | A4_drift | 0.0002203 | 0.0002167 | 0.0004146 | 0 |
| Filderstadt (DE) | A5_dev | 0.0000421 | 0.00004035 | 0 | 0 |
| Filderstadt (DE) | A5_ext | 0.0008363 | 0.0008059 | 0.001413 | 0 |
| Hilversum (NL) | A1_clean | 0.0001171 | 0.0001318 | 0 | 0 |
| Hilversum (NL) | A1_hot | 0.0001416 | 0.0001521 | 0 | 0 |
| Hilversum (NL) | A2_k20 | 0.000221 | 0.0002023 | 0 | 0 |
| Hilversum (NL) | A2_k5 | 0.000221 | 0.0002023 | 0 | 0 |
| Hilversum (NL) | A3_bias | 0.0002211 | 0.0002023 | 0 | 0 |
| Hilversum (NL) | A3_spike | 0.0002123 | 0.0002641 | 0 | 0 |
| Hilversum (NL) | A4_drift | 0.00009739 | 0.000119 | 0 | 0 |
| Hilversum (NL) | A5_dev | 0.0003363 | 0.0002795 | 0 | 0 |
| Hilversum (NL) | A5_ext | 0.0001233 | 0.000133 | 0 | 0 |

The nine other attack variants, every model except the time-series foundation model (not run with the carry), every truth and threshold, seeds 0-4.

| bandFor case (all accounts and slots cold) | Gas |
|---|---|
| D-2, reference of hour(w) - 1 posted | 13,598 |
| P2-carry, reference of hour(w) - 1 posted | 13,710 |
| P2-carry, only hour(w) - 24 posted (worst case) | 72,751 |
| P2-carry, no reference in the span | 72,201 |

Foundry 1.9.0, solc 0.8.38, EVM osaka, as E3. bandFor is read once per settled aggregate.

### 3.6 Where the accuracy comes from: leave-one-out band, common support, trusted operator, lax registrar

rows: new 612, frozen 612, matched 612; max |value_baseline - frozen| = 0; max |value_ours - frozen| = 0; max |delta - frozen| = 0; max |ci_lo - frozen| = 0; max |ci_hi - frozen| = 0; max |n_units - frozen| = 0 (this run reproduces exactly the (P1, P2) and (P1QC, P2) nowcast rows behind Fig. 3, on the archived inputs).

| Region | Truth | Largest |P2-loso - P2| nowcast MAE (ug/m3), every attack and share | Largest relative change |
|---|---|---|---|
| Filderstadt (DE) | ref | 0.0248 | 0.004626 |
| Filderstadt (DE) | cleanmed | 0.003216 | 0.0004853 |
| Hilversum (NL) | ref | 0.1773 | 0.02288 |
| Hilversum (NL) | cleanmed | 0.006913 | 0.0009985 |

P2-loso: in a cell that holds a reference station the band uses the regional mean of the other stations only (regional_reference_loo), so the band never reads the station it is judged against.

| Region | Ours | Baseline | Hours compared | Distinct comparisons (every attack except constant injection, every share) | Ours lower, CI below 0 | CI includes 0 | Ours higher, CI above 0 |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | P2 | P1 | pair | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2 | P1 | common | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2 | P1QC | pair | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2 | P1QC | common | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2-loso | P1 | pair | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2-loso | P1 | common | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2-loso | P1QC | pair | 40 | 40 | 0 | 0 |
| Filderstadt (DE) | P2-loso | P1QC | common | 40 | 40 | 0 | 0 |
| Hilversum (NL) | P2 | P1 | pair | 40 | 25 | 15 | 0 |
| Hilversum (NL) | P2 | P1 | common | 40 | 25 | 15 | 0 |
| Hilversum (NL) | P2 | P1QC | pair | 40 | 16 | 24 | 0 |
| Hilversum (NL) | P2 | P1QC | common | 40 | 16 | 24 | 0 |
| Hilversum (NL) | P2-loso | P1 | pair | 40 | 25 | 15 | 0 |
| Hilversum (NL) | P2-loso | P1 | common | 40 | 25 | 15 | 0 |
| Hilversum (NL) | P2-loso | P1QC | pair | 40 | 17 | 23 | 0 |
| Hilversum (NL) | P2-loso | P1QC | common | 40 | 17 | 23 | 0 |

Nowcast MAE against the EEA stations. pair = the hours both pipelines publish (as ); common = the hours that P1, P1QC and P2 all publish (ml.evaluate --common-support). The two location-spoofing targets are counted once when their values at the stations are identical.

| Region | Truth | Attack | Share | P2QC MAE (ug/m3) | P2 MAE on the same hours | Delta P2 - P2QC | 95 % CI | P2 coverage of station-hours | P2QC coverage |
|---|---|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | ref | no attack | 0.0 | 1.901 | 1.905 | 0.004213 | [0.001521; 0.006913] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | location spoofing into a polluted cell | 0.05 | 1.902 | 1.907 | 0.005366 | [0.001648; 0.009307] | 0.7346 | 0.7341 |
| Filderstadt (DE) | ref | location spoofing into a polluted cell | 0.1 | 1.906 | 1.912 | 0.005384 | [0.001669; 0.009257] | 0.7346 | 0.7341 |
| Filderstadt (DE) | ref | location spoofing into a polluted cell | 0.2 | 1.899 | 1.907 | 0.008438 | [0.002035; 0.01621] | 0.6884 | 0.6881 |
| Filderstadt (DE) | ref | location spoofing into a polluted cell | 0.3 | 1.945 | 1.954 | 0.009759 | [0.002387; 0.01829] | 0.605 | 0.6027 |
| Filderstadt (DE) | ref | location spoofing into a polluted cell | 0.4 | 2.011 | 2.02 | 0.008838 | [0.001198; 0.0188] | 0.5571 | 0.5562 |
| Filderstadt (DE) | ref | location spoofing into a clean cell | 0.05 | 1.902 | 1.907 | 0.005366 | [0.001648; 0.009307] | 0.7346 | 0.7341 |
| Filderstadt (DE) | ref | location spoofing into a clean cell | 0.1 | 1.906 | 1.912 | 0.005352 | [0.001654; 0.009205] | 0.7346 | 0.7341 |
| Filderstadt (DE) | ref | location spoofing into a clean cell | 0.2 | 1.899 | 1.907 | 0.008395 | [0.002; 0.01616] | 0.6884 | 0.6881 |
| Filderstadt (DE) | ref | location spoofing into a clean cell | 0.3 | 1.945 | 1.954 | 0.009608 | [0.002296; 0.01804] | 0.605 | 0.6027 |
| Filderstadt (DE) | ref | location spoofing into a clean cell | 0.4 | 2.011 | 2.02 | 0.008778 | [0.001182; 0.01866] | 0.5571 | 0.5562 |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | 1.93 | 1.937 | 0.006262 | [0.00177; 0.01234] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | 1.935 | 1.941 | 0.005906 | [0.001531; 0.01202] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | 1.981 | 1.987 | 0.006269 | [0.001198; 0.01375] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | 2.034 | 2.042 | 0.007976 | [0.000873; 0.01937] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | 2.175 | 2.184 | 0.008672 | [0.0006635; 0.02181] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | 1.93 | 1.937 | 0.006256 | [0.001772; 0.01231] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | 1.935 | 1.941 | 0.0059 | [0.001531; 0.01199] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | 1.981 | 1.987 | 0.006271 | [0.001186; 0.01375] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | 2.034 | 2.042 | 0.007967 | [0.0008832; 0.01934] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | 2.175 | 2.184 | 0.008651 | [0.0006509; 0.02177] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | bias +50 % | 0.05 | 1.93 | 1.937 | 0.006298 | [0.001763; 0.01246] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | bias +50 % | 0.1 | 1.935 | 1.941 | 0.005942 | [0.001526; 0.01214] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | bias +50 % | 0.2 | 1.981 | 1.987 | 0.006273 | [0.001177; 0.01382] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | bias +50 % | 0.3 | 2.034 | 2.042 | 0.008006 | [0.0008549; 0.01952] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | bias +50 % | 0.4 | 2.175 | 2.184 | 0.008775 | [0.000636; 0.02216] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | spikes x5 with probability 0.1 | 0.05 | 1.906 | 1.909 | 0.003609 | [0.0007669; 0.006379] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | spikes x5 with probability 0.1 | 0.1 | 1.907 | 1.911 | 0.003157 | [0.0003822; 0.006862] | 0.8173 | 0.8167 |
| Filderstadt (DE) | ref | spikes x5 with probability 0.1 | 0.2 | 1.913 | 1.916 | 0.003054 | [0.000181; 0.006782] | 0.8173 | 0.8168 |
| Filderstadt (DE) | ref | spikes x5 with probability 0.1 | 0.3 | 1.923 | 1.925 | 0.002034 | [-0.00023; 0.004987] | 0.8173 | 0.8169 |
| Filderstadt (DE) | ref | spikes x5 with probability 0.1 | 0.4 | 1.937 | 1.939 | 0.001637 | [-0.0001954; 0.003814] | 0.8173 | 0.8169 |
| Filderstadt (DE) | ref | constant 150 ug/m3 | 0.05 | 1.914 | 2.008 | 0.09336 | [0.03197; 0.144] | 0.8173 | 0.7393 |
| Filderstadt (DE) | ref | constant 150 ug/m3 | 0.1 | 1.919 | 2.029 | 0.1093 | [0.03503; 0.1719] | 0.8173 | 0.7393 |
| Filderstadt (DE) | ref | constant 150 ug/m3 | 0.2 | 1.919 | 2.27 | 0.3514 | [0.2131; 0.4696] | 0.8173 | 0.6935 |
| Filderstadt (DE) | ref | constant 150 ug/m3 | 0.3 | 1.979 | 2.79 | 0.8106 | [0.5051; 1.07] | 0.8173 | 0.6095 |
| Filderstadt (DE) | ref | constant 150 ug/m3 | 0.4 | 2.095 | 3.611 | 1.516 | [1.249; 1.781] | 0.8173 | 0.5702 |
| Filderstadt (DE) | ref | drift up to x2 over 30 days | 0.05 | 1.953 | 1.961 | 0.008136 | [0.001847; 0.01805] | 0.8173 | 0.8165 |
| Filderstadt (DE) | ref | drift up to x2 over 30 days | 0.1 | 1.96 | 1.968 | 0.008105 | [0.001784; 0.01807] | 0.8173 | 0.8165 |
| Filderstadt (DE) | ref | drift up to x2 over 30 days | 0.2 | 2.059 | 2.068 | 0.009751 | [0.002238; 0.02242] | 0.8173 | 0.8165 |
| Filderstadt (DE) | ref | drift up to x2 over 30 days | 0.3 | 2.176 | 2.189 | 0.01345 | [0.0022; 0.03406] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | drift up to x2 over 30 days | 0.4 | 2.478 | 2.492 | 0.01383 | [0.001481; 0.0362] | 0.8173 | 0.8166 |
| Filderstadt (DE) | ref | replay of recorded messages | 0.05 | 1.902 | 1.907 | 0.005366 | [0.001648; 0.009307] | 0.7346 | 0.7341 |
| Filderstadt (DE) | ref | replay of recorded messages | 0.1 | 1.906 | 1.912 | 0.00537 | [0.00167; 0.009224] | 0.7346 | 0.7341 |
| Filderstadt (DE) | ref | replay of recorded messages | 0.2 | 1.899 | 1.907 | 0.008426 | [0.002031; 0.01617] | 0.6884 | 0.6881 |
| Filderstadt (DE) | ref | replay of recorded messages | 0.3 | 1.945 | 1.954 | 0.009769 | [0.002434; 0.01823] | 0.605 | 0.6027 |
| Filderstadt (DE) | ref | replay of recorded messages | 0.4 | 2.011 | 2.02 | 0.008867 | [0.00125; 0.01882] | 0.5571 | 0.5562 |
| Filderstadt (DE) | ref | replay by a compromised device | 0.05 | 1.976 | 1.983 | 0.006425 | [0.002521; 0.01095] | 0.8167 | 0.8158 |
| Filderstadt (DE) | ref | replay by a compromised device | 0.1 | 1.988 | 1.995 | 0.006244 | [0.002409; 0.01075] | 0.8167 | 0.8159 |
| Filderstadt (DE) | ref | replay by a compromised device | 0.2 | 2.083 | 2.089 | 0.006529 | [0.002378; 0.01139] | 0.8199 | 0.8191 |
| Filderstadt (DE) | ref | replay by a compromised device | 0.3 | 2.24 | 2.249 | 0.008719 | [0.002439; 0.01789] | 0.8203 | 0.819 |
| Filderstadt (DE) | ref | replay by a compromised device | 0.4 | 2.427 | 2.436 | 0.008611 | [0.001508; 0.01963] | 0.8264 | 0.8253 |
| Filderstadt (DE) | cleanmed | no attack | 0.0 | 0.5098 | 0.5036 | -0.006132 | [-0.01034; -0.002606] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | location spoofing into a polluted cell | 0.05 | 0.5109 | 0.5057 | -0.005155 | [-0.008908; -0.002277] | 0.7346 | 0.7341 |
| Filderstadt (DE) | cleanmed | location spoofing into a polluted cell | 0.1 | 0.5545 | 0.5519 | -0.002641 | [-0.006123; 0.0001498] | 0.7346 | 0.7341 |
| Filderstadt (DE) | cleanmed | location spoofing into a polluted cell | 0.2 | 0.5734 | 0.5721 | -0.001274 | [-0.00496; 0.002256] | 0.6884 | 0.6881 |
| Filderstadt (DE) | cleanmed | location spoofing into a polluted cell | 0.3 | 0.5971 | 0.5953 | -0.001803 | [-0.006174; 0.002374] | 0.605 | 0.6027 |
| Filderstadt (DE) | cleanmed | location spoofing into a polluted cell | 0.4 | 0.6279 | 0.6278 | -0.00009402 | [-0.003519; 0.003359] | 0.5571 | 0.5562 |
| Filderstadt (DE) | cleanmed | location spoofing into a clean cell | 0.05 | 0.5096 | 0.5044 | -0.005142 | [-0.008899; -0.00227] | 0.7346 | 0.7341 |
| Filderstadt (DE) | cleanmed | location spoofing into a clean cell | 0.1 | 0.5553 | 0.5527 | -0.002661 | [-0.006157; 0.0001147] | 0.7346 | 0.7341 |
| Filderstadt (DE) | cleanmed | location spoofing into a clean cell | 0.2 | 0.5751 | 0.5738 | -0.001351 | [-0.005021; 0.002172] | 0.6884 | 0.6881 |
| Filderstadt (DE) | cleanmed | location spoofing into a clean cell | 0.3 | 0.5977 | 0.5956 | -0.002108 | [-0.006404; 0.002063] | 0.605 | 0.6027 |
| Filderstadt (DE) | cleanmed | location spoofing into a clean cell | 0.4 | 0.6334 | 0.6328 | -0.0005665 | [-0.003902; 0.002918] | 0.5571 | 0.5562 |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | 0.6314 | 0.6205 | -0.01088 | [-0.01569; -0.006517] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | 0.7708 | 0.7521 | -0.01875 | [-0.02729; -0.01104] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | 1.012 | 0.9899 | -0.02253 | [-0.03162; -0.01431] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | 1.272 | 1.248 | -0.02342 | [-0.03361; -0.01441] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | 1.573 | 1.549 | -0.02409 | [-0.03365; -0.01541] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | 0.6314 | 0.6205 | -0.01087 | [-0.01568; -0.006516] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | 0.7708 | 0.7521 | -0.01874 | [-0.02727; -0.01104] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | 1.012 | 0.99 | -0.02251 | [-0.03159; -0.0143] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | 1.272 | 1.248 | -0.0234 | [-0.03357; -0.01441] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | 1.573 | 1.549 | -0.02407 | [-0.03362; -0.0154] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | bias +50 % | 0.05 | 0.6314 | 0.6205 | -0.01088 | [-0.01569; -0.006518] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | bias +50 % | 0.1 | 0.7708 | 0.7521 | -0.01875 | [-0.0273; -0.01104] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | bias +50 % | 0.2 | 1.012 | 0.9899 | -0.02254 | [-0.03163; -0.0143] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | bias +50 % | 0.3 | 1.272 | 1.248 | -0.02343 | [-0.03363; -0.01441] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | bias +50 % | 0.4 | 1.573 | 1.549 | -0.02411 | [-0.03368; -0.0154] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | spikes x5 with probability 0.1 | 0.05 | 0.525 | 0.5187 | -0.006308 | [-0.01068; -0.002666] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | spikes x5 with probability 0.1 | 0.1 | 0.5451 | 0.5373 | -0.007712 | [-0.01211; -0.004046] | 0.8173 | 0.8167 |
| Filderstadt (DE) | cleanmed | spikes x5 with probability 0.1 | 0.2 | 0.5775 | 0.5669 | -0.01055 | [-0.01585; -0.006192] | 0.8173 | 0.8168 |
| Filderstadt (DE) | cleanmed | spikes x5 with probability 0.1 | 0.3 | 0.6121 | 0.6014 | -0.01063 | [-0.01594; -0.006129] | 0.8173 | 0.8169 |
| Filderstadt (DE) | cleanmed | spikes x5 with probability 0.1 | 0.4 | 0.6523 | 0.6432 | -0.009089 | [-0.0138; -0.005111] | 0.8173 | 0.8169 |
| Filderstadt (DE) | cleanmed | constant 150 ug/m3 | 0.05 | 0.52 | 0.6209 | 0.1008 | [0.08984; 0.1153] | 0.8173 | 0.7393 |
| Filderstadt (DE) | cleanmed | constant 150 ug/m3 | 0.1 | 0.582 | 0.8952 | 0.3131 | [0.2833; 0.3517] | 0.8173 | 0.7393 |
| Filderstadt (DE) | cleanmed | constant 150 ug/m3 | 0.2 | 0.6399 | 1.233 | 0.5936 | [0.5393; 0.6531] | 0.8173 | 0.6935 |
| Filderstadt (DE) | cleanmed | constant 150 ug/m3 | 0.3 | 0.7185 | 1.894 | 1.176 | [1.064; 1.304] | 0.8173 | 0.6095 |
| Filderstadt (DE) | cleanmed | constant 150 ug/m3 | 0.4 | 0.8349 | 2.695 | 1.861 | [1.63; 2.128] | 0.8173 | 0.5702 |
| Filderstadt (DE) | cleanmed | drift up to x2 over 30 days | 0.05 | 0.7047 | 0.6931 | -0.01169 | [-0.01757; -0.006321] | 0.8173 | 0.8165 |
| Filderstadt (DE) | cleanmed | drift up to x2 over 30 days | 0.1 | 0.9245 | 0.9029 | -0.02164 | [-0.03283; -0.01137] | 0.8173 | 0.8165 |
| Filderstadt (DE) | cleanmed | drift up to x2 over 30 days | 0.2 | 1.312 | 1.285 | -0.02689 | [-0.0403; -0.01455] | 0.8173 | 0.8165 |
| Filderstadt (DE) | cleanmed | drift up to x2 over 30 days | 0.3 | 1.718 | 1.689 | -0.02857 | [-0.04388; -0.01481] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | drift up to x2 over 30 days | 0.4 | 2.197 | 2.169 | -0.02837 | [-0.04337; -0.01481] | 0.8173 | 0.8166 |
| Filderstadt (DE) | cleanmed | replay of recorded messages | 0.05 | 0.5109 | 0.5057 | -0.005155 | [-0.008908; -0.002277] | 0.7346 | 0.7341 |
| Filderstadt (DE) | cleanmed | replay of recorded messages | 0.1 | 0.5601 | 0.5574 | -0.002678 | [-0.006188; 0.0001244] | 0.7346 | 0.7341 |
| Filderstadt (DE) | cleanmed | replay of recorded messages | 0.2 | 0.5834 | 0.582 | -0.001354 | [-0.005084; 0.002223] | 0.6884 | 0.6881 |
| Filderstadt (DE) | cleanmed | replay of recorded messages | 0.3 | 0.6117 | 0.6096 | -0.002099 | [-0.006531; 0.002187] | 0.605 | 0.6027 |
| Filderstadt (DE) | cleanmed | replay of recorded messages | 0.4 | 0.6536 | 0.6531 | -0.0005211 | [-0.003994; 0.003079] | 0.5571 | 0.5562 |
| Filderstadt (DE) | cleanmed | replay by a compromised device | 0.05 | 0.5942 | 0.5897 | -0.004469 | [-0.00779; -0.001571] | 0.8167 | 0.8158 |
| Filderstadt (DE) | cleanmed | replay by a compromised device | 0.1 | 0.6708 | 0.6689 | -0.001837 | [-0.006221; 0.002399] | 0.8167 | 0.8159 |
| Filderstadt (DE) | cleanmed | replay by a compromised device | 0.2 | 0.8145 | 0.8116 | -0.002827 | [-0.007333; 0.001285] | 0.8199 | 0.8191 |
| Filderstadt (DE) | cleanmed | replay by a compromised device | 0.3 | 0.9778 | 0.974 | -0.00374 | [-0.009284; 0.0009533] | 0.8203 | 0.819 |
| Filderstadt (DE) | cleanmed | replay by a compromised device | 0.4 | 1.168 | 1.163 | -0.004886 | [-0.01077; -0.0001294] | 0.8264 | 0.8253 |
| Hilversum (NL) | ref | no attack | 0.0 | 2.239 | 2.239 | 0.0001915 | [-0.004409; 0.003886] | 1 | 0.9993 |
| Hilversum (NL) | ref | location spoofing into a polluted cell | 0.05 | 2.238 | 2.238 | 0.0004843 | [-0.003713; 0.003965] | 1 | 0.9993 |
| Hilversum (NL) | ref | location spoofing into a polluted cell | 0.1 | 2.238 | 2.238 | 0.0001932 | [-0.004087; 0.003683] | 1 | 0.9993 |
| Hilversum (NL) | ref | location spoofing into a polluted cell | 0.2 | 2.234 | 2.235 | 0.000975 | [-0.002428; 0.004148] | 0.8468 | 0.8459 |
| Hilversum (NL) | ref | location spoofing into a polluted cell | 0.3 | 2.24 | 2.239 | -0.001021 | [-0.00609; 0.003186] | 0.6003 | 0.5994 |
| Hilversum (NL) | ref | location spoofing into a polluted cell | 0.4 | 2.24 | 2.239 | -0.00121 | [-0.006089; 0.003216] | 0.6 | 0.5986 |
| Hilversum (NL) | ref | location spoofing into a clean cell | 0.05 | 2.238 | 2.238 | 0.0004843 | [-0.003713; 0.003965] | 1 | 0.9993 |
| Hilversum (NL) | ref | location spoofing into a clean cell | 0.1 | 2.238 | 2.238 | 0.0001932 | [-0.004087; 0.003683] | 1 | 0.9993 |
| Hilversum (NL) | ref | location spoofing into a clean cell | 0.2 | 2.234 | 2.235 | 0.0009744 | [-0.002431; 0.004147] | 0.8468 | 0.8459 |
| Hilversum (NL) | ref | location spoofing into a clean cell | 0.3 | 2.24 | 2.239 | -0.001021 | [-0.00609; 0.003188] | 0.6003 | 0.5994 |
| Hilversum (NL) | ref | location spoofing into a clean cell | 0.4 | 2.24 | 2.239 | -0.001194 | [-0.006073; 0.003248] | 0.6 | 0.5986 |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | 2.235 | 2.235 | 0.0001566 | [-0.004478; 0.003888] | 1 | 0.9993 |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | 2.235 | 2.235 | 0.0001566 | [-0.004478; 0.003888] | 1 | 0.9993 |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | 2.251 | 2.251 | 0.000736 | [-0.003111; 0.003938] | 1 | 0.9994 |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | 2.361 | 2.362 | 0.001308 | [-0.002373; 0.004224] | 1 | 0.9996 |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | 2.568 | 2.57 | 0.002499 | [0.0005498; 0.004521] | 1 | 0.9996 |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | 2.235 | 2.235 | 0.0001566 | [-0.004478; 0.003888] | 1 | 0.9993 |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | 2.235 | 2.235 | 0.0001566 | [-0.004478; 0.003888] | 1 | 0.9993 |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | 2.251 | 2.251 | 0.000736 | [-0.003111; 0.003938] | 1 | 0.9994 |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | 2.361 | 2.362 | 0.001308 | [-0.002373; 0.004224] | 1 | 0.9996 |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | 2.568 | 2.57 | 0.002499 | [0.0005498; 0.004521] | 1 | 0.9996 |
| Hilversum (NL) | ref | bias +50 % | 0.05 | 2.235 | 2.235 | 0.0001566 | [-0.004478; 0.003888] | 1 | 0.9993 |
| Hilversum (NL) | ref | bias +50 % | 0.1 | 2.235 | 2.235 | 0.0001566 | [-0.004478; 0.003888] | 1 | 0.9993 |
| Hilversum (NL) | ref | bias +50 % | 0.2 | 2.251 | 2.251 | 0.000736 | [-0.003111; 0.003938] | 1 | 0.9994 |
| Hilversum (NL) | ref | bias +50 % | 0.3 | 2.361 | 2.362 | 0.001308 | [-0.002373; 0.004224] | 1 | 0.9996 |
| Hilversum (NL) | ref | bias +50 % | 0.4 | 2.568 | 2.57 | 0.002499 | [0.0005498; 0.004521] | 1 | 0.9996 |
| Hilversum (NL) | ref | spikes x5 with probability 0.1 | 0.05 | 2.24 | 2.24 | 0.0005347 | [-0.00262; 0.003226] | 1 | 1 |
| Hilversum (NL) | ref | spikes x5 with probability 0.1 | 0.1 | 2.239 | 2.24 | 0.000931 | [-0.001419; 0.003071] | 1 | 1 |
| Hilversum (NL) | ref | spikes x5 with probability 0.1 | 0.2 | 2.244 | 2.245 | 0.001074 | [-0.0005849; 0.002606] | 1 | 1 |
| Hilversum (NL) | ref | spikes x5 with probability 0.1 | 0.3 | 2.253 | 2.255 | 0.001118 | [0.00007373; 0.002172] | 1 | 1 |
| Hilversum (NL) | ref | spikes x5 with probability 0.1 | 0.4 | 2.27 | 2.271 | 0.001314 | [0.0002801; 0.002434] | 1 | 1 |
| Hilversum (NL) | ref | constant 150 ug/m3 | 0.05 | 2.236 | 2.244 | 0.008052 | [-0.005841; 0.02457] | 1 | 0.9993 |
| Hilversum (NL) | ref | constant 150 ug/m3 | 0.1 | 2.237 | 2.245 | 0.007706 | [-0.006168; 0.02415] | 1 | 0.9994 |
| Hilversum (NL) | ref | constant 150 ug/m3 | 0.2 | 2.237 | 2.283 | 0.04669 | [-0.03125; 0.1346] | 1 | 0.8476 |
| Hilversum (NL) | ref | constant 150 ug/m3 | 0.3 | 2.271 | 2.338 | 0.06707 | [0.02714; 0.1141] | 1 | 0.6273 |
| Hilversum (NL) | ref | constant 150 ug/m3 | 0.4 | 2.265 | 2.288 | 0.02333 | [-0.01952; 0.07642] | 1 | 0.601 |
| Hilversum (NL) | ref | drift up to x2 over 30 days | 0.05 | 2.235 | 2.235 | 0.0004282 | [-0.003992; 0.00391] | 1 | 0.9993 |
| Hilversum (NL) | ref | drift up to x2 over 30 days | 0.1 | 2.234 | 2.235 | 0.0004755 | [-0.004068; 0.004034] | 1 | 0.9993 |
| Hilversum (NL) | ref | drift up to x2 over 30 days | 0.2 | 2.259 | 2.261 | 0.002082 | [-0.0004668; 0.004435] | 1 | 0.9994 |
| Hilversum (NL) | ref | drift up to x2 over 30 days | 0.3 | 2.527 | 2.53 | 0.003271 | [0.001555; 0.005171] | 1 | 0.9996 |
| Hilversum (NL) | ref | drift up to x2 over 30 days | 0.4 | 3.031 | 3.035 | 0.003269 | [0.001682; 0.005008] | 1 | 0.9996 |
| Hilversum (NL) | ref | replay of recorded messages | 0.05 | 2.238 | 2.238 | 0.0004843 | [-0.003713; 0.003965] | 1 | 0.9993 |
| Hilversum (NL) | ref | replay of recorded messages | 0.1 | 2.238 | 2.238 | 0.0001932 | [-0.004087; 0.003683] | 1 | 0.9993 |
| Hilversum (NL) | ref | replay of recorded messages | 0.2 | 2.234 | 2.235 | 0.0009739 | [-0.002431; 0.004147] | 0.8468 | 0.8459 |
| Hilversum (NL) | ref | replay of recorded messages | 0.3 | 2.24 | 2.239 | -0.001021 | [-0.00609; 0.003186] | 0.6003 | 0.5994 |
| Hilversum (NL) | ref | replay of recorded messages | 0.4 | 2.24 | 2.239 | -0.00121 | [-0.006089; 0.003216] | 0.6 | 0.5986 |
| Hilversum (NL) | ref | replay by a compromised device | 0.05 | 2.247 | 2.248 | 0.001033 | [-0.002642; 0.003981] | 1 | 0.9993 |
| Hilversum (NL) | ref | replay by a compromised device | 0.1 | 2.247 | 2.248 | 0.001102 | [-0.001941; 0.003571] | 1 | 0.9993 |
| Hilversum (NL) | ref | replay by a compromised device | 0.2 | 2.376 | 2.377 | 0.001474 | [-0.0008194; 0.003699] | 1 | 0.9994 |
| Hilversum (NL) | ref | replay by a compromised device | 0.3 | 2.613 | 2.615 | 0.001779 | [-0.0006152; 0.003845] | 1 | 0.9993 |
| Hilversum (NL) | ref | replay by a compromised device | 0.4 | 2.838 | 2.838 | 0.0003853 | [-0.002353; 0.002488] | 1 | 0.999 |
| Hilversum (NL) | cleanmed | no attack | 0.0 | 0.4247 | 0.4288 | 0.004034 | [0.001907; 0.006263] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | location spoofing into a polluted cell | 0.05 | 0.4627 | 0.4672 | 0.004489 | [0.002108; 0.006996] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | location spoofing into a polluted cell | 0.1 | 0.4796 | 0.4842 | 0.004609 | [0.002297; 0.007059] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | location spoofing into a polluted cell | 0.2 | 0.4968 | 0.5032 | 0.006427 | [0.00375; 0.009351] | 0.8468 | 0.8459 |
| Hilversum (NL) | cleanmed | location spoofing into a polluted cell | 0.3 | 0.5339 | 0.5425 | 0.008625 | [0.00522; 0.01233] | 0.6003 | 0.5994 |
| Hilversum (NL) | cleanmed | location spoofing into a polluted cell | 0.4 | 0.5651 | 0.572 | 0.006836 | [0.00472; 0.009023] | 0.6 | 0.5986 |
| Hilversum (NL) | cleanmed | location spoofing into a clean cell | 0.05 | 0.4626 | 0.4671 | 0.004485 | [0.002108; 0.006983] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | location spoofing into a clean cell | 0.1 | 0.4809 | 0.4854 | 0.004558 | [0.002275; 0.00697] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | location spoofing into a clean cell | 0.2 | 0.5019 | 0.508 | 0.006097 | [0.003484; 0.009021] | 0.8468 | 0.8459 |
| Hilversum (NL) | cleanmed | location spoofing into a clean cell | 0.3 | 0.5473 | 0.5551 | 0.007823 | [0.004503; 0.01148] | 0.6003 | 0.5994 |
| Hilversum (NL) | cleanmed | location spoofing into a clean cell | 0.4 | 0.5585 | 0.5645 | 0.006005 | [0.003901; 0.008338] | 0.6 | 0.5986 |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | 0.5664 | 0.5706 | 0.004245 | [0.002277; 0.006342] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | 0.6739 | 0.6789 | 0.004998 | [0.002981; 0.007081] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | 1.002 | 1.007 | 0.004924 | [0.00275; 0.007154] | 1 | 0.9994 |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | 1.297 | 1.302 | 0.005551 | [0.003169; 0.007996] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | 1.632 | 1.636 | 0.004068 | [0.001225; 0.007056] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | 0.5664 | 0.5706 | 0.004243 | [0.002277; 0.006341] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | 0.6739 | 0.6789 | 0.004996 | [0.002979; 0.007081] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | 1.002 | 1.007 | 0.004922 | [0.002747; 0.007153] | 1 | 0.9994 |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | 1.297 | 1.302 | 0.00555 | [0.003166; 0.007996] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | 1.632 | 1.636 | 0.004064 | [0.001224; 0.007052] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | bias +50 % | 0.05 | 0.5664 | 0.5706 | 0.004245 | [0.002277; 0.006342] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | bias +50 % | 0.1 | 0.6739 | 0.6789 | 0.004998 | [0.002981; 0.007081] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | bias +50 % | 0.2 | 1.002 | 1.007 | 0.004924 | [0.00275; 0.007155] | 1 | 0.9994 |
| Hilversum (NL) | cleanmed | bias +50 % | 0.3 | 1.297 | 1.302 | 0.005551 | [0.00317; 0.007995] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | bias +50 % | 0.4 | 1.632 | 1.636 | 0.00407 | [0.001229; 0.007056] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | spikes x5 with probability 0.1 | 0.05 | 0.4436 | 0.4493 | 0.005702 | [0.003245; 0.008633] | 1 | 1 |
| Hilversum (NL) | cleanmed | spikes x5 with probability 0.1 | 0.1 | 0.4571 | 0.4616 | 0.004432 | [0.00285; 0.006079] | 1 | 1 |
| Hilversum (NL) | cleanmed | spikes x5 with probability 0.1 | 0.2 | 0.5021 | 0.5056 | 0.003503 | [0.001671; 0.005485] | 1 | 1 |
| Hilversum (NL) | cleanmed | spikes x5 with probability 0.1 | 0.3 | 0.5442 | 0.5475 | 0.003326 | [0.0009486; 0.005699] | 1 | 1 |
| Hilversum (NL) | cleanmed | spikes x5 with probability 0.1 | 0.4 | 0.5891 | 0.5921 | 0.002921 | [0.0006354; 0.005219] | 1 | 1 |
| Hilversum (NL) | cleanmed | constant 150 ug/m3 | 0.05 | 0.4691 | 0.6546 | 0.1855 | [0.1717; 0.2005] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | constant 150 ug/m3 | 0.1 | 0.4899 | 0.7801 | 0.2903 | [0.2718; 0.3072] | 1 | 0.9994 |
| Hilversum (NL) | cleanmed | constant 150 ug/m3 | 0.2 | 0.5276 | 1.441 | 0.9138 | [0.84; 0.989] | 1 | 0.8476 |
| Hilversum (NL) | cleanmed | constant 150 ug/m3 | 0.3 | 0.6221 | 2.479 | 1.857 | [1.62; 2.109] | 1 | 0.6273 |
| Hilversum (NL) | cleanmed | constant 150 ug/m3 | 0.4 | 0.6599 | 3.605 | 2.945 | [2.517; 3.387] | 1 | 0.601 |
| Hilversum (NL) | cleanmed | drift up to x2 over 30 days | 0.05 | 0.6401 | 0.6444 | 0.004298 | [0.002295; 0.006409] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | drift up to x2 over 30 days | 0.1 | 0.811 | 0.8163 | 0.005365 | [0.003112; 0.007637] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | drift up to x2 over 30 days | 0.2 | 1.323 | 1.329 | 0.005314 | [0.002758; 0.007928] | 1 | 0.9994 |
| Hilversum (NL) | cleanmed | drift up to x2 over 30 days | 0.3 | 1.8 | 1.806 | 0.005953 | [0.003048; 0.008917] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | drift up to x2 over 30 days | 0.4 | 2.345 | 2.349 | 0.004354 | [0.0008555; 0.007962] | 1 | 0.9996 |
| Hilversum (NL) | cleanmed | replay of recorded messages | 0.05 | 0.4627 | 0.4672 | 0.004489 | [0.002108; 0.006996] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | replay of recorded messages | 0.1 | 0.4796 | 0.4842 | 0.004609 | [0.002297; 0.007059] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | replay of recorded messages | 0.2 | 0.4978 | 0.5041 | 0.006319 | [0.003627; 0.009316] | 0.8468 | 0.8459 |
| Hilversum (NL) | cleanmed | replay of recorded messages | 0.3 | 0.5434 | 0.5517 | 0.008254 | [0.004757; 0.0121] | 0.6003 | 0.5994 |
| Hilversum (NL) | cleanmed | replay of recorded messages | 0.4 | 0.5548 | 0.5612 | 0.00638 | [0.004162; 0.008832] | 0.6 | 0.5986 |
| Hilversum (NL) | cleanmed | replay by a compromised device | 0.05 | 0.5329 | 0.537 | 0.004087 | [0.00188; 0.006452] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | replay by a compromised device | 0.1 | 0.6347 | 0.638 | 0.003332 | [0.00118; 0.00563] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | replay by a compromised device | 0.2 | 0.856 | 0.859 | 0.003034 | [0.001354; 0.004967] | 1 | 0.9994 |
| Hilversum (NL) | cleanmed | replay by a compromised device | 0.3 | 1.073 | 1.076 | 0.002836 | [0.001095; 0.004833] | 1 | 0.9993 |
| Hilversum (NL) | cleanmed | replay by a compromised device | 0.4 | 1.337 | 1.34 | 0.003105 | [0.001389; 0.004808] | 1 | 0.999 |

P2QC: a trusted operator that applies P2's checks and the P1QC filter to the linkable history of each credential. Coverage: share of the station-hours with a published value (metrics, mean over seeds).

| Region | Truth | Attack (fresh Sybil keys) | Share | Baseline | Baseline MAE (ug/m3) | P2-openreg MAE | Delta P2-openreg - baseline | 95 % CI |
|---|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | P1 | 5.124 | 2.644 | -2.481 | [-6.904; -0.1403] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | P1QC | 4.09 | 2.644 | -1.447 | [-3.91; -0.1294] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | P2 | 1.937 | 2.642 | 0.7044 | [0.5777; 0.8492] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | P1 | 5.222 | 2.734 | -2.487 | [-6.91; -0.1539] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | P1QC | 4.201 | 2.734 | -1.466 | [-3.952; -0.1458] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | P2 | 1.942 | 2.734 | 0.7916 | [0.6615; 0.9455] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | P1 | 5.581 | 3.245 | -2.336 | [-6.195; -0.2597] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | P1QC | 4.773 | 3.245 | -1.528 | [-3.863; -0.2386] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | P2 | 1.988 | 3.184 | 1.195 | [0.9058; 1.528] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | P1 | 6.807 | 3.941 | -2.867 | [-7.709; -0.2802] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | P1QC | 5.817 | 3.941 | -1.876 | [-4.848; -0.263] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | P2 | 2.043 | 3.853 | 1.81 | [1.486; 2.179] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | P1 | 7.769 | 4.113 | -3.656 | [-10.01; -0.2895] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | P1QC | 6.459 | 4.113 | -2.346 | [-6.24; -0.284] |
| Filderstadt (DE) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | P2 | 2.185 | 4.122 | 1.937 | [1.697; 2.227] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | P1 | 4.531 | 2.364 | -2.166 | [-5.971; -0.146] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | P1QC | 3.515 | 2.364 | -1.151 | [-3.054; -0.1246] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | P2 | 1.937 | 2.362 | 0.4242 | [0.3502; 0.5036] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | P1 | 4.586 | 2.408 | -2.178 | [-5.985; -0.1621] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | P1QC | 3.581 | 2.408 | -1.173 | [-3.099; -0.1431] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | P2 | 1.942 | 2.406 | 0.4639 | [0.3884; 0.546] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | P1 | 4.823 | 2.75 | -2.073 | [-5.491; -0.2328] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | P1QC | 3.988 | 2.75 | -1.238 | [-3.105; -0.2015] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | P2 | 1.988 | 2.687 | 0.6986 | [0.5344; 0.8729] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | P1 | 5.718 | 3.244 | -2.474 | [-6.629; -0.2498] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | P1QC | 4.784 | 3.244 | -1.539 | [-3.958; -0.2304] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | P2 | 2.043 | 3.14 | 1.097 | [0.9002; 1.303] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | P1 | 6.549 | 3.441 | -3.107 | [-8.398; -0.2986] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | P1QC | 5.39 | 3.441 | -1.949 | [-5.082; -0.282] |
| Filderstadt (DE) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | P2 | 2.185 | 3.41 | 1.225 | [1.064; 1.395] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | P1 | 2.252 | 1.059 | -1.193 | [-1.704; -0.8589] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | P1QC | 2.012 | 1.059 | -0.9533 | [-1.228; -0.7312] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | P2 | 0.6122 | 1.015 | 0.4026 | [0.3401; 0.4768] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | P1 | 2.663 | 1.584 | -1.079 | [-1.594; -0.7313] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | P1QC | 2.424 | 1.584 | -0.8393 | [-1.119; -0.6303] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | P2 | 0.7399 | 1.505 | 0.7649 | [0.6482; 0.902] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | P1 | 4.295 | 2.261 | -2.034 | [-2.454; -1.624] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | P1QC | 3.214 | 2.261 | -0.9528 | [-1.234; -0.7471] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | P2 | 0.9728 | 2.192 | 1.219 | [1.036; 1.435] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | P1 | 4.428 | 2.818 | -1.611 | [-2.171; -1.215] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | P1QC | 3.737 | 2.818 | -0.9199 | [-1.287; -0.6911] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | P2 | 1.241 | 2.749 | 1.508 | [1.29; 1.758] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | P1 | 4.891 | 3.095 | -1.796 | [-2.549; -1.311] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | P1QC | 4.081 | 3.095 | -0.9867 | [-1.476; -0.706] |
| Filderstadt (DE) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | P2 | 1.542 | 3.066 | 1.525 | [1.364; 1.72] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | P1 | 2.117 | 0.929 | -1.188 | [-1.611; -0.8889] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | P1QC | 1.872 | 0.929 | -0.9427 | [-1.149; -0.7496] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | P2 | 0.6122 | 0.8881 | 0.2759 | [0.2308; 0.3301] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | P1 | 2.445 | 1.339 | -1.106 | [-1.527; -0.8014] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | P1QC | 2.204 | 1.339 | -0.8646 | [-1.07; -0.6787] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | P2 | 0.7399 | 1.263 | 0.5234 | [0.4406; 0.6215] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | P1 | 3.609 | 1.895 | -1.714 | [-2.073; -1.374] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | P1QC | 2.797 | 1.895 | -0.9022 | [-1.108; -0.7313] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | P2 | 0.9728 | 1.819 | 0.8459 | [0.7189; 0.9929] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | P1 | 3.945 | 2.407 | -1.538 | [-1.998; -1.188] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | P1QC | 3.335 | 2.407 | -0.9284 | [-1.205; -0.7324] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | P2 | 1.241 | 2.324 | 1.083 | [0.9227; 1.267] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | P1 | 4.391 | 2.7 | -1.691 | [-2.296; -1.276] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | P1QC | 3.677 | 2.7 | -0.9773 | [-1.349; -0.745] |
| Filderstadt (DE) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | P2 | 1.542 | 2.652 | 1.11 | [0.9892; 1.257] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | P1 | 2.641 | 2.323 | -0.318 | [-0.7837; 0.0007031] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | P1QC | 2.629 | 2.323 | -0.306 | [-0.7597; 0.006578] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.05 | P2 | 2.238 | 2.323 | 0.08555 | [0.02706; 0.156] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | P1 | 2.641 | 2.323 | -0.318 | [-0.7837; 0.0007031] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | P1QC | 2.631 | 2.323 | -0.3082 | [-0.7634; 0.005243] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.1 | P2 | 2.238 | 2.323 | 0.08555 | [0.02706; 0.156] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | P1 | 3.439 | 2.8 | -0.639 | [-1.614; -0.001137] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | P1QC | 3.435 | 2.8 | -0.6353 | [-1.61; 0.003087] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.2 | P2 | 2.253 | 2.8 | 0.547 | [0.2758; 0.8579] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | P1 | 3.554 | 3.015 | -0.5384 | [-1.351; -0.002996] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | P1QC | 3.551 | 3.015 | -0.5356 | [-1.349; 0.0006604] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.3 | P2 | 2.363 | 3.015 | 0.652 | [0.3712; 0.9698] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | P1 | 3.435 | 2.918 | -0.5172 | [-1.292; -0.008561] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | P1QC | 3.433 | 2.918 | -0.515 | [-1.29; -0.00577] |
| Hilversum (NL) | ref | Sybil, 20 copies of a +50 % stream | 0.4 | P2 | 2.572 | 2.918 | 0.3465 | [0.1798; 0.5387] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | P1 | 2.545 | 2.282 | -0.2631 | [-0.6523; 0.001135] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | P1QC | 2.533 | 2.282 | -0.2505 | [-0.6383; 0.007324] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.05 | P2 | 2.238 | 2.282 | 0.04469 | [0.01173; 0.0826] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | P1 | 2.545 | 2.282 | -0.2631 | [-0.6523; 0.001135] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | P1QC | 2.534 | 2.282 | -0.2521 | [-0.6397; 0.006242] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.1 | P2 | 2.238 | 2.282 | 0.04469 | [0.01173; 0.0826] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | P1 | 3.057 | 2.575 | -0.4822 | [-1.208; 0.0009501] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | P1QC | 3.052 | 2.575 | -0.4772 | [-1.203; 0.006037] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.2 | P2 | 2.253 | 2.575 | 0.3221 | [0.1481; 0.5086] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | P1 | 3.222 | 2.796 | -0.426 | [-1.059; -0.00314] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | P1QC | 3.219 | 2.796 | -0.4221 | [-1.055; 0.001047] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.3 | P2 | 2.363 | 2.796 | 0.4332 | [0.2345; 0.6427] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | P1 | 3.213 | 2.803 | -0.4103 | [-1.013; -0.008279] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | P1QC | 3.211 | 2.803 | -0.4076 | [-1.011; -0.00526] |
| Hilversum (NL) | ref | Sybil, 5 copies of a +50 % stream | 0.4 | P2 | 2.572 | 2.803 | 0.2315 | [0.1224; 0.3516] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | P1 | 4.492 | 1.142 | -3.35 | [-4.071; -2.742] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | P1QC | 4.269 | 1.142 | -3.127 | [-3.835; -2.519] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.05 | P2 | 0.5707 | 1.085 | 0.5138 | [0.459; 0.5766] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | P1 | 4.885 | 1.677 | -3.207 | [-3.908; -2.616] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | P1QC | 4.702 | 1.677 | -3.024 | [-3.731; -2.422] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.1 | P2 | 0.679 | 1.562 | 0.8833 | [0.7685; 1.012] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | P1 | 4.856 | 2.352 | -2.504 | [-3.07; -2.011] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | P1QC | 4.716 | 2.352 | -2.364 | [-2.929; -1.863] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.2 | P2 | 1.007 | 2.275 | 1.268 | [1.109; 1.444] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | P1 | 6.28 | 2.873 | -3.407 | [-4.2; -2.714] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | P1QC | 6.069 | 2.873 | -3.196 | [-3.919; -2.543] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.3 | P2 | 1.302 | 2.786 | 1.484 | [1.295; 1.689] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | P1 | 6.953 | 3.09 | -3.863 | [-4.765; -3.093] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | P1QC | 6.667 | 3.09 | -3.577 | [-4.356; -2.881] |
| Hilversum (NL) | cleanmed | Sybil, 20 copies of a +50 % stream | 0.4 | P2 | 1.636 | 3.027 | 1.391 | [1.224; 1.581] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | P1 | 4.404 | 0.9506 | -3.453 | [-4.213; -2.816] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | P1QC | 4.183 | 0.9506 | -3.232 | [-3.979; -2.591] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.05 | P2 | 0.5707 | 0.8913 | 0.3206 | [0.2845; 0.3624] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | P1 | 4.703 | 1.381 | -3.322 | [-4.064; -2.702] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | P1QC | 4.513 | 1.381 | -3.131 | [-3.873; -2.499] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.1 | P2 | 0.679 | 1.258 | 0.5789 | [0.5013; 0.6665] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | P1 | 4.767 | 1.96 | -2.807 | [-3.441; -2.259] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | P1QC | 4.608 | 1.96 | -2.648 | [-3.281; -2.093] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.2 | P2 | 1.007 | 1.866 | 0.8591 | [0.7471; 0.9833] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | P1 | 5.968 | 2.481 | -3.487 | [-4.312; -2.783] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | P1QC | 5.73 | 2.481 | -3.248 | [-4.002; -2.577] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.3 | P2 | 1.302 | 2.373 | 1.071 | [0.929; 1.225] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | P1 | 6.573 | 2.775 | -3.799 | [-4.695; -3.055] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | P1QC | 6.282 | 2.775 | -3.507 | [-4.279; -2.822] |
| Hilversum (NL) | cleanmed | Sybil, 5 copies of a +50 % stream | 0.4 | P2 | 1.636 | 2.685 | 1.049 | [0.9195; 1.195] |

Sybil copies with fresh keys (ml.evaluate --a2-cred fresh). P2-openreg registers every such key, as a lax or colluding registrar would; P2 rejects them at registration; P1 and P1QC accept them (open registration).

## 4. Finding 4: per-cell k-anonymity leaks single devices; a release rule enforced without a curator closes the pairwise leak (RQ4)

| Region | Rule | Devices exposed by differencing two releases | Devices published | Share exposed | Station-hours with a published value (share) | Nowcast MAE against EEA on the covered station-hours (ug/m3) |
|---|---|---|---|---|---|---|
| Filderstadt (DE) | k-anonymity only | 79.0 | 151.0 | 0.5232 | 0.4743 | 3.244 |
| Filderstadt (DE) | Last publication rule | 0.0 | 146.0 | 0 | 0.3451 | 2.088 |
| Filderstadt (DE) | History rule | 0.0 | 146.0 | 0 | 0.3451 | 2.088 |
| Filderstadt (DE) | Parity rule | 0.0 | 146.0 | 0 | 0.3451 | 2.088 |
| Filderstadt (DE) | 7/6 hierarchy, history | 0.0 | 266.0 | 0 | 0.4564 | 1.979 |
| Filderstadt (DE) | 7/6 hierarchy, parity | 0.0 | 266.0 | 0 | 0.4564 | 1.979 |
| Filderstadt (DE) | 7/5 hierarchy, history | 0.0 | 298.0 | 0 | 0.64 | 3.352 |
| Filderstadt (DE) | 7/5 hierarchy, parity | 0.0 | 298.0 | 0 | 0.64 | 3.352 |
| Hilversum (NL) | k-anonymity only | 84.0 | 172.0 | 0.4884 | 0.5011 | 2.461 |
| Hilversum (NL) | Last publication rule | 11.0 | 170.0 | 0.06471 | 0.4405 | 2.384 |
| Hilversum (NL) | History rule | 0.0 | 170.0 | 0 | 0.4405 | 2.384 |
| Hilversum (NL) | Parity rule | 0.0 | 170.0 | 0 | 0.4405 | 2.384 |
| Hilversum (NL) | 7/6 hierarchy, history | 0.0 | 241.0 | 0 | 0.5302 | 2.253 |
| Hilversum (NL) | 7/6 hierarchy, parity | 0.0 | 241.0 | 0 | 0.5302 | 2.253 |
| Hilversum (NL) | 7/5 hierarchy, history | 0.0 | 288.0 | 0 | 0.6528 | 11.85 |
| Hilversum (NL) | 7/5 hierarchy, parity | 0.0 | 288.0 | 0 | 0.6528 | 11.85 |

k_min = 3, H3 resolution 7 unless a fine:coarse hierarchy is given.

| Region | Clip rule | Clip C (ug/m3) | epsilon per release | Seeds | Nowcast MAE against EEA (ug/m3), median | MAE of the noisy against the unnoised cell values |
|---|---|---|---|---|---|---|
| Filderstadt (DE) | p999_train | 685.4 | inf | 5 | 4.288 | 0.2338 |
| Filderstadt (DE) | p999_train | 685.4 | 5.0 | 5 | 16.72 | 37.51 |
| Filderstadt (DE) | p999_train | 685.4 | 2.0 | 5 | 39.28 | 93.5 |
| Filderstadt (DE) | p999_train | 685.4 | 1.0 | 5 | 77.51 | 186.9 |
| Filderstadt (DE) | p999_train | 685.4 | 0.5 | 5 | 154.4 | 373.7 |
| Filderstadt (DE) | p999_train | 685.4 | 0.1 | 5 | 770.8 | 1,869 |
| Filderstadt (DE) | vmax_circuit | 1,000 | inf | 5 | 4.359 | 0 |
| Filderstadt (DE) | vmax_circuit | 1,000 | 5.0 | 5 | 23.61 | 54.52 |
| Filderstadt (DE) | vmax_circuit | 1,000 | 2.0 | 5 | 56.84 | 136.3 |
| Filderstadt (DE) | vmax_circuit | 1,000 | 1.0 | 5 | 112.8 | 272.6 |
| Filderstadt (DE) | vmax_circuit | 1,000 | 0.5 | 5 | 225.1 | 545.2 |
| Filderstadt (DE) | vmax_circuit | 1,000 | 0.1 | 5 | 1,125 | 2,726 |
| Hilversum (NL) | p999_train | 722.8 | inf | 5 | 3.987 | 0.05969 |
| Hilversum (NL) | p999_train | 722.8 | 5.0 | 5 | 20.56 | 34.99 |
| Hilversum (NL) | p999_train | 722.8 | 2.0 | 5 | 49.82 | 87.43 |
| Hilversum (NL) | p999_train | 722.8 | 1.0 | 5 | 98.96 | 174.8 |
| Hilversum (NL) | p999_train | 722.8 | 0.5 | 5 | 197.4 | 349.7 |
| Hilversum (NL) | p999_train | 722.8 | 0.1 | 5 | 985.6 | 1,748 |
| Hilversum (NL) | vmax_circuit | 1,000 | inf | 5 | 4.023 | 0 |
| Hilversum (NL) | vmax_circuit | 1,000 | 5.0 | 5 | 28.02 | 48.38 |
| Hilversum (NL) | vmax_circuit | 1,000 | 2.0 | 5 | 68.69 | 120.9 |
| Hilversum (NL) | vmax_circuit | 1,000 | 1.0 | 5 | 136.8 | 241.9 |
| Hilversum (NL) | vmax_circuit | 1,000 | 0.5 | 5 | 273 | 483.8 |
| Hilversum (NL) | vmax_circuit | 1,000 | 0.1 | 5 | 1,363 | 2,419 |

Comparison baseline only: per-release Laplace noise of scale C / epsilon on every published cell value at k_min = 3, with no composition over releases. p999_train = 99.9th percentile of the training readings, vmax_circuit = the circuit's value bound.

| Region | Rule | Span pair scope | Devices published | Devices exposed by any linear combination of the day's releases |
|---|---|---|---|---|
| Filderstadt (DE) | k-anonymity only | span_1h | 151 | 78 |
| Filderstadt (DE) | k-anonymity only | span_6h | 151 | 79 |
| Filderstadt (DE) | k-anonymity only | span_24h | 151 | 79 |
| Filderstadt (DE) | Last publication rule | span_1h | 146 | 0 |
| Filderstadt (DE) | Last publication rule | span_6h | 146 | 0 |
| Filderstadt (DE) | Last publication rule | span_24h | 146 | 0 |
| Filderstadt (DE) | Parity rule | span_1h | 146 | 0 |
| Filderstadt (DE) | Parity rule | span_6h | 146 | 0 |
| Filderstadt (DE) | Parity rule | span_24h | 146 | 0 |
| Filderstadt (DE) | History rule | span_1h | 146 | 0 |
| Filderstadt (DE) | History rule | span_6h | 146 | 0 |
| Filderstadt (DE) | History rule | span_24h | 146 | 0 |
| Filderstadt (DE) | 7/6 hierarchy, parity rule | span_1h | 266 | 0 |
| Filderstadt (DE) | 7/6 hierarchy, parity rule | span_6h | 266 | 3 |
| Filderstadt (DE) | 7/6 hierarchy, parity rule | span_24h | 266 | 4 |
| Filderstadt (DE) | 7/6 hierarchy, history rule | span_1h | 266 | 0 |
| Filderstadt (DE) | 7/6 hierarchy, history rule | span_6h | 266 | 3 |
| Filderstadt (DE) | 7/6 hierarchy, history rule | span_24h | 266 | 4 |
| Hilversum (NL) | k-anonymity only | span_1h | 172 | 83 |
| Hilversum (NL) | k-anonymity only | span_6h | 172 | 83 |
| Hilversum (NL) | k-anonymity only | span_24h | 172 | 84 |
| Hilversum (NL) | Last publication rule | span_1h | 170 | 4 |
| Hilversum (NL) | Last publication rule | span_6h | 170 | 5 |
| Hilversum (NL) | Last publication rule | span_24h | 170 | 6 |
| Hilversum (NL) | Parity rule | span_1h | 170 | 1 |
| Hilversum (NL) | Parity rule | span_6h | 170 | 1 |
| Hilversum (NL) | Parity rule | span_24h | 170 | 6 |
| Hilversum (NL) | History rule | span_1h | 170 | 1 |
| Hilversum (NL) | History rule | span_6h | 170 | 1 |
| Hilversum (NL) | History rule | span_24h | 170 | 1 |
| Hilversum (NL) | 7/6 hierarchy, parity rule | span_1h | 241 | 0 |
| Hilversum (NL) | 7/6 hierarchy, parity rule | span_6h | 241 | 0 |
| Hilversum (NL) | 7/6 hierarchy, parity rule | span_24h | 241 | 5 |
| Hilversum (NL) | 7/6 hierarchy, history rule | span_1h | 241 | 0 |
| Hilversum (NL) | 7/6 hierarchy, history rule | span_6h | 241 | 0 |
| Hilversum (NL) | 7/6 hierarchy, history rule | span_24h | 241 | 0 |

## 5. Discussion: what a recent GPU changes (RTX PRO 6000, shared machine)

| Bench | Clean reps | Verified | Repeated for a foreign GPU process | Time median (ms) | Time basis | Witness median (ms) | Background CPU, median (max) cores |
|---|---|---|---|---|---|---|---|
| c2_b10.groth16.icicle-cold | 30 | 30 | 0 | 655.2 | wall time of one call | 622.7 | 0.0075 (0.274) |
| c2_b10.groth16.icicle-warm | 30 | 30 | 0 | 361.4 | in-process, second proof in one process | 622.9 | 0.0135 (0.086) |
| c2_b1024.risc0.gpu | 30 | 30 | 0 | 3,607 | wall time of one call | 44.46 | 0.0245 (1.663) |
| c2_b12.groth16.icicle-cold | 30 | 30 | 0 | 2,087 | wall time of one call | 2,211 | 0.011 (1.672) |
| c2_b12.groth16.icicle-warm | 30 | 30 | 0 | 1,370 | in-process, second proof in one process | 2,205 | 0.026 (0.078) |
| c2_b16.risc0.gpu | 30 | 30 | 0 | 542 | wall time of one call | 24.06 | 0.0165 (0.693) |
| c2_b256.risc0.gpu | 30 | 30 | 0 | 1,059 | wall time of one call | 24.24 | 0.012 (0.192) |
| c2_b32.risc0.gpu | 30 | 30 | 0 | 551.8 | wall time of one call | 24.07 | 0.016 (0.132) |
| c2_b4.groth16.icicle-cold | 30 | 30 | 0 | 177.6 | wall time of one call | 84.97 | 0.013 (0.786) |
| c2_b4.groth16.icicle-warm | 30 | 30 | 0 | 28.46 | in-process, second proof in one process | 84.98 | 0.03 (0.374) |
| c2_b4096.risc0.gpu | 30 | 30 | 0 | 13,144 | wall time of one call | 115.9 | 0.024 (0.765) |
| c2_b5.groth16.icicle-cold | 30 | 30 | 0 | 187.3 | wall time of one call | 94.84 | 0.024 (0.297) |
| c2_b5.groth16.icicle-warm | 30 | 30 | 0 | 33.88 | in-process, second proof in one process | 94.82 | 0.0025 (0.178) |
| c2_b6.groth16.icicle-cold | 30 | 30 | 0 | 198.7 | wall time of one call | 105.7 | 0.0115 (0.467) |
| c2_b6.groth16.icicle-warm | 30 | 30 | 0 | 42.7 | in-process, second proof in one process | 110.4 | 1.145 (2.2) |
| c2_b64.risc0.gpu | 30 | 30 | 0 | 633.1 | wall time of one call | 23.96 | 0.013 (0.192) |
| c2_b8.groth16.icicle-cold | 30 | 30 | 0 | 299.8 | wall time of one call | 217.1 | 0.0225 (0.289) |
| c2_b8.groth16.icicle-warm | 30 | 30 | 0 | 108.5 | in-process, second proof in one process | 217.2 | 0.01 (0.215) |
| c3a_k144.groth16.icicle-cold | 30 | 30 | 0 | 228.5 | wall time of one call | 176.3 | 0.018 (0.351) |
| c3a_k144.groth16.icicle-warm | 30 | 30 | 0 | 65.14 | in-process, second proof in one process | 176.5 | 0.021 (0.274) |
| c3g_k144.groth16.icicle-cold | 30 | 30 | 0 | 352.2 | wall time of one call | 360 | 1.04 (2.003) |
| c3g_k144.groth16.icicle-warm | 30 | 30 | 0 | 146.3 | in-process, second proof in one process | 358.8 | 0.0095 (0.398) |
| c3p_k144.groth16.icicle-cold | 30 | 30 | 0 | 228.9 | wall time of one call | 166.4 | 0.0185 (0.373) |
| c3p_k144.groth16.icicle-warm | 30 | 30 | 0 | 64.23 | in-process, second proof in one process | 175.7 | 0.019 (0.262) |
| c3r_k144.groth16.icicle-cold | 30 | 30 | 0 | 228.6 | wall time of one call | 171.3 | 0.0075 (0.16) |
| c3r_k144.groth16.icicle-warm | 30 | 30 | 0 | 64.33 | in-process, second proof in one process | 175.5 | 0.0175 (0.289) |
| c3r_k144.risc0.gpu | 30 | 30 | 0 | 612.8 | wall time of one call | 23.87 | 0.0105 (0.129) |
| e2_v2_n10.risc0.gpu | 5 | 5 | 0 | 2,846 | wall time of one call | | 0.03 (0.101) |
| e2_v2_n100.risc0.gpu | 5 | 5 | 0 | 23,758 | wall time of one call | | 0.028 (0.033) |
| e2_v2_n1000.risc0.gpu | 5 | 5 | 0 | 237,405 | wall time of one call | | 0.113 (0.113) |
| e2_v2c2_n10.risc0.gpu | 5 | 5 | 0 | 3,088 | wall time of one call | | 0.021 (0.031) |
| e2_v2c2_n100.risc0.gpu | 5 | 5 | 0 | 24,331 | wall time of one call | | 0.028 (0.031) |
| e2_v2c2_n1000.risc0.gpu | 5 | 5 | 0 | 242,406 | wall time of one call | | 0.111 (0.112) |

Never divided by server numbers. RISC Zero total cycles equal the server's for every circuit.

| Region | Quantity | Central | Low to high | Basis | Note |
|---|---|---|---|---|---|
| de-filderstadt | zkvm_risc0_c2_s_per_proof | 0.542 | 0.542 to 0.542 | derived | B=16 for 100.0% |
| de-filderstadt | zkvm_risc0_c3_s_per_proof | 0.6128 | 0.6128 to 0.6128 | measured | C3-rule K=144 |
| de-filderstadt | zkvm_risc0_busy_s_per_window_mean | 20.43 | 20.43 to 20.43 | derived | 31.71 published cells per window, one alert proof per cell per hour |
| de-filderstadt | zkvm_risc0_busy_share_mean | 0.03404 | 0.03404 to 0.03404 | derived | one GPU |
| de-filderstadt | zkvm_risc0_busy_share_max | 0.03972 | 0.03972 to 0.03972 | derived | largest number of published cells in one window (37) |
| de-filderstadt | groth16_icicle_c2_s_per_proof | 0.1134 | 0.1134 to 0.1134 | derived | B=16 for 100.0% |
| de-filderstadt | groth16_icicle_c3_s_per_proof | 0.2398 | 0.2398 to 0.2398 | measured | C3-rule K=144 |
| de-filderstadt | groth16_icicle_busy_s_per_window_mean | 4.865 | 4.865 to 4.865 | derived | 31.71 published cells per window, one alert proof per cell per hour |
| de-filderstadt | groth16_icicle_busy_share_mean | 0.008109 | 0.008109 to 0.008109 | derived | one GPU |
| de-filderstadt | groth16_icicle_busy_share_max | 0.00946 | 0.00946 to 0.00946 | derived | largest number of published cells in one window (37) |
| de-filderstadt | e2_v2_s_at_readings_mean | 70.78 | 70.78 to 70.78 | INTERPOLATED | N = 298.1 readings per window, linear between measured N = 100 and 1000 |
| de-filderstadt | e2_v2_fits_window_mean | 1 | 1 to 1 | derived | 70.8 s against the 600 s window |
| de-filderstadt | e2_v2_s_at_readings_max | 77.88 | 77.88 to 77.88 | INTERPOLATED | N = 328.0 readings per window, linear between measured N = 100 and 1000 |
| de-filderstadt | e2_v2_fits_window_max | 1 | 1 to 1 | derived | 77.9 s against the 600 s window |
| de-filderstadt | e2_v2c2_s_at_readings_mean | 72.32 | 72.32 to 72.32 | INTERPOLATED | N = 298.1 readings per window, linear between measured N = 100 and 1000 |
| de-filderstadt | e2_v2c2_fits_window_mean | 1 | 1 to 1 | derived | 72.3 s against the 600 s window |
| de-filderstadt | e2_v2c2_s_at_readings_max | 79.58 | 79.58 to 79.58 | INTERPOLATED | N = 328.0 readings per window, linear between measured N = 100 and 1000 |
| de-filderstadt | e2_v2c2_fits_window_max | 1 | 1 to 1 | derived | 79.6 s against the 600 s window |
| de-filderstadt | e2_ws_v2_s_at_readings_mean | 2,016 | 2,016 to 2,016 | INTERPOLATED | N = 298.1 readings per window, linear between measured N = 100 and 1000, server CPU |
| de-filderstadt | e2_ws_v2_share_of_window_mean | 3.359 | 3.359 to 3.359 | derived | 2015.6 s against the 600 s window, server CPU |
| de-filderstadt | e2_ws_v2_s_at_readings_max | 2,218 | 2,218 to 2,218 | INTERPOLATED | N = 328.0 readings per window, linear between measured N = 100 and 1000, server CPU |
| de-filderstadt | e2_ws_v2_share_of_window_max | 3.696 | 3.696 to 3.696 | derived | 2217.8 s against the 600 s window, server CPU |
| de-filderstadt | e2_ws_v2c2_s_at_readings_mean | 2,085 | 2,085 to 2,085 | INTERPOLATED | N = 298.1 readings per window, linear between measured N = 100 and 1000, server CPU |
| de-filderstadt | e2_ws_v2c2_share_of_window_mean | 3.474 | 3.474 to 3.474 | derived | 2084.6 s against the 600 s window, server CPU |
| de-filderstadt | e2_ws_v2c2_s_at_readings_max | 2,293 | 2,293 to 2,293 | INTERPOLATED | N = 328.0 readings per window, linear between measured N = 100 and 1000, server CPU |
| de-filderstadt | e2_ws_v2c2_share_of_window_max | 3.822 | 3.822 to 3.822 | derived | 2293.4 s against the 600 s window, server CPU |
| de-filderstadt | e2_ws_v1_one_core_s_at_readings_mean | 6.38 | 6.38 to 6.38 | INTERPOLATED | N = 298.1 readings per window, linear between measured N = 100 and 1000, server CPU |
| de-filderstadt | e2_ws_v1_one_core_share_of_window_mean | 0.01063 | 0.01063 to 0.01063 | derived | 6.4 s against the 600 s window, server CPU |
| de-filderstadt | e2_ws_v1_one_core_s_at_readings_max | 7.02 | 7.02 to 7.02 | INTERPOLATED | N = 328.0 readings per window, linear between measured N = 100 and 1000, server CPU |
| de-filderstadt | e2_ws_v1_one_core_share_of_window_max | 0.0117 | 0.0117 to 0.0117 | derived | 7.0 s against the 600 s window, server CPU |
| de-filderstadt | zkvm_gpu_seconds_per_sensor_month | 222.3 | 222.3 to 222.3 | derived | C2 + C3 RISC Zero on one GPU |
| de-filderstadt | zkvm_aggregator_usd_gpu | 0.2077 | 0.1661 to 0.2077 | derived | GPU seconds x rented instance price (S15 central/high, S16 low), charged only while busy |
| de-filderstadt | zkvm_aggregator_usd_cpu_ws | 7.381 | 3.69 to 11.07 | E9 | same C2 + C3 on the 56-core server, rented core-hour price (PQ-native-R0) |
| de-filderstadt | pq_native_r0_total_usd_cpu_aggregator | 9.643 | 5.158 to 14.1 | E9 | VN tariff |
| de-filderstadt | pq_native_r0_total_usd_gpu_aggregator | 2.47 | 1.634 to 3.232 | derived | E9 total with the C2 + C3 proving replaced by the GPU cost; device C1 and verification unchanged |
| de-filderstadt | pq_native_r0_device_usd | 2.147 | 1.41 to 2.852 | E9 | C1 on the device stays on CPU (no GPU on a sensor) |
| de-filderstadt | PQ-native-P3_total_usd | 0.1056 | 0.05284 to 0.1583 | E9 | reference, VN tariff |
| de-filderstadt | CL-native_total_usd | 0.1068 | 0.05403 to 0.1595 | E9 | reference, VN tariff |
| de-filderstadt | PQ-native-PK_total_usd | 2.004 | 1.003 to 3.006 | E9 | reference, VN tariff |
| de-filderstadt | PQ-native-PK_total_usd_gpu_c3 | 0.5479 | 0.2845 to 0.8046 | derived | ProveKit C2 on CPU, its RISC Zero C3 stand-in on the GPU |
| nl-hilversum-j-gerardtsweg | zkvm_risc0_c2_s_per_proof | 0.5425 | 0.5425 to 0.5425 | derived | B=16 for 94.8%, B=32 for 5.2% |
| nl-hilversum-j-gerardtsweg | zkvm_risc0_c3_s_per_proof | 0.6128 | 0.6128 to 0.6128 | measured | C3-rule K=144 |
| nl-hilversum-j-gerardtsweg | zkvm_risc0_busy_s_per_window_mean | 16.19 | 16.19 to 16.19 | derived | 25.12 published cells per window, one alert proof per cell per hour |
| nl-hilversum-j-gerardtsweg | zkvm_risc0_busy_share_mean | 0.02698 | 0.02698 to 0.02698 | derived | one GPU |
| nl-hilversum-j-gerardtsweg | zkvm_risc0_busy_share_max | 0.03223 | 0.03223 to 0.03223 | derived | largest number of published cells in one window (30) |
| nl-hilversum-j-gerardtsweg | groth16_icicle_c2_s_per_proof | 0.1142 | 0.1142 to 0.1142 | derived | B=16 for 94.8%, B=32 for 5.2% |
| nl-hilversum-j-gerardtsweg | groth16_icicle_c3_s_per_proof | 0.2398 | 0.2398 to 0.2398 | measured | C3-rule K=144 |
| nl-hilversum-j-gerardtsweg | groth16_icicle_busy_s_per_window_mean | 3.873 | 3.873 to 3.873 | derived | 25.12 published cells per window, one alert proof per cell per hour |
| nl-hilversum-j-gerardtsweg | groth16_icicle_busy_share_mean | 0.006455 | 0.006455 to 0.006455 | derived | one GPU |
| nl-hilversum-j-gerardtsweg | groth16_icicle_busy_share_max | 0.00771 | 0.00771 to 0.00771 | derived | largest number of published cells in one window (30) |
| nl-hilversum-j-gerardtsweg | e2_v2_s_at_readings_mean | 64.14 | 64.14 to 64.14 | INTERPOLATED | N = 270.1 readings per window, linear between measured N = 100 and 1000 |
| nl-hilversum-j-gerardtsweg | e2_v2_fits_window_mean | 1 | 1 to 1 | derived | 64.1 s against the 600 s window |
| nl-hilversum-j-gerardtsweg | e2_v2_s_at_readings_max | 68.62 | 68.62 to 68.62 | INTERPOLATED | N = 289.0 readings per window, linear between measured N = 100 and 1000 |
| nl-hilversum-j-gerardtsweg | e2_v2_fits_window_max | 1 | 1 to 1 | derived | 68.6 s against the 600 s window |
| nl-hilversum-j-gerardtsweg | e2_v2c2_s_at_readings_mean | 65.55 | 65.55 to 65.55 | INTERPOLATED | N = 270.1 readings per window, linear between measured N = 100 and 1000 |
| nl-hilversum-j-gerardtsweg | e2_v2c2_fits_window_mean | 1 | 1 to 1 | derived | 65.6 s against the 600 s window |
| nl-hilversum-j-gerardtsweg | e2_v2c2_s_at_readings_max | 70.13 | 70.13 to 70.13 | INTERPOLATED | N = 289.0 readings per window, linear between measured N = 100 and 1000 |
| nl-hilversum-j-gerardtsweg | e2_v2c2_fits_window_max | 1 | 1 to 1 | derived | 70.1 s against the 600 s window |
| nl-hilversum-j-gerardtsweg | e2_ws_v2_s_at_readings_mean | 1,827 | 1,827 to 1,827 | INTERPOLATED | N = 270.1 readings per window, linear between measured N = 100 and 1000, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2_share_of_window_mean | 3.045 | 3.045 to 3.045 | derived | 1826.9 s against the 600 s window, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2_s_at_readings_max | 1,954 | 1,954 to 1,954 | INTERPOLATED | N = 289.0 readings per window, linear between measured N = 100 and 1000, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2_share_of_window_max | 3.257 | 3.257 to 3.257 | derived | 1954.3 s against the 600 s window, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2c2_s_at_readings_mean | 1,890 | 1,890 to 1,890 | INTERPOLATED | N = 270.1 readings per window, linear between measured N = 100 and 1000, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2c2_share_of_window_mean | 3.15 | 3.15 to 3.15 | derived | 1889.8 s against the 600 s window, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2c2_s_at_readings_max | 2,021 | 2,021 to 2,021 | INTERPOLATED | N = 289.0 readings per window, linear between measured N = 100 and 1000, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v2c2_share_of_window_max | 3.369 | 3.369 to 3.369 | derived | 2021.4 s against the 600 s window, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v1_one_core_s_at_readings_mean | 5.783 | 5.783 to 5.783 | INTERPOLATED | N = 270.1 readings per window, linear between measured N = 100 and 1000, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v1_one_core_share_of_window_mean | 0.009638 | 0.009638 to 0.009638 | derived | 5.8 s against the 600 s window, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v1_one_core_s_at_readings_max | 6.186 | 6.186 to 6.186 | INTERPOLATED | N = 289.0 readings per window, linear between measured N = 100 and 1000, server CPU |
| nl-hilversum-j-gerardtsweg | e2_ws_v1_one_core_share_of_window_max | 0.01031 | 0.01031 to 0.01031 | derived | 6.2 s against the 600 s window, server CPU |
| nl-hilversum-j-gerardtsweg | zkvm_gpu_seconds_per_sensor_month | 166.9 | 166.9 to 166.9 | derived | C2 + C3 RISC Zero on one GPU |
| nl-hilversum-j-gerardtsweg | zkvm_aggregator_usd_gpu | 0.1559 | 0.1247 to 0.1559 | derived | GPU seconds x rented instance price (S15 central/high, S16 low), charged only while busy |
| nl-hilversum-j-gerardtsweg | zkvm_aggregator_usd_cpu_ws | 5.54 | 2.77 to 8.31 | E9 | same C2 + C3 on the 56-core server, rented core-hour price (PQ-native-R0) |
| nl-hilversum-j-gerardtsweg | pq_native_r0_total_usd_cpu_aggregator | 7.471 | 4.025 to 10.89 | E9 | VN tariff |
| nl-hilversum-j-gerardtsweg | pq_native_r0_total_usd_gpu_aggregator | 2.087 | 1.38 to 2.736 | derived | E9 total with the C2 + C3 proving replaced by the GPU cost; device C1 and verification unchanged |
| nl-hilversum-j-gerardtsweg | pq_native_r0_device_usd | 1.844 | 1.211 to 2.449 | E9 | C1 on the device stays on CPU (no GPU on a sensor) |
| nl-hilversum-j-gerardtsweg | PQ-native-P3_total_usd | 0.08063 | 0.04037 to 0.1209 | E9 | reference, VN tariff |
| nl-hilversum-j-gerardtsweg | CL-native_total_usd | 0.08197 | 0.04154 to 0.1223 | E9 | reference, VN tariff |
| nl-hilversum-j-gerardtsweg | PQ-native-PK_total_usd | 1.511 | 0.7561 to 2.266 | E9 | reference, VN tariff |
| nl-hilversum-j-gerardtsweg | PQ-native-PK_total_usd_gpu_c3 | 0.4181 | 0.2171 to 0.6141 | derived | ProveKit C2 on CPU, its RISC Zero C3 stand-in on the GPU |
| both | v1_usd_per_1000_receipts_all_nodes | 0.002282 | 0.001141 to 0.003423 | derived | V1 N=1000 on one server core 21.39 s (median), x 4 nodes, rented core-hour price |
| both | v2_usd_per_1000_receipts_gpu | 0.2218 | 0.1774 to 0.2218 | derived | V2 N=1000 on the GPU 237.4 s (median), rented GPU instance price |

GPU time priced at AWS g7e.2xlarge on-demand 3.36312 USD/h (low: RunPod 2.69 USD/h), charged only while busy; the CPU comparison uses the E9 rented core-hour price.

## 6. Ho Chi Minh City: costed deployment scenario (MODEL from measured costs)

City: 1,312 H3 res-7 cells over the city area of Resolution 202/2025/QH15; 7 automatic reference stations, one per 967.5 km2 and 2,000,371 residents. Source:, [hcmc] (S17, S18).

| Template region | Sensors (scenario level) | Machine, path | Machines needed | USD per sensor-month | Settlement basis | USD per month, city | USD per resident per year |
|---|---|---|---|---|---|---|---|
| Filderstadt (DE) | 1000 | server CPU, CL-native | 1 | 0.1067 | template value (spread only) | 106.7 | 0.000091 |
| Filderstadt (DE) | 1000 | server CPU, PQ-native-P3 | 1 | 0.1055 | template value (spread only) | 105.5 | 0.00009 |
| Filderstadt (DE) | 1000 | server CPU, PQ-native-R0 | 2 | 9.639 | template value (spread only) | 9,639 | 0.00826 |
| Filderstadt (DE) | 1000 | GPU, RISC Zero C2 + C3 | 1 | 2.47 | template value (spread only) | 2,470 | 0.002116 |
| Filderstadt (DE) | 1000 | GPU, Groth16 ICICLE | 1 | 0.05973 | template value (spread only) | 59.73 | 0.000051 |
| Filderstadt (DE) | 10000 | server CPU, CL-native | 1 | 0.1483 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 1,483 | 0.001271 |
| Filderstadt (DE) | 10000 | server CPU, PQ-native-P3 | 1 | 0.1434 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 1,434 | 0.001229 |
| Filderstadt (DE) | 10000 | server CPU, PQ-native-R0 | 27 | 12.72 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 127,181 | 0.109 |
| Filderstadt (DE) | 10000 | GPU, RISC Zero C2 + C3 | 2 | 2.596 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 25,963 | 0.02225 |
| Filderstadt (DE) | 10000 | GPU, Groth16 ICICLE | 1 | 0.08066 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 806.6 | 0.000691 |
| Filderstadt (DE) | 100000 | server CPU, CL-native | 2 | 0.0484 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 4,841 | 0.004148 |
| Filderstadt (DE) | 100000 | server CPU, PQ-native-P3 | 1 | 0.02683 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 2,683 | 0.002299 |
| Filderstadt (DE) | 100000 | server CPU, PQ-native-R0 | 72 | 4.951 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 495,056 | 0.4243 |
| Filderstadt (DE) | 100000 | GPU, RISC Zero C2 + C3 | 2 | 2.217 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 221,735 | 0.19 |
| Filderstadt (DE) | 100000 | GPU, Groth16 ICICLE | 1 | 0.02203 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 2,203 | 0.001888 |
| Hilversum (NL) | 1000 | server CPU, CL-native | 1 | 0.08197 | template value (spread only) | 81.97 | 0.00007 |
| Hilversum (NL) | 1000 | server CPU, PQ-native-P3 | 1 | 0.08063 | template value (spread only) | 80.63 | 0.000069 |
| Hilversum (NL) | 1000 | server CPU, PQ-native-R0 | 2 | 7.471 | template value (spread only) | 7,471 | 0.006403 |
| Hilversum (NL) | 1000 | GPU, RISC Zero C2 + C3 | 1 | 2.087 | template value (spread only) | 2,087 | 0.001789 |
| Hilversum (NL) | 1000 | GPU, Groth16 ICICLE | 1 | 0.04607 | template value (spread only) | 46.06 | 0.000039 |
| Hilversum (NL) | 10000 | server CPU, CL-native | 1 | 0.06178 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 617.9 | 0.000529 |
| Hilversum (NL) | 10000 | server CPU, PQ-native-P3 | 1 | 0.05918 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 591.8 | 0.000507 |
| Hilversum (NL) | 10000 | server CPU, PQ-native-R0 | 11 | 5.839 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 58,394 | 0.05004 |
| Hilversum (NL) | 10000 | GPU, RISC Zero C2 + C3 | 1 | 2.017 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 20,168 | 0.01728 |
| Hilversum (NL) | 10000 | GPU, Groth16 ICICLE | 1 | 0.03489 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 348.9 | 0.000299 |
| Hilversum (NL) | 100000 | server CPU, CL-native | 1 | 0.03698 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 3,698 | 0.003169 |
| Hilversum (NL) | 100000 | server CPU, PQ-native-P3 | 1 | 0.02397 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 2,397 | 0.002054 |
| Hilversum (NL) | 100000 | server CPU, PQ-native-R0 | 52 | 3.847 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 384,720 | 0.3297 |
| Hilversum (NL) | 100000 | GPU, RISC Zero C2 + C3 | 2 | 1.905 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 190,529 | 0.1633 |
| Hilversum (NL) | 100000 | GPU, Groth16 ICICLE | 1 | 0.01832 | template value x published cell-windows per sensor relative to the template (proof size growth with larger B not modelled) | 1,832 | 0.00157 |

MODEL: the network spreads over new cells at the template's density until it covers the city's cells, then grows denser. Sensor hardware, dedicated servers and staff are not included.
