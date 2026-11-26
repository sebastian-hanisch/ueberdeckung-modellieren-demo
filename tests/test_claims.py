"""Jede Zahl der README: aus den gerechneten Werten wird der Satz bzw. die Tabellenzeile gebildet und in der README gesucht.

Live gerechnet wird, was in Sekunden geht; die großen Läufe (4×15 bis 6×10, 5×12, die beiden Läufe bis zum Budget und die
Gegenprobe mit 600 Aufgaben) kommen aus xmd_messungen.json, das tools/xmd_make_messungen.py --check neu berechnet."""

import math
from functools import lru_cache
from pathlib import Path

import pytest

import xmd_brechen as S
import xmd_brett as B
import xmd_evaluation as E
import xmd_laeufe as L
import xmd_modelle as M
import xmd_streichen as R
import xmd_zufall as Z
from xmd_core import solve

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
MESS = E.lade_messungen()
f = E.fmt_int
PENTO_BRETTER = ("3x20", "4x15", "5x12", "8x8m")
BRETTNAME = {"3x20": "3×20", "4x15": "4×15", "5x12": "5×12", "6x10": "6×10", "8x8m": "8×8 ohne Mitte"}


def drin(text):
    assert text in README, text


@lru_cache(maxsize=None)
def damen(n, art):
    return E.damen_werte(n, art)


def quote(a, b, stellen=2):
    return E.fmt_dec(a / b, stellen)


# ------------------------------------------------------------------------------------------------ Eingefrorene Werte stimmen

@pytest.mark.parametrize("key", ["2x3", "3x20"])
def test_streichwerte_live_gleich_eingefroren(key):
    assert L.streich_werte(key) == MESS["streichen"][key]


def test_drei_wahlen_3x20_live_gleich_eingefroren():
    assert L.drei_wahlen("3x20") == MESS["drei_wahlen"]["3x20"]


@pytest.mark.parametrize("key", ["2x4", "3x20"])
def test_brechungen_live_gleich_eingefroren(key):
    assert L.brech_werte(key) == MESS["brechen"][key]


def test_brechungen_8x8_live_gleich_eingefroren_fuer_ausgewaehlte_teile():
    pf = L.brech_basis("8x8m")
    gruppe = B.brettgruppe(pf.brett)
    voll = S.loese_voll(pf, gruppe)
    gespeichert = MESS["brechen"]["8x8m"]
    grund = L.grundwerte(pf, gruppe, voll)
    assert all(gespeichert[k] == v for k, v in grund.items())
    for regel, teil in (("lage", "V"), ("vertreter", "P"), ("vertreter", "N"), ("lage", "F")):
        assert L.eintrag(pf, gruppe, voll, S.pruefe(pf, gruppe, voll, regel, teil)) == gespeichert["teile"][teil][regel]
    for regel in ("viertel", "achtel"):
        assert L.eintrag(pf, gruppe, voll, S.pruefe(pf, gruppe, voll, regel, "X")) == gespeichert["x_regeln"][regel]


def test_bruecke_ohne_abgebrochene_laeufe_live():
    for zeile in MESS["bruecke"]:
        pf = L.pento_3x20(zeile["v_fest"], zeile["gestrichen"])
        assert pf.problem.n_options == zeile["optionen"]
        menge = L.loesungsmenge(pf, solve(pf.problem, store_limit=None))
        for modell in L.BRUECKE_MODELLE:
            x = zeile[modell]
            if x["abgebrochen"]:
                assert x["knoten"] == L.BRUECKE_BUDGET
                continue
            r = solve(L.sekundaer_modell(pf, modell), store_limit=None)
            assert (r.nodes, r.solutions) == (x["knoten"], x["loesungen"])
            assert x["menge_gleich"] and L.loesungsmenge(pf, r) == menge


def test_quellenwerte_live():
    for (v_fest, gestrichen, modell, soll), eintrag in zip(L.QUELLE_WERTE, MESS["quelle"]):
        assert L.knoten_wie_quelle(v_fest, gestrichen, modell) == soll == eintrag["knoten_mit_wurzel"]
        drin(f(soll))


