# Datumsfehler im Job-Download (2026-12-11 22:18 UTC)

yfinance 1.8.0, Symbole 428.

stand = 2026-12-11. Werte mit letztem Balken == stand: 411 von 420.

| Waehrung | != stand | == stand |
|---|---|---|
| CHF | 0 | 19 |
| EUR | 9 | 197 |
| USD | 0 | 195 |

Beispiele letzter Index je Waehrung:

- CHF: ABBN.SW 2026-12-11 00:00:00 (tz None); ALC.SW 2026-12-11 00:00:00 (tz None); AMRZ.SW 2026-12-11 00:00:00 (tz None); CFR.SW 2026-12-11 00:00:00 (tz None)
- EUR: 1SXP.DE 2026-12-11 00:00:00 (tz None); 1U1.DE 2026-12-11 00:00:00 (tz None); 8TRA.DE 2026-12-11 00:00:00 (tz None); ABI.BR 2026-12-11 00:00:00 (tz None)
- USD: AAPL 2026-12-11 00:00:00 (tz None); ABBV 2026-12-11 00:00:00 (tz None); ABNB 2026-12-11 00:00:00 (tz None); ABT 2026-12-11 00:00:00 (tz None)

## Gegenprobe: Abruf nur europaeischer bzw. nur US-Werte

- nur EU: tz None, letzte drei Index-Werte ['2026-12-09 00:00:00', '2026-12-10 00:00:00', '2026-12-11 00:00:00']
  - SIE.DE: letzter Balken 2026-12-11 00:00:00
  - ARGX.BR: letzter Balken 2026-12-11 00:00:00
  - UCG.MI: letzter Balken 2026-12-11 00:00:00
  - FORTUM.HE: letzter Balken 2026-12-10 00:00:00
- nur US: tz None, letzte drei Index-Werte ['2026-12-09 00:00:00', '2026-12-10 00:00:00', '2026-12-11 00:00:00']
  - GE: letzter Balken 2026-12-11 00:00:00
  - JPM: letzter Balken 2026-12-11 00:00:00
  - URI: letzter Balken 2026-12-11 00:00:00
- gemischt: tz None, letzte drei Index-Werte ['2026-12-09 00:00:00', '2026-12-10 00:00:00', '2026-12-11 00:00:00']
  - ARGX.BR: letzter Balken 2026-12-11 00:00:00
  - GE: letzter Balken 2026-12-11 00:00:00
  - SIE.DE: letzter Balken 2026-12-11 00:00:00
  - JPM: letzter Balken 2026-12-11 00:00:00
  - UCG.MI: letzter Balken 2026-12-11 00:00:00
  - FORTUM.HE: letzter Balken 2026-12-10 00:00:00