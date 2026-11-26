"""Presets: vollständig, gültige Werte, erstes Preset = Standardeinstellungen, und jedes Preset zeigt, was sein Hilfetext sagt."""

import xmd_constants as C
import xmd_evaluation as E
import xmd_laeufe as L
import xmd_presets as P
import xmd_streichen as R

MESS = E.lade_messungen()


def test_jedes_preset_hat_hilfe_und_alle_regler():
    assert list(C.PRESETS) == list(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_presets_stehen_in_den_grenzen_und_passen_zu_ihren_brettern():
    for name, preset in C.PRESETS.items():
        for key, spec in P.SETTING_SPECS.items():
            wert = preset[key]
            if spec.choices is not None:
                assert wert in spec.choices, (name, key)
            else:
                assert spec.lo <= wert <= spec.hi, (name, key)
        assert preset["e4_regel"] in L.brech_regeln(preset["e4"]), name
        assert preset["e4_teil"] in L.brech_basis(preset["e4"]).teile, name
        assert preset["e5_teil"] in L.richtige_teile(MESS["brechen"][preset["e5"]]), name


def test_erstes_preset_ist_der_standard():
    erstes = next(iter(C.PRESETS.values()))
    assert all(erstes[k] == spec.default for k, spec in P.SETTING_SPECS.items())


def test_presets_unterscheiden_sich():
    werte = [tuple(sorted(p.items())) for p in C.PRESETS.values()]
    assert len(set(werte)) == len(werte)


def _brechung(preset):
    w = MESS["brechen"][preset["e4"]]
    regel, teil = preset["e4_regel"], preset["e4_teil"]
    x = w["teile"][teil][regel]
    return E.verdict_brechung("b", "r", x["loesungen"], w["bahnen"], w["gruppe"], w["loesungen"], x["treffer"], x["bedingung"])


def test_preset_2x3_zeigt_die_streichung_und_t_zaehlt_doppelt():
    p = C.PRESETS["2×3 mit Triominos"]
    basis = L.streich_basis(p["e3"])
    g = R.streiche(basis, p["e3_regel"], 3)
    assert basis.problem.n_options == 8 and len(g.geometrisch) == 4
    art, text = _brechung(p)
    assert art == "error" and "doppelt gezählt" in text


def test_preset_2x4_v_zaehlt_richtig_und_begruendet():
    art, text = _brechung(C.PRESETS["2×4, drei Teile"])
    assert art == "success" and "genau einmal" in text


def test_preset_4_damen_meldet_keine_loesung():
    p = C.PRESETS["4 Damen"]
    w = E.damen_werte(p["e2_n"], p["e2_art"])
    assert E.verdict_primaer(4, "primaer", w.loesungen, w.knoten, 2, 16)[0] == "error" and w.loesungen == 0


def test_preset_pentomino_p_zaehlt_hier_richtig_aber_unbegruendet():
    art, text = _brechung(C.PRESETS["Pentomino 3×20"])
    assert art == "warning" and "ohne Begründung" in text


def test_preset_8x8_v_zaehlt_jede_bahn_doppelt():
    art, text = _brechung(C.PRESETS["8×8 ohne Mitte"])
    assert art == "error" and "**130**" in text and "**65**" in text and "doppelt gezählt" in text
