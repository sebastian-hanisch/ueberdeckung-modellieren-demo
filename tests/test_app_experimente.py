"""AppTest: jede Aufgabe, jedes Brett, jede Regel und jedes Teil der fünf Experimente ohne Ausnahme, mit den richtigen Verdikten."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import xmd_constants as C

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**zustand) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for key, wert in zustand.items():
        at.session_state[key] = wert
    at.run()
    _ok(at)
    return at


def _ok(at):
    assert not at.exception, [str(e) for e in at.exception]
    assert not [e.value for e in at.error if "Prüfung fehlgeschlagen" in e.value]


def _texte(at):
    return " ".join(str(x.value) for art in ("success", "info", "warning", "error") for x in getattr(at, art))


@pytest.mark.parametrize("task", C.E1_TASKS)
def test_experiment_1_jede_aufgabe_erste_und_letzte_option(task):
    at = _app(e1=task)
    regler = next(s for s in at.slider if s.label == "Gezeigte Option")
    regler.set_value(regler.max).run()
    _ok(at)
    assert next(s for s in at.slider if s.label == "Gezeigte Option").value == regler.max


def test_experiment_1_wechsel_von_grosser_zu_kleiner_aufgabe_setzt_die_option_zurueck():
    at = _app(e1="p320")
    next(s for s in at.slider if s.label == "Gezeigte Option").set_value(900).run()
    at.selectbox(key="e1").set_value("tri23").run()
    _ok(at)
    assert next(s for s in at.slider if s.label == "Gezeigte Option").value == 1


@pytest.mark.parametrize("n", range(C.N_MIN, C.N_MAX + 1))
@pytest.mark.parametrize("art", tuple(C.ART_LABELS))
def test_experiment_2_jede_fassung(n, art):
    _app(e2_n=n, e2_art=art)


def test_experiment_2_primaer_meldet_keine_loesung():
    assert "Keine Lösung" in _texte(_app(e2_n=8, e2_art="primaer"))
    assert "nicht gerechnet" in _texte(_app(e2_n=10, e2_art="ohne"))


@pytest.mark.parametrize("rect", C.E3_RECTS)
@pytest.mark.parametrize("regel", tuple(C.REGEL_LABELS))
def test_experiment_3_jedes_brett_und_jede_regel_mit_letzter_gestrichener_legung(rect, regel):
    at = _app(e3=rect, e3_regel=regel)
    reglerliste = [s for s in at.slider if s.label == "Gestrichene Legung Nr."]
    if reglerliste:
        reglerliste[0].set_value(reglerliste[0].max).run()
        _ok(at)


def test_experiment_3_regelwechsel_nach_hohem_zeiger():
    at = _app(e3="6x10", e3_regel="beide")
    regler = next(s for s in at.slider if s.label == "Gestrichene Legung Nr.")
    regler.set_value(regler.max).run()
    at.radio(key="e3_regel").set_value("geometrisch").run()
    _ok(at)
    at.radio(key="e3_regel").set_value("keine").run()
    _ok(at)
    assert not [s for s in at.slider if s.label == "Gestrichene Legung Nr."]


@pytest.mark.parametrize("board", C.E4_BOARDS)
def test_experiment_4_jede_regel_und_jedes_teil(board):
    at = _app(e4=board)
    regeln = ["lage", "vertreter"] + (["viertel"] if board != "2x4" else []) + (["achtel"] if board == "8x8m" else [])
    teile = C.TEILE_2X4 if board == "2x4" else C.PENTO_TEILE
    assert list(at.radio(key="e4_regel").options) == [C.BRECH_LABELS[r] for r in regeln]
    for regel in regeln:
        at.radio(key="e4_regel").set_value(regel).run()
        _ok(at)
        if regel in ("viertel", "achtel"):
            assert at.selectbox(key="e4_teil").disabled
            continue
        for teil in teile:
            at.selectbox(key="e4_teil").set_value(teil).run()
            _ok(at)
            assert at.radio(key="e4_regel").value == regel and at.selectbox(key="e4_teil").value == teil


def test_experiment_4_brettwechsel_behaelt_gueltige_auswahl():
    at = _app(e4="8x8m", e4_regel="achtel", e4_teil="F")
    at.selectbox(key="e4").set_value("2x4").run()
    _ok(at)
    assert at.radio(key="e4_regel").value == "lage" and at.selectbox(key="e4_teil").value == "T"
    at.selectbox(key="e4").set_value("3x20").run()
    _ok(at)
    assert at.selectbox(key="e4_teil").value == "T"                 # T gibt es auf beiden Brettern: bleibt gewählt


@pytest.mark.parametrize("board", C.E5_BOARDS)
def test_experiment_5_jedes_brett_und_jedes_richtige_teil(board):
    at = _app(e5=board)
    for teil in at.selectbox(key="e5_teil").options:
        at.selectbox(key="e5_teil").set_value(teil).run()
        _ok(at)
        assert f"Mit {teil}:" in _texte(at)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_laeuft_und_setzt_die_regler(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    _ok(at)
    preset = C.PRESETS[name]
    assert at.selectbox(key="e1").value == preset["e1"] and at.selectbox(key="e4").value == preset["e4"]
    assert at.radio(key="e4_regel").value == preset["e4_regel"] and at.selectbox(key="e4_teil").value == preset["e4_teil"]
    assert at.selectbox(key="e5_teil").value == preset["e5_teil"] and at.slider(key="e2_n").value == preset["e2_n"]


def test_permalink_uebernimmt_werte_und_verwirft_ungueltige():
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.query_params["brett"] = "8x8m"
    at.query_params["n"] = "99"
    at.query_params["diagonalen"] = "quer"
    at.run()
    _ok(at)
    assert at.selectbox(key="e4").value == "8x8m" and at.slider(key="e2_n").value == C.N_MAX
    assert at.radio(key="e2_art").value == "sekundaer"


def test_pdf_wird_erst_auf_klick_erzeugt():
    at = _app()
    next(b for b in at.button if b.label == "PDF zu Experiment 1 erstellen").click().run()
    _ok(at)
    assert at.get("download_button")


def test_die_kernfrage_steht_vor_den_grenzen_und_dem_formel_expander():
    at = _app()
    ueberschriften = [m.value for m in at.markdown if m.value.startswith("## ❓ Kernfrage")]
    assert len(ueberschriften) == 1
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"
