"""Die Messläufe der Demo als Funktionen, für die App (live) und für `tools/xmd_make_messungen.py` (vorgerechnet).

Zähleinheit **Knoten** = gesetzte Optionen ohne Wurzel. Standardregel: kleinste Liste, Gleichstand kleinste Item-Nummer,
Optionen in Nummernfolge; Felder spaltenweise, danach die Teile alphabetisch. Alle Werte sind ganzzahlig und deterministisch."""

from __future__ import annotations

import xmd_brechen as S
import xmd_brett as B
import xmd_formen as F
import xmd_modelle as M
import xmd_streichen as R
from xmd_core import solve

# Teilgröße je Brett für die geometrische Regel
TEILGROESSE = {"2x3": 3, "3x20": 5, "4x15": 5, "5x12": 5, "6x10": 5}

# Die drei festen Wahlen der Tabelle (hier ist die Wahl nur Messbedingung, nicht Gegenstand)
WAHLEN = ("kleinste", "fest", "nur_felder")


def streich_basis(brett_key: str):
    """Die Aufgabe vor dem Streichen: Pentomino mit V in seiner ersten Lage bzw. das 2×3 mit L-Triominos."""
    return M.pflaster_modell(brett_key, v_fest=True)


def mit_wahl(pf, wahl: str, node_budget: int | None = None, store_limit: int | None = 0):
    """Vollständige Suche mit einer der drei festen Wahlen."""
    if wahl == "kleinste":
        return solve(pf.problem, "smallest", node_budget=node_budget, store_limit=store_limit)
    if wahl == "fest":
        return solve(pf.problem, "first", node_budget=node_budget, store_limit=store_limit)
    if wahl == "nur_felder":
        return solve(pf.problem, "smallest", branch_items=range(len(pf.brett.felder)), node_budget=node_budget,
                     store_limit=store_limit)
    raise ValueError(f"unbekannte Wahl {wahl}")


def loesungsmenge(pf, ergebnis) -> frozenset:
    return frozenset(pf.belegung(s) for s in ergebnis.found)


def streich_werte(brett_key: str) -> dict:
    """Alle vier Streichregeln auf einem Brett: Optionen, Knoten (kleinste Liste), Lösungen, gleiche Lösungsmenge."""
    basis = streich_basis(brett_key)
    groesse = TEILGROESSE[brett_key]
    out = {"regeln": {}}
    referenz = None
    gestrichen = {}
    for regel in R.REGELN:
        g = R.streiche(basis, regel, groesse)
        ergebnis = solve(g.pflaster.problem, store_limit=None)
        menge = loesungsmenge(g.pflaster, ergebnis)
        if referenz is None:
            referenz = menge
        gestrichen[regel] = set(range(basis.problem.n_options)) - g.behalten
        out["regeln"][regel] = {"optionen": g.pflaster.problem.n_options, "knoten": ergebnis.nodes,
                                "loesungen": ergebnis.solutions, "menge_gleich": menge == referenz, "runden": g.runden}
    geo, voraus = gestrichen["geometrisch"], gestrichen["voraus"]
    out["nur_geometrisch"] = len(geo - voraus)
    out["nur_voraus"] = len(voraus - geo)
    out["beide_einzeln"] = len(geo & voraus)
    return out


def drei_wahlen(brett_key: str) -> dict:
    """Knoten je Streichregel und Wahl."""
    basis = streich_basis(brett_key)
    groesse = TEILGROESSE[brett_key]
    out = {}
    for regel in R.REGELN:
        pf = R.streiche(basis, regel, groesse).pflaster
        out[regel] = {wahl: mit_wahl(pf, wahl).nodes for wahl in WAHLEN}
    return out


# ------------------------------------------------------------------------------------------ Brücke und fremde Knotenzahlen

BRUECKE_BUDGET = 20_000_000
BRUECKE_MODELLE = ("alle_primaer", "teile_sekundaer", "felder_sekundaer")


def pento_3x20(v_fest: bool, gestrichen: bool):
    pf = M.pentomino("3x20", v_fest=v_fest)
    return R.streiche(pf, "geometrisch", 5).pflaster if gestrichen else pf


def sekundaer_modell(pf, art: str):
    """„alle_primaer“, „teile_sekundaer“ oder „felder_sekundaer“ als Problem."""
    n_felder = len(pf.brett.felder)
    if art == "alle_primaer":
        return pf.problem
    if art == "teile_sekundaer":
        return M.mache_sekundaer(pf.problem, range(n_felder, pf.problem.n_items))
    if art == "felder_sekundaer":
        return M.mache_sekundaer(pf.problem, range(n_felder))
    raise ValueError(art)


