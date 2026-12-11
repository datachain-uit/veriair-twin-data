# Calibration of the citizen sensors

The article calibrates every 10-minute PM2.5 reading with one public linear model fitted on co-located pairs of Filderstadt and applies the same fits unchanged to Hilversum.

- Model: `a + b pm25_raw + c rh_used + d pm25_raw rh_used, clipped to [0, 1000]`, with `pm25_raw` the cleaned sensor value in ug/m3 and `rh_used` the relative humidity in %. Readings without humidity use `a + b pm25_raw, clipped to [0, 1000] (rows without rh_used)`.
- Fit: ordinary least squares, all sensor types pooled, on station-hour pairs at H3 resolution 8 (the hourly mean of the readings in the H3 cell of each EEA station against that station). Each fit uses only the training spans of its split or seasonal fold, so no test or validation hour enters a fit.

| Fit set | a | b | c | d | Pairs | R2 of the fit | RMSE of the fit (ug/m3) | Fallback a | Fallback b |
|---|---|---|---|---|---|---|---|---|---|
| default split (training 2025-11-01 to 2026-07-01) | 3.2653 | 2.1195 | 0.005883 | -0.014620 | 16885 | 0.534 | 4.86 | 4.4720 | 0.6638 |
| fold djf | 2.8273 | 1.6505 | 0.009915 | -0.009834 | 19437 | 0.478 | 3.82 | 4.0257 | 0.7407 |
| fold mam | 3.1757 | 1.7425 | 0.004370 | -0.010458 | 23020 | 0.529 | 4.29 | 4.1575 | 0.7107 |
| fold jja | 2.0303 | 2.1463 | 0.015329 | -0.014909 | 19173 | 0.527 | 4.79 | 3.9871 | 0.6660 |
| fold son | 2.8301 | 1.9500 | 0.011557 | -0.012954 | 20046 | 0.540 | 4.58 | 4.4812 | 0.6681 |

## Diagnostic comparison of candidate models

The candidate used by the article is `lin4_raw_rh`. The other rows are diagnostics computed before the choice, with coefficients fitted at H3 resolution 7.

