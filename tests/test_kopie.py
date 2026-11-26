"""Kopier-Test: Die vier kopierten Kern-Module stimmen mit der Quelle in algorithmus-x-demo überein (bis auf Kopfzeilen und
Modul-Präfix). Übersprungen, wenn die Quelle nicht neben diesem Ordner liegt (etwa in der CI)."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
QUELLE = ROOT.parent / "algorithmus-x-demo"
MODULE = ("core", "instanzen", "symmetrie", "rng")


def ohne_kopf(text: str) -> str:
    zeilen = text.replace("\r\n", "\n").split("\n")
    start = next(i for i, z in enumerate(zeilen) if not z.startswith("#"))
    return "\n".join(zeilen[start:])


@pytest.mark.parametrize("name", MODULE)
def test_kopie_stimmt_mit_der_quelle_ueberein(name):
    quelle = QUELLE / f"axu_{name}.py"
    if not quelle.exists():
        pytest.skip("Quelle liegt nicht neben diesem Ordner")
    eigen = (ROOT / f"xmd_{name}.py").read_text(encoding="utf-8")
    assert ohne_kopf(eigen) == quelle.read_text(encoding="utf-8").replace("\r\n", "\n").replace("axu_", "xmd_")


@pytest.mark.parametrize("name", MODULE)
def test_kopie_nennt_die_herkunft_im_kopf(name):
    erste = (ROOT / f"xmd_{name}.py").read_text(encoding="utf-8").split("\n")[0]
    assert f"algorithmus-x-demo/axu_{name}.py" in erste
