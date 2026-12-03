"""
Profil des ganzen Builds:  python profil.py   (dauert etwas länger als build.py)
Schreibt ausgabe/profil.prof und ausgabe/Profil.md: die teuersten Funktionen dieses Projekts (Gesamtzeit inkl.
Aufrufe darin) und die teuersten Einzelfunktionen überhaupt (meist OpenCascade).
"""
import cProfile
import pstats
import runpy
from pathlib import Path

HIER = Path(__file__).parent
AUS = HIER / "ausgabe"


def tabelle(stats, schluessel, filter_eigene, n=30):
    eintraege = []
    for (datei, zeile, name), (_, aufrufe, eigen, kum, _) in stats.stats.items():
        if filter_eigene and HIER.name not in datei.replace("\\", "/").split("/")[-2:-1]:
            continue
        eintraege.append((kum if schluessel == "kum" else eigen, aufrufe, f"{Path(datei).name}:{zeile} {name}"))
    eintraege.sort(reverse=True)
    return ["| Sekunden | Aufrufe | Funktion |", "|---:|---:|---|"] + \
        [f"| {s:.1f} | {a} | `{f}` |" for s, a, f in eintraege[:n]]


if __name__ == "__main__":
    prof = cProfile.Profile()
    prof.runcall(runpy.run_path, str(HIER / "build.py"), run_name="__main__")
    prof.dump_stats(str(AUS / "profil.prof"))
    st = pstats.Stats(str(AUS / "profil.prof"))
    md = ["# Profil build.py", "", "## Eigene Funktionen (Gesamtzeit inkl. Aufrufe darin)", ""]
    md += tabelle(st, "kum", True)
    md += ["", "## Teuerste Einzelfunktionen (nur eigene Zeit)", ""] + tabelle(st, "eigen", False, 20)
    (AUS / "Profil.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Profil -> {AUS / 'Profil.md'}")
