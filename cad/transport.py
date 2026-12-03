"""
Transportteile: Bügelgriff oben, Netzteil-Kasten mit zwei Schubladen hinter dem Boxenflansch,
Blenden mit Polster-Wulst vorne oben und unten vor den Turmspitzen.
Rahmen-Koordinaten wie modell.py: x quer, y Schlagrichtung (vorne 0), z hoch (Brett unten ab 0).
python transport.py -> ausgabe/druck/transport_*.stl, ausgabe/bilder/transport_*.png
"""
from pathlib import Path

from build123d import (Align, Axis, BuildSketch, Circle, Locations, Cone, Cylinder, Plane, Polygon, Pos, Rectangle, RectangleRounded, Rot,
                       export_stl, extrude, fillet)

import modell as M
import parameter as P
import seitenkonsole as SK
import werkzeug as WZ
from modell import quader, teil, zyl_x, zyl_z

OBEN, YM = M.AUSSEN_H, M.TIEFE / 2
LOCH = P.SCHRAUBE_D


# --- Griff ---------------------------------------------------------------------------------------
# Bügelgriff, flach liegend ohne Stützen drucken. Je Seite 2 Holzschrauben 4 × 50 von oben in der Schulter:
# 37 mm Kunststoff + 13 mm ins Brett, Köpfe frei für den Akkuschrauber.
GL, GB, GH, GLUFT = P.GRIFF
BEIN, SCHULTER, SCHRAUBEN = 20, 34, (11, 25)            # Schrauben ab Außenkante Bein
RUND = 4                                                # alle Kanten außer der Holzseite


def griff():
    """Seitenform als ein Umriss (Schultern, Beine, Stange), Ecken gerundet, in die Breite gezogen, Kanten gerundet;
    nur die Unterseite aufs Holz bleibt eben und scharfkantig."""
    xm = P.GRIFF_X
    x1, x2 = GL / 2, GL / 2 + BEIN
    x3, h, hs = x2 + SCHULTER, GLUFT + GH, SK.BODEN
    umriss = [(-x3, 0), (-x3, hs), (-x2, hs), (-x2, h), (x2, h), (x2, hs), (x3, hs), (x3, 0),
              (x1, 0), (x1, GLUFT), (-x1, GLUFT), (-x1, 0)]
    with BuildSketch(Plane.XZ) as sk:
        Polygon(*umriss, align=None)
        fillet([v for v in sk.vertices() if v.Y > 0.1], RUND + 2)                       # lokal y = Höhe
    form = Pos(xm, YM - GB / 2, OBEN) * extrude(sk.sketch, -GB)
    form = fillet([k for k in form.edges() if k.bounding_box().max.Z > OBEN + 0.1
                   and abs(k.bounding_box().size.Y) < 0.1], RUND)
    for sx in (-1, 1):
        xa = xm + sx * x2
        for d in SCHRAUBEN:
            x = xa + sx * d
            form -= zyl_z(x, YM, OBEN - 1, OBEN + hs + 1, SK.SENK[1])
            form -= Pos(x, YM, OBEN + hs - 2.5) * Cone(SK.SENK[1] / 2, SK.SENK[1] / 2 + 2.5, 2.5,
                                                       align=(Align.CENTER, Align.CENTER, Align.MIN))
    return teil(form, "Griff", "deckel")


# --- Netzteil-Kasten -----------------------------------------------------------------------------
# Flacher Kasten unter dem Brett hinter dem Flansch, je Seite ein Tunnel mit Schublade, die seitlich herausgleitet
# und einrastet: federnde Zunge mit Nocken im Tunnelboden, Loch im Schubladenboden. So hoch wie der Flansch: die Kiste steht auf Topf und Kasten.
# Festschrauben: Schublade raus, durch die Löcher im Boden je 3 Halbrundschrauben 4 × 16 von unten ins Brett.
W, WS, LUFT = 1.8, 1.6, 0.5                            # Wand Tunnel, Wand Schublade, Luft je Seite
BH = P.FLANSCH_PLATTE[2] + P.FLANSCH_TOPF[1]
KY = (YM + P.FLANSCH_PLATTE[1] / 2 + 4, M.TIEFE - 2)   # hinter der Flanschplatte bis kurz vor die Hinterkante
KX = (6, M.AUSSEN_W / 2 - 3)                           # innen geschlossen, außen offen
FRONT = 3
RUND_K = 3                                             # Radius der sichtbaren Kastenkanten
KERBE = 14                                             # Kabel der Netzteile laufen bei geschlossener Schublade hier raus
SCHRAUB_X = (30, 95, 160)
RAST_X, RAST_D = KX[1] - 16, 3.0                       # Rastnocken: ragt 1,5 mm aus dem Tunnelboden


def _spiegel(t, s):
    return t if s > 0 else t.mirror(Plane.YZ)


