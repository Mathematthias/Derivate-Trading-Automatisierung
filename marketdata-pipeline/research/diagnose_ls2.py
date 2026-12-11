"""LS-2-Diagnose, Chart-Einstieg (B), Chart-Veto (A) und Hoch-ATR (User-Auftrag 2026-12-11 abends).

Anlass: Seit dem Start am 2026-11-07 hat LS-2 keinen Gewinner gebracht, Papier-Trades eingeschlossen.
Fragen des Users: (1) Funktioniert etwas nicht, oder ist es der Markt? (2) Falls Markt: findet man solche
Phasen im Backtest und kann man sie kuenftig flaggen? (3) Chart-Regeln: Einstieg ueber 4h-Bestaetigung (B)
und Chart-Veto (A), auch fuer Werte mit hoeherer ATR.

PROTOKOLL (vorher festgelegt, 2026-12-12, keine Nachbesserung nach Ergebnis; Abweichungen im Bericht benennen)
--------------------------------------------------------------------------------------------------------------
Daten: Yahoo, auto_adjust, ab 2008, Universum wie atr_ls2.py (EUR/USD/CHF aus tier_a/b/c) plus HOCH_EXTRA
(volatile US-Werte ohne Ruestung, nur fuer die Hoch-ATR-Auswertung, sonst ausgeschlossen). Indizes ^GSPC,
^STOXX50E, ^VIX. 60-Minuten-Daten der letzten 730 Tage fuer die 4h-Varianten (je Handelstag: Kerze 1 = die
ersten vier Stundenbalken, Kerze 2 = der Rest; das entspricht der TradingView-Teilung 4h bei US- und
Xetra-Zeiten).
Signal LS-2: EMA20 kreuzt EMA50 nach oben, Schluss > EMA200, EMA50 > EMA200. ATR% 0,5-6 % = LS-2,
6-12 % = Hoch-ATR. Statistik nur ueber abgeschlossene Trades; Signale ab 2009.
Ausstieg ueberall wie live: Anfangsstop 1,5 ATR, Chandelier 3 ATR auf Schlusskurse, hoechstens 60 HT.

Teil D (Diagnose)
  D1 OOS: alle Signale ab 2026-09-01 mit B0 und Stand zum letzten Schluss; Abgleich mit den Job-Kandidaten
     (research/in/job_kandidaten.csv, aus der Git-Historie von state/lern_spur.json).
  D2 Pechgrenze: Anteil der Fenster aus 10 chronologisch aufeinanderfolgenden abgeschlossenen Signalen
     ohne einen Gewinner (R > 0), alle Signale und "je Tag nur das Signal mit der niedrigsten ATR%".
  D3 Kohorten: Ø R je Signalmonat (n >= 15), Anteil negativer Monate, die 12 schlechtesten Monate.
  D4 Regime-Flags (ex ante, Stand Signalschluss):
     F1 Puls: Ø R (B0) der letzten 30 Universums-Signale, die am Signaltag schon geschlossen sind, < 0
     F2 Schnellstopps: von den in den letzten 20 HT geschlossenen Signalen (mind. 10) endeten > 60 %
        per Stop nach hoechstens 5 HT
     F3 Heimatindex (^GSPC fuer USD, ^STOXX50E fuer EUR/CHF) schliesst unter seiner SMA50
     F4 Breite: Anteil des Universums mit Schluss > EMA50 unter 40 %
     F5 VIX-Schluss > 25
     Kriterium "traegt": Ø R(Flag an) < Ø R(Flag aus) in 09-17, 18-26 und 5 J, Abstand > 1 SE in 18-26,
     Flag-Anteil <= 40 % der Signale.
Teil B (Einstieg, Basis B0 = Eroeffnung T+1, Stop vom Signalschluss, R auf das geplante Risiko)
  B1 Ruecksetzer-Buy-Stop (Tagesdaten): Tage T+1..T+5, jeder Tag mit Schluss < Vortagesschluss setzt eine
     Kauf-Stop-Marke auf sein Hoch (juengster Ruecksetzer gilt); Fill am Folgetag ab T+2 bis T+6, sobald
     das Hoch die Marke erreicht, zu max(Eroeffnung, Marke). Kein Fill = kein Trade (0 R).
  B2 EMA20-Limit: Tage T+1..T+10 Limit auf die EMA20 des Vortags, Fill zu min(Eroeffnung, Limit).
  B3 Weiche: ext20 am Signaltag > 2 ATR -> B1, sonst B0.
  B4a 4h: in den 4h-Kerzen von T+1..T+5 nach mindestens einer roten Kerze die erste gruene Kerze, Fill zu
      deren Schluss. B4b wie B4a, aber die gruene Kerze muss ueber dem Hoch der letzten roten schliessen.
  Neue Varianten: Stop = Fill - 1,5 ATR (ATR des Vortags), R in Einheiten dieses Abstands. Am Fill-Tag
  loest der Stop nur aus, wenn der Tagesschluss darunter liegt (bei Limit B2: wenn das Tagestief darunter
  liegt). Kennzahl je SIGNAL (nicht gefuellt = 0 R), gepaart gegen B0 desselben Signals.
  Kriterium "traegt" (Tagesdaten): gepaarte Differenz > 0 in 09-17, 18-26 und 5 J und > 1 SE in 18-26.
  4h-Varianten nur 2 Jahre: gepaarte Differenz > 1 SE, ausdruecklich vorlaeufig.
Teil A (Veto-Filter am Signaltag, Ergebnis B0)
  A1 Widerstand: hoechstes Hoch der Tage T-120..T-5 liegt ueber dem Schluss, Abstand <= 0,5 ATR
  A2 RSI14 (Tag) > 70
  A3 Lauf: Schluss minus tiefstes Tief der letzten 6 Tage > 4 ATR
  A4 ext20 > 2,5 ATR
  A5 Docht: oberer Docht > 50 % der Tagesspanne
  A6 RSI14 auf 4h > 75 zum Signalschluss (nur 2 Jahre)
  Aany = A1 oder A2 oder A3 oder A4 oder A5.
  Kriterium "traegt": Ø R(geflaggt) < Ø R(nicht geflaggt) in 09-17, 18-26 und 5 J, Abstand > 1 SE in 18-26.
Teil H (Hoch-ATR): alle Kennzahlen getrennt fuer 0,5-6 % und 6-12 %, Kosten wie atr_ls2.py
  (4 EUR je Seite unter 500 EUR Einsatz).
Mehrfachtests: 5 Einstiegsvarianten, 7 Filter, 5 Flags. Bei 1 SE und drei Fenstern ist ein Zufallstreffer
je Test grob 5-10 % wahrscheinlich; ein einzelnes "traegt" ist deshalb ein Kandidat, kein Beweis.
Bias: Survivorship (heutige Indexmitglieder) hebt alle absoluten R; Vergleiche innerhalb derselben Signale
(gepaart) sind davon weit weniger betroffen.
"""
from __future__ import annotations

