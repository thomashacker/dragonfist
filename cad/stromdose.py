"""
Anschlussdose am Kabel: Netzteilkabel kommt an einem Ende rein, das Kistenkabel geht am anderen raus. Beide werden
in runden Durchführungen doppelt geklemmt (Wand + Rippe, der Deckel drückt von oben). Innen eine Tasche, in der die
zwei Wago 221 Rücken an Rücken stehen (Öffnungen nach oben), zur halben Höhe eingesteckt; der Elko steckt senkrecht
oben drin, darüber und daneben Platz für die Adern, links und rechts je ein Durchgang. Unterteil + Deckel, 4 Schrauben 2,5 × 16.
python stromdose.py -> ausgabe/druck/stromdose_*.stl, ausgabe/bilder/stromdose.png
"""
from pathlib import Path

from build123d import Pos, Rot, export_stl

import parameter as P
from modell import quader, zyl_y, zyl_z

KABEL = {"netz": 6.0, "kiste": 4.0}    # gemessen: Netzteilkabel, Kabel zur Kiste
KLEMM = 0.8                           # so viel kleiner als das Kabel: der Deckel klemmt
ELKO = (10, 25)                       # gemessen: Ø, Höhe über der Wago-Oberkante
W, BODEN, DECKEL, LIPPE = 2.2, 2.0, 2.5, 1.5
WX, WY, WZ = P.WAGO
S = P.SPIEL
TX, TY, TZ = WX + 2 * S, 2 * WZ + 2 * S, WY / 2       # Tasche: zwei stehende Wagos Rücken an Rücken, halbe Höhe tief
RAND, GANG = 2.0, 8.0                 # Wand der Tasche, Durchgang je Seite
IX = TX + 2 * RAND + 2 * GANG
Y_TASCHE = 7.0                        # Biegeraum zwischen Rippe und Tasche, je Seite
Y_KLEMM = 10.0                        # Zone zwischen Wand und Rippe
IY = 2 * (Y_KLEMM + Y_TASCHE) + TY
IH = WY + ELKO[1] + 3
AX, AY, AZ = IX + 2 * W, IY + 2 * W, BODEN + IH
OHR, PILOT, DURCH = 8, 2.0, 2.9
OHREN = [(sx * (AX / 2 + OHR / 2 - 1), y) for sx in (-1, 1) for y in (OHR / 2, AY - OHR / 2)]
KX = {"netz": -(TX / 2 + RAND + GANG / 2), "kiste": 0.0}
KY = {"netz": (0, W + Y_KLEMM), "kiste": (AY - W - Y_KLEMM, AY)}   # Wand bis Rippe
T0 = W + Y_KLEMM + Y_TASCHE                                         # Taschenanfang in y


def _achse(name):
    return BODEN + WY + 4 + KABEL[name] / 2           # knapp über den Wago-Öffnungen


def _durchfuehrung(name, y0, y1):
    """U-Kerbe: unten rund um das Kabel, darüber offen bis zur Deckelkante."""
    d, x, z = KABEL[name] - KLEMM, KX[name], _achse(name)
    return zyl_y(x, y0, y1, z, d) + quader(x - d / 2, x + d / 2, y0, y1, z, AZ + 1)


def _klemmstellen(name):
    ya, yb = KY[name]
    return ((0, W), (yb - 2, yb)) if ya == 0 else ((AY - W, AY), (ya, ya + 2))


def unterteil():
    f = quader(-AX / 2, AX / 2, 0, AY, 0, AZ)
    for x, y in OHREN:
        f += zyl_z(x, y, 0, AZ, OHR) + quader(min(x, 0), max(x, 0), y - OHR / 2, y + OHR / 2, 0, AZ)
        f -= zyl_z(x, y, AZ - 14, AZ + 1, PILOT)
    f -= quader(-IX / 2, IX / 2, W, AY - W, BODEN, AZ + 1)
    f += quader(-TX / 2 - RAND, TX / 2 + RAND, T0 - RAND, T0 + TY + RAND, BODEN, BODEN + TZ) \
        - quader(-TX / 2, TX / 2, T0, T0 + TY, BODEN, BODEN + TZ + 1)                    # Tasche
    for name in KABEL:
        wand, rippe = _klemmstellen(name)
        f += quader(-IX / 2, IX / 2, *rippe, BODEN, AZ - LIPPE - 0.5)
        for y0, y1 in (wand, rippe):
            f -= _durchfuehrung(name, y0 - 0.5, y1 + 0.5)
    return f


