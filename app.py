"""Modellieren: Was kommt in die Matrix? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Fünf Experimente zur exakten Überdeckung: aus Regeln Items und Optionen machen, genau einmal oder höchstens einmal, Legungen
streichen, die in keiner Lösung vorkommen, Symmetrien im Modell brechen und prüfen, und welches Teil dabei wie viel Suche spart.
Kern: xmd_core.py (Algorithmus X, Standardbibliothek).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import xmd_brechen as S
import xmd_brett as B
import xmd_constants as C
import xmd_evaluation as E
import xmd_laeufe as L
import xmd_modelle as M
import xmd_streichen as R
import xmd_visualization as V
from xmd_layout import dunkles_design, kopf_css
from xmd_pdf_export import build_pdf
from xmd_presets import (bounds, halte_gueltig, init_session_state_defaults, load_permalink_settings, reset_cursor,
                         sidebar_presets, sync_query_params)

st.set_page_config(page_title="Modellieren – Sebastian Hanisch", layout="wide")

REPO = "https://github.com/sebastian-hanisch/"
PLOT = {"config": {"displayModeBar": False}}


@st.cache_data(show_spinner=False)
def messungen():
    return E.lade_messungen()


@st.cache_data(show_spinner=False)
def aufgabe(key):
    return E.aufgabe(key)


@st.cache_data(show_spinner=False)
def modellgroessen():
    return E.modellgroessen()


@st.cache_data(show_spinner=False)
def damen_werte(n, art):
    return E.damen_werte(n, art)


@st.cache_data(show_spinner=False)
def streich_werte(key):
    if key in C.E3_LIVE:
        return L.streich_werte(key)
    return messungen()["streichen"][key]


@st.cache_data(show_spinner=False)
def gestrichen(key, regel):
    basis = L.streich_basis(key)
    return basis, R.streiche(basis, regel, L.TEILGROESSE[key])


@st.cache_data(show_spinner=False)
def brett_voll(key):
    """Nur für die live gerechneten Bretter: alle Lösungen ohne Brechung und ihre Bahnen."""
    pf = L.brech_basis(key)
    gruppe = B.brettgruppe(pf.brett)
    return pf, gruppe, S.loese_voll(pf, gruppe)


@st.cache_data(show_spinner=False)
def brech_daten(key, regel, teil):
    """(Grundwerte, Prüfung, Angaben zum Teil): live für die kleinen Bretter, sonst aus den vorgerechneten Werten."""
    if key in C.E4_LIVE:
        pf, gruppe, voll = brett_voll(key)
        pruefung = S.pruefe(pf, gruppe, voll, regel, teil)
        return L.grundwerte(pf, gruppe, voll), L.eintrag(pf, gruppe, voll, pruefung), L.teil_info(pf, gruppe, teil)
    werte = messungen()["brechen"][key]
    if regel in ("viertel", "achtel"):
        return werte, werte["x_regeln"][regel], werte["teile"][teil]
    return werte, werte["teile"][teil][regel], werte["teile"][teil]


def show(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


def selectbox(label, key, options, labels, **kwargs):
    return st.selectbox(label, options, key=key, format_func=lambda x: labels.get(x, x), **kwargs)


def zeiger(key, anzahl, label, help_text):
    """Ein Regler, der nur die gezeigte Nummer wählt (keine Einstellung); ab zwei Einträgen."""
    if anzahl < 2:
        return 1
    st.session_state[key] = min(max(int(st.session_state.get(key, 1)), 1), anzahl)
    return st.slider(label, 1, anzahl, key=key, help=help_text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in xmd_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧱 Modellieren: Was kommt in die Matrix?")
st.markdown(
    """
Eine **exakte Überdeckung** ist eine Auswahl von Optionen, in der jedes Ding genau einmal vorkommt. Bevor eine Suche wie
**Algorithmus X** loslegt, muss jemand entscheiden, **was in der Matrix steht**: Muss etwas **genau einmal** oder nur
**höchstens einmal** vorkommen? Darf man Optionen **streichen**, die in keiner Lösung stehen? Und lässt sich die
**Symmetrie** des Bretts schon im Modell brechen? Dieselbe Aufgabe hat viele Matrizen, und manche davon beschreiben eine andere.

