"""BRIEFING-DIGEST v1 — kompaktes, maschinenlesbares Morning-Check-File.

Motivation (2026-07-10): Der Morning Check zog bisher MARKETDATA-FULL-STD
(~45 KB Markdown) + CANDIDATES (~8 KB) als zwei separate Downloads und parste
beide clientseitig per Regex aus dem Drive-base64 zurück. Der Umweg über
Markdown mit Emoji-Bucket-Markern ist die Quelle der decode-Fragilität
(decode_drive_b64) und des Verdeckt-Bereit-Blindflecks (Note #118): beim
Zurückparsen aus Markdown ist nicht sauber unterscheidbar, ob ein in-Zone-
Kandidat wirklich BEREIT ist oder ob noch Bedingungen offen sind.

Dieses Modul rendert stattdessen EIN JSON-File direkt aus den reichen
TickerSnapshot- und WatchlistResult-Objekten — vor dem Markdown-Flatten.
Vorteile:
  - Ein Download statt zwei; ~7-11 KB base64 statt ~70 KB.
  - Kein Emoji/Markdown-Escaping → clientseitig plain json.loads, deterministisch,
    keine stille Trunkierung.
  - Bucket-Zuordnung explizit (eigener in_zone_partial-Bucket + conditions_missing
    als strukturierte Liste) → Note-#118-Blindfleck aufgelöst.
  - universe-Block enthält ALLE Ticker kompakt → ersetzt auch STD, deckt
    offene-Positions-Kurse und Ad-hoc-Lookups ohne Zweit-Pull.

Der Digest ist BEWUSST auf Tier A beschränkt (Watchlist + Kern-Universum).
GAMECHANGER-EU/US und INSIDER-US bleiben separate, lazy nachziehbare Files.
"""

from __future__ import annotations

from sektor_linse import sektor_linse

import json
from datetime import date, datetime
from typing import Any, Optional

from output_renderer import classify_watchlist_results

SCHEMA_VERSION = "briefing-digest/v4"  # v4 (2026-10-04): + state (watchlist-meta/radar/thesen), late_entry im universe
# v3 seit 2026-10-04: Top-Level-Feld exdiv_radar (Ex-Tag VORWÄRTS für
# Positionen und Watchlist). Leseseite: pipeline_utils.BriefingDigest (Skill v48).
# v2 seit 2026-09-14. Der Sprung ist ueberfaellig: unter "v1" sind seit dem
# 2026-09-04 drei Top-Level-Felder dazugekommen (data_freshness, grinders,
# grinders_meta), ohne dass die Versionsnummer es gesagt haette. Eine
# Schema-Version, die sich nie aendert, ist fuer den Leser wertlos.

# Die vollstaendige Liste der Top-Level-Keys, die ein Digest traegt.
# WER HIER EIN FELD HINZUFUEGT, MUSS ES EINTRAGEN — _assert_schema() unten
# bricht den Lauf sonst ab. Das ist Absicht: Die Alternative war, dass ein
# neues Feld still im Digest landet und jede Leseseite es ignoriert, weil
# sie es nicht kennt. Genau so sind data_freshness und grinders zehn Tage
# lang an der Skill-Seite vorbeigelaufen.
SCHEMA_FIELDS: tuple[str, ...] = (
    "schema",
    "generated",
    "tier",
    "counts",
    "macro",
    "data_freshness",
    "universe",
    "buckets",
    "setup_class_flags",
    "position_monitors",
    "overrides",
    "watchlist_expiry",
    "pitches",
    "grinders",
    "grinders_meta",
    "exdiv_radar",
    "state",           # v4 (2026-10-04): Watchlist-Meta / Radar / Thesen aus state/*.yaml
    "sektor_linse",    # 2026-10-19: Cluster-Messung (nur Messung, kein Gate) — sektor_linse.py
)

# Ex-Tag-Radar (2026-10-04): wie weit voraus ein geschätzter Ex-Tag auf einer
# Position oder Watchlist-Zeile gemeldet wird. 21 Kalendertage = drei Wochen
# Vorlauf, damit die Entscheidung (SL nachziehen, vorher glattstellen, Entry
# schieben) nicht am Vorabend fällt. Anlass: SBLK-Note 266 (2026-08-06) — der
# Ex-Abschlag von 0,90 USD fraß ~70 % des Stop-Puffers.
EXDIV_RADAR_DAYS = 21


def _assert_schema(digest: dict) -> None:
    """Bricht ab, wenn der gebaute Digest von SCHEMA_FIELDS abweicht.

    Zwei Richtungen, beide sind Fehler:
      * ein Feld im Digest, das nicht deklariert ist -> Leseseiten kennen es
        nicht und ignorieren es stillschweigend.
      * ein deklariertes Feld fehlt im Digest -> Leseseiten rechnen damit.
    """
    ist, soll = set(digest), set(SCHEMA_FIELDS)
    if ist == soll:
        return
    zuviel = sorted(ist - soll)
    zuwenig = sorted(soll - ist)
    teile = []
    if zuviel:
        teile.append(
            f"nicht deklariert: {zuviel} — in SCHEMA_FIELDS eintragen "
            "UND die Leseseite (pipeline_utils.BriefingDigest) nachziehen"
        )
    if zuwenig:
        teile.append(f"deklariert, aber nicht gebaut: {zuwenig}")
    raise ValueError(
        "Digest-Schema weicht von SCHEMA_FIELDS ab — " + "; ".join(teile)
    )

