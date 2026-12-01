#!/bin/bash
# Bootzeit kürzen: Dienste aus, die DRAGONFIST nicht braucht, und kürzere UEFI-Wartezeit. Mehrfach ausführbar.
set -e
sudo systemctl disable --now docker.service docker.socket containerd.service ModemManager.service \
    nvmf-autoconnect.service networkd-dispatcher.service 2>/dev/null || true
sudo systemctl mask lvm2-monitor.service
command -v efibootmgr >/dev/null && sudo efibootmgr -t 1 >/dev/null || true
systemctl --user mask tracker-miner-fs-3.service tracker-extract-3.service 2>/dev/null || true
mkdir -p ~/.config/autostart
for a in gnome-software-service update-notifier org.gnome.Evolution-alarm-notify geoclue-demo-agent \
    ubuntu-advantage-notification ubuntu-report-on-upgrade org.gnome.DejaDup.Monitor print-applet \
    tracker-miner-fs-3 nvpmodel_indicator; do
    if [ -e /etc/xdg/autostart/$a.desktop ]; then printf "[Desktop Entry]\nHidden=true\n" > ~/.config/autostart/$a.desktop; fi
done
echo "Fertig. Wirkt ab dem nächsten Start."
