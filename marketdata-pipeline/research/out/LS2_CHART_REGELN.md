# Chart-Einstieg (B), Chart-Veto (A) und Hoch-ATR (2026-12-11 22:08 UTC)

Protokoll im Kopf von `research/diagnose_ls2.py`. Kennzahl je Signal (ohne Fill = 0 R), gepaart gegen B0.

## Einstieg, 0,5-6 % (LS-2-Universum): n = 8539

### B1: traegt nicht

|  | n | Ø R B0 | Ø R B1 je Signal | Differenz | SE | Fill-Quote | Ø R B1 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 09-17 | 4315 | +0.35 | +0.29 | -0.053 | 0.026 | 80% | +0.37 | 38% | 28% |
| 18-26 | 4219 | +0.29 | +0.27 | -0.014 | 0.027 | 79% | +0.34 | 36% | 31% |
| 5J | 2295 | +0.22 | +0.23 | +0.012 | 0.038 | 79% | +0.29 | 34% | 33% |
| 2J | 923 | +0.24 | +0.23 | -0.016 | 0.061 | 81% | +0.28 | 33% | 36% |


### B2: traegt nicht

|  | n | Ø R B0 | Ø R B2 je Signal | Differenz | SE | Fill-Quote | Ø R B2 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 09-17 | 4315 | +0.35 | +0.15 | -0.193 | 0.035 | 60% | +0.26 | 35% | 36% |
| 18-26 | 4211 | +0.29 | +0.14 | -0.149 | 0.036 | 62% | +0.22 | 33% | 36% |
| 5J | 2287 | +0.22 | +0.10 | -0.123 | 0.051 | 64% | +0.15 | 32% | 38% |
| 2J | 915 | +0.25 | +0.20 | -0.053 | 0.086 | 65% | +0.31 | 35% | 35% |


### B3: traegt nicht

|  | n | Ø R B0 | Ø R B3 je Signal | Differenz | SE | Fill-Quote | Ø R B3 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 09-17 | 4315 | +0.35 | +0.33 | -0.020 | 0.012 | 96% | +0.34 | 38% | 29% |
| 18-26 | 4224 | +0.28 | +0.28 | -0.006 | 0.014 | 95% | +0.29 | 35% | 31% |
| 5J | 2300 | +0.21 | +0.20 | -0.018 | 0.022 | 95% | +0.21 | 33% | 34% |
| 2J | 928 | +0.24 | +0.23 | -0.006 | 0.044 | 95% | +0.24 | 32% | 35% |


### B4a im 4h-Zeitraum (2 J, vorlaeufig): nicht > 1 SE

|  | n | Ø R B0 | Ø R B4a je Signal | Differenz | SE | Fill-Quote | Ø R B4a je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 2J | 914 | +0.25 | +0.27 | +0.018 | 0.053 | 99% | +0.27 | 33% |  |


### B4b im 4h-Zeitraum (2 J, vorlaeufig): nicht > 1 SE

|  | n | Ø R B0 | Ø R B4b je Signal | Differenz | SE | Fill-Quote | Ø R B4b je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 2J | 914 | +0.25 | +0.19 | -0.064 | 0.056 | 78% | +0.24 | 32% |  |


### B1 im 4h-Zeitraum (2 J, vorlaeufig): nicht > 1 SE

|  | n | Ø R B0 | Ø R B1 je Signal | Differenz | SE | Fill-Quote | Ø R B1 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 2J | 914 | +0.25 | +0.24 | -0.012 | 0.061 | 81% | +0.30 | 33% | 36% |


## Veto-Filter, 0,5-6 % (LS-2-Universum) (Ergebnis B0)

### A1 Widerstand <= 0,5 ATR: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 2% | 91.00 | +0.18 | +0.35 | -0.169 | 0.180 |
| 18-26 | 2% | 103.00 | +0.16 | +0.29 | -0.130 | 0.190 |
| 5J | 3% | 59.00 | +0.06 | +0.22 | -0.159 | 0.238 |
| 2J | 3% | 25.00 | +0.37 | +0.24 | +0.131 | 0.406 |


### A2 RSI14 > 70: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 5% | 199.00 | +0.48 | +0.34 | +0.135 | 0.219 |
| 18-26 | 7% | 285.00 | +0.05 | +0.30 | -0.252 | 0.111 |
| 5J | 8% | 185.00 | +0.09 | +0.22 | -0.135 | 0.146 |
| 2J | 9% | 87.00 | -0.08 | +0.27 | -0.354 | 0.201 |


### A3 Lauf > 4 ATR in 6 Tagen: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 8% | 335.00 | +0.44 | +0.34 | +0.100 | 0.154 |
| 18-26 | 8% | 340.00 | +0.18 | +0.29 | -0.115 | 0.109 |
| 5J | 9% | 199.00 | +0.11 | +0.22 | -0.114 | 0.136 |
| 2J | 8% | 77.00 | -0.03 | +0.26 | -0.289 | 0.210 |