# Makro-Header-Symbole: Indizes/FX/Commodities/Krypto, die im Briefing-Kopf als
# kompakte Lage-Zeile erscheinen (nicht als Trade-Kandidaten). Der Client rendert
# aus dem Schnitt {diese Menge} ∩ {vorhandene Snapshots} den Index-Header.
MACRO_HEADER_SYMBOLS: tuple[str, ...] = (
    "^GDAXI", "^MDAXI", "^SDAXI", "^TECDAX", "^STOXX50E",
    "^GSPC", "^IXIC", "^DJI", "^RUT", "^N225", "^HSI", "^FTSE", "^VIX",
    "BTC-EUR", "ETH-EUR", "SOL-EUR", "BNB-EUR", "HYPE32196-USD", "AAVE-USD",
    "EURUSD=X", "USDJPY=X", "EURGBP=X",
    "GC=F", "SI=F", "HG=F", "CL=F", "BZ=F", "NG=F",
)

# Buckets, die in den Digest wandern (far/paused/no_data bleiben draußen — nicht
# briefing-relevant, gehen aber in counts ein).
DIGEST_BUCKETS: tuple[str, ...] = (
    "ready", "in_zone_partial", "very_close", "close", "watching", "pending",
)


# Watchlist-Lebenszyklen, deren Verfall im Digest steht (2026-10-05). Archivierte
# Zeilen verfallen nicht mehr — im Erstlauf v49 waren 74 von 105 Expiry-
# Einträgen archiviert und haben die echten Fristen zugedeckt.
EXPIRY_STATUSES: tuple[str, ...] = ("aktiv", "position")


def _is_position_monitor(entry: Any) -> bool:
    """Positions-Monitor: YAML-Status "position" ODER das bisherige Kriterium
    (Richtung "POSITION-MONITOR …" aus journal_utils, "[MONITOR"-Token im
    Namen). Eine Stelle für Stufe-1-Filter, position_monitors und Ex-Tag-Radar."""
    status = getattr(entry, "state_status", None)
    if status == "position":
        return True
    # Archivierte Zeilen sind nie Monitore (Fix 2026-10-09): Ihr Name traegt
    # das "[MONITOR #NN]"-Token weiter, nachdem der Trade geschlossen ist. Bis
    # zum Fix standen sechs geschlossene Trades (DHL #102, LLY #10, G1A #92,
    # NBIS #9, WMT #99, JST #100) in position_monitors, der Morning Check
    # zeigte 10 statt 4 offene Positionen.
    if status == "archiviert":
        return False
    direction = (getattr(entry, "direction", "") or "").upper()
    name = (getattr(entry, "name", "") or "").upper()
    return direction.startswith("POSITION-MONITOR") or "[MONITOR" in name


def _watchlist_status(entry: Any) -> str:
    """Lebenszyklus einer Watchlist-Zeile. Aus state/watchlist.yaml, wenn die
    Zeile von dort kommt; sonst (STATE-Doc, kennt nur aktive Zeilen) aus dem
    Monitor-Kriterium abgeleitet."""
    status = getattr(entry, "state_status", None)
    if status:
        return str(status)
    return "position" if _is_position_monitor(entry) else "aktiv"


def _r(x: Optional[float], n: int = 2) -> Optional[float]:
    """Rundet, lässt None durch. Hält das JSON klein und lesbar."""
    if x is None:
        return None
    try:
        return round(float(x), n)
    except (TypeError, ValueError):
        return None


def _stack(snap: Any) -> str:
    """Leitet den EMA-Stack aus ema20/50/200 ab (wie MARKETDATA-FULL)."""
    e20, e50, e200 = snap.ema20, snap.ema50, snap.ema200
    if e20 is None or e50 is None or e200 is None:
        return "neutral"
    if e20 > e50 > e200:
        return "bullish"
    if e20 < e50 < e200:
        return "bearish"
    return "neutral"


def _ext_gate(snap: Any) -> Optional[float]:
    """Extension-Gate (Lektion 22): (Kurs − EMA20) ÷ ATR14. Vorberechnet,
    damit der Chat-Renderer nicht clientseitig rechnen muss."""
    if snap.ema20 is None or snap.atr14 in (None, 0):
        return None
    return _r((snap.price - snap.ema20) / snap.atr14, 2)


