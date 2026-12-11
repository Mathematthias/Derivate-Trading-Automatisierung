# Nachtrag LS-2-Diagnose (2026-12-11 22:13 UTC), explorativ

Siehe Kopf von `research/nachtrag_ls2.py`. Nicht im vorab festgelegten Protokoll.

## N1 Paritaet Job-Logik (15-Monats-Fenster) gegen Backtest-Logik (volle Historie)

Backtest-Signale 38, Job-Logik-Signale 36, beide 36. Signale, die die Job-Logik auf den heutigen Daten findet, der Live-Job aber nicht gemeldet hat: 15.

| Symbol | Datum | Backtest | Job-Logik | Close | EMA200 voll | EMA200 Job | EMA50 | EMA20 voll | EMA20 Job | ATRp voll | ATRp Job | live |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F3C.DE | 2026-12-04 | True | True | 21.45 | 18.81 | 18.67 | 18.94 | 19.09 | 19.09 | 0.0370 | 0.0370 | True |
| HAG.DE | 2026-12-02 | True | True | 88.88 | 80.55 | 81.39 | 81.42 | 81.59 | 81.59 | 0.0396 | 0.0396 | True |
| AIR.DE | 2026-11-09 | True | True | 206.10 | 190.85 | 191.49 | 195.40 | 195.82 | 195.82 | 0.0266 | 0.0266 | False |
| AIR.DE | 2026-12-02 | True | True | 202.65 | 192.06 | 192.94 | 196.67 | 196.70 | 196.70 | 0.0288 | 0.0288 | True |
| CON.DE | 2026-11-10 | True | True | 73.50 | 67.28 | 67.41 | 69.27 | 69.43 | 69.43 | 0.0265 | 0.0265 | False |
| DTG.DE | 2026-12-03 | True | True | 45.75 | 41.77 | 41.77 | 42.17 | 42.32 | 42.32 | 0.0278 | 0.0278 | True |
| DBK.DE | 2026-11-12 | True | True | 33.38 | 30.20 | 30.56 | 31.32 | 31.42 | 31.42 | 0.0304 | 0.0304 | False |
| RWE.DE | 2026-11-13 | True | True | 59.58 | 55.06 | 55.13 | 58.13 | 58.16 | 58.16 | 0.0230 | 0.0230 | False |
| RWE.DE | 2026-12-03 | True | True | 60.88 | 55.42 | 55.48 | 58.04 | 58.15 | 58.15 | 0.0219 | 0.0219 | True |
| SIE.DE | 2026-11-12 | True | True | 281.70 | 261.26 | 262.23 | 271.13 | 271.16 | 271.16 | 0.0294 | 0.0294 | False |
| DHER.DE | 2026-12-03 | True | True | 37.25 | 33.32 | 33.25 | 36.86 | 36.87 | 36.87 | 0.0107 | 0.0107 | True |
| NDX1.DE | 2026-11-06 | True | True | 42.98 | 37.81 | 38.08 | 38.56 | 38.74 | 38.74 | 0.0423 | 0.0423 | True |
| P911.DE | 2026-11-26 | True | True | 45.12 | 44.00 | 43.87 | 44.28 | 44.30 | 44.30 | 0.0287 | 0.0287 | False |
| DRW3.DE | 2026-11-18 | True | True | 119.00 | 97.40 | 97.75 | 107.77 | 108.07 | 108.07 | 0.0349 | 0.0349 | False |
| JST.DE | 2026-11-11 | True | True | 62.20 | 57.07 | 57.15 | 59.71 | 59.84 | 59.84 | 0.0329 | 0.0329 | False |
| SFQ.DE | 2026-11-10 | True | True | 23.00 | 19.92 | 19.91 | 21.65 | 21.67 | 21.67 | 0.0356 | 0.0356 | False |
| YSN.DE | 2026-12-10 | True | True | 253.50 | 203.67 | 204.03 | 218.50 | 220.16 | 220.16 | 0.0471 | 0.0471 | True |
| ARGX.BR | 2026-11-10 | True | True | 864.20 | 761.41 | 762.71 | 806.23 | 806.52 | 806.52 | 0.0319 | 0.0319 | False |
| UCG.MI | 2026-11-16 | True | True | 80.13 | 72.50 | 73.18 | 76.13 | 76.31 | 76.31 | 0.0261 | 0.0261 | False |
| UCG.MI | 2026-12-01 | True | True | 78.02 | 72.90 | 73.38 | 76.17 | 76.25 | 76.25 | 0.0281 | 0.0281 | True |
| LOGN.SW | 2026-11-19 | True | True | 85.48 | 81.25 | 81.47 | 83.36 | 83.44 | 83.44 | 0.0332 | 0.0332 | False |
| LOGN.SW | 2026-11-27 | True | True | 86.56 | 81.38 | 81.73 | 83.39 | 83.50 | 83.50 | 0.0331 | 0.0331 | False |
| CFR.SW | 2026-12-01 | True | True | 179.10 | 168.56 | 168.33 | 172.99 | 173.08 | 173.08 | 0.0297 | 0.0297 | True |
| FORTUM.HE | 2026-12-03 | True | True | 23.26 | 21.14 | 21.15 | 22.76 | 22.76 | 22.76 | 0.0213 | 0.0213 | False |
| AMZN | 2026-11-06 | True | True | 259.30 | 246.19 | 246.91 | 254.07 | 254.09 | 254.09 | 0.0354 | 0.0354 | True |
| CSCO | 2026-12-09 | True | True | 120.57 | 101.28 | 101.52 | 104.72 | 104.75 | 104.75 | 0.0367 | 0.0367 | True |
| FTNT | 2026-12-09 | True | True | 175.81 | 139.60 | 139.04 | 152.67 | 152.87 | 152.87 | 0.0556 | 0.0556 | True |
| PANW | 2026-12-02 | True | True | 404.58 | 308.69 | 309.02 | 359.36 | 361.88 | 361.88 | 0.0549 | 0.0549 | True |
| DE | 2026-12-07 | True | True | 661.22 | 613.10 | 613.43 | 653.71 | 653.86 | 653.86 | 0.0329 | 0.0329 | True |
| GE | 2026-11-13 | True | False | 331.81 | 318.19 | 320.44 | 320.13 | 320.58 | 320.58 | 0.0317 | 0.0317 | False |
| GE | 2026-11-27 | True | False | 323.94 | 318.42 | 320.75 | 320.31 | 320.51 | 320.51 | 0.0325 | 0.0325 | False |
| NSC | 2026-12-02 | True | True | 338.26 | 315.14 | 316.27 | 326.25 | 326.79 | 326.79 | 0.0217 | 0.0217 | True |
| URI | 2026-12-01 | True | True | 1121.49 | 1008.82 | 1017.61 | 1075.87 | 1076.10 | 1076.10 | 0.0438 | 0.0438 | False |
| BMY | 2026-12-03 | True | True | 63.13 | 59.06 | 58.94 | 61.63 | 61.69 | 61.69 | 0.0263 | 0.0263 | True |
| JPM | 2026-11-13 | True | True | 346.19 | 326.00 | 327.64 | 340.01 | 340.21 | 340.21 | 0.0205 | 0.0205 | True |
| WFC | 2026-11-09 | True | True | 85.49 | 82.73 | 82.97 | 83.61 | 83.68 | 83.68 | 0.0255 | 0.0255 | True |
| NEM | 2026-11-10 | True | True | 119.65 | 108.17 | 108.89 | 115.82 | 115.90 | 115.90 | 0.0406 | 0.0406 | True |
| PWR | 2026-12-09 | True | True | 640.31 | 607.01 | 609.32 | 619.11 | 619.81 | 619.81 | 0.0529 | 0.0529 | True |


