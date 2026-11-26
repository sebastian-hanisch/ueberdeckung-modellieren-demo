"""Modellvarianten (nur Standardbibliothek): die Pentomino-Modelle, n Damen in vier Fassungen, das leere Sudoku und der Schritt
„ein Item sekundär machen“.

Primär heißt **genau einmal**, sekundär **höchstens einmal**. n Damen: Items 0 bis n−1 Reihen, n bis 2n−1 Spalten, danach die
2n−1 Summen-Diagonalen und die 2n−1 Differenz-Diagonalen; Option r·n+c ist die Dame in Reihe r, Spalte c. Eine **Füll-Option**
enthält genau eine Diagonale; sie steht nach den n² Damen-Optionen."""

from __future__ import annotations

import xmd_formen as F
from xmd_brett import BRETTER
from xmd_core import Problem, trace

# Modellfassungen der n Damen: Schlüssel -> Bedeutung
DAMEN_ARTEN = ("sekundaer", "fuell", "primaer", "ohne")


def damen_modell(n: int, art: str) -> Problem:
    """art: „sekundaer“ (Diagonalen höchstens einmal, richtig), „primaer“ (Diagonalen genau einmal), „fuell“ (primär plus je
    Diagonale eine Füll-Option), „ohne“ (Diagonalen weggelassen), „ohne_ecken“ (wie sekundär, ohne die vier Eck-Diagonalen)."""
    if art not in DAMEN_ARTEN + ("ohne_ecken",):
        raise ValueError(f"unbekannte Fassung {art}")
    d = 2 * n - 1
    reihen = [f"R{r + 1}" for r in range(n)] + [f"S{c + 1}" for c in range(n)]
    diagonalen = [f"A{s}" for s in range(d)] + [f"B{k}" for k in range(d)] if art != "ohne" else []
    optionen = []
    for r in range(n):
        for c in range(n):
            option = [r, n + c]
            if art != "ohne":
                option += [2 * n + r + c, 2 * n + d + r - c + n - 1]
            optionen.append(tuple(option))
    items = reihen + diagonalen
    if art == "ohne_ecken":
        anzahl = [0] * len(items)
        for option in optionen:
            for i in option:
                anzahl[i] += 1
        bleibt = [i for i in range(len(items)) if i < 2 * n or anzahl[i] > 1]
        neu = {alt: k for k, alt in enumerate(bleibt)}
        items = [items[i] for i in bleibt]
        optionen = [tuple(neu[i] for i in option if i in neu) for option in optionen]
    if art == "fuell":
        optionen += [(i,) for i in range(2 * n, len(items))]
    primaer = len(items) if art in ("primaer", "fuell") else min(2 * n, len(items))
    return Problem(tuple(items), primaer, tuple(optionen))


def damen_stellung(n: int, auswahl) -> tuple:
    """Die Damenfelder einer Lösung (Füll-Optionen zählen nicht)."""
    return tuple(sorted(divmod(o, n) for o in auswahl if o < n * n))


def damen_knoten(n: int, problem: Problem, max_frames: int = 200_000) -> tuple[int, int]:
    """(Knoten, davon Knoten, die eine Dame setzen) einer vollständigen Suche, aus der Aufzeichnung gezählt."""
    aufzeichnung = trace(problem, max_frames=max_frames)
    if aufzeichnung.truncated:
        raise ValueError("Aufzeichnung abgeschnitten")
    gesetzt = [f.via for f in aufzeichnung.frames if f.via is not None]
    return len(gesetzt), sum(1 for o in gesetzt if o < n * n)


def diagonal_konflikte(stellung) -> set:
    """Die Damen einer Stellung, die mit einer anderen eine Diagonale teilen."""
    out = set()
    for a in stellung:
        for b in stellung:
            if a != b and abs(a[0] - b[0]) == abs(a[1] - b[1]):
                out.add(a)
    return out


def mache_sekundaer(problem: Problem, items) -> Problem:
    """Macht die genannten Items sekundär. Primäre bleiben in ihrer Folge vorn, dahinter die sekundären in ihrer Folge; die
    Optionen behalten ihre Reihenfolge. Jede Option braucht danach noch ein primäres Item."""
    items = set(items)
    primaer = [i for i in range(problem.n_primary) if i not in items]
    sekundaer = [i for i in range(problem.n_items) if i not in primaer]
    neu = {alt: k for k, alt in enumerate(primaer + sekundaer)}
    return Problem(tuple(problem.items[i] for i in primaer + sekundaer), len(primaer),
                   tuple(tuple(sorted(neu[i] for i in option)) for option in problem.options))


def sudoku_leer() -> Problem:
    """Das leere 9×9-Sudoku: je Zelle, Zeile-Ziffer, Spalte-Ziffer, Block-Ziffer ein primäres Item, je (Zelle, Ziffer) eine Option."""
    items = [f"{art}{a + 1}/{b + 1}" for art in ("Zelle ", "Zeile ", "Spalte ", "Block ") for a in range(9) for b in range(9)]
    optionen = []
    for r in range(9):
        for c in range(9):
            for z in range(9):
                block = 3 * (r // 3) + c // 3
                optionen.append((9 * r + c, 81 + 9 * r + z, 162 + 9 * c + z, 243 + 9 * block + z))
    return Problem(tuple(items), len(items), tuple(optionen))


def pentomino(brett_key: str, v_fest: bool = False) -> F.Pflasterung:
    """Die zwölf Pentominos auf einem Brett mit 60 Feldern. `v_fest`: das V-Teil nur in seiner ersten Lage."""
    pf = F.pflasterung(BRETTER[brett_key], F.PENTOMINOS)
    return F.teilmenge(pf, F.nur_erste_lage(pf, "V")) if v_fest else pf


def pflaster_modell(brett_key: str, v_fest: bool = False) -> F.Pflasterung:
    """Die Pflaster-Aufgaben der Demo nach Brett-Schlüssel."""
    if brett_key == "2x3":
        return F.pflasterung(BRETTER["2x3"], F.TRIOMINO_L, jedes_einmal=False)
    if brett_key == "2x4":
        return F.pflasterung(BRETTER["2x4"], F.FORMEN_2X4)
    return pentomino(brett_key, v_fest)
