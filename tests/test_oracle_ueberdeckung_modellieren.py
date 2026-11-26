"""Orakel: unabhängige Rechenwege zu den Modellen, zum Streichen und zur Symmetriebrechung.

* Alle Teilmengen bzw. das Kreuzprodukt der Legungen gegen die Suche (kleine Aufgaben).
* Ein eigener, mengenbasierter Löser (ohne Bitmasken) für Lösungsmengen.
* Drehen und Spiegeln ganzer Bilder (xmd_symmetrie, auf Gittern) gegen die Bahnenzählung auf Legungen.
* Bekannte Zahlen: n Damen (OEIS A000170), Pentomino 3×20 mit 8 Pflasterungen in 2 Bahnen, n! Turmstellungen."""

import itertools
import math

import pytest

import xmd_brechen as S
import xmd_brett as B
import xmd_formen as F
import xmd_modelle as M
import xmd_streichen as R
import xmd_symmetrie as Bilder
import xmd_zufall as Z
from xmd_core import Problem, solve

A000170 = {4: 2, 5: 10, 6: 4, 7: 40, 8: 92, 9: 352, 10: 724}


def mengen_loeser(problem: Problem) -> set:
    """Eigener Löser auf Mengen: immer das kleinste offene primäre Item; Lösungen als Mengen von Options-Nummern."""
    optionen = [frozenset(o) for o in problem.options]
    primaer = frozenset(range(problem.n_primary))
    gefunden = set()

    def weiter(belegt, gewaehlt):
        offen = primaer - belegt
        if not offen:
            gefunden.add(frozenset(gewaehlt))
            return
        item = min(offen)
        for k, o in enumerate(optionen):
            if item in o and not o & belegt:
                weiter(belegt | o, gewaehlt + [k])

    weiter(frozenset(), [])
    return gefunden


def alle_teilmengen(problem: Problem) -> set:
    out = set()
    for maske in range(1 << problem.n_options):
        wahl = [o for o in range(problem.n_options) if maske >> o & 1]
        zahl = [0] * problem.n_items
        for o in wahl:
            for i in problem.options[o]:
                zahl[i] += 1
        if all(z == 1 for z in zahl[:problem.n_primary]) and all(z <= 1 for z in zahl[problem.n_primary:]):
            out.add(frozenset(wahl))
    return out


def loesungen(problem: Problem) -> set:
    return {frozenset(s) for s in solve(problem, store_limit=None).found}


def test_mengenloeser_selbst_an_h1(h1):
    assert mengen_loeser(h1.problem) == alle_teilmengen(h1.problem)
    assert len(mengen_loeser(h1.problem)) == 2


def test_h2_gegen_das_kreuzprodukt_je_teil_eine_legung(h2):
    pf, _ = h2
    nach_teil = [[o for o, lg in enumerate(pf.legungen) if lg.teil == t] for t in pf.teile]
    felder = sorted(pf.brett.felder)
    treffer = {frozenset(wahl) for wahl in itertools.product(*nach_teil)
               if sorted(f for o in wahl for f in pf.legungen[o].felder) == felder}
    assert treffer == loesungen(pf.problem) and len(treffer) == 4


def test_zufallsaufgaben_gegen_mengenloeser_und_streichen_erhaelt_die_loesungsmenge():
    folge = Z.aufgaben(seed=7)
    for _ in range(60):
        pf, gruppe, voll = next(folge)
        assert mengen_loeser(pf.problem) == loesungen(pf.problem)
        voraus = R.streiche(pf, "voraus", 1)
        assert {voraus.pflaster.belegung(s) for s in solve(voraus.pflaster.problem, store_limit=None).found} == set(voll.belegungen)
        benutzt = {o for s in loesungen(pf.problem) for o in s}
        assert benutzt <= set(voraus.behalten)


def test_geometrisches_streichen_auf_zufaelligen_triomino_brettern():
    """L- und I-Triominos beliebig oft auf kleinen Brettern (auch mit Löchern): gestrichene Legungen stehen in keiner Lösung."""
    from xmd_rng import SplitMix64
    rng = SplitMix64(11)
    geprueft = 0
    while geprueft < 40:
        rows, cols = 2 + rng.below(3), 3 + rng.below(3)
        loecher = {(rng.below(rows), rng.below(cols)) for _ in range(rng.below(4))}
        b = B.brett(rows, cols, loecher)
        if len(b.felder) % 3:
            continue
        pf = F.pflasterung(b, {"V": "XX X.", "I": "XXX"}, jedes_einmal=False)
        if pf.problem.n_options == 0 or pf.problem.n_options > 60:
            continue
        geprueft += 1
        voll = loesungen(pf.problem)
        g = R.streiche(pf, "geometrisch", 3)
        assert {o for s in voll for o in s} <= set(g.behalten)
        assert {g.pflaster.belegung(s) for s in solve(g.pflaster.problem, store_limit=None).found} == {pf.belegung(s) for s in voll}


