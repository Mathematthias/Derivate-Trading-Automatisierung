"""Nachtrag 2 (2026-12-12): Warum meldete der Live-Job 15 Signale nicht, die seine eigene Logik findet?

Befund vorab: Fast alle fehlenden Signale (2026-11-09 bis 2026-12-03) sind europaeische Werte, die US-Werte
derselben Tage wurden gemeldet. Hypothese: Im gemischten yfinance-Download (50 Symbole je Abruf, alphabetisch,
US und Europa gemischt) tragen europaeische Tagesbalken ein anderes Datum als die US-Balken, und der Job
verwirft jeden Wert, dessen letzter Balken nicht auf das juengste Datum aller Werte faellt
(`d.index[-1].date() == stand`). Gemessen wird mit genau dem Download des Jobs (`lern_spur._lade`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "src"))
import lern_spur as ls  # noqa: E402


def main() -> int:
    out = Path("research/out")
    cfg = yaml.safe_load(Path("config/lern_spur.yaml").read_text(encoding="utf-8"))
    syms = sorted(ls.universum(Path("config"), cfg["suffixe_eur"], cfg.get("weitere_suffixe")))
    import yfinance as yf
    L = [f"# Datumsfehler im Job-Download ({pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC)\n",
         f"yfinance {getattr(yf, '__version__', '?')}, Symbole {len(syms)}.\n"]
    daten = ls._lade(syms)
    rows = []
    for s, d in daten.items():
        idx = d.index
        rows.append({"Symbol": s, "Waehrung": ls.waehrung(s),
                     "tz": str(getattr(idx, "tz", None)), "letzter": str(idx[-1]),
                     "letzter_tag": pd.Timestamp(idx[-1]).date()})
    r = pd.DataFrame(rows)
    stand = max(r.letzter_tag)
    r["gleich_stand"] = r.letzter_tag == stand
    L.append(f"stand = {stand}. Werte mit letztem Balken == stand: {int(r.gleich_stand.sum())} von {len(r)}.\n")
    g = r.groupby(["Waehrung", "gleich_stand"]).size().unstack(fill_value=0)
    L += ["| Waehrung | != stand | == stand |", "|---|---|---|"]
    for w, z in g.iterrows():
        L.append(f"| {w} | {z.get(False, 0)} | {z.get(True, 0)} |")
    L.append("")
    L.append("Beispiele letzter Index je Waehrung:\n")
    for w, x in r.groupby("Waehrung"):
        L.append(f"- {w}: " + "; ".join(f"{a} {b} (tz {c})" for a, b, c in x[["Symbol", "letzter", "tz"]].head(4).values))
    # Gegenprobe: reine Abrufe je Region
    L.append("\n## Gegenprobe: Abruf nur europaeischer bzw. nur US-Werte\n")
    for name, chunk in (("nur EU", ["SIE.DE", "ARGX.BR", "UCG.MI", "FORTUM.HE"]), ("nur US", ["GE", "JPM", "URI"]),
                        ("gemischt", ["ARGX.BR", "GE", "SIE.DE", "JPM", "UCG.MI", "FORTUM.HE"])):
        df = yf.download(chunk, period="1mo", auto_adjust=True, group_by="ticker", progress=False, threads=True)
        L.append(f"- {name}: tz {getattr(df.index, 'tz', None)}, letzte drei Index-Werte {[str(x) for x in df.index[-3:]]}")
        for s in chunk:
            try:
                dd = df[s].dropna(subset=["Close"])
                L.append(f"  - {s}: letzter Balken {dd.index[-1]}")
            except Exception as e:  # noqa: BLE001
                L.append(f"  - {s}: Fehler {e}")
    (out / "LS2_DATUM.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    r.to_csv(out / "LS2_DATUM_detail.csv.gz", index=False, compression="gzip")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
