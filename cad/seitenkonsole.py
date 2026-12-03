"""
Konsole flach an der linken Seitenwand, Front zeigt nach links (−x).
Drei Kästchen gleicher Tiefe mit einer gemeinsamen Frontebene, von vorne an das linke Brett geschraubt,
alles innerhalb der Wandfläche:
  oben vorne   Display hochkant
  oben hinten  Steuerung: senkrechte Front mit Joystick + 2 Knöpfen
  unten        Technik: Jetson in der Tasche, Lautsprecher auf Sockeln über Bodenschlitzen
Rahmen-Koordinaten: x quer (links −), y Schlagrichtung (Spieler bei y < 0), z hoch.
python seitenkonsole.py -> ausgabe/bilder/seitenkonsole_*.png
"""
import functools
from pathlib import Path

from build123d import Compound, Plane, Pos, Rot, Sphere, Text, extrude, import_svg, scale

import modell as M
import parameter as P
import werkzeug as WZ
from modell import quader, teil, zyl_y, zyl_z

# Kästchen werden lokal gebaut (Front zu −y, Rückseite y = Tiefe, Breite in x um 0) und dann an die Wand gedreht.
# Lokal +x zeigt zur Kistenfront (Kisten-y = Mitte − x).
WAND = 3
WAND_X = -M.AUSSEN_W / 2
RAND, FUGE = 2, 1
OBEN = M.AUSSEN_H - 6
TIEFE = 70                                          # Jetson 35 + Deckel + Luft für den Lüfter
DISPLAY_T = STEUER_T = TECHNIK_T = TIEFE
DISPLAY_B = 140                                     # hochkant: Laschen 124 + Rand für die Schraubröhrchen
DISPLAY_Z = (OBEN - P.DISPLAY[0] - 3 - 2 * WAND, OBEN)
STEUER_Z = DISPLAY_Z
TECHNIK_Z = (DISPLAY_Z[0] - FUGE - 140, DISPLAY_Z[0] - FUGE)
LAGE = {"display": (RAND, RAND + DISPLAY_B),                             # Kisten-y von … bis
        "steuer": (RAND + DISPLAY_B + FUGE, M.TIEFE - RAND),
        "technik": (RAND, M.TIEFE - RAND)}


def _x(name):
    y0, y1 = LAGE[name]
    return -(y1 - y0) / 2, (y1 - y0) / 2


def _mitte(name):
    return sum(LAGE[name]) / 2


def lokal(name, y):
    """Kisten-y -> lokales x im Kästchen."""
    return _mitte(name) - y


def _schale(x0, x1, y0, y1, z0, z1):
    """Hinten offen: die Holzwand schließt das Kästchen, Einbauteile kommen von hinten rein."""
    return quader(x0, x1, y0, y1, z0, z1) - quader(x0 + WAND, x1 - WAND, y0 + WAND, y1 + 1, z0 + WAND, z1 - WAND)


STECKER_X = (-5, P.DISPLAY[1] / 2 + 4)            # HDMI + 2× Micro-USB gerade nach unten, HDMI-Ecke zur Front
STECKER_Y = [_mitte("display") - x for x in STECKER_X]
STEUER_LOCH_Y = _mitte("steuer") - 20              # USB-Encoder -> Technik
ENCODER_Y = TIEFE - P.USB_ENCODER[1]                                    # Encoder bis zur Holzwand: Stecker hinter den Knopf-Schaltern (bis y 45)
STIFTE_Y = {"display": [_mitte("display") - x for x in (-45, -25, 62)],
            "steuer": [_mitte("steuer") - x for x in (-30, 30)]}


def _schlitz(name, z):
    xa, xb = sorted(lokal(name, y) for y in STECKER_Y)
    return quader(xa, xb, 5, 19, z - 5, z + 5)                               # Display-Stecker gehen gerade nach unten durch


def _loch(name, z):
    return zyl_z(lokal(name, STEUER_LOCH_Y), 53, z - 5, z + 5, 22)                # hinter Knopf-Schaltern und Jetson-Deckel


