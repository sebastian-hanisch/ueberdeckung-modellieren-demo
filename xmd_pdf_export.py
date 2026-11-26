"""PDF-Bericht zu Experiment 1 (fpdf2, Kernschrift Helvetica): Aufgabe, Verdikt, die gewählte Option und die Modellgrößen.
Wird erst auf Klick erzeugt."""

from __future__ import annotations

from fpdf import FPDF

# Zeichen außerhalb von Latin-1, die die Kernschriften nicht können
ERSATZ = {"„": '"', "“": '"', "”": '"', "–": "-", "—": "-", "…": "...", "→": "->", "▶": "", "↗": "A", "↘": "B", "♛": "D",
          "€": "EUR"}


def latin1(text: str) -> str:
    for alt, neu in ERSATZ.items():
        text = text.replace(alt, neu)
    return text.encode("latin-1", "replace").decode("latin-1")


def build_pdf(aufgabe: str, verdikt: str, option: str, groessen: list) -> bytes:
    """`groessen`: Zeilen (Aufgabe, primäre Items, sekundäre Items, Optionen)."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(0, 8, latin1("Modellieren: Was kommt in die Matrix?"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for zeile in (f"Aufgabe: {aufgabe}", verdikt.replace("**", ""), f"Gezeigte Option: {option}"):
        pdf.multi_cell(0, 6, latin1(zeile), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 11)
    pdf.multi_cell(0, 6, latin1("Modellgrößen (aus den gebauten Instanzen gezählt)"), new_x="LMARGIN", new_y="NEXT")
    breiten = (86, 28, 28, 28)
    pdf.set_font("Helvetica", "B", 10)
    for breite, kopf in zip(breiten, ("Aufgabe", "primär", "sekundär", "Optionen")):
        pdf.cell(breite, 6, latin1(kopf), border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 10)
    for zeile in groessen:
        for breite, wert in zip(breiten, zeile):
            pdf.cell(breite, 6, latin1(str(wert)), border=1)
        pdf.ln()
    return bytes(pdf.output())
