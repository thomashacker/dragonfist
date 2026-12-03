# Changelog

Every pull request to `main` bumps `VERSION` and adds an entry here.
Format: [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), versions: [SemVer](https://semver.org/lang/de/).

## [1.7.0] – 2026-12-03

### Added
- CAD Phase 2: modularer Sensorkäfig (`cad/kaefig.py`) mit zwei Modulformen, gravierter Kennung 1/2, Nest-Rahmen, Wago-Hauben und Pico-Deckel
- Seitenkonsole (`cad/seitenkonsole.py`) statt Bedienpult: Display-, Steuer- und Technik-Kästchen, Jetson aus dem NVIDIA-Modell (lokal), Kabel zu Display, Encoder, Knöpfen und Jetson
- Transportteile (`cad/transport.py`, `cad/stromdose.py`): Griff, Netzteil-Kasten mit Schubladen, Blenden mit Polster, Boxenflansch mit Stativbolzen
- Kabelprüfung im Build: kein Kabel durch ein Bauteil, Durchdringungen zwischen Kabeln werden gemeldet; Dichtheitsprüfung jedes Druckteils
- Laufzeitmessung je Build-Schritt (`cad/laufzeit.py`), Profiling (`cad/profil.py`), BREP-Zwischenspeicher (`cad/zwischenspeicher.py`)
- `kabel.json` mit allen Kabelwegen für den Verkabelungsplan in der Schmuhlschen Fabrik

### Changed
- Kabelverlegung im Nest kennt Kanalwände, Dome, Schraubklemmen und Pico-Deckel; Pico-Adern auf der anderen Board-Seite laufen um das Board herum
- Stützen der Wago-Hauben stehen dort, wo keine Ader läuft
- USB-Encoder sitzt hinten an der Holzwand, sein USB-B-Stecker trifft den START-Knopf nicht mehr
- Netzteilkabel laufen durch die Kabelkerben der Schubladen zur Kiste
- Build etwa viermal schneller bei gleichem Ergebnis

## [1.6.0] – 2026-12-01

### Added
- Bluetooth-Box: gekoppelte Boxen verbinden sich von selbst, sobald sie eingeschaltet werden (Prüfung alle 10 s); der Tonkanal der App wird dabei neu geöffnet. EINSTELLUNGEN → BLUETOOTH-BOX zeigt die Box und koppelt per OK eine neue Box im Kopplungsmodus (nur die nächste, damit kein Nachbar-Fernseher).
- Reaktion: Das Startsignal ist ein Lichtblitz (beide Streifen weiß, Bild ganz grün), weil der Ton über Bluetooth verzögert kommt.

### Changed
- LED-Streifen zählen die Schläge je Hand: pro Schlag eine LED mehr von unten, grün Treffer, rot daneben; nach 19 beginnt der Zähler von vorn. Keine Zwischenfarben mehr. Pico-Firmware 7: `Z <links> <rechts>` mit `g`/`r` je LED.
- Geräte-Check zählt eine verbundene Bluetooth-Box als Lautsprecher.

### Removed
- Hinweis „KEIN LAUTSPRECHER“ im Hauptmenü.

## [1.5.0] – 2026-12-01

### Added
- Startmeldung im Hauptmenü, solange der USB-Lautsprecher fehlt: „KEIN LAUTSPRECHER · STROM 10 S AUS“. Der Lautsprecher verpasst beim Kaltstart manchmal die USB-Anmeldung; die Jetson-USB-Ports lassen sich nicht stromlos schalten (gemessen), nur Strom aus holt ihn zurück.
- `deploy/schnellstart.sh`: schaltet Dienste ab, die DRAGONFIST nicht braucht (Docker, containerd, ModemManager, NVMe-oF, LVM, Tracker, Update-Hinweise), UEFI-Wartezeit 1 s.

## [1.4.1] – 2026-11-28

### Changed
- Geräte-Check nicht mehr oben rechts und in den Einstellungen, sondern nur in der Kalibrierung (unten: „GERÄTE: ALLE DA“ oder was fehlt).

### Fixed
- Touch wird auch erkannt, wenn er sich als „MPI7002“ statt „Touchscreen“ meldet.

## [1.4.0] – 2026-11-26

### Added
- Mehrere Songs pro Szene: alle `<szene>_theme*.mp3` im Musikordner, bei jedem Start einer zufällig (zweiter Action-Song).
- LED-Streifen zeigen den Fortschritt jeder Hand statt nur die Farbe: A ¼ orange, B ½ blau, zurück aus B ¾ lila, Treffer voll grün, nicht durch ¼ rot. Der Streifen wächst und schrumpft weich, nach dem Treffer blendet er aus (gegen das Flackern). Pico-Firmware 6: `L RRGGBB:n` setzt nur n LEDs von unten.

## [1.3.0] – 2026-11-26

### Added
- Geräte-Check: oben rechts steht rot, was fehlt (Pico, Lautsprecher, Touch, Joystick, dauerhaft unterbrochene Strahlen), sonst „PICO“; dieselbe Liste als Zeile GERÄTE in den Einstellungen.

### Fixed
- OK auf einer reinen Anzeigezeile in den Einstellungen stürzt nicht mehr ab.

## [1.2.0] – 2026-11-25

### Fixed
- Tempo nur noch, wenn es echt messbar ist: steckt ein fremder Arm im selben oder Nachbarstrahl von A, rutscht die Faust von einem A-Strahl zum nächsten (bis 60 ms) oder stößt sie mit dem Arm in A erneut durch B, zählt der Schlag ohne Tempo. Im Präsentationslauf vom 25.11. lagen vorher 7 % der Tempi über 40 km/h, jetzt 0,7 % (und die fallen weiter unter die 40-km/h-Grenze). Replay-Test mit 2 min echter Daten.
- Ø-Tempo erst ab 5 gemessenen Schlägen, TOP ist der zweitbeste Wert statt des Maximums, damit kein Ausreißer zählt.

### Added
- Highscore: je Einstellung eine eigene Liste (z. B. ZEIT 60 S, SCHLÄGE 100), ◀▶ blättert durch alle. BESTE zeigt je Name nur den besten Lauf, NEUESTE alle. TRAINING wertet erst ab 30 s, REAKTION rechnet je Fehlstart 0,1 s drauf.
- Modus PUNKTE: Energie sinkt immer schneller, Treffer füllen nach; 10 Punkte + km/h + 5 für Handwechsel, mal Multiplikator bis ×5 (alle 10 s ohne Fehlschlag oder Pause).
- Bildschirmtastatur für Namen (tippen oder Joystick), ohne Bindestrich.
- Einstellung LICHT 10–100 % (100 % = bisherige 35 %); Pico-Firmware 5 versteht dafür `D <prozent>`.

## [1.1.0] – 2026-11-25

### Added
- Touch-Bedienung: Kachel, Name oder Einstellung antippen wählt und löst aus, in Einstellungen ändert Tippen auf die linke/rechte Hälfte der gewählten Zeile den Wert. Wischen wirkt wie der Joystick, 0,8 s Halten wie ZURÜCK. Berührungen werden ins Hochformat zurückgedreht.

## [1.0.1] – 2026-11-25

### Changed
- Kalibrierung im Hochformat: Strahlen in vier Spalten, Health und Ereignisse darunter, alles in voller Schriftgröße statt verkleinert.

## [1.0.0] – 2026-11-25

Erste Version für den Einsatz.

### Added
- EINSTELLUNGEN > AUTO-UPDATE (Standard AUS) und UPDATE: zeigt eine neue Version an und installiert sie auf OK.
- EINSTELLUNGEN > WLAN: KEIN WLAN trennt das WLAN, um ohne Internet zu testen.

### Fixed
- Kaputte `highscores.json` wird beiseitegelegt statt beim nächsten Speichern überschrieben.
- Highscore-Liste liest die Datei nur noch bei Änderungen statt in jedem Bild.

## [0.24.0] – 2026-11-25

### Added
- Highscore: ▲▼ blättert durch lange Listen, OK/Gelb schaltet zwischen BESTE und NEUESTE (Rang bleibt sichtbar, quer mit Uhrzeit). Nach dem Speichern springt die Liste zum neuen Eintrag.

## [0.23.0] – 2026-11-25

### Added
- Präsentationsmodus: gelben Knopf 5 s halten. Musik (`app/assets/music/praesentation.mp3`, nicht im Repo) blendet ein, beim ersten Drop gehen die Lichter an, beim dritten Enthüllung mit Konfetti; das Logo dreht sich als in Blender gerenderte 3D-Münze (`cad/logo_drehung.py` → `app/assets/logo3d.jpg`). Ende mit Ausblenden, jeder Knopf bricht ab.

### Changed
- Gelber Knopf löst kein OK mehr aus.

## [0.22.0] – 2026-11-25

### Added
- EINSTELLUNGEN > WLAN: ◀▶ wählt ein gespeichertes WLAN, OK verbindet.
- `deploy/hotspot.sh` speichert den Handy-Hotspot als Ersatz-WLAN (niedrigere Priorität, verbindet von selbst, wenn das Haupt-WLAN fehlt).

## [0.21.0] – 2026-11-25

### Changed
- Statistiken: ◀▶ blättert durch die Seiten; danach bleibt die Seite stehen statt weiterzulaufen.

## [0.20.0] – 2026-11-25

### Changed
- Modus-Einstellungen Stelle für Stelle: ◀▶ wählt die Ziffer, ▲▼ ändert sie. ZEIT als MM:SS bis 99:59, SCHLÄGE bis 999, REAKTION bis 99 Runden und Kombo 9; 0 startet als 1.
- Zeitlimit im Spiel und in der Rangliste als MM:SS.

## [0.19.1] – 2026-11-25

### Changed
- FAUSTREGEN ist vorerst experimentell: raus aus dem Modus-Menü und der Highscore-Liste. Code (`app/regen.py`) und der Lauflicht-Befehl der Pico-Firmware bleiben für später.

## [0.19.0] – 2026-11-25

### Added
- Pico-Firmware 4: Befehl `W <Periode ms> <rrggbb>` für ein Lauflicht, das der Pico selbst animiert (Phase ganzzahlig, keine Last in der Abtastschleife, Helligkeit wie bisher begrenzt).
- FAUSTREGEN zeigt den Zieltakt als Lauflicht an der Kiste: wandert pro Takt eine Musterlänge nach oben, grün über Wasser, weiß knapp darunter, rot in Gefahr.

## [0.18.0] – 2026-11-25

### Changed
- FAUSTREGEN: nur zu langsam zählt. Schneller ist immer erlaubt (die Ente bleibt oben), das Ziel steigt ohne Obergrenze.
- Eigener Takt gemittelt über die letzten 3 s; fällt nicht mehr auf 0, wenn die Hand zurück ist.
- Takt als weicher Kick statt Piepen, unter Wasser dumpf. Keine Warntöne, keine Erklärtexte, Blitze nur noch Kulisse.

## [0.17.0] – 2026-11-25

### Changed
- FAUSTREGEN mit Trägheit: jeder Schlag hebt die Ente, dazwischen sinkt sie im Zieltakt. Wer zu langsam wird, sinkt allmählich statt sofort zu verlieren (Pause bei 1/s: 3 s bis zur Gefahrenzone, 6 s bis zum Ende; 20 % zu langsam: rund 25 s).
- Der Takt-Ton gleitet in 9 Stufen mit der Höhe der Ente (E4 … E6), so hört man den Trend früh.
- Kein Countdown mehr: das Spiel beginnt mit dem ersten Schlag. Ente grün in der Mitte, weiß am Rand der sicheren Zone, rot außerhalb.

## [0.16.1] – 2026-11-24

### Fixed
- Leistungstest der Schlag-Logik lag auf dem Jetson bei 97 % seiner Grenze und ließ Updates sporadisch scheitern; Grenze auf 1,5 s (80 000 Flanken).

## [0.16.0] – 2026-11-24

### Changed
- FAUSTREGEN startet immer bei 1 Schlag/s ohne Auswahl und wird stetig schneller (+0,025/s pro Sekunde) statt in Stufen.
- Ton: nur noch der Takt spricht, die Schlag-Töne sind in diesem Modus aus. Jeder Takt-Klick zeigt per Tonhöhe, wie man steht: mittel im Takt, eine Oktave tiefer zu langsam, eine höher zu schnell. Warnsummer bei knapper Luft. Der Blitz ist nur noch zu sehen.

## [0.15.1] – 2026-11-24

### Added
- FAUSTREGEN: Gewitter in den Wolken. Ab und zu blitzt es; ist die Ente zu schnell oben, schlagen Blitze alle 0,5–1 s auf sie ein, mit Aufleuchten und Warnton.

## [0.15.0] – 2026-11-24

### Added
- Modus FAUSTREGEN: einen Schlagtakt halten, der alle 10 s um 0,25 Schläge/s steigt (bis 4/s). Pixel-Szene im App-Stil. Im Bereich ±20 % sitzt die Ente grün auf dem Wasser, zu langsam sinkt sie, zu schnell fliegt sie in die Regenwolke; außerhalb geht die Luft aus. Gewertet wird die Durchhaltezeit, eigene Highscore-Disziplin. Start-Takt und Metronom (TAKT-HILFE) einstellbar.

### Fixed
- `monitor/aufnahmen.py` wertet nur noch die eigentliche Aufnahmedauer aus, nicht die Zeit bis zum Eintippen der gezählten Zahl; „jetzt“ stimmt damit wieder mit der Live-Zählung überein.

## [0.14.0] – 2026-11-24

### Added
- Einstellung AUSRICHTUNG (QUER, HOCH LINKS, HOCH RECHTS) für das hochkant eingebaute Display der Seitenkonsole, Standard HOCH LINKS. Im Vollbild dreht die App das Bild selbst aufs Panel, im Fenster steht es hoch. Umschalten wirkt sofort, auch für den Splash.
- Alle Screens im Hochformat: Kacheln als Spalte, Grafiken mit den Kennzahlen darunter, Highscore ohne Datum, zu breiter Text wird verkleinert.

## [0.13.3] – 2026-11-22

### Changed
- Live-Anzeige in Training, ZEIT und SCHLÄGE: Gesamtzahl groß, links/rechts und Ø klein darunter.

## [0.13.2] – 2026-11-22

### Changed
- End stats focus on the total: the punches page shows the total large and left/right only once as a small split bar; the accuracy page draws all paths in one colour with one combined spread

## [0.13.1] – 2026-11-22

### Added
- Saving a result offers all names from the highscores (most recent first) for a one-press pick; "+ NEUER NAME" opens the letter entry

## [0.13.0] – 2026-11-22

### Added
- Mode ZEIT: pick a time limit (10/20/30/60 s), 5 s countdown, the last 5 s are counted down with ticks; then the training stats
- Mode SCHLÄGE: pick a punch count (10/20/50/100); the clock starts with the first punch and stops at the last
- Mode REAKTION: pick rounds and punches per combo; after a random pause a beep sounds, measured is the time until the combo is through plane B; punching before the beep is a false start and the round repeats
- Highscore tabs TRAINING, ZEIT, SCHLÄGE, REAKTION, each with its own columns and ranking (punches per second, or reaction time)
- Punch results carry the times the fist entered plane A and plane B (`ta_s`, `tb_s`)
- Sounds: tick, los, piep, ende

### Removed
- Hidden ARENA placeholder menu

## [0.12.1] – 2026-11-22

### Added
- Settings: MUSIK on/off mutes only the background music; sound effects stay on

### Fixed
- Settings rows shrink to fit the screen (the last row was cut off)

## [0.12.0] – 2026-11-22

### Added
- Punch recording: choose person (1–9) and punch type (free, slow, fast, left only, right only, arm forward, cross); both are logged, the choice is kept for the next round
- `monitor/aufnahmen.py`: evaluates all recordings in one go (counted truth, live, current logic, B entries, share with speed, median, max; totals per punch type)

### Fixed
- Hand labels could flip for a whole training: two fists in the window are now ordered by position, and each hand's learned position stays on its half
- Retraction speeds above 40 km/h are treated as measurement errors like forward speeds

### Changed
- `monitor/pico.py` holds the device side (channels, protocol, state, serial reader); `monitor/monitor.py` keeps the monitor view
- Menus render at 30 fps, play scenes at 60 fps (less CPU and heat on the Jetson)

## [0.11.2] – 2026-11-22

### Added
- CLAUDE.md: maintenance workflow (replay real runs, failing test first, release and on-device check) and code rules

## [0.11.1] – 2026-11-22

### Fixed
- Serial reader joins lines split by the read timeout instead of parsing the halves as two broken lines
- Settings, highscores and summary.json are written atomically (temp file + rename), so a power cut never leaves a half-written file

### Changed
- Tests: no SCALED renderer under the dummy video driver (suite 18 s → 10 s); redundant tests merged (83 → 66), new tests for split serial lines and atomic writes

## [0.11.0] – 2026-11-22

### Added
- Title screen shows a Wi-Fi symbol: green with the network name when online, grey and crossed out when offline (checked every 10 s in the background)

## [0.10.1] – 2026-11-22

### Fixed
- Bogus speeds up to 82 km/h: an arm already in plane A that slides one beam sideways (neighbour beam freed < 6 ms before) no longer starts a new punch timer; the punch counts without a speed
- Speeds above 40 km/h are treated as measurement errors: the punch counts without a speed

## [0.10.0] – 2026-11-22

### Changed
- START offers only TRAINING for now; STORY and ARENA are hidden

## [0.9.3] – 2026-11-22

### Fixed
- The app writes `summary.json` every 5 s during a run, not only on exit

## [0.9.2] – 2026-11-22

### Fixed
- Double counts: a B beam next to an already broken B beam belongs to the same fist, so one punch through two neighbouring B beams is no longer split between two fists (real training: 92 counted for 93 B entries instead of 99)
- A forearm crossing plane A while another fist is in B no longer ends as a red miss
- A re-punch with an implausibly short time (> 36 km/h) counts without a speed instead of a bogus value

## [0.9.1] – 2026-11-22

### Fixed
- App crashed when a punch counted without a measurable speed (arm stayed in A and pushed through B again); such punches now count everywhere but stay out of speed values

## [0.9.0] – 2026-11-22

### Changed
- Punch detection tracks fists instead of fixed left/right halves: a fist is at most two A beams wide, a B beam belongs to the nearest fist, the hand follows the other fist and each hand's learned position. Diagonal punches through the middle no longer cause a false miss on the other side, and fast alternating punches are no longer merged (real recording at ~7 punches/s: 106 instead of 72 detected, 53/53 left/right)
- A fist that pulls back out of B while the arm stays in A and pushes through B again counts as a new punch
- A short wipe through A without reaching B (< 80 ms) is ignored instead of counted as a miss

### Added
- Settings → SCHLAG-AUFNAHME: punch for 15/30/60 s, then enter how many punches you really did; both go into the run log
- `monitor/analyse.py`: replays a run log through the punch logic like the live app, with block summary, independent B-entry count, per-recording comparison, event list and timeline image
- Regression test replaying a real fast training block

## [0.8.0] – 2026-11-22

### Added
- Training mode (START → TRAINING): endless, no limits, ends with ZURÜCK; live time, punches and last speed per hand
- Animated result pages in a loop: training time, punches (total, left, right, misses), punches per second curve with average and peak, speed curve out and back with averages and maximum, punch paths through the window with accuracy to the centre and spread per hand
- Save with an arcade name entry or discard; highscore table per discipline, reachable from the main menu
- Punch results carry retraction speed and the beams broken on each plane

## [0.7.0] – 2026-11-22

### Changed
- Punch detection runs per side: left and right hand are tracked independently and can punch at the same time; the middle B beam counts only for a side already in its A phase
- Mode screens count test punches per hand

### Added
- Pico firmware 3: takes LED commands from the app (`L <rrggbb> <rrggbb>`, `T` rainbow); falls back to its own colours 3 s after the last command
- LEDs dance in the menus; in modes each side shows its phase: off, orange A broken, green B broken, blue punch counted on retraction, red miss
- A sound for each phase

## [0.6.0] – 2026-11-22

### Added
- Pico firmware 2: WS2812B strips on GP16/GP19, fed piecewise through PIO so beam sampling never blocks (boot fill, dim red idle, side lights up while a beam on that side is broken, 35 % brightness)
- Pico hardware watchdog (8 s): a hung program restarts the board
- Reader wakes a silent Pico (Ctrl-C, Ctrl-B, Ctrl-D) after 3 s without data and reopens the port after two tries

## [0.5.1] – 2026-11-22

### Fixed
- Splash stays fullscreen behind the app, so a restart shows no desktop at all; stops at once on SIGTERM

## [0.5.0] – 2026-11-22

### Added
- Splash service: black screen with "STARTET …" / update status whenever the app is not running, so the desktop stays hidden on boot, update and restart
- Update banner in the app while an update installs
- install.sh sets a black desktop and hides desktop icons and dock

### Fixed
- App and monitor stop the Pico reader thread before exit (no more core dump on stop)

## [0.4.1] – 2026-11-22

### Changed
- CAD wiring (Steckplan, pins.json, Wokwi) follows the B3 → GP22, B5 → GP14 move

## [0.4.0] – 2026-11-21

### Added
- Channels stuck at "interrupted" for more than 5 s are marked DEFEKT and ignored by punch detection; they recover automatically once they see light again

## [0.3.2] – 2026-11-21

### Changed
- Sensor B3 moved from GP26 to GP22, B5 from GP20 to GP14 (wiring fault on the old breadboard rows); Pico firmware must be re-flashed

## [0.3.1] – 2026-11-21

### Changed
- Sign "schmuhlsches wissen" 116 mm wide with two Ø3 mm screw holes for 2.5×16 pan-head screws

## [0.3.0] – 2026-11-21

### Added
- Background music: title theme in menus, action theme in modes, silence during calibration and intro
- Music follows volume and TON setting

## [0.2.2] – 2026-11-21

### Changed
- Mouse cursor hidden while the app runs

## [0.2.1] – 2026-11-21

### Changed
- Bundled font DejaVu Sans Mono Bold (`app/assets/fonts/`, Bitstream Vera license) for app and monitor, same look on PC and Jetson, close to the Wiremod console font
- Title tiles show only START and EINSTELLUNGEN

## [0.2.0] – 2026-11-21

### Added
- Jetson kiosk: app starts after power-on (GDM autologin + systemd user service, restarts on crash)
- Auto-update: polls `origin/main` every 2 min, pulls, installs requirements, runs the tests, restarts the app; rolls back if the tests fail
- `VERSION` file, shown on the title screen
- `CHANGELOG.md`

### Changed
- Title menu: two large square tiles side by side, START and EINSTELLUNGEN
- START opens a second tile menu with STORY and ARENA; ARENA modes as tiles
- Calibration moved into the settings
- Larger fonts and controls everywhere for the 7" display

## [0.1.0] – 2026-11-15

### Added
- Pico sensor firmware with serial protocol (`S`, `E`, `H`, `I`)
- Live monitor with punch detection, speed, sounds and run logging
- App: intro, title menu, arena, settings, calibration, simulated punches, synth sounds
- Tests for punch detection, parser, run log, synth, all scenes and performance budgets
- Parametric build123d CAD model under `cad/`