def kasten(s=1):
    (x0, x1), (y0, y1) = KX, KY
    aussen, innen = quader(x0, x1, y0, y1, -BH, 0), quader(x0 + W, x1 + 1, y0 + W, y1 - W, -BH + W, -W)
    unten = lambda b, z: [k for k in b.edges().filter_by(Axis.X) if k.bounding_box().max.Z < z + 0.1]
    f = fillet(unten(aussen, -BH), RUND_K) - fillet(unten(innen, -BH + W), RUND_K - W)    # sichtbare Längskanten rund
    ym = (y0 + y1) / 2
    for x in SCHRAUB_X:
        f -= zyl_z(x, ym, -W - 1, 1, LOCH) + zyl_z(x, ym, -BH - 1, -BH + W + 1, 10)
    for y0, y1 in ((ym - 6.5, ym - 5), (ym + 5, ym + 6.5)):                                       # Zunge freischneiden
        f -= quader(RAST_X - 24, RAST_X + 4, y0, y1, -BH - 1, -BH + W + 1)
    f -= quader(RAST_X + 3, RAST_X + 4, ym - 6.5, ym + 6.5, -BH - 1, -BH + W + 1)
    f += Pos(RAST_X, ym, -BH + W) * Rot(90, 0, 0) * Cylinder(RAST_D / 2, 9.5)
    if s > 0:
        for x in SCHRAUB_X:
            WZ.stelle("Netzteil-Kasten", f, (x, ym, -W), (0, 0, -1), "Halbrund 4 × 16 durch den Kastenboden")
    return teil(_spiegel(f, s), "Netzteil-Kasten " + ("rechts" if s > 0 else "links"), "deckel")


