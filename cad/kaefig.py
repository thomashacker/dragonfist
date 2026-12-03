"""
Modularer Sensorkäfig: ein Gitter, das einmal fest ins Holz geschraubt wird, und je Sensor ein steckbares Modul.
Platten-Koordinaten wie modell.py: Brettseite z=0, Strahlseite +Z, (x, y) = LED-Mitte = Strahlposition.

Modul: runder Turm, unten offene Tasche für das liegende Sensorgehäuse (das Holz hält es von unten), LED-Sitz und
weiter Lichtkanal. Seitlich eine Lasche mit einer Schraube ins Holz. Seitenkräfte (Schläge) nimmt der Schacht im
Gitter auf: Aussparung in der Platte plus Kragen; die Schraube hält das Modul nur im Schacht.
"""
import math

from build123d import Align, Plane, Pos, RectangleRounded, Text, extrude, fillet

import modell as M
import parameter as P
from modell import quader, zyl_z

S = P.SPIEL
LUFT = 0.2                   # Modul im Schacht je Seite
TUNNEL = 4.5                 # Lichtkanal (vorher 2,9): Test zeigte kein Übersprechen, mehr Toleranz gegen Verbiegen
HALS = 12.0                  # runder Hals über der Tasche (vorher 9,3 eckig)
LASCHE = (13.0, 12.0, 8.0)   # Länge quer, Breite, Höhe der Schraublasche (Loch 5 mm vor dem Ende: Bithalter frei vom Hals)
LOCH = P.SCHRAUBE_D          # Halbrund 4 × 16 wie am Gitter (vorhanden)
KRAGEN = (2.4, 3.0)          # Wand, Höhe über der Platte
INSEL = 1.5                  # Platte rund um den Kragen (Kanal und Kragenwände tragen mit)
R_AUSSEN = 3.0
KENNUNG_H, KENNUNG_TIEFE = 7.0, 0.6
KENNUNG_SCHRIFT = "C:/Windows/Fonts/ariblk.ttf"
AUGE, AUGE_ABSTAND = P.SCHRAUBAUGE_D, 1.5
DOME_Y = (94.0, 190.0)       # zwischen Kanal A und Nest bzw. Nest und Kanal B
FUGE_FREI = (2.0, P.SCHWALBE[0] + 2)    # Platz links / rechts der Fuge (Zapfen greift nach rechts)
SEITE_UMGEDREHT = set()      # (x, y) von Modulen, deren Lasche nach außen zeigt (für eine freie Trennfuge)


def _seite(x, y=None):
    """Lasche zur Fenstermitte hin."""
    s = -1 if x > 0 else 1
    return -s if (x, y) in SEITE_UMGEDREHT else s


def _koerper_xy(x, y, r):
    y0, y1, _, _ = M.gehaeuse_y(y, r)
    w = S + P.TURM_WAND
    return x - M.TURM_X / 2, x + M.TURM_X / 2, y0 - w, y1 + w


def _platte(x0, x1, y0, y1, z0, z1, r=R_AUSSEN):
    ebene = Plane.XY.offset(z0)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, 0) * extrude(ebene * RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)


def _lasche_xy(x, y, r):
    a0, a1, b0, b1 = _koerper_xy(x, y, r)
    s, (l, b, _) = _seite(x, y), LASCHE
    ym = (b0 + b1) / 2
    kante = a1 if s > 0 else a0
    lx0, lx1 = sorted((kante - s * 3, kante + s * l))
    return lx0, lx1, ym - b / 2, ym + b / 2, kante + s * (l - 5)


