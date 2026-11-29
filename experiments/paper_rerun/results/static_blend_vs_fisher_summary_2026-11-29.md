# Static Blend vs. BioDINO-Edge (Fisher + Ledoit-Wolf) & 50-Episode PlantDoc 27-Way Stress Test

Generated: `2026-11-29` | Seed base: `42` | Scale: `20.0` | `w_base=0.65` | `w_lda=0.75`

## 1. PlantVillage (11-Class Controlled Benchmark, 30 Monte Carlo Episodes, Single-View Reference)

| Metric | Static Blend | Fisher + LW (Inductive) | Fisher + LW (Transductive) |
| :--- | :---: | :---: | :---: |
| Top-1 Accuracy (%) | 93.59 ± 1.16 | 95.08 ± 1.27 | 97.41 ± 0.71 |
| Macro F1-Score (%) | 92.45 ± 1.16 | 94.51 ± 1.10 | 97.09 ± 0.66 |
| Clinical FNR (%) | 2.09 ± 0.60 | 1.16 ± 0.42 | 0.76 ± 0.35 |
| Cross-Species Confusion (%) | 0.07 ± 0.03 | 0.07 ± 0.05 | 0.02 ± 0.02 |
| ECE (%) | 23.29 ± 1.64 | 16.54 ± 1.25 | 18.82 ± 0.67 |
| MCE (%) | 35.93 ± 12.53 | 39.50 ± 14.72 | 32.55 ± 12.98 |
| AURC (max-prob, %) | 1.08 ± 0.34 | 2.65 ± 0.70 | 2.07 ± 0.86 |
| AURC (Shannon C(x), %) | 0.99 ± 0.31 | 2.71 ± 0.71 | 2.10 ± 0.86 |
| Peak Episode Accuracy (%) | 95.59 | 97.25 | 98.67 |

- **Paired PV 11-class (Fisher Ind vs Static Blend):** Δ = +1.49 pp, p = 9.34e-10, W/L/T = 28/2/0
- **Paired PV 11-class (Fisher Trans vs Static Blend):** Δ = +3.81 pp, p = 8.98e-19, W/L/T = 30/0/0

## 2. PlantVillage Canonical Single Run (Seed 42, 9,330 Queries)

| Setup / Metric | Static Blend | Fisher + LW (Inductive) | Fisher + LW (Transductive) |
| :--- | :---: | :---: | :---: |
| Raw 5-shot: Acc / F1 (%) | 94.16 / 92.55 | 95.89 / 94.71 | 97.74 / 97.05 |
| Raw 5-shot: FNR / Cross-Species (%) | 2.60 / 0.075 | 1.56 / 0.021 | 1.25 / 0.011 |
| 8-view aug (N=440): Acc / F1 (%) | 93.90 / 91.58 | 96.05 / 94.83 | 98.06 / 97.45 |
| 8-view aug (N=440): FNR / Cross-Species (%) | 3.14 / 0.139 | 1.43 / 0.011 | 0.70 / 0.021 |

## 3. PlantVillage 5-Way K-Shot Ladder (50 Episodes Each)

| Shot | Static Blend Acc / FNR (%) | Fisher + LW Ind Acc / FNR (%) | Fisher + LW Trans Acc / FNR (%) |
| :--- | :---: | :---: | :---: |
| 1-shot | 89.25 ± 8.58 / 2.95 ± 3.57 | 88.44 ± 9.12 / 2.82 ± 3.69 | 93.39 ± 6.86 / 2.91 ± 5.48 |
| 5-shot | 97.57 ± 1.83 / 1.19 ± 1.32 | 97.96 ± 1.85 / 0.74 ± 1.01 | 98.78 ± 1.67 / 0.38 ± 0.49 |
| 10-shot | 98.29 ± 1.44 / 0.94 ± 1.06 | 99.10 ± 0.87 / 0.35 ± 0.49 | 99.41 ± 0.60 / 0.23 ± 0.28 |
| 15-shot | 98.52 ± 1.24 / 0.88 ± 1.02 | 99.41 ± 0.60 / 0.27 ± 0.36 | 99.63 ± 0.39 / 0.20 ± 0.26 |

## 4. PlantDoc 27-Way 5-Shot Stress Test — 50 Monte Carlo Episodes (135 Support Resampled/Ep, 252 Test Queries, 8-View)

| Metric | Static Blend | Fisher + LW (Inductive) | Fisher + LW (Transductive, w=1) | Fisher + LW (Transductive, w=2) |
| :--- | :---: | :---: | :---: | :---: |
| Top-1 Accuracy (%) | 57.87 ± 3.00 | 56.19 ± 3.07 | 58.68 ± 3.27 | 57.75 ± 3.16 |
| Macro F1-Score (%) | 56.90 ± 3.46 | 56.00 ± 3.37 | 58.75 ± 3.52 | 57.82 ± 3.44 |
| Clinical FNR (%) | 3.52 ± 1.38 | 3.48 ± 1.51 | 3.07 ± 1.48 | 3.09 ± 1.50 |
| Cross-Species Confusion (%) | 16.08 ± 2.28 | 17.51 ± 2.56 | 15.25 ± 2.35 | 16.18 ± 2.33 |
| ECE (%) | 9.71 ± 2.42 | 25.30 ± 2.81 | 23.18 ± 3.10 | 24.12 ± 2.93 |
| MCE (%) | 21.01 ± 5.79 | 54.54 ± 10.76 | 54.46 ± 10.56 | 55.13 ± 9.84 |
| AURC (max-prob, %) | 21.55 ± 2.86 | 23.00 ± 2.63 | 21.25 ± 2.59 | 21.81 ± 2.58 |
| AURC (Shannon C(x), %) | 21.62 ± 2.83 | 23.11 ± 2.59 | 21.36 ± 2.54 | 21.91 ± 2.53 |
| Min – Max Accuracy (%) | 51.19 – 64.68 | 47.62 – 62.70 | 49.60 – 65.48 | 50.00 – 63.89 |

- **Paired PD 27-way (Fisher Ind vs Static Blend):** Δ = -1.67 pp, p = 4.05e-05, W/L/T = 11/35/4
- **Paired PD 27-way (Fisher Trans w=1 vs Static Blend):** Δ = +0.82 pp, p = 5.20e-02, W/L/T = 28/19/3
- **Paired PD 27-way (Fisher Trans w=1 vs Fisher Ind):** Δ = +2.49 pp, p = 2.40e-14, W/L/T = 45/3/2

## 5. PlantDoc 5-Way 5-Shot (50 Episodes, 8-View)

| Protocol | Static Blend Acc / F1 (%) | Fisher + LW Ind Acc / F1 (%) | Fisher + LW Trans Acc / F1 (%) |
| :--- | :---: | :---: | :---: |
| Fixed seed-42 support pool | 83.44 ± 11.97 / 83.32 ± 11.86 | 82.92 ± 11.08 / 82.52 ± 11.24 | 84.50 ± 12.00 / 84.20 ± 12.11 |
| Fresh support draw per episode | 84.30 ± 11.42 / 83.71 ± 12.07 | 84.44 ± 10.93 / 84.15 ± 10.98 | 85.52 ± 10.66 / 85.39 ± 10.80 |
