"""Symmetriebrechung im Modell: ein Teil einschränken und prüfen, ob jede Bahn von Lösungen genau einmal übrig bleibt.

Eine **Bahn** sind die Lösungen, die durch die Symmetrien des Bretts auseinander hervorgehen. Zwei Regeln für ein Teil Q:
* **Lage** (Regel L): Q nur in seiner ersten Lage (alle Verschiebungen). Hinreichend richtig, wenn die auf dem Brett möglichen
  Lagen von Q eine einzige Bahn bilden, auf der die Gruppe ohne Fixpunkt wirkt.
* **Bahnvertreter** (Regel B): von jeder Bahn der Legungen von Q nur ein Vertreter. Hinreichend richtig, wenn keine Legung von Q
  durch eine nichttriviale Symmetrie auf sich selbst abgebildet wird.
Dazu die Regel „Mittelfeld des X-Pentominos nur im linken oberen Viertel“ (beim Quadrat auch: im Achtel).

Prüfgröße: Lösungen mit Brechung × Gruppengröße = alle Lösungen, und strenger: jede Bahn genau einmal."""

from __future__ import annotations

from dataclasses import dataclass

import xmd_brett as B
import xmd_formen as F
from xmd_core import solve

REGELN = ("lage", "vertreter", "viertel", "achtel")


# ---------------------------------------------------------------------------------------------- Einheiten je Legung und Teil

def ist_selbstsymmetrisch(felder, gruppe) -> bool:
    """True, wenn eine Symmetrie außer der Identität die Legung auf sich selbst abbildet."""
    felder = frozenset(felder)
    return any(B.bild(g, felder) == felder for g in gruppe[1:])


def ist_bahnvertreter(felder, gruppe) -> bool:
    """Vertreter einer Bahn von Legungen: die Legung mit der kleinsten sortierten Feldliste."""
    return min(sorted(B.bild(g, felder)) for g in gruppe) == sorted(felder)


def normiert(felder) -> tuple:
    """Die Lage einer Legung: nach oben links geschoben, sortiert."""
    oben = min(r for r, _ in felder)
    links = min(c for _, c in felder)
    return tuple(sorted((r - oben, c - links) for r, c in felder))


def x_mitte(felder) -> tuple:
    """Das Mittelfeld einer X-Legung: das Feld mit vier Nachbarn in der Legung."""
    s = set(felder)
    for r, c in sorted(s):
        if {(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)} <= s:
            return (r, c)
    raise ValueError("keine X-Legung")


def im_viertel(feld, b: B.Brett) -> bool:
    """Linkes oberes Viertel, die Mittellinien eingeschlossen."""
    return 2 * feld[0] <= b.rows - 1 and 2 * feld[1] <= b.cols - 1


def im_achtel(feld, b: B.Brett) -> bool:
    """Linkes oberes Achtel eines Quadrats: im Viertel und nicht unter der Hauptdiagonale (die Diagonale eingeschlossen)."""
    return im_viertel(feld, b) and feld[0] <= feld[1]


def selbstsymmetrische(pf: F.Pflasterung, teil: str, gruppe) -> list:
    return [lg.felder for lg in pf.legungen if lg.teil == teil and ist_selbstsymmetrisch(lg.felder, gruppe)]


def lagen_zahl(pf: F.Pflasterung, teil: str) -> int:
    return len({lg.lage for lg in pf.legungen if lg.teil == teil})


# ---------------------------------------------------------------------------------------------- Regeln: welche Optionen bleiben

def behalten(pf: F.Pflasterung, regel: str, teil: str, gruppe) -> set[int]:
    """Die Optionen, die unter `regel` bleiben (Viertel und Achtel schränken immer das X-Teil ein)."""
    if regel == "lage":
        return F.nur_erste_lage(pf, teil)
    if regel == "vertreter":
        return {o for o, lg in enumerate(pf.legungen) if lg.teil != teil or ist_bahnvertreter(lg.felder, gruppe)}
    if regel in ("viertel", "achtel"):
        pruefe = im_viertel if regel == "viertel" else im_achtel
        return {o for o, lg in enumerate(pf.legungen) if lg.teil != "X" or pruefe(x_mitte(lg.felder), pf.brett)}
    raise ValueError(f"unbekannte Regel {regel}")


def bedingung_lage(pf: F.Pflasterung, teil: str, gruppe) -> bool:
    """Hinreichende Bedingung der Regel L: die Bilder der ersten Lage sind genau die Lagen auf dem Brett, alle verschieden."""
    lagen = {normiert(lg.felder) for lg in pf.legungen if lg.teil == teil}
    if not lagen:
        return False
    erste = min((lg for lg in pf.legungen if lg.teil == teil), key=lambda lg: lg.lage)
    bilder = [normiert(B.bild(g, erste.felder)) for g in gruppe]
    return len(set(bilder)) == len(gruppe) and set(bilder) == lagen


def bedingung_vertreter(pf: F.Pflasterung, teil: str, gruppe) -> bool:
    """Hinreichende Bedingung der Regel B: keine Legung des Teils ist selbstsymmetrisch (und das Teil kommt vor)."""
    return any(lg.teil == teil for lg in pf.legungen) and not selbstsymmetrische(pf, teil, gruppe)