def test_gegenprobe_die_ersten_aufgaben_live():
    z = Z.lauf(40)
    assert z["aufgaben"] == 40 and z["vertreter_mit_richtig"] == z["vertreter_mit"] and z["lage_mit_richtig"] == z["lage_mit"]
    gp = MESS["gegenprobe"]
    assert gp["aufgaben"] == 600 and Z.SEED == 20261125
    drin(f"in {f(gp['vertreter_mit_richtig'])} von {f(gp['vertreter_mit'])} Fällen richtig (jede Bahn genau einmal), die "
         f"erste-Lage-Regel in {f(gp['lage_mit_richtig'])} von {f(gp['lage_mit'])}")
    drin(f"in {f(gp['vertreter_ohne_anzahl'])} von {f(gp['vertreter_ohne'])} (Vertreter) bzw. "
         f"{f(gp['lage_ohne_anzahl'])} von {f(gp['lage_ohne'])} (erste Lage)")
    drin("600 lösbare Aufgaben")
    drin("Zufalls-Seed 20261125")


# ------------------------------------------------------------------------------------------------ Kurz gesagt und Modell

def test_kurz_gesagt():
    s = MESS["streichen"]["3x20"]["regeln"]
    drin(f"von {f(s['keine']['knoten'])} auf {f(s['geometrisch']['knoten'])} ({E.fmt_dec(s['keine']['knoten'] / s['geometrisch']['knoten'], 0)}-fach)")
    w = MESS["drei_wahlen"]["3x20"]
    assert quote(w["keine"]["fest"], w["geometrisch"]["fest"]) == "1,40"
    assert quote(w["keine"]["nur_felder"], w["geometrisch"]["nur_felder"]) == "1,40"
    drin("Mit fester Item-Folge ist es nur das 1,40-Fache, beim Verzweigen nur über Felder ebenso")
    verhaeltnisse = [MESS["streichen"][k]["regeln"]["keine"]["knoten"] / MESS["streichen"][k]["regeln"]["geometrisch"]["knoten"]
                     for k in ("4x15", "5x12", "6x10")]
    drin(f"das {E.fmt_dec(min(verhaeltnisse))}- bis {E.fmt_dec(max(verhaeltnisse))}-Fache")
    drin(f"({f(s['voraus']['knoten'])} Knoten)")
    v = MESS["brechen"]["8x8m"]
    drin(f"({v['teile']['V']['lage']['loesungen']} statt {v['bahnen']} Lösungen)")


# ------------------------------------------------------------------------------------------------ A: Modellgrößen

def test_a_modellgroessen():
    g = {name: (p, s, o) for name, p, s, o in E.modellgroessen()}
    assert g["8 Damen"] == (16, 30, 64) and g["Sudoku, leer"] == (324, 0, 729) and g["Domino 8×8"] == (64, 0, 112)
    drin("| 8 Damen | 16 (Reihen, Spalten) | 30 (Diagonalen) | 64 |")
    drin("| Sudoku, leer | 324 | 0 | 729 |")
    drin("| Domino 8×8 | 64 | 0 | 112 |")
    rechtecke = ("3x20", "4x15", "5x12", "6x10")
    alle = [g[f"Pentomino {BRETTNAME[k]}, alle Lagen"][2] for k in rechtecke]
    fest = [g[f"Pentomino {BRETTNAME[k]}, V in einer Lage"][2] for k in rechtecke]
    drin("| " + " / ".join(f(x) for x in alle) + " |")
    drin("| dieselben, V in einer Lage | 72 | 0 | " + " / ".join(f(x) for x in fest) + " |")
    assert g["Pentomino 8×8 ohne die Mitte, alle Lagen"] == (72, 0, 1568)
    drin("| Pentomino 8×8 ohne Mitte | 72 | 0 | 1 568 |")


# ------------------------------------------------------------------------------------------------ B: n Damen

@pytest.mark.parametrize("n", [4, 6, 8, 10])
def test_b_damen_tabellenzeile(n):
    sek, fuell, prim, ohne = (damen(n, a) for a in ("sekundaer", "fuell", "primaer", "ohne"))
    rest = "nicht gerechnet" if ohne.knoten is None else f"{f(ohne.knoten)} / {f(ohne.loesungen)}"
    drin(f"| {n} | {f(sek.knoten)} | {f(fuell.knoten)} ({f(fuell.damen_knoten)}) | {prim.knoten} Knoten, {prim.loesungen} "
         f"Lösungen | {rest} |")


