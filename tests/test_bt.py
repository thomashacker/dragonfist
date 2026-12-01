import bt

INFO = {"AA:AA:AA:AA:AA:01": "Name: Box\nPaired: yes\nConnected: no\nUUID: Audio Sink (0000110b)\n",
        "AA:AA:AA:AA:AA:02": "Name: Maus\nPaired: yes\nConnected: yes\n",
        "AA:AA:AA:AA:AA:03": "Name: Nachbar-TV\nPaired: no\nUUID: Audio Sink\nRSSI: 0xffffffa6 (-90)\n",
        "AA:AA:AA:AA:AA:04": "Name: Neue Box\nPaired: no\nUUID: Audio Sink\nRSSI: -48\n"}


def fake(log, verbinden_ok):
    def ctl(*a, t=10):
        log.append(a)
        if a[0] == "paired-devices":
            return "Device AA:AA:AA:AA:AA:01 Box\nDevice AA:AA:AA:AA:AA:02 Maus\n"
        if a[0] == "devices":
            return "".join(f"Device {m} x\n" for m in INFO)
        if a[0] == "info":
            return INFO[a[1]]
        if a[0] == "connect":
            return "Connection successful" if verbinden_ok else "Failed to connect"
        return ""
    return ctl


def test_verbindet_gekoppelte_box(monkeypatch):
    log = []
    monkeypatch.setattr(bt, "_ctl", fake(log, True))
    b = bt.Bluetooth(False)
    b._verbinden()
    assert b.name == "Box" and ("connect", "AA:AA:AA:AA:AA:01") in log
    assert ("connect", "AA:AA:AA:AA:AA:02") not in log


def test_knopf_koppelt_nur_nahe_neue_box(monkeypatch):
    log = []
    monkeypatch.setattr(bt, "_ctl", fake(log, False))
    b = bt.Bluetooth(False)
    b._neu()
    assert [a[-1] for a in log if "pair" in a] == ["AA:AA:AA:AA:AA:04"] and b.meldung == "KEINE BOX GEFUNDEN"
    assert b.text() == "nicht verfügbar"
