#!/bin/bash
# Vergleichsbilder fuer den Feinschliff: bash tools/qa/feinschliff.sh <zielordner, absoluter Pfad>
Z=$1; export PATH=$HOME/.local/bin:$PATH; cd "$(dirname "$0")/../.."; mkdir -p $Z
OW=res://scenes/world/test/oberwelt.tscn; SH=res://scenes/world/shelter.tscn; IT=potion_growth:2,potion_mending:3,potion_ember_bomb:2,crop_blood_rose:4,dusk_berries:3,moon_water:2
s(){ o=$1; shift; timeout 100 bash tools/qa/shot.sh out=$Z/$o.png lang=de hour=23 "$@" >/dev/null 2>&1 || echo "FEHLER $o"; }
s ow_karte level=$OW map=1 frames=200
i=1; for p in 1561,640 1561,850 1190,880 1950,900 660,360 1561,1130 560,1310 1390,1890; do s ow_$i level=$OW pos=$p frames=40; i=$((i+1)); done
s ow_neumond level=$OW pos=1561,1130 day=1 frames=40
s unterschlupf level=$SH frames=40
s inventar level=$SH items=$IT press=inventory frames=30
s brauen level=$SH items=$IT brew=1 frames=30
EV=harvest/mandrake:6,harvest/ghost_fern:6,harvest/lantern_berry:6,brew/potion_growth:8,forage/moonmoss:8,cleanse/blight_beetle:8
FL=met_gnarl,met_wren,met_watchman,met_mother_moss,met_ugo
for c in cover recipes digitalis herbalism brewing wildcraft warding bonding journal people herbarium bestiary; do s buch_$c level=$SH items=$IT events=$EV flags=$FL book=$c frames=60; done
