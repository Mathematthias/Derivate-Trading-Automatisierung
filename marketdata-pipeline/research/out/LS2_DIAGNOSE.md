# LS-2-Diagnose (2026-12-11 22:08 UTC)

Protokoll im Kopf von `research/diagnose_ls2.py` (vorher festgelegt). B0 = Einstieg Eroeffnung T+1 wie live. Datenende 2026-12-11. Symbole 465 (davon Hoch-ATR-Extra 47). LS-2-Signale ab 2009 (0,5-6 %, ohne Extra): 8565, abgeschlossen 8539.

## D1 Ausser-Stichprobe: alle LS-2-Signale ab 2026-09-01 (Universum, B0, offene zum letzten Schluss)

| Monat | n | abgeschlossen | Treffer | R |
|---|---|---|---|---|
| 2026-09 | 32 | 30.00 | 16% | -0.09 |
| 2026-10 | 78 | 69.00 | 36% | +0.18 |
| 2026-11 | 35 | 30.00 | 17% | -0.52 |
| 2026-12 | 19 | 9.00 | 21% | -0.43 |


Abgeschlossen ab 2026-09-01: n = 138, Treffer 19%, Ø R -0.47. Ab Signaldatum 2026-11-06 (LS-2-Start): n = 39 (25 abgeschlossen), Treffer abgeschlossen 0%, Ø R abgeschlossen -0.97, Ø R inkl. offener -0.41. Backtest-Trefferquote B0 (2009-, abgeschlossen) 36%.

Binomial: P(hoechstens 0 Gewinner unter 25) bei p = 0.36: 0.0% (unabhaengige Trades angenommen; zeitgleiche Signale sind es nicht).

### Signale ab 2026-11-06 (0,5-6 %)

| Symbol | Datum | ATRp | R_B0 | art_B0 | ht_B0 | offen_B0 | im_job |
|---|---|---|---|---|---|---|---|
| NDX1.DE | 2026-11-06 | 4.23 | -1.10 | stop | 6.00 | False | True |
| AMZN | 2026-11-06 | 3.54 | -1.73 | stop | 9.00 | False | True |
| WFC | 2026-11-09 | 2.55 | -1.20 | stop | 6.00 | False | True |
| AIR.DE | 2026-11-09 | 2.66 | -1.21 | stop | 6.00 | False | False |
| SFQ.DE | 2026-11-10 | 3.56 | +1.55 | offen | 22.00 | True | False |
| NEM | 2026-11-10 | 4.06 | -1.00 | stop | 1.00 | False | True |
| CON.DE | 2026-11-10 | 2.65 | -1.27 | stop | 7.00 | False | False |
| ARGX.BR | 2026-11-10 | 3.19 | +5.24 | offen | 22.00 | True | False |
| JST.DE | 2026-11-11 | 3.29 | -0.74 | stop | 0.00 | False | False |
| SIE.DE | 2026-11-12 | 2.94 | -0.77 | stop | 3.00 | False | False |
| DBK.DE | 2026-11-12 | 3.04 | -1.38 | stop | 2.00 | False | False |
| RWE.DE | 2026-11-13 | 2.30 | -0.86 | stop | 1.00 | False | False |
| JPM | 2026-11-13 | 2.05 | -1.13 | stop | 1.00 | False | True |
| GE | 2026-11-13 | 3.17 | -0.96 | stop | 4.00 | False | False |
| UCG.MI | 2026-11-16 | 2.61 | -0.83 | stop | 1.00 | False | False |
| DRW3.DE | 2026-11-18 | 3.49 | -0.25 | stop | 6.00 | False | False |
| LOGN.SW | 2026-11-19 | 3.32 | -0.69 | stop | 3.00 | False | False |
| P911.DE | 2026-11-26 | 2.87 | -0.23 | offen | 10.00 | True | False |
| LOGN.SW | 2026-11-27 | 3.31 | -0.54 | stop | 0.00 | False | False |
| GE | 2026-11-27 | 3.25 | +1.28 | offen | 9.00 | True | False |
| URI | 2026-12-01 | 4.38 | -0.95 | stop | 6.00 | False | False |
| CFR.SW | 2026-12-01 | 2.97 | -1.10 | stop | 6.00 | False | True |
| UCG.MI | 2026-12-01 | 2.81 | -0.09 | offen | 7.00 | True | True |
| AIR.DE | 2026-12-02 | 2.88 | +0.21 | offen | 6.00 | True | True |
| NSC | 2026-12-02 | 2.17 | -0.81 | stop | 3.00 | False | True |
| HAG.DE | 2026-12-02 | 3.96 | +0.83 | offen | 6.00 | True | True |
| PANW | 2026-12-02 | 5.49 | -0.20 | offen | 6.00 | True | True |
| FORTUM.HE | 2026-12-03 | 2.13 | -0.82 | stop | 2.00 | False | False |
| BMY | 2026-12-03 | 2.63 | -1.51 | stop | 5.00 | False | True |
| DHER.DE | 2026-12-03 | 1.07 | +0.62 | offen | 5.00 | True | True |
| DTG.DE | 2026-12-03 | 2.78 | -0.98 | stop | 5.00 | False | True |
| RWE.DE | 2026-12-03 | 2.19 | -0.70 | stop | 5.00 | False | True |
| F3C.DE | 2026-12-04 | 3.70 | -0.83 | stop | 1.00 | False | True |
| DE | 2026-12-07 | 3.29 | -0.75 | stop | 3.00 | False | True |
| CSCO | 2026-12-09 | 3.67 | -0.29 | offen | 1.00 | True | True |
| FTNT | 2026-12-09 | 5.56 | -0.42 | offen | 1.00 | True | True |
| PWR | 2026-12-09 | 5.29 | -0.64 | offen | 1.00 | True | True |
| YSN.DE | 2026-12-10 | 4.71 | +0.31 | offen | 0.00 | True | True |
| PLTR | 2026-12-11 | 4.93 | +0.00 | offen_vor_einstieg |  | True | False |


