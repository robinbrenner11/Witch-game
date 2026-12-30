class_name GrimoireSpread
extends RefCounted

## Grundlage für die Doppelseiten eines Kapitels. Jede Vorlage (Innendeckel,
## Einträge, Disziplinen, Tagebuch …) erbt davon und füllt die linke und
## rechte Seite. Das Buch baut die Doppelseite neu, wenn sich etwas ändert;
## der Zustand (z. B. der gewählte Eintrag) bleibt im Objekt.

var book: GrimoireBook
var chapter: ChapterData
# Breite des Textbereichs einer Seite.
var text_width := BookStyle.TEXT_WIDTH


func _init(owner_book: GrimoireBook, for_chapter: ChapterData) -> void:
	book = owner_book
	chapter = for_chapter


## Füllt die beiden Seiten. Die Container sind leer und so groß wie der
## Textbereich der Seite. Frei Platziertes (Bildtafeln, der Skilltree) kommt
## über place() dazu.
func build(_left: Control, _right: Control) -> void:
	pass


## Blättern innerhalb des Kapitels (A/D). Gibt false zurück, wenn es in diese
## Richtung keine weitere Doppelseite gibt, dann blättert das Buch ins
## nächste Kapitel.
func flip(_direction: int) -> bool:
	return false


## Zurück auf die erste Doppelseite (Klick aufs Lesezeichen).
func to_first_page() -> void:
	pass


## Pfeiltasten: die Auswahl auf der Seite bewegen. false = hier gibt es nichts
## auszuwählen, dann blättern die Pfeile wie A/D und W/S.
func move_selection(_direction: Vector2) -> bool:
	return false


## E auf der Auswahl (Eintrag aufschlagen, Geschenk nehmen, Pfad wählen).
func activate() -> bool:
	return false


## Esc: erst etwas Offenes zurücknehmen (eine Rückfrage), dann das Buch zu.
func cancel() -> bool:
	return false


## Wie viele Doppelseiten das Kapitel hat und auf der wievielten man ist
## (für die Seitenzahlen).
func page_count() -> int:
	return 1


func page_index() -> int:
	return 0


## Das Buch wird geschlossen oder die Seite verlassen. Hier z. B. Opfergaben
## zurück ins Inventar legen.
func on_close() -> void:
	pass


## Gibt es im Kapitel etwas, das noch nicht angesehen wurde? Dann glimmt das
## Lesezeichen.
func has_new() -> bool:
	return false


## Linke Seite: Kapiteltitel mit Goldlinie.
func add_title(page: Control) -> void:
	page.add_child(BookStyle.heading(chapter.title_key, BookStyle.INK_VESPERA_TITLE, text_width))


## Kopfzeile mit etwas rechts daneben (Stufe, Zähler) und Goldlinie.
func add_header(page: Control, title: Label, extras: Array[Control]) -> void:
	var row := HBoxContainer.new()
	row.custom_minimum_size.x = text_width
	row.add_theme_constant_override("separation", 5)
	row.add_child(title)
	row.add_child(_spacer())
	for extra in extras:
		row.add_child(extra)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 1)
	box.add_child(row)
	box.add_child(BookStyle.rule(text_width))
	page.add_child(box)


## Setzt etwas an eine feste Stelle im Buch (Koordinaten des Bildschirms).
func place(page: Control, node: Control, at: Vector2) -> void:
	page.get_parent().add_child(node)
	node.position = at


static func _spacer() -> Control:
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return gap


## Der nächste Punkt in eine Richtung, für die Auswahl mit den Pfeiltasten.
## Gerade voraus zählt mehr als quer. -1, wenn dort nichts liegt.
static func nearest_in(from: Vector2, points: Array[Vector2], direction: Vector2) -> int:
	var best := -1
	var best_score := INF
	for i in points.size():
		var offset := points[i] - from
		var along := offset.dot(direction)
		if along < 2.0:
			continue
		var score := along + absf(offset.dot(direction.orthogonal())) * 2.0
		if score < best_score:
			best_score = score
			best = i
	return best