@pytest.mark.parametrize("n", range(4, 11))
def test_damen_loesungszahlen_nach_oeis(n):
    assert solve(M.damen_modell(n, "sekundaer")).solutions == A000170[n]


@pytest.mark.parametrize("n", [4, 5, 6])
def test_damen_gegen_alle_n_teilmengen_der_felder(n):
    felder = [(r, c) for r in range(n) for c in range(n)]
    gut = {tuple(sorted(t)) for t in itertools.combinations(felder, n)
           if all(len({f(r, c) for r, c in t}) == n
                  for f in (lambda r, c: r, lambda r, c: c, lambda r, c: r + c, lambda r, c: r - c))}
    for art in ("sekundaer", "fuell"):
        problem = M.damen_modell(n, art)
        stellungen = {M.damen_stellung(n, s) for s in solve(problem, store_limit=None).found}
        assert stellungen == gut and solve(problem).solutions == len(gut)


@pytest.mark.parametrize("n", [4, 5, 6, 7])
def test_ohne_diagonalen_sind_es_n_fakultaet_turmstellungen(n):
    assert solve(M.damen_modell(n, "ohne")).solutions == math.factorial(n)


def test_fuell_optionen_entsprechen_eins_zu_eins_den_sekundaeren_loesungen():
    """Jede Stellung hat genau eine Ergänzung durch Füll-Optionen (für die freien Diagonalen)."""
    n = 6
    fuell = M.damen_modell(n, "fuell")
    for s in solve(fuell, store_limit=None).found:
        belegt = [i for o in s if o < n * n for i in fuell.options[o] if i >= 2 * n]
        frei = set(range(2 * n, fuell.n_items)) - set(belegt)
        assert {fuell.options[o][0] for o in s if o >= n * n} == frei


def _bild_von(pf, loesung):
    return Bilder.picture(pf.brett.rows, pf.brett.cols, [(pf.legungen[o].teil, pf.legungen[o].felder) for o in loesung])


@pytest.mark.parametrize("key,bahnen,anzahl", [("2x4", 1, 4), ("3x20", 2, 8)])
def test_bahnenzahl_gegen_das_drehen_und_spiegeln_ganzer_bilder(key, bahnen, anzahl):
    pf = M.pflaster_modell(key)
    gefunden = solve(pf.problem, store_limit=None).found
    klassen = Bilder.symmetry_classes([_bild_von(pf, s) for s in gefunden])
    assert len(gefunden) == anzahl and len(klassen) == bahnen
    voll = S.loese_voll(pf, B.brettgruppe(pf.brett))
    assert len(voll.bahnen) == bahnen


@pytest.mark.parametrize("key,teil,regel", [("3x20", "T", "lage"), ("3x20", "P", "lage"), ("3x20", "U", "vertreter"),
                                            ("3x20", "Y", "vertreter"), ("2x4", "T", "lage")])
def test_treffer_je_bahn_gegen_die_bildklassen(key, teil, regel):
    pf = M.pflaster_modell(key)
    gruppe = B.brettgruppe(pf.brett)
    voll = S.loese_voll(pf, gruppe)
    p = S.pruefe(pf, gruppe, voll, regel, teil)
    alle = solve(pf.problem, store_limit=None).found
    bilder = [_bild_von(pf, s) for s in alle]
    eng = F.teilmenge(pf, S.behalten(pf, regel, teil, gruppe))
    uebrig = {_bild_von(eng, s) for s in solve(eng.problem, store_limit=None).found}
    klassen = Bilder.symmetry_classes(bilder)
    treffer = sorted(sum(bilder[i] in uebrig for i in klasse) for klasse in klassen)
    assert S.histogramm(treffer) == p.treffer


def test_gegenprobe_regeln_mit_bedingung_sind_immer_richtig():
    z = Z.lauf(80, seed=5)
    assert z["aufgaben"] == 80
    assert z["vertreter_mit"] > 50 and z["vertreter_mit_richtig"] == z["vertreter_mit"]
    assert z["lage_mit"] > 10 and z["lage_mit_richtig"] == z["lage_mit"]
    # ohne Bedingung stimmt die Anzahl manchmal trotzdem: Zufallstreffer gibt es
    assert 0 < z["vertreter_ohne_anzahl"] < z["vertreter_ohne"]
    assert 0 < z["lage_ohne_anzahl"] < z["lage_ohne"]