### Hoch-ATR-Signale ab 2026-11-06 (6-12 %, Lern-Universum)

| Symbol | Datum | ATRp | R_B0 | art_B0 | offen_B0 |
|---|---|---|---|---|---|
| CRWD | 2026-12-04 | 6.10 | -1.03 | stop | False |
| ANET | 2026-12-08 | 6.17 | -0.16 | offen | True |


### Paritaet Job gegen Backtest (ab 2026-11-06)

Job-Kandidaten 23, davon im Backtest gleichen Tages gefunden 21. Backtest-Signale ohne Job-Kandidat: 18 (Job zeigt gehaltene/abgelehnte Werte nicht als Kandidat; fehlende Laeufe und Abweichungen der EMA-Basis, Job laedt nur 15 Monate).

| symbol | signal_datum | atr_pct | zug | im_backtest |
|---|---|---|---|---|
| ALGN | 2026-11-06 | 0.04 |  | False |
| AMZN | 2026-11-06 | 0.04 | True | True |
| NDX1.DE | 2026-11-06 | 0.04 | True | True |
| WFC | 2026-11-09 | 0.03 | True | True |
| NEM | 2026-11-10 | 0.04 | False | True |
| JPM | 2026-11-13 | 0.02 | True | True |
| CFR.SW | 2026-12-01 | 0.03 | True | True |
| UCG.MI | 2026-12-01 | 0.03 | True | True |
| AIR.DE | 2026-12-02 | 0.03 | False | True |
| DHER.DE | 2026-12-02 | 0.01 | True | False |
| HAG.DE | 2026-12-02 | 0.04 | False | True |
| NSC | 2026-12-02 | 0.02 | True | True |
| PANW | 2026-12-02 | 0.05 | False | True |
| BMY | 2026-12-03 | 0.03 | False | True |
| DHER.DE | 2026-12-03 | 0.01 | False | True |
| DTG.DE | 2026-12-03 | 0.03 | False | True |
| RWE.DE | 2026-12-03 | 0.02 | False | True |
| F3C.DE | 2026-12-04 | 0.04 | False | True |
| DE | 2026-12-07 | 0.03 | False | True |
| CSCO | 2026-12-09 | 0.04 | True | True |
| FTNT | 2026-12-09 | 0.06 | False | True |
| PWR | 2026-12-09 | 0.05 | True | True |
| YSN.DE | 2026-12-10 | 0.05 | True | True |