def _compact_snap(snap: Any) -> dict[str, Any]:
    """Kompakte Snapshot-Serialisierung — nur briefing-relevante Felder,
    kurze Keys, gerundet. ~180-240 Bytes/Ticker."""
    d: dict[str, Any] = {
        "kurs": _r(snap.price, 4),
        "chg": _r(snap.change_pct, 2),
        # 2026-10-07: Bezugsschluss fuer chg und die TIW-Pruefung am
        # geschlossenen Balken (pu.tiw_status), plus Luecken-Flag.
        "prev_close": _r(getattr(snap, "prev_close", None), 4),
        "prev_bar_date": getattr(snap, "prev_bar_date", None),
        "ema20": _r(snap.ema20, 4),
        "ema50": _r(snap.ema50, 4),
        "ema100": _r(snap.ema100, 4),
        "ema200": _r(snap.ema200, 4),
        "stack": _stack(snap),
        # Datum des letzten Balkens (2026-09-07). Lag schon auf dem Snapshot,
        # wurde nur nie zugestellt — und genau deshalb hat der Morning-Check am
        # US-Feiertag 2026-09-07 vierzig Ticker mit Freitagsdaten als taggenau
        # gerendert. Die Frische-Pruefung misst sonst den Behaelter, nicht den
        # Inhalt.
        "bar_date": snap.last_bar_date,
        "rsi": _r(snap.rsi14, 1),
        "atr": _r(snap.atr14, 4),
        "ext_gate": _ext_gate(snap),
        # v4 (2026-10-04): Reife-Flag (L8 v3) und Breakout-Retest-Felder
        "late_entry": bool(getattr(snap, "late_entry", False)),
        "bo_level": getattr(snap, "bo_level", None),
        "bo_bars_ago": getattr(snap, "bo_bars_ago", None),
        # v84: Hoehe der Referenz-Range vor dem Ausbruch (Measured Move ohne Widerstand im Suchfenster)
        "bo_range": _r(getattr(snap, "bo_range", None), 4),
        "bd_range": _r(getattr(snap, "bd_range", None), 4),
        # 2026-10-09: Volumen-Vielfaches am Ausbruchs-/Breakdown-Tag — ersetzt den
        # Handcheck „Vol MANUELL" in den Watchlist-Zeilen (Boden 1,0 / Daempfer 1,3).
        "bo_vol_mult": (round(getattr(snap, "bo_vol_mult"), 2)
                        if getattr(snap, "bo_vol_mult", None) is not None else None),
        "bd_vol_mult": (round(getattr(snap, "bd_vol_mult"), 2)
                        if getattr(snap, "bd_vol_mult", None) is not None else None),
        "bd_level": getattr(snap, "bd_level", None),
        "bd_bars_ago": getattr(snap, "bd_bars_ago", None),
        "move30d": _r(snap.move_30d_pct, 2),
        # 🆕 2026-09-24: Tempo-Basis (Regression 20 HT) + R^2, damit das Tempo
        # auch ausserhalb des Grinder-Blocks (Hoch-ATR-Swing, Handcheck) aus dem
        # Digest rechenbar ist statt aus dem 21-Balken-Endpunkt.
        "trend20": _r(getattr(snap, "trend20_move_pct", None), 2),
        "r2": _r(getattr(snap, "trend20_r2", None), 2),
        # 🆕 2026-10-28: Regressionskanal 20/50 HT — reine Messung (L24)
        "rc": getattr(snap, "reg_channel", None),
        # 🆕 2026-10-28: Widerstands-/Unterstuetzungszonen mit Klasse (TP1-Vorschlag)
        "sr": getattr(snap, "sr_zonen", None),
        "dist52wH": _r(snap.distance_from_52w_high_pct, 2),
        "dist52wL": _r(snap.distance_from_52w_low_pct, 2),
        "ema200_dist": _r(snap.ema200_distance_pct, 2),
        "ema200_touch_d": snap.days_since_last_ema200_touch,
        "weekly_hhll": snap.weekly_higher_highs_lows,
    }
    # Optionale Felder nur setzen, wenn belegt — spart Platz.
    if snap.next_earnings_date:
        d["earn_next"] = snap.next_earnings_date
    if snap.last_earnings_date:
        d["earn_last"] = snap.last_earnings_date
        d["earn_days"] = snap.days_since_last_earnings
    if snap.last_ex_div_days_ago is not None and snap.last_ex_div_days_ago <= 7:
        d["exdiv_d"] = snap.last_ex_div_days_ago
        d["exdiv_amt"] = _r(snap.last_ex_div_amount, 4)
    # OHLC der heutigen Kerze (für Chart-Header-Ableitung ohne Zweit-Pull)
    if snap.today_open is not None:
        d["ohlc"] = [
            _r(snap.today_open, 4), _r(snap.today_high, 4),
            _r(snap.today_low, 4), _r(snap.today_close, 4),
        ]
    if snap.gap_pct is not None:
        d["gap"] = _r(snap.gap_pct, 2)
    if getattr(snap, "prev_luecke", False):
        d["prev_luecke"] = True
    # 2026-10-13: aus 1h nachgebaute Tagesbalken (Yahoo-null am Vortag) sichtbar machen
    if getattr(snap, "rekonstruiert", ()):
        d["rekonstruiert"] = list(snap.rekonstruiert)
    if snap.atr_zscore_60d is not None:
        d["atr_z"] = _r(snap.atr_zscore_60d, 2)
    # 🆕 4h-Layer (2026-09-08): kompakt, nur was im Briefing gebraucht wird.
    # Fehlt der Layer fuer ein Symbol, steht der Key gar nicht da — der
    # Konsument unterscheidet damit "kein 4h-Signal" von "4h sagt nein".
    tf = getattr(snap, "tf4h", None)
    if tf:
        d["tf4h"] = {
            k: tf.get(k) for k in (
                "bar_time", "close", "ema9", "ema20", "ema50", "rsi14",
                "rsi14_signal", "atr14", "stack",
                "reverse_bullish", "reverse_bearish", "reverse_reason",
                "rsi_cross_dir", "rsi_cross_bars_ago",
            ) if tf.get(k) is not None
        }
    return d


