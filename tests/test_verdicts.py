"""Verdikte als reine Funktionen: Arten und jede Zahl im Text an handgesetzten Werten, mit den Schwellen."""

import pytest

import xmd_evaluation as E


def test_zahlformate():
    assert E.fmt_int(12988816) == "12 988 816"
    assert E.fmt_dec(17.33012, 2) == "17,33"
    assert E.plural(1, "Lösung", "Lösungen") == "1 Lösung" and E.plural(2, "Lösung", "Lösungen") == "2 Lösungen"
    assert E.fakultaet(10) == 3628800 and E.fakultaet(1) == 1


def test_verdict_modell():
    art, text = E.verdict_modell("8 Damen", 16, 30, 64)
    assert art == "info" and "**16** primäre" in text and "**30** sekundäre" in text and "**64** Optionen" in text
    assert "keine sekundären" in E.verdict_modell("Domino", 64, 0, 112)[1]


def test_verdict_primaer_alle_fassungen():
    art, text = E.verdict_primaer(8, "sekundaer", 92, 1198, 92, 1198)
    assert art == "success" and "92 Stellungen" in text and "1 198 Knoten" in text
    art, text = E.verdict_primaer(8, "primaer", 0, 1, 92, 1198)
    assert art == "error" and "15 Diagonalen" in text and "nur 8 Damen" in text and "1 Knoten" in text
    assert E.verdict_primaer(8, "primaer", 3, 10, 92, 1198)[0] == "warning"
    art, text = E.verdict_primaer(8, "fuell", 92, 3032, 92, 1198, 2049, True)
    assert art == "warning" and "3 032" in text and "1 198" in text and "2,53" in text and "2 049" in text and "immer noch mehr" in text
    assert E.verdict_primaer(8, "fuell", 92, 3032, 92, 1198, 1000, True)[1].endswith("nicht mehr.")
    assert E.verdict_primaer(8, "fuell", 92, 1198, 92, 1198, None, True)[0] == "info"      # Schwelle: gleich viele Knoten
    assert E.verdict_primaer(8, "fuell", 92, 3032, 92, 1198, None, False)[0] == "error"
    art, text = E.verdict_primaer(4, "ohne", 24, 64, 2, 16)
    assert art == "error" and "24 = 4!" in text and "2 Damenstellungen" in text and "64 Knoten" in text
    art, text = E.verdict_primaer(10, "ohne", None, None, 724, 16447)
    assert art == "info" and "10! = 3 628 800" in text and "Ab n = 9" in text
    assert E.verdict_primaer(4, "ohne", 2, 16, 2, 16)[0] == "info"
    with pytest.raises(ValueError):
        E.verdict_primaer(4, "quer", 1, 1, 1, 1)


def _s(optionen, knoten, loesungen=2, gleich=True):
    return {"optionen": optionen, "knoten": knoten, "loesungen": loesungen, "menge_gleich": gleich}


def test_verdict_streichen_zweige_und_schwellen():
    basis = _s(1182, 21802)
    assert E.verdict_streichen("3×20", "keine", basis, basis)[0] == "info"
    assert E.verdict_streichen("3×20", "geometrisch", basis, _s(716, 1258, gleich=False))[0] == "error"
    assert "nichts" in E.verdict_streichen("3×20", "voraus", basis, _s(1182, 21802))[1]
    art, text = E.verdict_streichen("3×20", "geometrisch", basis, _s(716, 1258))
    assert art == "success" and "466 Optionen weniger" in text and "17-fach" in text and "21 802 → 1 258" in text
    art, text = E.verdict_streichen("4×15", "geometrisch", _s(1618, 380445), _s(1375, 258701))
    assert art == "info" and "nur 1,47-fach" in text
    art, text = E.verdict_streichen("3×20", "voraus", basis, _s(1003, 32605))
    assert art == "warning" and "179 Optionen weniger" in text and "32 605" in text and "50 % mehr" in text
    assert E.verdict_streichen("x", "voraus", basis, _s(1000, 21802))[0] == "info"          # gleich viele Knoten
    assert E.verdict_streichen("x", "geometrisch", _s(10, 200), _s(8, 100))[0] == "success"  # Schwelle genau 2-fach
    assert E.verdict_streichen("x", "geometrisch", _s(10, 199), _s(8, 100))[0] == "info"


def test_verdict_streichen_mit_den_drei_wahlen():
    wahlen = {"kleinste": (21802, 1258), "fest": (39046, 27808), "nur_felder": (27292, 19527)}
    text = E.verdict_streichen("3×20", "geometrisch", _s(1182, 21802), _s(716, 1258), wahlen)[1]
    assert "39 046 → 27 808 Knoten (Verhältnis 1,40)" in text and "27 292 → 19 527 (Verhältnis 1,40)" in text


def _v(loes, soll, treffer, bedingung, gruppe=4, voll=8):
    return E.verdict_brechung("3×20", "T: Lage", loes, soll, gruppe, voll, treffer, bedingung)


def test_verdict_brechung_richtig_mit_und_ohne_begruendung():
    art, text = _v(2, 2, [[1, 2]], True)
    assert art == "success" and "genau einmal" in text and "2 × 4 = 8" in text
    art, text = _v(2, 2, [[1, 2]], False)
    assert art == "warning" and "ohne Begründung" in text and "beweist die Regel nicht" in text


def test_verdict_brechung_falsch_in_allen_formen():
    art, text = _v(4, 2, [[2, 2]], False)
    assert art == "error" and "jede Bahn doppelt gezählt" in text
    assert "4-fach" in _v(8, 2, [[4, 2]], False)[1]
    art, text = _v(3, 2, [[1, 1], [2, 1]], False)
    assert art == "error" and "zu viele" in text and "1 Bahn kommt mehrfach" in text
    art, text = _v(1, 2, [[0, 1], [1, 1]], False)
    assert art == "error" and "Lösungen verloren" in text and "1 Bahn fehlt" in text
    art, text = _v(2, 2, [[0, 1], [2, 1]], False)
    assert art == "error" and "zufällig" in text and "1 Bahn fehlt" in text and "1 Bahn kommt" in text
    art, text = _v(5, 3, [[0, 1], [2, 1], [3, 1]], False)
    assert art == "error" and "beide Richtungen" in text and "2 Bahnen kommen" in text


def test_verdict_teil():
    je = {"W": 627207, "V": 868743, "L": 663217}
    art, text = E.verdict_teil("5×12", 2257139, 4, je, "V")
    assert art == "info" and "627 207 (W)" in text and "868 743 (V)" in text and "1/2,60" in text and "1/3,60" in text
    assert "nie auf 1/4" in text and "das teuerste dieser 3 Teile" in text
    assert "das billigste" in E.verdict_teil("5×12", 2257139, 4, je, "W")[1]
    assert "das 2.-billigste" in E.verdict_teil("5×12", 2257139, 4, je, "L")[1]
    # fällt die Knotenzahl stärker als die Zahl der Lösungen, entfällt „nie“
    assert "nie auf" not in E.verdict_teil("x", 100, 4, {"A": 20}, "A")[1]


def test_verdict_kern():
    art, text = E.verdict_kern(1198, 3032, 21802, 1258, 39046, 27808, 130, 65)
    assert art == "info"
    for zahl in ("3 032", "1 198", "21 802", "1 258", "39 046", "27 808", "130", "65"):
        assert zahl in text
    assert "zählt auf dem 8×8-Brett ohne Mitte richtig" in E.verdict_kern(1, 1, 1, 1, 1, 1, 65, 65)[1]