def display_modul():
    z0, z1 = DISPLAY_Z
    x0, x1 = _x("display")
    fb, fh = P.DISPLAY_FENSTER
    b, h, t = P.DISPLAY
    zm = (z0 + z1) / 2
    form = _schale(x0, x1, 0, DISPLAY_T, z0, z1)
    lz, lx, _ = P.DISPLAY_LOECHER                                              # hochkant: Lochbild gedreht
    for x in (-lx / 2, lx / 2):                                                # Dome für die Laschen, Display von hinten
        for z in (zm - lz / 2, zm + lz / 2):
            form += zyl_y(x, WAND, WAND + P.DISPLAY_LASCHE_Y, z, 7) - zyl_y(x, WAND + 0.5, WAND + P.DISPLAY_LASCHE_Y + 1, z, 2.2)
    form -= quader(-fh / 2, fh / 2, -1, WAND + 1, zm - fb / 2, zm + fb / 2)
    form -= _schlitz("display", z0)
    for y in STIFTE_Y["display"]:
        form -= zyl_z(lokal("display", y), 11, z0 - 1, z0 + WAND + 1, 5.4)
    ly = WAND + P.DISPLAY_LASCHE_Y
    bild = quader(-h / 2, h / 2, WAND, ly, zm - b / 2, zm + b / 2)
    for x in (-lx / 2, lx / 2):                                                # 4 Laschen-Ohren um die Löcher
        for z in (zm - lz / 2, zm + lz / 2):
            bild += quader(x - 5, x + 5, ly, ly + 1.7, z - 5, z + 5)
    bild += quader(-45, 45, ly + 1.7, WAND + t, zm - 70, zm + 70)
    return [teil(form, "Display-Kästchen", "deckel"), teil(bild, "Display 7\"", "pico")]


KLOTZ = 12                                           # ersetzt die Mutter: Blechschraube 4 × 16 schneidet sich ins Ø 3-Loch


def joystick_klotz():
    return quader(-KLOTZ / 2, KLOTZ / 2, 0, 10, -KLOTZ / 2, KLOTZ / 2) - zyl_y(0, -1, 11, 0, 3.0)


def steuer_modul():
    z0, z1 = STEUER_Z
    x0, x1 = _x("steuer")
    form = _schale(x0, x1, 0, STEUER_T, z0, z1)
    jz = z0 + WAND + 18 + 32 + P.JOYSTICK_PLATTE[1] / 2      # unten Schraubstreifen + Knöpfe, oben Schraubstreifen
    pb, pl, pd = P.JOYSTICK_PLATTE
    form -= zyl_y(0, -1, WAND + 1, jz, P.JOYSTICK_LOCH)
    lx, lz = P.JOYSTICK_LOECHER                                                # Platte von hinten, M4 × 16 von vorne in gedruckte Klötze
    kloetze = []
    for x in (-lx / 2, lx / 2):
        for z in (jz - lz / 2, jz + lz / 2):
            form -= zyl_y(x, -1, WAND + 1, z, 4.5)
            kloetze.append(Pos(x, WAND + pd, z) * joystick_klotz())
    top = (0, -P.JOYSTICK_SCHAFT, jz)
    teile = [teil(M.stab((0, 0, jz), top, 8), "Joystick", "alu"),
             teil(Pos(*top) * Sphere(P.JOYSTICK_KUGEL / 2), "Joystick-Kugel", "kabel_rot"),
             *(teil(k, "Joystick-Klotz", "druck") for k in kloetze),
             teil(quader(-pb / 2, pb / 2, WAND, WAND + pd, jz - pl / 2, jz + pl / 2)
                  + quader(-22, 22, WAND + pd, WAND + P.JOYSTICK_TIEFE, jz - 22, jz + 22), "Joystick-Mechanik", "platine")]
    n = len(P.KNOEPFE)
    for x in ((i - (n - 1) / 2) * 32 for i in range(n)):                       # Knöpfe unter dem Joystick
        z = z0 + WAND + 18 + 15
        form -= zyl_y(x, -1, WAND + 1, z, P.KNOPF_LOCH)
        teile += [teil(zyl_y(x, -9, 0, z, 30), "Arcade-Knopf", "kabel_rot"),
                  teil(zyl_y(x, WAND, WAND + P.KNOPF_TIEFE, z, 27), "Knopf-Schalter", "platine")]
    el, eb, eh = P.USB_ENCODER                                                 # hochkant an der Seitenwand bis zur Holzwand, Klebepad
    ex, ey = x1 - WAND - eh / 2, ENCODER_Y + eb / 2                            # USB-B unten, hinter dem START-Knopf frei
    teile += [teil(quader(x1 - WAND - eh, x1 - WAND, ENCODER_Y, ENCODER_Y + eb, jz - el / 2, jz + el / 2), "USB-Encoder", "platine"),
              teil(quader(ex - 6, ex + 6, ey - 5.5, ey + 5.5, jz - el / 2 - STECKER, jz - el / 2), "USB-B-Stecker", "kabel")]
    form -= _loch("steuer", z0) + schriftzug()
    for y in STIFTE_Y["steuer"]:
        form -= zyl_z(lokal("steuer", y), 11, z0 - 1, z0 + WAND + 1, 5.4)
    return [teil(form, "Steuer-Kästchen", "deckel")] + teile