def _best_trigger_status(r: Any) -> Optional[Any]:
    """Wählt den TriggerStatus, der den Bucket bestimmt hat — gleiche Prioritäts-
    logik wie classify_watchlist_results (in_zone-ohne-missing zuerst, sonst
    beste Proximity)."""
    if not r.trigger_results:
        return None
    ready = [ts for ts in r.trigger_results
             if ts.proximity == "in_zone" and not ts.conditions_missing]
    if ready:
        return ready[0]
    order = {"in_zone": 0, "very_close": 1, "close": 2, "watching": 3, "far": 4}
    return min(r.trigger_results, key=lambda ts: order.get(ts.proximity, 5))


def _parsed_trigger_for(entry: Any, label: str) -> Optional[Any]:
    """Findet den ParsedTrigger (mit Preis-Leveln) zum gegebenen Label."""
    triggers = getattr(entry, "triggers", None) or []
    for pt in triggers:
        if pt.label == label:
            return pt
    # Kein Label-Match (z.B. unbenannter Einzeltrigger) → ersten nehmen
    return triggers[0] if triggers else None


def _trigger_levels(pt: Any) -> dict[str, Any]:
    """Serialisiert die handelbaren Level eines ParsedTriggers für den
    Pre-Trade-Plan (Zone, SL, EMA-Referenz, Zusatzbedingungen)."""
    if pt is None:
        return {}
    lvl: dict[str, Any] = {
        "zone_low": _r(pt.price_low, 4),
        "zone_high": _r(pt.price_high, 4),
        "price_single": _r(pt.price_single, 4),
        "op": pt.price_op,
        "ema_ref": pt.ema_ref,
        "sl_value": _r(pt.sl_value, 4),
        "sl_kind": pt.sl_kind,
    }
    # Relative Zone (2026-09-04): zone_low/zone_high oben tragen die AUFGELÖSTEN
    # Absolutwerte dieses Laufs; die Spezifikation dahinter gehört mit in den
    # Digest, damit im Briefing sichtbar bleibt, dass die Zone mitwandert.
    if pt.rel_anchor:
        lvl["rel_zone"] = {
            "anchor": pt.rel_anchor,
            "lo_atr": pt.rel_lo_atr,
            "hi_atr": pt.rel_hi_atr,
        }
    # Zusatzbedingungen nur, wenn gesetzt (spart Platz)
    flags: list[str] = []
    if pt.require_bounce:
        flags.append("bounce")
    if pt.require_hammer:
        flags.append("hammer")
    if pt.require_volume:
        flags.append(
            f"vol≥{pt.vol_multiplier}×" if pt.vol_multiplier else "vol≥avg"
        )
    if pt.is_touch:
        flags.append("touch")
    if pt.reverse_tf:
        flags.append(f"reverse:{pt.reverse_tf}")
    if pt.rsi_max is not None:
        flags.append(f"rsi<{pt.rsi_max}")
    if pt.rsi_min is not None:
        flags.append(f"rsi>{pt.rsi_min}")
    if flags:
        lvl["conds"] = flags
    if pt.raw:
        lvl["raw"] = pt.raw
    return {k: v for k, v in lvl.items() if v not in (None, {}, [])}


def _bucket_entry(r: Any) -> dict[str, Any]:
    """Baut den Digest-Eintrag für ein WatchlistResult im jeweiligen Bucket."""
    entry = r.entry
    ts = _best_trigger_status(r)
    out: dict[str, Any] = {
        "symbol": entry.symbol,
        "name": getattr(entry, "name", entry.symbol),
        "direction": entry.direction,
    }
    if getattr(entry, "expiry_date", None):
        out["expiry"] = entry.expiry_date.isoformat()
    if r.note:
        out["note"] = r.note
    if ts is not None:
        out["label"] = ts.label
        out["proximity"] = ts.proximity
        out["distance_pct"] = _r(ts.distance_pct, 2)
        if getattr(ts, "distance_atr", None) is not None:
            out["distance_atr"] = _r(ts.distance_atr, 2)
        out["blown_through"] = ts.blown_through
        if ts.conditions_met:
            out["met"] = ts.conditions_met
        if ts.conditions_missing:
            out["missing"] = ts.conditions_missing
        if ts.conditions_pending:
            out["pending"] = ts.conditions_pending
        if ts.summary:
            out["summary"] = ts.summary
        if ts.sl_check:
            out["sl_check"] = list(ts.sl_check)  # tuple → JSON-Liste
        levels = _trigger_levels(_parsed_trigger_for(entry, ts.label))
        if levels:
            out["trigger"] = levels
    return out


