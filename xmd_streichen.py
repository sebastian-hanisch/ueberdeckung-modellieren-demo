"""Optionen streichen, die in keiner Lösung vorkommen (nur Standardbibliothek und `xmd_core`).

Zwei Regeln:
* **geometrisch** (aus der Aufgabe gewonnen): Eine Legung fällt weg, wenn sie ein freies Gebiet abschneidet, dessen Feldzahl kein
  Vielfaches der Teilgröße ist (Pentomino 5, L-Triomino 3). Voraussetzung: Alle Teile haben diese Größe.
* **Vorausschau** (allgemein, ohne Geometrie): Eine Option fällt weg, wenn nach ihrer Wahl ein primäres Item keine Option mehr hat;
  das wird wiederholt, bis nichts mehr wegfällt. Eine eigene einfache Regel.
Beide streichen nur Lösungsfreies; die Knotenzahl der Suche kann dadurch trotzdem in beide Richtungen gehen."""

from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple

import xmd_brett as B
import xmd_formen as F
from xmd_core import Problem, build_masks

REGELN = ("keine", "geometrisch", "voraus", "beide")


def abgeschnitten(legung_felder, b: B.Brett, groesse: int) -> list[frozenset]:
    """Die freien Gebiete neben einer Legung, deren Feldzahl kein Vielfaches von `groesse` ist."""
    return [g for g in B.gebiete(b, legung_felder) if len(g) % groesse]


def gebiete_ok(legung_felder, b: B.Brett, groesse: int) -> bool:
    """Geometrische Regel: True, wenn jedes freie Gebiet ein Vielfaches von `groesse` Feldern hat."""
    return not abgeschnitten(legung_felder, b, groesse)


def behalten_geometrisch(pf: F.Pflasterung, groesse: int) -> set[int]:
    return {o for o, lg in enumerate(pf.legungen) if gebiete_ok(lg.felder, pf.brett, groesse)}


class Grund(NamedTuple):
    runde: int
    item: int                # das primäre Item, das nach der Wahl keine Option mehr hätte


def vorausschau(problem: Problem) -> tuple[set[int], dict[int, Grund], int]:
    """(behaltene Optionen, Grund je gestrichener Option, Zahl der Runden). Eine Runde geht die Optionen in Nummernfolge durch;
    die letzte Runde streicht nichts mehr. Die behaltene Menge hängt nicht von der Reihenfolge ab (größter Fixpunkt)."""
    masken = build_masks(problem)
    lebt = masken.all_options
    gruende: dict[int, Grund] = {}
    runde = 0
    geaendert = True
    while geaendert:
        geaendert = False
        runde += 1
        for o in range(problem.n_options):
            if not lebt >> o & 1:
                continue
            rest = lebt & ~masken.conflicts[o]
            offen = masken.primary & ~masken.covers[o]
            while offen:
                tief = offen & -offen
                offen ^= tief
                i = tief.bit_length() - 1
                if not masken.lists[i] & rest:
                    lebt &= ~(1 << o)
                    gruende[o] = Grund(runde, i)
                    geaendert = True
                    break
    return {o for o in range(problem.n_options) if lebt >> o & 1}, gruende, runde


@dataclass(frozen=True)
class Gestrichen:
    """Ergebnis einer Streichregel; die Nummern gelten für die ungestrichene Aufgabe."""

    pflaster: F.Pflasterung              # die Aufgabe nach dem Streichen
    behalten: frozenset
    geometrisch: frozenset               # davon wegen der Geometrie gestrichen
    voraus: dict                         # Option -> Grund (Vorausschau)
    runden: int


def streiche(pf: F.Pflasterung, regel: str, groesse: int) -> Gestrichen:
    """Wendet `regel` an; „beide“ streicht erst geometrisch und prüft auf dem Rest die Vorausschau."""
    if regel not in REGELN:
        raise ValueError(f"unbekannte Regel {regel}")
    alle = set(range(pf.problem.n_options))
    geo: set[int] = set()
    voraus: dict[int, Grund] = {}
    runden = 0
    rest = alle
    if regel in ("geometrisch", "beide"):
        rest = behalten_geometrisch(pf, groesse)
        geo = alle - rest
    if regel in ("voraus", "beide"):
        nummern = sorted(rest)
        behalten, gruende, runden = vorausschau(F.teilmenge(pf, nummern).problem)
        voraus = {nummern[o]: g for o, g in gruende.items()}
        rest = {nummern[o] for o in behalten}
    return Gestrichen(F.teilmenge(pf, rest), frozenset(rest), frozenset(geo), voraus, runden)
