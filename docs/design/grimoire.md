# Bitterbloom – Grimoire (Vesperas Buch)

Stand: 08.10.2026. Ergebnis der eigenen Grimoire-Session. Ergänzt `docs/design/game_design.md` (Abschnitt 3 „Das Grimoire“, offene Frage 3). Wo sich beide widersprechen, gilt **dieses Dokument**.

Legende: ✅ entschieden · 💡 Idee, gefällt, noch nicht fest · 🔮 später · ❓ offen · ❌ verworfen

Schriftregeln für Spieltexte gelten weiter: keine Gedankenstriche, keine typografischen Anführungszeichen, keine Auslassungspunkte. Alle Spieltexte auf Englisch, über `tr()`.

---

## 0. Ausgangslage im Repo

Bereits vorhanden und wird **ersetzt bzw. umgebaut**:
- `scripts/systems/journal.gd` (Autoload `Journal`): Buch gefunden, lose Seiten, erste Ziele. → wird zum Autoload `Grimoire` (siehe 5).
- `scripts/ui/recipe_book.gd` + `scenes/ui/recipe_book.tscn`: Seite 1 = Vesperas Notiz mit durchgestrichenen Zielen, danach je Rezept eine Seite. → wird durch das neue Buch ersetzt.
- `scripts/world/loose_page.gd`: lose Seite mit `recipe_result_id`. → bekommt eine `page_id` und verweist auf `PageData`.
- `scripts/world/lectern.gd`: Lesepult im Unterschlupf, Buch liegt darauf. → bleibt, bekommt Opfer-Ritual und Pfadwechsel.
- Taste `book` (B) öffnet das Buch, Spiel pausiert. ✅ bleibt.

Behalten aus dem alten Buch:
- ✅ Vesperas Notiz („Wer das hier liest ...“) mit den ersten Zielen, durchgestrichen wenn erledigt. Wird der **Innendeckel**.
- ✅ Unbekannte Rezepte zeigen so viele `brew_unknown`-Icons wie Zutaten.

---

## 1. Aufbau und Navigation

### Grundprinzip
- ✅ Jede Ansicht ist eine **aufgeschlagene Doppelseite**: links Übersicht, rechts Detail.
- ✅ Bei Sammel-Kapiteln (Recipes, Digitalis, People, Herbarium, Bestiary): links ein Raster, der angeklickte Eintrag rechts groß.

### Kapitel (Lesezeichen am rechten Buchrand, 11 Stück in 3 Gruppen)

| Gruppe | Kapitel | Inhalt links | Inhalt rechts | Ab wann |
|---|---|---|---|---|
| (Innendeckel) | Vesperas Notiz | Notiz mit ersten Zielen | Hand mit Fingerspitzen (Hexenstärke), später Name der Spielerin als neue Besitzerin | Buch gefunden |
| Werkzeug | **Recipes** | Raster mit Filtern | Rezept-Detail | Buch gefunden |
| Werkzeug | **Digitalis** | Raster der Formen | Form-Detail, Upgrades | Buch gefunden (Staff) |
| Disziplinen | **Herbalism** | Stufe, Ranke, Stufenliste | Hexenpfade | Buch gefunden |
| Disziplinen | **Brewing** | wie oben | wie oben | Buch gefunden |
| Disziplinen | **Wildcraft** | wie oben | wie oben | Buch gefunden |
| Disziplinen | **Warding** | wie oben | wie oben | 🔒 versiegelt bis Kampfmodus |
| Disziplinen | **Bonding** | wie oben | wie oben, Porträt der Katze | 🔒 versiegelt bis Katze |
| Welt | **Journal** | Eintrag | Eintrag / Fortsetzung | erste Journal-Seite |
| Welt | **People** | Porträt-Raster | Person-Detail | Buch gefunden |
| Welt | **Herbarium** | Raster | Eintrag | Buch gefunden |
| Welt | **Bestiary** | Raster | Eintrag | erster Kampf |

- ✅ **Recipes ist ein eigenes Kapitel**, nicht Teil von Brewing.
- ✅ **Vespera's Journal ist kein Levelsystem.** Fortschritt = gefundene Seiten; große Freischaltungen hängen an bestimmten Seiten. Damit gibt es **5 Disziplinen** (Herbalism, Brewing, Wildcraft, Warding, Bonding).
- ✅ **Digitalis** bekommt ein eigenes Kapitel (Waffenformen).
- ✅ **People** kommt rein, mit kurzer Beschreibung und Freundschaftsstufe.
- ✅ **Träume** bekommen kein eigenes Kapitel. Sie stehen als kurzer Eintrag im Journal, mit kleinem Mond-Symbol.
- ✅ **Gesperrte Kapitel** sind als Lesezeichen sichtbar, aber versiegelt: von der Bitterblüte überwuchert.

### Recipes (Bedienung)
- ✅ Filter oben links: `All` · `Pour` · `Drink` · `Throw` · `Gift`, 🔮 später `Craft`.
- ✅ Feste Plätze im Raster, Lücken bleiben sichtbar (gepunktete leere Plätze).
- ✅ Drei Zustände pro Rezept:
  - **unknown**: `?`-Icons, Anzahl = Zutaten;
  - **hinted**: durch NPC-Gerücht ist mindestens eine Zutat bekannt, das Gerücht steht als Notiz dabei, Icon als Silhouette mit `~`;
  - **known**: vollständig.
