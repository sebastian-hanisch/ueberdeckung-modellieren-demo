"""Gemeinsames: Pfad zur Demo und die Handbeispiele, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b).

H1: L-Triominos im 2×3-Brett, nur die Felder als Items (spaltenweise 0 bis 5):

    Felder   0 2 4
             1 3 5

H2: V-Triomino, T-Tetromino und Monomino im 2×4, jedes genau einmal."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import xmd_brett as B  # noqa: E402
import xmd_modelle as M  # noqa: E402


@pytest.fixture(scope="session")
def h1():
    return M.pflaster_modell("2x3")


@pytest.fixture(scope="session")
def h2():
    pf = M.pflaster_modell("2x4")
    return pf, B.brettgruppe(pf.brett)
