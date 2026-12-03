# Prüfdruck – zuerst drucken, dann erst alles andere

*Automatisch erzeugt von `build.py`. Dateien: `ausgabe/pruefdruck/`. Zusammen ca. 12 g PLA oder PETG,
gleiche Einstellungen wie später für die Endteile (0,2 mm Schicht, 3 Wände, 20 % Füllung, ohne Stützen).*

Jedes Stück ist ein Ausschnitt aus dem echten Teil – gleiche Maße, gleiche Passungen.
Passt ein Stück nicht: messen, Wert in `parameter.py` ändern (Zeilen mit `# MESSEN`), `python build.py`, neu drucken.

| Datei | Anzahl | Größe | Was prüfen |
|---|---|---|---|
| `Pruef_Schacht.stl` | 1× | 56 × 44 × 7 mm | Stück Gitter mit einem Schacht. Mit 2 Schrauben 4 × 16 auf ein Reststück Holz schrauben. |
| `Pruef_Modul.stl` | 1× | 28 × 25 × 33 mm | Echten Sensor von unten in die Tasche schieben: klemmt er leicht, sitzt die LED mittig unter dem Kanal, kommt das Kabel hinten raus? Dann Modul in den Schacht: gleitet es rein ohne zu wackeln? Lasche mit 4 × 16 anschrauben: kommt der Akkuschrauber neben dem Hals an die Schraube? |

## Reihenfolge
1. Sensoren (Adafruit) messen: Gehäuse, LED-Kuppe, Befestigungsloch → `parameter.py` → neu bauen → **dann** drucken.
2. Prüfteile drucken, mit den echten Teilen testen, Maße anpassen.
3. Display, Jetson-Lochabstand, Boxenflansch nachmessen (stehen ebenfalls mit `# MESSEN` in `parameter.py`).
4. Erst dann die Endteile aus `ausgabe/druck/` drucken (ca. 2471 g).
