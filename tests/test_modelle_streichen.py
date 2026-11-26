"""Einheiten: Damen-Modelle, „sekundär machen“ und die beiden Streichregeln (Handrechnung an H1, H3 und Mini-Beispielen)."""

import pytest

import xmd_brett as B
import xmd_instanzen as I
import xmd_modelle as M
import xmd_streichen as R
from xmd_core import make_problem, solve


@pytest.mark.parametrize("n", range(4, 11))
def test_sekundaeres_damenmodell_ist_das_der_quelle(n):
    eigen, quelle = M.damen_modell(n, "sekundaer"), I.queens(n).problem
    assert eigen.options == quelle.options and eigen.n_primary == quelle.n_primary == 2 * n


def test_damen_fassungen_von_hand_n4():
    sek, prim, fuell, ohne = (M.damen_modell(4, a) for a in ("sekundaer", "primaer", "fuell", "ohne"))
    assert (sek.n_primary, sek.n_items - sek.n_primary, sek.n_options) == (8, 14, 16)
    assert (prim.n_primary, prim.n_items, prim.n_options) == (22, 22, 16)       # 7 Diagonalen je Richtung
    assert fuell.n_options == 16 + 14 and all(len(o) == 1 for o in fuell.options[16:])
    assert [o[0] for o in fuell.options[16:]] == list(range(8, 22))
    assert (ohne.n_items, ohne.n_options) == (8, 16) and all(len(o) == 2 for o in ohne.options)


def test_ohne_ecken_streicht_genau_die_vier_diagonalen_mit_einer_option():
    voll, ohne = M.damen_modell(5, "sekundaer"), M.damen_modell(5, "ohne_ecken")
    assert voll.n_items - ohne.n_items == 4
    assert sum(len(o) for o in voll.options) - sum(len(o) for o in ohne.options) == 4
    assert ohne.n_primary == 10


def test_unbekannte_fassung():
    with pytest.raises(ValueError):
        M.damen_modell(4, "quer")


def test_damen_stellung_und_konflikte():
    assert M.damen_stellung(4, (1, 7, 8, 14, 20)) == ((0, 1), (1, 3), (2, 0), (3, 2))
    assert M.diagonal_konflikte(((0, 0), (1, 1), (2, 3))) == {(0, 0), (1, 1)}
    assert M.diagonal_konflikte(((0, 1), (1, 3), (2, 0), (3, 2))) == set()


def test_damen_knoten_zaehlt_nur_damenoptionen():
    gesamt, damen = M.damen_knoten(4, M.damen_modell(4, "fuell"))
    assert (gesamt, damen) == (41, 20)
    assert M.damen_knoten(4, M.damen_modell(4, "sekundaer")) == (16, 16)


def test_mache_sekundaer_von_hand():
    p = make_problem(("a", "b", "c"), (), (("a", "b"), ("c", "b"), ("a",)))
    q = M.mache_sekundaer(p, [1])
    assert q.items == ("a", "c", "b") and q.n_primary == 2
    assert q.options == ((0, 2), (1, 2), (0,))
    with pytest.raises(ValueError):
        M.mache_sekundaer(p, [0, 1])                    # eine Option hätte kein primäres Item mehr


def test_sudoku_leer_hat_324_items_und_729_optionen():
    p = M.sudoku_leer()
    assert (p.n_primary, p.n_items, p.n_options) == (324, 324, 729)
    assert all(len(o) == 4 for o in p.options)
    assert all(sum(i in o for o in p.options) == 9 for i in range(324))


# --------------------------------------------------------------------------------------------------------------- Streichen

def test_h1_geometrie_streicht_vier_legungen_die_ein_und_zwei_felder_abschneiden(h1):
    weg = set(range(8)) - R.behalten_geometrisch(h1, 3)
    assert len(weg) == 4
    for o in weg:
        assert sorted(len(g) for g in B.gebiete(h1.brett, h1.legungen[o].felder)) == [1, 2]
        assert sorted(len(g) for g in R.abgeschnitten(h1.legungen[o].felder, h1.brett, 3)) == [1, 2]
    g = R.streiche(h1, "geometrisch", 3)
    assert solve(g.pflaster.problem).nodes == 4 and solve(g.pflaster.problem).solutions == 2


def test_h1_gestrichene_kommen_in_keiner_loesung_vor(h1):
    benutzt = {o for s in solve(h1.problem, store_limit=None).found for o in s}
    g = R.streiche(h1, "geometrisch", 3)
    assert not benutzt & (set(range(8)) - g.behalten) and benutzt == set(g.behalten)


def test_vorausschau_von_hand():
    # a, b, c genau einmal. Option 0 = {a, b} lässt für c keine Option: {c, b} und {c, a} kollidieren mit ihr.
    p = make_problem(("a", "b", "c"), (), (("a", "b"), ("b", "c"), ("a", "c"), ("a",), ("b",), ("c",)))
    behalten, gruende, runden = R.vorausschau(p)
    assert behalten == {0, 1, 2, 3, 4, 5}                # mit den Einzeloptionen bleibt alles möglich
    q = make_problem(("a", "b", "c"), (), (("a", "b"), ("b", "c"), ("a", "c"), ("a",)))
    behalten, gruende, runden = R.vorausschau(q)
    # {a,b} lässt c ohne Option; danach hat b nur noch {b,c}; {a,c} lässt b ohne Option; {a} und {b,c} bleiben.
    assert behalten == {1, 3}
    assert gruende[0] == R.Grund(1, 2) and gruende[2] == R.Grund(1, 1)
    assert runden == 2


def test_vorausschau_leert_bis_zum_ende():
    # Ohne Lösung kann die Vorausschau alles streichen: a hat nur {a,b}, c nur {c,b}.
    p = make_problem(("a", "b", "c"), (), (("a", "b"), ("c", "b")))
    behalten, _, _ = R.vorausschau(p)
    assert behalten == set()
    assert solve(p).solutions == 0


def test_gruende_zeigen_ein_wirklich_leeres_item():
    pf = M.pflaster_modell("3x20", v_fest=True)
    g = R.streiche(pf, "voraus", 5)
    assert g.voraus and set(g.voraus) == set(range(pf.problem.n_options)) - g.behalten
    masken_optionen = [set(o) for o in pf.problem.options]
    lebend = set(range(pf.problem.n_options))
    for o, grund in sorted(g.voraus.items(), key=lambda x: (x[1].runde, x[0])):
        rest = [q for q in lebend if not masken_optionen[q] & masken_optionen[o]]
        assert grund.item not in masken_optionen[o]
        assert not any(grund.item in masken_optionen[q] for q in rest), o
        lebend.remove(o)


def test_streiche_beide_ist_erst_geometrisch_dann_vorausschau():
    pf = M.pflaster_modell("3x20", v_fest=True)
    geo = R.streiche(pf, "geometrisch", 5)
    nach, _, _ = R.vorausschau(geo.pflaster.problem)
    beide = R.streiche(pf, "beide", 5)
    nummern = sorted(geo.behalten)
    assert beide.behalten == frozenset(nummern[o] for o in nach)
    assert beide.geometrisch == frozenset(range(pf.problem.n_options)) - geo.behalten
    assert set(beide.voraus) == set(geo.behalten) - set(beide.behalten)


def test_keine_regel_streicht_nichts_und_unbekannte_regel():
    pf = M.pflaster_modell("2x3")
    assert R.streiche(pf, "keine", 3).behalten == frozenset(range(8))
    with pytest.raises(ValueError):
        R.streiche(pf, "magie", 3)
