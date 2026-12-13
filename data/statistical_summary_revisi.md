# Ringkasan Statistik Revisi Fase A

- Dibuat: 2026-12-13T09:07:44.375475+00:00
- Trial valid: 40
- Skala: 4R, 8R, 12R, 16R
- Kondisi timer: default, matched

## 1. Statistik deskriptif per sel

| Sel | n | adjacency (s) | konvergensi (s) | t_init (s) | failover (s) | loss (%) | RTT pra (ms) | RTT pasca (ms) |
|---|--:|---|---|---|---|---|---|---|
| EIGRP-4R-default | 2 | 11.4 ± 2.12 | 11.8 ± 2.12 | 26.45 ± 18.03 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 12.45 ± 0.78 | 29.5 ± 4.75 |
| EIGRP-8R-default | 2 | 12.95 ± 0.07 | 13.35 ± 0.07 | 25.5 ± 16.69 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 26.65 ± 0.92 | 41.14 ± 4.24 |
| EIGRP-12R-default | 2 | 12.95 ± 0.07 | 13.35 ± 0.07 | 24.8 ± 15.7 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 46.05 ± 1.2 | 53.14 ± 7.28 |
| EIGRP-16R-default | 2 | 14.45 ± 0.07 | 14.85 ± 0.07 | 29.05 ± 19.45 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 58.15 ± 4.17 | 46.58 ± 3.22 |
| OSPF-4R-default | 2 | 11.4 ± 0.0 **(det.)** | 23.6 ± 3.82 | 29.75 ± 11.95 | 6.5 ± 0.28 | 1.67 ± 0.0 **(det.)** | 13.4 ± 1.13 | 32.5 ± 1.32 |
| OSPF-8R-default | 2 | 11.4 ± 0.0 **(det.)** | 31.75 ± 0.07 | 34.95 ± 3.89 | 6.7 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 25.2 ± 2.83 | 42.72 ± 1.01 |
| OSPF-12R-default | 2 | 11.4 ± 0.0 **(det.)** | 40.8 ± 3.82 | 44.2 ± 0.42 | 6.7 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 38.8 ± 6.36 | 49.36 ± 6.57 |
| OSPF-16R-default | 2 | 12.25 ± 1.06 | 42.55 ± 4.03 | 46.0 ± 0.28 | 7.1 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 54.25 ± 7.0 | 43.14 ± 2.62 |
| EIGRP-4R-matched | 3 | 11.4 ± 1.5 | 11.8 ± 1.5 | 21.53 ± 14.89 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 12.6 ± 0.56 | 29.38 ± 3.18 |
| EIGRP-8R-matched | 3 | 12.93 ± 0.06 | 13.33 ± 0.06 | 21.73 ± 13.83 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 23.27 ± 3.67 | 40.95 ± 6.14 |
| EIGRP-12R-matched | 3 | 12.93 ± 0.06 | 13.37 ± 0.06 | 21.43 ± 13.31 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 40.07 ± 3.18 | 52.1 ± 8.88 |
| EIGRP-16R-matched | 3 | 14.47 ± 0.06 | 14.93 ± 0.06 | 24.53 ± 15.91 | 0.6 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 59.2 ± 8.2 | 49.0 ± 2.51 |
| OSPF-4R-matched | 3 | 11.4 ± 0.0 **(det.)** | 23.0 ± 2.89 | 27.4 ± 9.8 | 6.57 ± 0.23 | 1.67 ± 0.0 **(det.)** | 12.57 ± 2.85 | 30.09 ± 4.91 |
| OSPF-8R-matched | 3 | 11.4 ± 0.0 **(det.)** | 35.97 ± 2.95 | 38.23 ± 0.55 | 6.7 ± 0.0 **(det.)** | 1.67 ± 0.0 **(det.)** | 26.63 ± 1.01 | 42.34 ± 0.5 |
| OSPF-12R-matched | 3 | 11.4 ± 0.0 **(det.)** | 43.87 ± 0.46 | 46.93 ± 4.41 | 6.83 ± 0.23 | 1.67 ± 0.0 **(det.)** | 36.83 ± 4.76 | 46.95 ± 4.46 |
| OSPF-16R-matched | 3 | 12.97 ± 0.06 | 40.0 ± 0.52 | 43.23 ± 4.67 | 6.97 ± 0.23 | 1.67 ± 0.0 **(det.)** | 52.93 ± 3.45 | 51.33 ± 14.28 |

