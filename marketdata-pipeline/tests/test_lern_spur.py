"""Lern-Spur LS-1 (Neuaufstellung A+, 2026-11-07)."""
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src import lern_spur as ls

CFG = yaml.safe_load((Path(__file__).parent.parent / "config" / "lern_spur.yaml").read_text())


def _df(close):
    idx = pd.bdate_range("2025-01-01", periods=len(close))
    c = np.asarray(close, dtype=float)
    return ls.ind(pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Volume": 1e6}, index=idx))


def test_signal_kreuzung_ueber_ema200():
    # lange Seitwaerts-/Aufwaertsphase, dann kurzer Ruecksetzer und Wiederanstieg -> EMA20 kreuzt EMA50 hoch
    base = list(np.linspace(50, 100, 220)) + list(np.linspace(100, 92, 25)) + list(np.linspace(92, 104, 30))
    d = _df(base)
    tage = [k for k in range(215, len(d)) if ls.signal_heute(d.iloc[:k + 1], CFG)]
    assert tage, "Kreuzung muss erkannt werden"
    k = tage[0]
    x = d.iloc[k]
    assert x.ema20 > x.ema50 and x.Close > x.ema200


def test_kein_signal_unter_ema200():
    base = list(np.linspace(150, 100, 220)) + list(np.linspace(100, 92, 25)) + list(np.linspace(92, 99, 30))
    d = _df(base)
    assert not any(ls.signal_heute(d.iloc[:k + 1], CFG) for k in range(215, len(d)))


def test_stop_nie_lockern_und_beruehrung():
    d = _df(list(np.linspace(100, 120, 260)))
    pos = {"symbol": "X", "einstieg_datum": str(d.index[230].date()), "einstieg_kurs": float(d.Close.iloc[230]),
           "stop_initial": float(d.Close.iloc[230]) - 3, "stop": float(d.Close.iloc[230]) - 3}
    p1 = ls.stop_nachziehen(pos, d, CFG)
    assert p1["stop"] >= pos["stop"] and not p1["stop_beruehrt"]
    p2 = ls.stop_nachziehen({**p1, "stop": 10_000.0}, d, CFG)       # absurder Stop: nie lockern
    assert p2["stop"] == 10_000.0


def test_sperre_review_und_notbremse():
    st = {"abgeschlossen": [{"r": 0.5}] * 5, "reviews": {}}
    assert "Trade 5" in ls.sperre(st, CFG)
    st["reviews"] = {"5": "2026-12-01"}
    assert ls.sperre(st, CFG) is None
    n = int(-CFG["notbremse_r"])
    st = {"abgeschlossen": [{"r": -1.0}] * (n - 1), "reviews": {"5": "x"}}
    assert ls.sperre(st, CFG) is None or not ls.sperre(st, CFG).startswith("Notbremse")
    st = {"abgeschlossen": [{"r": -1.0}] * n, "reviews": {"5": "x", "10": "x"}}
    assert ls.sperre(st, CFG).startswith("Notbremse")


def test_notbremse_ohne_fehler_abschluesse():
    n = int(-CFG["notbremse_r"])
    rev = {"5": "x", "10": "x", "15": "x", "20": "x"}
    fehler = [{"r": -1.0, "grund_ausstieg": "fehler"}] * n
    st = {"abgeschlossen": fehler + [{"r": -1.0, "grund_ausstieg": "stop"}] * (n - 1), "reviews": rev}
    s = ls.sperre(st, {**CFG, "notbremse_ohne_fehler": True})
    assert s is None or not s.startswith("Notbremse")
    st["abgeschlossen"].append({"r": -1.0, "grund_ausstieg": "stop"})
    assert ls.sperre(st, {**CFG, "notbremse_ohne_fehler": True}).startswith("Notbremse")
    assert ls.sperre({"abgeschlossen": fehler, "reviews": rev}, {**CFG, "notbremse_ohne_fehler": False}).startswith("Notbremse")


def test_kandidat_stueck_in_eur():
    d = _df(list(np.linspace(50, 100, 260)))
    c = ls.kandidat("AAPL", d, CFG, fx_usd=1.10)
    risiko = c["stueck"] * CFG["stop_atr"] * c["atr"] / 1.10
    assert c["waehrung"] == "USD" and 0 < risiko <= CFG["r_eur"] + 1e-6


def test_universum_nur_eur_usd():
    u = ls.universum(Path(__file__).parent.parent / "config", CFG["suffixe_eur"])
    assert u and all("." not in s or any(s.endswith(x) for x in CFG["suffixe_eur"]) for s in u)
    assert "RHM.DE" not in u


def test_einsatzdeckel_und_rangfolge():
    d = _df(list(np.linspace(50, 100, 260)))
    c = ls.kandidat("SAP.DE", d, CFG, fx_usd=1.10)
    assert c["einsatz_eur"] <= CFG["max_einsatz_eur"] + 1e-6
    assert c["r_eur_effektiv"] <= CFG["r_eur"] + 1e-6
    assert CFG["auswahl"] == {"feld": "atrp", "absteigend": False}


def test_ls2_filter_ema50_ueber_ema200():
    # Kreuzung EMA20/50 mit Schluss ueber EMA200, aber EMA50 noch darunter (ALGN-Fall 2026-11-06)
    base = list(np.linspace(150, 100, 220)) + list(np.linspace(100, 90, 15)) + list(np.linspace(90, 160, 25))
    d = _df(base)
    lose = dict(CFG, signal=dict(CFG["signal"], ema50_ueber_ema200=False))
    tage = [k for k in range(215, len(d)) if ls.signal_heute(d.iloc[:k + 1], lose)]
    assert tage, "ohne Filter muss das Signal kommen"
    assert any(d.ema50.iloc[k] < d.ema200.iloc[k] for k in tage)
    assert not any(ls.signal_heute(d.iloc[:k + 1], CFG) and d.ema50.iloc[k] < d.ema200.iloc[k]
                   for k in range(215, len(d)))


def test_ls2_risikobudget_und_kapital():
    cfg = dict(CFG)
    assert cfg["r_eur"] == 50 and cfg["risiko_budget_r"] == 3 and cfg["kapital_eur"] == 12000
    voll = {"symbol": "X.DE", "einstieg_kurs": 100, "stop_initial": 95, "stop": 95, "stueck": 10, "einsatz_eur": 1000}
    halb = dict(voll, stop=97.5)
    sicher = dict(voll, stop=100)
    b = ls.budget([voll, halb, sicher], cfg, 1.1)
    assert b["risiko_offen_eur"] == 75.0 and b["risiko_offen_r"] == 1.5 and b["risiko_frei_r"] == 1.5
    assert b["risiko_frei_eur"] == 75.0
    assert b["kapital_gebunden_eur"] == 3000.0
    kand = [{"stueck": 5, "r_eur_effektiv": 50, "einsatz_eur": 1800},
            {"stueck": 5, "r_eur_effektiv": 50, "einsatz_eur": 1800},
            {"stueck": 5, "r_eur_effektiv": 20, "einsatz_eur": 900}]
    # jeder neue Kandidat belegt 1 R (wie Backtest): bei 1,5 R frei passt genau einer
    assert ls.zuege_markieren(kand, b) == 1 and [c["zug"] for c in kand] == [True, False, False]
    assert kand[1]["grund"] == "Budget"
    eng = dict(b, kapital_frei_eur=1000.0)
    assert ls.zuege_markieren(kand, eng) == 1 and [c["zug"] for c in kand] == [False, False, True]
    assert kand[0]["grund"] == "Kapital"


def test_budget_in_r_wie_backtest_fill_ueber_signal():
    # Fall 2026-11-10: zwei Fills ueber dem Signalschluss kosten in EUR 50,86 + 54,86 = 105,72 > 2 R.
    # In R zaehlen sie je 1, also passt ein dritter Kandidat (NEM) noch.
    cfg = dict(CFG)
    ndx1 = {"symbol": "NDX1.DE", "einstieg_kurs": 43.08, "stop_initial": 40.2544, "stop": 40.2544, "stueck": 18}
    wfc = {"symbol": "WFC", "einstieg_kurs": 86.0434, "stop_initial": 82.2139, "stop": 82.2139, "stueck": 16}
    b = ls.budget([ndx1, wfc], cfg, 1.1169)
    assert b["risiko_offen_r"] == 2.0 and b["risiko_frei_r"] == 1.0
    assert b["risiko_offen_eur"] > 100
    nem = [{"symbol": "NEM", "stueck": 7, "r_eur_effektiv": 45.74, "einsatz_eur": 751.8}]
    assert ls.zuege_markieren(nem, b, [ndx1, wfc], cfg.get("max_je_waehrung")) == 1 and nem[0]["zug"]
    # nachgezogener Stop senkt das Restrisiko in R, abgesichert = 0
    assert round(ls.rest_risiko_r(dict(ndx1, stop=41.667)), 3) == 0.5
    assert ls.rest_risiko_r(dict(ndx1, stop=43.08)) == 0.0
    # USD-Position: Risiko in EUR umgerechnet
    usd = {"symbol": "ALGN", "einstieg_kurs": 110, "stop_initial": 100, "stop": 100, "stueck": 5}
    assert round(ls.rest_risiko_eur(usd, cfg, 1.25), 2) == 40.0


def test_ls2_stop_abgesichert():
    d = _df(list(np.linspace(100, 160, 260)))
    pos = {"symbol": "X", "einstieg_datum": str(d.index[200].date()), "einstieg_kurs": float(d.Close.iloc[200]),
           "stop_initial": float(d.Close.iloc[200]) - 3, "stop": float(d.Close.iloc[200]) - 3}
    assert ls.stop_nachziehen(pos, d, CFG)["abgesichert"]


def test_veto_papiertrade_wie_backtest():
    # Anstieg, dann Einbruch: Papier-Trade laeuft mit, zieht Stop nach und wird am Stop geschlossen
    d = _df(list(np.linspace(100, 110, 200)) + list(np.linspace(110, 150, 15)) + list(np.linspace(150, 100, 45)))
    i = 199
    e, a = float(d.Close.iloc[i]), float(d.atr.iloc[i])
    p = {"symbol": "X", "einstieg_datum": str(d.index[i].date()), "einstieg_kurs": e,
         "stop_initial": e - 1.5 * a, "stop": e - 1.5 * a, "grund": "Story gefaellt mir nicht"}
    halb = ls.papier_update(p, d.iloc[:215], CFG)
    assert not halb.get("ausstieg_datum") and halb["stop"] > p["stop"]
    assert ls.papier_update(dict(p), d.iloc[:201], CFG)["stop"] >= p["stop"]          # Rundung lockert nie
    fertig = ls.papier_update(halb, d, CFG)
    assert fertig["grund_ausstieg"] == "stop" and fertig["r"] > 0
    assert ls.papier_update(fertig, d, CFG) == fertig


def test_chf_waehrung_fx_und_deckel():
    assert ls.waehrung("NESN.SW") == "CHF" and ls.waehrung("SAP.DE") == "EUR" and ls.waehrung("AMZN") == "USD"
    fx = {"USD": 1.12, "CHF": 0.94}
    assert ls.fx_kurs("CHF", fx) == 0.94 and ls.fx_kurs("EUR", fx) == 1.0 and ls.fx_kurs("USD", 1.12) == 1.12
    # CHF-Position: Restrisiko in EUR
    p = {"symbol": "NOVN.SW", "einstieg_kurs": 94.0, "stop_initial": 90.24, "stop": 90.24, "stueck": 10}
    assert round(ls.rest_risiko_eur(p, CFG, fx), 2) == 40.0
    bud = {"risiko_frei_r": 3.0, "risiko_frei_eur": 150.0, "kapital_frei_eur": 12000.0}
    kand = [{"symbol": "NESN.SW", "waehrung": "CHF", "stueck": 5, "r_eur_effektiv": 40, "einsatz_eur": 900},
            {"symbol": "ROG.SW", "waehrung": "CHF", "stueck": 5, "r_eur_effektiv": 40, "einsatz_eur": 900},
            {"symbol": "SAP.DE", "waehrung": "EUR", "stueck": 5, "r_eur_effektiv": 40, "einsatz_eur": 900}]
    assert ls.zuege_markieren(kand, bud, [], CFG["max_je_waehrung"]) == 2
    assert [c["zug"] for c in kand] == [True, False, True]
    # schon eine CHF-Position offen: kein weiterer CHF-Zug
    assert ls.zuege_markieren(kand, bud, [p], CFG["max_je_waehrung"]) == 1
    assert [c["zug"] for c in kand] == [False, False, True]


# ------------------------------------------------------------------ Papier-Start T+1 (2026-11-09)
def _papier_df():
    idx = pd.to_datetime(["2026-11-06", "2026-11-09", "2026-11-10"])
    return pd.DataFrame({"Open": [100.0, 110.0, 112.0], "High": [101.0, 112.0, 113.0], "Low": [99.0, 108.0, 110.0],
                         "Close": [100.0, 111.0, 112.0], "Volume": [1, 1, 1], "atr": [4.0, 4.0, 4.0]}, index=idx)


def _papier_veto(**kw):
    p = {"symbol": "X", "signal_datum": "2026-11-06", "signal_kurs": 100.0, "stop_initial": 94.0, "stop": 94.0}
    p.update(kw)
    return p


def test_papier_start_traegt_eroeffnung_t1_ein():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    q = ls.papier_update(_papier_veto(), _papier_df(), cfg)
    assert q["einstieg_datum"] == "2026-11-09"
    assert q["einstieg_kurs"] == 110.0
    assert q["handelstage"] == 1              # Einstiegstag = Tag 0
    assert "ausstieg_datum" not in q


def test_papier_offen_schreibt_schluss_und_r_offen():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    q = ls.papier_update(_papier_veto(), _papier_df(), cfg)
    assert (q["schluss"], q["schluss_datum"]) == (112.0, "2026-11-10")
    assert q["r_offen"] == round((112.0 - 110.0) / 6.0, 2)     # geplantes Risiko 100 - 94


def test_papier_abgeschlossen_ohne_r_offen():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    d = _papier_df()
    d.loc["2026-11-10", "Low"] = 90.0
    q = ls.papier_update(_papier_veto(), d, cfg)
    assert "r_offen" not in q and "schluss" not in q


def test_papier_start_r_auf_geplantes_risiko():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    d = _papier_df()
    d.loc["2026-11-10", "Low"] = 90.0         # Stop 94 gerissen (Chandelier von Tag 0: 111 - 12 = 99)
    q = ls.papier_update(_papier_veto(), d, cfg)
    assert q["ausstieg_kurs"] == 99.0
    assert q["r"] == round((99.0 - 110.0) / 6.0, 2)


def test_papier_start_eroeffnung_unter_stop_kein_trade():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    d = _papier_df()
    d.loc["2026-11-09", ["Open", "Low"]] = [93.0, 92.0]
    q = ls.papier_update(_papier_veto(), d, cfg)
    assert q["grund_ausstieg"] == "kein_trade_eroeffnung_unter_stop"
    assert q["r"] == 0.0


def test_papier_chat_format_wird_auf_t1_umgesetzt():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    p = {"symbol": "X", "einstieg_datum": "2026-11-06", "einstieg_kurs": 100.0, "stop_initial": 94.0, "stop": 94.0}
    q = ls.papier_update(p, _papier_df(), cfg)
    assert (q["signal_datum"], q["signal_kurs"]) == ("2026-11-06", 100.0)
    assert (q["einstieg_datum"], q["einstieg_kurs"]) == ("2026-11-09", 110.0)
    assert q["handelstage"] == 1


def test_papier_ohne_folgetag_bleibt_unveraendert():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    p = {"symbol": "X", "einstieg_datum": "2026-11-06", "einstieg_kurs": 100.0, "stop_initial": 94.0, "stop": 94.0}
    assert ls.papier_update(p, _papier_df().iloc[:1], cfg) == p


def test_papier_laufender_alteintrag_unveraendert():
    cfg = {"chandelier_atr": 3.0, "max_ht": 60}
    p = {"symbol": "X", "einstieg_datum": "2026-11-06", "einstieg_kurs": 100.0, "stop_initial": 94.0, "stop": 94.0,
         "geprueft_bis": "2026-11-06", "handelstage": 0}
    q = ls.papier_update(p, _papier_df(), cfg)
    assert q["einstieg_kurs"] == 100.0 and q["handelstage"] == 2 and "signal_datum" not in q


# ------------------------------------------------------------ Hoch-ATR-Papier (User 2026-11-19)
def _df_vol(close, spanne):
    idx = pd.bdate_range("2025-01-01", periods=len(close))
    c = np.asarray(close, dtype=float)
    return ls.ind(pd.DataFrame({"Open": c, "High": c * (1 + spanne), "Low": c * (1 - spanne), "Close": c,
                                "Volume": 1e6}, index=idx))


def _erstes_kreuz(d):
    for k in range(215, len(d)):
        if ls.kreuz_heute(d.iloc[:k + 1], CFG):
            return k
    return None


def test_hoch_atr_nur_ueber_grenze_und_ls2_unveraendert():
    base = list(np.linspace(50, 100, 220)) + list(np.linspace(100, 92, 25)) + list(np.linspace(92, 104, 30))
    ruhig, wild = _df_vol(base, 0.01), _df_vol(base, 0.06)
    kr, kw = _erstes_kreuz(ruhig), _erstes_kreuz(wild)
    assert kr is not None and kw is not None
    r, w = ruhig.iloc[:kr + 1], wild.iloc[:kw + 1]
    assert ls.signal_heute(r, CFG) and ls.hoch_atr_art("X", r, CFG, {"X"}) is None
    assert float(w.atrp.iloc[-1]) > CFG["signal"]["atr_pct_max"]
    assert not ls.signal_heute(w, CFG)                                  # LS-2 bleibt bei 6 %
    assert ls.hoch_atr_art("X", w, CFG, {"X"}) == "atr_ueber_grenze"
    assert ls.hoch_atr_art("NET", r, CFG, {"X"}) == "zusatz_universum"  # Zusatz-Symbol, egal welche ATR
    assert ls.hoch_atr_art("ZZZ", r, CFG, {"X"}) is None                # weder Universum noch Zusatz
    aus = {**CFG, "hoch_atr_papier": {"aktiv": False, "zusatz_symbole": ["NET"]}}
    assert ls.hoch_atr_art("X", w, aus, {"X"}) is None


def test_hoch_atr_lauf_legt_an_und_fuellt_t1():
    base = list(np.linspace(50, 100, 220)) + list(np.linspace(100, 92, 25)) + list(np.linspace(92, 104, 30))
    wild = _df_vol(base, 0.06)
    k = _erstes_kreuz(wild)
    d0 = wild.iloc[:k + 1]
    stand = d0.index[-1].date()
    lauf, fertig = ls.hoch_atr_lauf({}, {"X": d0}, CFG, {"X"}, [], stand, {"USD": 1.1, "CHF": 0.94})
    assert len(lauf) == 1 and not fertig
    p = lauf[0]
    assert p["art"] == "atr_ueber_grenze" and p["einstieg_kurs"] is None and p["signal_datum"] == stand.isoformat()
    # naechster Lauf: Einstieg zur Eroeffnung T+1, kein Doppel-Eintrag
    d1 = wild.iloc[:k + 2]
    lauf2, _ = ls.hoch_atr_lauf({"hoch_atr": lauf}, {"X": d1}, CFG, {"X"}, [], d1.index[-1].date(), {"USD": 1.1})
    assert len(lauf2) == 1 and lauf2[0]["einstieg_kurs"] == round(float(d1.Open.iloc[-1]), 4)
    # belegte Lern-Position blockiert neuen Papier-Eintrag
    l3, _ = ls.hoch_atr_lauf({}, {"X": d0}, CFG, {"X"}, ["X"], stand, {"USD": 1.1})
    assert l3 == []


def test_offener_balken_wird_verworfen():
    """Bugfix 2026-12-02: Lauf um 12:15 Berlin darf den unfertigen Tagesbalken nicht als Schluss nehmen."""
    from datetime import datetime, timezone
    idx = pd.to_datetime(["2026-11-27", "2026-11-30", "2026-12-01"])
    d = pd.DataFrame({"Close": [77.0, 76.24, 76.94]}, index=idx)
    mittag = datetime(2026, 12, 1, 11, 15, tzinfo=timezone.utc)        # 12:15 Berlin, 06:15 New York
    assert ls.ohne_offenen_balken("UCG.MI", d, mittag).index[-1].date().isoformat() == "2026-11-30"
    assert ls.ohne_offenen_balken("CFR.SW", d, mittag).index[-1].date().isoformat() == "2026-11-30"
    assert ls.ohne_offenen_balken("WFC", d, mittag).index[-1].date().isoformat() == "2026-11-30"
    abend = datetime(2026, 12, 1, 22, 15, tzinfo=timezone.utc)         # 23:15 Berlin, 17:15 New York
    for s in ("UCG.MI", "CFR.SW", "WFC"):
        assert len(ls.ohne_offenen_balken(s, d, abend)) == 3
    nach_eu = datetime(2026, 12, 1, 17, 0, tzinfo=timezone.utc)        # 18:00 Berlin, 12:00 New York
    assert len(ls.ohne_offenen_balken("UCG.MI", d, nach_eu)) == 3
    assert len(ls.ohne_offenen_balken("WFC", d, nach_eu)) == 2


def test_offener_balken_wochenende_und_sommerzeit():
    from datetime import datetime, timezone
    idx = pd.to_datetime(["2026-07-02", "2026-07-03"])                 # Freitag
    d = pd.DataFrame({"Close": [1.0, 2.0]}, index=idx)
    samstag = datetime(2026, 7, 4, 9, 0, tzinfo=timezone.utc)
    assert len(ls.ohne_offenen_balken("SAP.DE", d, samstag)) == 2
    # Sommerzeit: 17:30 Berlin = 15:30 UTC, Xetra noch nicht fertig (Puffer bis 17:45)
    assert len(ls.ohne_offenen_balken("SAP.DE", d, datetime(2026, 7, 3, 15, 30, tzinfo=timezone.utc))) == 1
    assert len(ls.ohne_offenen_balken("SAP.DE", d, datetime(2026, 7, 3, 15, 50, tzinfo=timezone.utc))) == 2


# ------------------------------------------------------------ Broker-Stop (Review Trade 5, User 2026-12-09)
def test_broker_stop_puffer_und_quittung():
    cfg = {"broker_stop": {"puffer_pct": 1.0, "toleranz_pct": 0.3}}
    p = {"symbol": "NSC", "stop": 327.2379, "stop_beruehrt": False}
    q = ls.broker_stop(p, 1.0867, cfg)
    assert q["stop_eur"] == round(327.2379 / 1.0867, 2)
    assert q["stop_broker_vorschlag_eur"] == round(q["stop_eur"] * 0.99, 2)
    assert q["stop_broker_quittung_offen"] is True and q["stop_broker_abweichung_pct"] is None
    assert q["ausstieg_von_hand_faellig"] is False
    ok = ls.broker_stop({**p, "stop_broker_eur": q["stop_broker_vorschlag_eur"]}, 1.0867, cfg)
    assert ok["stop_broker_quittung_offen"] is False and ok["stop_broker_abweichung_pct"] == 0.0
    # FX bewegt sich um 0,5 %: Quittung wieder offen
    fx = ls.broker_stop({**p, "stop_broker_eur": q["stop_broker_vorschlag_eur"]}, 1.0867 * 1.005, cfg)
    assert fx["stop_broker_quittung_offen"] is True
    # Regel-Stop an der Heimatboerse beruehrt: Ausstieg von Hand
    assert ls.broker_stop({**p, "stop_beruehrt": True}, 1.0867, cfg)["ausstieg_von_hand_faellig"] is True
    assert p.get("stop_eur") is None                       # Eingabe bleibt unveraendert


def test_broker_stop_ohne_config_ohne_puffer():
    q = ls.broker_stop({"stop": 100.0}, 1.25, {})
    assert q["stop_eur"] == 80.0 and q["stop_broker_vorschlag_eur"] == 80.0


# ---------------------------------------------------------------- Entscheide 2026-12-12
def _kreuz_df():
    base = list(np.linspace(50, 100, 220)) + list(np.linspace(100, 92, 25)) + list(np.linspace(92, 104, 30))
    return _df(base)


def test_nachholen_findet_kreuzung_der_letzten_tage_und_nur_einmal():
    d = _kreuz_df()
    k = [i for i in range(215, len(d)) if ls.signal_heute(d.iloc[:i + 1], CFG)][0]
    x = d.iloc[:k + 3]                                  # Kreuzung liegt zwei Balken zurueck
    stand = x.index[-1].date()
    kand = ls.nachhol_kandidaten({"X": x}, {"X"}, CFG, 1.0, set(), set(), stand, 0.0, 0.06)
    assert len(kand) == 1 and kand[0]["nachgeholt"] is True
    assert kand[0]["signal_datum"] == x.index[k].date().isoformat()
    assert kand[0]["schluss"] == round(float(x.Close.iloc[k]), 4)       # Stop vom Signalbalken
    gem = {ls._gemeldet_key("X", x.index[k])}
    assert ls.nachhol_kandidaten({"X": x}, {"X"}, CFG, 1.0, set(), gem, stand, 0.0, 0.06) == []
    # Am Signaltag selbst: nicht nachgeholt
    heute = ls.nachhol_kandidaten({"X": d.iloc[:k + 1]}, {"X"}, CFG, 1.0, set(), set(), d.index[k].date(), 0.0, 0.06)
    assert heute and heute[0]["nachgeholt"] is False


def test_nachholen_verspaeteter_balken_wird_trotzdem_geprueft():
    d = _kreuz_df()
    k = [i for i in range(215, len(d)) if ls.signal_heute(d.iloc[:i + 1], CFG)][0]
    spaet = d.iloc[:k + 1]                              # dieser Wert hat den juengsten Balken noch nicht
    stand = d.index[k + 1].date()                       # andere Werte sind einen Tag weiter
    kand = ls.nachhol_kandidaten({"X": spaet}, {"X"}, CFG, 1.0, set(), set(), stand, 0.0, 0.06)
    assert len(kand) == 1 and kand[0]["nachgeholt"] is True


def test_sperre_zaehlt_hoch_atr_platz_nicht():
    st = {"abgeschlossen": [{"r": -1.0}] * 4 + [{"r": -5.0, "platz": "hoch_atr"}] * 3, "reviews": {}}
    assert ls.sperre(st, CFG) is None                   # 4 Lern-Trades, keine Notbremse


def test_hoch_platz_markieren():
    hk = [{"symbol": "A", "stueck": 2}, {"symbol": "B", "stueck": 3}]
    ls.hoch_platz_markieren(hk, [], [], CFG)
    assert hk[0]["zug"] is True and hk[1]["zug"] is False and hk[1]["grund"] == "Hoch-ATR-Platz belegt"
    hk2 = [{"symbol": "C", "stueck": 2}]
    ls.hoch_platz_markieren(hk2, [{"symbol": "A", "platz": "hoch_atr"}], [], CFG)
    assert hk2[0]["zug"] is False


def test_budget_ohne_hoch_platz_und_wartend_reserviert():
    pos = [{"symbol": "A", "einstieg_kurs": 100, "stop_initial": 95, "stop": 95, "stueck": 10, "einsatz_eur": 1000},
           {"symbol": "H", "einstieg_kurs": 50, "stop_initial": 44, "stop": 44, "stueck": 8, "einsatz_eur": 400,
            "platz": "hoch_atr"}]
    b = ls.budget([p for p in pos if p.get("platz") != "hoch_atr"], CFG, 1.0)
    assert b["risiko_offen_r"] == 1.0


def _stunden(tage, farben):
    """Synthetische 60m-Balken: je Tag 7 Balken; farben je 4h-Kerze ('g' / 'r')."""
    rows, idx = [], []
    px = 100.0
    for t, (f1, f2) in zip(tage, farben):
        for j in range(7):
            f = f1 if j < 4 else f2
            o = px
            c = o + (0.5 if f == "g" else -0.5)
            rows.append((o, max(o, c) + 0.1, min(o, c) - 0.1, c))
            idx.append(pd.Timestamp(t) + pd.Timedelta(hours=9, minutes=30) + pd.Timedelta(hours=j))
            px = c
    return pd.DataFrame(rows, columns=["Open", "High", "Low", "Close"], index=pd.DatetimeIndex(idx))


def test_wahl_4h_erste_gruene_nach_roter():
    tage = pd.bdate_range("2026-12-01", periods=6)
    h = _stunden(tage, [("g", "g"), ("g", "r"), ("r", "g"), ("g", "g"), ("g", "g"), ("g", "g")])
    k4 = ls.vier_h(h)
    assert len(k4) == 12
    x = ls.wahl_4h_ausgeloest(k4, tage[0].date().isoformat(), tage[5].date().isoformat())
    assert x == {"tag": tage[2].date().isoformat(), "kerze": 2, "schluss": round(float(k4.Close.iloc[5]), 4)}
    nie = ls.vier_h(_stunden(tage, [("g", "g")] * 6))
    assert ls.wahl_4h_ausgeloest(nie, tage[0].date().isoformat(), tage[5].date().isoformat()) is None


def test_rsi4h_am_braucht_balken_des_signaltags():
    tage = pd.bdate_range("2026-10-01", periods=40)
    k4 = ls.vier_h(_stunden(tage, [("g", "g")] * 40))
    assert ls.rsi4h_am(k4, tage[-1]) == 100.0           # nur Anstiege
    assert ls.rsi4h_am(k4, tage[-1] + pd.Timedelta(days=3)) is None


def test_wartend_fortschreiben():
    st = {"wartend": [{"symbol": "A", "wahl_4h_bis": "2026-12-10"}, {"symbol": "B", "wahl_4h_bis": "2026-12-20"},
                      {"symbol": "C", "wahl_4h_bis": "2026-12-20"}]}
    w = ls.wartend_fortschreiben(st, pd.Timestamp("2026-12-12").date(), {"C"})
    assert [x["symbol"] for x in w] == ["B"]            # A abgelaufen, C gefuellt oder abgelehnt


def test_wartend_fortschreiben_entfernt_vetos():
    st = {"wartend": [{"symbol": "D", "signal_datum": "2026-12-18", "wahl_4h_bis": "2026-12-25"},
                      {"symbol": "E", "signal_datum": "2026-12-18", "wahl_4h_bis": "2026-12-25"},
                      {"symbol": "F", "signal_datum": "2026-12-18", "wahl_4h_bis": "2026-12-25"},
                      {"symbol": "G", "signal_datum": "2026-12-18", "wahl_4h_bis": "2026-12-25"}],
          "abgelehnt": [{"symbol": "D", "einstieg_datum": "2026-12-18"},             # frisches Veto
                        {"symbol": "E", "signal_datum": "2026-12-18", "einstieg_datum": "2026-12-21"},
                        {"symbol": "G", "signal_datum": "2026-11-02", "einstieg_datum": "2026-11-03"}],
          "abgelehnt_abgeschlossen": []}
    w = ls.wartend_fortschreiben(st, pd.Timestamp("2026-12-21").date(), set())
    assert [x["symbol"] for x in w] == ["F", "G"]       # G: altes Veto, anderes Signal


def test_b0_r_stop_und_offen():
    d = _df(list(np.linspace(100, 120, 300)))
    r, ex = ls._b0_r(d, 280, CFG)
    assert r is None and ex is None                     # Aufwaertstrend, noch offen
    c = list(np.linspace(100, 120, 290)) + list(np.linspace(119, 90, 10))
    d2 = _df(c)
    r2, ex2 = ls._b0_r(d2, 285, CFG)
    assert r2 is not None and r2 < 0 and ex2 is not None


def test_config_entscheide_2026_12_12():
    assert CFG["broker_stop"]["puffer_pct"] == 8.0
    assert CFG["hoch_atr_platz"]["aktiv"] and CFG["hoch_atr_platz"]["max_positionen"] == 1
    assert CFG["einstieg_wahl_4h"]["fenster_ht"] == 5 and CFG["schattenflag_rsi4h"]["schwelle"] == 75