def modul(x, y, r):
    """Steckbares Sensormodul, aufrecht (Brettseite unten), so wird es auch gedruckt."""
    a0, a1, b0, b1 = _koerper_xy(x, y, r)
    y0, y1, kabel, _ = M.gehaeuse_y(y, r)
    sockel_h = M.TASCHE_H + P.TURM_WAND
    oben = lambda f, rad: fillet([k for k in f.edges() if k.bounding_box().min.Z > f.bounding_box().min.Z + 0.5], rad)
    form = oben(_platte(a0, a1, b0, b1, 0, sockel_h), 2)
    form += oben(zyl_z(x, y, 0, M.LEISTE_DICKE, HALS), 3)
    form += oben(zyl_z(x, y, sockel_h - 2, sockel_h + 3, M.TURM_X), 2.4)     # Verstärkung am Halsfuß: hier brach er
    lx0, lx1, ly0, ly1, lx = _lasche_xy(x, y, r)
    form += oben(_platte(lx0, lx1, ly0, ly1, 0, LASCHE[2], 4), 1.5)
    bx = P.SENSOR_BREITE / 2 + S
    led_oben = M.TASCHE_H + P.LED_UEBERSTAND
    form -= quader(x - bx, x + bx, y0 - S, y1 + S, -1, M.TASCHE_H)                       # Tasche, unten offen
    d = P.LED_DURCHMESSER + S
    for a, n in ((bx, 1), (d / 2, 2)):                                                   # Decke ohne Stützen: Schlitz, Quadrat, rund
        form -= quader(x - a, x + a, y - d / 2, y + d / 2, M.TASCHE_H - 0.5, M.TASCHE_H + n * P.SCHICHT)
    form -= zyl_z(x, y, M.TASCHE_H - 0.5, led_oben, d)                                   # LED-Sitz
    form -= zyl_z(x, y, led_oben - 0.5, M.LEISTE_DICKE + 1, TUNNEL)                      # Lichtkanal
    kb, kh = P.KABELKERBE
    aussen = kabel + r * (S + P.TURM_WAND + 1)
    form -= quader(x - kb / 2, x + kb / 2, min(kabel, aussen), max(kabel, aussen), -1, kh)  # Kabel raus
    form -= zyl_z(lx, (ly0 + ly1) / 2, -1, LASCHE[2] + 1, LOCH)
    ym = (y + r * M.TURM_X / 2 + (b1 if r > 0 else b0)) / 2
    t = Text(kennung(x, y, r), KENNUNG_H, font_path=KENNUNG_SCHRIFT, align=(Align.CENTER, Align.CENTER))
    return form - Pos(x, ym, sockel_h - KENNUNG_TIEFE) * extrude(t, KENNUNG_TIEFE + 1)


def kennung(x, y, r):
    """Form auf dem Sockel. Kabel vorne + Lasche links ist um 180° gedreht Kabel hinten + Lasche rechts: Form 1."""
    return "1" if r * _seite(x, y) > 0 else "2"


def schacht(x, y, r):
    """(Plus, Minus) fürs Gitter: Kragen um Modul und Lasche, Aussparung durch die Platte."""
    a0, a1, b0, b1 = _koerper_xy(x, y, r)
    lx0, lx1, ly0, ly1, _ = _lasche_xy(x, y, r)
    d, (w, h) = P.PLATTE_DICKE, KRAGEN
    innen = _platte(a0 - LUFT, a1 + LUFT, b0 - LUFT, b1 + LUFT, -1, d + h + 1) + \
        _platte(lx0 - LUFT, lx1 + LUFT, ly0 - LUFT, ly1 + LUFT, -1, d + h + 1, 4)
    k = insel_xy(x, y, r, w)
    aussen = _platte(*k, 0, d + h, R_AUSSEN + w)
    i = insel_xy(x, y, r, w + INSEL)
    aussen += _platte(*i, 0, d, R_AUSSEN + w + INSEL)
    _, _, kabel, _ = M.gehaeuse_y(y, r)
    kb = P.KABELKERBE[0]
    kanal = quader(x - kb / 2, x + kb / 2, min(kabel, kabel + r * 12), max(kabel, kabel + r * 12), -1, d + h + 1)  # bis aufs Holz: volle Kerbenhöhe
    return aussen, innen + kanal


