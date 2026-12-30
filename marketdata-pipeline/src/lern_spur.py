"""Lern-Spur LS-2 (Neuaufstellung A+, User-Entscheide 2026-11-07, vor dem ersten Lern-Trade).

Regel (eingefroren bis Trade 20, Backtest research/backtest-2026-11-07, S6 Variante A,
FILTER_SEITWAERTS.md und LERNSPUR_SLOTS.md):
  Signal   EMA20 kreuzt EMA50 nach oben, Schluss ueber EMA200, EMA50 ueber EMA200 (LS-2),
           0,5 % <= ATR% <= 6 %.
  Einstieg naechste Eroeffnung (Direktaktie, EUR- oder USD-Notiz).
  Stop     Einstieg - 1,5 ATR; danach Chandelier: MAX(alter Stop ; hoechster Schluss seit Einstieg - 3 ATR).
  Ausstieg Stop oder nach 60 Handelstagen.
  Groesse  R = 50 EUR, Stueck = R / (1,5 ATR in EUR), hoechstens 2.000 EUR Einsatz.
  Budget   offenes Risiko bis zum AKTUELLEN Stop <= 3 R (150 EUR), gebundenes Kapital <= 12.000 EUR.
           Eine Position, deren Chandelier-Stop steigt, belegt nur noch ihr Restrisiko; ab Stop >=
           Einstieg belegt sie nichts mehr (LS-2, Simulation LERNSPUR_BUDGET.md).
  Waehrung US-Werte handelt der User in EUR ueber gettex: Stops und Kurse zusaetzlich in EUR zum
           aktuellen EURUSD. Die Regel selbst rechnet in der Heimatwaehrung.
  Schweiz  CHF-Werte (.SW) seit LS-2 erlaubt, hoechstens 1 Position gleichzeitig (User 2026-11-07,
           LERNSPUR_REGIONEN.md: CHF +0,48 R bei n = 437; GBP und Nordics bleiben draussen).
  Veto     Der User darf ein Signal ablehnen. Abgelehnte Signale laufen als Papier-Trade mit
           denselben Regeln weiter (abgelehnt / abgelehnt_abgeschlossen), damit sich messen
           laesst, ob seine Vetos helfen. Sie zaehlen nicht zu den 20 Trades. Start wie ein realer
           Fill: Einstieg Eroeffnung T+1, Stop vom Signalschluss, R auf das geplante Risiko
           (User 2026-11-09, LS2_EINSTIEG_T1.md; Gap > 1 ATR: Papier +1,63 R gegen real +0,54 R).
  Auswahl  bei mehr Signalen als Plaetzen: niedrigste ATR% zuerst (Auswahl-Test 2026-11-07).
  Ergaenzt 2026-12-12 (User, Diagnose LS-2): Nachholen verpasster Signale (Bugfix), Wahl-Einstieg 4h,
           Schattenflag RSI 4h > 75, Hoch-ATR-Platz (1 R, ATR 6-12 %), Regime-Infozeile, Broker-Stop
           USD/CHF als Notfall-Stop 8 % unter dem Regel-Stop. Siehe Abschnitt "Entscheide 2026-12-12".

Der Job laeuft nach US-Schluss und schreibt state/lern_spur.json:
  - kandidaten: heutige Signale, gerankt nach config.auswahl, mit Stueckzahl und Stop,
  - positionen: offene Lern-Trades (traegt Claude im Chat ein, wenn der User den Fill meldet),
    mit neuem Chandelier-Stop und Flag, wenn der Stop seit Einstieg beruehrt wurde,
  - sperre: Review faellig (Trade 5/10/15/20) oder Notbremse (kumuliert <= -6 R).
Bei Sperre bleiben Kandidaten sichtbar, gelten aber nicht als Pitch.
"""
from __future__ import annotations

import argparse
import json
import math
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import yaml


# ------------------------------------------------------------------ Universum
def universum(cfg_dir: Path, suffixe_eur: list[str], weitere: dict | None = None) -> list[str]:
    a = yaml.safe_load((cfg_dir / "tickers_tier_a.yaml").read_text(encoding="utf-8"))
    ex = set(a.get("ethik_excluded") or [])
    out: list[str] = []
    for k in ("thesen_koerbe", "tech_linse", "nebenwerte_de"):
        out += list((a.get(k) or {}).values())
    for t in "bc":
        d = yaml.safe_load((cfg_dir / f"tickers_tier_{t}.yaml").read_text(encoding="utf-8"))
        for v in (d.get("categories") or {}).values():
            if isinstance(v, dict):
                out += list(v.values())
            elif isinstance(v, list):
                out += [x if isinstance(x, str) else x.get("ticker") for x in v]
    ok = []
    for s in dict.fromkeys(out):
        if not s or s in ex or s.startswith("^") or "=" in s or "-EUR" in s:
            continue
        if "." not in s or any(s.endswith(x) for x in suffixe_eur) or any(s.endswith(x) for x in (weitere or {})):
            ok.append(s)
    return ok


WEITERE_WAEHRUNGEN = {".SW": "CHF"}


def waehrung(sym: str) -> str:
    if "." not in sym:
        return "USD"
    for suf, w in WEITERE_WAEHRUNGEN.items():
        if sym.endswith(suf):
            return w
    return "EUR"


# Bugfix 2026-12-02 (User): Der GitHub-Cron 22:50 UTC lief 3-13 h zu spaet, am 2026-12-01 um 11:15 UTC
# mitten im europaeischen Handel. yfinance lieferte unfertige Tagesbalken (UCG.MI 76,94 statt Schluss
# 78,02), Stops hingen am Mittagskurs, US-Werte fielen wegen des fehlenden Tagesbalkens ganz heraus.
# Seit 2026-12-02 startet cron-job.org den Job; dieser Schutz haelt die Regel auch bei verspaeteten oder
# manuellen Laeufen auf Schlusskursen: Ein Balken von heute (Boersenzeit) gilt erst nach Schluss + Puffer.
BOERSENSCHLUSS = {"EUR": ("Europe/Berlin", 17, 45), "CHF": ("Europe/Zurich", 17, 40),
                  "USD": ("America/New_York", 16, 15)}


def ohne_offenen_balken(sym: str, d: pd.DataFrame, jetzt: datetime) -> pd.DataFrame:
    """Letzten Tagesbalken verwerfen, solange die Heimatboerse heute noch nicht geschlossen hat."""
    from zoneinfo import ZoneInfo
    if d.empty:
        return d
    tz, h, m = BOERSENSCHLUSS.get(waehrung(sym), BOERSENSCHLUSS["USD"])
    lokal = jetzt.astimezone(ZoneInfo(tz))
    letzter = pd.Timestamp(d.index[-1]).date()
    offen = letzter > lokal.date() or (letzter == lokal.date() and (lokal.hour, lokal.minute) < (h, m))
    return d.iloc[:-1] if offen else d