- ✅ Markierung **„ready to brew“** (kleines goldenes Quadrat), wenn alle Zutaten in Inventar oder Truhe liegen.
- ✅ Rechte Seite: Zutaten mit Bestand (`2/1`, fehlende rot), Ergebnis, Trankart, Wirkung, „Brewed 2x“, beste Qualität (Sterne), Vesperas Randnotiz.
- ✅ **Klick auf eine Zutat springt zum Herbarium-Eintrag** (Fundort). Fehlende Zutat wird als Link angezeigt („Missing: Nightshade >“).
- ✅ Im **Brau-Fenster** öffnet ein Knopf das Rezeptbuch; **„Brew this“** legt die Zutaten automatisch in den Kessel. Experimentieren von Hand bleibt möglich.
- ✅ 06.11. **Rezept merken (Pin):** Knopf „Rezept merken“ auf jeder bekannten Rezeptseite; rechts oben unter Uhr und Mond stehen dann Trank und Zutaten mit Bestand (fehlende rot, alles da = Trank golden). Gespeichert (`Brewing.pinned`), verschwindet beim Ansetzen genau dieses Rezepts, ausgeblendet bei offenem Buch/Fenster. `scripts/ui/recipe_pin.gd`

### Digitalis
- ✅ Links Raster der Formen (Staff, Sickle, Thornwhip, Rootmaul). Unbekannte Formen als Silhouette mit Hinweis (z. B. „Gnarl knows more.“).
- ✅ Rechts: Form groß, Linksklick, Rechtsklick, Overworld-Nutzen, Upgrade-Stufe als Kerben, was Gnarl für die nächste Stufe braucht.

### People
- ✅ Links Porträts im Dialog-Porträtrahmen; Unbekannte als vorhandene `?`-Silhouette.
- ✅ Rechts:
  - Name und wo man sie findet;
  - kurzer Eindruck **in der Handschrift der Spielerin**, wächst mit der Freundschaft;
  - **Freundschaft: 5 Herzen**, jedes Herz bringt eine kleine Szene oder Freischaltung;
  - Vorlieben, die erst durch Geschenke aufgedeckt werden;
  - Tausch-Schwerpunkt;
  - später: Verbindung zur Blüte.

### Herbarium und Bestiary
- ✅ Einträge mit Fakten, die nach und nach aufgedeckt werden (Fundort, Mondphase, beste Qualität; bei Wesen: befallen/gereinigt, Schwächen, Beute).
- ✅ Belohnung für volle Seiten (z. B. seltene Samen, Wurftrank-Rezept).

### Journal
- ✅ Feste Plätze in Vesperas Zeitfolge. Fehlende Seiten sind **ausgerissene Stummel** mit halbem Wort oder kleiner Skizze als Hinweis auf den Fundort.

### Zwei Handschriften
- ✅ Was von Vesperas Seiten stammt, steht in **ihrer Tinte** (Bordeaux tief / Bordeaux für Überschriften).
- ✅ Was die Spielerin selbst entdeckt (Rezept durch Experiment, Pflanze, Wesen, Eindrücke von Personen), steht in **ihrer Tinte: Magenta**.
- 💡 Wie es im Spiel wirkt, wird getestet. Technisch reicht zunächst die Farbe (gleiche Schrift).

### Navigation
- ✅ **B** öffnen/schließen, **Esc** schließen, Spiel pausiert.
- ✅ Öffnet dort, wo es etwas Neues gibt (mit kurzer Animation). Am Kessel direkt bei Recipes. Sonst auf der zuletzt gelesenen Seite.
- ✅ **A/D oder ←/→** blättern, **W/S oder ↑/↓** Kapitel wechseln.
- ✅ Maus: Lesezeichen klicken, Eintrag links klicken, Mausrad blättert.
- ✅ Neues glimmt leicht magenta (Lesezeichen und Eintrag), bis es einmal angesehen wurde.

---

## 2. Seiten finden und wiederherstellen

### Seitenzustände
- ✅ **Lose Seite:** aufheben, sofort im Buch (wie bisher).
- ✅ **Befallene Seite:** von der Bitterblüte überwuchert, unleserlich. Wird am **Lesepult** mit einem **Opfer** wiederhergestellt.
- ✅ **Fragmente:** wichtige Journal-Seiten sind in 2–3 Teile zerrissen; erst wenn alle da sind, ist die Seite ganz.

### Fundorte
- ✅ Versteckt in der Welt (Hütten, unter Wurzeln, bei Inschriften); glimmen nachts magenta.
- ✅ **Liquid Moonlight** macht versteckte Seiten sichtbar.
- ✅ Befallene Seiten liegen nur in befallenen Gebieten; bei Neumond treibt die Blüte manchmal neue heraus.
- ✅ Jedes **Blütenherz** lässt eine große Schlüsselseite fallen.
- ✅ NPCs: die Eule deutet Hinweise, Ugo tauscht heimlich befallene Seiten, manche Herz-Stufen schenken eine Seite.
- ✅ Stummel im Journal geben Hinweise auf den Fundort.
- 💡 Weitere kreative Fundorte, z. B. eine Seite, die im Garten wächst, oder die die Katze findet.
- 🔮 **Angeln** als neues Feature: Seite an der Angel oder von einem angelnden NPC (Teaser).

### Opfer am Lesepult
- ✅ Gleiche Bedienung wie das Brau-Fenster (Opfer-Felder per Drag & Drop).
- ✅ Verlangt werden: einfache Zutaten (z. B. 3 Owl Feather), **verdorbene Zutaten** für wichtige Seiten, manchmal ein Trank, der über die Seite gegossen wird.
- ✅ **Mondbedingungen** bei manchen Opfern (z. B. „only beneath a full moon“).
- ✅ Man kann nicht scheitern; fehlt etwas, wird genau angezeigt, was.
- ✅ Animation: Ranken welken, Vesperas Tinte kommt Zeile für Zeile zurück.

### Belohnungen
- ✅ **Jede Seite hat einen Lore-Schnipsel und genau eine Hauptbelohnung.** Ersetzt „Jede Seite bringt Rezept, Lore und Freischaltung“ aus dem Game-Design-Dokument. Mögliche Hauptbelohnungen:
  - Rezept;
  - neue Digitalis-Form oder Bauplan (Kessel- oder Garten-Upgrade);
  - Hinweis auf einen Ort (neues Gebiet, Versteck);
  - Traum in der nächsten Nacht (nur Journal-Seiten);
  - Erfahrungspunkte-Schub für eine Disziplin.
