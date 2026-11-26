"""Aufgaben der Anzeige, Zahlformate und die Verdikte als reine Funktionen: Jedes Verdikt bekommt die gerechneten Werte und gibt
(Art, Text) zurück; die App ruft `getattr(st, Art)(Text)`."""

from __future__ import annotations

import json
from dataclasses import dataclass

import xmd_brett as B
import xmd_constants as C
import xmd_instanzen as I
import xmd_modelle as M
from xmd_core import Problem, is_exact_cover, solve

# --------------------------------------------------------------------------------------------------------------- Zahlformate


def fmt_int(n: int) -> str:
    """Ganzzahl mit Leerzeichen als Tausendertrenner."""
    return f"{n:,}".replace(",", " ")


def fmt_dec(x: float, places: int = 2) -> str:
    return f"{x:.{places}f}".replace(".", ",")


def plural(n: int, one: str, many: str) -> str:
    return f"{fmt_int(n)} {one if n == 1 else many}"


def faktor(a: float, b: float) -> float:
    """a durch b; b = 0 gibt es bei Knotenzahlen einer lösbaren Suche nicht."""
    if b <= 0:
        raise ValueError("Faktor mit Nenner 0")
    return a / b


def fakultaet(n: int) -> int:
    out = 1
    for k in range(2, n + 1):
        out *= k
    return out