Nur im Backtest:

| Symbol | Datum | ATRp | R_B0 |
|---|---|---|---|
| AIR.DE | 2026-11-09 | 0.0266 | -1.21 |
| SFQ.DE | 2026-11-10 | 0.0356 | +1.55 |
| CON.DE | 2026-11-10 | 0.0265 | -1.27 |
| ARGX.BR | 2026-11-10 | 0.0319 | +5.24 |
| JST.DE | 2026-11-11 | 0.0329 | -0.74 |
| SIE.DE | 2026-11-12 | 0.0294 | -0.77 |
| DBK.DE | 2026-11-12 | 0.0304 | -1.38 |
| RWE.DE | 2026-11-13 | 0.0230 | -0.86 |
| GE | 2026-11-13 | 0.0317 | -0.96 |
| UCG.MI | 2026-11-16 | 0.0261 | -0.83 |
| DRW3.DE | 2026-11-18 | 0.0349 | -0.25 |
| LOGN.SW | 2026-11-19 | 0.0332 | -0.69 |
| P911.DE | 2026-11-26 | 0.0287 | -0.23 |
| GE | 2026-11-27 | 0.0325 | +1.28 |
| LOGN.SW | 2026-11-27 | 0.0331 | -0.54 |
| URI | 2026-12-01 | 0.0438 | -0.95 |
| FORTUM.HE | 2026-12-03 | 0.0213 | -0.82 |
| PLTR | 2026-12-11 | 0.0493 | +0.00 |


## D2 Pechgrenze: 10 aufeinanderfolgende Signale ohne Gewinner

Gesamt 2009-: alle Signale 8.8%, je Tag nur das ruhigste 6.6%. Unabhaengig gerechnet waeren es (1 - 0.36)^10 = 1.1%.

|  | alle: 10er ohne Gewinner | 1/Tag niedrigste ATR | Treffer alle |
|---|---|---|---|
| 09-17 | 10.2% | 7.2% | 38% |
| 18-26 | 7.4% | 6.0% | 35% |
| 5J | 8.2% | 6.7% | 33% |
| 2J | 5.0% | 6.8% | 33% |


## D3 Monatskohorten (Signalmonat, n >= 15)

2026-09: Ø R -0.63 (n 30), schlechter als 88% der Monate. 2026-10: Ø R -0.17 (n 69), schlechter als 70% der Monate. 2026-11: Ø R -0.86 (n 30), schlechter als 96% der Monate. 

Monate 187, davon mit Ø R < 0: 42%. Autokorrelation Ø R Monat -> Folgemonat: +0.23. Ø R in den Monaten nach einem negativen Monat: +0.07, nach einem positiven: +0.37.

### Die 12 schlechtesten Monate