- ✅ Belohnungen für volle Seiten in Herbarium und Bestiary.

### Umfang Akt 1 (💡)
- Ungefähr **12 Seiten**: 4 Rezepte, 5 Journal, 1 Digitalis, 2 Hinweise.
- Davon 2–3 befallen, eine ist die Schlüsselseite vom ersten Blütenherz.

---

## 3. Disziplinen

### Stufen
- ✅ **Höchststufe 10** zu Beginn; in den Daten festgelegt, später auf 15/20 erweiterbar ohne Codeänderung.
- 💡 Zielwerte Ende Akt 1 (ca. 24 Nächte): Herbalism und Brewing ca. 5, Wildcraft ca. 4, Warding 3–4, Bonding 1–2. Erfahrungskurve danach austarieren.
- ✅ **Jede Stufe bringt etwas Sichtbares** (Samen, Rezept, Qualitätschance, Zutatenplatz ...), keine reine Zahl.
- ✅ **Stufe 5 und 10 sind Meilensteine** mit Hexenpfad-Wahl.

### Erfahrungspunkte
- ✅ Entdecken schlägt Wiederholen: große Erfahrungspunkte beim ersten Mal.

| Disziplin | kleine Erfahrungspunkte | große Erfahrungspunkte (erstes Mal) |
|---|---|---|
| Herbalism | pflanzen, ernten | neue Pflanze, erste perfekte Qualität |
| Brewing | brauen | neues Rezept, besonders durch eigenes Experiment |
| Wildcraft | sammeln | neuer Ort, Seite gefunden, neuer Herbarium-Eintrag |
| Warding | Wesen reinigen, zaubern | neues Wesen im Bestiary, Blütenherz |
| Bonding | Zeit mit der Katze, füttern, streicheln | neue Fähigkeit benutzt |

- ✅ **Abschwächung bei Wiederholung:** pro Nacht ein Zähler je Aktion; ab einer Schwelle 50 %, später 25 %; Reset beim Schlafen. (Schwellen als Daten.)

### Hexenpfade
- ✅ **Baum mit Abhängigkeit:** Stufe 5 wählt A oder B; die zwei Optionen auf Stufe 10 hängen von der Wahl auf Stufe 5 ab (4 Endzustände je Disziplin).
- ✅ **Wahl änderbar** am Lesepult, kostet aber **seltene Items**.
- ✅ Keine Popup-Pflicht: Das Lesezeichen glimmt, gewählt wird in Ruhe im Buch.
- 💡 Erste Pfad-Ideen (Namen und Effekte vorläufig, Robin ergänzt evtl. eigene):

| Disziplin | Stufe 5 | Stufe 10 nach A | Stufe 10 nach B |
|---|---|---|---|
| Herbalism | A **Wildheart** (mehr Ertrag) · B **Rootwise** (mehr Qualität) | Overgrowth (Wachstum breitet sich aus) / Seedkeeper (mehr Samen) | Moonblood (seltene Varianten) / Nightshade Tamer (keine Strafe unter der Kuppel, Nachtschatten nützlich) |
| Brewing | A **Twin Brew** (2 Tränke pro Brauen) · B **Potent** (stärkere Wirkung) | Cauldron Chorus (3 auf einmal) / Patient Fire (Chance auf Bonus-Trank über Nacht) | Lingering (längere Dauer) / Volatile (größere Wurftränke) |
| Wildcraft | A **Forager** (mehr Funde, schneller nachwachsen) · B **Seeker** (Seiten/Verstecke glimmen weiter) | Bountiful / Moonpicker (Mondmoos auch außerhalb Vollmond) | Pathfinder (Abkürzungen) / Pagefinder (Fragmente auf der Karte) |
| Warding | A **Hexblade** (Nahkampfformen) · B **Hexcaster** (Fernzauber, Hexenkraft) | ❓ nach Kampf-Prototyp | ❓ nach Kampf-Prototyp |
| Bonding | ❓ hängt von den Fähigkeiten der Katze ab | | |

### Hexenstärke
- ✅ **Summe aller Disziplin-Stufen.** Bringt mehr maximale Hexenkraft und ist Bedingung für große Dinge (z. B. „Dieses Blütenherz verlangt Hexenstärke 15“).
- Wird auf dem Innendeckel als Symbol mit **6 Stufen** gezeigt: ✅ das Siegel, siehe Abschnitt 5d.

---

## 4. Optik

Bezug: Mockups `grimoire_mockup_A_2x.png` (Pergament, gewählt) und `grimoire_mockup_B_2x.png` (dunkle Seiten, verworfen). Bei Bedarf nach `docs/art/vorschau/` legen.

### Grundstil
- ✅ **Pergament** (Version A). ❌ Dunkle Seiten (B).
- ✅ Einband: Bordeaux-Leder (Bordeaux tief / Bordeaux dunkel) mit Tiefschwarz-Kontur und **Gold-Ecken** wie beim Dialograhmen.
- ✅ Papier: Knochen als Grundton, zum Falz hin Laken Schatten / Laken Schatten tief; Seitenkanten als Stapel unten und außen.
- ✅ Farben nur aus `docs/art/hexen_palette.gpl` (inkl. gelockerter Zwischentöne).
- ✅ Tinten:
  - Fließtext: Aubergine;
  - Vespera: Bordeaux tief (Text), Bordeaux (Überschriften);
  - Spielerin: **Magenta**;
  - Nebeninfos: Laken Schatten tief;
  - Akzente/Linien: Gold dunkel.
- ✅ Hintergrund des Spiels wird beim Öffnen zu ca. 70 % mit Tiefschwarz abgedunkelt.

### Maße (1×, Viewport 640×360, Fenster 2× skaliert)
- ✅ Einband 500×312 (x 70–570, y 26–338).
- ✅ Zwei Seiten je ca. 234×296, Falz 8 px.
- ✅ Lesezeichen 13 px breit, aktives 18 px, Höhe 18 px, Gruppen mit 6 px Abstand.
- ✅ Raster-Plätze 24×24, Item-Icons 16×16.
- ✅ Zeilenabstand 11 px, ca. 34 Zeichen pro Zeile.