### A4 ext20 > 2,5: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 8% | 352.00 | +0.46 | +0.34 | +0.118 | 0.147 |
| 18-26 | 11% | 458.00 | +0.21 | +0.29 | -0.086 | 0.101 |
| 5J | 12% | 287.00 | +0.28 | +0.20 | +0.070 | 0.136 |
| 2J | 13% | 124.00 | +0.14 | +0.25 | -0.115 | 0.210 |


### A5 Docht > 50 %: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 12% | 534.00 | +0.19 | +0.37 | -0.185 | 0.096 |
| 18-26 | 14% | 597.00 | +0.30 | +0.28 | +0.022 | 0.099 |
| 5J | 14% | 329.00 | +0.13 | +0.23 | -0.100 | 0.125 |
| 2J | 14% | 132.00 | +0.02 | +0.28 | -0.254 | 0.210 |


### Aany A1-A5 beliebig: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 24% | 1016.00 | +0.33 | +0.35 | -0.029 | 0.082 |
| 18-26 | 28% | 1167.00 | +0.25 | +0.30 | -0.045 | 0.074 |
| 5J | 29% | 671.00 | +0.17 | +0.23 | -0.061 | 0.097 |
| 2J | 30% | 279.00 | +0.10 | +0.30 | -0.205 | 0.159 |


### A6 RSI 4h > 75 (2 J, vorlaeufig): Differenz < -1 SE

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 2J | 9% | 85.00 | -0.13 | +0.29 | -0.415 | 0.184 |


## Einstieg, 6-12 % (Lern-Universum plus Extra): n = 128

### B1: traegt nicht

|  | n | Ø R B0 | Ø R B1 je Signal | Differenz | SE | Fill-Quote | Ø R B1 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 09-17 | 27 | +0.10 | -0.00 | -0.108 | 0.197 | 74% | -0.01 | 15% | 30% |
| 18-26 | 100 | +2.03 | +1.51 | -0.519 | 0.269 | 78% | +1.93 | 42% | 31% |
| 5J | 47 | +1.45 | +0.70 | -0.748 | 0.369 | 79% | +0.89 | 35% | 35% |
| 2J | 25 | +1.61 | +0.66 | -0.953 | 0.587 | 72% | +0.91 | 39% | 39% |


### B2: traegt nicht

|  | n | Ø R B0 | Ø R B2 je Signal | Differenz | SE | Fill-Quote | Ø R B2 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 09-17 | 27 | +0.10 | -0.30 | -0.406 | 0.423 | 78% | -0.39 | 19% | 33% |
| 18-26 | 99 | +2.06 | +1.03 | -1.029 | 0.520 | 61% | +1.69 | 47% | 22% |
| 5J | 46 | +1.50 | +0.23 | -1.271 | 0.568 | 65% | +0.35 | 37% | 27% |
| 2J | 24 | +1.71 | +0.56 | -1.149 | 0.700 | 58% | +0.97 | 50% | 29% |


### B3: traegt nicht

|  | n | Ø R B0 | Ø R B3 je Signal | Differenz | SE | Fill-Quote | Ø R B3 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 09-17 | 27 | +0.10 | +0.09 | -0.019 | 0.014 | 100% | +0.09 | 22% | 22% |
| 18-26 | 101 | +2.00 | +1.83 | -0.166 | 0.130 | 97% | +1.89 | 46% | 26% |
| 5J | 48 | +1.40 | +1.17 | -0.226 | 0.187 | 100% | +1.17 | 38% | 33% |
| 2J | 26 | +1.51 | +1.47 | -0.039 | 0.027 | 100% | +1.47 | 46% | 35% |


### B4a im 4h-Zeitraum (2 J, vorlaeufig): nicht > 1 SE

|  | n | Ø R B0 | Ø R B4a je Signal | Differenz | SE | Fill-Quote | Ø R B4a je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 2J | 25 | +1.28 | +1.20 | -0.080 | 0.145 | 100% | +1.20 | 48% |  |


### B4b im 4h-Zeitraum (2 J, vorlaeufig): nicht > 1 SE

|  | n | Ø R B0 | Ø R B4b je Signal | Differenz | SE | Fill-Quote | Ø R B4b je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 2J | 25 | +1.28 | +0.92 | -0.360 | 0.282 | 80% | +1.15 | 45% |  |


### B1 im 4h-Zeitraum (2 J, vorlaeufig): nicht > 1 SE

|  | n | Ø R B0 | Ø R B1 je Signal | Differenz | SE | Fill-Quote | Ø R B1 je Trade | Treffer je Trade | Stop <= 5 HT |
|---|---|---|---|---|---|---|---|---|---|
| 2J | 24 | +1.37 | +0.36 | -1.015 | 0.608 | 71% | +0.51 | 35% | 41% |