def _setup_class_flags(snapshots: dict[str, Any]) -> dict[str, list[Any]]:
    """Symbol-Listen der Setup-Klassen (spiegelt _render_setup_class_flags-
    Kriterien, aber als strukturierte Daten statt Markdown)."""
    try:
        from market_data import (
            ANOMALY_EXCLUDED_PREFIXES, ANOMALY_EXCLUDED_SUFFIXES,
        )
    except Exception:
        ANOMALY_EXCLUDED_PREFIXES, ANOMALY_EXCLUDED_SUFFIXES = (), ()

    def _excluded(sym: str) -> bool:
        return (any(sym.startswith(p) for p in ANOMALY_EXCLUDED_PREFIXES)
                or any(sym.endswith(s) for s in ANOMALY_EXCLUDED_SUFFIXES))

    ema200: list[dict[str, Any]] = []
    pead: list[dict[str, Any]] = []
    anomaly: list[dict[str, Any]] = []
    for snap in snapshots.values():
        if getattr(snap, "ema200_meanrev_qualifies", False):
            ema200.append({"symbol": snap.symbol,
                           "dist": _r(snap.ema200_distance_pct, 2),
                           "touch_d": snap.days_since_last_ema200_touch})
        if (snap.last_earnings_date and snap.days_since_last_earnings is not None
                and 0 <= snap.days_since_last_earnings <= 5):
            pead.append({"symbol": snap.symbol,
                         "earn": snap.last_earnings_date,
                         "days": snap.days_since_last_earnings})
        if getattr(snap, "has_any_anomaly", False) and not _excluded(snap.symbol):
            anomaly.append({"symbol": snap.symbol,
                            "flags": snap.anomaly_flag_labels()})
    ema200.sort(key=lambda d: abs(d["dist"] if d["dist"] is not None else 999))
    pead.sort(key=lambda d: d["days"] if d["days"] is not None else 999)
    return {"ema200_meanrev": ema200, "pead_window": pead, "anomaly": anomaly}


# Börsengruppen für die peer-relative Staleness (2026-10-05). Die Gruppe kommt
# aus dem Symbol, nicht aus einem Kalender: Ticker derselben Gruppe bekommen
# ihren Tagesbalken zur selben Zeit, also ist der jüngste bar_date der Gruppe
# der Maßstab für jeden einzelnen Ticker darin.
_EU_SUFFIXES: frozenset[str] = frozenset({
    ".DE", ".F", ".PA", ".MI", ".AS", ".BR", ".MC", ".SW", ".ST", ".HE",
    ".CO", ".OL", ".VI", ".WA", ".L",
})
_ASIA_SUFFIXES: frozenset[str] = frozenset({".T", ".HK"})
_INDEX_GROUPS: dict[str, str] = {
    **{s: "EU" for s in ("^GDAXI", "^MDAXI", "^SDAXI", "^TECDAX",
                         "^STOXX50E", "^FTSE")},
    **{s: "US" for s in ("^GSPC", "^IXIC", "^DJI", "^RUT", "^VIX")},
    **{s: "ASIA" for s in ("^N225", "^HSI")},
}
# Krypto handelt sieben Tage die Woche und ist deshalb eine EIGENE Gruppe,
# nicht Teil von CONT (FX/Futures, 24/5): am Wochenende hätte BTC-EUR sonst
# einen Samstagsbalken, und alle FX-/Futures-Ticker mit Freitagsbalken stünden
# als stale da — derselbe strukturelle Fehlalarm, den dieser Umbau beseitigt.
SEVEN_DAY_GROUPS: frozenset[str] = frozenset({"CRYPTO"})


def exchange_group(symbol: str) -> str:
    """Börsengruppe eines Yahoo-Symbols: EU | US | ASIA | CONT | CRYPTO.

    CONT = FX (=X) und Futures (=F), CRYPTO = -EUR/-USD-Paare. Ein Symbol mit
    unbekanntem Börsen-Suffix (z.B. ".TO") oder ein unbekannter Index bildet
    eine eigene Gruppe unter seinem Suffix bzw. Namen — lieber eine Gruppe ohne
    Vergleichspartner (kein Stale-Befund möglich) als eine fremde Börse als
    Maßstab (Fehlalarm an jedem Feiertag der anderen).
    """
    s = (symbol or "").upper()
    if s.startswith("^"):
        return _INDEX_GROUPS.get(s, s)
    if s.endswith(("=X", "=F")):
        return "CONT"
    if s.endswith(("-EUR", "-USD")):
        return "CRYPTO"
    if "." in s:
        suffix = "." + s.rsplit(".", 1)[1]
        if suffix in _EU_SUFFIXES:
            return "EU"
        if suffix in _ASIA_SUFFIXES:
            return "ASIA"
        return suffix
    return "US"