### Schrift
- ✅ **Überschriften in derselben Schrift wie der Fließtext** (eine Schrift fürs ganze Buch). Überschriften nur über Farbe und Goldlinie abgesetzt. ❌ Eigene Fraktur-Überschriften (Jacquarda Bastarda 9 / Jacquard 12 getestet).
- ✅ (vorläufig, 08.10.2026) **Alkhemikal** für das ganze Spiel. Früher: m5x7 erinnert Robin an Minecraft. Kandidaten zum Vergleich im Mockup:
  - **Alkhemikal** (jeti, CC BY 4.0, Nennung im Abspann): Alchemie-/Fantasy-Charakter;
  - **Silver** (Poppy Works, CC BY 4.0, Nennung; Lizenz nötig ab 100.000 $ Umsatz): weich, für Spiele, viele Sprachen.
  - Bis zur Entscheidung bleibt m5x7. Die Schrift muss im Theme zentral austauschbar sein.

### Lesezeichen
- ✅ Vorerst farbige Bänder (je Kapitel eigene Farbe). 🔮 Icons später.

### Fortschrittsanzeige
1. ✅ **Mond als Vollständigkeit** je Kapitel oben rechts (Neumond bis Vollmond, 8 Phasen) plus Zahl (`5/15`).
2. ✅ **Erfahrungsranke** bei Disziplinen: wächst am Seitenrand, jede Stufe ein Blatt, Meilensteine als Knospen, die nach der Pfadwahl aufblühen.
3. ✅ **Hand auf dem Innendeckel** mit dunkler werdenden Fingerspitzen (Hexenstärke).
4. ✅ **Zwei Handschriften:** mit der Zeit mehr Magenta im Buch.
5. ✅ **Versiegelte Kapitel und befallene Seiten** mit welken Ranken (Laub dunkel, Welk oliv) und Magenta-Knospen, wie die Bitterblüte in der Welt.
6. ✅ **Wiederhergestellte Seiten** behalten eine kleine Fingerhut-Verzierung am Rand.
7. ✅ **Lücken:** ausgerissene Stummel (Journal), gepunktete leere Plätze (Raster).
8. ✅ **Buchblock wird dicker** mit mehr Seiten; zweites Lesepult-Sprite mit weniger überwuchertem Buch.

### Animationen
- ✅ Umblättern 3–4 Frames.
- ✅ Neue Einträge schreiben sich Wort für Wort hinein, Tintenklecks am Ende.
- ✅ Ranken welken beim Wiederherstellen (ca. 6 Frames), danach Magenta-Glimmen.
- ✅ Neues glimmt pulsierend wie die losen Seiten in der Welt.

---

## 5. Technik (Godot)

### Prinzip
- ✅ **Datengetrieben wie `RecipeData`:** jeder Eintrag eine `.tres` in einem Ordner unter `data/`, automatisch geladen über `ResourceLoader.list_directory()`. Neuer Inhalt = neue Datei, kein Code.
- ✅ Alle Texte als `tr()`-Schlüssel (englische CSV).

### Datenklassen (Vorschlag für Ordner und Felder)

| Klasse | Ordner | Wichtige Felder |
|---|---|---|
| `ChapterData` | `data/grimoire/chapters/` | `id`, `group` (tool/discipline/world), `order`, `tab_color`, `tab_icon` (🔮), `template` (index_detail / discipline / journal), `unlock` (Bedingung) |
| `DisciplineData` | `data/grimoire/disciplines/` | `id`, `max_level`, `xp_curve: Array[int]`, `xp_sources: Dictionary` (Aktion → klein/groß), `repeat_thresholds`, `level_rewards: Array[RewardData]`, `milestone_levels: [5, 10]` |
| `PathData` | `data/grimoire/paths/` | `id`, `discipline_id`, `level`, `requires_path_id` (für Stufe 10), `effects: Array[RewardData]`, `respec_cost: Array` (seltene Items) |
| `PageData` | `data/grimoire/pages/` | `id`, `kind` (recipe/journal/digitalis/hint), `state` (loose/blighted/fragments), `fragment_count`, `offering: Array` (Item-ID + Anzahl), `moon_condition`, `reward: RewardData`, `lore_key`, `journal_order`, `dream_id` |
| `EntryData` | `data/grimoire/entries/` | `id`, `chapter` (herbarium/bestiary/people), `page_group`, `facts: Array[String]` (Schlüssel, einzeln aufdeckbar), `page_reward: RewardData` |
| `RewardData` | eingebettet | `type` (recipe, item, digitalis_form, location, xp, stat), `target_id`, `value` |

- People liest Grunddaten aus `NpcData` (`data/npcs/`), Freundschaft aus dem Beziehungssystem.
- Rezepte bleiben in `data/recipes/`; `RecipeData` bekommt optional `category` (pour/drink/throw/gift/craft) und `margin_note_key`.

### Autoload `Grimoire` (ersetzt `Journal`)
- ✅ Hält nur den Spielstand:
  - Buch gefunden, erledigte erste Ziele;
  - Seiten: gefunden / Fragmente / wiederhergestellt;
  - XP und Stufe je Disziplin, gewählte Pfade;
  - aufgedeckte Einträge und Fakten, Rezept-Zustände (unknown/hinted/known);
  - „schon gesehen“-Markierungen (für das Glimmen);
  - wer etwas geschrieben hat (Vespera oder Spielerin);
  - Wiederholungszähler der aktuellen Nacht.
- ✅ `get_save_data()` / `load_save_data()` wie bisher; **alte Spielstände übernehmen** (`has_book`, `pages`, `goals` aus `Journal`).
- ✅ Signale: `changed`, `level_up(discipline, level)`, `page_found(page_id)`, `entry_discovered(entry_id)`, `milestone_ready(discipline, level)`.

