# Modellieren: Was kommt in die Matrix? – Streamlit-Demo

<!-- TODO nach dem Deploy: direkt hierher den Live-Link setzen (Leerzeile davor und danach):
**[→ Demo live ausprobieren](https://sebastianhanisch-ueberdeckung-modellieren-demo.streamlit.app/)** -->

Konzept-Demo der Reihe „Exakte Überdeckung und Dancing Links“ für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Sie setzt an der Wurzel [algorithmus-x-demo](https://github.com/sebastian-hanisch/algorithmus-x-demo) und an [item-wahl-demo](https://github.com/sebastian-hanisch/item-wahl-demo) an: Dort ist die Matrix gegeben und gedreht wird die Wahl des Items; hier bleibt die Wahlregel fest, und gedreht wird, **was in der Matrix steht**. Auf denselben Modellen bauen [ueberdeckung-merken-demo](https://github.com/sebastian-hanisch/ueberdeckung-merken-demo), [ueberdeckung-farben-demo](https://github.com/sebastian-hanisch/ueberdeckung-farben-demo) und [ueberdeckung-vielfachheiten-demo](https://github.com/sebastian-hanisch/ueberdeckung-vielfachheiten-demo) auf.

Die Beispiele wachsen von L-Triominos auf einem 2×3-Brett (von Hand nachrechenbar) über drei kleine Teile auf 2×4 bis zu den zwölf Pentominos; dazu n Damen.

## Warum dieses Problem

Dieselbe Aufgabe lässt sich in verschiedene Matrizen übersetzen. Manche beschreiben dasselbe und kosten die Suche verschieden viel, andere beschreiben unbemerkt eine andere Aufgabe. Beim Brechen von Symmetrien zählt man mit einer falschen Regel zu viel oder zu wenig, ohne dass die Suche es merkt.

**Kernfrage:** Welche Matrix beschreibt dieselbe Aufgabe, und was kostet das?

**Kurz gesagt** (Zähleinheit Knoten, Standardregel): Beim Pentomino 3×20 mit V in einer Lage senkt das Streichen jeder Legung, die ein Gebiet mit nicht durch 5 teilbarer Feldzahl abschneidet, die Knoten bei gleicher Lösungsmenge von 21 802 auf 1 258 (17-fach). Mit fester Item-Folge ist es nur das 1,40-Fache, beim Verzweigen nur über Felder ebenso, und auf 4×15 bis 6×10 mit der kürzesten Liste das 1,29- bis 1,47-Fache. Eine allgemeine Vorausschau, die ebenfalls nur lösungsfreie Optionen streicht, macht den 3×20-Baum sogar größer (32 605 Knoten). Auf eine Symmetriebrechung ist erst Verlass, wenn sie begründet oder nachgezählt ist: Ein Teil in einer Lage festzusetzen, zählt je nach Teil und Brett richtig, zählt Lösungen doppelt, verliert welche oder beides. Das gilt für diese Aufgaben, diese Nummerierung und diese Wahlregeln.

## Modell

* **Items** und **Optionen** (so nennt es Knuth; OR-Texte führen Items als Zeilen und Optionen als Spalten einer 0/1-Matrix). Jede Option ist eine Menge von Items. **Primäre** Items müssen in einer Lösung genau einmal vorkommen, **sekundäre** höchstens einmal.
* **Standardregel:** das offene primäre Item mit der kürzesten Liste, bei Gleichstand die kleinste Item-Nummer; Optionen in Nummernfolge; eine leere Liste beendet den Zweig. Welches Item man wählt, ist hier nur Messbedingung. **Knoten** = gesetzte Optionen, ohne die Wurzel.
* **Nummerierung:** Pflasterungen: Felder spaltenweise (bei den Rechtecken die kurze Seite zuerst), danach die Teile, bei den Pentominos alphabetisch. Optionen je Teil: Lagen in sortierter Folge, dann Ankerzeile, dann Ankerspalte. Beim 2×3 mit L-Triominos sind nur die Felder Items, das Teil darf beliebig oft liegen; in allen anderen Pflasterungen hat jedes Teil ein eigenes Item. n Damen: erst die Reihen, dann die Spalten, dann die Diagonalen.
* **Brettsymmetrien:** die Drehungen und Spiegelungen, die das Brett samt Löchern auf sich abbilden (Rechteck: 4, 8×8 ohne die vier Mittelfelder: 8). Eine **Bahn** sind die Lösungen, die durch sie auseinander hervorgehen.
* **„V in einer Lage“** (Vergleichsmodell in Experiment 3 und die Brechung der Rechtecke in dieser Reihe): Das V-Teil bekommt nur seine erste Lage. Das ist auf den vier nicht quadratischen Rechtecken eine richtige Symmetriebrechung, **auf dem quadratischen 8×8 ohne Mitte nicht** (130 statt 65 Lösungen).

Formeln und die Begründungen stehen im Expander „📐 Mathematische Formulierung“ der App.

## Methodik

| Baustein | Was er tut |
|---|---|
| Algorithmus X auf Bitmasken | die Suche (`xmd_core.py`, aus der Wurzel-Demo kopiert) |
| Füll-Option | eine Option mit genau einem Item; damit darf ein primäres Item „leer“ bleiben |
| geometrisch streichen | eine Legung fällt weg, wenn sie ein freies Gebiet abschneidet, dessen Feldzahl kein Vielfaches der Teilgröße ist (alle Teile gleich groß) |
| Vorausschau | eine Option fällt weg, wenn nach ihrer Wahl ein primäres Item keine Option mehr hat; wiederholt bis zum Fixpunkt. Eigene einfache Regel; Knuths Vorverarbeitung ist hier nicht nachgebaut |
| Brechen, erste Lage | ein Teil nur in der ersten auf dem Brett vorkommenden Lage |
| Brechen, je Bahn ein Vertreter | von jeder Bahn der Legungen eines Teils bleibt die mit der kleinsten sortierten Feldliste |
| Brechen, X-Mittelfeld im Viertel / Achtel | das Mittelfeld des X-Teils nur im linken oberen Viertel (Mittellinien eingeschlossen) bzw. beim Quadrat im Achtel mit der Diagonale |
| Prüfung | alle Lösungen ohne Brechung in Bahnen zerlegt; gezählt wird, wie oft jede Bahn mit Brechung übrig bleibt |

**Hinreichende Bedingungen:** Die Vertreter-Regel ist richtig, wenn keine Legung des Teils durch eine Symmetrie außer der Identität auf sich selbst abgebildet wird. Die erste-Lage-Regel ist richtig, wenn die Symmetrien die erste Lage auf genau die auf dem Brett möglichen Lagen abbilden, jede einmal. Beides ist hinreichend, nicht notwendig.

**Live oder vorgerechnet:** Die Damen, das Streichen auf 2×3 und 3×20 und die Brechungen auf 2×4 und 3×20 rechnet die App selbst. Das Streichen auf 4×15 bis 6×10, die Tabelle der drei Wahlen, die Brücke zur Itemwahl, die Brechungen auf 4×15, 5×12 und 8×8 ohne Mitte, der Vergleich aller Teile und die Gegenprobe an Zufallsaufgaben liegen in `xmd_messungen.json` (Erzeuger `tools/xmd_make_messungen.py`, mit `--check`) und sind in der App so gekennzeichnet. Alle Werte sind ganzzahlige Zählungen, ohne Zeiten.

## Befunde (gemessen, keine Behauptungen)

### A. Modellgrößen (aus den gebauten Instanzen)

| Aufgabe | primär | sekundär | Optionen |
|---|---|---|---|
| 8 Damen | 16 (Reihen, Spalten) | 30 (Diagonalen) | 64 |
| Sudoku, leer | 324 | 0 | 729 |
| Domino 8×8 | 64 | 0 | 112 |
| Pentomino 3×20 / 4×15 / 5×12 / 6×10, alle Lagen | 72 (60 Felder, 12 Teile) | 0 | 1 236 / 1 696 / 1 936 / 2 056 |
| dieselben, V in einer Lage | 72 | 0 | 1 182 / 1 618 / 1 846 / 1 960 |
| Pentomino 8×8 ohne Mitte | 72 | 0 | 1 568 |

### B. Genau einmal oder höchstens einmal: n Damen (vollständige Suche)

| n | Diagonalen sekundär: Knoten | primär mit Füll-Optionen: Knoten (davon Damen-Knoten) | primär ohne Füll-Optionen | Diagonalen weggelassen: Knoten / Lösungen |
|---|---|---|---|---|
| 4 | 16 | 41 (20) | 1 Knoten, 0 Lösungen | 64 / 24 |
| 6 | 110 | 218 (138) | 1 Knoten, 0 Lösungen | 1 956 / 720 |
| 8 | 1 198 | 3 032 (2 049) | 1 Knoten, 0 Lösungen | 109 600 / 40 320 |
| 10 | 16 447 | 47 840 (35 117) | 1 Knoten, 0 Lösungen | nicht gerechnet |

* **Primär ist falsch:** Es gibt 2n − 1 Diagonalen je Richtung, aber nur n Damen (gemessen für n = 4 bis 10: keine Lösung).
* **Weglassen ist eine andere Aufgabe:** n! Turmstellungen (nachgezählt für n = 4 bis 8).
* **Füll-Optionen** geben dieselben Damenstellungen, aber für n = 4 bis 10 das 1,98- bis 2,91-Fache an Knoten (4 Damen: 41 statt 16). Auch ohne die Knoten, die nur eine Diagonale füllen, bleiben es für jedes dieser n mehr. Eine Deutung (die kürzeste Liste verzweigt nun auch über Diagonalen) ist nicht gemessen. Mit Füll-Optionen hat die Matrix 30 (n = 4) bis 138 (n = 10) statt 16 bis 100 Optionen.
* Die vier **Eck-Diagonalen** (je nur eine Option) dürfen entfallen (so bei Knuth 2000): gleiche Lösungen und **gleiche Knotenzahl** für n = 4 bis 10.

### C. Sekundär, ohne die Lösungen zu ändern (3×20)

Zwölf Teile zu je fünf Feldern füllen genau 60 Felder; darum ändert es die Lösungsmenge nicht, die Teile **oder** die Felder sekundär zu machen (an den Lösungsmengen geprüft, wo die Suche zu Ende läuft). Es ändert sich nur, aus welchen Items die Suche wählt; das ist die Frage von [item-wahl-demo](https://github.com/sebastian-hanisch/item-wahl-demo). Knoten, kürzeste Liste, Budget 20 000 000:

| Modell | Optionen | alle primär | Teile sekundär | Felder sekundär |
|---|---|---|---|---|
| alle Lagen von V | 1 236 | 32 575 | 62 248 | über 20 000 000 (abgebrochen) |
| alle Lagen von V, geometrisch gestrichen | 728 | 4 750 | 40 349 | 44 872 |
| V in einer Lage | 1 182 | 21 802 | 27 292 | über 20 000 000 (abgebrochen) |
| V in einer Lage, geometrisch gestrichen | 716 | 1 258 | 19 527 | 11 617 |

Mit allen Lagen von V sinkt das 3×20 durch das geometrische Streichen von 32 575 auf 4 750 Knoten (6,86-fach). „Felder sekundär ist besser als Teile sekundär“ gilt nach dem Streichen nur mit V in einer Lage (11 617 gegen 19 527), nicht mit allen Lagen (44 872 gegen 40 349).

**Vergleich mit zugeschriebenen Knotenzahlen:** Fünf Werte für das 3×20 werden Knuths TAOCP-Vorabheft zu Dancing Links (2019) zugeschrieben; es ist hier nicht eingesehen. Unsere Zählung ergibt diese fünf Werte, wenn die Felder zeilenweise (entlang der langen Seite) nummeriert und die Wurzel mitgezählt wird: 32 644 (alle Lagen, alle primär), 61 851 (alle Lagen, Teile sekundär), 21 805 (V in einer Lage), 1 243 (V in einer Lage, gestrichen) und 19 306 (V in einer Lage, gestrichen, Teile sekundär). Weitere Werte, die dem Vorabheft zugeschrieben werden, sind hier nicht alle getroffen oder nachgerechnet.

### D. Streichen, was in keiner Lösung vorkommt (V in einer Lage)

In allen vier Rechtecken ergibt jede Regel dieselbe **Lösungsmenge** (nicht nur dieselbe Zahl), und jede gestrichene Option kommt in keiner Lösung vor. Optionen / Knoten, kürzeste Liste:

| Rechteck | ohne | geometrisch | Vorausschau | geometrisch, dann Vorausschau | nur geometrisch / nur Vorausschau gestrichen |
|---|---|---|---|---|---|
| 3×20 | 1 182 / 21 802 | 716 / 1 258 | 1 003 / 32 605 | 680 / 1 162 | 323 / 36 |
| 4×15 | 1 618 / 380 445 | 1 375 / 258 701 | 1 447 / 264 427 | 1 339 / 242 951 | 108 / 36 |
| 5×12 | 1 846 / 871 975 | 1 719 / 674 979 | 1 678 / 646 428 | 1 678 / 646 428 | 0 / 41 |
| 6×10 | 1 960 / 1 625 066 | 1 835 / 1 166 840 | 1 789 / 1 145 879 | 1 789 / 1 145 879 | 0 / 46 |

* **3×20: 179 Optionen weniger, 50 % mehr Knoten** (Vorausschau). Weniger Optionen verkleinern die Suche mit der kürzesten Liste nicht immer.
* Auf 5×12 und 6×10 streicht die Vorausschau alles, was die Geometrie streicht, und mehr.
* 2×3 mit L-Triominos: Die Geometrie streicht 4 der 8 Legungen (jede schneidet Gebiete mit 1 und 2 Feldern ab), die Vorausschau dieselben 4; Knoten 5 → 4, 2 Lösungen.

**Die Wirkung hängt an der Wahlregel.** Knoten unter drei festen Wahlen, hier für die geometrische Regel (die App zeigt alle vier Streichregeln):

| Brett, Wahl | ohne Streichen | geometrisch gestrichen | Verhältnis |
|---|---|---|---|
| 3×20, kürzeste Liste über alle Items | 21 802 | 1 258 | 17,33 |
| 3×20, feste Item-Folge | 39 046 | 27 808 | 1,40 |
| 3×20, kürzeste Liste nur über Felder | 27 292 | 19 527 | 1,40 |
| 4×15, kürzeste Liste über alle Items | 380 445 | 258 701 | 1,47 |
| 4×15, feste Item-Folge | 834 419 | 761 210 | 1,10 |
| 4×15, kürzeste Liste nur über Felder | 458 066 | 448 077 | 1,02 |

Über beide Bretter, die drei Wahlen und die drei Streichregeln sind es 18 Fälle; in 4 davon braucht die Suche nach dem Streichen **mehr** Knoten als vorher: die Vorausschau am 3×20 mit der kürzesten Liste (32 605 statt 21 802) und nur über Felder (36 005 statt 27 292), am 4×15 nur über Felder mit der Vorausschau (502 319 statt 458 066) und mit beiden Regeln (482 307 statt 458 066). Mit fester Item-Folge hat die Vorausschau am 3×20 weniger Knoten (37 212 statt 39 046).

### E. Symmetriebrechung

Volle Lösungsmengen und ihre Bahnen: 3×20: 8 Lösungen in 2 Bahnen, 4×15: 1 472 in 368, 5×12: 4 040 in 1 010, 8×8 ohne Mitte: 520 in 65. Alle Bahnen haben die volle Größe (4 bzw. 8). (Zum Vergleich: 2, 368 und 1 010 Pflasterungen bis auf Symmetrie werden Knuths Vorabheft zugeschrieben, nicht eingesehen; unsere Zählung ergibt dieselben Werte. 65 und 520 beim 8×8 ohne Mitte nach Knuth 2000.)

**Erste-Lage-Regel**, Lösungen je Teil (Soll in Klammern). „richtig“ heißt: jede Bahn genau einmal.

| Brett (Soll) | richtig | nur doppelt gezählt | nur verloren | beides: Bahnen fehlen und andere doppelt |
|---|---|---|---|---|
| 3×20 (2) | L, N, V, W, Y; P (ohne Begründung) | I 8, T 4, X 8 | F 0, U 0, Z 0 | – |
| 4×15 (368) | V, W | I 1 472, X 1 472 | F 248, L 259, N 318, P 227, Y 343 | T 558, U 302, Z 486 |
| 5×12 (1 010) | V, W | X 4 040 | F 758, L 663, N 741, P 759, Y 871 | I 3 144, T 1 564, U 1 050, Z 1 424 |
| 8×8 ohne Mitte (65) | F, L, N, P, Y | I 260, T 130, U 130, V 130, W 130, X 520, Z 130 | – | – |

* Von 48 Kombinationen (12 Teile, 4 Bretter) sind 15 richtig; 14 davon erfüllen die Bedingung, eine nicht: **P auf dem 3×20** (8 Lagen bei 4 Symmetrien) trifft dort jede Bahn genau einmal. Auf dem 4×15 liefert dieselbe Regel 227 statt 368. **Ein richtiges Ergebnis an einem Brett beweist die Regel nicht.**
* **Die Anzahl allein täuscht:** U auf dem 5×12 zählt 1 050 statt 1 010, verliert dabei aber 485 Bahnen und zählt 525 doppelt. In 7 der 48 Fälle fehlen Bahnen, während andere doppelt vorkommen.
* **Auf dem quadratischen Brett zählt V in der ersten Lage jede Bahn doppelt** (130 statt 65): 8 Symmetrien, aber V hat nur 4 Lagen.

**X-Mittelfeld im Viertel:** 3×20: 4 statt 2; 4×15: 402 statt 368; 5×12: 1 308 statt 1 010; 8×8 ohne Mitte: 130 statt 65, im Achtel (mit Diagonale) 91 statt 65. In allen fünf Fällen geht keine Bahn verloren, aber manche bleiben doppelt. Beim 5×12 kann das nur die Mittelreihe sein (zwölf Spalten haben keine Mittelspalte). Diese Falle am 5×12 samt einem ergänzten sekundären Item wird Knuths Vorabheft zugeschrieben (nicht eingesehen). Knuth (2000) bricht das 8×8 ohne Mitte mit einer X-Einschränkung samt Zusatzbedingung an P und erhält 65.

**Vertreter-Regel:** Von den 48 Kombinationen haben 33 keine selbstsymmetrische Legung; dort bleibt jede Bahn genau einmal übrig. Von den übrigen 15 zählt die Regel in 13 zu viel und in 2 richtig (I und T am 3×20). Verloren geht bei dieser Regel nie eine Bahn: Aus jeder Lösung lässt sich durch eine Symmetrie eine mit Vertreter machen.

**Gegenprobe an Zufallsaufgaben** (600 lösbare Aufgaben mit kleinen Teilen auf Brettern bis 5×6, teils mit Löchern, mindestens zwei Symmetrien; Zufalls-Seed 20261125, SplitMix64): Unter ihrer Bedingung war die Vertreter-Regel in 1 338 von 1 338 Fällen richtig (jede Bahn genau einmal), die erste-Lage-Regel in 444 von 444. Ohne Bedingung stimmte wenigstens die Anzahl in 460 von 1 410 (Vertreter) bzw. 99 von 2 304 (erste Lage) Fällen.

### F. Welches Teil, wie viel Suche?

Ist keine Lösung selbst symmetrisch (so auf diesen Brettern), teilt eine richtige Brechung die Zahl der Lösungen genau durch die Gruppengröße. Die Knotenzahl sinkt auf den Pentomino-Brettern bei jeder gemessenen richtigen Brechung weniger stark (auf dem kleinen 2×4 erreicht T als Vertreter genau ein Viertel: 12 → 3 Knoten). Mit V in einer Lage fallen die Lösungen auf ein Viertel, die Knoten auf 1/1,49 (3×20: 32 575 → 21 802), 1/2,22 (4×15: 845 437 → 380 445) bzw. 1/2,59 (5×12: 2 257 139 → 871 975). Nur begründet richtige Brechungen (Vertreter-Regel, Teile ohne selbstsymmetrische Legung):

| Brett | wenigste Knoten (Teil) | meiste Knoten (Teil) | Knotenzahl sinkt auf 1/… |
|---|---|---|---|
| 3×20 | 9 739 (Y) | 22 380 (W) | 1/1,46 bis 1/3,34 |
| 4×15 | 253 572 (Y) | 376 447 (V) | 1/2,25 bis 1/3,33 |
| 5×12 | 627 207 (W) | 868 743 (V) | 1/2,60 bis 1/3,60 |
| 8×8 ohne Mitte (8 Symmetrien) | 48 202 (P) | 119 496 (N) | 1/2,42 bis 1/6,00 |

**V ist auf 4×15 und 5×12 die teuerste begründet richtige Vertreter-Brechung und auf 3×20 die zweitteuerste.** Die beste Wahl ist hier erst nach dem Messen bekannt; eine Vorhersageregel gibt es in dieser Demo nicht.

## Ehrliche Grenzen

* Alle Zahlen sind an selbst gewählten Aufgaben, mit dieser Nummerierung und diesen Wahlregeln gezählt. Knoten sind keine Laufzeit; die Demo vergleicht keine Sekunden.
* Die geometrische Regel setzt gleich große Teile voraus. Die Vorausschau ist eine einfache eigene Regel; stärkere Vorverarbeitung ist nicht gemessen.
* Füll-Optionen sind nur an den n Damen untersucht, redundante zusätzliche Items gar nicht.
* Die Brechungen sind auf dem 6×10 nicht gemessen. „V ist am teuersten“ gilt nur für 4×15 und 5×12.
* Die hinreichenden Bedingungen folgen aus dem kurzen Argument im 📐-Expander; zusätzlich sind sie an den 48 Pentomino-Fällen und an Zufallsaufgaben geprüft (kein maschinell geprüfter Beweis).
* Das Modellieren dieser Aufgaben ist Lehrbuchstoff.

## Befunde und Korrekturen gegenüber früheren Rechnungen

* **Die Anzahl der Lösungen sagt nicht, ob Bahnen fehlen oder doppelt vorkommen.** Eine frühere Einteilung nach der Anzahl allein (zu viele oder zu wenige) war zu grob: In 7 von 48 Fällen der erste-Lage-Regel fehlen Bahnen und gleichzeitig sind andere doppelt (Tabelle in E), etwa U auf dem 4×15 mit 302 statt 368 Lösungen: 217 Bahnen verloren und 151 doppelt.
* **P auf dem 3×20 stimmt nicht nur in der Anzahl,** sondern trifft dort jede Bahn genau einmal. Begründet ist die Regel dort trotzdem nicht.
* **Die 17-fache Wirkung des Streichens ist ein Zusammenspiel** mit der freien Wahl der kürzesten Liste; mit fester Item-Folge oder nur über Felder sind es 1,40.
* **„V in einer Lage“ ist keine allgemeine Brechung:** richtig auf den vier Rechtecken, falsch auf dem 8×8 ohne Mitte.

## Code-Struktur des Kerns

`xmd_core.py` (Algorithmus X auf Bitmasken), `xmd_instanzen.py` (Aufgabenbauer), `xmd_symmetrie.py` (Gleichheit von Pflasterbildern, hier nur als Gegenprobe in den Tests) und `xmd_rng.py` (SplitMix64) sind Kopien aus [algorithmus-x-demo](https://github.com/sebastian-hanisch/algorithmus-x-demo), geändert ist nur das Modul-Präfix; `tests/test_kopie.py` vergleicht sie mit der Quelle (übersprungen, wenn die Quelle nicht neben diesem Ordner liegt). Die Beschreibung der Schnittstelle (`Problem`, `solve`, `trace`, Wahlregeln) steht in der README der Wurzel-Demo.

Eigene Module für das Modellieren, jede Regel als eigene Funktion: `xmd_brett.py` (Brett, Symmetrien, freie Gebiete), `xmd_formen.py` (Legungen und Pflasterungen), `xmd_modelle.py` (Damen-Fassungen, sekundär machen, Pentomino, Sudoku), `xmd_streichen.py` (Geometrie, Vorausschau), `xmd_brechen.py` (Regeln, Bedingungen, Bahnen), `xmd_zufall.py` (Zufallsaufgaben der Gegenprobe), `xmd_laeufe.py` (Messläufe für App und Werkzeug).

## Tests

283 Tests, Laufzeit seriell rund drei Minuten:

* **Handrechnung je Einheit** an den kleinen Brettern 2×3 und 2×4 (`test_brett_formen.py`, `test_modelle_streichen.py`, `test_brechen.py`).
* **Orakel** (`test_oracle_ueberdeckung_modellieren.py`): ein eigener Löser auf Mengen und alle Teilmengen bzw. das Kreuzprodukt der Legungen; Streichregeln auf Zufallsaufgaben und Zufallsbrettern mit gleicher Lösungsmenge; n Damen gegen OEIS A000170 und alle n-Teilmengen der Felder; Bahnen und Treffer je Bahn gegen das Drehen und Spiegeln ganzer Bilder; die Gegenprobe der Brechungsregeln.
* **Eigenschaften** (`test_eigenschaften_ueberdeckung_modellieren.py`): Spiegeln des Bretts ändert die Lösungszahl nicht; die Vorausschau hängt nicht an der Optionsfolge; Streichen lösungsfreier Optionen kann die Knoten in beide Richtungen ändern; sekundäre Items mit nur einer Option dürfen entfallen.
* **Randfälle, Verdikte, Presets, Layout, AppTest** (jede Aufgabe, jedes Brett, jede Regel und jedes Teil), Kopier-Test.
* **Claims** (`test_claims.py`): die Zahlen dieser README. Live nachgerechnet werden Modellgrößen, Damen, 2×3, 3×20, die drei Wahlen am 3×20, die Brechungen auf 2×4, 3×20 und 8×8 ohne Mitte (ausgewählte Teile), die veröffentlichten Knotenzahlen, die Brücke ohne die abgebrochenen Läufe, die ersten 40 Aufgaben der Gegenprobe und die gestrichenen Optionsmengen aller Rechtecke. Die Knotenzahlen auf 4×15, 5×12 und 6×10, die Gegenprobe mit 600 Aufgaben und die beiden Läufe bis zum Budget werden aus `xmd_messungen.json` geprüft; `python tools/xmd_make_messungen.py --check` rechnet alles neu (einige Minuten).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App mit fünf Experimenten |
| `xmd_core.py` | Kern: Algorithmus X (Kopie) |
| `xmd_instanzen.py` | Aufgabenbauer (Kopie) |
| `xmd_symmetrie.py` | Pflasterbilder vergleichen (Kopie, Gegenprobe) |
| `xmd_rng.py` | SplitMix64 (Kopie) |
| `xmd_brett.py` | Bretter, Symmetrien, freie Gebiete |
| `xmd_formen.py` | Legungen und Pflasterungen |
| `xmd_modelle.py` | Modellfassungen |
| `xmd_streichen.py` | die beiden Streichregeln |
| `xmd_brechen.py` | Symmetriebrechung und Prüfung |
| `xmd_zufall.py` | Zufallsaufgaben der Gegenprobe |
| `xmd_laeufe.py` | Messläufe für App und Werkzeug |
| `xmd_evaluation.py` | Aufgaben der Anzeige, Verdikte als reine Funktionen |
| `xmd_visualization.py` | Plotly-Abbildungen |
| `xmd_pdf_export.py` | PDF zu Experiment 1 |
| `xmd_constants.py` | Beschriftungen, Grenzen, Farben, Presets |
| `xmd_presets.py` | Permalink, Presets, abhängige Auswahlfelder |
| `xmd_layout.py` | fester Kopf |
| `xmd_messungen.json` | vorgerechnete Zählungen |
| `tools/xmd_make_messungen.py` | Erzeuger der vorgerechneten Werte mit `--check` |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit; dazu pytest |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

* Ein Regler für die Wahlregel: Welches Item man nimmt, ist die Frage von [item-wahl-demo](https://github.com/sebastian-hanisch/item-wahl-demo). Die drei Wahlen stehen nur als Tabelle da.
* Merken gleicher Restaufgaben ([ueberdeckung-merken-demo](https://github.com/sebastian-hanisch/ueberdeckung-merken-demo)), Farben ([ueberdeckung-farben-demo](https://github.com/sebastian-hanisch/ueberdeckung-farben-demo)), Vielfachheiten ([ueberdeckung-vielfachheiten-demo](https://github.com/sebastian-hanisch/ueberdeckung-vielfachheiten-demo)).
* Symmetriebrechung außerhalb von Überdeckungsmodellen: dazu [symmetrie-brechen-demo](https://github.com/sebastian-hanisch/symmetrie-brechen-demo) (SAT) und [isomorphieausschluss-demo](https://github.com/sebastian-hanisch/isomorphieausschluss-demo) (Graphen erzeugen); Bahnen allgemein zählt [burnside-polya-demo](https://github.com/sebastian-hanisch/burnside-polya-demo). Deren Zahlen stehen hier nicht daneben, ihre Zähleinheiten sind andere.
* Dominobretter dienen nur als Beispiel für die Übersetzung; ihre Zählverfahren zeigen [kasteleyn-demo](https://github.com/sebastian-hanisch/kasteleyn-demo) und [frontier-diagramm-demo](https://github.com/sebastian-hanisch/frontier-diagramm-demo). Baumgrößen schätzt [knuth-schaetzer-demo](https://github.com/sebastian-hanisch/knuth-schaetzer-demo).
* Ein Zufalls-Seed-Regler: Die App würfelt nicht.

## Lokal ausführen

Entwickelt und getestet mit Python 3.14; die CI läuft mit Python 3.12.

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, pandas und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Exakte Überdeckung: von der Suche zu den Kosten](https://sebastianhanisch.net/konzepte-exakte-ueberdeckung.html).