def _data_freshness(universe: dict[str, Any], timestamp: Any) -> dict[str, Any]:
    """Fasst die bar_date-Verteilung des Universums zusammen — je Börsengruppe.

    Weiterhin OHNE Handelskalender und Feiertagsliste. Bis 2026-10-04 galt
    jeder Ticker als stale, dessen bar_date nicht von heute war. Das war jeden
    Vormittag falsch: Montag 12:02 CEST standen alle 68 US-Ticker mit dem
    Freitagsschluss auf "stale, kein Entry", obwohl die US-Börse schlicht noch
    zu war (Morning Check v49, Erstlauf 2026-10-05).

    Neu ist der Maßstab der Peer, nicht das Datum:

      stale       Ticker, deren bar_date ÄLTER ist als der jüngste bar_date
                  ihrer Gruppe (exchange_group). Das ist genau der hängende
                  Einzel-Feed (Anlassfall G1A.DE/AOF.DE am 2026-09-07): die
                  übrigen EU-Ticker haben den Balken von heute, er nicht.
      groups      {Gruppe: {"latest": jüngster bar_date, "count": Ticker mit
                  bar_date}}.
      pre_session Gruppen, deren latest HINTER dem jüngsten bar_date des
                  Universums liegt — Session noch nicht eröffnet oder
                  Börsenfeiertag (z.B. ["US"] am Montagmittag). Maßstab ist
                  bewusst NICHT as_of: am Wochenende liegt dann jede Gruppe
                  hinter as_of, und die Liste wäre voll, ohne etwas zu sagen.
                  Gruppen aus SEVEN_DAY_GROUPS (Krypto) zählen für den
                  Maßstab nicht mit, sonst schöbe der Samstagsbalken von
                  BTC-EUR am Wochenende alle anderen Gruppen in die Liste.
                  Sie können selbst aber in pre_session landen (Feed hängt).

    Grenze: Eine Gruppe aus nur einem Ticker hat keinen Vergleichspartner und
    wird nie stale. Seit 2026-10-07 ist der Gruppen-Maßstab der bar_date der
    Mehrheit: ein Ticker, der seiner Gruppe VORAUS ist (^VIX mit Balken von
    heute, alle anderen von gestern), macht die übrigen nicht mehr stale.
    Kippt eine Gruppe genau zur Hälfte, gewinnt der jüngere Balken.
    """
    try:
        today = timestamp.date().isoformat()
    except AttributeError:
        today = None
    by_date: dict[str, int] = {}
    unknown: list[str] = []
    dated: list[tuple[str, str, str]] = []  # (symbol, gruppe, bar_date)
    groups: dict[str, dict[str, Any]] = {}
    for sym, entry in universe.items():
        bd = entry.get("bar_date") if isinstance(entry, dict) else None
        if bd is None:
            unknown.append(sym)
            continue
        by_date[bd] = by_date.get(bd, 0) + 1
        grp = exchange_group(sym)
        dated.append((sym, grp, bd))
        g = groups.setdefault(grp, {"latest": bd, "count": 0, "_n": {}})
        g["count"] += 1
        g["_n"][bd] = g["_n"].get(bd, 0) + 1

    # 2026-10-07: Maßstab der Gruppe ist der bar_date der MEHRHEIT (bei
    # Gleichstand der jüngere), nicht das Maximum. Anlass: ^VIX (CBOE, fast
    # 24 h) trug um 10:02 CEST schon den 07.10.-Balken und schob damit die
    # ganze US-Gruppe auf „latest 2026-10-07" — 76 US-Ticker galten als stale
    # statt pre_session. Ein einzelner voreilender Ticker kippt die Gruppe
    # jetzt nicht mehr; ein einzelner hängender Feed bleibt stale.
    for g in groups.values():
        n = g.pop("_n")
        g["latest"] = max(n, key=lambda d: (n[d], d))

    stale = sorted(sym for sym, grp, bd in dated if bd < groups[grp]["latest"])

    latest = max(by_date) if by_date else None
    ref_dates = [g["latest"] for name, g in groups.items()
                 if name not in SEVEN_DAY_GROUPS]
    reference = max(ref_dates) if ref_dates else latest
    pre_session = sorted(
        name for name, g in groups.items()
        if reference is not None and g["latest"] < reference
    )
    return {
        "as_of": today,
        "latest_bar": latest,
        "by_date": dict(sorted(by_date.items(), reverse=True)),
        "groups": dict(sorted(groups.items())),
        "pre_session": pre_session,
        "stale_count": len(stale),
        "stale": stale,
        "unknown": sorted(unknown),
    }


