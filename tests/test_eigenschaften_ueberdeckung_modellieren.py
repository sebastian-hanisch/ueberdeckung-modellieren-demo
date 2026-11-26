"""Eigenschaften, die für jede Eingabe gelten müssen (metamorph, feste Zufalls-Seeds)."""

import pytest

import xmd_brechen as S
import xmd_brett as B
import xmd_formen as F
import xmd_modelle as M
import xmd_streichen as R
import xmd_zufall as Z
from xmd_core import Problem, solve
from xmd_instanzen import shuffled_options
from xmd_rng import SplitMix64


def spiegeln(pf: F.Pflasterung):
    """Dasselbe Brett links-rechts gespiegelt, mit denselben Teilen."""
    b = pf.brett
    neu = B.brett(b.rows, b.cols, [(r, b.cols - 1 - c) for r, c in b.loecher])
    teile = {t: Z.FORMEN[t] for t in pf.teile}
    return F.pflasterung(neu, teile)


def test_spiegeln_des_bretts_aendert_die_loesungszahl_nicht():
    folge = Z.aufgaben(seed=21)
    for _ in range(25):
        pf, _, voll = next(folge)
        assert solve(spiegeln(pf).problem).solutions == voll.loesungen


def test_optionsfolge_aendert_weder_behaltene_menge_der_vorausschau_noch_loesungen():
    pf = M.pflaster_modell("3x20", v_fest=True)
    behalten, _, _ = R.vorausschau(pf.problem)
    erwartet = {frozenset(pf.problem.options[o]) for o in behalten}
    rng = SplitMix64(3)
    for _ in range(3):
        gemischt = shuffled_options(pf.problem, rng)
        b2, _, _ = R.vorausschau(gemischt)
        assert {frozenset(gemischt.options[o]) for o in b2} == erwartet


def test_streichen_loesungsfreier_optionen_kann_die_knoten_in_beide_richtungen_aendern():
    """3×20, V fest: die Geometrie spart Knoten, die Vorausschau braucht bei weniger Optionen mehr."""
    pf = M.pflaster_modell("3x20", v_fest=True)
    knoten, optionen, mengen = {}, {}, []
    for regel in ("keine", "geometrisch", "voraus"):
        g = R.streiche(pf, regel, 5)
        r = solve(g.pflaster.problem, store_limit=None)
        knoten[regel], optionen[regel] = r.nodes, g.pflaster.problem.n_options
        mengen.append({g.pflaster.belegung(s) for s in r.found})
    assert mengen[0] == mengen[1] == mengen[2]
    assert optionen["voraus"] < optionen["keine"] and knoten["voraus"] > knoten["keine"]
    assert knoten["geometrisch"] < knoten["keine"]


@pytest.mark.parametrize("n", range(4, 11))
def test_sekundaeres_item_mit_nur_einer_option_darf_entfallen(n):
    voll = solve(M.damen_modell(n, "sekundaer"), store_limit=None)
    ohne = solve(M.damen_modell(n, "ohne_ecken"), store_limit=None)
    assert (voll.nodes, voll.found) == (ohne.nodes, ohne.found)


def test_sekundaer_machen_verliert_keine_loesung():
    folge = Z.aufgaben(seed=8)
    for _ in range(20):
        pf, _, voll = next(folge)
        p = pf.problem
        teile = [i for i in range(p.n_items) if i >= len(pf.brett.felder)]
        sek = M.mache_sekundaer(p, teile[:1])
        alte = set(solve(p, store_limit=None).found)
        neue = set(solve(sek, store_limit=None).found)
        assert alte <= neue


def test_bahntreffer_summieren_sich_zur_loesungszahl_und_bahngroesse_teilt_die_gruppe():
    folge = Z.aufgaben(seed=31)
    for _ in range(20):
        pf, gruppe, voll = next(folge)
        assert sum(len(b) for b in voll.bahnen) == voll.loesungen
        assert all(len(gruppe) % len(b) == 0 for b in voll.bahnen)
        for teil in pf.teile:
            if not any(lg.teil == teil for lg in pf.legungen):
                continue
            p = S.pruefe(pf, gruppe, voll, "vertreter", teil)
            assert sum(k * v for k, v in p.treffer) == p.loesungen
            assert p.verfehlt == 0                      # je Bahn bleibt mindestens ein Vertreter


def test_gleicher_zufalls_seed_gibt_dieselben_aufgaben():
    a, b = Z.aufgaben(seed=99), Z.aufgaben(seed=99)
    for _ in range(5):
        assert next(a)[0].problem == next(b)[0].problem


def test_umnummerierte_items_aendern_die_loesungsmenge_nicht():
    pf = M.pflaster_modell("2x4")
    p = pf.problem
    ordnung = list(range(p.n_items))
    SplitMix64(4).shuffle(ordnung)
    neu = {alt: k for k, alt in enumerate(ordnung)}
    q = Problem(tuple(p.items[i] for i in ordnung), p.n_primary, tuple(tuple(sorted(neu[i] for i in o)) for o in p.options))
    assert {frozenset(s) for s in solve(q, store_limit=None).found} == {frozenset(s) for s in solve(p, store_limit=None).found}