def test_b_alle_n():
    verhaeltnisse = []
    for n in range(4, 11):
        sek, fuell, prim = (damen(n, a) for a in ("sekundaer", "fuell", "primaer"))
        assert (prim.loesungen, prim.knoten) == (0, 1)
        assert fuell.stellungen == sek.stellungen and fuell.gueltig and sek.gueltig
        assert fuell.knoten > sek.knoten and fuell.damen_knoten > sek.knoten
        verhaeltnisse.append(fuell.knoten / sek.knoten)
        voll = solve(M.damen_modell(n, "sekundaer"), store_limit=None)
        ecken = solve(M.damen_modell(n, "ohne_ecken"), store_limit=None)
        assert (voll.nodes, voll.found) == (ecken.nodes, ecken.found)
    drin(f"das {E.fmt_dec(min(verhaeltnisse))}- bis {E.fmt_dec(max(verhaeltnisse))}-Fache an Knoten")
    drin(f"(4 Damen: {damen(4, 'fuell').knoten} statt {damen(4, 'sekundaer').knoten})")
    optionen = [(damen(n, "fuell").optionen, damen(n, "sekundaer").optionen) for n in (4, 10)]
    drin(f"{optionen[0][0]} (n = 4) bis {optionen[1][0]} (n = 10) statt {optionen[0][1]} bis {optionen[1][1]} Optionen")
    for n in range(4, 9):
        assert damen(n, "ohne").loesungen == math.factorial(n)


# ------------------------------------------------------------------------------------------------ C: Brücke

def test_c_bruecke_tabelle():
    namen = {(False, False): "alle Lagen von V", (False, True): "alle Lagen von V, geometrisch gestrichen",
             (True, False): "V in einer Lage", (True, True): "V in einer Lage, geometrisch gestrichen"}
    for z in MESS["bruecke"]:
        zellen = [namen[(z["v_fest"], z["gestrichen"])], f(z["optionen"])]
        for modell in L.BRUECKE_MODELLE:
            x = z[modell]
            zellen.append(f"über {f(x['knoten'])} (abgebrochen)" if x["abgebrochen"] else f(x["knoten"]))
        drin("| " + " | ".join(zellen) + " |")
    voll, gestrichen = MESS["bruecke"][0]["alle_primaer"]["knoten"], MESS["bruecke"][1]["alle_primaer"]["knoten"]
    drin(f"von {f(voll)} auf {f(gestrichen)} Knoten ({quote(voll, gestrichen)}-fach)")
    frei, fest = MESS["bruecke"][1], MESS["bruecke"][3]
    assert fest["felder_sekundaer"]["knoten"] < fest["teile_sekundaer"]["knoten"]
    assert frei["felder_sekundaer"]["knoten"] > frei["teile_sekundaer"]["knoten"]
    drin(f"({f(fest['felder_sekundaer']['knoten'])} gegen {f(fest['teile_sekundaer']['knoten'])}), nicht mit allen Lagen "
         f"({f(frei['felder_sekundaer']['knoten'])} gegen {f(frei['teile_sekundaer']['knoten'])})")


# ------------------------------------------------------------------------------------------------ D: Streichen

@pytest.mark.parametrize("key", ["3x20", "4x15", "5x12", "6x10"])
def test_d_streichtabelle(key):
    s = MESS["streichen"][key]
    zellen = [BRETTNAME[key]] + [f"{f(s['regeln'][r]['optionen'])} / {f(s['regeln'][r]['knoten'])}" for r in R.REGELN]
    zellen.append(f"{s['nur_geometrisch']} / {s['nur_voraus']}")
    drin("| " + " | ".join(zellen) + " |")
    assert all(x["menge_gleich"] for x in s["regeln"].values())


