"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Regler stehen bei den Experimenten. Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus
SETTING_SPECS mit dem Preset); die Tests stellen sicher, dass jede Einstellung dort steht. Die beiden Zeiger-Regler („Gezeigte
Option“, „Gestrichene Legung Nr.“) wählen nur, was gezeigt wird, und gehören nicht dazu."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import xmd_constants as C
import xmd_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "selectbox", "radio")
ZEIGER = {"e1_option", "e3_lage"}
# Je Einstellung ein anderer, im Standardzustand gültiger Wert
ANDERS = {"e1": "p24", "e2_n": 5, "e2_art": "fuell", "e3": "3x20", "e3_regel": "voraus", "e4": "3x20", "e4_teil": "V",
          "e4_regel": "vertreter", "e5": "4x15", "e5_teil": "W"}


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht auf der Seite")


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


def test_jede_einstellung_auf_der_seite_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at, art) if w.key}
    assert schluessel - ZEIGER == set(P.SETTING_SPECS), schluessel ^ set(P.SETTING_SPECS)
    assert set(ANDERS) == set(P.SETTING_SPECS)


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_aenderung_einer_einstellung_hebt_die_hervorhebung_auf(state_key):
    at = _app()
    regler = _regler(at, state_key)
    assert regler.value != ANDERS[state_key]
    regler.set_value(ANDERS[state_key]).run()
    assert not at.exception
    assert "primary" not in _typen(at).values()
    name = next(iter(C.PRESETS))
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _typen(at)[name] == "primary"


def test_die_zeiger_heben_die_hervorhebung_nicht_auf():
    at = _app()
    next(s for s in at.slider if s.label == "Gezeigte Option").set_value(3).run()
    assert "primary" in _typen(at).values()