**det.** = SD = 0,00 → dilaporkan deskriptif (tanpa uji-t / Cohen's d).

## 2. Putusan hipotesis (Holm-Bonferroni, α = 0,05)

| H | Pernyataan | Putusan | Dasar |
|---|---|---|---|
| **H1** | Waktu konvergensi awal OSPF dan EIGRP berbeda | **Didukung Sebagian** | 5/8 perbandingan mendukung (0 deterministik SD=0, 5 signifikan Holm-Bonferroni) |
| **H2** | EIGRP memulihkan kegagalan tautan lebih cepat daripada OSPF | **Didukung** | 8/8 perbandingan mendukung (4 deterministik SD=0, 4 signifikan Holm-Bonferroni) |
| **H3** | Packet loss OSPF dan EIGRP berbeda selama failover | **Ditolak (deterministik)** | seluruh sel varians nol dan selisih rata-rata nol: tidak ada perbedaan terukur |
| **H4** | RTT berubah setelah failover dan berbeda antarprotokol | **Ditolak** | tidak ada perbandingan yang mendukung setelah koreksi Holm-Bonferroni |

### Rincian uji per hipotesis

**H1** — metrik `convergence_time_s`

| Perbandingan | Δ mean | CI95 Δ | t | p | p (Holm) | U | p (MW) | Uji |
|---|--:|---|---|--:|--:|--:|--:|---|
| OSPF-4R-default vs EIGRP-4R-default | 11.8 | (-5.76, 29.36) | 3.82 | 0.09027 | 0.18702 | 4.0 | 0.33333 | Welch t-test + Mann-Whitney U |
| OSPF-8R-default vs EIGRP-8R-default | 18.4 | (18.1, 18.7) | 260.215 | 1e-05 | 8e-05 | 4.0 | 0.33333 | Welch t-test + Mann-Whitney U |
| OSPF-12R-default vs EIGRP-12R-default | 27.45 | (-6.81, 61.71) | 10.165 | 0.06234 | 0.18702 | 4.0 | 0.33333 | Welch t-test + Mann-Whitney U |
| OSPF-16R-default vs EIGRP-16R-default | 27.7 | (-8.47, 63.87) | 9.718 | 0.0652 | 0.18702 | 4.0 | 0.33333 | Welch t-test + Mann-Whitney U |
| OSPF-4R-matched vs EIGRP-4R-matched | 11.2 | (5.22, 17.18) | 5.953 | 0.00946 | 0.03784 | 9.0 | 0.1 | Welch t-test + Mann-Whitney U |
| OSPF-8R-matched vs EIGRP-8R-matched | 22.64 | (15.31, 29.96) | 13.286 | 0.0056 | 0.028 | 9.0 | 0.07652 | Welch t-test + Mann-Whitney U |
| OSPF-12R-matched vs EIGRP-12R-matched | 30.5 | (29.38, 31.62) | 113.492 | 6e-05 | 0.00042 | 9.0 | 0.0722 | Welch t-test + Mann-Whitney U |
| OSPF-16R-matched vs EIGRP-16R-matched | 25.07 | (23.8, 26.34) | 83.045 | 0.00012 | 0.00072 | 9.0 | 0.0722 | Welch t-test + Mann-Whitney U |

**H2** — metrik `failover_recovery_s`

| Perbandingan | Δ mean | CI95 Δ | t | p | p (Holm) | U | p (MW) | Uji |
|---|--:|---|---|--:|--:|--:|--:|---|
| OSPF-4R-default vs EIGRP-4R-default | 5.9 | (3.36, 8.44) | 29.5 | 0.02157 | 0.02157 | 4.0 | 0.22067 | Welch t-test + Mann-Whitney U |
| OSPF-8R-default vs EIGRP-8R-default | 6.1 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-12R-default vs EIGRP-12R-default | 6.1 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-16R-default vs EIGRP-16R-default | 6.5 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-4R-matched vs EIGRP-4R-matched | 5.97 | (5.39, 6.54) | 44.75 | 0.0005 | 0.00176 | 9.0 | 0.05935 | Welch t-test + Mann-Whitney U |
| OSPF-8R-matched vs EIGRP-8R-matched | 6.1 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-12R-matched vs EIGRP-12R-matched | 6.23 | (5.66, 6.81) | 46.75 | 0.00046 | 0.00176 | 9.0 | 0.05935 | Welch t-test + Mann-Whitney U |
| OSPF-16R-matched vs EIGRP-16R-matched | 6.37 | (5.79, 6.94) | 47.75 | 0.00044 | 0.00176 | 9.0 | 0.05935 | Welch t-test + Mann-Whitney U |

**H3** — metrik `packet_loss_pct`

| Perbandingan | Δ mean | CI95 Δ | t | p | p (Holm) | U | p (MW) | Uji |
|---|--:|---|---|--:|--:|--:|--:|---|
| OSPF-4R-default vs EIGRP-4R-default | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-8R-default vs EIGRP-8R-default | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-12R-default vs EIGRP-12R-default | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-16R-default vs EIGRP-16R-default | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-4R-matched vs EIGRP-4R-matched | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-8R-matched vs EIGRP-8R-matched | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-12R-matched vs EIGRP-12R-matched | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |
| OSPF-16R-matched vs EIGRP-16R-matched | 0.0 | – | – | – | – | – | – | deskriptif (varians nol / n < 2) |

**H4** — metrik `rtt_delta_ms`

| Perbandingan | Δ mean | CI95 Δ | t | p | p (Holm) | U | p (MW) | Uji |
|---|--:|---|---|--:|--:|--:|--:|---|
| OSPF-4R-default vs EIGRP-4R-default | 2.05 | (-15.3, 19.4) | 0.621 | 0.60873 | 1.0 | 3.0 | 0.66667 | Welch t-test + Mann-Whitney U |
| OSPF-8R-default vs EIGRP-8R-default | 3.03 | (-18.18, 24.23) | 0.665 | 0.57936 | 1.0 | 3.0 | 0.66667 | Welch t-test + Mann-Whitney U |
| OSPF-12R-default vs EIGRP-12R-default | 3.45 | (-62.32, 69.24) | 0.342 | 0.77579 | 1.0 | 2.0 | 1.0 | Welch t-test + Mann-Whitney U |
| OSPF-16R-default vs EIGRP-16R-default | 0.46 | (-32.49, 33.42) | 0.147 | 0.90558 | 1.0 | 2.0 | 1.0 | Welch t-test + Mann-Whitney U |
| OSPF-4R-matched vs EIGRP-4R-matched | 0.75 | (-5.52, 7.01) | 0.332 | 0.75696 | 1.0 | 5.0 | 1.0 | Welch t-test + Mann-Whitney U |
| OSPF-8R-matched vs EIGRP-8R-matched | -1.99 | (-15.22, 11.25) | -0.61 | 0.60057 | 1.0 | 3.0 | 0.7 | Welch t-test + Mann-Whitney U |
| OSPF-12R-matched vs EIGRP-12R-matched | -1.91 | (-19.21, 15.39) | -0.448 | 0.6957 | 1.0 | 5.0 | 1.0 | Welch t-test + Mann-Whitney U |
| OSPF-16R-matched vs EIGRP-16R-matched | 8.6 | (-15.81, 33.01) | 1.012 | 0.37337 | 1.0 | 7.0 | 0.4 | Welch t-test + Mann-Whitney U |

## 3. Efek timer (matched vs default, protokol sama)

| Perbandingan | Δ mean (matched − default) | Uji | p | p (Holm-lokal) |
|---|--:|---|--:|--:|
| EIGRP-4R matched vs default `t_init_s` | -4.92 | Welch t-test + Mann-Whitney U | 0.78061 | 1.0 |
| EIGRP-4R matched vs default `failover_recovery_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-4R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-4R matched vs default `adjacency_time_s` | 0.0 | Welch t-test + Mann-Whitney U | 1.0 | 1.0 |
| EIGRP-8R matched vs default `t_init_s` | -3.77 | Welch t-test + Mann-Whitney U | 0.8171 | 1.0 |
| EIGRP-8R matched vs default `failover_recovery_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-8R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-8R matched vs default `adjacency_time_s` | -0.02 | Welch t-test + Mann-Whitney U | 0.80877 | 1.0 |
| EIGRP-12R matched vs default `t_init_s` | -3.37 | Welch t-test + Mann-Whitney U | 0.82673 | 1.0 |
| EIGRP-12R matched vs default `failover_recovery_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-12R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-12R matched vs default `adjacency_time_s` | -0.02 | Welch t-test + Mann-Whitney U | 0.80877 | 1.0 |
| EIGRP-16R matched vs default `t_init_s` | -4.52 | Welch t-test + Mann-Whitney U | 0.81151 | 1.0 |
| EIGRP-16R matched vs default `failover_recovery_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-16R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| EIGRP-16R matched vs default `adjacency_time_s` | 0.02 | Welch t-test + Mann-Whitney U | 0.80877 | 1.0 |
| OSPF-4R matched vs default `t_init_s` | -2.35 | Welch t-test + Mann-Whitney U | 0.83966 | 1.0 |
| OSPF-4R matched vs default `failover_recovery_s` | 0.07 | Welch t-test + Mann-Whitney U | 0.80877 | 1.0 |
| OSPF-4R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-4R matched vs default `adjacency_time_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-8R matched vs default `t_init_s` | 3.28 | Welch t-test + Mann-Whitney U | 0.44198 | 1.0 |
| OSPF-8R matched vs default `failover_recovery_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-8R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-8R matched vs default `adjacency_time_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-12R matched vs default `t_init_s` | 2.73 | Welch t-test + Mann-Whitney U | 0.39511 | 1.0 |
| OSPF-12R matched vs default `failover_recovery_s` | 0.13 | Welch t-test + Mann-Whitney U | 0.42265 | 1.0 |
| OSPF-12R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-12R matched vs default `adjacency_time_s` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-16R matched vs default `t_init_s` | -2.77 | Welch t-test + Mann-Whitney U | 0.41273 | 1.0 |
| OSPF-16R matched vs default `failover_recovery_s` | -0.13 | Welch t-test + Mann-Whitney U | 0.42265 | 1.0 |
| OSPF-16R matched vs default `packet_loss_pct` | 0.0 | deskriptif (varians nol / n < 2) | – | – |
| OSPF-16R matched vs default `adjacency_time_s` | 0.72 | Welch t-test + Mann-Whitney U | 0.51428 | 1.0 |