### Ereignisse statt fester Verdrahtung
- ✅ Andere Systeme melden nur: `Grimoire.report("harvest", {"plant": "mandrake", "quality": 2})`.
- ✅ Das Grimoire rechnet XP, Abschwächung, Erstes-Mal-Bonus, Stufen, Glimmen.
- ✅ Effekte werden abgefragt, nicht eingebaut: z. B. `Grimoire.get_stat("brew_count")`, `Grimoire.get_stat("harvest_bonus")`.

### UI
- ✅ Eine Buch-Szene (Einband, Lesezeichen, Doppelseite) + drei Seitenvorlagen: `IndexDetailSpread`, `DisciplineSpread`, `JournalSpread`.
- ✅ Lesepult: Opfer-Ansicht (wiederverwendet Brau-Fenster-Slots) und Pfadwechsel.
- ✅ Brau-Fenster: Knopf zum Rezeptbuch und „Brew this“.

### Umsetzungsreihenfolge
1. `Grimoire`-Autoload, Datenklassen, Speichern inkl. Übernahme alter Spielstände.
2. Buch-Hülle mit Lesezeichen + Kapitel Recipes (ersetzt `recipe_book`).
3. Disziplinen mit `report()`, zuerst Herbalism und Brewing.
4. Seitenzustände (lose, befallen, Fragmente) und Opfer am Lesepult.
5. Journal, People, Herbarium, Bestiary, Digitalis, jeweils wenn das zugehörige Spielsystem existiert.
6. Debug-Befehle: XP geben, Seiten geben, Stufe setzen.

---

## 5b. Umsetzungsstand (08.10.2026)

Gebaut (G1–G6), alles mit **Platzhalter-Grafiken aus Code** (Farben aus der Palette, Maße aus Abschnitt 4). Die echten Grafiken aus Abschnitt 6 ersetzen später nur die Zeichnungen in `scripts/ui/grimoire/` (`BookFrame`, `BookTab`, `BookSlot`, Ranken in `BookStyle.draw_blight`, Hand in `SpreadCover`).

- **Autoload `Grimoire`** (`scripts/systems/grimoire.gd`) ersetzt `Journal`. Alte Spielstände werden **nicht** übernommen (Absprache: Spielstände sind Testdaten).
- **Daten** in `data/grimoire/`: `chapters/` (12 inkl. Innendeckel), `pages/` (2 Rezeptseiten, 1 befallene Beispiel-Journalseite im Wald), `disciplines/` (Herbalism, Brewing, Wildcraft), `paths/` (18 Pfade laut Tabelle), `entries/` (Herbarium: 6 Pflanzen, 5 Waldfunde). Klassen in `scripts/grimoire/`.
- **Ereignisse:** `Grimoire.report(aktion, {"id": …})` mit den Aktionen `plant`, `harvest`, `brew`, `brew_experiment`, `forage`, `clear`, `visit`, `page`. Boni über `Grimoire.get_stat()`: `harvest_bonus`, `seed_bonus`, `brew_bonus`, `brew_count`, `forage_bonus`, `moonpicker` wirken schon; seit 05.11. auch `volatile` (Wurfradius ×1,25), `lingering` (Zonen ×1,5 Dauer), `nightshade_tamer` (Kuppel hemmt nicht) und `seeker` (Seiten glimmen doppelt so weit); seit 06.11. `pagefinder` (der lange Schatten zeigt in jeder Mondphase auf lose Seiten, Kartentext angepasst). `quality_bonus`, `potency`, `pathfinder`, `rare_variants` werden gespeichert, wirken aber erst, wenn es das System dazu gibt.
- **Kapitel:** Innendeckel, Recipes (Raster, Filter, 3 Zustände, ready to brew, Brew this am Kessel), Disziplinen (Stufen, Ranke, Pfade, Pfadwechsel am Lesepult), Journal (Stummel, befallen, Fragmente, Tinte kehrt zurück), Herbarium (Fakten, volle Seiten). Digitalis und People als Silhouetten, Warding, Bonding und Bestiary versiegelt.
- **Lesepult:** Opfer-Ansicht mit Drag & Drop aus dem Inventar, Mondbedingung, Pfadwechsel gegen 3 Owl Feather + 2 Moonmoss.
- **Debug:** F3 +100 Erfahrung je Disziplin, F4 alle Seiten, F5 ganzes Herbarium.
- **Überarbeitung 08.10.2026 (Abend):**
  - Schrift im ganzen Spiel: **Alkhemikal** (Frage 1 vorläufig entschieden; zentral in assets/ui/fonts/game_font.tres, Silver lässt sich dort testen).
  - Stufen-Geschenke (Items) werden im Buch **abgeholt** (Knopf „Take“), damit bei voller Tasche nichts verloren geht und man sieht, was man bekommt. Werte und Rezepte gelten sofort. Meldung: „A gift waits in your grimoire.“
  - Pfadwahl braucht einen zweiten Klick („Really?“). Pfade als Karten (gewählt magenta mit Fingerhut, wählbar gold, sonst gepunktet).
  - Disziplin-Seite: Erfahrungsbalken und „Grows by: …“.
  - Lesezeichen mit Namen rechts neben dem Buch (eigene kurze Texte TAB_*), Hinweiszeile unter dem Buch, Seitenzahlen, Fingerhut-Schmuck, gealtertes Papier, Lesebändchen, dicker werdender Buchblock, kurze Umblätter-Bewegung, Hover-Rahmen.
  - Innendeckel als Übersicht: Hand (Pixelzeichnung, Fingerspitzen in 5 Stufen), Hexenstärke, alle Disziplinen, Seiten, Rezepte, Herbarium.
  - Rezepte: „×1 Zutat“ mit Häkchen oder „missing“, Randnotiz mit Bordeaux-Linie, „Brew this“ als Knopf.
  - HUD: kleines Buch oben links, glimmt magenta bei Neuem, Klick öffnet das Buch.