def insel_xy(x, y, r, rand):
    a0, a1, b0, b1 = _koerper_xy(x, y, r)
    lx0, lx1, _, _, _ = _lasche_xy(x, y, r)
    return (min(a0, lx0) - LUFT - rand, max(a1, lx1) + LUFT + rand, b0 - LUFT - rand,
            min(b1 + LUFT + rand, M.TIEFE))


def module():
    """(x, y, r) aller Module einer Platte."""
    return [(x, y, M.richtung(y)) for y, xs in M.EBENEN for x in xs]


def _belegt(rand=0.0):
    """x-Bereiche aller Inseln je Ebene."""
    return {y: [insel_xy(x, y, r, KRAGEN[0] + INSEL + rand)[:2] for x, yy, r in module() if yy == y] for y, _ in M.EBENEN}


def _freie_fugen():
    grenze = max(P.DRUCKBETT) - 5 - M.LEISTE_X1
    links, rechts = FUGE_FREI
    return [t for t in range(int(-grenze), int(grenze) + 1)
            if all(t >= b + links or t + rechts <= a for xs in _belegt().values() for a, b in xs)]


def fuge():
    """Trennfuge des Gitters: frei von allen Inseln in beiden Ebenen, beide Stücke aufs Bett, so mittig wie möglich.
    Findet sich keine, wird die Lasche eines Moduls nach außen gedreht (das erste, das eine Fuge freigibt)."""
    if not _freie_fugen():
        for m in sorted(((x, y) for x, y, _ in module()), key=lambda m: abs(m[0])):
            SEITE_UMGEDREHT.add(m)
            if _freie_fugen():
                break
            SEITE_UMGEDREHT.discard(m)
    frei = _freie_fugen()
    if not frei:
        raise ValueError("Keine freie Trennfuge im Gitter")
    return min(frei, key=abs)


def _innen_rippen():
    return sorted(x for x in M.rippen_x() if abs(x) < max(M.rippen_x()) - 1)


def dome():
    """Deckelschrauben: auf der ersten und letzten inneren Rippe, diagonal versetzt."""
    innen = _innen_rippen()
    return [(innen[0], DOME_Y[0]), (innen[-1], DOME_Y[1])]


def schrauben():
    """Holzschrauben des Gitters: in den Lücken zwischen den Inseln auf beiden Streifen und auf den äußeren Rippen,
    alle an neuen Stellen (die alten Löcher liegen unter den Schächten bzw. in Rippenmitte)."""
    t = fuge()
    pts = []
    for y, xs in _belegt(AUGE_ABSTAND).items():
        kanten = sorted([(M.LEISTE_X0 + 14, M.LEISTE_X0 + 14)] + xs + [(M.LEISTE_X1 - 14, M.LEISTE_X1 - 14)])
        for (_, b), (a, _) in zip(kanten, kanten[1:]):
            if a - b >= AUGE:
                x = (a + b) / 2
                if not (t - FUGE_FREI[0] - AUGE / 2 < x < t + FUGE_FREI[1] + AUGE / 2):
                    pts.append((x, y))
    alt = (M.Y_A + M.Y_B) / 2
    pts += [(sx * max(M.rippen_x()), alt + dy) for sx in (-1, 1) for dy in (-28, 28)]
    innen = _innen_rippen()
    pts += [(innen[1], DOME_Y[1]), (innen[2], DOME_Y[0])]                      # zwei in der Mitte, versetzt zu den Domen
    return pts


def nest_rahmen():
    """Ring im Umriss des Nests: Nest einlegen, es sitzt sofort richtig, dann festschrauben. Innen bleiben die Rippen,
    auf denen das Nest liegt."""
    x0, x1, y0, y1 = M.nest_layout()["aussen"]
    d, (w, h), luft = P.PLATTE_DICKE, KRAGEN, 0.3
    aussen = _platte(x0 - luft - w, x1 + luft + w, y0 - luft - w, y1 + luft + w, 0, d + h, 3 + w)
    innen = quader(x0 - luft, x1 + luft, y0 - luft, y1 + luft, -1, d + h + 1)        # Nest hat eckige Ecken
    return aussen - innen


