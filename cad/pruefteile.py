"""
Prüfdruck: kleine Ausschnitte aus den echten Druckteilen, um die wichtigsten Passungen
mit den echten Teilen zu testen, bevor alles gedruckt wird (python build.py exportiert sie
nach ausgabe/pruefdruck/).

Jeder Ausschnitt ist mit derselben Funktion gebaut wie das Endteil: passt der Prüfdruck,
passt auch das Endteil. Passt er nicht, Maß in parameter.py ändern und neu bauen.
"""
from build123d import Cylinder, Pos, Rot, extrude

import modell as M
import parameter as P
import seitenkonsole as SK
from modell import quader


def _ausschnitt(form, x0, x1, y0, y1, z0=-200, z1=400):
    return form & quader(x0, x1, y0, y1, z0, z1)


def sensor_tasche():
    """Ein Türmchen aus dem Testblock: Tasche, Lichtloch, Schraubloch, Kabelkerbe."""
    a = M.TURM_X / 2 + 4
    return _ausschnitt(M.testblock(), -a, a, -100, 100)


def huelsen_ecke():
    """Linke vordere Ecke der Sensorplatte: Pfostenhülse mit Kabelschlitz, Stück Kabelkanal."""
    teil1 = M.zerteilen(M.sensorplatte())[0]
    x, y = next((x, y) for x, y in M.pfosten_xy() if x < 0 and y == M.Y_A)
    return _ausschnitt(teil1, M.LEISTE_X0 - 1, x + 30, y - 20, y + 30)


def schwalben_fuge():
    """Beide Seiten einer Fuge im Streifen A: Schwalbenschwanz zusammenstecken."""
    t = P.LEISTE_TEILUNGEN[0]
    sb = P.STREIFEN_BREITE
    links, rechts = M.zerteilen(M.sensorplatte())[:2]
    y0, y1 = M.Y_A - sb / 2 - 0.5, M.Y_A + sb / 2 + 0.5
    return (_ausschnitt(links, t - 25, t + P.SCHWALBE[0] + 1, y0, y1, z1=P.PLATTE_DICKE + 0.5),
            _ausschnitt(rechts, t - 1, t + 25, y0, y1, z1=P.PLATTE_DICKE + 0.5))


def bedien_stueck():
    """Front der Steuerung, 8 mm tief, Front aufs Bett: Knopflöcher, Joystick-Loch mit Schraublöchern, Schriftzug."""
    f = Rot(90, 0, 0) * (SK.steuer_modul()[0] & quader(-100, 100, -1, 8, -1000, 1000))
    bb = f.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * f


LOGO_TEST_D = 50


def logo_gravur(d=LOGO_TEST_D):
    """Runde Scheibe in Deckeldicke mit dem gravierten Logo, wie der Deckel kopfüber in Drucklage."""
    import schilder
    t = P.DECKEL_DICKE
    form = Pos(0, 0, t / 2) * Cylinder(d / 2 + 4, t)
    for f in schilder.logo_flaechen(d):
        form -= Pos(0, 0, t - P.DECKEL_GRAVUR) * extrude(f, amount=P.DECKEL_GRAVUR + 1, dir=(0, 0, 1))
    return Pos(0, 0, t) * Rot(180, 0, 0) * form


def pruefteile():
    """(Dateiname, Form, Anzahl, was prüfen) – Phase 2: modularer Sensorkäfig. Phase 1 liegt im Backup."""
    import kaefig as K
    schacht, modul = K.pruefstueck()
    return [
        (schacht[0], schacht[1], 1,
         "Stück Gitter mit einem Schacht. Mit 2 Schrauben 4 × 16 auf ein Reststück Holz schrauben."),
        (modul[0], modul[1], 1,
         "Echten Sensor von unten in die Tasche schieben: klemmt er leicht, sitzt die LED mittig unter dem Kanal, "
         "kommt das Kabel hinten raus? Dann Modul in den Schacht: gleitet es rein ohne zu wackeln? "
         "Lasche mit 4 × 16 anschrauben: kommt der Akkuschrauber neben dem Hals an die Schraube?"),
    ]