- 💡 **Später (Robin, 08.10.2026):** Kapitel bleiben, aber in Recipes, Herbarium und People bekommt **jeder Eintrag eine eigene Doppelseite** (statt Raster links und Detail rechts auf derselben Doppelseite). Die Übersicht bleibt als erste Doppelseite des Kapitels.
- **18.10.2026: Digitalis, People und Bestiary haben Inhalt** (Platzhalter-Bilder in `assets/ui/book_icons/`):
  - **Digitalis** (`spread_digitalis.gd`): Raster Stab, Sichel, Dornenpeitsche, Wurzelhammer (unbekannte als ?). Rechts Name mit Stufe, Kerben, Links- und Rechtsklick, Nutzen außerhalb des Kampfs, Notiz der Upgrade-Stufe in Magenta, was Gnarl für die nächste Stufe will (erst nach dem Kennenlernen, vorher „Gnarl weiß mehr.“).
  - **People** (`spread_people.gd`): alle NPCs aus `data/npcs/`, bekannt ab Flag `met_<id>`. Rechts Name, Rolle, wo man sie findet (aus der Routine), Eindruck in Magenta (`NpcData.impression_key`), was sie tauschen. **Freundschaft (5 Herzen) und Vorlieben fehlen noch**, die kommen mit dem Social-System.
  - **Bestiary** (wie Herbarium, `chapter = "bestiary"`): offen ab dem ersten gereinigten Wesen (`unlock = "first_fight"`). Einträge Käfer, Dornkäfer, Blütenherz im Turm.
- **18.10.2026: Warding gebaut** (`data/grimoire/disciplines/warding.tres`): offen ab dem ersten gereinigten Wesen, Erfahrung durch Reinigen (neues Wesen und Blütenherz viel). Stufen-Geschenke 🔮 Vorschlag: 2 Heiltränke, 2 Glutbomben, Rezept Dornennebel, 4 Bitterblütenblätter, (5 Pfad), 2 Reinigungsnebel, Rezept Dämmertrank, 2 Blütenknospen, 2 Weidenheiltränke. Pfade auf Stufe 5: **Hexblade** (Sichel +1 Schaden, `slash_damage`) oder **Hexcaster** (Stab +1 Schaden, `bolt_damage`); beide wirken schon im Kampf.
- **18.10.2026: Träume gebaut.** Eine Seite mit `dream_id` (oder eine Belohnung `DREAM`) merkt einen Traum vor; beim nächsten Schlafen zeigt `DreamView` ihn (Platzhalter: Text auf Tiefschwarz mit Mondsichel, E/Klick blättert). Danach steht im Journal unter der Seite ein Eintrag in Magenta mit kleiner Mondsichel. Daten: `data/grimoire/dreams/`. Erste Träume: `dream_bells` (Höhlenseite), `dream_wish` (Seite vom Blütenherz).
- **18.10.2026: Versteckte Seiten.** `LoosePage.moonlight_only`: nur sichtbar und aufhebbar, solange Flüssiges Mondlicht wirkt. Erste versteckte Seite: Tagebuch im Hexenring des tiefen Walds (`page_journal_ring`). Journal-Reihenfolge jetzt: Höhle, Seite 1, Hexenring, Blütenherz.
- **18.10.2026: Die Eule spricht.** E am Eulenbaum im tiefen Wald: einmal pro Nacht ein Rätsel-Hinweis auf die nächste fehlende Tagebuchseite (`PageData.owl_hint_key`). **Ugo tauscht heimlich eine befallene Seite** (3 Sumpflicht + 2 Hexenschlamm, neuer Belohnungstyp `PAGE`), wiederherstellen am Lesepult mit 2 Sumpflicht und 1 Blutrose. Journal jetzt 5 Seiten: Höhle, Seite 1, Hexenring, Blütenherz, Sumpf.
- **Noch offen:** Umblätter-Animation, Tintenklecks, Ranken-Welken als Animation, Pin im HUD, Bonding (Disziplin ohne Daten, hängt an der Katze), Warding Stufe 10 (❓ nach Kampf-Prototyp), Inhalt der ca. 12 Seiten (Frage 4). Werte (Erfahrungskurve, Belohnungen) sind erste Vorschläge zum Austarieren.

## 5d. Umsetzungsstand (30.12.2026)

Abschnitt 5c ist gebaut, mit Grafiken aus `docs/art/baumstil/` (Tabelle in `docs/ASSETS.md`). Einband: Nachtblau und Gold mit Magenta-Stein (✅ Robin, 30.12.).

- **Vollbild-Buch** mit Umblätter-Animation, Lesezeichen mit Icons, Seitenblock in 3 Dicken.
- **Eigene Doppelseite pro Eintrag** in Rezepte, Digitalis, Leute, Herbarium, Bestiarium: links die gemalte Tafel, rechts der Text. Unentdecktes ist schraffiert statt „?“. Gemeinsame Basis: `SpreadEntries` (`spread_entries.gd`), Bilder über `BookPlate`.
- **Skilltree** (`SkillTree` in `skill_tree.gd`, `spread_discipline.gd`): Stufen 1–10 wachsen als Ranke, Pfade zweigen auf Stufe 5 und 10 ab. Zustände: gesperrt, als Nächstes, erreicht, Geschenk, offen, gewählt, verwelkt, versiegelt. Regeln, Werte und Pfadwechsel sind unverändert.
- **Pfade ohne Wirkung** sind im Buch gekennzeichnet (`DORMANT_STATS`, `PARTIAL_STATS`). Wenn ein Pfad eine Wirkung bekommt, seinen Wert dort austragen.
- **Bedienung:** A/D blättern, W/S Kapitel, Pfeile wählen, E bestätigt, Esc bricht erst eine Rückfrage ab und schließt dann. Alles geht auch mit der Maus.
- ✅ **Symbol der Hexenstärke: das Siegel** (Robin, 30.12.), eine Himmelsscheibe wie auf dem Einband. Sechs Stufen: stumpf → der Stein erwacht → Runen und acht Spitzen → Magie dringt in die Scheibe → Umlaufringe, Mondsicheln und Lichthof → alles glüht. Ab Stufe 4 bewegt es sich. `SpreadCover.SEAL_STEPS` = 0, 5, 12, 20, 30, 40; 40 ist mit vier Disziplinen das Maximum. Die Hand ist verworfen.