@pytest.mark.parametrize("key", ["3x20", "4x15", "5x12", "6x10"])
def test_d_gestrichene_optionsmengen_live_und_vorausschau_umfasst_geometrie(key):
    basis = L.streich_basis(key)
    geo, vor = R.streiche(basis, "geometrisch", 5), R.streiche(basis, "voraus", 5)
    s = MESS["streichen"][key]
    assert geo.pflaster.problem.n_options == s["regeln"]["geometrisch"]["optionen"]
    assert vor.pflaster.problem.n_options == s["regeln"]["voraus"]["optionen"]
    if key in ("5x12", "6x10"):
        assert vor.behalten <= geo.behalten


def test_d_saetze():
    s = MESS["streichen"]["3x20"]["regeln"]
    weg = s["keine"]["optionen"] - s["voraus"]["optionen"]
    mehr = round(100 * (s["voraus"]["knoten"] / s["keine"]["knoten"] - 1))
    drin(f"**3×20: {weg} Optionen weniger, {mehr} % mehr Knoten**")
    h = MESS["streichen"]["2x3"]["regeln"]
    basis = L.streich_basis("2x3")
    geo, vor = R.streiche(basis, "geometrisch", 3), R.streiche(basis, "voraus", 3)
    assert basis.problem.n_options == 8 and len(geo.geometrisch) == 4 and geo.behalten == vor.behalten
    assert all(sorted(len(g) for g in R.abgeschnitten(basis.legungen[o].felder, basis.brett, 3)) == [1, 2] for o in geo.geometrisch)
    assert (h["keine"]["knoten"], h["geometrisch"]["knoten"], h["keine"]["loesungen"]) == (5, 4, 2)
    drin("Die Geometrie streicht 4 der 8 Legungen (jede schneidet Gebiete mit 1 und 2 Feldern ab), die Vorausschau dieselben 4; "
         "Knoten 5 → 4, 2 Lösungen.")


def test_d_drei_wahlen():
    namen = {"kleinste": "kürzeste Liste über alle Items", "fest": "feste Item-Folge", "nur_felder": "kürzeste Liste nur über Felder"}
    for key in ("3x20", "4x15"):
        w = MESS["drei_wahlen"][key]
        for wahl, name in namen.items():
            ohne, mit = w["keine"][wahl], w["geometrisch"][wahl]
            drin(f"| {BRETTNAME[key]}, {name} | {f(ohne)} | {f(mit)} | {quote(ohne, mit)} |")
    mehr = [(k, r, wahl) for k in ("3x20", "4x15") for r in R.REGELN[1:] for wahl in L.WAHLEN
            if MESS["drei_wahlen"][k][r][wahl] > MESS["drei_wahlen"][k]["keine"][wahl]]
    assert sorted(mehr) == sorted([("3x20", "voraus", "kleinste"), ("3x20", "voraus", "nur_felder"),
                                   ("4x15", "voraus", "nur_felder"), ("4x15", "beide", "nur_felder")])
    drin("18 Fälle; in 4 davon")
    for key, regel, wahl in mehr + [("3x20", "voraus", "fest")]:
        w = MESS["drei_wahlen"][key]
        drin(f"{f(w[regel][wahl])} statt {f(w['keine'][wahl])}")
    assert MESS["drei_wahlen"]["3x20"]["voraus"]["fest"] < MESS["drei_wahlen"]["3x20"]["keine"]["fest"]


# ------------------------------------------------------------------------------------------------ E: Symmetrie

def test_e_volle_loesungsmengen():
    soll = {"3x20": (8, 2, 4), "4x15": (1472, 368, 4), "5x12": (4040, 1010, 4), "8x8m": (520, 65, 8)}
    for key, (loesungen, bahnen, groesse) in soll.items():
        w = MESS["brechen"][key]
        assert (w["loesungen"], w["bahnen"], w["bahngroessen"], w["gruppe"]) == (loesungen, bahnen, [groesse], groesse)
    drin("3×20: 8 Lösungen in 2 Bahnen, 4×15: 1 472 in 368, 5×12: 4 040 in 1 010, 8×8 ohne Mitte: 520 in 65")


def _klasse(w, x):
    hist = {k: v for k, v in x["treffer"]}
    if hist == {1: w["bahnen"]}:
        return "richtig"
    verloren, doppelt = hist.get(0, 0), sum(v for k, v in hist.items() if k > 1)
    if verloren and doppelt:
        return "beides"
    return "doppelt" if doppelt else "verloren"