def pico_deckel_masse():
    """Pico-Deckel: ([Dach, Stege] als (x0, x1, y0, y1, z0, z1), Beine (x, y), Dachhöhe). Links offen fürs USB-Kabel."""
    bx0, bx1, by0, by1 = M.nest_layout()["board"]
    d, z_dach = 1.6, P.PLATTE_DICKE + P.NEST_BODEN + P.PICO_BOARD[2] + 0.3
    dx0 = bx0 + 8
    beine = [(-(bx1 + 6), by0 + 8), (bx1 + 6, by0 + 8), (bx1 + 6, by1 - 8)]
    stege = [(min(x, k), max(x, k), y - 3, y + 3, z_dach, z_dach + d)
             for x, y in beine for k in [dx0 + 3 if x < 0 else bx1 - 3]]
    return [(dx0, bx1 + 2, by0 + 2, by1 - 2, z_dach, z_dach + d)] + stege, beine, z_dach


def nest_hauben():
    """Deckel fürs Nest: je Seite eine Platte auf den Wago-Taschen (drückt die Wagos in die Taschen). Stützen nach oben
    lassen den Hauptdeckel die Platten festhalten, auch oben über Kopf. Das Pico-Board hält seine Tasche und der
    Hauptdeckel 3 mm darüber (ein eigenes Dach fände neben den Schraubklemmen keinen Halt).
    Platten-Koordinaten wie das Nest auf der Platte."""
    L = M.nest_layout()
    w, d = P.NEST_WAND, 1.6
    z_wand = P.PLATTE_DICKE + P.NEST_BODEN + P.NEST_HOEHE
    z_deckel = M.deckel_lage()[4] - 0.4
    beine = pico_deckel_masse()[1]
    teile = []

    def _stuetze(tx0, tx1, y, za, zb):
        """Stütze dort auf der Tasche, wo sie den Adern (oben und unten) und den Pico-Beinen am weitesten ausweicht."""
        import elektronik as E
        adern = [(a, b, w_["d"]) for w_ in E.adern_wege() for a, b in zip(w_["punkte"], w_["punkte"][1:])
                 if max(a[2], b[2]) > za]
        def frei(x):
            return min([E._abstand((x, y, za), (x, y, zb), a, b) - dd / 2 for a, b, dd in adern]
                       + [math.dist((x, y), q) - 3 for q in beine])
        return max(((x, y) for x in range(int(tx0 + 5), int(tx1 - 4))), key=lambda q: frei(q[0]))
    for seite in ("links", "rechts"):
        taschen = [L["wago"][(seite, b)] for b in ("5V", "GND")]
        x0, x1 = min(t[0] for t in taschen) - w, max(t[1] for t in taschen) + w
        y0, y1 = min(t[2] for t in taschen) - w, max(t[3] for t in taschen) + w
        form = _platte(x0, x1, y0, y1, z_wand, z_wand + d, 2)
        for tx0, tx1, ty0, ty1 in taschen:
            form += zyl_z(*_stuetze(tx0, tx1, (ty0 + ty1) / 2, z_wand + d, z_deckel), z_wand + d, z_deckel, 8)
        teile.append((f"Nest_Haube_Wagos_{seite}", form))
    (dach_box, *stege), beine, z_dach = pico_deckel_masse()
    dach = _platte(*dach_box, 4)
    for x, y in beine:                                           # steht auf den Wago-Hauben, Zapfen in deren Löcher
        dach += zyl_z(x, y, z_wand + d, z_dach + d, 6) + zyl_z(x, y, z_wand, z_wand + d, 2.6)
    for steg in stege:                                           # Stege auf Dachhöhe, über den Klemmen
        dach += quader(*steg)
    for i, (name, h) in enumerate(teile):
        for x, y in beine:
            teile[i] = (name, teile[i][1] - zyl_z(x, y, z_wand - 1, z_wand + d + 1, 3.0))
    teile.append(("Nest_Deckel_Pico", dach))
    return teile