| Monat | n | R | Treffer | Schnellstop | Breite | VIX | Index_unter_SMA50 | Puls |
|---|---|---|---|---|---|---|---|---|
| 2016-09 | 28 | -1.03 | 0% | 54% | 66% | 13.3 | 57% | +0.84 |
| 2022-02 | 25 | -1.01 | 0% | 80% | 34% | 25.0 | 96% | +0.15 |
| 2015-08 | 31 | -0.93 | 3% | 77% | 58% | 13.6 | 32% | -0.47 |
| 2011-07 | 71 | -0.87 | 3% | 65% | 66% | 17.2 | 21% | +1.04 |
| 2020-02 | 36 | -0.86 | 8% | 53% | 73% | 15.5 | 3% | +1.50 |
| 2012-04 | 24 | -0.86 | 4% | 50% | 61% | 17.5 | 54% | +2.27 |
| 2026-11 | 30 | -0.86 | 10% | 53% | 57% | 20.9 | 73% | -0.57 |
| 2011-09 | 47 | -0.84 | 9% | 62% | 30% | 34.1 | 100% | -0.43 |
| 2014-12 | 16 | -0.83 | 6% | 56% | 80% | 14.3 | 0% | +0.26 |
| 2014-07 | 37 | -0.83 | 3% | 59% | 60% | 12.4 | 43% | +0.83 |
| 2025-03 | 15 | -0.82 | 13% | 67% | 52% | 20.7 | 60% | +1.53 |
| 2015-05 | 45 | -0.80 | 13% | 51% | 72% | 12.8 | 42% | -0.33 |


### Die letzten 15 Monate

| Monat | n | R | Treffer | Schnellstop | Breite | VIX | Index_unter_SMA50 | Puls |
|---|---|---|---|---|---|---|---|---|
| 2025-08 | 35 | -0.29 | 23% | 34% | 58% | 15.4 | 17% | +0.92 |
| 2025-09 | 40 | +0.70 | 45% | 32% | 49% | 15.7 | 10% | -0.49 |
| 2025-10 | 52 | -0.65 | 10% | 50% | 56% | 17.9 | 0% | +0.20 |
| 2025-11 | 44 | +0.73 | 39% | 32% | 51% | 18.9 | 20% | -0.42 |
| 2025-12 | 35 | +0.68 | 40% | 23% | 60% | 15.6 | 0% | +0.11 |
| 2026-01 | 46 | +0.88 | 33% | 46% | 66% | 15.5 | 0% | -0.35 |
| 2026-02 | 24 | +0.24 | 33% | 46% | 63% | 18.7 | 12% | +0.06 |
| 2026-04 | 78 | +0.83 | 45% | 21% | 59% | 19.4 | 10% | +2.51 |
| 2026-05 | 37 | -0.03 | 27% | 38% | 57% | 17.1 | 0% | -0.36 |
| 2026-06 | 42 | +0.22 | 36% | 19% | 57% | 17.9 | 0% | +1.22 |
| 2026-07 | 38 | +0.13 | 32% | 26% | 59% | 17.3 | 13% | +0.28 |
| 2026-08 | 31 | -0.49 | 19% | 32% | 64% | 15.3 | 0% | +0.45 |
| 2026-09 | 30 | -0.63 | 10% | 43% | 42% | 15.7 | 50% | +0.13 |
| 2026-10 | 69 | -0.17 | 29% | 41% | 47% | 17.0 | 62% | -0.43 |
| 2026-11 | 30 | -0.86 | 10% | 53% | 57% | 20.9 | 73% | -0.57 |


## D4 Regime-Flags (ex ante, Ergebnis B0, 0,5-6 %)

### F1 Puls30 < 0: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 41% | 1769.00 | +0.21 | +0.44 | -0.225 | 0.068 |
| 18-26 | 47% | 1972.00 | +0.41 | +0.18 | +0.228 | 0.068 |
| 5J | 43% | 989.00 | +0.35 | +0.11 | +0.236 | 0.092 |
| 2J | 43% | 400.00 | +0.34 | +0.16 | +0.174 | 0.151 |


### F2 Schnellstopps > 60 %: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 17% | 703.00 | +0.11 | +0.40 | -0.293 | 0.076 |
| 18-26 | 9% | 374.00 | +0.28 | +0.26 | +0.024 | 0.118 |
| 5J | 9% | 202.00 | +0.47 | +0.18 | +0.285 | 0.157 |
| 2J | 5% | 48.00 | +0.76 | +0.19 | +0.574 | 0.359 |