Diagnostic only: the processed data are unchanged. Pairs are station-hours (hourly mean of the 10-minute readings in the station's H3 cell, valid reference only). Table: H3 res 7 (E5 grid), all sensor types pooled. Bias = sensor minus reference (ug/m3). Coefficients and the test columns: fit on the train split (Nov 2025 to Jun 2026), scored on the test split (Sep to Oct 2026). Fold columns: fit on the training spans of each seasonal fold, scored on its test block, so every number in the table is out of sample. Full results, res 8 and per sensor type: calib_<region>.csv /.json; RH: calib_rh_<region>.csv.

## de-filderstadt

- Pairs at res 7: 62661 station-hours, 11 stations (train 39550, val 11701, test 11410).
- meta.json kappa_fit_train PM2.5 (res 8): kappa 0.15, s 0.340, n 16858; recomputed: kappa 0.15, s 0.340, n 16858 (equal); kappa used in processing: {'pm10': 0.3, 'pm25': 0.3}.
- rh_used > 95 %: all_rows: 44.3 % of rows (djf 60.5 %), mean 1/C 0.511; coloc_r7: 49.2 % of rows (djf 64.2 %), mean 1/C 0.479.

| candidate | coefficients (train split) | test bias | test MAE | test R2 | MAE djf | MAE mam | MAE jja | MAE son | djf bias | djf R2 | djf s<2 & ref>15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| raw | - | -2.86 | 4.26 | -2.782 | 7.89 | 6.59 | 6.19 | 4.26 | -5.55 | 0.166 | 0.021 |
| processed | - | -4.82 | 5.57 | -2.555 | 10.43 | 7.73 | 6.85 | 5.57 | -10.34 | -0.200 | 0.039 |
| kappa_fit | kappa 0.04, s 0.365 | -3.57 | 4.68 | -2.654 | 8.28 | 6.87 | 6.45 | 4.68 | -6.61 | 0.145 | 0.022 |
| kappa_fit_scaled | kappa 0.04, s 0.365 | 1.50 | 4.48 | -20.206 | 9.12 | 5.32 | 6.80 | 4.50 | 5.61 | -0.573 | 0.007 |
| lin3_raw_rh | a 10.32, b 0.5126, c -0.03498 | 2.90 | 3.78 | -0.741 | 6.99 | 4.53 | 4.21 | 3.62 | -4.43 | 0.013 | 0.000 |
| lin3_raw_rhcap95 | a 10.32, b 0.512, c -0.03604 | 2.91 | 3.78 | -0.737 | 6.99 | 4.53 | 4.20 | 3.62 | -4.43 | 0.013 | 0.000 |
| lin3_pm25_rh | a 6.696, b 1.029, c 0.01873 | 3.42 | 4.25 | -1.949 | 7.37 | 4.73 | 4.52 | 4.09 | -4.84 | -0.049 | 0.000 |
| lin4_raw_rh | a 9.648, b 0.6851, c -0.02659, d -0.002014 | 2.93 | 3.80 | -0.901 | 6.86 | 4.57 | 4.26 | 3.63 | -4.18 | 0.039 | 0.000 |
| lin4_raw_rhcap95 | a 9.927, b 0.6161, c -0.03098, d -0.001252 | 2.93 | 3.79 | -0.825 | 6.87 | 4.58 | 4.24 | 3.62 | -4.21 | 0.037 | 0.000 |
| lin4_pm25_rh | a 10.09, b -0.1968, c -0.03113, d 0.02091 | 3.05 | 3.97 | -1.646 | 7.23 | 4.73 | 4.38 | 3.81 | -4.70 | -0.017 | 0.000 |

## nl-hilversum-j-gerardtsweg

- Pairs at res 7: 26164 station-hours, 4 stations (train 18016, val 3916, test 4232).
- meta.json kappa_fit_train PM2.5 (res 8): kappa 0.09, s 0.339, n 1457; recomputed: kappa 0.09, s 0.339, n 1457 (equal); kappa used in processing: {'pm10': 0.3, 'pm25': 0.3}.
- rh_used > 95 %: all_rows: 45.2 % of rows (djf 63.2 %), mean 1/C 0.470; coloc_r7: 62.3 % of rows (djf 76.0 %), mean 1/C 0.369.

| candidate | coefficients (train split) | test bias | test MAE | test R2 | MAE djf | MAE mam | MAE jja | MAE son | djf bias | djf R2 | djf s<2 & ref>15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| raw | - | -3.80 | 4.62 | -0.501 | 7.68 | 7.06 | 4.26 | 4.62 | -6.77 | 0.025 | 0.055 |
| processed | - | -6.03 | 6.23 | -1.270 | 11.61 | 8.69 | 4.85 | 6.23 | -11.54 | -0.656 | 0.116 |
| kappa_fit | kappa 0.09, s 0.224 | -5.25 | 5.59 | -0.829 | 12.51 | 9.14 | 4.91 | 5.75 | -12.49 | -0.877 | 0.249 |
| kappa_fit_scaled | kappa 0.09, s 0.224 | -0.10 | 5.15 | -2.359 | 11.52 | 16.33 | 7.04 | 5.15 | 4.76 | -1.200 | 0.025 |
| lin3_raw_rh | a 2.582, b 0.6786, c 0.0496 | 2.62 | 3.99 | -0.031 | 6.89 | 5.19 | 4.32 | 4.25 | -5.00 | -0.017 | 0.000 |
| lin3_raw_rhcap95 | a 2.066, b 0.6785, c 0.05741 | 2.62 | 3.98 | -0.029 | 6.88 | 5.19 | 4.30 | 4.24 | -4.98 | -0.016 | 0.000 |
| lin3_pm25_rh | a -1.277, b 0.7742, c 0.1162 | 3.75 | 5.17 | -0.432 | 7.52 | 5.58 | 4.21 | 5.29 | -5.64 | -0.174 | 0.000 |
| lin4_raw_rh | a 6.304, b -0.9498, c -0.0004274, d 0.01892 | 2.22 | 3.75 | -0.071 | 5.78 | 4.83 | 4.20 | 3.58 | -3.00 | 0.230 | 0.000 |
| lin4_raw_rhcap95 | a 5.935, b -1.08, c 0.003745, d 0.02116 | 2.22 | 3.75 | -0.067 | 5.78 | 4.84 | 4.22 | 3.58 | -2.98 | 0.234 | 0.000 |
| lin4_pm25_rh | a 5.703, b -3.992, c 0.009655, d 0.07571 | 2.26 | 3.75 | -0.004 | 6.04 | 4.93 | 4.17 | 3.59 | -3.84 | 0.191 | 0.000 |