import argparse
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from backtest_wochenende import ind, laden, tab, universum  # noqa: E402

EUR = (".DE", ".PA", ".AS", ".MI", ".MC", ".BR", ".HE", ".VI")
HOCH_EXTRA = ["NET", "SHOP", "COIN", "HOOD", "SOFI", "AFRM", "UPST", "ROKU", "TTD", "MDB", "OKTA", "TWLO",
              "U", "RBLX", "DKNG", "XYZ", "SE", "NU", "CELH", "SMCI", "RIVN", "PLUG", "FSLR", "RUN", "CVNA",
              "ETSY", "PINS", "SNAP", "DOCU", "PATH", "AI", "IONQ", "CRSP", "MRNA", "EXAS", "Z", "LYFT",
              "UBER", "DASH", "PDD", "BABA", "NIO", "MARA", "RIOT", "W", "SQSP", "BILL", "ESTC", "GTLB", "IOT"]
IDX = ["^GSPC", "^STOXX50E", "^VIX"]
FEE_SEITE, R_EUR, DECKEL = 4.0, 50.0, 2000.0
MULT, MAX_HT = 3.0, 60
OOS_START = "2026-09-01"


# ------------------------------------------------------------------ Simulation
def arr(d):
    return (d.Open.to_numpy(float), d.High.to_numpy(float), d.Low.to_numpy(float), d.Close.to_numpy(float),
            d.atr.to_numpy(float))


def sim(A, k, fill, stop, rp, same_day="close"):
    """Trade ab Tag k zum Preis fill. same_day: 'open' (Fill zur Eroeffnung: Tief zaehlt),
    'low' (Limit: Tief zaehlt), 'close' (Intraday-Fill: nur Schluss unter Stop zaehlt).
    Rueckgabe: R, Exit-Index, Art, HT, MAE in R."""
    O, H, L, C, AT = A
    n = len(C)
    if same_day in ("open", "low"):
        if L[k] <= stop:
            px = min(O[k], stop) if same_day == "open" else stop
            return (px - fill) / rp, k, "stop", 0, (min(L[k], px) - fill) / rp
    elif C[k] <= stop:
        return (stop - fill) / rp, k, "stop", 0, (L[k] - fill) / rp
    tief = L[k]
    hoch = C[k]
    stop = max(stop, hoch - MULT * AT[k])
    for h in range(1, MAX_HT + 1):
        j = k + h
        if j >= n:
            return (C[-1] - fill) / rp, n - 1, "offen", h - 1, (tief - fill) / rp
        if L[j] <= stop:
            px = min(O[j], stop)
            tief = min(tief, px)
            return (px - fill) / rp, j, "stop", h, (tief - fill) / rp
        tief = min(tief, L[j])
        hoch = max(hoch, C[j])
        stop = max(stop, hoch - MULT * AT[j])
    j = min(k + MAX_HT, n - 1)
    return (C[j] - fill) / rp, j, "zeit", MAX_HT, (tief - fill) / rp


def leer():
    return {"R": 0.0, "fill": False, "exit_i": None, "art": "kein_fill", "ht": np.nan, "mae": np.nan, "k": None}


def b0(A, i):
    O, H, L, C, AT = A
    n = len(C)
    if i + 1 >= n:
        return {**leer(), "art": "offen_vor_einstieg"}
    stop = C[i] - 1.5 * AT[i]
    rp = 1.5 * AT[i]
    e = O[i + 1]
    if not np.isfinite(e) or e <= 0:
        return {**leer(), "art": "fehlt"}
    if e <= stop:
        return {**leer(), "art": "gap_unter_stop"}
    r, x, art, ht, mae = sim(A, i + 1, e, stop, rp, "open")
    return {"R": r, "fill": True, "exit_i": x, "art": art, "ht": ht, "mae": mae, "k": i + 1}


def b1(A, i):
    O, H, L, C, AT = A
    n = len(C)
    marke = None
    for k in range(i + 1, min(i + 7, n)):
        if marke is not None and H[k] >= marke:
            fill = max(O[k], marke)
            rp = 1.5 * AT[k - 1]
            r, x, art, ht, mae = sim(A, k, fill, fill - rp, rp, "close")
            return {"R": r, "fill": True, "exit_i": x, "art": art, "ht": ht, "mae": mae, "k": k}
        if k <= i + 5 and C[k] < C[k - 1]:
            marke = H[k]
    if i + 6 >= n:
        return {**leer(), "art": "offen_vor_einstieg"}
    return leer()


def b2(A, i, ema20):
    O, H, L, C, AT = A
    n = len(C)
    for k in range(i + 1, min(i + 11, n)):
        lim = ema20[k - 1]
        if L[k] <= lim:
            fill = min(O[k], lim)
            rp = 1.5 * AT[k - 1]
            r, x, art, ht, mae = sim(A, k, fill, fill - rp, rp, "low")
            return {"R": r, "fill": True, "exit_i": x, "art": art, "ht": ht, "mae": mae, "k": k}
    if i + 10 >= n:
        return {**leer(), "art": "offen_vor_einstieg"}
    return leer()


