# Backlog

Stand: 30.12.2026. Aufgabenliste für Sessions, die ohne Robin laufen (Regeln: `CLAUDE.md` Abschnitt 10 und 13).

- **Bereit**: darf ohne Rückfrage umgesetzt werden, von oben nach unten.
- **Wartet auf Robin**: erst anfangen, wenn Robin es nach „Bereit“ verschiebt.
- Eine Aufgabe pro Session. Branch `claude/<thema>`, PR gegen den Arbeitsbranch aus `docs/START.md` (gerade `claude/feinschliff`, nach Robins Test `overworld`).
- Erledigtes nach „Erledigt“ verschieben, mit Datum und PR.

## Bereit

_(leer: erst Robins Test der Zusammenführung)_

## Wartet auf Robin

- **Feinschliff testen** (`claude/feinschliff`, baut auf `claude/oberwelt` auf, enthält alles davor):
  - Neues Spiel und ein alter Spielstand: Stehen die alten Pflanzen in den neuen Beeten? Was keinen Platz fand, kommt als Samen in die Tasche (ist sie voll, beim nächsten Laden)
  - Laufen: weiches Anlaufen und Bremsen, acht Ansichten, Schweben mit Shift. Fühlt sich das gut an oder zu träge?
  - Oberwelt: Helligkeit an deinem Monitor, Ausgänge zu Wald, Dorf, Sumpf und Höhle, Mondsteg bei Vollmond, neue Hexenpforte
  - Bedienung: E nimmt das angeschaute Ziel, Tastenanzeige neben der Leiste, Tafel mit Angaben zum Item
  - Grimoire: Blättern (A/D), Kapitel (W/S), Pfeile und E im Skilltree, Pfad wählen, Geschenke nehmen
- ❓ **Symbol der Hexenstärke:** Siegel (eingebaut) oder Hand (Stufe 1 liegt als Entwurf in `assets/ui/grimoire/hand.png`)? Bei „Hand“ fehlen noch die Stufen 2–6
- **Alle Grafiken im Baumstil testen** (`claude/grafik-ueberarbeitung`, baut auf `claude/hexe-baumstil` und `claude/werkzeuge` auf): einmal durch alle Orte laufen, dazu Käfer und Blütenherz bekämpfen, brauen, Buch öffnen. Alte Grafiken liegen in `art_src/alt/`.
- **Werkzeuge am PC einrichten** (`docs/WERKZEUGE.md`), danach `claude/werkzeuge` mergen
- **Zusammenführung testen** (`claude/zusammenfuehrung`, 15.11.): Robins lokaler Stand vom 18.10. plus alles vom Autopilot, was ihm fehlte. Danach nach `overworld` und `main` mergen. Zum Testen:
  - Neues Spiel (F2 löscht den Spielstand): Titelbildschirm, Intro mit Namensfrage, Einstieg am Lesepult
  - Garten: Südausgang führt jetzt in den Seewald (lag vorher unter der Kartenwand)
  - Seewald (früher v2, F9 entfällt): Ranken-Treppe und Mondsteg mit eigenen Grafiken, Tropfen am Höhlenspalt
  - Schlafen: erst die Nachtbilanz, dann ein Traum (falls einer ansteht). Nervt die Bilanz jede Nacht?
  - Rezept merken (Knopf auf der Rezeptseite), lange Schatten bei zunehmendem Mond, Uhr pulsiert ab 5 Uhr
  - Gnarl antwortet jetzt direkt nach Gabe und Upgrade; Nachtwächter erzählt von Gnarls Kerze und vom Nebel
  - Nach dem Blütenherz: Reaktionen von Nachtwächter, Mutter Moos und Gnarl; die Pilzringe in Garten und Wald werden zum Hexenring (Schnellreise)