### F3 Heimatindex < SMA50: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 27% | 1165.00 | +0.41 | +0.33 | +0.080 | 0.077 |
| 18-26 | 25% | 1035.00 | +0.27 | +0.29 | -0.023 | 0.074 |
| 5J | 26% | 591.00 | +0.12 | +0.25 | -0.127 | 0.091 |
| 2J | 22% | 202.00 | +0.12 | +0.27 | -0.156 | 0.151 |


### F4 Breite < 40 %: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 6% | 274.00 | +0.32 | +0.35 | -0.033 | 0.133 |
| 18-26 | 9% | 389.00 | +0.37 | +0.28 | +0.091 | 0.108 |
| 5J | 10% | 231.00 | +0.21 | +0.21 | -0.006 | 0.124 |
| 2J | 7% | 62.00 | +0.00 | +0.26 | -0.252 | 0.235 |


### F5 VIX > 25: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 7% | 287.00 | -0.08 | +0.38 | -0.454 | 0.105 |
| 18-26 | 9% | 394.00 | +0.53 | +0.26 | +0.269 | 0.117 |
| 5J | 8% | 181.00 | +0.15 | +0.22 | -0.074 | 0.128 |
| 2J | 4% | 37.00 | +0.73 | +0.22 | +0.506 | 0.336 |


### Stand der Flags seit Oktober 2026 (letzter Signaltag der Woche)

| Datum | Puls | Schnellquote | Breite | VIX | F1 | F2 | F3 | F4 | F5 |
|---|---|---|---|---|---|---|---|---|---|
| 2026-09-28/2026-10-04 | +0.22 | 39% | 34% | 15.3 | 0.00 | 0.00 | 67% | 1.00 | 0.00 |
| 2026-10-05/2026-10-11 | -0.03 | 45% | 41% | 14.8 | 1.00 | 0.00 | 28% | 0.00 | 0.00 |
| 2026-10-12/2026-10-18 | -0.82 | 46% | 50% | 20.0 | 1.00 | 0.00 | 52% | 0.00 | 0.00 |
| 2026-10-19/2026-10-25 | -0.74 | 54% | 52% | 19.5 | 1.00 | 0.00 | 81% | 0.00 | 0.00 |
| 2026-10-26/2026-11-01 | -0.75 | 53% | 54% | 19.4 | 1.00 | 0.00 | 73% | 0.00 | 0.00 |
| 2026-11-02/2026-11-08 | -0.58 | 50% | 54% | 25.6 | 1.00 | 0.00 | 95% | 0.00 | 1.00 |
| 2026-11-09/2026-11-15 | -0.44 | 46% | 62% | 19.3 | 1.00 | 0.00 | 33% | 0.00 | 0.00 |
| 2026-11-16/2026-11-22 | -0.06 | 38% | 38% | 28.4 | 1.00 | 0.00 | 67% | 1.00 | 1.00 |
| 2026-11-23/2026-11-29 | +0.15 | 27% | 51% | 23.8 | 0.00 | 0.00 | 100% | 0.00 | 0.00 |
| 2026-11-30/2026-12-06 | +0.28 | 22% | 56% | 21.7 | 0.00 | 0.00 | 59% | 0.00 | 0.00 |
| 2026-12-07/2026-12-13 | -0.04 | 28% | 38% | 23.2 | 1.00 | 0.00 | 100% | 1.00 | 0.00 |


Breite zuletzt 38% (2026-12-11).

## Drift-Referenz: Zufallseinstiege im Aufwaertstrend (gleiche Ausstiegslogik)

|  | Zufall Ø R (Ausstieg A) | Signal Ø R B0 |
|---|---|---|
| 09-17 | +0.26 | +0.35 |
| 18-26 | +0.18 | +0.28 |
| 5J | +0.10 | +0.21 |
| 2J | +0.11 | +0.24 |

Der Zufallswert enthaelt Marktdrift und Survivorship des heutigen Universums. Der echte Vorsprung des Signals ist die Differenz, nicht der absolute Wert.