# „Spiked dragon head“ von Delapouite, game-icons.net, CC BY 3.0 – 0,6 mm in die Technik-Front graviert
DRACHE_SVG = Path(__file__).parent / "grafik/spiked-dragon-head.svg"
GRAVUR, GRAVUR_HOEHE, GRAVUR_MITTE = 0.6, 95, (-66, 151)          # links, weg von den Schraubrohren


def schriftzug(text="DRAGONFIST", breite=86, mitte=(0, 372)):
    f = Text(text, 10, font_path="C:/Windows/Fonts/ariblk.ttf")
    f = scale(f, breite / f.bounding_box().size.X)
    c = f.bounding_box().center()
    f = Plane.XZ * Pos(mitte[0] - c.X, mitte[1] - c.Y) * f
    return Pos(0, -1, 0) * extrude(f, 1 + GRAVUR, dir=(0, 1, 0))


def gravur():
    f = Compound(children=import_svg(DRACHE_SVG))
    f = scale(f, GRAVUR_HOEHE / f.bounding_box().size.Y)
    c = f.bounding_box().center()
    f = Plane.XZ * Pos(GRAVUR_MITTE[0] - c.X, GRAVUR_MITTE[1] - c.Y) * f
    return Pos(0, -1, 0) * extrude(f, 1 + GRAVUR, dir=(0, 1, 0))


TASCHE_SPIEL, TASCHE_WAND, TASCHE_DECKEL = 1, 2, 2.5   # Jetson hochkant in einer Tasche innen an der Front (hinten oben), Deckel mit M3 × 10
STECKER_RAUM = 60                                   # Anschlusskante zeigt zur Mitte, Display-Stecker kommen vorne von oben
LS_SOCKEL, LS_OHREN = 12, (88, 35)                  # Lautsprecher-Ohren: Lochabstand längs × quer (vom Foto geschätzt)


def technik_lage():
    z0, z1 = TECHNIK_Z
    x0, x1 = _x("technik")
    jl, jb, jh = P.JETSON                                                     # hochkant, lange Anschlusskante senkrecht
    jx = (x0 + WAND + 10, x0 + WAND + 10 + jb)
    jz = (z1 - WAND - 10 - jl, z1 - WAND - 10)
    jy = (WAND, WAND + jh)
    return jx, jy, jz


def kabelweg():
    """Rahmen-Punkte (x, Kisten-y, z): Einlass hinten unten in der Technik-Seitenwand, Jetson-Stecker neben dem Jetson."""
    jx, jy, jz = technik_lage()
    ein = (WAND_X - 12, M.TIEFE - RAND, TECHNIK_Z[0] + WAND + 8)
    jet = (WAND_X - TECHNIK_T + sum(jy) / 2, _mitte("technik") - jx[1] - 5, sum(jz) / 2)
    return ein, jet