## N2 Ergebnis zum Alter von 15 Handelstagen (geschlossen = Endergebnis, offen = Schlusskurs)

Backtest-Monatskohorten 2009 bis 2026-10 (n >= 15): 186, Mittel +0.16 R, 10-%-Quantil -0.58, 5-%-Quantil -0.73. Kohorte ab 2026-11-06 mit Alter >= 15 HT: n = 38, Mittel -0.45 R, schlechter als 84% der Monatskohorten.

Zum Vergleich je Signal (Backtest): Anteil mit R15 > 0: 44%, Median -0.47. Live-Kohorte: Anteil > 0: 18%.

## N3 Regeltreues LS-2-Portfolio ab 2026-11-06 (vereinfachter Budget-Zaehler)

Genommen 9, Summe R -4.56 (offene zum letzten Schluss), davon abgeschlossen 6 mit -5.51 R.

| Symbol | Datum | Status | R_B0 |
|---|---|---|---|
| AMZN | 2026-11-06 | genommen | -1.73 |
| NDX1.DE | 2026-11-06 | genommen | -1.10 |
| WFC | 2026-11-09 | genommen | -1.20 |
| AIR.DE | 2026-11-09 | kein Platz | -1.21 |
| CON.DE | 2026-11-10 | kein Platz | -1.27 |
| ARGX.BR | 2026-11-10 | kein Platz | +5.24 |
| SFQ.DE | 2026-11-10 | kein Platz | +1.55 |
| NEM | 2026-11-10 | kein Platz | -1.00 |
| JST.DE | 2026-11-11 | kein Platz | -0.74 |
| SIE.DE | 2026-11-12 | kein Platz | -0.77 |
| DBK.DE | 2026-11-12 | kein Platz | -1.38 |
| JPM | 2026-11-13 | kein Platz | -1.13 |
| RWE.DE | 2026-11-13 | kein Platz | -0.86 |
| GE | 2026-11-13 | kein Platz | -0.96 |
| UCG.MI | 2026-11-16 | kein Platz | -0.83 |
| DRW3.DE | 2026-11-18 | genommen | -0.25 |
| LOGN.SW | 2026-11-19 | genommen | -0.69 |
| P911.DE | 2026-11-26 | genommen (offen) | -0.23 |
| GE | 2026-11-27 | genommen (offen) | +1.28 |
| LOGN.SW | 2026-11-27 | genommen | -0.54 |
| UCG.MI | 2026-12-01 | genommen (offen) | -0.09 |
| CFR.SW | 2026-12-01 | kein Platz | -1.10 |
| URI | 2026-12-01 | kein Platz | -0.95 |
| NSC | 2026-12-02 | kein Platz | -0.81 |
| AIR.DE | 2026-12-02 | kein Platz | +0.21 |
| HAG.DE | 2026-12-02 | kein Platz | +0.83 |
| PANW | 2026-12-02 | kein Platz | -0.20 |
| DHER.DE | 2026-12-03 | kein Platz | +0.62 |
| FORTUM.HE | 2026-12-03 | kein Platz | -0.82 |
| RWE.DE | 2026-12-03 | kein Platz | -0.70 |
| BMY | 2026-12-03 | kein Platz | -1.51 |
| DTG.DE | 2026-12-03 | kein Platz | -0.98 |
| F3C.DE | 2026-12-04 | kein Platz | -0.83 |
| DE | 2026-12-07 | kein Platz | -0.75 |
| CSCO | 2026-12-09 | kein Platz | -0.29 |
| PWR | 2026-12-09 | kein Platz | -0.64 |
| FTNT | 2026-12-09 | kein Platz | -0.42 |
| YSN.DE | 2026-12-10 | kein Platz | +0.31 |
| PLTR | 2026-12-11 | kein Platz | +0.00 |


