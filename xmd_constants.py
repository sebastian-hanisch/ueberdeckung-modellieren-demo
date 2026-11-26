"""Konstanten: Aufgaben der Experimente, Regler-Grenzen, Beschriftungen, Farben und Presets."""

from pathlib import Path

MESSUNGEN_PATH = Path(__file__).resolve().parent / "xmd_messungen.json"

# ------------------------------------------------------------------------------------------------ Experiment 1: Übersetzen
E1_TASKS = ("tri23", "p24", "q4", "q8", "dom88", "p320")
TASK_LABELS = {
    "tri23": "2×3 mit L-Triominos",
    "p24": "2×4 mit drei Teilen",
    "q4": "4 Damen",
    "q8": "8 Damen",
    "dom88": "Domino 8×8",
    "p320": "Pentomino 3×20 (alle Lagen)",
}
MATRIX_FENSTER = 6                       # so viele Zeilen ober- und unterhalb der gewählten Option zeigt die Matrix

# ------------------------------------------------------------------------------------------------ Experiment 2: n Damen
N_MIN, N_MAX, DEFAULT_N = 4, 10, 8
OHNE_MAX = 8                              # „ohne Diagonalen“ zählt n! Turmstellungen; ab n = 9 nicht gerechnet
ART_LABELS = {
    "sekundaer": "Diagonalen höchstens einmal (sekundär)",
    "fuell": "Diagonalen genau einmal, mit Füll-Optionen",
    "primaer": "Diagonalen genau einmal (primär)",
    "ohne": "Diagonalen weggelassen",
}
ART_KURZ = {"sekundaer": "sekundär", "fuell": "primär + Füll-Optionen", "primaer": "primär", "ohne": "weggelassen"}

# ------------------------------------------------------------------------------------------------ Experiment 3: Streichen
E3_RECTS = ("2x3", "3x20", "4x15", "5x12", "6x10")
E3_LIVE = ("2x3", "3x20")                 # live gerechnet; die übrigen sind vorgerechnet
E3_WAHL_RECTS = ("3x20", "4x15")          # nur dafür gibt es die Tabelle der drei Wahlen
BRETT_LABELS = {
    "2x3": "2×3 (L-Triominos)",
    "2x4": "2×4 mit drei Teilen",
    "3x20": "Pentomino 3×20",
    "4x15": "Pentomino 4×15",
    "5x12": "Pentomino 5×12",
    "6x10": "Pentomino 6×10",
    "8x8m": "Pentomino 8×8 ohne die Mitte",
}
REGEL_LABELS = {"keine": "nichts streichen", "geometrisch": "geometrisch (Gebiete)", "voraus": "Vorausschau",
                "beide": "geometrisch, dann Vorausschau"}
WAHL_LABELS = {"kleinste": "kleinste Liste, alle Items", "fest": "feste Reihenfolge (kleinste Nummer)",
               "nur_felder": "kleinste Liste, nur Felder"}

# ------------------------------------------------------------------------------------------------ Experiment 4 und 5: Symmetrie
E4_BOARDS = ("2x4", "3x20", "4x15", "5x12", "8x8m")
E4_LIVE = ("2x4", "3x20")
PENTO_TEILE = ("F", "I", "L", "N", "P", "T", "U", "V", "W", "X", "Y", "Z")
TEILE_2X4 = ("M", "T", "V")
E4_ALLE_TEILE = PENTO_TEILE + ("M",)
TEIL_LABELS_2X4 = {"M": "M (Monomino)", "T": "T (T-Tetromino)", "V": "V (L-Triomino)"}
BRECH_LABELS = {"lage": "nur in der ersten Lage", "vertreter": "je Bahn ein Vertreter",
                "viertel": "X-Mittelfeld im Viertel", "achtel": "X-Mittelfeld im Achtel"}
E5_BOARDS = ("3x20", "4x15", "5x12", "8x8m")

# ------------------------------------------------------------------------------------------------ Farben
COLOR_CHOSEN = "#2F6B65"
COLOR_EMPTY = "rgba(150,150,150,0.10)"
COLOR_HOLE = "rgba(90,90,90,0.55)"
COLOR_ITEM = "#e4572e"
COLOR_CUT = "rgba(225,87,89,0.55)"
COLOR_BAD = "#e15759"
COLOR_OTHER = "rgba(150,150,150,0.65)"
PIECE_COLORS = {
    "F": "#4e79a7", "I": "#f28e2b", "L": "#e15759", "N": "#76b7b2", "P": "#59a14f", "T": "#edc948",
    "U": "#b07aa1", "V": "#ff9da7", "W": "#9c755f", "X": "#bab0ac", "Y": "#1f77b4", "Z": "#8cd17d",
    "M": "#86bcb6",
}
DOMINO_COLOR = "#4e79a7"

# ------------------------------------------------------------------------------------------------ Presets
# Ein Preset setzt alle Regler seiner Experimente; fehlende Einträge bedeuten den Standardwert (der des ersten Presets).
PRESETS = {
    "2×3 mit Triominos": {
        "e1": "tri23", "e2_n": DEFAULT_N, "e2_art": "sekundaer", "e3": "2x3", "e3_regel": "geometrisch",
        "e4": "2x4", "e4_teil": "T", "e4_regel": "lage", "e5": "3x20", "e5_teil": "V",
    },
    "2×4, drei Teile": {
        "e1": "p24", "e2_n": DEFAULT_N, "e2_art": "sekundaer", "e3": "2x3", "e3_regel": "geometrisch",
        "e4": "2x4", "e4_teil": "V", "e4_regel": "lage", "e5": "3x20", "e5_teil": "V",
    },
    "4 Damen": {
        "e1": "q4", "e2_n": 4, "e2_art": "primaer", "e3": "2x3", "e3_regel": "geometrisch",
        "e4": "2x4", "e4_teil": "T", "e4_regel": "lage", "e5": "3x20", "e5_teil": "V",
    },
    "Pentomino 3×20": {
        "e1": "p320", "e2_n": DEFAULT_N, "e2_art": "sekundaer", "e3": "3x20", "e3_regel": "geometrisch",
        "e4": "3x20", "e4_teil": "P", "e4_regel": "lage", "e5": "3x20", "e5_teil": "Y",
    },
    "8×8 ohne Mitte": {
        "e1": "p320", "e2_n": DEFAULT_N, "e2_art": "sekundaer", "e3": "3x20", "e3_regel": "voraus",
        "e4": "8x8m", "e4_teil": "V", "e4_regel": "lage", "e5": "8x8m", "e5_teil": "P",
    },
}
PRESET_HELP = {
    "2×3 mit Triominos": "Von Hand nachrechenbar: 8 Optionen, 2 Lösungen; vier Legungen schneiden zu kleine Gebiete ab. "
                         "Experiment 4 zeigt auf dem 2×4 eine Brechung, die doppelt zählt.",
    "2×4, drei Teile": "V-Triomino, T-Tetromino und Monomino auf 2×4: vier Lösungen, eine Bahn. V in einer Lage zählt richtig.",
    "4 Damen": "Diagonalen als „genau einmal“: keine Lösung. Umschalten auf „höchstens einmal“ zeigt die zwei Stellungen.",
    "Pentomino 3×20": "Streichen auf 3×20 und das P-Teil in einer Lage: Die Zählung stimmt hier ohne Begründung.",
    "8×8 ohne Mitte": "Quadratisches Brett mit 8 Symmetrien: V in einer Lage zählt jede Bahn doppelt.",
}