# --- Jetson aus dem NVIDIA-Modell (nicht im Repo) und Kabel der Konsole -----------------------------
JETSON_STEP = Path(__file__).parent / "ausgabe/jetson/entpackt/P3766-P3768SKU4-P3767ENVELOPE.stp"
STEP_MIN = (-5.5, -18.9, -4.9)                     # Hülle im NVIDIA-Modell; Anschlusskante bei y = -18,8
DREHUNG = Rot(90, 180, 270)                        # NVIDIA x -> -z, y -> -x, z -> y: hochkant, Buchsen zur Mitte, Lüfter zur Wand
# Buchsenmitte (x, z) im NVIDIA-Modell an der Anschlusskante, Stecker zeigen nach -y
BUCHSEN = {"Strom": (2.5, 5.4), "DisplayPort": (18.8, 4.0), "USB 1": (38.6, 3.6), "USB 2": (38.6, 13.0),
           "USB 3": (55.6, 3.6), "USB 4": (55.6, 13.0), "LAN": (73.0, 6.5), "USB-C": (88.0, 2.4)}
STECKER = 30                                       # Stecker mit Knickschutz bis zum Kabel


def _jetson_lage():
    jx, jy, jz = technik_lage()
    return Pos(jx[1] + STEP_MIN[1], jy[0] - STEP_MIN[2], jz[1] + STEP_MIN[0]) * DREHUNG


def _wand_lage(name, tiefe=TIEFE):
    return Pos(WAND_X, _mitte(name), 0) * Rot(0, 0, -90) * Pos(0, -tiefe, 0)


def in_rahmen(name, p):
    """Kästchen-lokaler Punkt -> Rahmen."""
    return tuple((_wand_lage(name) * Pos(*p)).position)


def buchse(name):
    """Kästchen-lokaler Punkt am Kabelende des Steckers in der Jetson-Buchse."""
    x, z = BUCHSEN[name]
    p = (_jetson_lage() * Pos(x, STEP_MIN[1], z)).position
    return (p.X + STECKER, p.Y, p.Z)


def jetson_modell():
    """Das echte Board statt des Kastens, wenn die NVIDIA-Datei lokal liegt."""
    if not JETSON_STEP.exists():
        return []
    from build123d import export_brep, import_brep, import_step
    klein = JETSON_STEP.with_name("jetson_klein.brep")              # Zwischendatei: lädt in 1 s statt 30 s
    if klein.exists() and klein.stat().st_mtime > JETSON_STEP.stat().st_mtime:
        modell = import_brep(str(klein))
    else:
        alles = import_step(str(JETSON_STEP))
        modell = Compound(children=[s for s in alles.solids() if s.bounding_box().diagonal > 4])  # ohne SMD-Kleinkram
        export_brep(modell, str(klein))
    j = _wand_lage("technik") * _jetson_lage() * modell
    return [teil(j, "Jetson Orin Nano Developer Kit", "platine")]


def zum_jetson(name, spur, unter=0):
    """Rahmen-Punkte vom Kabelkanal hinter dem Lautsprecher (lokal y = spur) zur Buchse: hoch, nach vorn, hinein.
    unter: so viel tiefer nach vorn laufen und erst vor der Buchse steigen (untere Buchse eines Stapels)."""
    x, y, z = buchse(name)
    return [in_rahmen("technik", p) for p in ((x + 15, spur, z - unter), (x + 15, y, z - unter), (x + 15, y, z),
                                              (x, y, z))]


def kabel():
    from elektronik import _strang
    return [_strang(p, d, n, f) for n, d, f, p in kabel_wege()]