def lade_messungen(pfad=C.MESSUNGEN_PATH) -> dict:
    return json.loads(pfad.read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ Experiment 1: Übersetzen

@dataclass(frozen=True)
class Aufgabe:
    key: str
    art: str                       # "pflaster", "domino" oder "damen"
    problem: Problem
    brett: B.Brett
    option_felder: tuple           # je Option die belegten Felder
    option_teil: tuple             # je Option der Teilname (oder "")
    item_namen: tuple              # kurze Beschriftung je Item


def _feld_kurz(f) -> str:
    return f"{f[0] + 1}/{f[1] + 1}"


def _damen_namen(problem: Problem, n: int) -> tuple:
    out = []
    for name in problem.items:
        art, nummer = name[0], int(name[1:])
        if art == "R":
            out.append(f"R{nummer}")
        elif art == "S":
            out.append(f"S{nummer}")
        elif art == "A":
            out.append(f"↗{nummer + 1}")
        else:
            out.append(f"↘{nummer + 1}")
    return tuple(out)


def aufgabe(key: str) -> Aufgabe:
    if key in ("tri23", "p24", "p320"):
        pf = M.pflaster_modell({"tri23": "2x3", "p24": "2x4", "p320": "3x20"}[key])
        namen = tuple(_feld_kurz(f) for f in pf.brett.felder) + pf.teile
        return Aufgabe(key, "pflaster", pf.problem, pf.brett, tuple(tuple(sorted(lg.felder)) for lg in pf.legungen),
                       tuple(lg.teil for lg in pf.legungen), namen)
    if key in ("q4", "q8"):
        n = int(key[1:])
        problem = M.damen_modell(n, "sekundaer")
        return Aufgabe(key, "damen", problem, B.brett(n, n), tuple((divmod(o, n),) for o in range(n * n)),
                       ("",) * (n * n), _damen_namen(problem, n))
    if key == "dom88":
        puzzle = I.domino(8, 8)
        return Aufgabe(key, "domino", puzzle.problem, B.brett(8, 8),
                       tuple(puzzle.option_cells(o) for o in range(puzzle.problem.n_options)),
                       ("",) * puzzle.problem.n_options, tuple(_feld_kurz(f) for f in puzzle.cells))
    raise ValueError(f"unbekannte Aufgabe {key}")


def option_text(a: Aufgabe, o: int) -> str:
    """„O5 {1/1, 2/1, L}“ bzw. bei den Damen das Feld und die vier Items."""
    return f"O{o + 1} {{{', '.join(a.item_namen[i] for i in a.problem.options[o])}}}"


def modellgroessen() -> list[tuple[str, int, int, int]]:
    """(Aufgabe, primäre Items, sekundäre Items, Optionen), aus den gebauten Instanzen gezählt."""
    def zeile(name, p: Problem):
        return (name, p.n_primary, p.n_items - p.n_primary, p.n_options)

    out = [zeile("8 Damen", M.damen_modell(8, "sekundaer")), zeile("Sudoku, leer", M.sudoku_leer()),
           zeile("Domino 8×8", I.domino(8, 8).problem)]
    for key in ("3x20", "4x15", "5x12", "6x10", "8x8m"):
        out.append(zeile(f"{C.BRETT_LABELS[key]}, alle Lagen", M.pentomino(key).problem))
    for key in ("3x20", "4x15", "5x12", "6x10"):
        out.append(zeile(f"{C.BRETT_LABELS[key]}, V in einer Lage", M.pentomino(key, v_fest=True).problem))
    return out


def verdict_modell(label: str, primaer: int, sekundaer: int, optionen: int) -> tuple[str, str]:
    teile = [f"**{fmt_int(primaer)}** primäre Items"]
    teile.append(f"**{fmt_int(sekundaer)}** sekundäre" if sekundaer else "keine sekundären")
    return "info", f"{label}: {teile[0]}, {teile[1]}, **{fmt_int(optionen)}** Optionen."


# ------------------------------------------------------------------------------------------------ Experiment 2: n Damen

@dataclass(frozen=True)
class DamenWerte:
    n: int
    art: str
    primaer: int
    sekundaer: int
    optionen: int
    knoten: int | None
    loesungen: int | None
    erste: tuple | None              # Damenfelder der ersten Lösung
    stellungen: frozenset | None
    damen_knoten: int | None = None  # nur bei Füll-Optionen: Knoten, die eine Dame setzen
    gueltig: bool = True             # jede gefundene Auswahl besteht den unabhängigen Prüfer `is_exact_cover`


def damen_werte(n: int, art: str, mit_damenknoten: bool = True) -> DamenWerte:
    """Vollständige Suche; „ohne“ wird ab n = 9 nicht gerechnet (n! Turmstellungen)."""
    problem = M.damen_modell(n, art)
    if art == "ohne" and n > C.OHNE_MAX:
        return DamenWerte(n, art, problem.n_primary, problem.n_items - problem.n_primary, problem.n_options, None, None,
                          None, None)
    ergebnis = solve(problem, store_limit=None)
    stellungen = frozenset(M.damen_stellung(n, s) for s in ergebnis.found)
    erste = M.damen_stellung(n, ergebnis.found[0]) if ergebnis.found else None
    damen = M.damen_knoten(n, problem)[1] if art == "fuell" and mit_damenknoten else None
    gueltig = all(is_exact_cover(problem, s) for s in ergebnis.found)
    return DamenWerte(n, art, problem.n_primary, problem.n_items - problem.n_primary, problem.n_options, ergebnis.nodes,
                      ergebnis.solutions, erste, stellungen, damen, gueltig)


def verdict_primaer(n: int, art: str, loesungen: int | None, knoten: int | None, ref_loesungen: int, ref_knoten: int,
                    damen_knoten: int | None = None, stellungen_gleich: bool | None = None) -> tuple[str, str]:
    """Bezug (ref) ist immer die Fassung mit sekundären Diagonalen."""
    diag = 2 * n - 1
    if art == "sekundaer":
        return "success", (f"**Höchstens einmal** ist die richtige Übersetzung: Jede Diagonale darf leer bleiben. "
                           f"{plural(loesungen, 'Stellung', 'Stellungen')}, {fmt_int(knoten)} Knoten.")
    if art == "primaer":
        if loesungen == 0:
            return "error", (f"**Primär verlangt jede Diagonale genau einmal:** Es gibt {diag} Diagonalen je Richtung, aber nur "
                             f"{n} Damen. **Keine Lösung**, obwohl es {plural(ref_loesungen, 'Stellung', 'Stellungen')} gibt; die "
                             f"Suche braucht {plural(knoten, 'Knoten', 'Knoten')}, um das zu sehen.")
        return "warning", f"Mit primären Diagonalen {plural(loesungen, 'Lösung', 'Lösungen')} statt {fmt_int(ref_loesungen)}."
    if art == "fuell":
        if not stellungen_gleich:
            return "error", "Die Füll-Optionen liefern andere Damenstellungen als die sekundären Diagonalen."
        if knoten > ref_knoten:
            text = (f"**Füll-Optionen:** dieselben {plural(loesungen, 'Stellung', 'Stellungen')}, aber {fmt_int(knoten)} statt "
                    f"{fmt_int(ref_knoten)} Knoten (das {fmt_dec(faktor(knoten, ref_knoten))}-Fache).")
            if damen_knoten is not None:
                mehr = "immer noch mehr" if damen_knoten > ref_knoten else "nicht mehr"
                text += f" Auch ohne die Knoten, die nur eine Diagonale füllen, sind es {fmt_int(damen_knoten)}: {mehr}."
            return "warning", text
        return "info", (f"Füll-Optionen: dieselben Stellungen mit {fmt_int(knoten)} Knoten, nicht mehr als mit sekundären "
                        f"Diagonalen ({fmt_int(ref_knoten)}).")
    if art == "ohne":
        if loesungen is None:
            return "info", (f"Ohne Diagonalen wären alle {n}! = {fmt_int(fakultaet(n))} Turmstellungen Lösungen. Ab n = "
                            f"{C.OHNE_MAX + 1} wird diese Suche hier nicht gerechnet.")
        if loesungen > ref_loesungen:
            zusatz = f" = {n}!" if loesungen == fakultaet(n) else ""
            return "error", (f"**Weglassen ist eine andere Aufgabe:** {fmt_int(loesungen)}{zusatz} Turmstellungen statt "
                             f"{plural(ref_loesungen, 'Damenstellung', 'Damenstellungen')}, mit {fmt_int(knoten)} Knoten.")
        return "info", f"Ohne Diagonalen dieselben {fmt_int(loesungen)} Lösungen."
    raise ValueError(art)


# ------------------------------------------------------------------------------------------------ Experiment 3: Streichen

def verdict_streichen(label: str, regel: str, basis: dict, neu: dict, wahlen: dict | None = None) -> tuple[str, str]:
    """`basis` und `neu`: {optionen, knoten, loesungen, menge_gleich}; `wahlen`: {Wahl: (Knoten ohne, Knoten mit Regel)}."""
    if regel == "keine":
        return "info", (f"{label} ohne Streichen: {fmt_int(basis['optionen'])} Optionen, {fmt_int(basis['knoten'])} Knoten, "
                        f"{plural(basis['loesungen'], 'Lösung', 'Lösungen')}.")
    if not neu["menge_gleich"]:
        return "error", "Die Lösungsmenge hat sich geändert: Die Regel streicht zu viel."
    weg = basis["optionen"] - neu["optionen"]
    if weg == 0:
        return "info", f"{label}: Die Regel streicht hier nichts, also auch gleich viele Knoten."
    if neu["knoten"] > basis["knoten"]:
        mehr = 100 * (neu["knoten"] - basis["knoten"]) / basis["knoten"]
        art = "warning"
        text = (f"{label}, kleinste Liste: **{plural(weg, 'Option', 'Optionen')} weniger, aber mehr Knoten**, {fmt_int(neu['knoten'])} statt "
                f"{fmt_int(basis['knoten'])} ({fmt_dec(mehr, 0)} % mehr), bei gleicher Lösungsmenge. Weniger Optionen verkleinern "
                "die Suche mit der kleinsten Liste nicht immer.")
    elif neu["knoten"] == basis["knoten"]:
        art = "info"
        text = f"{label}, kleinste Liste: {plural(weg, 'Option', 'Optionen')} weniger, aber gleich viele Knoten ({fmt_int(neu['knoten'])})."
    else:
        f = faktor(basis["knoten"], neu["knoten"])
        art = "success" if f >= 2 else "info"
        stellen = 0 if f >= 10 else 2
        grad = f"**{fmt_dec(f, stellen)}-fach weniger Knoten**" if f >= 2 else f"nur {fmt_dec(f)}-fach weniger Knoten"
        text = (f"{label}, kleinste Liste: {plural(weg, 'Option', 'Optionen')} weniger, {fmt_int(basis['knoten'])} → {fmt_int(neu['knoten'])} "
                f"Knoten, {grad}, bei gleicher Lösungsmenge.")
    if wahlen:
        (fest_ohne, fest_mit), (felder_ohne, felder_mit) = wahlen["fest"], wahlen["nur_felder"]
        text += (f" Die Liste geht dabei über alle Items. Dasselbe Streichen unter anderen Wahlen: feste Reihenfolge "
                 f"{fmt_int(fest_ohne)} → {fmt_int(fest_mit)} Knoten (Verhältnis {fmt_dec(faktor(fest_ohne, fest_mit))}), "
                 f"kleinste Liste nur über Felder {fmt_int(felder_ohne)} → {fmt_int(felder_mit)} (Verhältnis "
                 f"{fmt_dec(faktor(felder_ohne, felder_mit))}).")
    return art, text


# ------------------------------------------------------------------------------------------------ Experiment 4: Symmetrie

def verdict_brechung(label: str, regel_text: str, loesungen: int, soll: int, gruppe: int, voll: int, treffer,
                     bedingung: bool) -> tuple[str, str]:
    """`treffer`: Folge von (Zahl der Treffer, Zahl der Bahnen); `soll`: Zahl der Bahnen."""
    hist = {int(k): int(v) for k, v in treffer}
    fehlen = hist.get(0, 0)
    mehrfach = sum(v for k, v in hist.items() if k > 1)
    kopf = f"{label}, {regel_text}: **{fmt_int(loesungen)}** Lösungen, Soll **{fmt_int(soll)}**"
    probe = f"({fmt_int(loesungen)} × {gruppe} = {fmt_int(loesungen * gruppe)}, ohne Brechung {fmt_int(voll)})"
    if hist == {1: soll}:
        if bedingung:
            return "success", (f"{kopf}. Jede Bahn bleibt genau einmal übrig {probe}. Die hinreichende Bedingung ist erfüllt: "
                               "Das ist kein Zufall dieses Bretts.")
        return "warning", (f"{kopf}. Hier bleibt jede Bahn genau einmal übrig {probe}, **aber ohne Begründung:** Die hinreichende "
                           "Bedingung ist nicht erfüllt. Ein richtiges Ergebnis an einem Brett beweist die Regel nicht.")
    if loesungen == soll:
        return "error", (f"{kopf} {probe}: Die Anzahl stimmt zufällig, aber {plural(fehlen, 'Bahn fehlt', 'Bahnen fehlen')} und "
                         f"{plural(mehrfach, 'Bahn kommt', 'Bahnen kommen')} mehrfach vor.")
    if fehlen == 0:
        if len(hist) == 1 and mehrfach == soll:
            k = next(iter(hist))
            wie = "doppelt" if k == 2 else f"{k}-fach"
            return "error", f"{kopf} {probe}: **jede Bahn {wie} gezählt.**"
        return "error", f"{kopf} {probe}: **zu viele**, {plural(mehrfach, 'Bahn kommt', 'Bahnen kommen')} mehrfach vor."
    if mehrfach == 0:
        return "error", f"{kopf} {probe}: **Lösungen verloren**, {plural(fehlen, 'Bahn fehlt', 'Bahnen fehlen')} ganz."
    return "error", (f"{kopf} {probe}: **falsch in beide Richtungen**, {plural(fehlen, 'Bahn fehlt', 'Bahnen fehlen')} ganz und "
                     f"{plural(mehrfach, 'Bahn kommt', 'Bahnen kommen')} mehrfach vor.")


# ------------------------------------------------------------------------------------------------ Experiment 5: welches Teil

def verdict_teil(label: str, knoten_ohne: int, gruppe: int, je_teil: dict, teil: str) -> tuple[str, str]:
    """`je_teil`: {Teil: Knoten} nur für die Teile, deren Brechung (je Bahn ein Vertreter) begründet richtig ist."""
    folge = sorted(je_teil.items(), key=lambda x: (x[1], x[0]))
    (billig, kmin), (teuer, kmax) = folge[0], folge[-1]
    rang = [t for t, _ in folge].index(teil) + 1
    beste = faktor(knoten_ohne, kmin)
    schlechteste = faktor(knoten_ohne, kmax)
    text = (f"{label}: Die {len(folge)} begründet richtigen Brechungen brauchen {fmt_int(kmin)} ({billig}) bis {fmt_int(kmax)} "
            f"({teuer}) Knoten. Bei jeder fällt die Zahl der Lösungen auf genau 1/{gruppe}, die Knotenzahl auf 1/"
            f"{fmt_dec(schlechteste)} bis 1/{fmt_dec(beste)}"
            + (f", nie auf 1/{gruppe}." if beste < gruppe else "."))
    stelle = ("das billigste" if rang == 1 else "das teuerste" if rang == len(folge) else
              f"das {rang}.-billigste")
    text += f" Mit {teil}: {fmt_int(je_teil[teil])} Knoten, {stelle} dieser {len(folge)} Teile. Welches das beste ist, zeigt sich hier erst nach dem Messen."
    return "info", text


# --------------------------------------------------------------------------------------------------------------- Kernfrage

def verdict_kern(damen_sek: int, damen_fuell: int, streich_ohne: int, streich_mit: int, fest_ohne: int, fest_mit: int,
                 v_loesungen: int, v_soll: int) -> tuple[str, str]:
    teile = [f"Füll-Optionen statt sekundärer Items: dieselben 8-Damen-Stellungen mit {fmt_int(damen_fuell)} statt "
             f"{fmt_int(damen_sek)} Knoten",
             f"Lösungsfreie Legungen streichen: beim 3×20 {fmt_int(streich_ohne)} → {fmt_int(streich_mit)} Knoten, mit fester "
             f"Reihenfolge nur {fmt_int(fest_ohne)} → {fmt_int(fest_mit)}"]
    if v_loesungen != v_soll:
        teile.append(f"Symmetrie brechen ohne Prüfung: V in einer Lage liefert auf dem 8×8-Brett ohne Mitte {fmt_int(v_loesungen)} "
                     f"Lösungen statt {fmt_int(v_soll)}")
    else:
        teile.append(f"V in einer Lage zählt auf dem 8×8-Brett ohne Mitte richtig ({fmt_int(v_soll)} Lösungen)")
    return "info", "**Was in der Matrix steht, entscheidet mit, und weniger ist nicht von selbst besser.** " + ". ".join(teile) + "."