## Veto-Filter, 6-12 % (Lern-Universum plus Extra) (Ergebnis B0)

### A1 Widerstand <= 0,5 ATR: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 0% | 0.00 |  | +0.10 |  |  |
| 18-26 | 2% | 2.00 | +1.86 | +2.00 | -0.142 | 2.815 |
| 5J | 2% | 1.00 | +4.59 | +1.33 | +3.266 |  |
| 2J | 4% | 1.00 | +4.59 | +1.39 | +3.209 |  |


### A2 RSI14 > 70: TRAEGT

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 4% | 1.00 | -0.22 | +0.12 | -0.340 |  |
| 18-26 | 2% | 2.00 | -0.77 | +2.05 | -2.817 | 0.757 |
| 5J | 2% | 1.00 | -1.15 | +1.45 | -2.596 |  |
| 2J | 0% | 0.00 |  | +1.51 |  |  |


### A3 Lauf > 4 ATR in 6 Tagen: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 11% | 3.00 | +0.20 | +0.09 | +0.113 | 0.848 |
| 18-26 | 4% | 4.00 | +0.09 | +2.07 | -1.982 | 1.224 |
| 5J | 6% | 3.00 | -0.93 | +1.55 | -2.482 | 0.559 |
| 2J | 8% | 2.00 | -0.82 | +1.70 | -2.527 | 0.672 |


### A4 ext20 > 2,5: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 11% | 3.00 | +0.20 | +0.09 | +0.113 | 0.848 |
| 18-26 | 10% | 10.00 | +0.62 | +2.15 | -1.530 | 1.269 |
| 5J | 8% | 4.00 | -0.19 | +1.54 | -1.732 | 0.931 |
| 2J | 8% | 2.00 | -0.82 | +1.70 | -2.527 | 0.672 |


### A5 Docht > 50 %: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 11% | 3.00 | -0.93 | +0.23 | -1.162 | 0.601 |
| 18-26 | 23% | 23.00 | +3.98 | +1.41 | +2.569 | 2.333 |
| 5J | 21% | 10.00 | +1.41 | +1.39 | +0.011 | 1.151 |
| 2J | 27% | 7.00 | +1.13 | +1.65 | -0.514 | 1.186 |


### Aany A1-A5 beliebig: traegt nicht

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 09-17 | 22% | 6.00 | -0.36 | +0.24 | -0.599 | 0.729 |
| 18-26 | 31% | 31.00 | +3.21 | +1.46 | +1.745 | 1.808 |
| 5J | 25% | 12.00 | +1.24 | +1.45 | -0.202 | 1.054 |
| 2J | 27% | 7.00 | +1.13 | +1.65 | -0.514 | 1.186 |


### A6 RSI 4h > 75 (2 J, vorlaeufig): nicht < -1 SE

|  | Anteil an | n an | Ø R an | Ø R aus | Differenz | SE |
|---|---|---|---|---|---|---|
| 2J | 0% | 0.00 |  | +1.28 |  |  |


### Hoch-ATR Kosten und Anteil Extra-Symbole

|  | n | Ø R B0 brutto | Kosten R | Ø R B0 netto | Treffer | Anteil Extra |
|---|---|---|---|---|---|---|
| 09-17 | 27 | +0.10 | 0.08 | +0.02 | 22% | 63% |
| 18-26 | 101 | +2.00 | 0.09 | +1.90 | 47% | 55% |
| 5J | 48 | +1.40 | 0.08 | +1.31 | 42% | 67% |
| 2J | 26 | +1.51 | 0.07 | +1.43 | 50% | 62% |


Nur Lern-Universum (ohne Extra): n = 55, Ø R B0 +1.23; nur Extra: n = 73, Ø R B0 +1.88.

## Live-Vetos und Papier-Faelle: was die Filter gesagt haetten

| Symbol | Datum | A1 | A2 | A3 | A4 | A5 | A6 | R_B0 | R_B1 | R_B4a | art_B0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AMZN | 2026-11-06 | False | False | False | False | True | False | -1.73 | +0.00 | -1.00 | stop |
| NEM | 2026-11-10 | False | False | False | False | True | False | -1.00 | -1.05 | -1.00 | stop |
| JPM | 2026-11-13 | False | False | False | False | False | False | -1.13 | -1.00 | +0.00 | stop |
| HAG.DE | 2026-12-02 | False | False | False | False | False | False | +0.83 | +0.61 | +0.62 | offen |
| DE | 2026-12-07 | False | False | False | False | True | False | -0.75 | -0.82 | -0.72 | stop |
| ANET | 2026-12-08 | False | False | False | False | True | False | -0.16 | +0.00 | -0.06 | offen |
| CSCO | 2026-12-09 | False | True | True | True | False | True | -0.29 | +0.00 | -0.15 | offen |
| YSN.DE | 2026-12-10 | False | True | True | True | False | False | +0.31 | +0.00 | +0.00 | offen |