def kabel_wege():
    """Display, Encoder und Kabelbaum als (Name, Ø, Farbe, Rahmen-Punkte).
    Stecker der Display-Unterseite hängen gerade herab (siehe schraubstellen)."""
    unten = DISPLAY_Z[0] + WAND + 1.5 - P.DISPLAY_STECKER_LAENGE              # Ende der Display-Stecker, Technik-lokal
    hdmi_x, usb_x = (lokal("technik", y) for y in sorted(STECKER_Y))         # vorne HDMI, hinten Micro-USB
    loch = lokal("technik", STEUER_LOCH_Y)
    t = lambda pts: [in_rahmen("technik", p) for p in pts]
    s = lambda pts: [in_rahmen("steuer", p) for p in pts]
    wege = []
    x, y, z = buchse("DisplayPort")
    wege.append(("HDMI-Kabel Display -> Jetson (DisplayPort)", 6, "kabel",
                 t([(hdmi_x, 12, unten), (hdmi_x, 12, unten - 12), (hdmi_x - 20, 48, unten - 18), (x + 25, 48, z),
                    (x + 15, y, z), (x, y, z)])))
    x, y, z = buchse("USB 2")                                                   # obere Buchse: weiter außen einbiegen
    wege.append(("Micro-USB Display -> Jetson", 3.5, "kabel",
                 t([(usb_x, 12, unten), (usb_x, 12, unten - 8), (usb_x - 10, 56, unten - 14), (x + 25, 56, z),
                    (x + 25, y, z), (x, y, z)])))
    # Encoder: USB-B unten an der Platine, durchs Loch ins Technik-Kästchen
    el, eb, eh = P.USB_ENCODER
    ex = _x("steuer")[1] - WAND - eh / 2
    jz = STEUER_Z[0] + WAND + 18 + 32 + P.JOYSTICK_PLATTE[1] / 2
    ey, ez = ENCODER_Y + eb / 2, jz - el / 2 - STECKER
    lz = lokal("steuer", STEUER_LOCH_Y)
    x, y, z = buchse("USB 3")
    wege.append(("USB-Kabel Encoder -> Jetson", 4, "usb",                      # hinter den Knöpfen über dem Schraubrohr zum Loch
                 s([(ex, ey, ez + 8), (ex, ey, ez), (lz, 53, ez), (lz, 53, STEUER_Z[0] + 12)])
                 + t([(loch, 53, TECHNIK_Z[1] - 8), (loch + 10, 46, z + 30), (x + 22, 46, z), (x + 15, y, z), (x, y, z)])))
    # Kabelbaum: Joystick (5 Adern) und jeder Knopf (2 Adern) zur Encoder-Platine
    seite = _x("steuer")[1] - WAND - eh
    wege.append(("Kabelbaum Joystick -> Encoder", 4, "kabel",
                 s([(0, WAND + P.JOYSTICK_TIEFE, jz), (0, 52, jz), (seite - 4, 52, jz), (seite, ENCODER_Y + 6, jz)])))
    n = len(P.KNOEPFE)
    for i, kn in enumerate(P.KNOEPFE):                                          # der Knopf am Encoder bleibt am tiefsten
        kx = (i - (n - 1) / 2) * 32
        kz = STEUER_Z[0] + WAND + 18 + 15
        hz, hy = jz - 30 + (n - 1 - i) * 6, 50 + i * 3
        wege.append((f"Kabelbaum Knopf {kn} -> Encoder", 2.5, "kabel_rot" if i % 2 else "kabel_gelb",
                     s([(kx, WAND + P.KNOPF_TIEFE, kz), (kx, hy, kz), (kx, hy, hz), (seite - 4, hy, hz),
                        (seite, ENCODER_Y + 6 + i * 4, hz)])))
    return wege


def _tasche_masse():
    jx, jy, jz = technik_lage()
    s, w = TASCHE_SPIEL, TASCHE_WAND
    innen = (jx[0] - s, jx[1] + s, jz[0] - s, jz[1] + s)
    aussen = (innen[0] - w, innen[1] + w, innen[2] - w, innen[3] + w)
    schrauben = [(x, z) for x in (aussen[0] - 3, aussen[1] + 3) for z in (aussen[2] - 3, aussen[3] + 3)]
    return innen, aussen, jy[1] + s, schrauben


def jetson_tasche():
    """Rand um den Jetson, zur Anschlusskante offen, 4 Dome für den Deckel."""
    (ix0, ix1, iz0, iz1), (ax0, ax1, az0, az1), h, schrauben = _tasche_masse()
    rand = quader(ax0, ax1, WAND, h, az0, az1) - quader(ix0, ix1, WAND - 1, h + 1, iz0, iz1)
    rand -= quader(ix1 - 1, ax1 + 1, WAND - 1, h + 1, iz0, iz1)
    for x, z in schrauben:
        rand += zyl_y(x, WAND, h, z, 7) - zyl_y(x, h - 10, h + 1, z, 2.5)
    return rand


