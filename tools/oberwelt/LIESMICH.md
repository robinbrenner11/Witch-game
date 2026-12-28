# Oberwelt: eine zusammenhängende Landschaft nach Robins Karte

Stand: 28.12.2026. Vorlage: `art_src/inspo/weltkarte.png`. Fertig ist der Ausschnitt Baum, Garten, Bach, See als Testszene `scenes/world/test/oberwelt.tscn` (im Spiel **F9**, nur Debug-Build). Die alten Orte sind unverändert.

## Warum kein Kachel-Boden mehr

**Problem:** Mit 32er-Kacheln sind Klippen und Ufer immer eckig und Muster wiederholen sich. Deshalb wirkte die Umgebung „generiert“.
**Lösung:** Das Gelände ist ein einziges gemaltes Bild. Es entsteht aus Umrissen in Kartenkoordinaten. Unsichtbar darunter liegt weiter ein `Ground` aus Kacheln: für Schrittgeräusche, Beete und Kameragrenzen.
**Warum das passt:** Runde Formen wie auf der Karte. Ändern heißt: Zahl in `karte.py` ändern, neu bauen.

## Dateien

| Datei | Aufgabe |
|---|---|
| `karte.py` | **Hier wird gestaltet.** Umrisse von Klippen, See, Bach, Wegen, Wald, Zaun, Beeten in Kartenpixeln (10 Kartenpixel = 1 Kachel = 32 px) |
| `maler.py` | malt das Gelände, leitet Kollision und Boden-Kacheln ab |
| `objekte.py` | Brücke, Steg, Gewächshaus, Brunnen, Gartenbogen, Zaun, Bach-Animation |
| `setzen.py` | verteilt Bäume, Büsche, Blumen, Laternen |
| `bauen.gd` | baut die Szene. Sie wird jedes Mal **komplett neu** erzeugt, Handarbeit darin geht verloren |
| `alles.sh` | alles nacheinander. Braucht Python mit numpy, Pillow, scipy, opencv-python |

## Im Spiel

- `Scatter` (`scripts/world/overworld/scatter.gd`) stellt Bäume und Deko nur rund um die Kamera auf. Neue Deko-Arten sind normale `Decor`-Szenen.
- Kollision: `Kanten` (Linien auf Layer 4 `cliffs`). Zauber fliegen darüber.
- `StreamWater` = Bach, `WaterGlints` = Lichtstriche auf dem See (Mondphase), `Bobbing` = schaukelnde Laternen.
- `tests/test_oberwelt.gd` prüft, ob alle Wege der Karte zu Fuß erreichbar sind.

## Noch nicht drin

Nur Ansicht: Pflanzen in den Beeten sind Deko, Mondsteg, Höhle, Hexenpforte, Sammelsachen, Bewohner und Gegner fehlen. Bevor die alten Orte ersetzt werden, brauchen Speicherstand (Beete, Sammelstellen), Tagesabläufe der Bewohner und sichere Zonen eine Zuordnung nach Gebiet statt nach Szene.
