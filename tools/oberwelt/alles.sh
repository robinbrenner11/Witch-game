#!/usr/bin/env bash
# Alles neu: Gelände malen, Objekte malen, verteilen, Szene bauen. Aufruf im Projektordner: bash tools/oberwelt/alles.sh
set -e
cd "$(dirname "$0")"
python3 -W ignore maler.py; python3 -W ignore objekte.py; python3 -W ignore setzen.py
cd ../..; godot --headless --import >/dev/null 2>&1 || true
godot --headless --import >/dev/null 2>&1 || true   # neue Grafiken brauchen manchmal zwei Läufe
godot --headless --script res://tools/oberwelt/bauen.gd
