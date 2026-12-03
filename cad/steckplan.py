"""
Steckplan zum Verkabeln nach Zahlen:  python steckplan.py
Je Ebene eine Seite (PNG + PDF in ausgabe/): Platte so, wie sie vor dir auf dem Tisch liegt (Türmchen oben,
Ebene A zu dir), darunter das Nest vergrößert mit dem Inhalt jedes Wago-Einlasses und jeder Pico-Klemme.
Namen: A1+ = rote Ader von Sensor A1, A1− = schwarz, A1 S = gelbes Signal.
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import elektronik as E  # noqa: E402
import modell as M  # noqa: E402
import parameter as P  # noqa: E402

AUS = Path(__file__).parent / "ausgabe"
ROT, SCHWARZ, GELB, GRAU = "#c81e1e", "#111111", "#b08000", "#8a8a8a"
EXTRA = {  # freie Einlässe, die nicht als Ader im Modell stehen
    False: {("links", "GND", -78.1): ("Netzteil −", SCHWARZ),
            ("rechts", "5V", 83.4): ("Elko + (langes Bein)", ROT),
            ("rechts", "GND", 83.4): ("Elko − (Streifen)", SCHWARZ)},
    True: {},
}


def _kurz(name, oben):
    m = re.search(r"(Empfänger|Sender) ([AB]\d)", name)
    if m:
        s = m.group(2)
        return (f"{s}+", ROT) if "rot" in name else (f"{s}−", SCHWARZ) if "schwarz" in name else (f"{s} S", GELB)
    if "Kette" in name:
        return "↔ Nachbar", GRAU
    if "Brücke" in name:
        return "Brücke L↔R", GRAU
    if "Zuleitung" in name:
        return ("Pfosten + (nach oben)" if not oben else "Pfosten + (von unten)") if "rot" in name else \
               ("Pfosten − (nach oben)" if not oben else "Pfosten − (von unten)"), ROT if "rot" in name else SCHWARZ
    if "Netzteil" in name and "19" not in name:
        return "Netzteil +", ROT
    if "Pico-GND" in name:
        return "Pico GND", SCHWARZ
    if "LED" in name:
        seite = "L" if "links" in name else "R"
        return (f"LED {seite} + (später)", ROT) if "rot" in name else \
               (f"LED {seite} − (später)", SCHWARZ) if "schwarz" in name else (f"LED {seite} Daten (später)", GELB)
    return name, "#000"


def _enden(oben):
    for w in E.adern_wege():
        if w["oben"] == oben:
            for p in (w["punkte"][0], w["punkte"][-1]):
                yield w["name"], p


def wago_belegung(oben):
    """{(seite, bus): [(wago_nr, einlass_nr, x, y_einlass, text, farbe)]} – Einlässe von links nach rechts."""
    L, wb = M.nest_layout(), P.WAGO[0]
    bedarf = E.wago_bedarf()["oben" if oben else "unten"]
    enden = list(_enden(oben))
    aus = {}
    for (sd, bus), (x0, _, y0, y1) in L["wago"].items():
        y = y1 if bus == "5V" else y0
        zeile = []
        for j in range(bedarf[(sd, bus)]):
            for e in range(5):
                x = x0 + P.SPIEL + j * wb + (e + 0.5) * (wb - 0.6) / 5
                treffer = [n for n, p in enden if abs(p[0] - x) < 0.8 and abs(p[1] - y) < 12 and p[2] < 11]
                text, farbe = _kurz(treffer[0], oben) if treffer else EXTRA[oben].get((sd, bus, round(x, 1)),
                                                                                     ("frei", "#bbbbbb"))
                zeile.append((j + 1, e + 1, x, y, text, farbe))
        aus[(sd, bus)] = zeile
    return aus


def pin_namen():
    """{Sensorname: Pin-Eintrag} – Nummern je Ebene von links nach rechts."""
    pins = E.pin_belegung()
    return {f"{e}{i}": pn for e in "AB"
            for i, pn in enumerate(sorted((p for p in pins if p["ebene"] == e), key=lambda p: p["x_mm"]), 1)}


def sensoren(oben):
    """{name: (x, y)} lokal, wie die Platte auf dem Tisch liegt."""
    lage = {}
    for name, p in _enden(oben):
        m = re.search(r"(?:Empfänger|Sender) ([AB]\d)", name)
        if m and p[2] < 5:
            lage.setdefault(m.group(1), (round(p[0] / 5) * 5, p[1]))
    return lage


def _seite(pdf, oben):
    fig = plt.figure(figsize=(11.69, 8.27))
    rolle = "SENDER (rot + schwarz)" if oben else "EMPFÄNGER (rot + schwarz + gelb)"
    fig.text(0.03, 0.965, f"Steckplan {'OBEN' if oben else 'UNTEN'} – {rolle}", fontsize=16, weight="bold")
    fig.text(0.03, 0.948, "Platte liegt vor dir auf dem Tisch, Türmchen nach oben, Ebene A zu dir."
             + (" Erst nach dem Verkabeln umdrehen – der Pfosten mit den 2 Adern ist dann hinten links."
                if oben else "") + "\n5V-Reihe (hinten): Einlässe zeigen nach hinten.  GND-Reihe (vorne): nach vorne."
             "  ↔ Nachbar = kurzes Drahtstück zur Wago daneben.  Brücke L↔R = Draht von links nach rechts.",
             fontsize=9, color="#444", va="top")

    # Übersicht der Platte
    ax = fig.add_axes((0.03, 0.56, 0.94, 0.36))
    x0, x1 = M.LEISTE_X0 - 10, M.LEISTE_X1 + 10
    ax.add_patch(Rectangle((M.LEISTE_X0, M.Y_A - 20), M.LEISTE_X1 - M.LEISTE_X0, M.Y_B - M.Y_A + 40,
                           fc="#f6f6f6", ec="#bbb"))
    for name, (x, y) in sensoren(oben).items():
        ax.add_patch(Rectangle((x - 7, y - 9), 14, 18, fc="#2b2b2b"))
        ax.text(x, y + (-16 if name[0] == "A" else 16), name, ha="center", va="center", fontsize=11,
                weight="bold")
    h = P.PFOSTEN + 2 * P.HUELSE_SPIEL + 2 * P.HUELSE_WAND
    ziel = next(p for n, p in _enden(oben) if "Zuleitung" in n and p[1] > 200)
    for px, py in M.pfosten_xy():
        px = -px if oben else px
        kabel = abs(px - ziel[0]) < 15 and py == M.Y_B
        ax.add_patch(Rectangle((px - h / 2, py - h / 2), h, h, fc="#d33" if kabel else "#aaa"))
        if kabel:
            ax.text(px, py + 14, "Pfosten mit 2 Adern", ha="center", fontsize=8, color="#a00")
    ax0, ax1, ay0, ay1 = M.nest_layout()["aussen"]
    ax.add_patch(Rectangle((ax0, ay0), ax1 - ax0, ay1 - ay0, fc="#dfe9ff", ec="#7a9"))
    ax.text(0, (ay0 + ay1) / 2, "Nest (unten vergrößert)", ha="center", va="center", fontsize=9, color="#357")
    ax.text(0, M.Y_A - 34, "▼ vorne – du stehst hier", ha="center", fontsize=9, color="#666")
    ax.set_xlim(x0, x1)
    ax.set_ylim(M.Y_A - 40, M.Y_B + 28)
    ax.set_aspect("equal")
    ax.axis("off")

    # Nest vergrößert
    ax = fig.add_axes((0.03, 0.03, 0.94, 0.52))
    L = M.nest_layout()
    bel = wago_belegung(oben)
    wb = P.WAGO[0]
    for (sd, bus), zeile in bel.items():
        wx0, _, wy0, wy1 = L["wago"][(sd, bus)]
        for j in sorted({z[0] for z in zeile}):
            ax.add_patch(Rectangle((wx0 + (j - 1) * wb + 0.3, wy0 + 0.3), wb - 0.6, wy1 - wy0 - 0.6,
                                   fc="#ffb45c", ec="#b06a00"))
            ax.text(wx0 + (j - 0.5) * wb, (wy0 + wy1) / 2, f"{bus} {sd[0].upper()}{j}", ha="center",
                    va="center", fontsize=8, weight="bold", color="#6a3a00")
        for j, e, x, y, text, farbe in zeile:
            r = 1 if bus == "5V" else -1
            ax.plot([x, x], [y, y + r * 2.5], color=farbe, lw=2)
            ax.text(x, y + r * 3.2, text, rotation=90, ha="center", va="bottom" if r > 0 else "top",
                    fontsize=7, color=farbe, weight="bold" if farbe in (ROT, SCHWARZ, GELB) else "normal")
    if not oben:
        bx0, bx1, by0, by1 = L["board"]
        ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fc="#cdeccf", ec="#2a7a3a"))
        ax.text((bx0 + bx1) / 2, (by0 + by1) / 2, "Pico 2 H\n(USB links)", ha="center", va="center", fontsize=9,
                color="#1d5a2a", weight="bold")
        signal = {pn["pin"]: f"{n} S" for n, pn in pin_namen().items()}
        led = {21: "LED L (später)", 25: "LED R (später)"}
        for pin, name in enumerate(E.PICO_PINS, 1):
            x, y, _ = E.pico_pin_ort(pin)
            vorne = pin <= 20
            text = signal.get(pin) or led.get(pin) or ("→ Wago GND L2" if pin == 3 else "")
            farbe = GELB if pin in signal else GRAU if pin in led else SCHWARZ
            ax.add_patch(Rectangle((x - 1.3, y - 1.3), 2.6, 2.6, fc="#e0a800" if text else "#ddd", ec="#555", lw=0.4))
            ax.text(x, y + (-2 if vorne else 2), f"{name}" + (f"  {text}" if text else ""), rotation=90,
                    ha="center", va="top" if vorne else "bottom", fontsize=6.5 if text else 5,
                    color=farbe if text else "#999", weight="bold" if text else "normal")
    ax.set_xlim(L["aussen"][0] - 4, L["aussen"][1] + 4)
    ax.set_ylim(78, 214)
    ax.set_aspect("equal")
    ax.axis("off")
    pdf.savefig(fig)
    fig.savefig(AUS / f"Steckplan_{'oben' if oben else 'unten'}.png", dpi=170)
    plt.close(fig)


def tabelle(oben):
    """Text: je Sensor, wohin jede Ader kommt."""
    ziel = {}
    for (sd, bus), zeile in wago_belegung(oben).items():
        for j, e, _, _, text, _ in zeile:
            ziel[text] = f"Wago {bus} {sd[0].upper()}{j}, Einlass {e}"
    pins = {n: f"GP{pn['gpio']} (Klemme {pn['pin']})" for n, pn in pin_namen().items()}
    zeilen = []
    for s in sorted(sensoren(oben), key=lambda n: (n[0], int(n[1:]))):
        z = f"{s}:  rot → {ziel.get(s + '+', '?')}   schwarz → {ziel.get(s + '−', '?')}"
        if not oben:
            z += f"   gelb → {pins.get(s, '?')}"
        zeilen.append(z)
    return zeilen


def export():
    with PdfPages(AUS / "Steckplan.pdf") as pdf:
        for oben in (False, True):
            _seite(pdf, oben)
    return [AUS / "Steckplan_unten.png", AUS / "Steckplan_oben.png", AUS / "Steckplan.pdf"]


if __name__ == "__main__":
    for f in export():
        print("->", f)
    for oben in (False, True):
        print("\n".join(tabelle(oben)), "\n")
