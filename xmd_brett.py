"""Bretter (auch mit Löchern), ihre Symmetrien und die freien Gebiete (nur Standardbibliothek).

Felder sind (Zeile, Spalte). Nummeriert wird **spaltenweise**: erst Spalte 1 von oben nach unten, dann Spalte 2 usw.; bei den
Rechtecken hier ist die Zeilenzahl die kurze Seite. Jede Einheit ist eine eigene Funktion (DEMO-PLAYBOOK §1b)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple

Feld = tuple[int, int]


@dataclass(frozen=True)
class Brett:
    rows: int
    cols: int
    loecher: frozenset = frozenset()

    @property
    def felder(self) -> tuple[Feld, ...]:
        """Alle Felder ohne die Löcher, spaltenweise."""
        return tuple((r, c) for c in range(self.cols) for r in range(self.rows) if (r, c) not in self.loecher)


def brett(rows: int, cols: int, loecher=()) -> Brett:
    return Brett(rows, cols, frozenset(loecher))


MITTE_8X8 = ((3, 3), (3, 4), (4, 3), (4, 4))

# Die Bretter der Demo; „8x8m“ ist das 8×8-Brett ohne die vier Mittelfelder.
BRETTER: dict[str, Brett] = {
    "2x3": brett(2, 3),
    "2x4": brett(2, 4),
    "3x20": brett(3, 20),
    "4x15": brett(4, 15),
    "5x12": brett(5, 12),
    "6x10": brett(6, 10),
    "8x8m": brett(8, 8, MITTE_8X8),
}


class Symmetrie(NamedTuple):
    name: str
    abbildung: dict          # Feld -> Bildfeld


def _kandidaten(rows: int, cols: int):
    """Drehungen und Spiegelungen des Rechtecks; die Vertauschungen nur beim Quadrat. Die erste ist die Identität."""
    out = [
        ("Identität", lambda r, c: (r, c)),
        ("oben und unten gespiegelt", lambda r, c: (rows - 1 - r, c)),
        ("links und rechts gespiegelt", lambda r, c: (r, cols - 1 - c)),
        ("um 180° gedreht", lambda r, c: (rows - 1 - r, cols - 1 - c)),
    ]
    if rows == cols:
        out += [
            ("an der Hauptdiagonale gespiegelt", lambda r, c: (c, r)),
            ("um 90° gedreht (nach rechts)", lambda r, c: (c, rows - 1 - r)),
            ("um 90° gedreht (nach links)", lambda r, c: (cols - 1 - c, r)),
            ("an der Nebendiagonale gespiegelt", lambda r, c: (cols - 1 - c, rows - 1 - r)),
        ]
    return out


def brettgruppe(b: Brett) -> tuple[Symmetrie, ...]:
    """Die Symmetrien des Bretts samt Löchern: jene Drehungen und Spiegelungen, die die Feldmenge auf sich abbilden."""
    felder = set(b.felder)
    out = []
    for name, f in _kandidaten(b.rows, b.cols):
        abbildung = {x: f(*x) for x in felder}
        if set(abbildung.values()) == felder:
            out.append(Symmetrie(name, abbildung))
    return tuple(out)


def bild(g: Symmetrie, felder) -> frozenset:
    """Das Bild einer Feldmenge unter einer Brettsymmetrie."""
    return frozenset(g.abbildung[f] for f in felder)


def gebiete(b: Brett, belegt) -> list[frozenset]:
    """Die zusammenhängenden Gebiete der freien Felder (Nachbarn über eine Kante), nach ihrem ersten Feld geordnet."""
    frei = set(b.felder) - set(belegt)
    out = []
    for start in b.felder:
        if start not in frei:
            continue
        frei.remove(start)
        gebiet, stapel = [start], [start]
        while stapel:
            r, c = stapel.pop()
            for y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if y in frei:
                    frei.remove(y)
                    stapel.append(y)
                    gebiet.append(y)
        out.append(frozenset(gebiet))
    return out
