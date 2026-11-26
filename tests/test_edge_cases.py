"""Randfälle: Brett ohne Lösung, Teil ohne Platzierung, lauter selbstsymmetrische Legungen, Gruppe der Ordnung 1, leere Listen."""

import pytest

import xmd_brechen as S
import xmd_brett as B
import xmd_evaluation as E
import xmd_formen as F
import xmd_modelle as M
import xmd_streichen as R
from xmd_core import make_problem, solve


def test_brett_ohne_loesung():
    pf = F.pflasterung(B.brett(3, 3), {"V": "XX X."}, jedes_einmal=False)
    assert solve(pf.problem).solutions == 0
    g = R.streiche(pf, "geometrisch", 3)
    assert solve(g.pflaster.problem).solutions == 0


def test_teil_ohne_platzierung():
    pf = F.pflasterung(B.brett(2, 4), {"I": "XXXXX", "V": "XX X."})
    assert not [lg for lg in pf.legungen if lg.teil == "I"]
    assert solve(pf.problem).solutions == 0
    assert F.nur_erste_lage(pf, "I") == set(range(pf.problem.n_options))
    gruppe = B.brettgruppe(pf.brett)
    assert not S.bedingung_lage(pf, "I", gruppe) and not S.bedingung_vertreter(pf, "I", gruppe)


def test_alle_legungen_selbstsymmetrisch():
    pf = F.pflasterung(B.brett(2, 2), {"Q": "XX XX"})
    gruppe = B.brettgruppe(pf.brett)
    assert len(S.selbstsymmetrische(pf, "Q", gruppe)) == 1
    voll = S.loese_voll(pf, gruppe)
    p = S.pruefe(pf, gruppe, voll, "vertreter", "Q")
    assert p.jede_einmal and not p.bedingung and p.loesungen == 1 and p.probe == 8 != p.voll


def test_streichen_leert_eine_liste():
    p = make_problem(("a", "b", "c"), (), (("a", "b"), ("c", "b")))
    behalten, _, _ = R.vorausschau(p)
    assert behalten == set() and solve(p).solutions == 0


def test_damen_ab_n_neun_ohne_diagonalen_wird_nicht_gerechnet():
    w = E.damen_werte(9, "ohne")
    assert w.knoten is None and w.loesungen is None and w.optionen == 81
    assert E.damen_werte(8, "ohne").loesungen == 40320


def test_kleinstes_n():
    w = E.damen_werte(4, "primaer")
    assert (w.loesungen, w.knoten, w.erste) == (0, 1, None) and w.gueltig


def test_leere_gruppe_von_loesungen():
    assert S.bahnen_zaehlen((), B.brettgruppe(B.brett(2, 3))) == []
    assert S.histogramm([]) == ()


def test_faktor_ohne_nenner():
    with pytest.raises(ValueError):
        E.faktor(1, 0)


def test_matrix_fenster_an_den_raendern():
    from xmd_visualization import matrix_fenster
    assert matrix_fenster(1182, 0, 6) == (0, 12)
    assert matrix_fenster(1182, 1181, 6) == (1169, 1181)
    assert matrix_fenster(1182, 100, 6) == (94, 106)
    assert matrix_fenster(8, 7, 6) == (0, 7)


def test_zeiger_nur_ab_zwei_optionen_im_modell():
    assert M.pflaster_modell("2x3").problem.n_options == 8