def jetson_deckel():
    """Klemmt den Jetson in die Tasche: großes Fenster für den Lüfter, 4 Löcher M3."""
    (ix0, ix1, iz0, iz1), (ax0, ax1, az0, az1), h, schrauben = _tasche_masse()
    d = quader(ax0 - 6.5, ax1 + 6.5, h, h + TASCHE_DECKEL, az0 - 6.5, az1 + 6.5)
    d -= quader(ix0 + 8, ix1 - 8, h - 1, h + TASCHE_DECKEL + 1, iz0 + 8, iz1 - 8)
    for x, z in schrauben:
        d -= zyl_y(x, h - 1, h + TASCHE_DECKEL + 1, z, 3.4)
    return d


FUSS = (24, 22)                                      # 3 Füße unter dem Technik-Kästchen, je ein Schraubrohr; oben halten die Stifte


def technik_fuesse():
    x0, x1 = _x("technik")
    return [(x, TECHNIK_Z[0] - FUSS[1] / 2) for x in (x0 + FUSS[0] / 2, 0, x1 - FUSS[0] / 2)]


def technik_modul():
    z0, z1 = TECHNIK_Z
    x0, x1 = _x("technik")
    form = _schale(x0, x1, 0, TECHNIK_T, z0, z1)
    form = form - _schlitz("technik", z1) - _loch("technik", z1) - gravur()
    form -= quader(x0 - 1, x0 + WAND + 1, TECHNIK_T - 24, TECHNIK_T + 1, z0 + WAND, z0 + WAND + 16)  # Kabel von hinten
    for name in ("display", "steuer"):                                         # Stifte tragen die oberen Kästchen
        for y in STIFTE_Y[name]:
            x = lokal("technik", y)
            form += zyl_z(x, 11, z1 - 1, DISPLAY_Z[0], 12) + zyl_z(x, 11, DISPLAY_Z[0], DISPLAY_Z[0] + WAND, 5)
    lb, lt, lh = P.LAUTSPRECHER                                                # Gitter nach unten über den Bodenschlitzen
    lx = (x1 - WAND - 2 - lb, x1 - WAND - 2)
    lsp = quader(*lx, WAND + 2, WAND + 2 + lh, z0 + WAND + LS_SOCKEL, z0 + WAND + LS_SOCKEL + lt)
    cx, cy = sum(lx) / 2, WAND + 2 + lh / 2
    for i in range(8):                                                         # Schlitze quer: beim Druck senkrecht, keine Brücke
        x = cx - 35 + i * 10
        form -= quader(x - 2, x + 2, WAND + 6, WAND + lh - 2, z0 - 1, z0 + WAND + 1)
    for dx in (-1, 1):                                                         # Sockel unter den 4 Ohren, Holzschraube 2,5 × 16
        for dy in (-1, 1):
            x, y = cx + dx * LS_OHREN[0] / 2, cy + dy * LS_OHREN[1] / 2
            form += quader(x - 6, x + 6, 1, y + 6, z0 + 1, z0 + WAND + LS_SOCKEL)        # bis zur Front: wächst vom Bett
    for i in range(9):                                                         # Lüftung Jetson (Seite zur Kistenrückseite)
        z = z0 + 30 + i * 10
        form -= quader(x0 - 1, x0 + WAND + 1, 15, TECHNIK_T - 15, z, z + 4)
    jx, jy, jz = technik_lage()
    form += jetson_tasche()
    for x, z in technik_fuesse():
        form += quader(x - FUSS[0] / 2, x + FUSS[0] / 2, 0, TECHNIK_T, z - FUSS[1] / 2, z0)
    return [teil(form, "Technik-Kästchen", "deckel"), teil(quader(*jx, *jy, *jz), "Jetson", "platine"),
            teil(jetson_deckel(), "Jetson-Deckel", "druck"),
            teil(lsp, "USB-Lautsprecher", "usb")]


def an_wand(teile, tiefe, name):
    """Lokal -> Rahmen: Rückseite an die Kistenwand, Front nach links."""
    neu = []
    for t in teile:
        m = Pos(WAND_X, _mitte(name), 0) * Rot(0, 0, -90) * Pos(0, -tiefe, 0) * t
        m.label, m.color = t.label, t.color
        neu.append(m)
    return neu


SCHRAUBE_WAND, INS_BRETT = 50, 13
ROHR, SENK = 14, (9.5, 4.5)             # Schraubrohr außen, Bohrung Kopf / Schaft
BODEN = SCHRAUBE_WAND - INS_BRETT        # Kunststoff unter dem Schraubenkopf