def _exdiv_radar(
    snapshots: dict[str, Any],
    watchlist_results: list[Any],
    buckets_raw: dict[str, list[Any]],
    today: date,
    window_days: int = EXDIV_RADAR_DAYS,
) -> list[dict[str, Any]]:
    """Ex-Tag VORWÄRTS für alles, was auf der Watchlist steht.

    V1.2 (Note #67) schaut nur RÜCKWÄRTS (war der Drop ein Ex-Effekt?). Für
    eine offene Position oder einen Entry, der kurz vor dem Ex-Tag fällt, ist
    die Frage umgekehrt: Wie viel des Stop-Puffers frisst der Abschlag?

    Pro Zeile: geschätzter Ex-Tag, Quelle der Schätzung, letzter Betrag (als
    Annahme für den nächsten), Abschlag in % vom Kurs und in ATR. Den Anteil
    am SL-Puffer rechnet die Leseseite — der Stop lebt im Journal, nicht hier.

    Geschätzte Termine, die schon in der Vergangenheit liegen (Zahlung
    ausgefallen oder verschoben), fallen heraus: dort ist der Termin
    unbekannt, und eine negative Tageszahl wäre eine Scheingenauigkeit.
    """
    bucket_of: dict[int, str] = {}
    for name, rows in buckets_raw.items():
        for r in rows:
            bucket_of[id(r)] = name

    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for r in watchlist_results:
        sym = getattr(r.entry, "symbol", None)
        if not sym or sym in seen:
            continue
        snap = snapshots.get(sym)
        if snap is None or not getattr(snap, "next_ex_div_date", None):
            continue
        try:
            ex_next = date.fromisoformat(snap.next_ex_div_date)
        except (TypeError, ValueError):
            continue
        tage = (ex_next - today).days
        if tage < 0 or tage > window_days:
            continue
        seen.add(sym)

        direction = getattr(r.entry, "direction", "") or ""
        name = getattr(r.entry, "name", "") or sym
        is_pos = _is_position_monitor(r.entry)
        amt = snap.last_ex_div_amount
        row: dict[str, Any] = {
            "symbol": sym,
            "name": name,
            "rolle": "position" if is_pos else "watchlist",
            "bucket": bucket_of.get(id(r)),
            "dir": "SHORT" if "SHORT" in direction.upper() else "LONG",
            "ex_next": ex_next.isoformat(),
            "ex_src": getattr(snap, "next_ex_div_source", None),
            "tage": tage,
            "amt_last": _r(amt, 4),
        }
        if amt and snap.price:
            row["abschlag_pct"] = _r(amt / snap.price * 100.0, 2)
        if amt and snap.atr14:
            row["abschlag_atr"] = _r(amt / snap.atr14, 2)
        out.append(row)
    out.sort(key=lambda d: (d["rolle"] != "position", d["tage"]))
    return out