def bedingung(pf: F.Pflasterung, regel: str, teil: str, gruppe) -> bool:
    """Die hinreichende Bedingung der Regel; für Viertel und Achtel gibt es hier keine (False)."""
    if len(gruppe) < 2:
        return False
    if regel == "lage":
        return bedingung_lage(pf, teil, gruppe)
    if regel == "vertreter":
        return bedingung_vertreter(pf, teil, gruppe)
    return False


# ------------------------------------------------------------------------------------------------------------------ Bahnen

def bild_belegung(g: B.Symmetrie, belegung) -> frozenset:
    return frozenset((teil, B.bild(g, felder)) for teil, felder in belegung)


def bahnen_zaehlen(belegungen, gruppe) -> list[frozenset]:
    """Zerlegt eine unter der Gruppe abgeschlossene Lösungsmenge in ihre Bahnen (Fehler, wenn sie nicht abgeschlossen ist).
    `belegungen` ist eine Folge; die Bahnen stehen in der Folge ihres ersten Vertreters."""
    folge = list(belegungen)
    rest = set(folge)
    out = []
    for x in folge:
        if x not in rest:
            continue
        bahn = frozenset(bild_belegung(g, x) for g in gruppe)
        if not bahn <= rest:
            raise ValueError("die Lösungsmenge ist nicht unter der Brettgruppe abgeschlossen")
        rest -= bahn
        out.append(bahn)
    return out


def treffer_je_bahn(bahnen, belegungen) -> list[int]:
    """Wie viele der übrig gebliebenen Lösungen liegen in jeder Bahn?"""
    uebrig = set(belegungen)
    return [len(bahn & uebrig) for bahn in bahnen]


@dataclass(frozen=True)
class Voll:
    """Die ungebrochene Aufgabe: alle Lösungen und ihre Bahnen."""

    knoten: int
    optionen: int
    belegungen: tuple            # in Fundfolge der Suche
    bahnen: tuple

    @property
    def loesungen(self) -> int:
        return len(self.belegungen)


def loese_voll(pf: F.Pflasterung, gruppe) -> Voll:
    ergebnis = solve(pf.problem, store_limit=None)
    belegungen = tuple(pf.belegung(s) for s in ergebnis.found)
    return Voll(ergebnis.nodes, pf.problem.n_options, belegungen, tuple(bahnen_zaehlen(belegungen, gruppe)))


@dataclass(frozen=True)
class Pruefung:
    """Eine Brechung gegen die volle Lösungsmenge."""

    optionen: int
    knoten: int
    loesungen: int
    soll: int                    # Zahl der Bahnen
    gruppe: int                  # Gruppengröße
    voll: int                    # alle Lösungen ohne Brechung
    treffer: tuple               # (Zahl der Treffer, Zahl der Bahnen mit so vielen Treffern), aufsteigend
    bedingung: bool
    belegungen: tuple            # die übrigen Lösungen

    @property
    def probe(self) -> int:
        return self.loesungen * self.gruppe

    @property
    def jede_einmal(self) -> bool:
        return self.treffer == ((1, self.soll),)

    @property
    def verfehlt(self) -> int:
        return dict(self.treffer).get(0, 0)

    @property
    def mehrfach(self) -> int:
        return sum(n for k, n in self.treffer if k > 1)


def histogramm(werte) -> tuple:
    out: dict[int, int] = {}
    for w in werte:
        out[w] = out.get(w, 0) + 1
    return tuple(sorted(out.items()))


def pruefe(pf: F.Pflasterung, gruppe, voll: Voll, regel: str, teil: str) -> Pruefung:
    """Sucht mit der Brechung vollständig und zählt, wie oft jede Bahn getroffen wird."""
    if len(gruppe) < 2:
        raise ValueError("das Brett hat keine Symmetrie außer der Identität: nichts zu brechen")
    eng = F.teilmenge(pf, behalten(pf, regel, teil, gruppe))
    ergebnis = solve(eng.problem, store_limit=None)
    belegungen = tuple(eng.belegung(s) for s in ergebnis.found)
    treffer = histogramm(treffer_je_bahn(voll.bahnen, belegungen))
    return Pruefung(eng.problem.n_options, ergebnis.nodes, ergebnis.solutions, len(voll.bahnen), len(gruppe), voll.loesungen,
                    treffer, bedingung(pf, regel, teil, gruppe), belegungen)


def gitter(b: B.Brett, belegung) -> str:
    """Eine Belegung als Text, Zeilen mit „/“ getrennt: Teilbuchstabe je Feld, Punkt = Loch oder frei."""
    zeilen = [["."] * b.cols for _ in range(b.rows)]
    for teil, felder in belegung:
        for r, c in felder:
            zeilen[r][c] = teil
    return "/".join("".join(z) for z in zeilen)


def beispiel_bahn(b: B.Brett, gruppe, voll: Voll, belegungen) -> tuple:
    """Eine Bahn zum Zeigen: die erste, die nicht genau einmal getroffen wird, sonst die erste. Gibt je Symmetrie
    (Bild als Gittertext, bleibt übrig) in der Folge der Gruppe, ausgehend vom ersten Mitglied nach Gittertext."""
    treffer = treffer_je_bahn(voll.bahnen, belegungen)
    wahl = next((i for i, t in enumerate(treffer) if t != 1), 0)
    start = min(voll.bahnen[wahl], key=lambda x: gitter(b, x))
    uebrig = set(belegungen)
    out = []
    for g in gruppe:
        x = bild_belegung(g, start)
        out.append((gitter(b, x), x in uebrig))
    return tuple(out)