def _frei(boxen, x0, x1, y0, y1, z0, z1):
    return not any(b.min.X < x1 and b.max.X > x0 and b.min.Y < y1 and b.max.Y > y0 and b.min.Z < z1 and b.max.Z > z0
                   for b in boxen)


def schraubstellen(modul, name, tiefe, z0, z1):
    """Größtes Rechteck aus 4 Rohren von vorne bis zur Wand, die kein Einbauteil, Kabelloch und keinen Stecker treffen."""
    r = ROHR / 2 + 1
    x0, x1 = _x(name)
    loch = [b.bounding_box() for z in (z0, z1) for b in (_schlitz(name, z), _loch(name, z))]
    unten = DISPLAY_Z[0] + WAND + 1.5 - P.DISPLAY_STECKER_LAENGE - 5                              # Display-Stecker hängen von oben rein
    stecker = ([quader(*sorted(lokal(name, y) for y in STECKER_Y), 0, tiefe, unten, z1).bounding_box()]
               if name == "technik" else [])
    if name == "technik":
        jx, _, jz = technik_lage()
        stecker.append(quader(jx[1], jx[1] + STECKER_RAUM, 0, tiefe, *jz).bounding_box())
    hindernis = [t.bounding_box() for t in modul[1:]] + loch + stecker
    ok = {(x, z): _frei(hindernis, x - r, x + r, -100, tiefe, z - r, z + r)
          for x in range(int(x0 + WAND + r), int(x1 - WAND - r) + 1, 2)
          for z in range(int(z0 + WAND + r), int(z1 - WAND - r) + 1, 2)}
    xs, zs = sorted({x for x, _ in ok}), sorted({z for _, z in ok})
    best = None
    for i, xa in enumerate(xs):
        for xb in xs[i + 1:]:
            for j, za in enumerate(zs):
                for zb in zs[j + 1:]:
                    f = (xb - xa) * (zb - za)
                    if (not best or f > best[0]) and ok[xa, za] and ok[xa, zb] and ok[xb, za] and ok[xb, zb]:
                        best = (f, xa, xb, za, zb)
    return best and [(x, z) for x in best[1:3] for z in best[3:5]]


def von_aussen_tief(modul, name, tiefe, z0, z1, stellen=None):
    """Rohre von vorne bis kurz vor die Wand: Holzschraube 4 × 50 wie am Rahmen, 37 mm Kunststoff + 13 mm ins Brett."""
    voll = quader(*_x(name), 0, tiefe, z0, z1)
    stellen = stellen or (technik_fuesse() if name == "technik" else schraubstellen(modul, name, tiefe, z0, z1))
    if not stellen:
        print(f"!! {modul[0].label}: keine 4 freien Schraubstellen")
        return modul
    form = modul[0]
    for x, z in stellen:
        form = form + (zyl_y(x, -200, tiefe, z, ROHR) & voll)
        form = form - zyl_y(x, -201, tiefe - BODEN, z, SENK[0]) - zyl_y(x, -201, tiefe + 1, z, SENK[1])
    for x, z in stellen:
        WZ.stelle(modul[0].label, form, (x, tiefe - BODEN, z), (0, -1, 0), "Holzschraube 4 × 50 von vorne")
    print(f"{modul[0].label}: Schrauben bei Kisten-y {sorted({round(_mitte(name) - x) for x, _ in stellen})}, "
          f"z {sorted({z for _, z in stellen})}")
    return [teil(form, modul[0].label, "deckel")] + modul[1:]


def _display_stellen():
    zm = sum(DISPLAY_Z) / 2
    rand = DISPLAY_B / 2 - WAND - 4                                            # im Rand neben dem Display, zwischen den Laschen
    return [(x, zm + dz) for x in (-rand, rand) for dz in (-60, 60)]


def teile():
    return list(_teile())                           # einmal gerechnet, jeder Aufrufer bekommt eine eigene Liste


@functools.lru_cache(maxsize=None)
def _teile():
    return (an_wand(von_aussen_tief(display_modul(), "display", DISPLAY_T, *DISPLAY_Z, _display_stellen()), DISPLAY_T, "display")
            + an_wand(von_aussen_tief(steuer_modul(), "steuer", STEUER_T, *STEUER_Z), STEUER_T, "steuer")
            + an_wand(von_aussen_tief(technik_modul(), "technik", TECHNIK_T, *TECHNIK_Z), TECHNIK_T, "technik"))


