"""
Kollisionsprüfung des Gesamtmodells:  python pruefen.py
Prüft jedes Paar fester Bauteile, ob sie sich durchdringen (Volumen > 1 mm³).
Gewollte Überschneidungen (Schraube steckt im Holz, Pfosten in der Hülse ...) stehen in ERLAUBT.
"""
import itertools
import math

import elektronik as E
import modell as M
import seitenkonsole as SK

# Teile, die sich berühren/durchdringen dürfen (Präfixe der Bauteilnamen)
ERLAUBT = [
    ("Schraube", ""),                                   # Schrauben stecken in Holz und Druckteilen
    ("IR-Strahl", ""), ("Ader", ""), ("Zuleitung", ""), ("USB-Kabel", ""), ("5-V-Netzteil", ""), ("19-V-Netzteil", ""),
    ("Schwimmnudel", ""), ("Trennung Ebene A", ""),     # weich, darf drücken
    ("Seitenbrett", "Brett"),                          # Stoß an Stoß
    ("Sensorplatte Teil 1", "Sensorplatte Teil 2"),     # Schwalbenschwanz
    ("Deckel Teil 1", "Deckel Teil 2"),
    ("Schild", "Seitenbrett"),
    ("Joystick", "Joystick-Kugel"),
]


def erlaubt(a, b):
    for x, y in ERLAUBT:
        if (a.startswith(x) and b.startswith(y)) or (b.startswith(x) and a.startswith(y)):
            return True
    return False


def pruefen():
    teile = M.rahmen() + E.schrauben() + E.elektronik() + SK.teile()
    teile = [t for t in teile if not t.label.startswith(("IR-Strahl",))]
    befunde = []
    boxen = [(t, t.bounding_box()) for t in teile]
    for (a, ba), (b, bb) in itertools.combinations(boxen, 2):
        if erlaubt(a.label, b.label):
            continue
        if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
                or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
            continue
        try:
            v = (a & b).volume
        except Exception:                                # noqa: BLE001 – Geometriefehler als Befund melden
            v = -1
        if v > 1 or v < 0:
            befunde.append((a.label, b.label, v))
    return befunde


ENDE = 10            # so weit steckt ein Kabelende in Klemme, Buchse oder Sensor: dort darf es berühren
KABEL_ERLAUBT = [("Zuleitung", "Pfosten"),          # läuft im hohlen Pfosten, der im Modell voll ist
                 ("USB-Kabel Encoder", "USB-B-Stecker")]
WEICH = ("IR-Strahl", "Schwimmnudel", "Trennung Ebene A", "Ader", "Zuleitung", "USB-Kabel", "5-V-Netzteil",
         "19-V-Netzteil", "HDMI-Kabel", "Micro-USB", "Kabelbaum")


def _gekuerzt(punkte, l):
    """Polylinie ohne die ersten und letzten l mm."""
    def schneide(pts):
        rest, aus = l, [tuple(p) for p in pts]
        while len(aus) > 1:
            s = math.dist(aus[0], aus[1])
            if s > rest:
                aus[0] = tuple(a + (b - a) * rest / s for a, b in zip(aus[0], aus[1]))
                return aus
            rest -= s
            aus.pop(0)
        return []
    vorn = schneide(punkte)
    aus = schneide(vorn[::-1])[::-1] if vorn else []
    return [p for i, p in enumerate(aus) if i == 0 or math.dist(p, aus[i - 1]) > 0.05]


def kabel_wege():
    return E.adern_welt() + SK.kabel_wege()


def kabel_pruefen():
    """Kabel gegen Bauteile (Mittellinie hält einen Radius Abstand) und gegen andere Kabel.
    Rückgabe: ([(Kabel, Bauteil, Abstand)], [(Kabel, Kabel)])."""
    from build123d import Polyline
    import transport as T
    teile = [t for t in M.rahmen() + E.schrauben() + E.elektronik() + SK.teile() + T.teile() + T.netzteile()
             if not t.label.startswith(WEICH)]
    boxen = [(t, t.bounding_box()) for t in teile]
    wege = [(n, d, _gekuerzt(p, ENDE + d)) for n, d, _, p in kabel_wege()]   # Mantel endet vor der Klemme
    durch, beruehrt = [], []
    for name, d, pts in wege:
        if len(pts) < 2:
            continue
        linie = Polyline(*pts)
        lb = linie.bounding_box()
        for t, b in boxen:
            if any(name.startswith(k) and t.label.startswith(p) for k, p in KABEL_ERLAUBT):
                continue
            if (lb.max.X + d < b.min.X or b.max.X < lb.min.X - d or lb.max.Y + d < b.min.Y or b.max.Y < lb.min.Y - d
                    or lb.max.Z + d < b.min.Z or b.max.Z < lb.min.Z - d):
                continue
            a = linie.distance_to(t)
            if a < d / 2 - 0.3:
                durch.append((name, t.label, round(a, 1)))
    for (n1, d1, p1), (n2, d2, p2) in itertools.combinations(wege, 2):
        if n1.startswith("Zuleitung") and n2.startswith("Zuleitung"):
            continue                                       # rot und schwarz gemeinsam im Pfosten: ein Paar
        m = (d1 + d2) / 2 - 0.1
        if any(E._abstand(a, b, c, e) < m for a, b in zip(p1, p1[1:]) for c, e in zip(p2, p2[1:])):
            beruehrt.append((n1, n2))
    return durch, beruehrt


if __name__ == "__main__":
    b = pruefen()
    if not b:
        print("OK  keine ungewollten Überschneidungen")
    for x, y, v in sorted(b, key=lambda e: -e[2]):
        print(f"!!  {x}  <->  {y}:  {v:.0f} mm³" if v >= 0 else f"??  {x} <-> {y}: nicht prüfbar")