def schublade(s=1):
    (x0, x1), (y0, y1) = KX, KY
    ya, yb, za, zb = y0 + W + LUFT, y1 - W - LUFT, -BH + W + LUFT, -W - 6     # oben Platz für die Schraubenköpfe
    koerper = quader(x0 + W + LUFT, x1, ya, yb, za, zb)
    koerper = fillet([k for k in koerper.edges().filter_by(Axis.X) if k.bounding_box().max.Z < za + 0.1], RUND_K - W)
    innen = quader(x0 + W + LUFT + WS, x1 + 1, ya + WS, yb - WS, za + WS, zb + 1)
    f = koerper - fillet([k for k in innen.edges() if k.bounding_box().max.Z < zb + 0.5], 5)  # innen alles rund
    front = quader(x1, x1 + FRONT, y0 + 0.5, y1 - 0.5, za, -0.5)                         # bündig mit dem Boden
    f += fillet(front.edges().filter_by(Axis.X), 5)
    loch = Plane(origin=(x1 - 1, (y0 + y1) / 2 - 6, -36), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    f -= extrude(loch * RectangleRounded(40, 16, 7.9), FRONT + 2)                          # Griffloch als Langloch
    yk = y1 - KERBE / 2 - 6                                                                   # Kabelkerbe oben in der Front
    f -= quader(x1 - 1, x1 + FRONT + 1, yk - KERBE / 2, yk + KERBE / 2, -KERBE * 1.2, 1)         + zyl_x(x1 - 1, x1 + FRONT + 1, yk, -KERBE * 1.2, KERBE)
    ym = (y0 + y1) / 2
    f -= quader(RAST_X - RAST_D / 2 - 0.4, RAST_X + RAST_D / 2 + 0.4, ym - 5.5, ym + 5.5, za - 1, za + WS + 1)
    return teil(_spiegel(f, s), "Netzteil-Schublade " + ("rechts" if s > 0 else "links"), "deckel")


def netzteile():
    z0 = -BH + W + LUFT + WS
    a, b = P.NETZTEIL_19V, P.NETZTEIL_5V
    y = KY[0] + W + LUFT + WS + 2
    return [teil(quader(-KX[1] + 8, -KX[1] + 8 + a[0], y, y + a[1], z0, z0 + a[2]), "Netzteil 19 V", "platine"),
            teil(quader(KX[1] - 8 - b[0], KX[1] - 8, y, y + b[1], z0, z0 + b[2]), "Netzteil 5 V", "platine")]


# --- Blende --------------------------------------------------------------------------------------
# L-Profil vorne oben und unten: flach aufs Holz geschraubt, senkrecht vor den Turmspitzen, oben ein runder Wulst,
# über den ein Stück Rohrisolierung geklemmt wird. Alle Kanten gerundet; Lücke zum Käfig für die LED-Adern.
BT, BHOCH, BD, WULST = 20, 35, 4, P.ISO_ROHR           # Tiefe aufs Holz, Höhe, Wandstärke, Wulst-Ø
BLENDE_SCHRAUBEN = (30, 100, 170)                      # ab Mitte, 14 mm hinter der Vorderkante


def _profil():
    r = WULST / 2
    zc, k = BHOCH - r, r * 0.7071
    with BuildSketch(Plane.YZ) as sk:
        Rectangle(BT, BD, align=(Align.MIN, Align.MIN))
        Rectangle(BD, zc, align=(Align.MIN, Align.MIN))
        with Locations((BD / 2, zc)):
            Circle(r)
        Polygon((0, zc - r * 1.1), (BD / 2 - k, zc - k), (BD / 2 + k, zc - k), (BD, zc - r * 1.1), align=None)
        ecken = [v for v in sk.vertices() if (v.Y - BD / 2) ** 2 + (v.Z - zc) ** 2 > (r + 0.1) ** 2]
        fillet(ecken, 1.5)
    return sk.sketch


def blende(seite, oben=False):
    s = -1 if seite == "links" else 1
    xa, xb = sorted((0.3 * s, s * (M.W / 2 - 0.3)))
    f = Pos(xa, 0, 0) * extrude(_profil(), xb - xa)
    for x in BLENDE_SCHRAUBEN:
        f -= zyl_z(s * x, BT - 6, -1, BD + 1, 3.0)                       # Halbrund 2,5 × 16
    if s > 0 and not oben:
        for x in BLENDE_SCHRAUBEN:
            WZ.stelle("Blende", f, (x, BT - 6, BD), (0, 0, 1), "Halbrund 2,5 × 16")
    f = Pos(0, 0, P.BRETT_DICKE) * f if not oben else Pos(0, 0, OBEN - P.BRETT_DICKE) * f.mirror(Plane.XY)
    return teil(f, f"Blende {'oben' if oben else 'unten'} {seite}", "deckel")


ISO_WAND = 9                                           # Wandstärke der Rohrisolierung


def isolierung(seite, oben=False):
    """Rohrisolierung auf dem Blenden-Wulst (Polster vor den Turmspitzen)."""
    s = -1 if seite == "links" else 1
    xa, xb = sorted((0.3 * s, s * (M.W / 2 - 0.3)))
    zc = BHOCH - WULST / 2
    f = zyl_x(xa, xb, BD / 2, zc, WULST + 2 * ISO_WAND) - zyl_x(xa - 1, xb + 1, BD / 2, zc, WULST)
    f = Pos(0, 0, P.BRETT_DICKE) * f if not oben else Pos(0, 0, OBEN - P.BRETT_DICKE) * f.mirror(Plane.XY)
    return teil(f, f"Rohrisolierung {'oben' if oben else 'unten'} {seite}", "schaum")


def isolierungen():
    return [isolierung(sd, ob) for ob in (False, True) for sd in ("links", "rechts")]


def teile():
    return [griff(), kasten(-1), schublade(-1), kasten(1), schublade(1)] + \
        [blende(sd, ob) for ob in (False, True) for sd in ("links", "rechts")]


# Kasten steht auf dem geschlossenen Ende, Schublade liegt auf ihrem Boden, Blenden auf der Holzseite: ohne Stützen
LAGEN = {"griff": Rot(90, 0, 0), "kasten_links": Rot(0, 90, 0), "schublade_links": Rot(0, 0, 0),
         "kasten_rechts": Rot(0, -90, 0), "schublade_rechts": Rot(0, 0, 0),
         "blende_unten_links": Rot(0, 0, 0), "blende_unten_rechts": Rot(0, 0, 0),
         "blende_oben_links": Rot(180, 0, 0), "blende_oben_rechts": Rot(180, 0, 0)}


def druckteile():
    """(Name, Form) in Drucklage, auf dem Bett."""
    erg = []
    for (name, lage), t in zip(LAGEN.items(), teile()):
        t = lage * t
        bb = t.bounding_box()
        erg.append((f"transport_{name}", Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * t))
    return erg


def bilder(extra):
    import numpy as np
    import pyvista as pv
    import seitenkonsole
    from vorschau import BILDER, netz
    alle = [t for t in M.rahmen() if not t.label.startswith(("IR-Strahl", "Schwimmnudel", "Trennung"))]
    alle += seitenkonsole.teile() + [M.flansch(0, YM, 0)] + teile() + extra
    neu = {t.label for t in teile()}
    for name, richtung, mitte in (("schraeg", (-1.3, -1.6, 0.9), (-60, YM, 230)),
                                  ("unten", (-0.9, 1.1, -0.25), (0, YM, 60)),
                                  ("vorne", (0.0, -1, 0.15), (0, YM, 200))):
        p = pv.Plotter(off_screen=True, window_size=(1400, 1050))
        p.set_background((0.93, 0.93, 0.95))
        for t in alle:
            rgb = tuple(t.color)[:3] if t.color else (0.7, 0.7, 0.7)
            if t.label.endswith("Kästchen") or t.label in neu:
                rgb = (0.17, 0.17, 0.19)
            m = netz(t, 0.5)
            p.add_mesh(m, color=rgb, specular=0.3)
            p.add_mesh(m.extract_feature_edges(35), color=(0.45, 0.45, 0.5), line_width=1)
        m = np.array(mitte)
        p.camera.focal_point = m
        p.camera.position = m + np.array(richtung) / np.linalg.norm(richtung) * 1700
        p.camera.up = (0, 0, 1)
        f = BILDER / f"transport_{name}.png"
        p.screenshot(str(f))
        p.close()
        print("->", f)


if __name__ == "__main__":
    druck = Path(__file__).parent / "ausgabe" / "druck"
    druck.mkdir(parents=True, exist_ok=True)
    for name, t in druckteile():
        bb = t.bounding_box()
        print(f"{name:28} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm  {t.volume / 1000 * 1.24:5.0f} g")
        export_stl(t, str(druck / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
    bilder(netzteile())
