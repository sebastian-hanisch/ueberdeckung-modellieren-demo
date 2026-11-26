"""Gegenprobe der beiden Brechungsregeln an Zufallsaufgaben (nur Standardbibliothek).

Eine Zufallsaufgabe ist ein Brett von 2×2 bis 5×6, in jedem dritten Fall mit ein oder zwei Löchern, und eine zufällige Auswahl
kleiner Teile, deren Felderzahlen zusammen das Brett füllen; jedes Teil liegt genau einmal. Gezählt werden nur lösbare Aufgaben
mit mindestens zwei Brettsymmetrien. Geprüft wird je Teil und Regel: Gilt die hinreichende Bedingung, dann muss jede Bahn genau
einmal übrig bleiben; ohne Bedingung wird gezählt, wie oft wenigstens die Anzahl stimmt. Zufall nur über SplitMix64."""

from __future__ import annotations

import xmd_brechen as S
import xmd_brett as B
import xmd_formen as F
from xmd_core import solve
from xmd_rng import SplitMix64

FORMEN = {"M": "X", "D": "XX", "I": "XXX", "V": "XX X.", "Q": "XX XX", "T": "XXX .X.", "L": "XXX X..",
          "S": "XX. .XX", "K": "XXXX", "P": "XXX XX.", "U": "X.X XXX", "W": "X.. XX. .XX", "Y": "XXXX .X.."}
SEED = 20261125


def zufallsaufgabe(rng: SplitMix64):
    """Eine Pflasterung (oder None, wenn die gewürfelten Teile das Brett nicht füllen oder es nur eine Symmetrie hat)."""
    rows, cols = 2 + rng.below(4), 2 + rng.below(5)
    loecher = set()
    if rng.below(3) == 0:
        r, c = rng.below(rows), rng.below(cols)
        loecher = {(r, c)}
        if rng.below(2):
            loecher |= {(rows - 1 - r, cols - 1 - c)}
    namen = list(FORMEN)
    rng.shuffle(namen)
    wahl, rest = [], rows * cols - len(loecher)
    for name in namen:
        groesse = FORMEN[name].count("X")
        if groesse <= rest:
            wahl.append(name)
            rest -= groesse
    if rest or len(wahl) < 2:
        return None
    b = B.brett(rows, cols, loecher)
    if len(B.brettgruppe(b)) < 2:
        return None
    return F.pflasterung(b, {name: FORMEN[name] for name in sorted(wahl)})


def aufgaben(seed: int = SEED, node_budget: int = 200_000):
    """Endlose Folge lösbarer Zufallsaufgaben als (Pflasterung, Gruppe, volle Lösungsmenge)."""
    rng = SplitMix64(seed)
    while True:
        pf = zufallsaufgabe(rng)
        if pf is None:
            continue
        ergebnis = solve(pf.problem, node_budget=node_budget)
        if ergebnis.aborted or not ergebnis.solutions:
            continue
        gruppe = B.brettgruppe(pf.brett)
        yield pf, gruppe, S.loese_voll(pf, gruppe)


def neue_zaehlung() -> dict:
    return {"aufgaben": 0, "vertreter_mit": 0, "vertreter_mit_richtig": 0, "vertreter_ohne": 0, "vertreter_ohne_anzahl": 0,
            "lage_mit": 0, "lage_mit_richtig": 0, "lage_ohne": 0, "lage_ohne_anzahl": 0}


def pruefe_aufgabe(pf, gruppe, voll, zaehlung: dict) -> None:
    """Prüft beide Regeln für jedes Teil, das auf dem Brett vorkommt, und zählt mit."""
    zaehlung["aufgaben"] += 1
    for teil in pf.teile:
        if not any(lg.teil == teil for lg in pf.legungen):
            continue
        for regel in ("vertreter", "lage"):
            p = S.pruefe(pf, gruppe, voll, regel, teil)
            if p.bedingung:
                zaehlung[regel + "_mit"] += 1
                zaehlung[regel + "_mit_richtig"] += p.jede_einmal
            else:
                zaehlung[regel + "_ohne"] += 1
                zaehlung[regel + "_ohne_anzahl"] += p.probe == p.voll


def lauf(anzahl: int, seed: int = SEED) -> dict:
    zaehlung = neue_zaehlung()
    folge = aufgaben(seed)
    for _ in range(anzahl):
        pruefe_aufgabe(*next(folge), zaehlung)
    return zaehlung
