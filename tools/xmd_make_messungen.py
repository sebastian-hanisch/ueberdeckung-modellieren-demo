"""Erzeugt die vorgerechneten Werte `xmd_messungen.json` (Zählungen, keine Zeiten).

    python tools/xmd_make_messungen.py            rechnet alles neu und schreibt die Datei
    python tools/xmd_make_messungen.py --check    rechnet alles neu und vergleicht mit der Datei (Rückgabe 1 bei Abweichung)

Dauer: einige Minuten (die Brechungen auf 5×12 und die beiden Läufe bis zum Budget sind die größten Posten)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import xmd_constants as C  # noqa: E402
import xmd_laeufe as L  # noqa: E402
import xmd_zufall as Z  # noqa: E402

DATEI = ROOT / "xmd_messungen.json"
GEGENPROBE_AUFGABEN = 600


def rechne(melde) -> dict:
    werte: dict = {"streichen": {}, "drei_wahlen": {}, "brechen": {}}
    for key in ("2x3", "3x20", "4x15", "5x12", "6x10"):
        werte["streichen"][key] = L.streich_werte(key)
        melde(f"streichen {key}")
    for key in C.E3_WAHL_RECTS:
        werte["drei_wahlen"][key] = L.drei_wahlen(key)
        melde(f"drei Wahlen {key}")
    werte["bruecke"] = L.bruecke()
    melde("Brücke 3×20")
    werte["quelle"] = [{"v_fest": v, "gestrichen": g, "modell": m, "knoten_mit_wurzel": L.knoten_wie_quelle(v, g, m)}
                       for v, g, m, _ in L.QUELLE_WERTE]
    melde("Knotenzahlen wie in der Quelle")
    for key in L.BRECH_BRETTER:
        werte["brechen"][key] = L.brech_werte(key, melde)
        melde(f"brechen {key} fertig")
    werte["gegenprobe"] = Z.lauf(GEGENPROBE_AUFGABEN)
    melde("Gegenprobe an Zufallsaufgaben")
    return werte


def als_text(werte: dict) -> str:
    return json.dumps(werte, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def unterschiede(alt, neu, pfad="") -> list:
    if isinstance(alt, dict) and isinstance(neu, dict):
        out = []
        for k in sorted(set(alt) | set(neu)):
            if k not in alt or k not in neu:
                out.append(f"{pfad}/{k}: nur auf einer Seite")
            else:
                out += unterschiede(alt[k], neu[k], f"{pfad}/{k}")
        return out
    if isinstance(alt, list) and isinstance(neu, list) and len(alt) == len(neu):
        return [u for i, (a, b) in enumerate(zip(alt, neu)) for u in unterschiede(a, b, f"{pfad}/{i}")]
    return [] if alt == neu else [f"{pfad}: Datei {alt!r}, neu {neu!r}"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="nur vergleichen, nichts schreiben")
    args = parser.parse_args()
    start = time.time()

    def melde(text):
        print(f"[{time.time() - start:6.0f} s] {text}", flush=True)

    neu = json.loads(als_text(rechne(melde)))
    if args.check:
        alt = json.loads(DATEI.read_text(encoding="utf-8"))
        fehler = unterschiede(alt, neu)
        for zeile in fehler[:30]:
            print(zeile)
        print(f"--check: {len(fehler)} Abweichungen, {time.time() - start:.0f} s")
        return 1 if fehler else 0
    DATEI.write_bytes(als_text(neu).encode("utf-8"))
    print(f"{DATEI.name} geschrieben, {time.time() - start:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