def build_briefing_digest(
    snapshots: dict[str, Any],
    watchlist_results: list[Any],
    universe_matches: list[Any],
    overrides: list[Any],
    timestamp: datetime,
    expiry_window_days: int = 14,
    pitches: Optional[list[dict[str, Any]]] = None,
    grinders: Optional[list[dict[str, Any]]] = None,
    grinders_meta: Optional[dict[str, Any]] = None,
    state: Optional[dict[str, Any]] = None,
) -> str:
    """Baut den BRIEFING-DIGEST als JSON-String.

    v4 (2026-10-04): `state` = state_yaml.state_for_digest(...) — Watchlist-
    Metadaten (Klasse, Anker, Treiber, Verfall), Radar-Fenster (einrueckend/
    ueberfaellig) und aktive Thesen. Damit liest der Morning Check alles aus
    EINEM Fetch; vorher kamen Radar und Thesen aus dem Journal-Sheet.

    Args:
        snapshots: {symbol: TickerSnapshot} — alle Tier-A-Ticker.
        watchlist_results: Ergebnis von check_watchlist (Bucket-Quelle).
        universe_matches: CandidateMatch-Liste (Setup-Klassen-Treffer).
        overrides: FilterOverride-Liste (priority/wait_for/disqualified).
        timestamp: Pipeline-Laufzeit (tz-aware).
        expiry_window_days: Watchlist-Einträge mit Verfall ≤ N Kalendertagen
            werden im expiry-Block gelistet.

    Returns:
        JSON-String (UTF-8, ensure_ascii=False), fertig für write_json_file.
    """
    # Stufe 1 ohne Positions-Monitore (2026-10-05). Ein Monitor hat keinen
    # Entry-Trigger; sein Trigger-Text ("POSITION-MONITOR (#NN) - kein Entry-
    # Trigger … SL … TIW …") enthält aber Preise, die der Parser als Zone
    # liest — im Erstlauf v49 standen NBIS und JST.DE so in buckets.ready, und
    # DHL.DE wurde über "Invalidator … EMA50-1D (~55,86€)" als approx-Trigger
    # BEREIT. Monitore gehen nur in position_monitors; ihre Indikatoren stehen
    # weiter im universe-Block (der kommt aus den Snapshots, nicht von hier).
    stufe1_results = [r for r in watchlist_results
                      if not _is_position_monitor(r.entry)]
    buckets_raw = classify_watchlist_results(stufe1_results)
    today = timestamp.date()

    buckets: dict[str, list[dict[str, Any]]] = {}
    for name in DIGEST_BUCKETS:
        rows = buckets_raw.get(name, [])
        if rows:
            buckets[name] = [_bucket_entry(r) for r in rows]

    # Watchlist-Verfall: Einträge mit expiry_date ≤ Fenster, nur aktive Zeilen
    # und Positionen (EXPIRY_STATUSES) — archivierte verfallen nicht mehr.
    expiry: list[dict[str, Any]] = []
    for r in watchlist_results:
        exp: Optional[date] = getattr(r.entry, "expiry_date", None)
        if exp is None:
            continue
        status = _watchlist_status(r.entry)
        if status not in EXPIRY_STATUSES:
            continue
        days_left = (exp - today).days
        if days_left <= expiry_window_days:
            expiry.append({
                "symbol": r.entry.symbol,
                "expiry": exp.isoformat(),
                "tage_rest": days_left,
                "status": status,
            })
    expiry.sort(key=lambda d: d["tage_rest"])

    # Overrides kompakt (priority/wait_for/disqualified) — für Bucket-Kontext
    ovr: list[dict[str, Any]] = []
    for o in overrides:
        row = {
            "symbol": getattr(o, "symbol", None),
            "type": getattr(o, "override_type", None),
            "reason": getattr(o, "reason", None),
        }
        vu = getattr(o, "valid_until", None)
        if vu is not None:
            row["valid_until"] = vu.isoformat() if hasattr(vu, "isoformat") else vu
        ovr.append(row)

    # Position-Monitore: passive Watchlist-Einträge, die journal_utils beim Kauf
    # anlegt (Richtung "POSITION-MONITOR (…)"), damit offene Positionen im
    # Universum bleiben und weiter Indikatoren bekommen. Wir heben sie in einen
    # eigenen Block, damit Bucket 6 (offene Positionen) im Chat sofort da ist.
    # Die TIW-Schwelle selbst steht NICHT hier — sie lebt im Journal (bewusst
    # parser-sicher, kein Entry) und wird clientseitig gegen den Kurs geprüft.
    position_monitors: list[dict[str, Any]] = []
    for r in watchlist_results:
        name = getattr(r.entry, "name", "") or ""
        if _is_position_monitor(r.entry):
            row = {"symbol": r.entry.symbol, "name": name}
            if getattr(r.entry, "direction", None):
                row["label"] = r.entry.direction
            if r.note:
                row["note"] = r.note
            position_monitors.append(row)

    universe = {sym: _compact_snap(snap) for sym, snap in snapshots.items()}
    macro_present = [s for s in MACRO_HEADER_SYMBOLS if s in snapshots]

    digest: dict[str, Any] = {
        "schema": SCHEMA_VERSION,
        "generated": timestamp.isoformat(),
        "tier": "A",
        "counts": {
            "universe": len(universe),
            # Bucket-Zahlen ohne Positions-Monitore (Stufe 1); die stehen
            # gesondert, damit die Summe weiter die Watchlist ergibt.
            **{name: len(buckets_raw.get(name, [])) for name in
               ("ready", "in_zone_partial", "very_close", "close",
                "watching", "pending", "paused", "no_data", "far")},
            "position_monitors": len(position_monitors),
        },
        "macro": macro_present,
        # Aggregierter Datenstand: welcher Balken steckt in wie vielen Tickern.
        # Der Morning-Check liest 'stale' und schreibt eine Kopfzeile, statt die
        # Staleness aus 99 Einzelfeldern zu rekonstruieren. Seit 2026-10-05
        # je Börsengruppe: 'stale' = hinter den eigenen Peers, 'pre_session' =
        # ganze Gruppe noch ohne heutigen Balken (z.B. US am Vormittag).
        "data_freshness": _data_freshness(universe, timestamp),
        "universe": universe,
        "buckets": buckets,
        "setup_class_flags": _setup_class_flags(snapshots),
        "position_monitors": position_monitors,
        "overrides": ovr,
        "watchlist_expiry": expiry,
        "pitches": pitches or [],
        # Zweiter Pitch-Block (2026-09-04): nach Trendqualität gereiht, nicht
        # nach Fallhöhe. Leer, solange kein Tier-B/C-Lauf gelaufen ist.
        "grinders": grinders or [],
        # 🆕 2026-09-08: sagt, wie viele Treffer der Screen WIRKLICH hatte —
        # der Block selbst ist bei grinders.top_n abgeschnitten.
        "grinders_meta": grinders_meta or {},
        # 🆕 2026-10-04: Ex-Tag VORWÄRTS (≤ EXDIV_RADAR_DAYS) für Positionen
        # und Watchlist — Bucket 5a im Morning-Check.
        "exdiv_radar": _exdiv_radar(snapshots, watchlist_results,
                                    buckets_raw, today),
        # v4: Repo-Zustand (nur gesetzt, wenn WATCHLIST_SOURCE=yaml)
        "state": state or {},
        # 2026-10-19: Sektor-Linse — reine Messung je Cluster (Halbleiter,
        # Software, Mega-Caps, AI-Netz/HW) gegen den Nasdaq. Kein Gate, keine
        # Pitches; Auswertung erst bei n >= 20 Signaltagen (L24).
        "sektor_linse": sektor_linse(universe),
    }
    _assert_schema(digest)
    return json.dumps(digest, ensure_ascii=False, separators=(",", ":"))