- **Nicht übernommen vom Autopilot, weil Robins Fassung anders entschieden hat:** Eule fliegt bei Annäherung weg (bei Robin spricht man sie an), eigene Fassungen von Gnarl, Herbarium, Wasser-Animation, Digitalis-, People- und Bestiarium-Kapitel, Bannkunst (Autopilot: +2 Leben, Hexenklinge/Hexenwirkerin) und Blütenherz (Autopilot: Heilung des Waldes, Glühwürmchen in der Ruine, eigene Grafiken). Einzelnes davon nachholen? Alles liegt noch auf `claude/autopilot`.
- ❓ **Hexenpfade ohne Wirkung:** „Wurzelweise“ (`quality_bonus`), „Mondblut“ (`rare_variants`), „Wirksam“ (`potency`) und „Pfadfinderin“ (`pathfinder`) tun noch nichts; „Nachklang“ verlängert nur Wurfwolken. Das Buch sagt das seit 30.12. ehrlich dazu. Ideen für die Wirkung stehen unter „Vorschläge“.
- **Blütenherz balancieren**, nachdem Robin es gespielt hat (Schwierigkeit, Lesbarkeit der Angriffe)
- **Alte Branches löschen?** `combat-overhaul`, `quality-overhaul`, `claude/agent-setup`, `claude/gnarl-upgrades`, `claude/herbarium-eintraege` sind überholt. Nur mit Robins Okay.
- ❓ **Freundschaftssystem** (Herzen, Geschenke): Umfang klären
- **Große Welt-Sprites der Bitterblüte** (`docs/auftraege/grafik_auftrag_bitterbloom.md`), macht Robin

## Vorschläge

Von Claude notiert, nicht gebaut. Robin entscheidet, ob sie nach „Bereit“ wandern.

- Robins Stand regelmäßig pushen, damit Autopilot-Läufe darauf aufbauen (sonst entstehen wieder zwei Fassungen)

Aus dem Feinschliff (30.12.2026):

- 🔮 **Wurzelweise** (Qualität): Reife Pflanzen haben eine kleine Chance auf ein „edles“ Exemplar. Ein Trank mit einer edlen Zutat wirkt länger, Bewohner nehmen edle Gaben lieber.
- 🔮 **Mondblut** (seltene Varianten): In der Vollmondnacht reift ab und zu eine Pflanze in Mondfarbe. Eigener Eintrag im Herbarium.
- 🔮 **Wirksam** (stärkere Tränke): Heiltränke +2 Leben, Wurftränke +1 Schaden. Das kleinste der vier, reine Zahlen.
- 🔮 **Pfadfinderin** (Abkürzungen): Ein Trampelpfad auf der Oberwelt (zum Beispiel Steg → Garten), den nur sie öffnen kann.
- 🔮 **Nachklang** auch für getrunkene Tränke, dann stimmt der Text ohne Zusatz.
- 🔮 **Q und R:** Beide bedeuten im Kampf etwas anderes als im Garten. Die Anzeige neben der Leiste zeigt es jetzt; sauberer wäre eine feste Taste je Bedeutung.
- 🔮 **Mehr Beetplatz:** Die neue Oberwelt hat 43 Beetfelder, der alte Garten erlaubte mehr. Ein weiteres Beet könnte eine Belohnung sein (Kräuterkunde oder Gnarl).
- 🔮 **Nordweg:** Der Weg über die Brücke endet an einer Sperre. Er bietet sich als Anfang des nächsten Kartenstücks an.

## Erledigt

- 30.12.2026: **Feinschliff** auf `claude/feinschliff`: Oberwelt als Hauptspiel statt F9 (ersetzt Garten und Seewald), Landschaft mit freien Wegen und bewohntem Garten, Hexe in acht Ansichten, Fenster als eine Familie, Grimoire und Skilltree neu. 129 Tests grün, Dauerlauf ohne Fehler. Vorher/Nachher: `docs/vorher_nachher/feinschliff/`, Mängelliste: `docs/auftraege/feinschliff/MAENGEL.md`.
- 28.12.2026: **Werkzeuge** auf `claude/werkzeuge`: Tests laufen bei jedem Push auf GitHub, Aseprite Wizard 9.8.0, GodotPrompter für Claude Code. Einrichtung am PC: `docs/WERKZEUGE.md`.
- 15.11.2026: **Zusammenführung** von `robin/garten-neu` und `claude/autopilot` auf `claude/zusammenfuehrung`. Fix: Südausgang im Garten war unerreichbar. Übernommen: Tests und QA-Werkzeuge, Titelbildschirm, Name der Hexe, Einstieg, Nachtbuch, Rezept merken, lange Schatten, Hexenring, Uhr-Warnung, Funkeln reifer Pflanzen, HUD-Symbole, Dornkäfer-Knospen, Hexenpfad-Wirkungen, Seewald v2 als Seewald, Gate-Grafiken, Höhlentropfen, NPC-Silhouetten, Hinweise und Reaktionen der NPCs, Speichern und Laden gehärtet. 100 Tests grün, Dauerlauf ohne Fehler.
- 03.–10.11.2026: Autopilot-Läufe auf `claude/autopilot` (Protokoll: `DEV_PROGRESS.md`)