## 5c. Überarbeitung 09.10.2026 (Grafiken und Aufbau)

Gilt vor Abschnitt 1 und 4, wo sie sich widersprechen. **Gebaut am 30.12., siehe 5d.**

### Vollbild
- ✅ Das Buch bedeckt **den ganzen Bildschirm** wie ein Menü. Maße (1×, 640×360):
  - Einband 640×360;
  - linke Seite 296×326 bei (14, 12), rechte Seite 296×326 bei (318, 12), Falz 8 px;
  - rechts 26 px Leder für die Lesezeichen, unten 22 px Leder für die Bedienzeile (in Gold, links und rechts vom Buchrücken).
- ✅ **Eckbeschläge aus Gold** (mit Magenta-Stein) greifen über das Papier; eigene Ebene über den Seiten.
- ✅ Papier mit blassem **Doppelrahmen** wie von Hand gezogen.
- ✅ Seitenblock in 3 Dicken (wächst mit gefundenen Seiten).
- ✅ **Schrift:** Alkhemikal bleibt bei Größe 16 (1 Pixel). Durch das größere Buch passen ca. 42 Zeichen in eine Zeile. Zeilenabstand etwas luftiger als bisher. ❌ Schrift in doppelter Auflösung (zu klein, bricht das Pixelraster).

### Lesezeichen
- ✅ Stoffbänder mit **Icon** auf dem Lederrand rechts; der Kapitelname erscheint beim Drüberfahren (und als Überschrift auf der Seite). Zustände: normal, aktiv (ragt weiter heraus), versiegelt (dunkel, welke Ranke, Magenta-Knospe).
- ✅ Icons: Hand (Innendeckel), Fläschchen (Recipes), Krummstab (Digitalis, Lila), Blatt (Herbalism), Kessel (Brewing), Pilz (Wildcraft), Schild (Warding), Pfote (Bonding), Feder (Journal), Figur (People), gepresste Blüte (Herbarium), Auge (Bestiary).
- ✅ **Leseband** aus Magenta-Seide (Farbe der Spielerin) hängt unten aus dem Buch.

### Hand (Hexenstärke)
- ❌ Verworfen (30.12.), stattdessen das Siegel, siehe 5d.
- ✅ **6 Stufen** statt 5: Nägel → erstes Glied → zwei Glieder → ganze Finger schwarz → Dunkelheit frisst sich in die Handfläche → ganze Hand schwarz mit **leuchtenden Magenta-Adern** und glühenden Fingerspitzen. Goldring, Goldpunkte an den Knöcheln, Armreif, Ärmel der Robe.


### Eine Doppelseite pro Eintrag
- ✅ (Wunsch Robin) Nicht mehr ein Kapitel = eine Doppelseite, sondern **jeder Eintrag bekommt eine eigene Doppelseite** mit Bild und Infos: jedes Rezept, jede Zutat und Pflanze, jeder Gegner, jede Person, jede Digitalis-Form.
- 🔮 Vorschlag für den Aufbau:
  - Erste Doppelseite eines Kapitels = **Übersicht** (Raster bzw. Liste, Mond-Fortschritt). Klick auf einen Eintrag springt zu seiner Doppelseite; das Lesezeichen führt zurück zur Übersicht.
  - **Eintrag:** links groß das Bild (Item, Pflanze, Wesen, Porträt) mit Name und Kurzinfos (Fundort, Mondphase, Wert), rechts die Details (Zutaten oder Verwendung, Notizen in beiden Handschriften, verknüpfte Einträge als Links).
  - **A/D** blättert durch die Einträge des Kapitels, **W/S** wechselt das Kapitel. Unentdeckte Einträge werden beim Blättern übersprungen (in der Übersicht bleiben sie als gepunktete Plätze sichtbar).
  - Disziplinen: Übersicht = Stufe und Ranke, danach eine Doppelseite pro Hexenpfad.
  - Umblätter-Animation zwischen den Einträgen wie zwischen Kapiteln.

### Seitengestaltung (09.10., Feinschliff)
- ✅ **Grundlage ist der zweite Entwurf** (Randnotizen, Leerraum darf bleiben). Ein Grimoire darf leere Stellen haben, die später mit Lore und Notizen gefüllt werden.
- ✅ **Tinten dunkler** (Kontrast auf Knochen, Ziel mindestens 4,5):
  - Fließtext Aubergine `#2B1633` (12,6);
  - Vespera Bordeaux tief `#360E24`, Überschriften Bordeaux `#6E1830` (8,7);
  - Nebeninfos **Sepia dunkel `#4E3446`** (8,4) statt `#9688A0` (2,5);
  - magischer Text und Spielerin **Magenta tief `#8A1C55`** (6,7); helles Magenta `#C2307A` nur noch für Grafik-Akzente;
  - Zahlen **Gold tief `#7A4E22`** (5,4).
- ✅ **Abbildungen ohne Kasten:** frei auf dem Papier, mit skizzierten Foto-Ecken in Tusche, ggf. Klebestreifen oder gepresstes Blatt.
- ✅ **Raster-Plätze als Tuschekreise** (normal Sepia, ausgewählt Gold mit Glanzpunkt).
- ✅ **Unentdecktes als schraffierte Silhouette** des echten Icons (Tuschekontur, Schraffur-Muster), statt gepunkteter Kästen.
- ✅ **Zähler eindeutig:** „Forms 3/4“ (Kategorie + Anzahl) neben dem Mond.
- ✅ Lesezeichen größer (20 px hoch), Icons mit Kontur; **das aktive ragt deutlich über den Seitenrand ins Buch.**

