"""Bluetooth-Box: gekoppelte Boxen verbinden sich von selbst, sobald sie an sind; der Knopf koppelt auch neue."""
import re
import shutil
import subprocess
import threading

PRUEF_S, NAH = 10.0, -75       # so oft nach der Box schauen · neue Boxen nur, wenn sie näher sind als der Nachbar-Fernseher


def _ctl(*args, t=10):
    try:
        return subprocess.run(["bluetoothctl", *args], capture_output=True, text=True, timeout=t).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _macs(out):
    return re.findall(r"Device ([0-9A-F:]{17})", out)


def _info(mac):
    out = _ctl("info", mac)
    name = re.search(r"Name: (.+)", out)
    rssi = re.findall(r"RSSI: .*?(-\d+)", out)
    return dict(mac=mac, name=name.group(1).strip() if name else mac, audio="Audio Sink" in out,
                gekoppelt="Paired: yes" in out, verbunden="Connected: yes" in out,
                rssi=int(rssi[-1]) if rssi else -999)


class Bluetooth:
    def __init__(self, aktiv=True):
        self.da = aktiv and bool(shutil.which("bluetoothctl"))
        self.name, self.meldung, self.laeuft, self.t = None, None, False, -PRUEF_S

    def tick(self, now):
        if self.da and not self.laeuft and now - self.t >= PRUEF_S:
            self.t = now
            self._start(self._verbinden)

    def koppeln(self):
        if self.da and not self.laeuft:
            self.meldung = "SUCHE …"
            self._start(self._neu)

    def text(self):
        if not self.da:
            return "nicht verfügbar"
        return self.meldung or (self.name or "KEINE BOX – OK koppeln")

    def _start(self, f):
        self.laeuft = True
        threading.Thread(target=self._lauf, args=(f,), daemon=True).start()

    def _lauf(self, f):
        try:
            f()
        finally:
            self.laeuft = False

    def _verbinden(self):
        boxen = [i for i in map(_info, _macs(_ctl("paired-devices"))) if i["audio"]]
        an = next((i for i in boxen if i["verbunden"]), None)
        if an:
            self.name = an["name"]
            return
        self.name = None
        for i in boxen:
            if "Connection successful" in _ctl("connect", i["mac"], t=15):
                self.name = i["name"]
                return

    def _neu(self):
        self._verbinden()
        if not self.name:
            _ctl("--timeout", "12", "scan", "on", t=16)
            neu = [i for i in map(_info, _macs(_ctl("devices"))) if i["audio"] and not i["gekoppelt"] and i["rssi"] > NAH]
            if neu:
                i = max(neu, key=lambda i: i["rssi"])
                self.meldung = f"KOPPLE {i['name']} …"
                _ctl("--agent=NoInputNoOutput", "--timeout", "15", "pair", i["mac"], t=20)
                _ctl("trust", i["mac"])
                self._verbinden()
        self.meldung = None if self.name else "KEINE BOX GEFUNDEN"