def hauben_druck():
    """Drucklage: Platten flach, Stützen nach oben; Pico-Deckel mit dem Dach aufs Bett."""
    from build123d import Rot
    erg = []
    for name, f in nest_hauben():
        if "Pico" in name:
            f = Rot(180, 0, 0) * f
        bb = f.bounding_box()
        erg.append((name, Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * f))
    return erg


def werkzeug_pruefen(platte):
    """Werkzeugweg zu Gitter- und Modulschrauben mit allen Modulen an ihrem Platz."""
    import werkzeug as WZ
    alles = platte
    for x, y, r in module():
        alles += modul(x, y, r)
    for x, y in schrauben():
        WZ.stelle("Gitter", alles, (x, y, P.PLATTE_DICKE), (0, 0, 1), "Halbrund 4 × 16 ins Holz")
    for x, y, r in module():
        lx0, lx1, ly0, ly1, lx = _lasche_xy(x, y, r)
        WZ.stelle("Sensormodul", alles, (lx, (ly0 + ly1) / 2, LASCHE[2]), (0, 0, 1), "Halbrund 4 × 16 durch die Lasche")


def spiegel_pruefen():
    """Oben ist die Platte um Y gedreht: jeder Strahl und jeder Pfosten muss genau über seinem Gegenstück liegen."""
    from build123d import Rot
    unten = lambda x, y: (Pos(0, 0, M.T) * Pos(x, y, 0) * quader(-.01, .01, -.01, .01, -.01, .01)).bounding_box().center()
    oben = lambda x, y: (Pos(0, 0, M.AUSSEN_H - M.T) * Rot(0, 180, 0) * Pos(x, y, 0) *
                         quader(-.01, .01, -.01, .01, -.01, .01)).bounding_box().center()
    rund = lambda v: (round(v.X, 2), round(v.Y, 2))
    zeilen = []
    for name, pts in (("Strahlen", [(x, y) for x, y, _ in module()]), ("Pfosten", M.pfosten_xy())):
        u = sorted(rund(unten(x, y)) for x, y in pts)
        o = sorted(rund(oben(x, y)) for x, y in pts)
        zeilen.append(("OK " if u == o else "!! ") + f"{name} oben und unten deckungsgleich ({len(u)})")
    return zeilen


def modul_druckteile():
    """Gleiche Module zusammengefasst: (Name, Form auf dem Bett, Anzahl für beide Platten)."""
    fuge()                                   # legt fest, welche Laschen umgedreht sind; sonst stimmen die Formen nicht
    gruppen = {}
    for x, y, r in module():
        gruppen.setdefault(kennung(x, y, r), []).append((x, y, r))
    return [(f"Sensormodul_Form{k}", Pos(-x, -y, 0) * modul(x, y, r), 2 * len(pos))
            for k, pos in sorted(gruppen.items()) for x, y, r in pos[:1]]


def pruefstueck():
    """Ein Schacht in einem Stück Gitter (A-Ebene) und das passende Modul daneben."""
    y, r = M.Y_A, M.richtung(M.Y_A)
    x = -40.0
    plus, minus = schacht(x, y, r)
    grund = quader(x - 28, x + 28, y - 22, y + 22, 0, P.PLATTE_DICKE)
    for xs in (x - 22, x + 22):
        grund -= zyl_z(xs, y - 14, -1, P.PLATTE_DICKE + 1, P.SCHRAUBE_D)
    stueck = grund + plus - minus
    m = modul(x, y, r)
    return [("Pruef_Schacht", Pos(-x, -y, 0) * stueck), ("Pruef_Modul", Pos(-x + 70, -y, 0) * m)]


if __name__ == "__main__":
    from pathlib import Path
    from build123d import export_stl
    aus = Path(__file__).parent / "ausgabe" / "pruefdruck"
    aus.mkdir(parents=True, exist_ok=True)
    for name, f in pruefstueck():
        bb = f.bounding_box()
        print(name, len(f.solids()), [round(v, 1) for v in bb.size], round(f.volume / 1000 * 1.24, 1), "g")
        export_stl(f, str(aus / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