### Kapitel-Vorlagen und Decals (statt Einzelseiten zeichnen)
- ✅ Es gibt **ein leeres Basis-Pergament**. Jedes Kapitel hat eine **Vorlage**, die festlegt, welche Decals (und später ggf. Eck-Skizzen) auf seinen Seiten erscheinen. ❌ Claudes Entwurf der botanischen Eck-Skizzen ist verworfen; ob und wie es Eck-Skizzen gibt, ist offen.

| Kapitel | Eck-Skizze (❓ offen) | Decal-Pool |
|---|---|---|
| Innendeckel | – | Tintenklecks, Klebestreifen |
| Recipes, Brewing | – | Trankring, Tropfen, Spritzer, Kessel-Kritzel |
| Digitalis | ❓ | gepresstes Blatt, Sterne |
| Herbalism, Herbarium | ❓ | gepresstes Blatt, Pilz-Kritzel |
| Wildcraft | ❓ | Pilz-Kritzel, Pfeil, gepresstes Blatt |
| Journal | – | Tintenklecks, verschlüsselte Zeile, Mond-Kritzel |
| People | – | Klebestreifen, Sterne, Unterstreichung |
| Warding, Bonding, Bestiary | später (Bitterblüten-Session) | – |

- ✅ **Decal-System:** Pro Seite setzt der Code 2–3 Decals aus dem Pool des Kapitels auf freie Stellen.
  - 🔮 Vorschlag: **fester Zufall pro Eintrag** (Seed aus der Eintrags-ID), damit eine Seite bei jedem Öffnen gleich aussieht wie ein echtes Buch und nicht jedes Mal neu würfelt.
  - Nur auf freie Flächen (Ränder, unter dem Text), nie über Text, Bilder oder Raster.
- ✅ Feste Randnotizen (Lore, Hinweise) kommen aus den Daten des Eintrags, nicht aus dem Decal-System.

### Kapitelwechsel (W/S) – Feedback
- 🔮 A/D blättert eine Seite um, **W/S blättert schnell mehrere Seiten** (man spürt den Sprung).
- 🔮 Das neue Lesezeichen gleitet heraus, das alte zurück; der Kapitelname erscheint kurz in Gold neben dem Lesezeichen; die Überschrift schreibt sich wie Tinte hinein.
- 🔮 Leises Papier-Rascheln; versiegelte Kapitel: kurzes Ranken-Knistern, das Buch bleibt dort nicht stehen.

### Bekannte Fehler (beim Umbau beheben)
- ❗ Manche Inhalte **ragen über das Buch hinaus**, vor allem die Pfadwahl. Beim Umbau auf das Vollbild alle Inhalte auf die Seitenfläche begrenzen (feste Breiten aus `BookStyle`, ggf. `clip_contents`) und jede Doppelseite einmal mit langen Texten prüfen.

## 6. Grafiken (🔮 später generieren, Liste merken)

- ✅ (09.10.) Einband Vollbild (Bordeaux-Leder), Eckbeschläge, Buchrücken
- ✅ (09.10.) Papier links und rechts, Falz-Schatten, Doppelrahmen, Seitenstapel-Kanten (3 Dicken)
- ✅ (09.10.) 12 Lesezeichen-Bänder mit Icons, 3 Zustände, Leseband
- Raster-Platz-Rahmen in drei Zuständen (normal, ausgewählt, leer)
- Markierung „ready to brew“, Gerücht-`~`, Pin
- Mond-Anzeige in 8 Phasen
- Erfahrungsranke: Stängel, Blatt, Knospe, Blüte
- Ranken-Überwucherung (Lesezeichen und ganze Seite)
- Fingerhut-Verzierung
- ausgerissener Stummel (Journal)
- Symbol der Hexenstärke mit 6 Stufen (Siegel gebaut, siehe 5d)
- Lesepult mit Buch: weitere Stufe(n), weniger überwuchert
- Animations-Frames: Umblättern (3–4), Ranken welken (ca. 6), Tintenklecks, Glimmen

Arbeitsweise: Robin sammelt die Assets und gibt sie Claude Code zum Einbauen; beim Generieren Zwischenstände zeigen.

---

## 7. Offene Fragen (❓)

1. Schrift fürs ganze Spiel: Alkhemikal, Silver oder m5x7 behalten (Vergleich im Mockup steht aus).
2. Pfade für Warding (Stufe 10) nach dem Kampf-Prototyp; Pfade für Bonding nach Klärung der Katzen-Fähigkeiten.
3. Erfahrungskurve und Wiederholungs-Schwellen: Werte beim Testen austarieren.
4. Konkreter Inhalt der ca. 12 Seiten in Akt 1 (welche Rezepte, welche Lore, wo sie liegen).
5. Konkrete Opfer und Mondbedingungen je befallener Seite.
6. Was jedes Freundschafts-Herz pro NPC bringt.
7. Wie die zwei Handschriften im Spiel wirken (Test; evtl. zweite Schrift oder kleine Tintenkleckse).

---

## 8. Anpassungen an bestehenden Dokumenten

- `docs/design/game_design.md`, Abschnitt 3:
  - Tabelle „Kapitel = Disziplinen“: Vespera's Journal ist **kein** Levelsystem; Anhang Herbarium und Bestiarium sind eigene Kapitel; neu: Recipes, Digitalis, People.
  - „Jede Seite bringt Rezept, Lore und Freischaltung“ → „Jede Seite bringt einen Lore-Schnipsel und eine Hauptbelohnung“.
  - 💡 „Opfer“ → ✅ (siehe Abschnitt 2 hier).
  - „Inhalt und Design des Buchs werden in einer eigenen Session überarbeitet“ → erledigt, Verweis auf dieses Dokument.
- Offene Frage 3 im Game-Design-Dokument → erledigt.
- `CLAUDE.md` unter „Neuere Entscheidungen“: dieses Dokument als neueste Quelle zum Grimoire eintragen.