def _einordnung(key):
    w = MESS["brechen"][key]
    out = {"richtig": [], "doppelt": [], "verloren": [], "beides": []}
    for teil, d in w["teile"].items():
        out[_klasse(w, d["lage"])].append((teil, d["lage"]["loesungen"], d["lage"]["bedingung"]))
    return out


@pytest.mark.parametrize("key", PENTO_BRETTER)
def test_e_tabelle_erste_lage(key):
    w = MESS["brechen"][key]
    e = _einordnung(key)

    def spalte(liste):
        return ", ".join(f"{t} {f(n)}" for t, n, _ in liste) or "–"

    richtig = ", ".join(t for t, _, b in e["richtig"] if b)
    ohne = [t for t, _, b in e["richtig"] if not b]
    if ohne:
        richtig += "; " + ", ".join(f"{t} (ohne Begründung)" for t in ohne)
    drin(f"| {BRETTNAME[key]} ({f(w['bahnen'])}) | {richtig} | {spalte(e['doppelt'])} | {spalte(e['verloren'])} | "
         f"{spalte(e['beides'])} |")


def test_e_zaehlungen_erste_lage():
    alle = [(k, t, d) for k in PENTO_BRETTER for t, d in MESS["brechen"][k]["teile"].items()]
    assert len(alle) == 48
    richtig = [(k, t) for k, t, d in alle if _klasse(MESS["brechen"][k], d["lage"]) == "richtig"]
    begruendet = [(k, t) for k, t, d in alle if d["lage"]["bedingung"]]
    assert len(richtig) == 15 and len(begruendet) == 14 and set(begruendet) <= set(richtig)
    assert set(richtig) - set(begruendet) == {("3x20", "P")}
    assert sum(_klasse(MESS["brechen"][k], d["lage"]) == "beides" for k, t, d in alle) == 7
    drin("Von 48 Kombinationen (12 Teile, 4 Bretter) sind 15 richtig; 14 davon erfüllen die Bedingung")
    p = MESS["brechen"]["3x20"]["teile"]["P"]
    assert p["lagen"] == 8 and p["lage"]["treffer"] == [[1, 2]]
    drin("(8 Lagen bei 4 Symmetrien)")
    drin(f"liefert dieselbe Regel {MESS['brechen']['4x15']['teile']['P']['lage']['loesungen']} statt 368")
    u = MESS["brechen"]["5x12"]["teile"]["U"]["lage"]
    assert u["treffer"] == [[0, 485], [2, 525]]
    drin("U auf dem 5×12 zählt 1 050 statt 1 010, verliert dabei aber 485 Bahnen und zählt 525 doppelt")
    drin("In 7 der 48 Fälle fehlen Bahnen")
    u4 = MESS["brechen"]["4x15"]["teile"]["U"]["lage"]
    assert u4["treffer"] == [[0, 217], [2, 151]] and u4["loesungen"] == 302
    drin("302 statt 368 Lösungen: 217 Bahnen verloren und 151 doppelt")
    v = MESS["brechen"]["8x8m"]
    assert v["teile"]["V"]["lagen"] == 4 and v["teile"]["V"]["lage"]["treffer"] == [[2, 65]]
    drin("(130 statt 65): 8 Symmetrien, aber V hat nur 4 Lagen")


def test_e_x_viertel_und_achtel():
    teile = []
    for key in PENTO_BRETTER:
        w = MESS["brechen"][key]
        x = w["x_regeln"]["viertel"]
        teile.append((key, x["loesungen"], w["bahnen"]))
        assert dict(x["treffer"]).get(0, 0) == 0
    a = MESS["brechen"]["8x8m"]["x_regeln"]["achtel"]
    assert dict(a["treffer"]).get(0, 0) == 0
    drin(f"3×20: {teile[0][1]} statt {teile[0][2]}; 4×15: {teile[1][1]} statt {teile[1][2]}; 5×12: {f(teile[2][1])} statt "
         f"{f(teile[2][2])}; 8×8 ohne Mitte: {teile[3][1]} statt {teile[3][2]}, im Achtel (mit Diagonale) {a['loesungen']} statt 65")
    drin("In allen fünf Fällen geht keine Bahn verloren")


