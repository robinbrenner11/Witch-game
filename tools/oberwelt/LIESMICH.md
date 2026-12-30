# Oberwelt: eine zusammenhängende Landschaft nach Robins Karte

Stand: 30.12.2026. Vorlage: `art_src/inspo/weltkarte.png`. Der Ausschnitt Baum, Garten, Bach, See ist die Oberwelt des Spiels: `scenes/world/overworld.tscn`.

**Zwei Szenen, damit nichts verloren geht:**
- `scenes/world/overworld/overworld_base.tscn` wird von `bauen.gd` erzeugt (Gelände, Deko, Bauwerke, Lichter). Nie von Hand ändern.
- `scenes/world/overworld.tscn` erbt davon und gehört dir: Ausgänge, Startbeete, Mutter Moos, Sperren (Ranken, Mondsteg, Hexenpforte), Hexenring, Wildwuchs. Plätze dafür hält `FREI` in `karte.py` frei.

Der alte Garten und der alte Seewald liegen in `scenes/world/old/`, das Spiel benutzt sie nicht mehr.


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
| `setzen.py` | stellt Bäume, Büsche, Laternen, Bauwerke und Kleinigkeiten auf. Alles läuft über `setz()`: Die ganze Standfläche muss frei sein, Kronen verdecken keine Wege |
| `bauen.gd` | baut die Szene. Sie wird jedes Mal **komplett neu** erzeugt, Handarbeit darin geht verloren |
| `alles.sh` | alles nacheinander. Braucht Python mit numpy, Pillow, scipy, opencv-python |

## Regeln beim Aufstellen (setzen.py)

- Wege, Treppen, Brücke, Steg, Beete, Zaun und Bauwerke bleiben frei. Einzige Ausnahme: Grashalme am Wegrand.
- Wald: innen große Bäume, zum Rand kleinere, dann Büsche und Farn. Jeder Fleck hat ein bis zwei Arten (Ahorn um den Uraltbaum, Tannen an Klippen). Lichtungen stehen in `karte.py` (`LICHTUNGEN`).
- Blumen wachsen in Flecken einer Art, Pilze an Stämmen, Steine an Ufer und Klippen, Laternen nur mit Grund (Kreuzung, Kurve, Treppe, Brücke, Tür).
- Einzelstücke stellt man mit `ding("name", x, y)` auf, sie rutschen zum nächsten freien Platz. Kleinigkeiten malt `docs/art/baumstil/kleinkram.py`.
- `daten/freiflaechen.png` ist die Karte der gesperrten Flächen für den Test.

## Im Spiel

- `Scatter` (`scripts/world/overworld/scatter.gd`) stellt Bäume und Deko nur rund um die Kamera auf. Neue Deko-Arten sind normale `Decor`-Szenen.
- Kollision: `Kanten` (Linien auf Layer 4 `cliffs`). Zauber fliegen darüber.
- `StreamWater` = Bach, `WaterGlints` = Lichtstriche auf dem See (Mondphase), `Bobbing` = schaukelnde Laternen.
- `tests/test_oberwelt.gd` prüft, ob alle Wege der Karte zu Fuß erreichbar sind und nichts auf Wegen oder ineinander steht.

## Noch nicht drin

Nur Ansicht: Pflanzen in den Beeten sind Deko, Mondsteg, Höhle, Hexenpforte, Sammelsachen, Bewohner und Gegner fehlen. Bevor die alten Orte ersetzt werden, brauchen Speicherstand (Beete, Sammelstellen), Tagesabläufe der Bewohner und sichere Zonen eine Zuordnung nach Gebiet statt nach Szene.