def druckteile():
    """Kästchen mit der Front aufs Bett (Gravur und Dome wachsen nach oben, keine Stützen)."""
    erg = []
    for name, bau, tiefe, z in (("Display", display_modul, DISPLAY_T, DISPLAY_Z), ("Steuerung", steuer_modul, STEUER_T, STEUER_Z),
                                ("Technik", technik_modul, TECHNIK_T, TECHNIK_Z)):
        f = von_aussen_tief(bau(), name.lower().replace("steuerung", "steuer"), tiefe, *z,
                            _display_stellen() if bau is display_modul else None)[0]
        f = Rot(90, 0, 0) * f
        bb = f.bounding_box()
        erg.append((f"Konsole_{name}", Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * f))
    d = Rot(90, 0, 0) * jetson_deckel()
    bb = d.bounding_box()
    erg.append(("Konsole_Jetson_Deckel", Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * d))
    k = Rot(90, 0, 0) * joystick_klotz()
    k = Pos(0, 0, -k.bounding_box().min.Z) * k
    erg.append(("Konsole_Joystick_Kloetze", Compound(children=[Pos(i * 16 - 24, 0, 0) * k for i in range(4)])))
    return erg


def pruefungen():
    """(ok, Text) für den Bericht: Kollision mit dem Rahmen, Druckbett, innerhalb der Wandfläche."""
    rahmen = [t for t in M.rahmen() if not t.label.startswith(("IR-Strahl", "Trennung"))]
    erg = []
    for t in teile():
        if not t.label.endswith("Kästchen"):
            continue
        treffer = [r.label for r in rahmen if (t & r).volume > 1]
        bb = t.bounding_box()
        gross = sorted((bb.size.X, bb.size.Y, bb.size.Z))
        erg.append((not treffer, f"Konsole {t.label}: " + (f"stößt an {', '.join(sorted(set(treffer)))}" if treffer else "frei")))
        erg.append((gross[1] <= 256 and gross[2] <= 256,
                    f"Konsole {t.label}: {gross[2]:.0f} × {gross[1]:.0f} × {gross[0]:.0f} mm (Druckbett 256)"))
        drin = -0.5 <= bb.min.Y and bb.max.Y <= M.TIEFE + 0.5 and bb.min.Z >= -0.5 and bb.max.Z <= M.AUSSEN_H + 0.5
        erg.append((drin, f"Konsole {t.label}: Kisten-y {bb.min.Y:.0f}–{bb.max.Y:.0f}, z {bb.min.Z:.0f}–{bb.max.Z:.0f}"
                    + ("" if drin else " – ragt über die Wand hinaus")))
    return erg


def bilder():
    import numpy as np
    import pyvista as pv
    from vorschau import BILDER, netz
    alle = M.rahmen() + teile()
    for name, richtung in (("schraeg", (-1.6, -1.2, 0.6)), ("links", (-1, 0, 0.1)), ("vorne", (-0.15, -1, 0.3))):
        p = pv.Plotter(off_screen=True, window_size=(1400, 1000))
        p.set_background((0.93, 0.93, 0.95))
        for t in alle:
            if t.label.startswith(("IR-Strahl", "Trennung")):
                continue
            rgb = tuple(t.color)[:3] if t.color else (0.7, 0.7, 0.7)
            if t.label.endswith("Kästchen"):
                rgb = (0.2, 0.2, 0.23)
            m = netz(t, 0.5)
            p.add_mesh(m, color=rgb, specular=0.3)
            p.add_mesh(m.extract_feature_edges(35), color=(0.4, 0.4, 0.44), line_width=1)
        mitte = np.array([-200, M.TIEFE / 2, 220])
        p.camera.focal_point = mitte
        p.camera.position = mitte + np.array(richtung) / np.linalg.norm(richtung) * 1400
        p.camera.up = (0, 0, 1)
        f = BILDER / f"seitenkonsole_{name}.png"
        p.screenshot(str(f))
        p.close()
        print("->", f)


if __name__ == "__main__":
    bilder()
