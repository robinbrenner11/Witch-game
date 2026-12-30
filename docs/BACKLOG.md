# Backlog

Stand: 30.12.2026. Aufgabenliste für Sessions, die ohne Robin laufen (Regeln: `CLAUDE.md` Abschnitt 10 und 13).

- **Bereit**: darf ohne Rückfrage umgesetzt werden, von oben nach unten.
- **Wartet auf Robin**: erst anfangen, wenn Robin es nach „Bereit“ verschiebt.
- Eine Aufgabe pro Session. Branch `claude/<thema>`, PR gegen den Arbeitsbranch aus `docs/START.md` (gerade `overworld`).
- Erledigtes nach „Erledigt“ verschieben, mit Datum und PR.

## Bereit

_(leer)_

## Wartet auf Robin

- **Werkzeuge am PC einrichten** (`docs/WERKZEUGE.md`)
- **Nicht übernommen vom Autopilot, weil Robins Fassung anders entschieden hat:** Eule fliegt bei Annäherung weg (bei Robin spricht man sie an), eigene Fassungen von Gnarl, Herbarium, Wasser-Animation, Digitalis-, People- und Bestiarium-Kapitel, Bannkunst (Autopilot: +2 Leben, Hexenklinge/Hexenwirkerin) und Blütenherz (Autopilot: Heilung des Waldes, Glühwürmchen in der Ruine, eigene Grafiken). Einzelnes davon nachholen? Alles liegt noch auf `claude/autopilot`.
- ❓ **Hexenpfade ohne Wirkung:** „Wurzelweise“ (`quality_bonus`), „Mondblut“ (`rare_variants`), „Wirksam“ (`potency`) und „Pfadfinderin“ (`pathfinder`) tun noch nichts; „Nachklang“ verlängert nur Wurfwolken. Das Buch sagt das seit 30.12. ehrlich dazu. Ideen für die Wirkung stehen unter „Vorschläge“.
- **Blütenherz balancieren**, nachdem Robin es gespielt hat (Schwierigkeit, Lesbarkeit der Angriffe)
- **Alte Branches löschen?** Alles vollständig in `overworld` oder überholt: `combat-overhaul`, `quality-overhaul`, `village-hub`, `robin/garten-neu`, `claude/agent-setup`, `claude/gnarl-upgrades`, `claude/herbarium-eintraege`, `claude/zusammenfuehrung`, `claude/werkzeuge`, `claude/hexe-baumstil`, `claude/grafik-ueberarbeitung`, `claude/oberwelt`, `claude/feinschliff`. Nur mit Robins Okay.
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

- 30.12.2026: **Alles in `overworld` zusammengeführt** (PR 5–10), von Robin abgenommen.
- 30.12.2026: **Feinschliff** auf `claude/feinschliff`: Oberwelt als Hauptspiel statt F9 (ersetzt Garten und Seewald), Landschaft mit freien Wegen und bewohntem Garten, Hexe in acht Ansichten, Fenster als eine Familie, Grimoire und Skilltree neu. 129 Tests grün, Dauerlauf ohne Fehler. Vorher/Nachher: `docs/vorher_nachher/feinschliff/`, Mängelliste: `docs/auftraege/feinschliff/MAENGEL.md`.
- 28.12.2026: **Werkzeuge** auf `claude/werkzeuge`: Tests laufen bei jedem Push auf GitHub, Aseprite Wizard 9.8.0, GodotPrompter für Claude Code. Einrichtung am PC: `docs/WERKZEUGE.md`.
- 15.11.2026: **Zusammenführung** von `robin/garten-neu` und `claude/autopilot` auf `claude/zusammenfuehrung`. Fix: Südausgang im Garten war unerreichbar. Übernommen: Tests und QA-Werkzeuge, Titelbildschirm, Name der Hexe, Einstieg, Nachtbuch, Rezept merken, lange Schatten, Hexenring, Uhr-Warnung, Funkeln reifer Pflanzen, HUD-Symbole, Dornkäfer-Knospen, Hexenpfad-Wirkungen, Seewald v2 als Seewald, Gate-Grafiken, Höhlentropfen, NPC-Silhouetten, Hinweise und Reaktionen der NPCs, Speichern und Laden gehärtet. 100 Tests grün, Dauerlauf ohne Fehler.
- 03.–10.11.2026: Autopilot-Läufe auf `claude/autopilot` (Protokoll: `DEV_PROGRESS.md`)