def bruecke() -> list:
    """3×20: Teile oder Felder sekundär ändert die Lösungsmenge nicht (12 Teile zu je 5 Feldern auf 60 Feldern erzwingen
    sich gegenseitig), nur wählt die Suche dann aus einer anderen Menge."""
    out = []
    for v_fest in (False, True):
        for gestrichen in (False, True):
            pf = pento_3x20(v_fest, gestrichen)
            zeile = {"v_fest": v_fest, "gestrichen": gestrichen, "optionen": pf.problem.n_options}
            for art in BRUECKE_MODELLE:
                r = solve(sekundaer_modell(pf, art), node_budget=BRUECKE_BUDGET, store_limit=None)
                gleich = None
                if not r.aborted:
                    menge = loesungsmenge(pf, r)
                    gleich = menge == loesungsmenge(pf, solve(pf.problem, store_limit=None))
                zeile[art] = {"knoten": r.nodes, "abgebrochen": r.aborted, "loesungen": r.solutions, "menge_gleich": gleich}
            out.append(zeile)
    return out


# Knuths TAOCP-Vorabheft zu Dancing Links (2019) zugeschriebene Knotenzahlen (nicht eingesehen): Felder zeilenweise,
# also entlang der langen Seite, und die Wurzel mitgezählt. Schlüssel: (V fest, geometrisch gestrichen, Modell).
QUELLE_WERTE = (
    (False, False, "alle_primaer", 32644),
    (False, False, "teile_sekundaer", 61851),
    (True, False, "alle_primaer", 21805),
    (True, True, "alle_primaer", 1243),
    (True, True, "teile_sekundaer", 19306),
)


def knoten_wie_quelle(v_fest: bool, gestrichen: bool, art: str) -> int:
    """Knoten mit Wurzel bei zeilenweise nummerierten Feldern."""
    pf = F.zellenfolge_zeilenweise(pento_3x20(v_fest, gestrichen))
    return solve(sekundaer_modell(pf, art)).nodes + 1


# ---------------------------------------------------------------------------------------------------------- Symmetrie

BRECH_BRETTER = ("2x4", "3x20", "4x15", "5x12", "8x8m")


def brech_basis(brett_key: str):
    """Die Aufgabe ohne jede Brechung (V mit allen Lagen)."""
    return M.pflaster_modell(brett_key, v_fest=False)


def brech_regeln(brett_key: str) -> tuple:
    """Welche Regeln es auf einem Brett gibt (Viertel nur mit X-Teil, Achtel nur auf dem Quadrat)."""
    pf = brech_basis(brett_key)
    out = ["lage", "vertreter"]
    if "X" in pf.teile:
        out.append("viertel")
        if pf.brett.rows == pf.brett.cols:
            out.append("achtel")
    return tuple(out)


def eintrag(pf, gruppe, voll, p: S.Pruefung) -> dict:
    """Eine Prüfung als JSON-taugliches Wörterbuch, mit einer Beispielbahn."""
    return {"optionen": p.optionen, "knoten": p.knoten, "loesungen": p.loesungen, "treffer": [list(t) for t in p.treffer],
            "bedingung": p.bedingung, "beispiel": [list(x) for x in S.beispiel_bahn(pf.brett, gruppe, voll, p.belegungen)]}


def grundwerte(pf, gruppe, voll) -> dict:
    return {"gruppe": len(gruppe), "symmetrien": [g.name for g in gruppe], "optionen": voll.optionen, "knoten": voll.knoten,
            "loesungen": voll.loesungen, "bahnen": len(voll.bahnen),
            "bahngroessen": sorted({len(b) for b in voll.bahnen}),
            "beispiel_ohne": [list(x) for x in S.beispiel_bahn(pf.brett, gruppe, voll, voll.belegungen)]}


def teil_info(pf, gruppe, teil: str) -> dict:
    selbst = S.selbstsymmetrische(pf, teil, gruppe)
    erste = min(selbst, key=sorted) if selbst else None
    return {"lagen": S.lagen_zahl(pf, teil), "selbstsymmetrisch": len(selbst),
            "beispiel_selbstsymmetrisch": sorted([list(f) for f in erste]) if erste else None,
            "legungen": sum(1 for lg in pf.legungen if lg.teil == teil)}


def brech_werte(brett_key: str, fortschritt=None) -> dict:
    """Alle Teile und Regeln eines Bretts."""
    pf = brech_basis(brett_key)
    gruppe = B.brettgruppe(pf.brett)
    voll = S.loese_voll(pf, gruppe)
    out = grundwerte(pf, gruppe, voll)
    out["teile"] = {}
    for teil in pf.teile:
        daten = teil_info(pf, gruppe, teil)
        for regel in ("lage", "vertreter"):
            daten[regel] = eintrag(pf, gruppe, voll, S.pruefe(pf, gruppe, voll, regel, teil))
        out["teile"][teil] = daten
        if fortschritt:
            fortschritt(f"{brett_key} {teil}")
    out["x_regeln"] = {}
    for regel in brech_regeln(brett_key)[2:]:
        out["x_regeln"][regel] = eintrag(pf, gruppe, voll, S.pruefe(pf, gruppe, voll, regel, "X"))
    return out


def richtige_teile(werte: dict) -> list:
    """Die Teile, für die Regel B begründet ist: keine selbstsymmetrische Legung."""
    return [t for t, d in werte["teile"].items() if d["vertreter"]["bedingung"]]