Weiter unten: fünf **🔬 Experimente**, die **❓ Kernfrage**, der Abschnitt **🚧 Wo die Annahmen enden** und der Expander
**📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert das Modellieren", expanded=True):
    st.markdown(
        """
**Items** sind die Dinge, **Optionen** die zulässigen Einzelentscheidungen; jede Option ist eine Menge von Items (so nennt es
Knuth; OR-Texte führen Items als **Zeilen** und Optionen als **Spalten** einer 0/1-Matrix, hier stehen die Optionen in den
Zeilen). Gesucht ist jede Auswahl von Optionen, in der jedes **primäre** Item genau einmal und jedes **sekundäre** höchstens
einmal vorkommt.

1. **Übersetzen:** Was ist ein Item, was ist eine Option?
2. **Primär oder sekundär:** Das ist eine Aussage darüber, was eine Lösung ist.
3. **Streichen:** Optionen, die in keiner Lösung vorkommen, dürfen weg, ohne die Lösungen zu ändern.
4. **Symmetrie brechen:** Man schränkt ein Teil so ein, dass von jeder Gruppe spiegelgleicher Lösungen eine übrig bleiben
   soll, und prüft das nach.

Gesucht wird überall mit derselben **Standardregel**: das offene primäre Item mit der kürzesten Liste, bei Gleichstand die
kleinste Nummer, Optionen in Nummernfolge. **Gezählt werden Knoten** = gesetzte Optionen, ohne den Start. Welches Item man als
Nächstes nimmt, ist hier nur Messbedingung und das Thema von [item-wahl-demo](https://github.com/sebastian-hanisch/item-wahl-demo).
        """
    )
    st.markdown(
        """
| Verfahren in dieser Demo | Was es ist |
|---|---|
| **Füll-Option** | eine zusätzliche Option, die nur ein einziges Item enthält; so darf ein primäres Item „leer“ bleiben |
| **geometrisch streichen** | eine Legung fällt weg, wenn sie ein freies Gebiet abschneidet, dessen Feldzahl kein Vielfaches der Teilgröße ist |
| **Vorausschau** | eine Option fällt weg, wenn nach ihrer Wahl ein primäres Item keine Option mehr hat; wiederholt, bis nichts mehr wegfällt |
| Brechen: **erste Lage** | ein Teil darf nur in seiner ersten Lage (Drehung oder Spiegelung) liegen, an allen Stellen |
| Brechen: **je Bahn ein Vertreter** | von allen Legungen eines Teils, die durch Spiegeln oder Drehen des Bretts auseinander hervorgehen, bleibt eine |
| Brechen: **X-Mittelfeld im Viertel** (Achtel) | das Mittelfeld des X-Teils liegt nur im linken oberen Viertel (beim Quadrat: im Achtel darin) |
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.caption("Die Regler stehen direkt bei den Experimenten.")

# --- Experiment 1: aus Regeln werden Items und Optionen -------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Aus Regeln werden Items und Optionen")
e1 = selectbox("Aufgabe", "e1", C.E1_TASKS, C.TASK_LABELS, on_change=reset_cursor, args=("e1_option",))
a1 = aufgabe(e1)
n_opt = a1.problem.n_options
option = zeiger("e1_option", n_opt, "Gezeigte Option", "Jede Option ist eine Zeile der Matrix.") - 1
verdikt1 = E.verdict_modell(C.TASK_LABELS[e1], a1.problem.n_primary, a1.problem.n_items - a1.problem.n_primary, n_opt)
col_brett, col_matrix = st.columns([2, 3])
with col_brett:
    st.markdown(f"**Option {option + 1} auf dem Brett**")
    st.plotly_chart(V.build_option(a1, option), width="stretch", key=f"e1_brett_{e1}_{option}", **PLOT)
    st.caption(V.option_beschreibung(a1, option))
with col_matrix:
    von, bis = V.matrix_fenster(n_opt, option, C.MATRIX_FENSTER)
    st.markdown(f"**Ausschnitt der Matrix:** Optionen {von + 1} bis {bis + 1} von {E.fmt_int(n_opt)}, alle "
                f"{a1.problem.n_items} Items als Spalten")
    st.plotly_chart(V.build_matrix(a1, option), width="stretch", key=f"e1_matrix_{e1}_{option}", **PLOT)
    st.caption("Dunkelgrün: die gezeigte Option; grau: ihre Nachbarn. Rechts der gestrichelten Linie stehen die sekundären "
               "Items.")
show(verdikt1)
if e1 == "tri23":
    st.caption("Beim 2×3 sind nur die Felder Items: Das L-Triomino darf beliebig oft liegen. In den anderen "
               "Pflasterungen bekommt jedes Teil ein eigenes Item, damit es genau einmal vorkommt.")
elif e1 in ("q4", "q8"):
    st.caption("Reihen (R) und Spalten (S) sind primär, die beiden Diagonalenfamilien (↗, ↘) sekundär. Warum, zeigt "
               "Experiment 2.")
groessen = modellgroessen()
with st.expander("Modellgrößen weiterer Aufgaben"):
    st.dataframe(V.frame(["Aufgabe", "primäre Items", "sekundäre Items", "Optionen"],
                         [[z[0], str(z[1]), str(z[2]), E.fmt_int(z[3])] for z in groessen]), hide_index=True, width="stretch")
    st.caption("Beim Sudoku steht jede Zelle, Zeile-Ziffer, Spalte-Ziffer und Block-Ziffer als Item in der Matrix.")
if st.button("PDF zu Experiment 1 erstellen"):
    pdf = build_pdf(C.TASK_LABELS[e1], verdikt1[1], V.option_beschreibung(a1, option), groessen)
    st.download_button("PDF herunterladen", pdf, file_name="modellieren.pdf", mime="application/pdf")

st.markdown("---")

# --- Experiment 2: genau einmal oder höchstens einmal ----------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Genau einmal oder höchstens einmal?")
st.caption("n Damen sollen sich nicht schlagen. In jeder Reihe und jeder Spalte steht genau eine; je Diagonale höchstens eine. "
           "Vier Arten, das in eine Matrix zu schreiben, jedes Mal dieselbe Suche.")
col_n, col_art = st.columns([1, 3])
with col_n:
    n = st.slider("Damen n", *bounds("e2_n"), key="e2_n")
with col_art:
    art = st.radio("Die Diagonalen im Modell", tuple(C.ART_LABELS), key="e2_art", format_func=C.ART_LABELS.__getitem__,
                   horizontal=True)
with st.spinner("Vier Suchen laufen …"):
    werte = {k: damen_werte(n, k) for k in C.ART_LABELS}
ref = werte["sekundaer"]
w = werte[art]
falsch = [C.ART_KURZ[k] for k, x in werte.items() if not x.gueltig]
if falsch:  # unabhängiger Prüfer vor der Anzeige
    st.error(f"Prüfung fehlgeschlagen: Auswahlen der Fassung {', '.join(falsch)} sind keine exakte Überdeckung.")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Items primär / sekundär", f"{w.primaer} / {w.sekundaer}")
m2.metric("Optionen", E.fmt_int(w.optionen))
m3.metric("Lösungen", "nicht gerechnet" if w.loesungen is None else E.fmt_int(w.loesungen))
m4.metric("Knoten", "nicht gerechnet" if w.knoten is None else E.fmt_int(w.knoten),
          delta=None if w.knoten is None or art == "sekundaer" else f"{w.knoten - ref.knoten:+} gegen sekundär",
          delta_color="inverse")
gleich = None
if art == "fuell":
    gleich = w.stellungen == ref.stellungen
show(E.verdict_primaer(n, art, w.loesungen, w.knoten, ref.loesungen, ref.knoten, w.damen_knoten, gleich))

st.markdown("**Die erste Lösung je Fassung** (rot: zwei Damen auf einer Diagonale)")
spalten = st.columns(4)
for spalte, key in zip(spalten, C.ART_LABELS):
    wk = werte[key]
    with spalte:
        markiert = " ◀" if key == art else ""
        st.markdown(f"**{C.ART_KURZ[key]}**{markiert}")
        konflikte = M.diagonal_konflikte(wk.erste) if wk.erste else frozenset()
        st.plotly_chart(V.build_damen(n, wk.erste, konflikte), width="stretch", key=f"e2_brett_{n}_{key}", **PLOT)
        if wk.loesungen is None:
            st.caption(f"nicht gerechnet ({n}! = {E.fmt_int(E.fakultaet(n))} Turmstellungen)")
        elif wk.loesungen == 0:
            st.caption("keine Lösung")
        else:
            st.caption(f"{E.plural(wk.loesungen, 'Lösung', 'Lösungen')}, {E.fmt_int(wk.knoten)} Knoten")
st.dataframe(V.frame(
    ["Fassung", "primär", "sekundär", "Optionen", "Lösungen", "Knoten"],
    [[C.ART_LABELS[k], str(x.primaer), str(x.sekundaer), E.fmt_int(x.optionen),
      "nicht gerechnet" if x.loesungen is None else E.fmt_int(x.loesungen),
      "nicht gerechnet" if x.knoten is None else E.fmt_int(x.knoten)] for k, x in werte.items()]),
    hide_index=True, width="stretch")

with st.expander("Brücke zur Itemwahl: sekundär, ohne die Lösungen zu ändern (Pentomino 3×20)"):
    st.markdown(
        "Am 3×20 füllen zwölf Teile zu je fünf Feldern genau 60 Felder. Sind alle Felder genau einmal belegt, liegt jedes Teil "
        "genau einmal, und umgekehrt. Darum darf man **die Teile** oder **die Felder** sekundär machen, ohne eine Lösung zu "
        "gewinnen oder zu verlieren (geprüft an den Lösungsmengen, soweit die Suche zu Ende läuft). Es ändert sich nur, aus "
        "welcher Menge die Suche ihr Item wählt; das ist das Thema von "
        "[item-wahl-demo](https://github.com/sebastian-hanisch/item-wahl-demo)."
    )
    zeilen = []
    for z in messungen()["bruecke"]:
        name = ("V in einer Lage" if z["v_fest"] else "alle Lagen von V") + (", geometrisch gestrichen" if z["gestrichen"] else "")
        zellen = [name, E.fmt_int(z["optionen"])]
        for modell in L.BRUECKE_MODELLE:
            x = z[modell]
            zellen.append(f"über {E.fmt_int(x['knoten'])} (abgebrochen)" if x["abgebrochen"] else E.fmt_int(x["knoten"]))
        zeilen.append(zellen)
    st.dataframe(V.frame(["Modell", "Optionen", "alle primär", "Teile sekundär", "Felder sekundär"], zeilen), hide_index=True,
                 width="stretch")
    st.caption("Knoten, kleinste Liste, Felder spaltenweise; vorgerechnet (Budget 20 000 000 Knoten).")

st.markdown("---")

# --- Experiment 3: streichen ------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Streichen, was in keiner Lösung vorkommt")
col_rect, col_regel = st.columns([1, 3])
with col_rect:
    e3 = selectbox("Brett", "e3", C.E3_RECTS, C.BRETT_LABELS, on_change=reset_cursor, args=("e3_lage",))
with col_regel:
    regel3 = st.radio("Streichregel", tuple(C.REGEL_LABELS), key="e3_regel", format_func=C.REGEL_LABELS.__getitem__,
                      horizontal=True, on_change=reset_cursor, args=("e3_lage",))
with st.spinner("Vier Suchen laufen (wenige Sekunden, je nach Rechner) …"):
    s3 = streich_werte(e3)
base, red = s3["regeln"]["keine"], s3["regeln"][regel3]
vorab = "" if e3 in C.E3_LIVE else " Knoten und Lösungen sind für dieses Brett **vorgerechnet**."
if e3 == "2x3":
    st.caption("2×3 mit L-Triominos (beliebig oft); die Teilgröße ist 3." + vorab)
else:
    st.caption("Das V-Teil liegt nur in seiner ersten Lage (auf den Rechtecken bricht das die Symmetrie, siehe "
               "Experiment 4); die Teilgröße ist 5." + vorab)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Optionen", E.fmt_int(red["optionen"]), delta=None if regel3 == "keine" else f"{red['optionen'] - base['optionen']:+}",
          delta_color="off")
m2.metric("Knoten", E.fmt_int(red["knoten"]), delta=None if regel3 == "keine" else f"{red['knoten'] - base['knoten']:+}",
          delta_color="inverse")
m3.metric("Lösungen", E.fmt_int(red["loesungen"]))
m4.metric("Lösungsmenge gleich wie ohne Streichen", "ja" if red["menge_gleich"] else "nein")
wahlen3 = None
tabelle_wahlen = messungen()["drei_wahlen"][e3] if e3 in C.E3_WAHL_RECTS else None
if tabelle_wahlen and regel3 != "keine":
    wahlen3 = {k: (tabelle_wahlen["keine"][k], tabelle_wahlen[regel3][k]) for k in L.WAHLEN}
show(E.verdict_streichen(C.BRETT_LABELS[e3], regel3, base, red, wahlen3))

basis3, g3 = gestrichen(e3, regel3)
weg = sorted(set(range(basis3.problem.n_options)) - g3.behalten)
col_lage, col_balken = st.columns([1, 1])
with col_lage:
    st.markdown("**Eine gestrichene Legung ansehen**")
    if not weg:
        st.info("Mit dieser Regel wird nichts gestrichen.")
    else:
        nummer = zeiger("e3_lage", len(weg), "Gestrichene Legung Nr.", "Nummer unter den gestrichenen Legungen.") - 1
        o = weg[nummer]
        lg = basis3.legungen[o]
        figur = (lg.felder, C.PIECE_COLORS[lg.teil], lg.teil, False)
        rot, leer, grund = [], None, ""
        if o in g3.geometrisch:
            rot = R.abgeschnitten(lg.felder, basis3.brett, L.TEILGROESSE[e3])
            groessen_text = " und ".join(str(len(x)) for x in rot)
            grund = (f"**Geometrie:** Neben dieser Legung liegt ein freies Gebiet mit {groessen_text} Feldern (rot), kein "
                     f"Vielfaches von {L.TEILGROESSE[e3]}. Es kann nie ganz gefüllt werden.")
        else:
            begruendung = g3.voraus[o]
            item = begruendung.item
            if item < len(basis3.brett.felder):
                leer = basis3.brett.felder[item]
                was = f"das Feld {leer[0] + 1}/{leer[1] + 1} (orange)"
            else:
                was = f"das Teil {basis3.teile[item - len(basis3.brett.felder)]}"
            grund = (f"**Vorausschau** (Runde {begruendung.runde}): Nach dieser Legung hätte {was} keine Option mehr.")
        st.plotly_chart(V.build_brett(basis3.brett, [figur], gebiete=rot, leer_feld=leer), width="stretch",
                        key=f"e3_brett_{e3}_{regel3}_{o}", **PLOT)
        st.markdown(f"Legung {nummer + 1} von {E.fmt_int(len(weg))} (Option O{o + 1}, Teil {lg.teil}). {grund}")
with col_balken:
    st.markdown("**Knoten je Streichregel** (kleinste Liste über alle Items)")
    namen = [C.REGEL_LABELS[k] for k in C.REGEL_LABELS]
    st.plotly_chart(V.build_balken(namen, [s3["regeln"][k]["knoten"] for k in C.REGEL_LABELS], C.REGEL_LABELS[regel3]),
                    width="stretch", key=f"e3_balken_{e3}_{regel3}", **PLOT)
    st.caption(f"Nur die Geometrie streicht {E.fmt_int(s3['nur_geometrisch'])} Legungen, nur die Vorausschau "
               f"{E.fmt_int(s3['nur_voraus'])}, beide jeweils für sich {E.fmt_int(s3['beide_einzeln'])}.")

st.markdown("**Dieselben Streichregeln unter drei festen Wahlen** (Knoten)")
if tabelle_wahlen:
    st.dataframe(V.frame(
        ["Streichregel"] + [C.WAHL_LABELS[k] for k in L.WAHLEN],
        [[C.REGEL_LABELS[r]] + [E.fmt_int(tabelle_wahlen[r][k]) for k in L.WAHLEN] for r in C.REGEL_LABELS]),
        hide_index=True, width="stretch")
    st.caption("Vorgerechnet. Die Wahl ist hier nur Messbedingung: Sie zeigt, dass die Wirkung eines Modellschritts von der "
               "Suche abhängt, die auf der Matrix läuft.")
else:
    st.caption("Diese Tabelle ist nur für das 3×20 und das 4×15 gemessen.")

st.markdown("---")

# --- Experiment 4: Symmetrie brechen ---------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Zur Symmetriebrechung einfach ein Teil festsetzen?")
st.caption("Eine **Bahn** sind die Lösungen, die durch Spiegeln oder Drehen des Bretts auseinander hervorgehen. Richtig "
           "gebrochen ist erst, wenn aus **jeder Bahn genau eine** Lösung übrig bleibt. Notwendige Probe (hier haben alle "
           "Bahnen die volle Größe): Lösungen mit Brechung × Zahl der Symmetrien = alle Lösungen. Die Anzahl allein genügt "
           "nicht.")
col_brett, col_regel, col_teil = st.columns([2, 3, 2])
with col_brett:
    e4 = selectbox("Brett (Symmetrie)", "e4", C.E4_BOARDS, C.BRETT_LABELS)
regeln4 = ["lage", "vertreter"]
if e4 != "2x4":
    regeln4.append("viertel")
if e4 == "8x8m":
    regeln4.append("achtel")
halte_gueltig("e4_regel", regeln4)
with col_regel:
    regel4 = st.radio("Regel", regeln4, key="e4_regel", format_func=C.BRECH_LABELS.__getitem__, horizontal=True)
teile4 = C.TEILE_2X4 if e4 == "2x4" else C.PENTO_TEILE
halte_gueltig("e4_teil", teile4, "T" if e4 == "2x4" else "V")
x_regel = regel4 in ("viertel", "achtel")
with col_teil:
    teil4 = selectbox("Teil", "e4_teil", teile4, C.TEIL_LABELS_2X4 if e4 == "2x4" else {},
                      disabled=x_regel, help="Die Viertel- und Achtel-Regel schränken immer das X-Teil ein.")
teil_wirksam = "X" if x_regel else teil4
with st.spinner("Die Suche läuft …"):
    grund4, p4, info4 = brech_daten(e4, regel4, teil_wirksam)
if e4 not in C.E4_LIVE:
    st.caption(f"Dieses Brett ist **vorgerechnet**: Schon die Suche ohne Brechung braucht "
               f"{E.fmt_int(grund4['knoten'])} Knoten.")
hist = {int(k): int(v) for k, v in p4["treffer"]}
m1, m2, m3, m4 = st.columns(4)
m1.metric("Lösungen mit Brechung", E.fmt_int(p4["loesungen"]), delta=f"Soll {E.fmt_int(grund4['bahnen'])}", delta_color="off")
m2.metric(f"× {grund4['gruppe']} Symmetrien", E.fmt_int(p4["loesungen"] * grund4["gruppe"]),
          delta=f"ohne Brechung {E.fmt_int(grund4['loesungen'])}", delta_color="off")
m3.metric("Bahnen genau einmal", f"{E.fmt_int(hist.get(1, 0))} von {E.fmt_int(grund4['bahnen'])}")
m4.metric("Knoten", E.fmt_int(p4["knoten"]), delta=f"{p4['knoten'] - grund4['knoten']:+} gegen ohne Brechung",
          delta_color="inverse")
regel_text = f"{teil_wirksam}: {C.BRECH_LABELS[regel4]}" if not x_regel else C.BRECH_LABELS[regel4]
show(E.verdict_brechung(C.BRETT_LABELS[e4], regel_text, p4["loesungen"], grund4["bahnen"], grund4["gruppe"],
                        grund4["loesungen"], p4["treffer"], p4["bedingung"]))

col_bed, col_selbst = st.columns([3, 2])
with col_bed:
    st.markdown("**Die hinreichende Bedingung**")
    if regel4 == "lage":
        st.markdown(f"Teil {teil4} kommt auf diesem Brett in **{info4['lagen']}** Lagen vor, das Brett hat "
                    f"**{grund4['gruppe']}** Symmetrien. Die erste-Lage-Regel ist begründet richtig, wenn die Symmetrien die erste "
                    f"Lage auf genau diese Lagen abbilden, jede einmal: "
                    f"**{'erfüllt' if p4['bedingung'] else 'nicht erfüllt'}**.")
    elif regel4 == "vertreter":
        st.markdown(f"Von den {info4['legungen']} Legungen des Teils {teil4} bildet eine Symmetrie (außer der Identität) "
                    f"**{info4['selbstsymmetrisch']}** auf sich selbst ab. Die Vertreter-Regel ist begründet richtig, wenn es "
                    f"keine solche gibt: **{'erfüllt' if p4['bedingung'] else 'nicht erfüllt'}**.")
    else:
        st.markdown("Für die Viertel- und die Achtel-Regel gibt es hier keine Bedingung; nur die Zählung zeigt, ob sie stimmt. "
                    "Ein X, dessen Mittelfeld auf einer Mittellinie (oder Diagonale) liegt, wird von einer Spiegelung auf sich "
                    f"selbst abgebildet; das X hat auf diesem Brett **{info4['selbstsymmetrisch']}** selbstsymmetrische "
                    "Legungen.")
    st.markdown("Symmetrien dieses Bretts: " + ", ".join(grund4["symmetrien"]) + ".")
    st.dataframe(V.frame(["Treffer je Bahn", "Zahl der Bahnen"], [[str(k), E.fmt_int(v)] for k, v in sorted(hist.items())]),
                 hide_index=True, width="content")
with col_selbst:
    if info4["beispiel_selbstsymmetrisch"]:
        st.markdown(f"**Eine selbstsymmetrische Legung von {teil_wirksam}**")
        pf_brett = B.BRETTER[e4]
        felder = [tuple(f) for f in info4["beispiel_selbstsymmetrisch"]]
        st.plotly_chart(V.build_brett(pf_brett, [(felder, C.PIECE_COLORS[teil_wirksam], teil_wirksam, False)]),
                        width="stretch", key=f"e4_selbst_{e4}_{teil_wirksam}", **PLOT)
    else:
        st.caption(f"Teil {teil_wirksam} hat auf diesem Brett keine selbstsymmetrische Legung.")

violated = hist != {1: grund4["bahnen"]}
st.markdown("**Eine Bahn ansehen:** " + ("die erste, die nicht genau einmal übrig bleibt." if violated else
                                         "die erste Bahn; sie bleibt wie jede genau einmal übrig."))
beispiel = p4["beispiel"]
breit = B.BRETTER[e4].cols >= 12
spalten_zahl = 2 if breit else 4
for start in range(0, len(beispiel), spalten_zahl):
    spalten = st.columns(spalten_zahl)
    for k, spalte in enumerate(spalten):
        if start + k >= len(beispiel):
            break
        text, bleibt = beispiel[start + k]
        with spalte:
            st.markdown(("✅ **bleibt**" if bleibt else "✖️ fällt weg") + f" · {grund4['symmetrien'][start + k]}")
            st.plotly_chart(V.build_gitter(text, blass=not bleibt, hoehe=150 if breit else 230), width="stretch",
                            key=f"e4_bahn_{e4}_{regel4}_{teil_wirksam}_{start + k}", **PLOT)

with st.expander("Alle Teile auf diesem Brett im Vergleich (vorgerechnet)"):
    gb = messungen()["brechen"][e4]

    def zelle(x):
        ganz = dict((int(k), int(v)) for k, v in x["treffer"]) == {1: gb["bahnen"]}
        marke = ("✓ begründet" if x["bedingung"] else "✓ ohne Begründung") if ganz else "✗"
        return f"{E.fmt_int(x['loesungen'])} {marke}"

    st.dataframe(V.frame(
        ["Teil", "Lagen", "selbstsymmetrische Legungen", "Lösungen, erste Lage", "Knoten, erste Lage",
         "Lösungen, je Bahn ein Vertreter", "Knoten, je Bahn ein Vertreter"],
        [[t, str(d["lagen"]), str(d["selbstsymmetrisch"]), zelle(d["lage"]), E.fmt_int(d["lage"]["knoten"]),
          zelle(d["vertreter"]), E.fmt_int(d["vertreter"]["knoten"])] for t, d in gb["teile"].items()]),
        hide_index=True, width="stretch")
    st.caption(f"Soll: {E.fmt_int(gb['bahnen'])} Lösungen (Zahl der Bahnen). ✓ heißt: jede Bahn genau einmal. Ohne Brechung "
               f"{E.fmt_int(gb['loesungen'])} Lösungen mit {E.fmt_int(gb['knoten'])} Knoten.")

gp = messungen()["gegenprobe"]
st.caption(f"Gegenprobe an {E.fmt_int(gp['aufgaben'])} Zufallsaufgaben mit kleinen Teilen (vorgerechnet): Unter ihrer "
           f"Bedingung war die Vertreter-Regel in {E.fmt_int(gp['vertreter_mit_richtig'])} von {E.fmt_int(gp['vertreter_mit'])} "
           f"Fällen richtig (jede Bahn genau einmal), die erste-Lage-Regel in {E.fmt_int(gp['lage_mit_richtig'])} von "
           f"{E.fmt_int(gp['lage_mit'])}. Ohne Bedingung stimmte wenigstens die Anzahl in "
           f"{E.fmt_int(gp['vertreter_ohne_anzahl'])} von {E.fmt_int(gp['vertreter_ohne'])} bzw. "
           f"{E.fmt_int(gp['lage_ohne_anzahl'])} von {E.fmt_int(gp['lage_ohne'])} Fällen.")

st.markdown("---")

# --- Experiment 5: welches Teil, wie viel Suche --------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Welches Teil, wie viel Suche?")
st.caption("Nur Brechungen, die begründet richtig sind: je Bahn ein Vertreter für ein Teil ohne selbstsymmetrische Legung. "
           "Alle Werte vorgerechnet.")
col_brett5, col_teil5 = st.columns([2, 2])
with col_brett5:
    e5 = selectbox("Brett", "e5", C.E5_BOARDS, C.BRETT_LABELS)
w5 = messungen()["brechen"][e5]
richtige = L.richtige_teile(w5)
halte_gueltig("e5_teil", richtige, "V")
with col_teil5:
    teil5 = st.selectbox("Teil (nur begründet richtige)", richtige, key="e5_teil")
je_teil = {t: w5["teile"][t]["vertreter"]["knoten"] for t in richtige}
linie = w5["knoten"] / w5["gruppe"]
m1, m2, m3 = st.columns(3)
m1.metric(f"Knoten mit {teil5}", E.fmt_int(je_teil[teil5]), delta=f"{je_teil[teil5] - w5['knoten']:+} gegen ohne Brechung",
          delta_color="inverse")
m2.metric("Knoten ohne ÷ mit Brechung", E.fmt_dec(E.faktor(w5["knoten"], je_teil[teil5])))
m3.metric("Lösungen ohne ÷ mit Brechung", str(w5["gruppe"]))
folge = sorted(je_teil, key=lambda t: (je_teil[t], t))
st.plotly_chart(V.build_balken(folge, [je_teil[t] for t in folge], teil5, linie=linie,
                               linie_text=f"ohne Brechung ÷ {w5['gruppe']} = {E.fmt_int(round(linie))}"),
                width="stretch", key=f"e5_balken_{e5}_{teil5}", **PLOT)
show(E.verdict_teil(C.BRETT_LABELS[e5], w5["knoten"], w5["gruppe"], je_teil, teil5))
if e5 != "8x8m":
    v_lage = w5["teile"]["V"]["lage"]
    st.caption(f"Die in Experiment 3 verwendete Wahl „V nur in der ersten Lage“ ist hier ebenfalls richtig und braucht "
               f"{E.fmt_int(v_lage['knoten'])} Knoten. Auf dem 8×8-Brett ohne Mitte ist sie falsch (Experiment 4).")

st.markdown("---")

# --- Kernfrage -------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Welche Matrix beschreibt dieselbe Aufgabe, und was kostet das?")
d_sek, d_fuell = damen_werte(8, "sekundaer"), damen_werte(8, "fuell")
s320 = streich_werte("3x20")
fest320 = messungen()["drei_wahlen"]["3x20"]
v88 = messungen()["brechen"]["8x8m"]
st.dataframe(V.frame(
    ["Modellschritt", "gleiche Lösungen?", "Wirkung"],
    [["Diagonalen genau statt höchstens einmal", "nein",
      f"8 Damen: {E.fmt_int(damen_werte(8, 'primaer').loesungen)} statt {E.fmt_int(d_sek.loesungen)} Stellungen"],
     ["dazu je Diagonale eine Füll-Option", "dieselben Damenstellungen",
      f"{E.fmt_int(d_fuell.knoten)} statt {E.fmt_int(d_sek.knoten)} Knoten"],
     ["3×20 geometrisch streichen", "ja", f"{E.fmt_int(s320['regeln']['keine']['knoten'])} → "
      f"{E.fmt_int(s320['regeln']['geometrisch']['knoten'])} Knoten (feste Reihenfolge: "
      f"{E.fmt_int(fest320['keine']['fest'])} → {E.fmt_int(fest320['geometrisch']['fest'])})"],
     ["3×20 mit der Vorausschau streichen", "ja", f"{E.fmt_int(s320['regeln']['keine']['knoten'])} → "
      f"{E.fmt_int(s320['regeln']['voraus']['knoten'])} Knoten bei weniger Optionen"],
     ["V in einer Lage auf 8×8 ohne Mitte", "doppelt gezählt",
      f"{E.fmt_int(v88['teile']['V']['lage']['loesungen'])} statt {E.fmt_int(v88['bahnen'])} Lösungen"]]),
    hide_index=True, width="stretch")
show(E.verdict_kern(d_sek.knoten, d_fuell.knoten, s320["regeln"]["keine"]["knoten"], s320["regeln"]["geometrisch"]["knoten"],
                    fest320["keine"]["fest"], fest320["geometrisch"]["fest"], v88["teile"]["V"]["lage"]["loesungen"],
                    v88["bahnen"]))

st.markdown("---")

# --- Grenzen -----------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    f"""
| Annahme | Was passiert, wenn sie nicht gilt | Wo es weitergeht |
|---|---|---|
| Die Wahlregel ist fest | Die Wirkung eines Modellschritts ändert sich mit ihr: Das geometrische Streichen spart beim 3×20 je nach Wahl sehr verschieden viele Knoten (Experiment 3) | [Welches Item zuerst?]({REPO}item-wahl-demo) |
| Alle Teile sind gleich groß | Die geometrische Regel braucht das; bei verschiedenen Größen müsste sie prüfen, welche Feldzahlen die restlichen Teile füllen können (hier nicht gebaut) | die Vorausschau braucht keine Geometrie |
| Gleiche Restaufgaben werden neu durchsucht | Die Suche merkt sich nichts | [Merken gleicher Restaufgaben]({REPO}ueberdeckung-merken-demo) |
| Ein Item ist belegt oder nicht | Nebenbedingungen wie „gleiche Farbe am Rand“ brauchen mehr als primär und sekundär | [Farben]({REPO}ueberdeckung-farben-demo) |
| Genau einmal oder höchstens einmal | Soll ein Item zwei- bis dreimal vorkommen, reicht das nicht | [Vielfachheiten]({REPO}ueberdeckung-vielfachheiten-demo) |
| Die Symmetrie ist die des Bretts | Symmetriebrechung in SAT-Modellen und beim Erzeugen von Graphen arbeitet anders | [symmetrie-brechen]({REPO}symmetrie-brechen-demo), [isomorphieausschluss]({REPO}isomorphieausschluss-demo), [Bahnen zählen]({REPO}burnside-polya-demo) |
"""
)
st.caption("Gemessen sind diese Bretter, diese Nummerierung und die Zähleinheit Knoten. Knoten sind keine Laufzeit.")

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben** Items $I = P \cup S$ (primär $P$, sekundär $S$) und Optionen $o \subseteq I$, jede mit mindestens einem primären
Item. **Gesucht** alle Mengen $X$ von Optionen mit

$$\sum_{o \in X,\; i \in o} 1 = 1 \quad (i \in P)$$

$$\sum_{o \in X,\; i \in o} 1 \le 1 \quad (i \in S)$$

**Füll-Optionen.** Macht man ein sekundäres Item $s$ primär und fügt die Option $\{s\}$ hinzu, entspricht jede Lösung des alten
Modells genau einer des neuen (die Füll-Option kommt genau dann dazu, wenn $s$ frei war). Die Lösungen bleiben dieselben, die
Suche nicht unbedingt: $s$ kann jetzt gewählt werden.

**Geometrisches Streichen.** Haben alle Teile $k$ Felder und belegt die Legung $o$ die Felder $F_o$, dann liegt in jeder
Lösung mit $o$ jedes weitere Teil ganz in einem zusammenhängenden Gebiet $R$ des Restbretts. Also gilt für jedes solche
Gebiet

$$|R| \equiv 0 \pmod k$$

Verletzt $o$ das, kommt $o$ in keiner Lösung vor.

**Vorausschau.** Sei $O$ die aktuelle Optionsmenge. Die Option $o$ kommt in keiner Lösung vor, wenn es ein primäres Item
$i \notin o$ gibt, für das jede Option mit $i$ ein Item mit $o$ teilt. Solche Optionen werden entfernt, bis keine mehr da ist.

**Symmetrie.** $G$ sei die Gruppe der Symmetrien des Bretts. $G$ wirkt auf die Lösungen, die Bahn einer Lösung $X$ ist

$$GX = \{\, gX : g \in G \,\}$$

**Je Bahn ein Vertreter** für das Teil $Q$, das genau einmal liegt. Bildet keine nichttriviale Symmetrie eine Legung $q$ von
$Q$ auf sich ab ($gq \ne q$ für alle $g \ne \mathrm{id}$), so sind die Legungen $gq$ alle verschieden. Dann sind auch die
Lösungen $gX$ alle verschieden (jede legt $Q$ anders), und genau eine von ihnen legt $Q$ an den Vertreter. Also gilt

$$|\{\text{Lösungen mit Brechung}\}| \cdot |G| = |\{\text{alle Lösungen}\}|$$

**Erste Lage.** Sei $\lambda(q)$ die Lage (Form ohne Verschiebung) der Legung $q$. Bilden die auf dem Brett möglichen Lagen
von $Q$ eine einzige Bahn, auf der $G$ ohne Fixpunkt wirkt (so viele Lagen wie Symmetrien), so gibt es zu jeder Lösung $X$
genau ein $g$ mit $\lambda(gq) = \lambda_0$, also gilt dieselbe Gleichung. Beide Bedingungen sind **hinreichend, nicht
notwendig**: Eine Regel kann auf einem Brett richtig zählen, ohne dass sie erfüllt sind.

**Literatur.** D. E. Knuth, *Dancing Links*, arXiv cs/0011047 (2000): n Damen mit sekundären Diagonalen (dort auch: die vier
Eck-Diagonalen dürfen entfallen) und eine X-Einschränkung beim 8×8-Brett ohne Mitte. Lösungszahlen der n Damen: OEIS A000170.
Zur Modellierung der Pentominos: D. E. Knuth, TAOCP, Vorabheft zu Dancing Links (2019), hier nicht eingesehen.
        """
    )

sync_query_params({"e1": e1, "e2_n": n, "e2_art": art, "e3": e3, "e3_regel": regel3, "e4": e4, "e4_teil": teil4,
                   "e4_regel": regel4, "e5": e5, "e5_teil": teil5})

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Exakte Überdeckung: von der Suche zu den Kosten](https://sebastianhanisch.net/konzepte-exakte-ueberdeckung.html)."
)