def test_e_vertreter_regel():
    alle = [(k, t, d) for k in PENTO_BRETTER for t, d in MESS["brechen"][k]["teile"].items()]
    ohne = [(k, t, d) for k, t, d in alle if d["selbstsymmetrisch"] == 0]
    mit = [(k, t, d) for k, t, d in alle if d["selbstsymmetrisch"]]
    assert len(ohne) == 33 and len(mit) == 15
    assert all(_klasse(MESS["brechen"][k], d["vertreter"]) == "richtig" and d["vertreter"]["bedingung"] for k, t, d in ohne)
    klassen = [(_klasse(MESS["brechen"][k], d["vertreter"]), k, t) for k, t, d in mit]
    assert sum(c == "doppelt" for c, _, _ in klassen) == 13
    assert {(k, t) for c, k, t in klassen if c == "richtig"} == {("3x20", "I"), ("3x20", "T")}
    assert all(dict(d["vertreter"]["treffer"]).get(0, 0) == 0 for _, _, d in alle)
    drin("Von den 48 Kombinationen haben 33 keine selbstsymmetrische Legung")
    drin("Von den übrigen 15 zählt die Regel in 13 zu viel und in 2 richtig (I und T am 3×20)")


# ------------------------------------------------------------------------------------------------ F: welches Teil

def test_f_v_in_einer_lage():
    for key, soll in (("3x20", "1/1,49"), ("4x15", "1/2,22"), ("5x12", "1/2,59")):
        w = MESS["brechen"][key]
        v = w["teile"]["V"]["lage"]
        assert v["loesungen"] * 4 == w["loesungen"] and f"1/{quote(w['knoten'], v['knoten'])}" == soll
        assert v["knoten"] == MESS["streichen"][key]["regeln"]["keine"]["knoten"]
        drin(soll)
        drin(f"({BRETTNAME[key]}: {f(w['knoten'])} → {f(v['knoten'])})")


@pytest.mark.parametrize("key", PENTO_BRETTER)
def test_f_tabelle_und_rang_von_v(key):
    w = MESS["brechen"][key]
    je = {t: w["teile"][t]["vertreter"]["knoten"] for t in L.richtige_teile(w)}
    folge = sorted(je, key=je.get)
    billig, teuer = folge[0], folge[-1]
    name = "8×8 ohne Mitte (8 Symmetrien)" if key == "8x8m" else BRETTNAME[key]
    drin(f"| {name} | {f(je[billig])} ({billig}) | {f(je[teuer])} ({teuer}) | 1/{quote(w['knoten'], je[teuer])} bis "
         f"1/{quote(w['knoten'], je[billig])} |")
    assert w["knoten"] / je[billig] < w["gruppe"] + 0.01
    if key in ("4x15", "5x12"):
        assert teuer == "V"
    if key == "3x20":
        assert folge[-2] == "V"
    if key == "8x8m":
        assert "V" not in je and len(je) == 9


def test_f_die_knoten_sinken_in_allen_gemessenen_faellen_weniger_stark_als_die_loesungen():
    for key in PENTO_BRETTER:
        w = MESS["brechen"][key]
        for t in L.richtige_teile(w):
            x = w["teile"][t]["vertreter"]
            assert x["loesungen"] * w["gruppe"] == w["loesungen"]
            # 8x8: P erreicht 6,00 von 8; auf den Rechtecken höchstens 3,60 von 4
            assert w["knoten"] / x["knoten"] < w["gruppe"]
        for t, d in w["teile"].items():
            if d["lage"]["bedingung"]:
                assert w["knoten"] / d["lage"]["knoten"] < w["gruppe"]
    klein = MESS["brechen"]["2x4"]
    assert klein["knoten"] == 12 and klein["teile"]["T"]["vertreter"]["knoten"] == 3 and klein["gruppe"] == 4
    drin("T als Vertreter genau ein Viertel: 12 → 3 Knoten")


# ------------------------------------------------------------------------------------------------ Tests-Abschnitt

def test_readme_nennt_die_testzahl():
    import re
    m = re.search(r"^(\d+) Tests, Laufzeit", README, re.M)
    assert m, "Testzahl fehlt"