## N4 Zeitausstieg (B0, Signale bis 2026-05, damit 120 HT ablaufen konnten; 250 HT teils offen)

|  | n | Ø R 60 HT | Ø R 120 HT | Ø R 250 HT | Diff 120-60 | SE | Diff 250-60 | SE 250 |
|---|---|---|---|---|---|---|---|---|
| 09-17 | 4315 | +0.35 | +0.36 | +0.36 | +0.014 | 0.008 | +0.017 | 0.010 |
| 18-26 | 3975 | +0.32 | +0.33 | +0.33 | +0.012 | 0.008 | +0.012 | 0.008 |
| 5J | 2459 | +0.27 | +0.27 | +0.27 | +0.003 | 0.009 | +0.005 | 0.009 |
| 2J | 986 | +0.26 | +0.25 | +0.25 | -0.009 | 0.012 | -0.009 | 0.012 |


## N5 Filter-Urteile mit mindestens 30 geflaggten Signalen je Fenster

- 0,5-6 % A1: traegt nicht
- 0,5-6 % A2: traegt nicht
- 0,5-6 % A3: traegt nicht
- 0,5-6 % A4: traegt nicht
- 0,5-6 % A5: traegt nicht
- 0,5-6 % Aany: traegt nicht
- 6-12 % A1: traegt nicht (zu wenige geflaggte Signale)
- 6-12 % A2: traegt nicht (zu wenige geflaggte Signale)
- 6-12 % A3: traegt nicht (zu wenige geflaggte Signale)
- 6-12 % A4: traegt nicht (zu wenige geflaggte Signale)
- 6-12 % A5: traegt nicht (zu wenige geflaggte Signale)
- 6-12 % Aany: traegt nicht (zu wenige geflaggte Signale)
