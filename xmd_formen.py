"""Aus einem Brett und Teilen werden Items und Optionen (nur Standardbibliothek).

Items sind die Felder (spaltenweise) und, wenn jedes Teil genau einmal gelegt werden soll, danach ein Item je Teil in der
angegebenen Folge (bei den Pentominos alphabetisch). Eine Option ist eine zulässige Legung: je Teil die Lagen in sortierter
Folge, dann Ankerzeile, dann Ankerspalte. Alle Items sind primär."""

from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple

import xmd_instanzen as I
from xmd_brett import Brett
from xmd_core import Problem


class Legung(NamedTuple):
    teil: str
    lage: int                # Nummer der Lage in sortierter Folge aller Lagen des Teils
    felder: frozenset


@dataclass(frozen=True)
class Pflasterung:
    problem: Problem
    brett: Brett
    teile: tuple[str, ...]               # Teile mit eigenem Item (leer: Teile beliebig oft)
    legungen: tuple[Legung, ...]         # je Option

    def belegung(self, auswahl) -> frozenset:
        """Eine Lösung als Menge aus (Teil, Felder); sie hängt nicht an den Options-Nummern."""
        return frozenset((self.legungen[o].teil, self.legungen[o].felder) for o in auswahl)


def platzierungen(form: str, b: Brett, teil: str = "") -> tuple[Legung, ...]:
    """Alle Legungen einer Form auf dem Brett: Lage in sortierter Folge, dann Ankerzeile, dann Ankerspalte."""
    frei = set(b.felder)
    out = []
    for nummer, lage in enumerate(I.orientations(form)):
        for gelegt in I.placements(b.rows, b.cols, lage):
            if all(f in frei for f in gelegt):
                out.append(Legung(teil, nummer, frozenset(gelegt)))
    return tuple(out)


def feldname(f) -> str:
    return f"Z{f[0] + 1}S{f[1] + 1}"


def pflasterung(b: Brett, formen: dict[str, str], jedes_einmal: bool = True) -> Pflasterung:
    """`jedes_einmal`: je Teil ein Item (jedes Teil genau einmal), sonst nur Feld-Items (Teile beliebig oft)."""
    felder = b.felder
    nummer = {f: i for i, f in enumerate(felder)}
    namen = tuple(formen)
    optionen, legungen = [], []
    for k, name in enumerate(namen):
        for legung in platzierungen(formen[name], b, name):
            option = tuple(sorted(nummer[f] for f in legung.felder))
            if jedes_einmal:
                option += (len(felder) + k,)
            optionen.append(option)
            legungen.append(legung)
    items = tuple(feldname(f) for f in felder) + (tuple(f"Teil {n}" for n in namen) if jedes_einmal else ())
    return Pflasterung(Problem(items, len(items), tuple(optionen)), b, namen if jedes_einmal else (), tuple(legungen))


def teilmenge(pf: Pflasterung, behalten) -> Pflasterung:
    """Dieselbe Aufgabe mit nur den Optionen aus `behalten` (Reihenfolge bleibt)."""
    wahl = sorted(behalten)
    problem = Problem(pf.problem.items, pf.problem.n_primary, tuple(pf.problem.options[o] for o in wahl))
    return Pflasterung(problem, pf.brett, pf.teile, tuple(pf.legungen[o] for o in wahl))


def nur_erste_lage(pf: Pflasterung, teil: str) -> set[int]:
    """Die Optionen, die bleiben, wenn `teil` nur in seiner ersten Lage gelegt werden darf, die auf dem Brett vorkommt."""
    lagen = [lg.lage for lg in pf.legungen if lg.teil == teil]
    if not lagen:
        return set(range(len(pf.legungen)))
    erste = min(lagen)
    return {o for o, lg in enumerate(pf.legungen) if lg.teil != teil or lg.lage == erste}


def zellenfolge_zeilenweise(pf: Pflasterung) -> Pflasterung:
    """Dieselbe Aufgabe mit zeilenweise nummerierten Feldern (die Optionen behalten ihre Reihenfolge)."""
    felder = pf.brett.felder
    n_felder = len(felder)
    neu = sorted(range(n_felder), key=lambda i: felder[i])
    nummer = {alt: k for k, alt in enumerate(neu)}
    for i in range(n_felder, pf.problem.n_items):
        nummer[i] = i
    ordnung = neu + list(range(n_felder, pf.problem.n_items))
    problem = Problem(tuple(pf.problem.items[i] for i in ordnung), pf.problem.n_primary,
                      tuple(tuple(sorted(nummer[i] for i in option)) for option in pf.problem.options))
    return Pflasterung(problem, pf.brett, pf.teile, pf.legungen)


# Die Formen der Demo. Das 2×4 mit V-Triomino, T-Tetromino und Monomino lässt sich von Hand nachrechnen.
TRIOMINO_L = {"V": "XX X."}
FORMEN_2X4 = {"M": "X", "T": "XXX .X.", "V": "XX X."}
PENTOMINOS = I.PENTOMINOES
