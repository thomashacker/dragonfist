"""
Zwischenspeicher auf der Platte für teure, reine Formen (ohne Name und Farbe), als BREP.
Ein Eintrag gilt, solange sich die Quelldateien nicht ändern, von denen er abhängt:

    @auf_platte("modell.py", "parameter.py", "logo")
    def deckel_haelften(logo): ...

Löschen erzwingt neu rechnen: ausgabe/zwischenspeicher/
"""
import functools
import hashlib
import os
from pathlib import Path

HIER = Path(__file__).parent
ORDNER = HIER / "ausgabe" / "zwischenspeicher"


def _fingerabdruck(quellen):
    h = hashlib.sha1()
    for q in quellen:
        p = HIER / q
        for f in sorted(p.rglob("*") if p.is_dir() else [p]):
            if f.is_file():
                h.update(f.name.encode())
                h.update(f.read_bytes())
    return h.hexdigest()[:16]


def auf_platte(*quellen):
    def deko(funktion):
        @functools.lru_cache(maxsize=None)
        def huelle(*args):
            from build123d import export_brep, import_brep
            if os.environ.get("OHNE_ZWISCHENSPEICHER"):               # zum Vergleichen: alles frisch rechnen
                return funktion(*args)
            schluessel = f"{funktion.__name__}_{'_'.join(map(str, args))}_{_fingerabdruck(quellen)}"
            dateien = sorted(ORDNER.glob(f"{schluessel}_*.brep"))
            if dateien:
                ergebnis = [import_brep(str(f)) for f in dateien]
                return ergebnis[0] if dateien[0].stem.endswith("_einzeln") else tuple(ergebnis)
            ergebnis = funktion(*args)
            ORDNER.mkdir(parents=True, exist_ok=True)
            for alt in ORDNER.glob(f"{funktion.__name__}_{'_'.join(map(str, args))}_*.brep"):
                alt.unlink()                                       # alte Stände derselben Funktion weg
            if isinstance(ergebnis, (tuple, list)):
                for i, form in enumerate(ergebnis):
                    export_brep(form, str(ORDNER / f"{schluessel}_{i:03d}.brep"))
            else:
                export_brep(ergebnis, str(ORDNER / f"{schluessel}_einzeln.brep"))
            return tuple(ergebnis) if isinstance(ergebnis, list) else ergebnis
        return huelle
    return deko
