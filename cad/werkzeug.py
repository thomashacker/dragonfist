"""
Prüfungen, die man gern vergisst: kommt das Werkzeug an jede Schraube, und druckt jedes Teil ohne Stützen?
Module melden jede Schraubstelle mit stelle(); build.py schreibt ERGEBNIS und druckbar() in den Bericht.
"""
import numpy as np
from build123d import Cylinder, Plane, Pos

BIT = (7.0, 25.0)         # kurzer Bit vor dem Halter: Ø, Länge
HALTER = (13.0, 40.0)     # Bithalter am Akkuschrauber dahinter
MASCHINE = (50.0, 150.0)  # Futter und Gehäuse des Akkuschraubers dahinter
LANG = (7.0, 150.0)       # langer Bit (1/4"-Schaft) direkt im Futter
UEBERHANG_MAX = 5.0       # cm² Fläche steiler als 50° über dem Bett, ab dem die Lage nicht stimmt

ERGEBNIS = {}             # Zeile -> benötigtes Spezialwerkzeug oder None


def _zylinder(kopf, r, d, von, bis):
    ebene = Plane(origin=tuple(np.array(kopf) + r * von), z_dir=tuple(r))
    return ebene * Pos(0, 0, (bis - von) / 2) * Cylinder(d / 2, bis - von)


def stelle(teil, form, kopf, richtung, schraube):
    """Prüft, ob Akkuschrauber mit Bithalter oder wenigstens ein langer Bit vom Schraubenkopf frei nach außen kommt."""
    r = np.array(richtung, float) / np.linalg.norm(richtung)
    trifft = lambda *z: (form & _zylinder(kopf, r, *z)).volume > 0.5
    h = BIT[1] + HALTER[1]
    if not (trifft(BIT[0], 0.5, BIT[1]) or trifft(HALTER[0], BIT[1], h) or trifft(MASCHINE[0], h, h + MASCHINE[1])):
        return
    if trifft(LANG[0], 0.5, LANG[1]) or trifft(MASCHINE[0], LANG[1], LANG[1] + MASCHINE[1]):
        ERGEBNIS[f"!! {teil}: {schraube} – kein Werkzeug kommt an den Kopf"] = None
    else:
        ERGEBNIS[f"OK {teil}: {schraube} nur mit langem Bit"] = f"langer Bit {LANG[1]:.0f} mm, Schaft unter {LANG[0]:.0f} mm"


def druckbar(form):
    """Auflage, schräger Überhang (> 50°, braucht Stützen) und waagerechte Brücken in cm², Teil in Drucklage."""
    punkte, dreiecke = form.tessellate(0.2, 0.3)
    v = np.array([(p.X, p.Y, p.Z) for p in punkte])[np.array(dreiecke)]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    flaeche = np.linalg.norm(n, axis=1) / 2
    nz = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
    z0 = v[:, :, 2].min()
    bett = v[:, :, 2].max(axis=1) < z0 + 0.05
    frei = v[:, :, 2].min(axis=1) > z0 + 1.5                      # Rundungen direkt am Bett zählen nicht
    schraeg, bruecke = (nz < -0.77) & (nz > -0.99) & frei, (nz <= -0.99) & frei
    return flaeche[bett].sum() / 100, flaeche[schraeg].sum() / 100, flaeche[bruecke].sum() / 100
