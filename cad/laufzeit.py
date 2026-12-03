"""
Laufzeit je Build-Schritt. build.py ruft nach jedem Abschnitt schritt("Name") und am Ende speichern().
Ergebnis: ausgabe/Laufzeit.md (dieser Lauf) und ausgabe/laufzeit_verlauf.csv (alle Läufe, zum Vergleichen).
Welche Funktionen die Zeit kosten: python profil.py
"""
import time
from datetime import datetime

_start = _letzt = time.perf_counter()
SCHRITTE = []


def schritt(name):
    global _letzt
    jetzt = time.perf_counter()
    SCHRITTE.append((name, jetzt - _letzt))
    _letzt = jetzt


def gesamt():
    return time.perf_counter() - _start


def speichern(ordner):
    summe = gesamt()
    zeilen = [f"# Laufzeit build.py – {datetime.now():%d.%m.%Y %H:%M}", "",
              f"Gesamt **{summe:.0f} s**", "", "| Schritt | Sekunden | Anteil |", "|---|---:|---:|"]
    zeilen += [f"| {n} | {s:.1f} | {100 * s / summe:.0f} % |" for n, s in SCHRITTE]
    (ordner / "Laufzeit.md").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    verlauf = ordner / "laufzeit_verlauf.csv"
    neu = not verlauf.exists()
    with verlauf.open("a", encoding="utf-8") as f:
        if neu:
            f.write("zeit;gesamt_s;" + ";".join(n for n, _ in SCHRITTE) + "\n")
        f.write(f"{datetime.now():%Y-%m-%d %H:%M};{summe:.1f};" + ";".join(f"{s:.1f}" for _, s in SCHRITTE) + "\n")
    print(f"Laufzeit {summe:.0f} s -> {ordner / 'Laufzeit.md'}")