def fx_kurs(w: str, fx) -> float:
    """Einheiten Fremdwaehrung je EUR. fx: dict {"USD": .., "CHF": ..} oder (alt) float = EURUSD."""
    if w == "EUR":
        return 1.0
    if isinstance(fx, dict):
        return float(fx.get(w, 1.0))
    return float(fx) if w == "USD" else 1.0


# ------------------------------------------------------------------ Indikatoren / Signal
def ind(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    for n in (20, 50, 200):
        d[f"ema{n}"] = d.Close.ewm(span=n, adjust=False).mean()
    pc = d.Close.shift()
    tr = pd.concat([d.High - d.Low, (d.High - pc).abs(), (d.Low - pc).abs()], axis=1).max(axis=1)
    d["atr"] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    d["atrp"] = d.atr / d.Close
    return d


def kreuz_heute(d: pd.DataFrame, cfg: dict) -> bool:
    """Signal ohne ATR%-Obergrenze: EMA20 kreuzt EMA50 nach oben, Schluss > EMA200, ggf. EMA50 > EMA200,
    ATR% >= Untergrenze."""
    if len(d) < 210:
        return False
    x, y = d.iloc[-1], d.iloc[-2]
    s = cfg["signal"]
    ok = (x.ema20 > x.ema50 and y.ema20 <= y.ema50 and x.Close > x.ema200 and x.atrp >= s["atr_pct_min"])
    if s.get("ema50_ueber_ema200"):
        ok = ok and x.ema50 > x.ema200
    return bool(ok)


def signal_heute(d: pd.DataFrame, cfg: dict) -> bool:
    return kreuz_heute(d, cfg) and float(d.atrp.iloc[-1]) <= cfg["signal"]["atr_pct_max"]


def hoch_atr_art(sym: str, d: pd.DataFrame, cfg: dict, syms: set) -> Optional[str]:
    """Papier-Sonderspur (User 2026-11-19): Signal, das LS-2 nur wegen der ATR%-Obergrenze verliert
    ("atr_ueber_grenze"), oder Signal eines Zusatz-Symbols ausserhalb des Lern-Universums
    ("zusatz_universum"). Aendert LS-2 nicht; die Eintraege zaehlen nicht zu den 20 Trades."""
    hz = cfg.get("hoch_atr_papier") or {}
    if not hz.get("aktiv") or not kreuz_heute(d, cfg):
        return None
    if sym in syms:
        return "atr_ueber_grenze" if float(d.atrp.iloc[-1]) > cfg["signal"]["atr_pct_max"] else None
    return "zusatz_universum" if sym in set(hz.get("zusatz_symbole") or []) else None


def rangwert(d: pd.DataFrame, feld: str) -> float:
    c = d.Close
    if feld == "mom252":
        return float(c.iloc[-1] / c.iloc[-253] - 1) if len(c) > 252 else float("nan")
    if feld == "mom63":
        return float(c.iloc[-1] / c.iloc[-64] - 1) if len(c) > 63 else float("nan")
    if feld == "atrp":
        return float(d.atrp.iloc[-1])
    if feld == "ext20":
        return float((c.iloc[-1] - d.ema20.iloc[-1]) / d.atr.iloc[-1])
    return float("nan")


def kandidat(sym: str, d: pd.DataFrame, cfg: dict, fx_usd: float) -> dict:
    x = d.iloc[-1]
    k = fx_kurs(waehrung(sym), fx_usd)
    kurs_eur = x.Close / k
    atr_eur = x.atr / k
    risiko_je_stk = cfg["stop_atr"] * atr_eur
    stueck = int(cfg["r_eur"] // risiko_je_stk) if risiko_je_stk > 0 else 0
    deckel = int(cfg.get("max_einsatz_eur", 1e12) // kurs_eur) if kurs_eur > 0 else 0
    stueck = min(stueck, deckel)
    return {"symbol": sym, "waehrung": waehrung(sym), "schluss": round(float(x.Close), 4),
            "r_eur_effektiv": round(stueck * risiko_je_stk, 2),
            "atr": round(float(x.atr), 4), "atr_pct": round(float(x.atrp), 4),
            "stop_vorschlag": round(float(x.Close - cfg["stop_atr"] * x.atr), 4),
            "stop_vorschlag_eur": round(float(x.Close - cfg["stop_atr"] * x.atr) / k, 2),
            "stop_broker_vorschlag_eur": (round(float(x.Close - cfg["stop_atr"] * x.atr) / k
                                                * (1 - float((cfg.get("broker_stop") or {}).get("puffer_pct", 0.0)) / 100), 2)
                                          if waehrung(sym) != "EUR" else None),
            "schluss_eur": round(float(kurs_eur), 2),
            "stueck": stueck, "einsatz_eur": round(stueck * kurs_eur, 2),
            "ext20_atr": round(rangwert(d, "ext20"), 2),
            "rang": rangwert(d, cfg["auswahl"]["feld"])}


# ------------------------------------------------------------------ Broker-Stop (USD/CHF)
def broker_stop(pos: dict, fx: float, cfg: dict) -> dict:
    """Review nach Trade 5 (User 2026-12-09, Entscheid A1 + A2). Die Regel rechnet in Heimatwaehrung auf
    Tagesdaten der Heimatboerse, der Broker-Stop liegt in EUR auf gettex. Drei von vier Ausstiegen bis
    Trade 5 hatten dort eine Ausfuehrungsluecke (NDX1 #22, WFC, CFR).
      A2 Puffer: Broker-Stop = Regel-Stop in EUR minus puffer_pct, damit FX-Rauschen und vorboersliche
         gettex-Kurse keinen Fehl-Stop ausloesen. Beruehrt der Kurs an der Heimatboerse den Regel-Stop
         (stop_beruehrt), ist der Ausstieg von Hand faellig (ausstieg_von_hand_faellig).
      A1 Quittung: stop_broker_eur traegt Claude ein, wenn der User den Broker-Stop meldet. Weicht er um
         mehr als toleranz_pct vom Vorschlag ab oder fehlt er, bleibt stop_broker_quittung_offen = True,
         und der Morning Check fuehrt den Punkt, bis er erledigt ist. Aendert LS-2 nicht."""
    bs = cfg.get("broker_stop") or {}
    puffer = float(bs.get("puffer_pct", 0.0)) / 100
    tol = float(bs.get("toleranz_pct", 0.3))
    p = dict(pos)
    p["stop_eur"] = round(float(p["stop"]) / fx, 2)
    soll = round(p["stop_eur"] * (1 - puffer), 2)
    p["stop_broker_vorschlag_eur"] = soll
    ist = p.get("stop_broker_eur")
    if ist is None:
        p["stop_broker_abweichung_pct"] = None
        p["stop_broker_quittung_offen"] = True
    else:
        abw = (float(ist) / soll - 1) * 100
        p["stop_broker_abweichung_pct"] = round(abw, 2)
        p["stop_broker_quittung_offen"] = abs(abw) > tol
    p["ausstieg_von_hand_faellig"] = bool(p.get("stop_beruehrt"))
    return p


# ------------------------------------------------------------------ Positionen
def stop_nachziehen(pos: dict, d: pd.DataFrame, cfg: dict) -> dict:
    """Erst pruefen, ob der bisherige Stop seit dem letzten Lauf beruehrt wurde, dann Chandelier
    nachziehen (nie lockern). Pflichtfelder: symbol, einstieg_datum, einstieg_kurs, stop_initial, stop."""
    p = dict(pos)
    seit = d.loc[d.index >= pd.Timestamp(p["einstieg_datum"])]
    if seit.empty:
        return p
    alt = float(p["stop"])
    zuletzt = pd.Timestamp(p.get("geprueft_bis") or p["einstieg_datum"])
    neu_bars = seit.loc[seit.index > zuletzt]
    p["stop_beruehrt"] = bool(p.get("stop_beruehrt")) or bool((neu_bars.Low <= alt).any())
    hoch = max(float(seit.Close.max()), float(p["einstieg_kurs"]))
    p["stop"] = max(alt, round(hoch - cfg["chandelier_atr"] * float(seit.atr.iloc[-1]), 4))   # nie lockern, auch nicht durch Rundung
    p["hoechster_schluss"] = round(hoch, 4)
    p["handelstage"] = int(len(seit) - 1)
    p["zeitausstieg_faellig"] = p["handelstage"] >= cfg["max_ht"]
    risk = float(p["einstieg_kurs"]) - float(p["stop_initial"])
    p["r_offen"] = round((float(seit.Close.iloc[-1]) - float(p["einstieg_kurs"])) / risk, 2) if risk > 0 else None
    p["geprueft_bis"] = seit.index[-1].date().isoformat()
    p["abgesichert"] = float(p["stop"]) >= float(p["einstieg_kurs"])
    return p


def _fx(p: dict, fx_usd) -> float:
    return fx_kurs(p.get("waehrung", waehrung(p.get("symbol", ""))), fx_usd)


def rest_risiko_eur(p: dict, cfg: dict, fx_usd: float) -> float:
    """Offenes Risiko bis zum aktuellen Stop in EUR (0, sobald Stop >= Einstieg)."""
    e, stop = float(p["einstieg_kurs"]), float(p["stop"])
    if stop >= e:
        return 0.0
    if p.get("stueck"):
        return (e - stop) * float(p["stueck"]) / _fx(p, fx_usd)
    anfang = e - float(p.get("stop_initial", stop))
    return cfg["r_eur"] * ((e - stop) / anfang if anfang > 0 else 1.0)


def einsatz_eur(p: dict, cfg: dict, fx_usd: float) -> float:
    if p.get("einsatz_eur"):
        return float(p["einsatz_eur"])
    if p.get("stueck"):
        return float(p["stueck"]) * float(p["einstieg_kurs"]) / _fx(p, fx_usd)
    return float(cfg.get("max_einsatz_eur", 0))


def rest_risiko_r(p: dict) -> float:
    """Restrisiko in R wie im Backtest (slots_risikobudget.rest_am): Abstand Einstieg zu aktuellem
    Stop relativ zum Anfangsrisiko derselben Position, hoechstens 1 R, 0 sobald Stop >= Einstieg.
    Ein Fill ueber dem Signalschluss oder ein Waehrungseffekt macht eine Position in EUR teurer,
    in R zaehlt sie trotzdem 1 (Bugfix 2026-11-11, User: NEM fehlte 1,46 EUR, weil der Job in EUR zaehlte)."""
    e, stop = float(p["einstieg_kurs"]), float(p["stop"])
    if stop >= e:
        return 0.0
    anfang = e - float(p.get("stop_initial", stop))
    return min(1.0, (e - stop) / anfang) if anfang > 0 else 1.0


def budget(pos: list[dict], cfg: dict, fx_usd: float) -> dict:
    """Risikobudget in R (massgeblich, wie der Backtest) plus EUR-Werte zur Information.
    risiko_frei_eur = risiko_frei_r x r_eur, also die freie Kapazitaet in EUR-Gegenwert;
    risiko_offen_eur ist das tatsaechliche Restrisiko in EUR und kann ueber budget_eur liegen."""
    risiko = sum(rest_risiko_eur(p, cfg, fx_usd) for p in pos)
    offen_r = sum(rest_risiko_r(p) for p in pos)
    kapital = sum(einsatz_eur(p, cfg, fx_usd) for p in pos)
    b_r = float(cfg["risiko_budget_r"])
    frei_r = max(0.0, b_r - offen_r)
    return {"budget_r": b_r, "risiko_offen_r": round(offen_r, 2), "risiko_frei_r": round(frei_r, 2),
            "budget_eur": round(b_r * cfg["r_eur"], 2), "risiko_offen_eur": round(risiko, 2),
            "risiko_frei_eur": round(frei_r * cfg["r_eur"], 2),
            "kapital_eur": cfg["kapital_eur"], "kapital_gebunden_eur": round(kapital, 2),
            "kapital_frei_eur": round(max(0.0, cfg["kapital_eur"] - kapital), 2)}


def zuege_markieren(kand: list[dict], bud: dict, pos: list[dict] | None = None, deckel: dict | None = None) -> int:
    """Kandidaten in Rangfolge markieren, solange Risiko- und Kapitalbudget reichen und der
    Waehrungsdeckel (z. B. {"CHF": 1} = hoechstens eine Schweizer Position) nicht voll ist.
    Jeder neue Kandidat belegt 1 R, wie im Backtest (belegt + 1 <= Budget). Ohne Zug traegt der
    Kandidat den Grund in `grund` (Reihenfolge: 0 Stueck, CHF-Deckel, Budget, Kapital)."""
    r_frei, k_frei, n = bud["risiko_frei_r"] + 1e-6, bud["kapital_frei_eur"] + 0.01, 0
    belegt: dict[str, int] = {}
    for p in pos or []:
        w = p.get("waehrung", waehrung(p.get("symbol", "")))
        belegt[w] = belegt.get(w, 0) + 1
    for c in kand:
        w = c.get("waehrung", waehrung(c.get("symbol", "")))
        voll = deckel is not None and w in deckel and belegt.get(w, 0) >= deckel[w]
        grund = ("0 Stueck" if c["stueck"] <= 0 else f"{w}-Deckel" if voll else "Budget" if r_frei < 1.0
                 else "Kapital" if c["einsatz_eur"] > k_frei else None)
        c["zug"] = grund is None
        if grund:
            c["grund"] = grund
        else:
            c.pop("grund", None)
            r_frei -= 1.0; k_frei -= c["einsatz_eur"]; n += 1
            belegt[w] = belegt.get(w, 0) + 1
    return n


def papier_update(p: dict, d: pd.DataFrame, cfg: dict) -> dict:
    """Abgelehntes Signal mit denselben Regeln Tag fuer Tag weiterfuehren (wie der Backtest:
    Stop zuerst, dann Chandelier auf Schlusskurs, Zeitausstieg am Schluss von Tag max_ht).

    Mit signal_datum startet der Papier-Trade wie ein realer Fill: Einstieg zur Eroeffnung des
    Folgetags (fehlt einstieg_kurs, traegt der Job ihn ein), Stop bleibt vom Signalschluss, der
    Einstiegstag zaehlt als Handelstag 0 und sein Tief gilt schon gegen den Stop. R bezieht sich
    auf das geplante Risiko (signal_kurs - stop_initial), weil die Stueckzahl am Signal haengt.
    Eroeffnung schon unter dem Stop: kein Trade, r = 0. Neue Vetos legt der Chat mit Signaltag und
    Signalschluss in einstieg_datum/einstieg_kurs an; sie werden beim ersten Lauf umgesetzt. Bereits
    laufende Eintraege (geprueft_bis gesetzt) bleiben unveraendert."""
    roh = p
    p = dict(p)
    if p.get("ausstieg_datum"):
        return p
    s0 = float(p["stop_initial"])
    if not p.get("signal_datum") and not p.get("geprueft_bis") and not p.get("handelstage"):
        p.update(signal_datum=p["einstieg_datum"], signal_kurs=float(p["einstieg_kurs"]), einstieg_kurs=None)
    if p.get("signal_datum") and p.get("einstieg_kurs") is None:
        t1 = d.loc[d.index > pd.Timestamp(p["signal_datum"])]
        if t1.empty:
            return dict(roh)
        o = float(t1.Open.iloc[0])
        tag = t1.index[0].date().isoformat()
        p.update(einstieg_datum=tag, einstieg_kurs=round(o, 4))
        if o <= s0:
            p.update(ausstieg_datum=tag, ausstieg_kurs=round(o, 4), grund_ausstieg="kein_trade_eroeffnung_unter_stop", r=0.0)
            return p
    e = float(p["einstieg_kurs"])
    risk = float(p.get("signal_kurs", e)) - s0
    stop = float(p.get("stop", s0))
    hoch = float(p.get("hoechster_schluss", e))
    zuletzt = pd.Timestamp(p.get("geprueft_bis") or p.get("signal_datum") or p["einstieg_datum"])
    ht = int(p.get("handelstage", -1 if p.get("signal_datum") else 0))
    for ts, row in d.loc[d.index > zuletzt].iterrows():
        ht += 1
        if row.Low <= stop:
            px = min(float(row.Open), stop)
            p.update(ausstieg_datum=ts.date().isoformat(), ausstieg_kurs=round(px, 4), grund_ausstieg="stop",
                     r=round((px - e) / risk, 2))
            break
        hoch = max(hoch, float(row.Close))
        stop = max(stop, hoch - cfg["chandelier_atr"] * float(row.atr))
        if ht >= cfg["max_ht"]:
            p.update(ausstieg_datum=ts.date().isoformat(), ausstieg_kurs=round(float(row.Close), 4),
                     grund_ausstieg="zeit", r=round((float(row.Close) - e) / risk, 2))
            break
        p["geprueft_bis"] = ts.date().isoformat()
    p.update(stop=math.ceil(stop * 1e4) / 1e4, hoechster_schluss=round(hoch, 4), handelstage=ht)   # Rundung nie lockernd
    if not p.get("ausstieg_datum"):
        # User 2026-12-30: letzter Schluss und Papier-R wie r_offen bei echten Positionen, damit der
        # Morning Check nicht vom Digest-Universum abhaengt (R auf das geplante Risiko wie r).
        p.update(schluss=round(float(d.Close.iloc[-1]), 4), schluss_datum=d.index[-1].date().isoformat(),
                 r_offen=round((float(d.Close.iloc[-1]) - e) / risk, 2) if risk > 0 else None)
    return p


def sperre(st: dict, cfg: dict) -> Optional[str]:
    zu = [t for t in st.get("abgeschlossen", []) if t.get("platz") != "hoch_atr"]   # Hoch-ATR-Platz zaehlt nicht
    n = len(zu)
    # User 2026-12-14: Fehler-Abschluesse (Ausfuehrung) zaehlen nicht auf die Notbremse, wohl aber fuer die Reviews
    nb = [t for t in zu if not (cfg.get("notbremse_ohne_fehler") and t.get("grund_ausstieg") == "fehler")]
    summe = sum(float(t.get("r", 0)) for t in nb)
    if summe <= cfg["notbremse_r"]:
        return f"Notbremse: kumuliert {summe:+.2f} R nach {n} Trades (ohne Fehler-Abschluesse)" \
            if len(nb) < n else f"Notbremse: kumuliert {summe:+.2f} R nach {n} Trades"
    erledigt = {int(k) for k, v in (st.get("reviews") or {}).items() if v}
    for schwelle in cfg["reviews"]:
        if n >= schwelle and schwelle not in erledigt:
            art = "Vollreview" if schwelle == cfg["reviews"][-1] else "Zwischenreview"
            return f"{art} nach Trade {schwelle} faellig"
    return None


# ------------------------------------------------------------------ Ausgabe
def render(st: dict, cfg: dict) -> str:
    L = [f"# Lern-Spur {cfg['version']} — {st['stand']}", ""]
    if st.get("sperre"):
        L += [f"**GESPERRT: {st['sperre']}.** Keine neuen Lern-Trades bis zum Review.", ""]
    pos = st.get("positionen", [])
    if pos:
        L += ["Offene Lern-Trades:", "", "| Symbol | Einstieg | Stop neu | R offen | HT | Hinweis |", "|---|---|---|---|---|---|"]
        for p in pos:
            if p.get("ausstieg_von_hand_faellig"):
                hinweis = "AUSSTIEG von Hand fällig (Regel-Stop berührt)"
            elif p.get("stop_beruehrt"):
                hinweis = "Stop berührt?"
            elif p.get("zeitausstieg_faellig"):
                hinweis = "Zeitausstieg fällig"
            elif p.get("stop_broker_quittung_offen"):
                hinweis = f"Broker-Stop auf {p['stop_broker_vorschlag_eur']} € setzen und melden"
            elif p.get("abgesichert"):
                hinweis = "abgesichert, Platz frei"
            else:
                hinweis = ""
            L.append(f"| {p['symbol']} | {p['einstieg_kurs']} ({p['einstieg_datum']}) | {p['stop']} | {p.get('r_offen', '–')} | {p.get('handelstage', '–')} | {hinweis} |")
        L.append("")
    b = st.get("budget") or {}
    k = st.get("kandidaten", [])
    if b:
        L.append(f"Risiko offen {b.get('risiko_offen_r', 0):.2f} von {b.get('budget_r', 0):.0f} R "
                 f"({b['risiko_offen_eur']:.0f} €), Kapital gebunden "
                 f"{b['kapital_gebunden_eur']:.0f} von {b['kapital_eur']:.0f} €.")
    if k:
        n = sum(1 for c in k if c.get("zug"))
        L += [f"Signale heute: {len(k)}, davon im Budget: {n}.", "",
              "| # | Symbol | Schluss | Stop | Stop € (gettex) | Stück | Einsatz € | R € | ATR % |", "|---|---|---|---|---|---|---|---|---|"]
        for i, c in enumerate(k[:max(n + 2, 3)], 1):
            mark = " ⚡" if c.get("zug") and not st.get("sperre") else ""
            zusatz = (f" (nachgeholt, Signal {c.get('signal_datum')})" if c.get("nachgeholt") else "") + \
                     (" [RSI 4h > 75]" if c.get("a6_rsi4h_ueber") else "")
            L.append(f"| {i}{mark} | {c['symbol']}{zusatz} | {c['schluss']} {c['waehrung']} | {c['stop_vorschlag']} | "
                     f"{c.get('stop_vorschlag_eur', '–')} | {c['stueck']} | "
                     f"{c['einsatz_eur']:.0f} | {c['r_eur_effektiv']:.0f} | {c['atr_pct'] * 100:.1f} |")
    else:
        L.append("Heute keine Signale.")
    hk = st.get("hoch_kandidaten", [])
    if hk:
        L += ["", "Hoch-ATR-Platz (1 Position, ausserhalb der 3 R): " + "; ".join(
            f"{c['symbol']}{' ⚡' if c.get('zug') else ' (' + str(c.get('grund')) + ')'} ATR {c['atr_pct'] * 100:.1f} %"
            for c in hk)]
    for w in st.get("wartend", []):
        x = w.get("wahl_4h_ausgeloest")
        L.append(f"Wahl-Einstieg 4h offen: {w['symbol']} bis {w['wahl_4h_bis']}"
                 + (f", ausgeloest am {x['tag']} (Kerze {x['kerze']}) zu {x['schluss']}" if x else ""))
    rg = st.get("regime") or {}
    if rg.get("puls30") is not None or rg.get("breite") is not None:
        L.append(f"Info: Puls {rg.get('puls30')} R (letzte {rg.get('puls_n')} Universums-Signale), "
                 f"Breite {rg.get('breite')} (keine Regel).")
    if st.get("daten_veraltet"):
        L.append(f"Tagesbalken verspaetet: {', '.join(st['daten_veraltet'][:12])}"
                 + (" …" if len(st['daten_veraltet']) > 12 else "") + " (Signale werden nachgeholt).")
    zu = st.get("abgeschlossen", [])
    if zu:
        L += ["", f"Abgeschlossen: {len(zu)} Trades, Summe {sum(float(t.get('r', 0)) for t in zu):+.2f} R."]
    ha, hab = st.get("hoch_atr", []), st.get("hoch_atr_abgeschlossen", [])
    if ha or hab:
        L += [f"Hoch-ATR (Papier): {len(ha)} laufen ({', '.join(p['symbol'] for p in ha) or '–'}), "
              f"{len(hab)} abgeschlossen" + (f", Summe {sum(float(t.get('r', 0)) for t in hab):+.2f} R." if hab else ".")]
    ab = st.get("abgelehnt_abgeschlossen", [])
    if st.get("abgelehnt") or ab:
        L += [f"Vetos: {len(st.get('abgelehnt', []))} laufen als Papier-Trade, {len(ab)} abgeschlossen"
              + (f", Summe {sum(float(t.get('r', 0)) for t in ab):+.2f} R." if ab else ".")]
    return "\n".join(L) + "\n"


def hoch_atr_lauf(st: dict, dd: dict, cfg: dict, syms: set, pos_syms: list, stand, fx_usd) -> tuple[list, list]:
    """Laufende Hoch-ATR-Papier-Trades fortschreiben (wie Vetos: Einstieg Eroeffnung T+1, Stop vom
    Signalschluss, R auf das geplante Risiko) und neue Signale des Tages anlegen."""
    lauf, fertig = [], list(st.get("hoch_atr_abgeschlossen", []))
    for p in st.get("hoch_atr", []):
        q = papier_update(p, dd[p["symbol"]], cfg) if p["symbol"] in dd else p
        (fertig if q.get("ausstieg_datum") else lauf).append(q)
    if not (cfg.get("hoch_atr_papier") or {}).get("aktiv"):
        return lauf, fertig
    belegt = {p["symbol"] for p in lauf} | set(pos_syms)
    for s, d in sorted(dd.items()):
        if s in belegt or d.index[-1].date() != stand:
            continue
        art = hoch_atr_art(s, d, cfg, syms)
        if not art:
            continue
        k = kandidat(s, d, cfg, fx_usd)
        lauf.append({"symbol": s, "waehrung": k["waehrung"], "art": art, "signal_datum": stand.isoformat(),
                     "signal_kurs": k["schluss"], "einstieg_datum": stand.isoformat(), "einstieg_kurs": None,
                     "stop_initial": k["stop_vorschlag"], "stop": k["stop_vorschlag"],
                     "stop_vorschlag_eur": k["stop_vorschlag_eur"], "atr_pct": k["atr_pct"],
                     "ext20_atr": k["ext20_atr"], "stueck_waere": k["stueck"], "einsatz_eur_waere": k["einsatz_eur"]})
    return lauf, fertig



# ------------------------------------------------------------------ Entscheide 2026-12-12 (Diagnose LS-2)
# Projekt-Doc trading/LS2_Diagnose_und_Chart-Regeln_2026-12-12.md, Branch research/ls2-diagnose-2026-12-12.
# 1 Bugfix Job-Luecke: Vom 2026-11-09 bis 2026-12-03 fehlten 17 von 38 Signalen. Jeder Wert wird jetzt auf
#   seinem EIGENEN letzten fertigen Balken geprueft (nicht mehr nur, wenn er auf den globalen `stand` faellt),
#   Kreuzungen der letzten `nachhol_tage` Balken, die noch nicht gemeldet sind, werden nachgeholt
#   (`nachgeholt` = True), und der Abruf laedt 3 Jahre, damit die EMA200 der des Backtests entspricht (GE).
# 3 Wahl-Einstieg 4h (B4a): Kauf fruehestens zum Schluss der ersten gruenen 4h-Kerze nach einer roten,
#   Fenster T+1..T+5, Stop = Fill - 1,5 ATR (ATR des Vortags). Backtest: gleichwertig mit B0. Kandidaten
#   mit Zug reservieren Budget in `wartend`, bis Fill, Veto oder Fensterende.
# 4 Schattenflag A6: RSI14 auf 4h > 75 am Signalschluss (Backtest -0,38 R, vorlaeufig). Nur Information;
#   ein geflaggtes Signal darf der User per Veto auf Papier legen.
# 5 Hoch-ATR-Platz: eine Position mit 1 R fuer ATR% 6-12 %, ausserhalb der 3 R und der 20 Lern-Trades.
# 6 Regime-Infozeile: Puls (Oe R der letzten 30 geschlossenen Universums-Signale, Regel B0) und Marktbreite.
#   Keine Handelsregel (kein Flag trug im Backtest).


def signal_tage(d: pd.DataFrame, cfg: dict, n: int, atr_min: float, atr_max: float) -> list:
    """Signaltage (Kreuzung wie kreuz_heute) unter den letzten n Balken mit atr_min <= ATR% <= atr_max."""
    if len(d) < 211:
        return []
    s = cfg["signal"]
    ue = d.ema20 > d.ema50
    m = ue & ~ue.shift(fill_value=True) & (d.Close > d.ema200) & (d.atrp >= max(atr_min, s["atr_pct_min"]))
    m = m & (d.atrp <= atr_max)
    if s.get("ema50_ueber_ema200"):
        m = m & (d.ema50 > d.ema200)
    tail = m.iloc[-n:]
    return [t for t, v in tail.items() if bool(v)]


def _gemeldet_key(sym: str, t) -> str:
    return f"{sym}|{pd.Timestamp(t).date().isoformat()}"


def nachhol_kandidaten(dd: dict, syms: set, cfg: dict, fx_usd, ausschluss: set, gemeldet: set,
                       stand, atr_min: float, atr_max: float) -> list[dict]:
    """Kandidaten aus den letzten nachhol_tage Balken je Wert, die noch nicht gemeldet sind."""
    n = int((cfg.get("nachholen") or {}).get("tage", 3))
    out = []
    for s, d in dd.items():
        if s not in syms or s in ausschluss or d.empty:
            continue
        for t in signal_tage(d, cfg, n, atr_min, atr_max):
            if _gemeldet_key(s, t) in gemeldet:
                continue
            k = kandidat(s, d.loc[:t], cfg, fx_usd)
            k["signal_datum"] = pd.Timestamp(t).date().isoformat()
            k["nachgeholt"] = pd.Timestamp(t).date() != stand
            if k["nachgeholt"]:
                k["schluss_aktuell"] = round(float(d.Close.iloc[-1]), 4)
                if float(d.Close.iloc[-1]) <= k["stop_vorschlag"]:
                    k["unter_stop"] = True
            out.append(k)
    return out


def _bdays_nach(t: str, n: int) -> str:
    return (pd.Timestamp(t) + pd.offsets.BDay(n)).date().isoformat()


def wartend_fortschreiben(st: dict, stand, pos_syms: set) -> list[dict]:
    """Reservierte Wahl-Einstiege behalten, bis Fill (Position), Veto (abgelehnt) oder Fensterende.

    Bugfix 2026-12-21: Vetos wurden bisher nicht geprueft, ein abgelehnter Wert hielt sein 1 R bis
    zum Fensterende reserviert (Anlass DSY.PA). Ein Veto passt, wenn Symbol und Signaltag gleich sind;
    der Signaltag steht in signal_datum oder, bei frisch eingetragenen Vetos, in einstieg_datum."""
    vetos = {(p.get("symbol"), str(p.get("signal_datum") or p.get("einstieg_datum")))
             for p in st.get("abgelehnt", []) + st.get("abgelehnt_abgeschlossen", [])}
    bleiben = []
    for w in st.get("wartend", []):
        if w["symbol"] in pos_syms:
            continue
        if (w["symbol"], str(w.get("signal_datum"))) in vetos:
            continue
        if pd.Timestamp(w["wahl_4h_bis"]).date() < stand:
            continue
        bleiben.append(w)
    return bleiben


def _rsi(closes: pd.Series, period: int = 14) -> pd.Series:
    delta = closes.diff()
    up = delta.clip(lower=0.0).ewm(alpha=1 / period, adjust=False).mean()
    dn = (-delta.clip(upper=0.0)).ewm(alpha=1 / period, adjust=False).mean()
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = up / dn
    return (100 - 100 / (1 + rs)).replace([np.inf, -np.inf], 100.0)


def vier_h(h: pd.DataFrame) -> pd.DataFrame:
    """60m -> 4h je Handelstag (Bloecke zu vier Stundenbalken, wie intraday_4h/TradingView), mit RSI14."""
    if h is None or h.empty:
        return pd.DataFrame()
    h = h.dropna(subset=["Open", "High", "Low", "Close"]).sort_index()
    idx = h.index.tz_localize(None) if getattr(h.index, "tz", None) is not None else h.index
    h = h.set_axis(idx)
    tag = pd.Series(idx.normalize(), index=idx)
    blk = tag.groupby(tag).cumcount() // 4
    g = h.groupby([tag.values, blk.values])
    k = pd.DataFrame({"Open": g.Open.first(), "High": g.High.max(), "Low": g.Low.min(), "Close": g.Close.last()})
    k.index = k.index.set_names(["tag", "block"])
    k = k.reset_index()
    k["rsi14"] = _rsi(k.Close).values
    return k


def rsi4h_am(k4: pd.DataFrame, t) -> Optional[float]:
    if k4 is None or k4.empty:
        return None
    vor = k4[k4.tag <= pd.Timestamp(t).normalize()]
    if vor.empty or vor.tag.iloc[-1] != pd.Timestamp(t).normalize() or len(vor) < 30:
        return None
    v = float(vor.rsi14.iloc[-1])
    return round(v, 1) if np.isfinite(v) else None


def wahl_4h_ausgeloest(k4: pd.DataFrame, signal_datum: str, bis: str) -> Optional[dict]:
    """Erste gruene 4h-Kerze nach mindestens einer roten in T+1..T+5 (Backtest-Variante B4a)."""
    if k4 is None or k4.empty:
        return None
    f = k4[(k4.tag > pd.Timestamp(signal_datum)) & (k4.tag <= pd.Timestamp(bis))]
    rot = False
    for _, z in f.iterrows():
        if z.Close > z.Open:
            if rot:
                return {"tag": z.tag.date().isoformat(), "kerze": int(z.block) + 1, "schluss": round(float(z.Close), 4)}
        else:
            rot = True
    return None


def lade_1h(symbole: list[str]) -> dict[str, pd.DataFrame]:
    if not symbole:
        return {}
    try:
        import yfinance as yf
        df = yf.download(sorted(set(symbole)), period="60d", interval="60m", auto_adjust=False,
                         group_by="ticker", progress=False, threads=False)
    except Exception as e:  # noqa: BLE001
        print("1h-Abruf fehlgeschlagen:", e)
        return {}
    out = {}
    for s in set(symbole):
        try:
            sub = df[s] if isinstance(df.columns, pd.MultiIndex) else df
            sub = sub[["Open", "High", "Low", "Close"]].dropna(subset=["Close"])
            if len(sub):
                out[s] = vier_h(sub)
        except Exception:  # noqa: BLE001
            pass
    return out


def _b0_r(d: pd.DataFrame, i: int, cfg: dict) -> tuple[Optional[float], Optional[pd.Timestamp]]:
    """Ergebnis eines Signals mit der Live-Regel B0 (Eroeffnung T+1, Stop vom Signalschluss, Chandelier,
    Zeitausstieg). None, solange offen."""
    O, H, L, C, A = (d.Open.to_numpy(float), d.High.to_numpy(float), d.Low.to_numpy(float),
                     d.Close.to_numpy(float), d.atr.to_numpy(float))
    n = len(C)
    if i + 1 >= n:
        return None, None
    stop = C[i] - cfg["stop_atr"] * A[i]
    rp = cfg["stop_atr"] * A[i]
    e = O[i + 1]
    if not np.isfinite(e) or e <= stop:
        return 0.0, d.index[i + 1]
    hoch = None
    for j in range(i + 1, min(n, i + 1 + cfg["max_ht"] + 1)):
        if L[j] <= stop:
            return (min(O[j], stop) - e) / rp, d.index[j]
        hoch = C[j] if hoch is None else max(hoch, C[j])
        stop = max(stop, hoch - cfg["chandelier_atr"] * A[j])
        if j - (i + 1) >= cfg["max_ht"]:
            return (C[j] - e) / rp, d.index[j]
    return None, None


def regime(dd: dict, syms: set, cfg: dict, stand) -> dict:
    """Infozeile (keine Regel): Puls = Oe R der letzten 30 bis `stand` geschlossenen Universums-Signale
    (B0), Breite = Anteil der Werte mit aktuellem Balken und Schluss ueber EMA50."""
    ende = []
    s_cfg = cfg["signal"]
    for s, d in dd.items():
        if s not in syms or len(d) < 260:
            continue
        ue = d.ema20 > d.ema50
        m = (ue & ~ue.shift(fill_value=True) & (d.Close > d.ema200) & (d.ema50 > d.ema200)
             & (d.atrp >= s_cfg["atr_pct_min"]) & (d.atrp <= s_cfg["atr_pct_max"]))
        for i in np.flatnonzero(m.to_numpy()):
            if i < 210 or d.index[i] < d.index[-1] - pd.Timedelta(days=400):
                continue
            r, ex = _b0_r(d, int(i), cfg)
            if r is not None:
                ende.append((ex, r))
    ende.sort(key=lambda x: x[0])
    letzte = [r for ex, r in ende if pd.Timestamp(ex).date() <= stand][-30:]
    akt = [d for s, d in dd.items() if s in syms and len(d) and d.index[-1].date() == stand]
    breite = (sum(1 for d in akt if d.Close.iloc[-1] > d.ema50.iloc[-1]) / len(akt)) if len(akt) >= 50 else None
    return {"puls30": round(float(np.mean(letzte)), 2) if len(letzte) >= 30 else None,
            "puls_n": len(letzte), "breite": round(breite, 2) if breite is not None else None,
            "breite_n": len(akt), "hinweis": "Information, keine Regel (Diagnose 2026-12-12: kein Regime-Flag trug)"}


def hoch_platz_markieren(hk: list[dict], pos: list[dict], wartend: list[dict], cfg: dict) -> None:
    """Hoch-ATR-Platz (User 2026-12-12): hoechstens max_positionen Positionen mit platz 'hoch_atr'."""
    hp = cfg.get("hoch_atr_platz") or {}
    belegt = sum(1 for p in pos if p.get("platz") == "hoch_atr") + sum(1 for w in wartend if w.get("platz") == "hoch_atr")
    frei = int(hp.get("max_positionen", 1)) - belegt
    for c in hk:
        if c.get("unter_stop"):
            c["zug"], c["grund"] = False, "unter Stop"
        elif c["stueck"] <= 0:
            c["zug"], c["grund"] = False, "0 Stueck"
        elif frei <= 0:
            c["zug"], c["grund"] = False, "Hoch-ATR-Platz belegt"
        else:
            c["zug"] = True
            c.pop("grund", None)
            frei -= 1


# ------------------------------------------------------------------ main
PERIODE = "3y"   # Bugfix 2026-12-12: 15 Monate verschoben die EMA200 gegen den Backtest (GE 2026-11-13)


def _lade(symbole: list[str]) -> dict[str, pd.DataFrame]:
    import time
    import yfinance as yf
    out = {}
    for i in range(0, len(symbole), 50):
        chunk = symbole[i:i + 50]
        df = yf.download(chunk, period=PERIODE, auto_adjust=True, group_by="ticker", progress=False, threads=True)
        for s in chunk:
            try:
                d = (df[s] if len(chunk) > 1 else df)[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])
                if len(d) > 210:
                    out[s] = d
            except Exception:
                pass
        time.sleep(1)
    return out


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfg", default="config/lern_spur.yaml")
    ap.add_argument("--cfg-dir", default="config")
    ap.add_argument("--state-dir", default="state")
    ap.add_argument("--md", default=None)
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.cfg).read_text(encoding="utf-8"))
    syms = universum(Path(a.cfg_dir), cfg["suffixe_eur"], cfg.get("weitere_suffixe"))
    sp = Path(a.state_dir) / "lern_spur.json"
    st = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {
        "version": cfg["version"], "positionen": [], "abgeschlossen": [], "reviews": {}}
    pos_syms = [p["symbol"] for p in st.get("positionen", []) + st.get("abgelehnt", [])]
    hz = cfg.get("hoch_atr_papier") or {}
    zusatz = list(hz.get("zusatz_symbole") or []) if hz.get("aktiv") else []
    ha_syms = [p["symbol"] for p in st.get("hoch_atr", [])]
    daten = _lade(sorted(set(syms) | set(pos_syms) | set(zusatz) | set(ha_syms)))
    jetzt = datetime.now(timezone.utc)
    daten = {s: ohne_offenen_balken(s, d, jetzt) for s, d in daten.items()}   # Bugfix 2026-12-02
    import yfinance as yf
    fx_usd: dict[str, float] = {}
    for w, tick, ersatz in (("USD", "EURUSD=X", 1.10), ("CHF", "EURCHF=X", 0.94)):
        f = yf.download(tick, period="5d", progress=False)["Close"].dropna()
        fx_usd[w] = float(np.asarray(f).ravel()[-1]) if len(f) else ersatz
    dd = {s: ind(d) for s, d in daten.items()}
    stand = max(d.index[-1] for d in dd.values()).date()
    # Bugfix 2026-12-12: Werte mit verspaetetem Tagesbalken melden statt still zu verwerfen
    st["daten_veraltet"] = sorted(s for s, d in dd.items() if s in syms and d.index[-1].date() < stand)[:60]
    erstlauf = "signale_gemeldet" not in st
    gemeldet = set(st.get("signale_gemeldet") or [])
    wartend = wartend_fortschreiben(st, stand, set(pos_syms))
    ausschluss = set(pos_syms) | {w["symbol"] for w in wartend}
    amax = float(cfg["signal"]["atr_pct_max"])
    kand = nachhol_kandidaten(dd, set(syms), cfg, fx_usd, ausschluss, gemeldet, stand, 0.0, amax)
    hp = cfg.get("hoch_atr_platz") or {}
    hk: list[dict] = []
    if hp.get("aktiv"):
        cfg_h = dict(cfg, r_eur=float(hp.get("r_eur", cfg["r_eur"])))
        hk = nachhol_kandidaten(dd, set(syms) | set(zusatz), cfg_h, fx_usd, ausschluss, gemeldet, stand,
                                amax + 1e-9, float(hp.get("atr_pct_max", 0.12)))
        for c in hk:
            c["platz"] = "hoch_atr"
    if erstlauf:    # Erster Lauf mit Log: Vergangenes nicht nachholen, nur merken
        for c in kand + hk:
            if c.get("nachgeholt"):
                gemeldet.add(_gemeldet_key(c["symbol"], c["signal_datum"]))
        kand = [c for c in kand if not c.get("nachgeholt")]
        hk = [c for c in hk if not c.get("nachgeholt")]
    rk = lambda c: (math.isnan(c["rang"]), -c["rang"] if cfg["auswahl"]["absteigend"] else c["rang"])  # noqa: E731
    kand.sort(key=rk)
    hk.sort(key=rk)
    st["positionen"] = [stop_nachziehen(p, dd[p["symbol"]], cfg) if p["symbol"] in dd else p
                        for p in st.get("positionen", [])]
    for p in st["positionen"]:
        w = p.get("waehrung", waehrung(p["symbol"]))
        if w != "EUR":
            p.update(broker_stop(p, fx_kurs(w, fx_usd), cfg))
    lauf, fertig = [], st.get("abgelehnt_abgeschlossen", [])
    for p in st.get("abgelehnt", []):
        q = papier_update(p, dd[p["symbol"]], cfg) if p["symbol"] in dd else p
        (fertig if q.get("ausstieg_datum") else lauf).append(q)
    st["abgelehnt"], st["abgelehnt_abgeschlossen"] = lauf, fertig
    st["hoch_atr"], st["hoch_atr_abgeschlossen"] = hoch_atr_lauf(st, dd, cfg, set(syms), pos_syms, stand, fx_usd)
    pos_ls2 = [p for p in st["positionen"] if p.get("platz") != "hoch_atr"]
    w_ls2 = [w for w in wartend if w.get("platz") != "hoch_atr"]
    st["budget"] = budget(pos_ls2, cfg, fx_usd)
    st["budget"]["wartend_r"] = float(len(w_ls2))
    bud_eff = dict(st["budget"])
    bud_eff["risiko_frei_r"] = max(0.0, bud_eff["risiko_frei_r"] - len(w_ls2))
    bud_eff["kapital_frei_eur"] = max(0.0, bud_eff["kapital_frei_eur"] - sum(float(w.get("einsatz_eur", 0)) for w in w_ls2))
    # 4h: Schattenflag A6 und Wahl-Einstieg B4a
    we = cfg.get("einstieg_wahl_4h") or {}
    a6 = cfg.get("schattenflag_rsi4h") or {}
    k4 = lade_1h([c["symbol"] for c in kand + hk] + [w["symbol"] for w in wartend]) if (we.get("aktiv") or a6.get("aktiv")) else {}
    for c in kand + hk:
        r4 = rsi4h_am(k4.get(c["symbol"]), c["signal_datum"]) if k4 else None
        c["rsi4h"] = r4
        c["a6_rsi4h_ueber"] = (r4 is not None and r4 > float(a6.get("schwelle", 75))) if a6.get("aktiv") else None
    for w in wartend:
        if k4 and w["symbol"] in k4:
            w["wahl_4h_ausgeloest"] = wahl_4h_ausgeloest(k4[w["symbol"]], w["signal_datum"], w["wahl_4h_bis"])
    st["kandidaten"] = kand
    st["hoch_kandidaten"] = hk
    st["sperre"] = sperre(st, cfg)
    if not st.get("sperre"):
        gueltig = [c for c in kand if not c.get("unter_stop")]
        for c in kand:
            if c.get("unter_stop"):
                c["zug"], c["grund"] = False, "unter Stop"
        st["anzahl_zuege"] = zuege_markieren(gueltig, bud_eff, pos_ls2 + w_ls2, cfg.get("max_je_waehrung"))
        hoch_platz_markieren(hk, st["positionen"], wartend, cfg)
    else:
        st["anzahl_zuege"] = 0
        for c in kand + hk:
            c["zug"], c["grund"] = False, "Sperre"
    if we.get("aktiv"):
        for c in kand + hk:
            if c.get("zug"):
                c["wahl_4h_bis"] = _bdays_nach(c["signal_datum"], int(we.get("fenster_ht", 5)))
                c["stop_wahl_regel"] = "Fill - 1,5 x ATR des Vortags"
                wartend.append({k: c.get(k) for k in ("symbol", "waehrung", "signal_datum", "wahl_4h_bis", "schluss",
                                                      "atr", "stop_vorschlag", "einsatz_eur", "stueck", "platz",
                                                      "nachgeholt")})
    st["wartend"] = wartend
    for c in kand + hk:
        gemeldet.add(_gemeldet_key(c["symbol"], c["signal_datum"]))
    grenze = (pd.Timestamp(stand) - pd.Timedelta(days=30)).date().isoformat()
    st["signale_gemeldet"] = sorted(k for k in gemeldet if k.split("|")[1] >= grenze)
    try:
        st["regime"] = regime(dd, set(syms), cfg, stand)
    except Exception as e:  # noqa: BLE001  Infozeile darf den Lauf nie brechen
        st["regime"] = {"fehler": str(e)[:200]}
    st["version"] = cfg["version"]          # Regelwerk immer aus der Config, nicht aus dem alten Zustand
    st["stand"] = stand.isoformat()
    st["eurusd"] = round(fx_usd["USD"], 4)
    st["eurchf"] = round(fx_usd["CHF"], 4)
    st["aktualisiert"] = datetime.now(timezone.utc).isoformat(timespec="minutes")
    sp.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = render(st, cfg)
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