# ------------------------------------------------------------------ 4h-Daten
def laden_1h(symbole, cache: Path):
    if cache.exists():
        return pickle.loads(cache.read_bytes())
    import yfinance as yf
    data = {}

    def hole(chunk):
        try:
            df = yf.download(chunk, period="730d", interval="60m", auto_adjust=True, group_by="ticker",
                             threads=True, progress=False)
        except Exception as e:  # noqa: BLE001
            print("1h-Download-Fehler", chunk[:3], e)
            return
        for s in chunk:
            try:
                d = df[s] if len(chunk) > 1 else df
                if isinstance(d.columns, pd.MultiIndex):
                    d.columns = d.columns.get_level_values(-1)
                d = d[["Open", "High", "Low", "Close"]].dropna(subset=["Close"])
                if len(d) > 200:
                    data[s] = d
            except Exception:  # noqa: BLE001
                pass

    for i in range(0, len(symbole), 30):
        hole(symbole[i:i + 30])
        time.sleep(2)
    fehlend = [s for s in symbole if s not in data]
    for i in range(0, len(fehlend), 15):
        hole(fehlend[i:i + 15])
        time.sleep(3)
    cache.write_bytes(pickle.dumps(data))
    return data


def vier_h(h: pd.DataFrame, daily: pd.DataFrame):
    """60m -> 4h-Kerzen je Handelstag (erste vier Stundenbalken, Rest), auf Tagesdaten-Skala (auto_adjust)."""
    idx = h.index
    if getattr(idx, "tz", None) is not None:
        idx = idx.tz_localize(None)
    h = h.copy()
    h.index = idx
    h["tag"] = h.index.normalize()
    h["pos"] = h.groupby("tag").cumcount()
    h["teil"] = (h.pos >= 4).astype(int)
    g = h.groupby(["tag", "teil"])
    k = pd.DataFrame({"Open": g.Open.first(), "High": g.High.max(), "Low": g.Low.min(), "Close": g.Close.last()})
    k = k.reset_index()
    # Faktor Tagesdaten / Stundendaten je Tag (Dividenden-/Splitbereinigung angleichen)
    letzte = k.groupby("tag").Close.last()
    dc = daily.Close.copy()
    dc.index = pd.DatetimeIndex(dc.index).tz_localize(None).normalize() if getattr(dc.index, "tz", None) is not None \
        else pd.DatetimeIndex(dc.index).normalize()
    f = (dc.reindex(letzte.index) / letzte).rename("f")
    k = k.merge(f, left_on="tag", right_index=True, how="left")
    k = k[(k.f > 0.5) & (k.f < 1.5)].copy()
    for c in ("Open", "High", "Low", "Close"):
        k[c] = k[c] * k.f
    delta = k.Close.diff()
    up = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    k["rsi14"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    return k.reset_index(drop=True)


def b4(A, i, tage, k4, streng: bool):
    """4h-Bestaetigung in T+1..T+5. tage: DatetimeIndex der Tagesdaten (normalisiert)."""
    O, H, L, C, AT = A
    n = len(C)
    if i + 1 >= n:
        return {**leer(), "art": "offen_vor_einstieg"}
    bis = min(i + 5, n - 1)
    fenster = k4[(k4.tag >= tage[i + 1]) & (k4.tag <= tage[bis])]
    if fenster.empty:
        return {**leer(), "art": "keine_4h_daten"}
    rot_gesehen, rot_hoch = False, None
    for _, z in fenster.iterrows():
        gruen = z.Close > z.Open
        if not gruen:
            rot_gesehen, rot_hoch = True, z.High
            continue
        if rot_gesehen and (not streng or z.Close > rot_hoch):
            pos = tage.get_indexer([z.tag])[0]
            if pos < 1:
                return {**leer(), "art": "keine_4h_daten"}
            fill = float(z.Close)
            rp = 1.5 * AT[pos - 1]
            if z.teil == 1:  # Fill zum Tagesschluss-nahen Balken: Handel ab Folgetag wie ein Schluss-Fill
                pass
            r, x, art, ht, mae = sim(A, pos, fill, fill - rp, rp, "close")
            return {"R": r, "fill": True, "exit_i": x, "art": art, "ht": ht, "mae": mae, "k": pos}
    if i + 5 >= n:
        return {**leer(), "art": "offen_vor_einstieg"}
    return leer()


# ------------------------------------------------------------------ Signale
def signale(dd, extra_set, k4map):
    rows = []
    for s, d in dd.items():
        A = arr(d)
        O, H, L, C, AT = A
        ema20 = d.ema20.to_numpy(float)
        tage = pd.DatetimeIndex(d.index).normalize()
        if getattr(tage, "tz", None) is not None:
            tage = tage.tz_localize(None)
        ueber = d.ema20 > d.ema50
        m = (ueber & ~ueber.shift(fill_value=True) & (d.Close > d.ema200) & (d.ema50 > d.ema200)
             & (d.atrp >= 0.005) & (d.atrp < 0.12))
        hh = d.High.shift(5).rolling(116, min_periods=60).max().to_numpy(float)  # Hoch T-120..T-5
        ll6 = d.Low.rolling(6).min().to_numpy(float)
        rsi = d.rsi14.to_numpy(float)
        ext = d.ext20.to_numpy(float)
        atrp = d.atrp.to_numpy(float)
        k4 = k4map.get(s)
        for i in np.flatnonzero(m.to_numpy()):
            if i < 260:
                continue
            a = float(atrp[i])
            r0, r1, r2 = b0(A, i), b1(A, i), b2(A, i, ema20)
            r3 = r1 if ext[i] > 2.0 else r0
            spanne = H[i] - L[i]
            row = {"Symbol": s, "Datum": tage[i], "ATRp": a, "extra": s in extra_set,
                   "Waehrung": "EUR" if s.endswith(EUR) else ("CHF" if s.endswith(".SW") else "USD"),
                   "ext20": ext[i], "rsi14": rsi[i],
                   "A1": bool(np.isfinite(hh[i]) and C[i] < hh[i] and (hh[i] - C[i]) <= 0.5 * AT[i]),
                   "A2": bool(rsi[i] > 70), "A3": bool((C[i] - ll6[i]) / AT[i] > 4),
                   "A4": bool(ext[i] > 2.5), "A5": bool(spanne > 0 and (H[i] - max(O[i], C[i])) / spanne > 0.5)}
            row["Aany"] = row["A1"] or row["A2"] or row["A3"] or row["A4"] or row["A5"]
            for name, r in (("B0", r0), ("B1", r1), ("B2", r2), ("B3", r3)):
                row[f"R_{name}"] = r["R"]
                row[f"fill_{name}"] = r["fill"]
                row[f"art_{name}"] = r["art"]
                row[f"ht_{name}"] = r["ht"]
                row[f"mae_{name}"] = r["mae"]
                row[f"exit_{name}"] = tage[r["exit_i"]] if r["exit_i"] is not None else pd.NaT
            row["A6"] = np.nan
            row["R_B4a"] = row["R_B4b"] = np.nan
            row["fill_B4a"] = row["fill_B4b"] = np.nan
            row["art_B4a"] = row["art_B4b"] = None
            if k4 is not None and len(k4) and tage[i] >= k4.tag.min() + pd.Timedelta(days=30):
                vor = k4[k4.tag <= tage[i]]
                if len(vor) and vor.tag.iloc[-1] == tage[i]:
                    row["A6"] = bool(vor.rsi14.iloc[-1] > 75)
                for name, streng in (("B4a", False), ("B4b", True)):
                    r = b4(A, i, tage, k4, streng)
                    if r["art"] == "keine_4h_daten":
                        continue
                    row[f"R_{name}"] = r["R"]
                    row[f"fill_{name}"] = r["fill"]
                    row[f"art_{name}"] = r["art"]
            row["offen_B0"] = r0["art"] in ("offen", "offen_vor_einstieg")
            rows.append(row)
    t = pd.DataFrame(rows)
    t["Einsatz"] = np.minimum(DECKEL, R_EUR / (1.5 * t.ATRp))
    t["Kosten_R"] = np.where(t.Einsatz < 500, 2 * FEE_SEITE / R_EUR, 0.0)
    t["Gruppe"] = np.where(t.ATRp < 0.06, "0,5-6 %", "6-12 %")
    return t


# ------------------------------------------------------------------ Regime-Flags
def flags(t, dd, idx):
    t = t.sort_values("Datum").reset_index(drop=True)
    basis = t[(~t.extra) & (t.ATRp < 0.06) & t.fill_B0 & ~t.offen_B0].copy()
    basis = basis.sort_values("exit_B0")
    ex_d = basis.exit_B0.to_numpy("datetime64[ns]")
    ex_r = basis.R_B0.to_numpy(float)
    ex_ht = basis.ht_B0.to_numpy(float)
    ex_art = basis.art_B0.to_numpy(object)
    cum = np.concatenate([[0.0], np.cumsum(ex_r)])
    dts = t.Datum.to_numpy("datetime64[ns]")
    pos = np.searchsorted(ex_d, dts, side="right")  # geschlossen bis einschliesslich Signaltag
    puls = np.where(pos >= 30, (cum[pos] - cum[np.maximum(pos - 30, 0)]) / 30, np.nan)
    t["puls30"] = puls
    t["F1"] = np.where(np.isnan(puls), np.nan, puls < 0)
    # F2: in den letzten 20 HT (~28 Kalendertage) geschlossene Signale
    schnell = (ex_art == "stop") & (ex_ht <= 5)
    cs = np.concatenate([[0], np.cumsum(schnell)])
    lo = np.searchsorted(ex_d, dts - np.timedelta64(28, "D"), side="right")
    anz = pos - lo
    quote = np.where(anz >= 10, (cs[pos] - cs[lo]) / np.maximum(anz, 1), np.nan)
    t["schnellquote"] = quote
    t["F2"] = np.where(np.isnan(quote), np.nan, quote > 0.6)
    # F3: Heimatindex unter SMA50
    def unter_sma(sym):
        d = idx.get(sym)
        if d is None:
            return pd.Series(dtype=float)
        c = d.Close.copy()
        c.index = pd.DatetimeIndex(c.index).normalize()
        return (c < c.rolling(50).mean()).astype(float)
    us, eu = unter_sma("^GSPC"), unter_sma("^STOXX50E")
    f3 = []
    for dt, w in zip(t.Datum, t.Waehrung):
        ser = us if w == "USD" else eu
        v = ser.asof(dt) if len(ser) else np.nan
        f3.append(v)
    t["F3"] = f3
    # F4: Breite
    closes = pd.DataFrame({s: d.Close for s, d in dd.items()})
    e50 = pd.DataFrame({s: d.ema50 for s, d in dd.items()})
    closes.index = pd.DatetimeIndex(closes.index).normalize()
    e50.index = closes.index
    anz_ok = closes.notna().sum(axis=1)
    breite = ((closes > e50).sum(axis=1) / anz_ok.replace(0, np.nan)).where(anz_ok >= 100)
    t["breite"] = [breite.asof(dt) for dt in t.Datum]
    t["F4"] = np.where(t.breite.isna(), np.nan, t.breite < 0.4)
    v = idx.get("^VIX")
    if v is not None:
        vc = v.Close.copy()
        vc.index = pd.DatetimeIndex(vc.index).normalize()
        t["vix"] = [vc.asof(dt) for dt in t.Datum]
        t["F5"] = np.where(t.vix.isna(), np.nan, t.vix > 25)
    else:
        t["vix"] = np.nan
        t["F5"] = np.nan
    return t, breite


# ------------------------------------------------------------------ Auswertung
def fenster(t, ende):
    return {"09-17": (t.Datum >= "2009-01-01") & (t.Datum < "2018-01-01"),
            "18-26": t.Datum >= "2018-01-01",
            "5J": t.Datum >= ende - pd.DateOffset(years=5),
            "2J": t.Datum >= ende - pd.DateOffset(years=2)}


def se(x):
    x = pd.Series(x).dropna()
    return x.std() / np.sqrt(len(x)) if len(x) > 1 else np.nan


def gepaart(t, var, ende, fn_list=("09-17", "18-26", "5J", "2J")):
    f = fenster(t, ende)
    res = {}
    for fn in fn_list:
        m = f[fn] & t[f"R_{var}"].notna() & t.R_B0.notna()
        x = t[m]
        diff = x[f"R_{var}"] - x.R_B0
        filled = x[f"fill_{var}"].astype(bool)
        res[fn] = {"n": len(x), "Ø R B0": x.R_B0.mean(), f"Ø R {var} je Signal": x[f"R_{var}"].mean(),
                   "Differenz": diff.mean(), "SE": se(diff), "Fill-Quote": filled.mean() if len(x) else np.nan,
                   f"Ø R {var} je Trade": x.loc[filled, f"R_{var}"].mean(),
                   "Treffer je Trade": (x.loc[filled, f"R_{var}"] > 0).mean(),
                   "Stop <= 5 HT": ((x.loc[filled, f"art_{var}"] == "stop")
                                    & (x.loc[filled, f"ht_{var}"].fillna(99) <= 5)).mean()
                   if f"ht_{var}" in x else np.nan}
    return res


def vergleich(t, col, ende, rcol="R_B0"):
    f = fenster(t, ende)
    res = {}
    for fn in ("09-17", "18-26", "5J", "2J"):
        x = t[f[fn] & t[col].notna() & t[rcol].notna()]
        an = x[x[col].astype(bool)][rcol]
        aus = x[~x[col].astype(bool)][rcol]
        res[fn] = {"Anteil an": len(an) / max(len(x), 1), "n an": len(an), "Ø R an": an.mean(), "Ø R aus": aus.mean(),
                   "Differenz": an.mean() - aus.mean(),
                   "SE": np.sqrt((an.var() / max(len(an), 1)) + (aus.var() / max(len(aus), 1)))
                   if len(an) > 1 and len(aus) > 1 else np.nan}
    return res


def urteil_filter(res, max_anteil=None):
    ok = all(res[fn]["Differenz"] < 0 for fn in ("09-17", "18-26", "5J") if not pd.isna(res[fn]["Differenz"]))
    ok = ok and not any(pd.isna(res[fn]["Differenz"]) for fn in ("09-17", "18-26", "5J"))
    ok = ok and (-res["18-26"]["Differenz"] > res["18-26"]["SE"])
    if max_anteil is not None:
        ok = ok and res["18-26"]["Anteil an"] <= max_anteil
    return ok


def urteil_einstieg(res):
    ok = all(res[fn]["Differenz"] > 0 for fn in ("09-17", "18-26", "5J"))
    return ok and res["18-26"]["Differenz"] > res["18-26"]["SE"]


def flach(res, prefix=""):
    rows = {}
    for fn, r in res.items():
        rows[prefix + fn] = r
    return pd.DataFrame(rows).T


def streak_quote(r, fenster_n=10):
    r = np.asarray(r, float)
    if len(r) < fenster_n:
        return np.nan
    win = (r > 0).astype(int)
    c = np.convolve(win, np.ones(fenster_n, int), "valid")
    return float((c == 0).mean())


FMT = {"Ø R B0": "{:+.2f}", "Differenz": "{:+.3f}", "SE": "{:.3f}", "Fill-Quote": "{:.0%}",
       "Treffer je Trade": "{:.0%}", "Stop <= 5 HT": "{:.0%}", "Anteil an": "{:.0%}", "Ø R an": "{:+.2f}",
       "Ø R aus": "{:+.2f}"}


def fmt_for(df):
    f = dict(FMT)
    for c in df.columns:
        if c.startswith("Ø R") and c not in f:
            f[c] = "{:+.2f}"
    return f


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfg", default="config")
    ap.add_argument("--out", default="research/out")
    ap.add_argument("--cache", default="work/bt_cache_diag.pkl")
    ap.add_argument("--cache1h", default="work/bt_cache_1h.pkl")
    ap.add_argument("--cacheidx", default="work/bt_cache_idx.pkl")
    ap.add_argument("--jobcsv", default="research/in/job_kandidaten.csv")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    Path(a.cache).parent.mkdir(parents=True, exist_ok=True)

    uni = [s for s in universum(Path(a.cfg)) if "." not in s or s.endswith(EUR) or s.endswith(".SW")]
    extra = [s for s in HOCH_EXTRA if s not in uni]
    alle = list(dict.fromkeys(uni + extra))
    raw = laden(alle, Path(a.cache))
    dd = {s: ind(d) for s, d in raw.items() if s in alle}
    idx = laden(IDX, Path(a.cacheidx))
    ende = max(d.index[-1] for d in dd.values())
    ende = pd.Timestamp(ende).tz_localize(None) if getattr(pd.Timestamp(ende), "tz", None) else pd.Timestamp(ende)
    print("Symbole", len(dd), "Ende", ende)

    # 4h nur fuer Symbole mit Signalen in den letzten 2 Jahren (spart Download)
    k4map = {}
    try:
        kand1h = []
        for s, d in dd.items():
            x = d[d.index >= (d.index[-1] - pd.Timedelta(days=740))]
            ue = x.ema20 > x.ema50
            if (ue & ~ue.shift(fill_value=True) & (x.Close > x.ema200) & (x.ema50 > x.ema200)).any():
                kand1h.append(s)
        h1 = laden_1h(kand1h, Path(a.cache1h))
        for s, h in h1.items():
            try:
                k4map[s] = vier_h(h, dd[s])
            except Exception as e:  # noqa: BLE001
                print("4h-Fehler", s, e)
        print("4h-Symbole", len(k4map), "von", len(kand1h))
    except Exception as e:  # noqa: BLE001
        print("4h-Teil ausgefallen:", e)

    t = signale(dd, set(extra), k4map)
    t = t[t.Datum >= "2009-01-01"].copy()
    t, breite = flags(t, {s: d for s, d in dd.items() if s not in extra}, idx)
    t.to_csv(out / "LS2_DIAG_SIGNALE.csv.gz", index=False, compression="gzip")

    ls2 = t[(t.Gruppe == "0,5-6 %") & ~t.extra]
    ls2_g = ls2[~ls2.offen_B0 & ls2.R_B0.notna()]
    L = [f"# LS-2-Diagnose ({pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC)\n",
         "Protokoll im Kopf von `research/diagnose_ls2.py` (vorher festgelegt). B0 = Einstieg Eroeffnung T+1 wie live. "
         f"Datenende {ende:%Y-%m-%d}. Symbole {len(dd)} (davon Hoch-ATR-Extra {len([x for x in extra if x in dd])}). "
         f"LS-2-Signale ab 2009 (0,5-6 %, ohne Extra): {len(ls2)}, abgeschlossen {len(ls2_g)}.\n"]

    # ---------------- D1 OOS
    oos = t[(t.Datum >= OOS_START) & ~t.extra].copy()
    oos["Stand_R_B0"] = oos.R_B0
    job = None
    try:
        job = pd.read_csv(a.jobcsv)
        job["signal_datum"] = pd.to_datetime(job.signal_datum)
        jk = set(zip(job.symbol, job.signal_datum))
        oos["im_job"] = [(s, d) in jk for s, d in zip(oos.Symbol, oos.Datum)]
        bk = set(zip(oos.Symbol, oos.Datum))
        job["im_backtest"] = [(s, d) in bk for s, d in zip(job.symbol, job.signal_datum)]
    except Exception as e:  # noqa: BLE001
        print("Job-CSV fehlt:", e)
    oos["Monat"] = oos.Datum.dt.to_period("M").astype(str)
    g = oos[oos.Gruppe == "0,5-6 %"]
    mon = g.groupby("Monat").agg(n=("R_B0", "size"), abgeschlossen=("offen_B0", lambda x: float((~x).sum())),
                                 Treffer=("R_B0", lambda x: (x > 0).mean()), R=("R_B0", "mean"))
    L += ["## D1 Ausser-Stichprobe: alle LS-2-Signale ab 2026-09-01 (Universum, B0, offene zum letzten Schluss)\n",
          tab(mon, {"Treffer": "{:.0%}", "R": "{:+.2f}"}), "\n"]
    ab = g[~g.offen_B0 & g.R_B0.notna()]
    seit = g[g.Datum >= "2026-11-06"]
    ab_seit = seit[~seit.offen_B0 & seit.R_B0.notna()]
    p_bt = (ls2_g.R_B0 > 0).mean()
    L.append(f"Abgeschlossen ab 2026-09-01: n = {len(ab)}, Treffer {(ab.R_B0 > 0).mean():.0%}, Ø R {ab.R_B0.mean():+.2f}. "
             f"Ab Signaldatum 2026-11-06 (LS-2-Start): n = {len(seit)} ({len(ab_seit)} abgeschlossen), "
             f"Treffer abgeschlossen {(ab_seit.R_B0 > 0).mean() if len(ab_seit) else float('nan'):.0%}, "
             f"Ø R abgeschlossen {ab_seit.R_B0.mean() if len(ab_seit) else float('nan'):+.2f}, "
             f"Ø R inkl. offener {seit.R_B0.mean():+.2f}. Backtest-Trefferquote B0 (2009-, abgeschlossen) {p_bt:.0%}.\n")
    k0 = int((ab_seit.R_B0 > 0).sum()) if len(ab_seit) else 0
    if len(ab_seit):
        from math import comb
        pk = sum(comb(len(ab_seit), j) * p_bt ** j * (1 - p_bt) ** (len(ab_seit) - j) for j in range(k0 + 1))
        L.append(f"Binomial: P(hoechstens {k0} Gewinner unter {len(ab_seit)}) bei p = {p_bt:.2f}: {pk:.1%} "
                 "(unabhaengige Trades angenommen; zeitgleiche Signale sind es nicht).\n")
    liste = seit.sort_values("Datum")[["Symbol", "Datum", "ATRp", "R_B0", "art_B0", "ht_B0", "offen_B0"]
                                      + (["im_job"] if "im_job" in seit else [])].copy()
    liste["Datum"] = liste.Datum.dt.strftime("%Y-%m-%d")
    liste["ATRp"] = (liste.ATRp * 100).round(2)
    L += ["### Signale ab 2026-11-06 (0,5-6 %)\n", tab(liste.set_index("Symbol"), {"R_B0": "{:+.2f}", "ATRp": "{:.2f}"}), "\n"]
    hoch_oos = oos[(oos.Gruppe == "6-12 %") & (oos.Datum >= "2026-11-06")][["Symbol", "Datum", "ATRp", "R_B0", "art_B0", "offen_B0"]]
    if len(hoch_oos):
        hoch_oos = hoch_oos.assign(Datum=hoch_oos.Datum.dt.strftime("%Y-%m-%d"), ATRp=(hoch_oos.ATRp * 100).round(2))
        L += ["### Hoch-ATR-Signale ab 2026-11-06 (6-12 %, Lern-Universum)\n", tab(hoch_oos.set_index("Symbol"),
                                                                                   {"R_B0": "{:+.2f}"}), "\n"]
    if job is not None:
        jj = job.copy()
        jj["signal_datum"] = jj.signal_datum.dt.strftime("%Y-%m-%d")
        nur_bt = seit[~seit.im_job] if "im_job" in seit else seit.iloc[0:0]
        L += ["### Paritaet Job gegen Backtest (ab 2026-11-06)\n",
              f"Job-Kandidaten {len(job)}, davon im Backtest gleichen Tages gefunden {int(job.im_backtest.sum())}. "
              f"Backtest-Signale ohne Job-Kandidat: {len(nur_bt)} (Job zeigt gehaltene/abgelehnte Werte nicht als Kandidat; "
              "fehlende Laeufe und Abweichungen der EMA-Basis, Job laedt nur 15 Monate).\n",
              tab(jj.set_index("symbol")[["signal_datum", "atr_pct", "zug", "im_backtest"]]), "\n"]
        if len(nur_bt):
            nb = nur_bt[["Symbol", "Datum", "ATRp", "R_B0"]].assign(Datum=nur_bt.Datum.dt.strftime("%Y-%m-%d"))
            L += ["Nur im Backtest:\n", tab(nb.set_index("Symbol"), {"R_B0": "{:+.2f}", "ATRp": "{:.4f}"}), "\n"]

    # ---------------- D2 Pechgrenze
    chron = ls2_g.sort_values(["Datum", "Symbol"])
    q_all = streak_quote(chron.R_B0.to_numpy())
    best = ls2_g.sort_values(["Datum", "ATRp"]).groupby("Datum").head(1)
    q_best = streak_quote(best.R_B0.to_numpy())
    rows = {}
    for fn, m in fenster(chron, ende).items():
        rows[fn] = {"alle: 10er ohne Gewinner": streak_quote(chron[m].R_B0.to_numpy()),
                    "1/Tag niedrigste ATR": streak_quote(best[fenster(best, ende)[fn]].R_B0.to_numpy()),
                    "Treffer alle": (chron[m].R_B0 > 0).mean()}
    L += ["## D2 Pechgrenze: 10 aufeinanderfolgende Signale ohne Gewinner\n",
          f"Gesamt 2009-: alle Signale {q_all:.1%}, je Tag nur das ruhigste {q_best:.1%}. "
          f"Unabhaengig gerechnet waeren es (1 - {p_bt:.2f})^10 = {(1 - p_bt) ** 10:.1%}.\n",
          tab(pd.DataFrame(rows).T, {"alle: 10er ohne Gewinner": "{:.1%}", "1/Tag niedrigste ATR": "{:.1%}",
                                     "Treffer alle": "{:.0%}"}), "\n"]

    # ---------------- D3 Kohorten
    ls2_g = ls2_g.assign(Monat=ls2_g.Datum.dt.to_period("M"))
    km = ls2_g.groupby("Monat").agg(n=("R_B0", "size"), R=("R_B0", "mean"), Treffer=("R_B0", lambda x: (x > 0).mean()),
                                    Schnellstop=("ht_B0", lambda x: (x <= 5).mean()),
                                    Breite=("breite", "mean"), VIX=("vix", "mean"),
                                    Index_unter_SMA50=("F3", "mean"), Puls=("puls30", "mean"))
    km = km[km.n >= 15]
    km["neg"] = km.R < 0
    folge = km.R.shift(-1)
    ac = km.R.corr(folge)
    rang = ""
    for mo in ("2026-09", "2026-10", "2026-11", "2026-12"):
        p_ = pd.Period(mo, "M")
        if p_ in km.index:
            rang += f"{mo}: Ø R {km.loc[p_, 'R']:+.2f} (n {int(km.loc[p_, 'n'])}), schlechter als {(km.R > km.loc[p_, 'R']).mean():.0%} der Monate. "
    L += ["## D3 Monatskohorten (Signalmonat, n >= 15)\n", rang + "\n",
          f"Monate {len(km)}, davon mit Ø R < 0: {km.neg.mean():.0%}. Autokorrelation Ø R Monat -> Folgemonat: {ac:+.2f}. "
          f"Ø R in den Monaten nach einem negativen Monat: {folge[km.neg].mean():+.2f}, nach einem positiven: "
          f"{folge[~km.neg].mean():+.2f}.\n",
          "### Die 12 schlechtesten Monate\n",
          tab(km.sort_values("R").head(12).drop(columns="neg"),
              {"R": "{:+.2f}", "Treffer": "{:.0%}", "Schnellstop": "{:.0%}", "Breite": "{:.0%}", "VIX": "{:.1f}",
               "Index_unter_SMA50": "{:.0%}", "Puls": "{:+.2f}"}), "\n",
          "### Die letzten 15 Monate\n",
          tab(km.tail(15).drop(columns="neg"),
              {"R": "{:+.2f}", "Treffer": "{:.0%}", "Schnellstop": "{:.0%}", "Breite": "{:.0%}", "VIX": "{:.1f}",
               "Index_unter_SMA50": "{:.0%}", "Puls": "{:+.2f}"}), "\n"]

    # ---------------- D4 Regime-Flags
    L.append("## D4 Regime-Flags (ex ante, Ergebnis B0, 0,5-6 %)\n")
    urteile = {}
    for fl, name in (("F1", "Puls30 < 0"), ("F2", "Schnellstopps > 60 %"), ("F3", "Heimatindex < SMA50"),
                     ("F4", "Breite < 40 %"), ("F5", "VIX > 25")):
        res = vergleich(ls2_g, fl, ende)
        ok = urteil_filter(res, max_anteil=0.40)
        urteile[fl] = ok
        L += [f"### {fl} {name}: {'TRAEGT' if ok else 'traegt nicht'}\n", tab(flach(res), fmt_for(flach(res))), "\n"]
    jetzt = t[t.Datum >= "2026-10-01"].groupby(t.Datum.dt.to_period("W")).agg(
        Puls=("puls30", "last"), Schnellquote=("schnellquote", "last"), Breite=("breite", "last"), VIX=("vix", "last"),
        F1=("F1", "last"), F2=("F2", "last"), F3=("F3", "mean"), F4=("F4", "last"), F5=("F5", "last"))
    L += ["### Stand der Flags seit Oktober 2026 (letzter Signaltag der Woche)\n",
          tab(jetzt, {"Puls": "{:+.2f}", "Schnellquote": "{:.0%}", "Breite": "{:.0%}", "VIX": "{:.1f}",
                      "F3": "{:.0%}"}), "\n"]
    b_last = breite.dropna().tail(1)
    if len(b_last):
        L.append(f"Breite zuletzt {b_last.iloc[0]:.0%} ({b_last.index[0]:%Y-%m-%d}).\n")

    # Zufall als Drift-Referenz (Survivorship/Marktdrift)
    try:
        from atr_ls2 import zufall
        z = zufall({s: d for s, d in dd.items() if s not in extra})
        z = z[(z.Datum >= "2009-01-01") & (z.ATRp < 0.06)]
        fz = fenster(z, ende)
        fs = fenster(ls2_g, ende)
        zr = {fn: {"Zufall Ø R (Ausstieg A)": z[fz[fn]].R.mean(), "Signal Ø R B0": ls2_g[fs[fn]].R_B0.mean()}
              for fn in fz}
        L += ["## Drift-Referenz: Zufallseinstiege im Aufwaertstrend (gleiche Ausstiegslogik)\n",
              tab(pd.DataFrame(zr).T, {"Zufall Ø R (Ausstieg A)": "{:+.2f}", "Signal Ø R B0": "{:+.2f}"}),
              "\nDer Zufallswert enthaelt Marktdrift und Survivorship des heutigen Universums. Der echte Vorsprung des "
              "Signals ist die Differenz, nicht der absolute Wert.\n"]
    except Exception as e:  # noqa: BLE001
        print("Zufall-Teil ausgefallen:", e)

    (out / "LS2_DIAGNOSE.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))

    # ================= Teil B / A / H
    M = [f"# Chart-Einstieg (B), Chart-Veto (A) und Hoch-ATR ({pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC)\n",
         "Protokoll im Kopf von `research/diagnose_ls2.py`. Kennzahl je Signal (ohne Fill = 0 R), gepaart gegen B0.\n"]
    for gname, gm in (("0,5-6 % (LS-2-Universum)", (t.Gruppe == "0,5-6 %") & ~t.extra),
                      ("6-12 % (Lern-Universum plus Extra)", t.Gruppe == "6-12 %")):
        tg = t[gm & ~t.offen_B0 & t.R_B0.notna()]
        M.append(f"## Einstieg, {gname}: n = {len(tg)}\n")
        for var in ("B1", "B2", "B3"):
            tv = tg[~tg[f"art_{var}"].isin(["offen", "offen_vor_einstieg"])]
            res = gepaart(tv, var, ende)
            ok = urteil_einstieg(res) if all(res[f]["n"] > 30 for f in ("09-17", "18-26", "5J")) else False
            M += [f"### {var}: {'TRAEGT' if ok else 'traegt nicht'}\n", tab(flach(res), fmt_for(flach(res))), "\n"]
        for var in ("B4a", "B4b", "B1"):
            tv = tg[tg["R_B4a"].notna() & tg[f"R_{var}"].notna()
                    & ~tg[f"art_{var}"].isin(["offen", "offen_vor_einstieg"])]
            if len(tv) < 20:
                M.append(f"### {var} (4h-Zeitraum): zu wenig Signale ({len(tv)})\n")
                continue
            res = gepaart(tv, var, ende, fn_list=("2J",))
            r = res["2J"]
            ok = r["Differenz"] > r["SE"]
            M += [f"### {var} im 4h-Zeitraum (2 J, vorlaeufig): {'Differenz > 1 SE' if ok else 'nicht > 1 SE'}\n",
                  tab(flach(res), fmt_for(flach(res))), "\n"]
        M.append(f"## Veto-Filter, {gname} (Ergebnis B0)\n")
        for fl, name in (("A1", "Widerstand <= 0,5 ATR"), ("A2", "RSI14 > 70"), ("A3", "Lauf > 4 ATR in 6 Tagen"),
                         ("A4", "ext20 > 2,5"), ("A5", "Docht > 50 %"), ("Aany", "A1-A5 beliebig")):
            res = vergleich(tg, fl, ende)
            ok = urteil_filter(res)
            M += [f"### {fl} {name}: {'TRAEGT' if ok else 'traegt nicht'}\n", tab(flach(res), fmt_for(flach(res))), "\n"]
        t6 = tg[tg.A6.notna()]
        if len(t6) >= 30:
            res = vergleich(t6, "A6", ende)
            r = res["2J"]
            M += [f"### A6 RSI 4h > 75 (2 J, vorlaeufig): {'Differenz < -1 SE' if r['Differenz'] < -r['SE'] else 'nicht < -1 SE'}\n",
                  tab(flach({"2J": r}), fmt_for(flach({"2J": r}))), "\n"]
        # Kombi: Veto Aany + bester Einstieg
        if gname.startswith("6-12"):
            f = fenster(tg, ende)
            kz = {}
            for fn, m in f.items():
                x = tg[m]
                kz[fn] = {"n": len(x), "Ø R B0 brutto": x.R_B0.mean(), "Kosten R": x.Kosten_R.mean(),
                          "Ø R B0 netto": (x.R_B0 - x.Kosten_R).mean(), "Treffer": (x.R_B0 > 0).mean(),
                          "Anteil Extra": x.extra.mean()}
            M += ["### Hoch-ATR Kosten und Anteil Extra-Symbole\n",
                  tab(pd.DataFrame(kz).T, {"Ø R B0 brutto": "{:+.2f}", "Kosten R": "{:.2f}", "Ø R B0 netto": "{:+.2f}",
                                           "Treffer": "{:.0%}", "Anteil Extra": "{:.0%}"}), "\n"]
            ohne = tg[~tg.extra]
            M.append(f"Nur Lern-Universum (ohne Extra): n = {len(ohne)}, Ø R B0 {ohne.R_B0.mean():+.2f}; "
                     f"nur Extra: n = {int(tg.extra.sum())}, Ø R B0 {tg[tg.extra].R_B0.mean():+.2f}.\n")
    # Veto-Pruefung gegen die Live-Vetos
    live = t[t.Symbol.isin(["AMZN", "NEM", "JPM", "HAG.DE", "CSCO", "YSN.DE", "DE", "ANET"]) & (t.Datum >= "2026-11-01")]
    if len(live):
        lv = live[["Symbol", "Datum", "A1", "A2", "A3", "A4", "A5", "A6", "R_B0", "R_B1", "R_B4a", "art_B0"]].copy()
        lv["Datum"] = lv.Datum.dt.strftime("%Y-%m-%d")
        M += ["## Live-Vetos und Papier-Faelle: was die Filter gesagt haetten\n",
              tab(lv.set_index("Symbol"), {"R_B0": "{:+.2f}", "R_B1": "{:+.2f}", "R_B4a": "{:+.2f}"}), "\n"]
    (out / "LS2_CHART_REGELN.md").write_text("\n".join(M), encoding="utf-8")
    print("\n".join(M))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
