# Kopie aus algorithmus-x-demo/axu_symmetrie.py (https://github.com/sebastian-hanisch/algorithmus-x-demo);
# geändert ist nur das Modul-Präfix. Nicht hier ändern: tests/test_kopie.py vergleicht mit der Quelle.
"""Gleichheit von Pflasterungen durch Drehen und Spiegeln des Bretts (nur Standardbibliothek).

Ein Bild ist ein Tupel von Zeilen, jede ein Tupel von Beschriftungen (Teilnamen). Ein rechteckiges, nicht quadratisches Brett hat
vier Symmetrien (nichts, waagrecht spiegeln, senkrecht spiegeln, um 180 Grad drehen), ein quadratisches acht."""

from __future__ import annotations


def picture(rows: int, cols: int, labelled_cells) -> tuple[tuple[str, ...], ...]:
    """Bild aus (Beschriftung, Felder)-Paaren; nicht belegte Felder bleiben ein Punkt."""
    grid = [["."] * cols for _ in range(rows)]
    for label, cells in labelled_cells:
        for r, c in cells:
            grid[r][c] = label
    return tuple(tuple(row) for row in grid)


def board_images(grid: tuple) -> list[tuple]:
    """Alle Bilder eines Bretts unter seinen Symmetrien (mit Wiederholungen, falls es selbst symmetrisch ist)."""
    mirrored = tuple(row[::-1] for row in grid)
    images = [grid, mirrored, grid[::-1], mirrored[::-1]]
    if grid and len(grid) == len(grid[0]):
        images += [tuple(zip(*image)) for image in images]
    return images


def canonical(grid: tuple) -> tuple:
    """Der kleinste Vertreter der Bahn eines Bildes."""
    return min(board_images(grid))


def symmetry_classes(grids: list) -> list[list[int]]:
    """Teilt die Bilder in Klassen „gleich durch Drehen oder Spiegeln“ ein; Klassen und Indizes in Eingabefolge."""
    classes: dict[tuple, list[int]] = {}
    for index, grid in enumerate(grids):
        classes.setdefault(canonical(grid), []).append(index)
    return list(classes.values())
