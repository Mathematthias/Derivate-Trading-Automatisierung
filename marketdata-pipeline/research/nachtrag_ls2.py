"""Nachtrag zur LS-2-Diagnose (2026-12-12), nach Sichtung der ersten Ergebnisse. NICHT im Protokoll von
diagnose_ls2.py, deshalb ausdruecklich explorativ; keine Regelentscheidung allein auf dieser Basis.

N1 Paritaet: Der Live-Job fand vom 2026-11-06 bis 2026-12-10 nur 21 der 38 Backtest-Signale. Nachgestellt wird
   die Job-Logik (src/lern_spur.ind/signal_heute) auf genau dem Datenfenster, das der Job hatte (period=15mo,
   gerechnet ab dem Lauftag = Signaltag + 1), gegen die Backtest-Logik auf voller Historie.
N2 Alter: Live-Kohorten werden zu frueh beurteilt, weil Gewinner lange offen bleiben. Verglichen wird das
   Ergebnis je Signal zum Alter von 15 Handelstagen nach dem Einstieg (geschlossen = Endergebnis, offen =
   Schlusskurs), Monatskohorten 2009- gegen die Kohorte ab 2026-11-06.
N3 Regeltreues Portfolio ab 2026-11-06 (Budget 3 R, ruhigste zuerst, hoechstens eine CHF-Position, Kapital
   12.000 EUR, jede offene Position belegt 1 R bis zum Ausstieg): Was haette LS-2 ohne Vetos und ohne
   Job-Ausfaelle gehalten?
N4 Zeitausstieg: B0 mit hoechstens 60 (live), 120 und 250 HT.
N5 Korrektur Protokollfehler: Filter-Urteil mit mindestens 30 geflaggten Signalen je Fenster.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
from backtest_wochenende import ind, laden, tab  # noqa: E402
import diagnose_ls2 as dg  # noqa: E402
import lern_spur as ls  # noqa: E402


def parity(dd_raw, cfg, job, start="2026-11-06", ende="2026-12-10"):
    syms = set(ls.universum(Path("config"), cfg["suffixe_eur"], cfg.get("weitere_suffixe")))
    rows = []
    for s, d in dd_raw.items():
        if s not in syms:
            continue
        full = ind(d)
        ue = full.ema20 > full.ema50
        bt = (ue & ~ue.shift(fill_value=True) & (full.Close > full.ema200) & (full.ema50 > full.ema200)
              & (full.atrp >= 0.005) & (full.atrp <= 0.06))
        tage = [t for t in d.index if pd.Timestamp(start) <= t <= pd.Timestamp(ende)]
        for t in tage:
            lauf = t + pd.Timedelta(days=1)
            win = d[(d.index >= lauf - pd.DateOffset(months=15)) & (d.index <= t)]
            if len(win) < 211:
                continue
            j = ls.ind(win)
            sj = ls.signal_heute(j, cfg)
            sb = bool(bt.loc[t])
            if sj or sb:
                rows.append({"Symbol": s, "Datum": t, "Backtest": sb, "Job-Logik": sj,
                             "Close": float(full.Close.loc[t]), "EMA200 voll": float(full.ema200.loc[t]),
                             "EMA200 Job": float(j.ema200.iloc[-1]), "EMA50": float(full.ema50.loc[t]),
                             "EMA20 voll": float(full.ema20.loc[t]), "EMA20 Job": float(j.ema20.iloc[-1]),
                             "ATRp voll": float(full.atrp.loc[t]), "ATRp Job": float(j.atrp.iloc[-1])})
    p = pd.DataFrame(rows)
    if len(p) and job is not None:
        jk = set(zip(job.symbol, job.signal_datum))
        p["live"] = [(s, d) in jk for s, d in zip(p.Symbol, p.Datum)]
    return p


def r_alter(A, i, alter=15):
    O, H, L, C, AT = A
    n = len(C)
    if i + 1 >= n:
        return np.nan
    stop = C[i] - 1.5 * AT[i]
    rp = 1.5 * AT[i]
    e = O[i + 1]
    if not np.isfinite(e) or e <= stop:
        return np.nan
    r, x, art, ht, mae = dg.sim(A, i + 1, e, stop, rp, "open")
    if art == "offen" and x < i + 1 + alter:
        return np.nan  # Korrektur 2026-12-12 (Pruefagent): offene Trades juenger als `alter` nicht mitzaehlen
    if x <= i + 1 + alter:
        return r
    k = i + 1 + alter
    if k >= n:
        return np.nan
    return (C[k] - e) / rp


def sim_ht(A, i, max_ht):
    alt = dg.MAX_HT
    dg.MAX_HT = max_ht
    try:
        r = dg.b0(A, i)
    finally:
        dg.MAX_HT = alt
    return r


START_N3 = "2026-11-06"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="research/out")
    ap.add_argument("--cache", default="work/bt_cache_diag.pkl")
    ap.add_argument("--jobcsv", default="research/in/job_kandidaten.csv")
    a = ap.parse_args()
    out = Path(a.out)
    raw = laden([], Path(a.cache))  # nur Cache
    cfg = yaml.safe_load(Path("config/lern_spur.yaml").read_text(encoding="utf-8"))
    job = pd.read_csv(a.jobcsv)
    job["signal_datum"] = pd.to_datetime(job.signal_datum)
    L = [f"# Nachtrag LS-2-Diagnose ({pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC), explorativ\n",
         "Siehe Kopf von `research/nachtrag_ls2.py`. Nicht im vorab festgelegten Protokoll.\n"]

    # N1
    p = parity(raw, cfg, job)
    if len(p):
        x = p.copy()
        x["Datum"] = x.Datum.dt.strftime("%Y-%m-%d")
        n_bt, n_j = int(p.Backtest.sum()), int(p["Job-Logik"].sum())
        beide = int((p.Backtest & p["Job-Logik"]).sum())
        nur_bt_jl = p[p.Backtest & p["Job-Logik"] & ~p.live] if "live" in p else p.iloc[0:0]
        L += ["## N1 Paritaet Job-Logik (15-Monats-Fenster) gegen Backtest-Logik (volle Historie)\n",
              f"Backtest-Signale {n_bt}, Job-Logik-Signale {n_j}, beide {beide}. Signale, die die Job-Logik auf den "
              f"heutigen Daten findet, der Live-Job aber nicht gemeldet hat: {len(nur_bt_jl)}.\n",
              tab(x.set_index("Symbol"), {c: "{:.4f}" for c in x.columns if c.startswith("ATRp")}), "\n"]

    # N2 + N4 + N5 brauchen die Signaltabelle
    t = pd.read_csv(out / "LS2_DIAG_SIGNALE.csv.gz", parse_dates=["Datum", "exit_B0"])
    dd = {s: ind(d) for s, d in raw.items()}
    arrs = {s: dg.arr(d) for s, d in dd.items()}
    pos = {s: {pd.Timestamp(x).normalize(): k for k, x in enumerate(d.index)} for s, d in dd.items()}
    t = t[t.Symbol.isin(arrs.keys())].copy()
    t["i"] = [pos[s].get(pd.Timestamp(d).normalize(), -1) for s, d in zip(t.Symbol, t.Datum)]
    t = t[t.i >= 0]
    ls2 = t[(t.Gruppe == "0,5-6 %") & ~t.extra].copy()
    ls2["R15"] = [r_alter(arrs[s], int(i), 15) for s, i in zip(ls2.Symbol, ls2.i)]
    km = ls2[ls2.Datum < "2026-11-01"].groupby(ls2.Datum.dt.to_period("M")).R15.agg(["size", "mean"])
    km = km[km["size"] >= 15]
    live = ls2[(ls2.Datum >= "2026-11-06") & ls2.R15.notna()]
    lm = live.R15.mean()
    L += ["## N2 Ergebnis zum Alter von 15 Handelstagen (geschlossen = Endergebnis, offen = Schlusskurs)\n",
          f"Backtest-Monatskohorten 2009 bis 2026-10 (n >= 15): {len(km)}, Mittel {km['mean'].mean():+.2f} R, "
          f"10-%-Quantil {km['mean'].quantile(0.1):+.2f}, 5-%-Quantil {km['mean'].quantile(0.05):+.2f}. "
          f"Kohorte ab 2026-11-06 mit Alter >= 15 HT: n = {len(live)}, Mittel {lm:+.2f} R, schlechter als "
          f"{(km['mean'] > lm).mean():.0%} der Monatskohorten.\n"]
    alle_r15 = ls2[ls2.Datum < "2026-11-01"].R15.dropna()
    L.append(f"Zum Vergleich je Signal (Backtest): Anteil mit R15 > 0: {(alle_r15 > 0).mean():.0%}, Median "
             f"{alle_r15.median():+.2f}. Live-Kohorte: Anteil > 0: {(live.R15 > 0).mean():.0%}.\n")

    # N3 regeltreues Portfolio ab 2026-11-06
    cand = ls2[ls2.Datum >= START_N3].sort_values(["Datum", "ATRp"])
    offen, log = [], []
    tage = sorted(cand.Datum.unique())
    for dt in tage:
        offen = [o for o in offen if pd.isna(o["exit"]) or o["exit"] > dt]
        for _, c in cand[cand.Datum == dt].iterrows():
            if c.Symbol in [o["Symbol"] for o in offen]:
                continue
            if len(offen) >= 3:
                log.append({"Symbol": c.Symbol, "Datum": dt, "Status": "kein Platz", "R_B0": c.R_B0})
                continue
            if c.Waehrung == "CHF" and any(o["Waehrung"] == "CHF" for o in offen):
                log.append({"Symbol": c.Symbol, "Datum": dt, "Status": "CHF-Deckel", "R_B0": c.R_B0})
                continue
            if not c.fill_B0:
                log.append({"Symbol": c.Symbol, "Datum": dt, "Status": f"kein Fill ({c.art_B0})", "R_B0": np.nan})
                continue
            offen.append({"Symbol": c.Symbol, "exit": c.exit_B0 if c.art_B0 not in ("offen",) else pd.NaT,
                          "Waehrung": c.Waehrung})
            log.append({"Symbol": c.Symbol, "Datum": dt, "Status": "genommen" + (" (offen)" if c.art_B0 == "offen" else ""),
                        "R_B0": c.R_B0})
    lg = pd.DataFrame(log)
    if len(lg):
        gen = lg[lg.Status.str.startswith("genommen")]
        lg["Datum"] = pd.to_datetime(lg.Datum).dt.strftime("%Y-%m-%d")
        L += ["## N3 Regeltreues LS-2-Portfolio ab 2026-11-06 (vereinfachter Budget-Zaehler)\n",
              f"Genommen {len(gen)}, Summe R {gen.R_B0.sum():+.2f} (offene zum letzten Schluss), davon abgeschlossen "
              f"{(~gen.Status.str.contains('offen')).sum()} mit {gen[~gen.Status.str.contains('offen')].R_B0.sum():+.2f} R.\n",
              tab(lg.set_index("Symbol"), {"R_B0": "{:+.2f}"}), "\n"]

    # N4 Zeitausstieg
    rows = {}
    base = ls2[(ls2.Datum < "2026-06-01")]
    for mh in (60, 120, 250):
        rr = [sim_ht(arrs[s], int(i), mh)["R"] for s, i in zip(base.Symbol, base.i)]
        base = base.assign(**{f"R_{mh}": rr})
    f = dg.fenster(base, base.Datum.max())
    for fn, m in f.items():
        x = base[m]
        rows[fn] = {"n": len(x), **{f"Ø R {mh} HT": x[f"R_{mh}"].mean() for mh in (60, 120, 250)},
                    "Diff 120-60": (x.R_120 - x.R_60).mean(), "SE": dg.se(x.R_120 - x.R_60),
                    "Diff 250-60": (x.R_250 - x.R_60).mean(), "SE 250": dg.se(x.R_250 - x.R_60)}
    L += ["## N4 Zeitausstieg (B0, Signale bis 2026-05, damit 120 HT ablaufen konnten; 250 HT teils offen)\n",
          tab(pd.DataFrame(rows).T, {"Ø R 60 HT": "{:+.2f}", "Ø R 120 HT": "{:+.2f}", "Ø R 250 HT": "{:+.2f}",
                                     "Diff 120-60": "{:+.3f}", "SE": "{:.3f}", "Diff 250-60": "{:+.3f}",
                                     "SE 250": "{:.3f}"}), "\n"]

    # N5 Filter mit Mindest-n
    L.append("## N5 Filter-Urteile mit mindestens 30 geflaggten Signalen je Fenster\n")
    ende = t.Datum.max()
    for gname, gm in (("0,5-6 %", (t.Gruppe == "0,5-6 %") & ~t.extra), ("6-12 %", t.Gruppe == "6-12 %")):
        tg = t[gm & ~t.offen_B0 & t.R_B0.notna()]
        for fl in ("A1", "A2", "A3", "A4", "A5", "Aany"):
            res = dg.vergleich(tg, fl, ende)
            n_ok = all(res[fn]["n an"] >= 30 for fn in ("09-17", "18-26", "5J"))
            ok = n_ok and dg.urteil_filter(res)
            L.append(f"- {gname} {fl}: {'traegt' if ok else 'traegt nicht'}"
                     f"{'' if n_ok else ' (zu wenige geflaggte Signale)'}")
    L.append("")
    (out / "LS2_NACHTRAG.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
