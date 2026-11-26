"""Einheiten: Brett, Symmetrien, freie Gebiete, Platzierungen und Pflasterungen (Handrechnung an H1 und H2)."""

import pytest

import xmd_brett as B
import xmd_formen as F
import xmd_instanzen as I
import xmd_modelle as M
from xmd_core import solve


def test_felder_spaltenweise_ohne_loecher():
    assert B.brett(2, 3).felder == ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2))
    assert B.brett(2, 2, [(1, 0)]).felder == ((0, 0), (0, 1), (1, 1))


@pytest.mark.parametrize("key,felder,gruppe", [("2x3", 6, 4), ("2x4", 8, 4), ("3x20", 60, 4), ("4x15", 60, 4),
                                               ("5x12", 60, 4), ("6x10", 60, 4), ("8x8m", 60, 8)])
def test_bretter_der_demo(key, felder, gruppe):
    b = B.BRETTER[key]
    assert len(b.felder) == felder and len(B.brettgruppe(b)) == gruppe


def test_loecher_verkleinern_die_gruppe():
    # Ein Loch in der Ecke eines Quadrats lässt Identität und die Spiegelung an der Hauptdiagonale übrig.
    ecke = B.brettgruppe(B.brett(8, 8, [(0, 0)]))
    assert [g.name for g in ecke] == ["Identität", "an der Hauptdiagonale gespiegelt"]
    # Ein Loch neben der Ecke bricht alles außer der Identität.
    assert [g.name for g in B.brettgruppe(B.brett(8, 8, [(0, 1)]))] == ["Identität"]


def test_bild_von_hand():
    spiegel = B.brettgruppe(B.brett(2, 3))[2]  # links und rechts gespiegelt
    assert B.bild(spiegel, {(0, 0), (1, 0), (0, 1)}) == frozenset({(0, 2), (1, 2), (0, 1)})


def test_gebiete_von_hand():
    b = B.brett(2, 3)
    # Triomino auf (0,0), (1,0), (1,1): frei bleiben (0,1), (0,2), (1,2), alle verbunden.
    assert [len(g) for g in B.gebiete(b, {(0, 0), (1, 0), (1, 1)})] == [3]
    # Triomino auf (0,0), (0,1), (1,1): frei bleibt links (1,0) allein, rechts die zwei Felder der Spalte 3.
    assert sorted(len(g) for g in B.gebiete(b, {(0, 0), (0, 1), (1, 1)})) == [1, 2]
    assert B.gebiete(b, b.felder) == []


def test_platzierungen_h1_sind_acht():
    legungen = F.platzierungen("XX X.", B.brett(2, 3), "V")
    assert len(legungen) == 8                       # je 4 in den zwei 2×2-Fenstern
    assert {lg.lage for lg in legungen} == {0, 1, 2, 3}


def test_h1_listenlaengen_und_loesungen(h1):
    problem = h1.problem
    assert problem.n_items == 6 and problem.n_primary == 6 and problem.n_options == 8
    assert [sum(i in o for o in problem.options) for i in range(6)] == [3, 3, 6, 6, 3, 3]
    ergebnis = solve(problem, store_limit=None)
    assert ergebnis.solutions == 2 and ergebnis.nodes == 5


def test_platzierung_auf_loechern_faellt_weg():
    b = B.brett(2, 3, [(0, 0)])
    assert all((0, 0) not in lg.felder for lg in F.platzierungen("XX X.", b))
    assert len(F.platzierungen("XX X.", b)) == 8 - 3


@pytest.mark.parametrize("rows,fix", [(3, False), (3, True), (4, True), (5, False), (6, True)])
def test_pflasterung_stimmt_mit_dem_aufgabenbauer_der_quelle_ueberein(rows, fix):
    """Ohne Löcher müssen Items und Optionen genau die des Bauers aus xmd_instanzen sein (gleiche Reihenfolge)."""
    eigen = M.pentomino(f"{rows}x{60 // rows}", v_fest=fix).problem
    quelle = I.pentomino(rows, 60 // rows, fix_v=fix).problem
    assert eigen.options == quelle.options and eigen.n_primary == quelle.n_primary == 72


def test_zeilenweise_nummerierung_wie_in_der_quelle():
    eigen = F.zellenfolge_zeilenweise(M.pentomino("3x20", v_fest=True)).problem
    quelle = I.pentomino(3, 20, fix_v=True, numbering="rows").problem
    assert eigen.options == quelle.options


def test_nur_erste_lage_und_teilmenge(h2):
    pf, _ = h2
    behalten = F.nur_erste_lage(pf, "T")
    assert all(pf.legungen[o].lage == 0 for o in behalten if pf.legungen[o].teil == "T")
    eng = F.teilmenge(pf, behalten)
    assert eng.problem.n_options == len(behalten) and len(eng.legungen) == len(behalten)
    assert solve(eng.problem).solutions == 2


def test_belegung_haengt_nicht_an_nummern(h2):
    pf, _ = h2
    loesung = solve(pf.problem, store_limit=1).found[0]
    belegung = pf.belegung(loesung)
    assert {teil for teil, _ in belegung} == {"M", "T", "V"}
    assert sorted(f for _, felder in belegung for f in felder) == sorted(pf.brett.felder)
