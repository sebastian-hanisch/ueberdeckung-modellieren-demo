"""Plotly-Abbildungen der Anzeige. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm
hängen bleiben. Bretter, auch in den Bahn-Ansichten, zeichnet eine einzige Funktion, damit gleichartige Dinge gleich aussehen."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

import xmd_brett as B
import xmd_constants as C
from xmd_evaluation import Aufgabe, fmt_int, option_text


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height, legend=False):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)",
                      showlegend=legend, legend=dict(orientation="h", y=-0.2))
    return lock_axes(fig)


# ----------------------------------------------------------------------------------------------------------------- Bretter

def _rechteck(r0, c0, r1, c1, farbe, rand="rgba(40,40,40,0.55)", breite=1, rand_innen=0.06, ebene="above"):
    return dict(type="rect", x0=c0 + rand_innen, x1=c1 + 1 - rand_innen, y0=r0 + rand_innen, y1=r1 + 1 - rand_innen,
                fillcolor=farbe, line=dict(color=rand, width=breite), layer=ebene)


def build_brett(b: B.Brett, figuren=(), gebiete=(), leer_feld=None, hoehe=None, blass=False, schrift=12):
    """`figuren`: (Felder, Farbe, Beschriftung je Feld, zusammenhängend zeichnen); `gebiete`: Feldmengen, die rot hinterlegt
    werden; `leer_feld`: ein Feld, das orange umrandet wird. `blass`: das ganze Brett abgeschwächt."""
    felder = set(b.felder)
    shapes = []
    for r in range(b.rows):
        for c in range(b.cols):
            farbe = C.COLOR_EMPTY if (r, c) in felder else C.COLOR_HOLE
            shapes.append(_rechteck(r, c, r, c, farbe, "rgba(128,128,128,0.5)", 1, 0.0, "below"))
    for gebiet in gebiete:
        shapes += [_rechteck(r, c, r, c, C.COLOR_CUT, "rgba(225,87,89,0.9)", 1, 0.02) for r, c in sorted(gebiet)]
    texte = []
    for felder_der_figur, farbe, text, verbunden in figuren:
        folge = sorted(felder_der_figur)
        if verbunden:                       # Dominostein: ein Rechteck über beide Felder
            (r0, c0), (r1, c1) = folge[0], folge[-1]
            shapes.append(_rechteck(r0, c0, r1, c1, farbe, rand_innen=0.1))
        else:
            shapes += [_rechteck(r, c, r, c, farbe) for r, c in folge]
        if text:
            texte += [dict(x=c + 0.5, y=r + 0.5, text=text, showarrow=False, font=dict(color="#111", size=schrift))
                      for r, c in folge]
    if leer_feld is not None:
        r, c = leer_feld
        shapes.append(_rechteck(r, c, r, c, "rgba(0,0,0,0)", C.COLOR_ITEM, 4, 0.04))
    if blass:
        for s in shapes:
            s["opacity"] = 0.35
        for t in texte:
            t["opacity"] = 0.35
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, b.cols], y=[0, b.rows], mode="markers", marker=dict(opacity=0), hoverinfo="skip"))
    fig.update_layout(shapes=shapes, annotations=texte)
    fig.update_xaxes(visible=False, constrain="domain")
    fig.update_yaxes(visible=False, autorange="reversed", scaleanchor="x", constrain="domain")
    _base(fig, hoehe or min(320, 36 * b.rows + 20))
    fig.update_layout(margin=dict(l=4, r=4, t=4, b=4))
    return fig


def build_option(a: Aufgabe, o: int, hoehe=None):
    """Das Brett mit genau einer Option."""
    felder = a.option_felder[o]
    if a.art == "damen":
        figur = (felder, C.COLOR_CHOSEN, "♛", False)
    elif a.art == "domino":
        figur = (felder, C.DOMINO_COLOR, "", True)
    else:
        figur = (felder, C.PIECE_COLORS[a.option_teil[o]], a.option_teil[o], False)
    return build_brett(a.brett, [figur], hoehe=hoehe)


def build_damen(n: int, stellung, konflikte=frozenset(), hoehe=None):
    figuren = [((feld,), C.COLOR_BAD if feld in konflikte else C.COLOR_CHOSEN, "♛", False) for feld in (stellung or ())]
    return build_brett(B.brett(n, n), figuren, hoehe=hoehe or 240, schrift=max(9, 22 - n))


def build_gitter(text: str, blass=False, hoehe=None):
    """Ein Pflasterbild aus dem Gittertext („TTTM/VTVV“; Punkt = Loch)."""
    zeilen = text.split("/")
    rows, cols = len(zeilen), len(zeilen[0])
    loecher = [(r, c) for r in range(rows) for c in range(cols) if zeilen[r][c] == "."]
    teile = sorted({ch for z in zeilen for ch in z if ch != "."})
    figuren = []
    for teil in teile:
        felder = [(r, c) for r in range(rows) for c in range(cols) if zeilen[r][c] == teil]
        figuren.append((felder, C.PIECE_COLORS.get(teil, "#aaaaaa"), teil, False))
    return build_brett(B.brett(rows, cols, loecher), figuren, blass=blass, hoehe=hoehe,
                       schrift=9 if cols >= 12 else 12)


# ----------------------------------------------------------------------------------------------------------------- Matrix

def matrix_fenster(n_optionen: int, gewaehlt: int, radius: int) -> tuple[int, int]:
    """Erste und letzte (einschließlich) gezeigte Option: 2·radius + 1 Zeilen, an den Rändern verschoben."""
    breite = min(2 * radius + 1, n_optionen)
    start = min(max(gewaehlt - radius, 0), n_optionen - breite)
    return start, start + breite - 1


def build_matrix(a: Aufgabe, gewaehlt: int, radius: int = C.MATRIX_FENSTER):
    """Ausschnitt der 0/1-Matrix (Zeilen = Optionen, Spalten = Items) um die gewählte Option; die gestrichelte Linie trennt
    primäre und sekundäre Items."""
    p = a.problem
    von, bis = matrix_fenster(p.n_options, gewaehlt, radius)
    z, text = [], []
    for o in range(von, bis + 1):
        wert = 2 if o == gewaehlt else 1
        z.append([wert if i in p.options[o] else 0 for i in range(p.n_items)])
        text.append(["1" if i in p.options[o] and p.n_items <= 24 else "" for i in range(p.n_items)])
    farben = [C.COLOR_EMPTY, C.COLOR_OTHER, C.COLOR_CHOSEN]
    skala = []
    for k, farbe in enumerate(farben):
        skala += [[k / 3, farbe], [(k + 1) / 3, farbe]]
    labels = [("▶ " if o == gewaehlt else "") + f"O{o + 1}" for o in range(von, bis + 1)]
    fig = go.Figure(go.Heatmap(z=z, x=list(range(p.n_items)), y=list(range(bis - von + 1)), text=text,
                               texttemplate="%{text}", colorscale=skala, zmin=-0.5, zmax=2.5, showscale=False, xgap=1, ygap=2,
                               customdata=[[a.item_namen[i] for i in range(p.n_items)] for _ in range(bis - von + 1)],
                               hovertemplate="%{customdata}<extra></extra>"))
    schritt = 1 if p.n_items <= 32 else 4
    ticks = list(range(0, p.n_items, schritt))
    fig.update_xaxes(tickmode="array", tickvals=ticks, ticktext=[a.item_namen[i] for i in ticks], side="top", tickangle=-90)
    fig.update_yaxes(tickmode="array", tickvals=list(range(bis - von + 1)), ticktext=labels, autorange="reversed")
    if p.n_primary < p.n_items:
        fig.add_shape(type="line", x0=p.n_primary - 0.5, x1=p.n_primary - 0.5, y0=-0.5, y1=bis - von + 0.5,
                      line=dict(color=C.COLOR_ITEM, width=2, dash="dash"))
    _base(fig, 80 + 20 * (bis - von + 1))
    fig.update_layout(margin=dict(l=10, r=10, t=60, b=5))
    return fig


def option_beschreibung(a: Aufgabe, o: int) -> str:
    sekundaer = [a.item_namen[i] for i in a.problem.options[o] if i >= a.problem.n_primary]
    zusatz = f" (davon sekundär: {', '.join(sekundaer)})" if sekundaer else ""
    return option_text(a, o) + zusatz


# ------------------------------------------------------------------------------------------------------------------ Balken

def build_balken(namen, werte, hervor=None, linie=None, linie_text="", y_titel="Knoten", hoehe=320):
    farben = [C.COLOR_CHOSEN if n == hervor else C.COLOR_OTHER for n in namen]
    fig = go.Figure(go.Bar(x=list(namen), y=list(werte), marker_color=farben, text=[fmt_int(w) for w in werte],
                           textposition="outside", cliponaxis=False, hovertemplate="%{x}: %{y}<extra></extra>"))
    fig.update_yaxes(title_text=y_titel, range=[0, 1.15 * max(list(werte) + [linie or 0])])
    if linie is not None:
        fig.add_hline(y=linie, line=dict(color=C.COLOR_ITEM, width=2, dash="dash"))
        fig.add_annotation(xref="paper", x=1.0, y=linie, text=linie_text, showarrow=False, yshift=10, xanchor="right",
                           bgcolor="rgba(255,255,255,0.88)", font=dict(color="#111"))
    fig.update_xaxes(type="category")
    _base(fig, hoehe)
    fig.update_layout(margin=dict(l=10, r=10, t=30, b=10))
    return fig


# ----------------------------------------------------------------------------------------------------------------- Tabellen

def frame(spalten: list[str], zeilen: list[list[str]]) -> pd.DataFrame:
    return pd.DataFrame(zeilen, columns=spalten)