def deckel():
    f = quader(-AX / 2, AX / 2, 0, AY, AZ, AZ + DECKEL)
    for x, y in OHREN:
        f += zyl_z(x, y, AZ, AZ + DECKEL, OHR) + quader(min(x, 0), max(x, 0), y - OHR / 2, y + OHR / 2, AZ, AZ + DECKEL)
        f -= zyl_z(x, y, AZ - 1, AZ + DECKEL + 1, DURCH)
    f += quader(-IX / 2 + S, IX / 2 - S, W + S, AY - W - S, AZ - LIPPE, AZ) \
        - quader(-IX / 2 + S + 1.5, IX / 2 - S - 1.5, W + S + 1.5, AY - W - S - 1.5, AZ - LIPPE - 1, AZ)
    for name in KABEL:
        d, x, z = KABEL[name] - KLEMM, KX[name], _achse(name)
        for y0, y1 in _klemmstellen(name):
            f += quader(x - d / 2 + S, x + d / 2 - S, y0, y1, z + d / 2, AZ)                 # Zunge klemmt von oben
    return f


def druckteile():
    """Unterteil offen nach oben, Deckel flach mit den Zungen nach oben."""
    return [("stromdose_unterteil", unterteil()), ("stromdose_deckel", Pos(0, 0, AZ + DECKEL) * Rot(180, 0, 0) * deckel())]


def bilder(teile):
    import pyvista as pv
    from vorschau import BILDER, netz
    from modell import teil
    p = pv.Plotter(off_screen=True, window_size=(1400, 1000))
    p.set_background((0.93, 0.93, 0.95))
    for form, rgb in teile:
        m = netz(teil(form, "x", "druck"), 0.3)
        p.add_mesh(m, color=rgb, specular=0.3)
        p.add_mesh(m.extract_feature_edges(35), color=(0.3, 0.3, 0.33), line_width=1)
    p.camera_position = [(-110, -120, 150), (0, AY / 2, AZ / 2 + 8), (0, 0, 1)]
    f = BILDER / "stromdose.png"
    p.screenshot(str(f))
    print("->", f)


if __name__ == "__main__":
    u, d = unterteil(), deckel()
    druck = Path(__file__).parent / "ausgabe" / "druck"
    druck.mkdir(parents=True, exist_ok=True)
    export_stl(u, str(druck / "stromdose_unterteil.stl"), tolerance=0.02, angular_tolerance=0.1)
    export_stl(Rot(180, 0, 0) * d, str(druck / "stromdose_deckel.stl"), tolerance=0.02, angular_tolerance=0.1)
    print(f"außen {AX:.1f} x {AY:.1f} x {AZ + DECKEL:.1f} mm, {(u.volume + d.volume) / 1000 * 1.24:.0f} g")
    wagos = [(quader(-WX / 2, WX / 2, T0 + S + k * WZ, T0 + S + (k + 1) * WZ - 0.3, BODEN, BODEN + WY), (0.9, 0.9, 0.85))
             for k in (0, 1)]
    elko = (zyl_z(-6, T0 + TY / 2, BODEN + WY, BODEN + WY + ELKO[1], ELKO[0]), (0.2, 0.3, 0.7))
    kabel = [(zyl_y(KX[n], -15 if n == "netz" else AY - 20, 20 if n == "netz" else AY + 15, _achse(n), KABEL[n]),
              (0.1, 0.1, 0.1)) for n in KABEL]
    bilder([(u, (0.25, 0.25, 0.28)), (Pos(0, 0, 40) * d, (0.85, 0.45, 0.1)), elko] + wagos + kabel)
