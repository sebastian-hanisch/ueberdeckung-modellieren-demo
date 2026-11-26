"""Einheiten der Symmetriebrechung, von Hand an H2 (V-Triomino, T-Tetromino, Monomino im 2×4)."""

import pytest

import xmd_brechen as S
import xmd_brett as B
import xmd_formen as F
import xmd_modelle as M


@pytest.fixture(scope="module")
def h2_voll(h2):
    pf, gruppe = h2
    return S.loese_voll(pf, gruppe)


def test_h2_vier_loesungen_eine_bahn(h2_voll):
    assert h2_voll.loesungen == 4 and len(h2_voll.bahnen) == 1 and len(h2_voll.bahnen[0]) == 4


@pytest.mark.parametrize("teil,erste_lage,vertreter", [("V", 1, 1), ("T", 2, 1), ("M", 4, 1)])
def test_h2_regel_erste_lage_und_bahnvertreter(h2, h2_voll, teil, erste_lage, vertreter):
    pf, gruppe = h2
    lage = S.pruefe(pf, gruppe, h2_voll, "lage", teil)
    je = S.pruefe(pf, gruppe, h2_voll, "vertreter", teil)
    assert (lage.loesungen, je.loesungen) == (erste_lage, vertreter)
    assert je.jede_einmal and je.bedingung and je.probe == 4
    assert lage.jede_einmal == (erste_lage == 1) and lage.bedingung == (teil == "V")
    assert lage.treffer == ((erste_lage, 1),)


def test_h2_keine_selbstsymmetrische_legung_und_zwei_lagen_fuer_t(h2):
    pf, gruppe = h2
    assert all(not S.selbstsymmetrische(pf, t, gruppe) for t in "VTM")
    assert S.lagen_zahl(pf, "T") == 2 and S.lagen_zahl(pf, "V") == 4 and S.lagen_zahl(pf, "M") == 1


def test_selbstsymmetrisch_von_hand():
    gruppe = B.brettgruppe(B.brett(2, 3))
    assert S.ist_selbstsymmetrisch({(0, 0), (0, 1), (0, 2)}, gruppe)          # waagrechter Streifen: links-rechts
    assert not S.ist_selbstsymmetrisch({(0, 0), (1, 0), (0, 1)}, gruppe)
    assert S.ist_selbstsymmetrisch({(0, 1), (1, 1)}, gruppe)                  # die mittlere Spalte


def test_bahnvertreter_ist_die_kleinste_feldliste():
    gruppe = B.brettgruppe(B.brett(2, 3))
    bahn = {B.bild(g, {(0, 0), (1, 0), (0, 1)}) for g in gruppe}
    assert len(bahn) == 4
    assert [sorted(x) for x in bahn if S.ist_bahnvertreter(x, gruppe)] == [min(sorted(x) for x in bahn)]


def test_normiert_und_x_mitte():
    assert S.normiert({(3, 5), (2, 5), (2, 6)}) == ((0, 0), (0, 1), (1, 0))
    kreuz = {(1, 2), (2, 1), (2, 2), (2, 3), (3, 2)}
    assert S.x_mitte(kreuz) == (2, 2)
    with pytest.raises(ValueError):
        S.x_mitte({(0, 0), (0, 1), (0, 2)})


def test_viertel_und_achtel_mit_mittellinien():
    b = B.brett(5, 12)
    assert S.im_viertel((2, 5), b) and not S.im_viertel((3, 5), b) and not S.im_viertel((2, 6), b)
    q = B.brett(8, 8)
    assert S.im_achtel((1, 3), q) and S.im_achtel((2, 2), q) and not S.im_achtel((3, 1), q)


def test_bedingung_lage_braucht_so_viele_lagen_wie_symmetrien():
    v = M.pentomino("6x10")
    gruppe = B.brettgruppe(v.brett)
    assert S.bedingung_lage(v, "V", gruppe)                  # 4 Lagen, 4 Symmetrien: V darf in eine Lage
    assert not S.bedingung_lage(v, "I", gruppe)              # 2 Lagen
    assert not S.bedingung_lage(v, "F", gruppe)              # 8 Lagen
    quadrat = M.pentomino("8x8m")
    g8 = B.brettgruppe(quadrat.brett)
    assert not S.bedingung_lage(quadrat, "V", g8) and S.bedingung_lage(quadrat, "F", g8)


@pytest.mark.parametrize("key", ["3x20", "4x15", "5x12", "6x10"])
def test_v_in_einer_lage_ist_auf_den_vier_rechtecken_begruendet(key):
    pf = M.pentomino(key)
    assert S.bedingung_lage(pf, "V", B.brettgruppe(pf.brett))


def test_bahnen_zaehlen_verlangt_abgeschlossene_menge(h2, h2_voll):
    pf, gruppe = h2
    with pytest.raises(ValueError):
        S.bahnen_zaehlen(h2_voll.belegungen[:3], gruppe)


def test_treffer_und_histogramm():
    bahnen = [frozenset({1, 2}), frozenset({3, 4}), frozenset({5, 6})]
    assert S.treffer_je_bahn(bahnen, [1, 2, 3]) == [2, 1, 0]
    assert S.histogramm([2, 1, 0, 1]) == ((0, 1), (1, 2), (2, 1))


def test_beispiel_bahn_zeigt_die_erste_verletzte_bahn(h2, h2_voll):
    pf, gruppe = h2
    t = S.pruefe(pf, gruppe, h2_voll, "lage", "T")
    beispiel = S.beispiel_bahn(pf.brett, gruppe, h2_voll, t.belegungen)
    assert len(beispiel) == 4 and sum(bleibt for _, bleibt in beispiel) == 2
    assert all(len(text.split("/")) == 2 for text, _ in beispiel)
    assert len({text for text, _ in beispiel}) == 4


def test_gitter_von_hand():
    b = B.brett(2, 3, [(1, 2)])
    assert S.gitter(b, [("V", {(0, 0), (1, 0), (1, 1)}), ("D", {(0, 1), (0, 2)})]) == "VDD/VV."


def test_ohne_symmetrie_wird_nicht_gebrochen():
    pf = F.pflasterung(B.brett(2, 3, [(0, 0)]), {"V": "XX X.", "D": "XX"})
    gruppe = B.brettgruppe(pf.brett)
    assert len(gruppe) == 1
    voll = S.loese_voll(pf, gruppe)
    with pytest.raises(ValueError):
        S.pruefe(pf, gruppe, voll, "lage", "V")
    assert not S.bedingung(pf, "lage", "V", gruppe)


def test_viertel_und_achtel_haben_keine_bedingung():
    pf = M.pentomino("8x8m")
    gruppe = B.brettgruppe(pf.brett)
    assert not S.bedingung(pf, "viertel", "X", gruppe) and not S.bedingung(pf, "achtel", "X", gruppe)
    with pytest.raises(ValueError):
        S.behalten(pf, "drittel", "X", gruppe)
