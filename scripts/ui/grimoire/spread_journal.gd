class_name SpreadJournal
extends GrimoireSpread

## Vesperas Tagebuch: feste Plätze in ihrer Zeitfolge, zwei Seiten pro
## Doppelseite. Fehlende Seiten sind ausgerissene Stummel mit einem halben
## Wort als Hinweis, befallene sind überwuchert, zerrissene zeigen, wie viel
## schon da ist. Frisch lesbare Seiten schreiben sich langsam hinein.
## Design: docs/design/grimoire.md, Abschnitte 1 (Journal) und 4 (Animationen).

# Sekunden, bis eine neu lesbare Seite ganz dasteht.
const INK_TIME := 2.0

var _first := 0


static func journal_pages() -> Array[PageData]:
	var result: Array[PageData] = []
	for page: PageData in PageData.all().values():
		if page.kind == PageData.Kind.JOURNAL:
			result.append(page)
	result.sort_custom(func(a: PageData, b: PageData) -> bool: return a.journal_order < b.journal_order)
	return result


static func seen_key(page: PageData) -> String:
	return "page/" + page.id


func has_new() -> bool:
	for page in journal_pages():
		if Grimoire.is_page_readable(page.id) and not Grimoire.is_seen(seen_key(page)):
			return true
	return false


func page_count() -> int:
	return ceili(journal_pages().size() / 2.0)


func page_index() -> int:
	return _first / 2


func to_first_page() -> void:
	_first = 0


func flip(direction: int) -> bool:
	var next := _first + direction * 2
	if next < 0 or next >= journal_pages().size():
		return false
	_first = next
	return true


func build(left: Control, right: Control) -> void:
	var pages := journal_pages()
	for i in 2:
		var box: Control = left if i == 0 else right
		if i == 0:
			add_title(box)
		if _first + i < pages.size():
			_build_entry(box, pages[_first + i], i == 0)
		elif i == 1:
			box.add_child(BookStyle.label("BOOK_BLANK_PAGE", BookStyle.INK_FAINT, text_width))


func _build_entry(box: Control, page: PageData, is_left: bool) -> void:
	if not Grimoire.is_page_found(page.id):
		_add_stub(box, tr(page.stub_hint_key) if page.stub_hint_key != "" else "", is_left)
		return
	if page.state == PageData.State.BLIGHTED and not Grimoire.is_page_readable(page.id):
		SpreadBlank.overgrow(box, is_left)
		SpreadBlank.place_in_gap(self, box, is_left, [BookStyle.label("BOOK_RESTORE_AT_LECTERN", BookStyle.INK_FAINT, 190)])
		return
	var text := tr(page.lore_key)
	if not Grimoire.is_page_readable(page.id):
		# Zerrissen: nur der Anteil der Wörter, dessen Teile schon da sind.
		var words := text.split(" ")
		var shown := words.size() * Grimoire.fragments_found(page.id) / maxi(page.fragment_count, 1)
		box.add_child(BookStyle.label(tr("BOOK_FRAGMENTS") % [Grimoire.fragments_found(page.id), page.fragment_count], BookStyle.INK_FAINT))
		box.add_child(BookStyle.label(" ".join(words.slice(0, shown)), BookStyle.INK_VESPERA, text_width))
		return
	var lore := BookStyle.label(text, BookStyle.INK_VESPERA, text_width)
	box.add_child(lore)
	_add_dream(box, page)
	if not Grimoire.is_seen(seen_key(page)):
		# Vesperas Tinte kehrt Zeichen für Zeichen zurück.
		lore.visible_ratio = 0.0
		lore.create_tween().tween_property(lore, "visible_ratio", 1.0, INK_TIME)
		Grimoire.mark_seen(seen_key(page))


## Wurde zu dieser Seite schon geträumt, steht darunter ein kurzer Eintrag
## in der Tinte der Spielerin, mit einer kleinen Mondsichel davor.
func _add_dream(box: Control, page: PageData) -> void:
	var dream := DreamData.from_id(page.dream_id)
	if dream == null or not Grimoire.has_dreamt(dream.id):
		return
	box.add_child(BookStyle.rule(text_width))
	var row := HBoxContainer.new()
	row.add_child(SmallMoon.new())
	row.add_child(BookStyle.label(dream.title_key, BookStyle.INK_PLAYER, text_width - 12))
	box.add_child(row)


## Eine ausgerissene Seite: Nur ein Streifen am Falz ist übrig, darauf ein
## halbes Wort. Dahinter sieht man die nächste, noch leere Seite.
func _add_stub(box: Control, hint: String, is_left: bool) -> void:
	var stub := TextureRect.new()
	stub.texture = preload("res://assets/ui/grimoire/stub_l.png") if is_left else preload("res://assets/ui/grimoire/stub_r.png")
	stub.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(box, stub, Vector2(266 if is_left else 316, 16))
	box.get_parent().move_child(stub, 0)
	var word := BookStyle.label(hint, BookStyle.INK_VESPERA)
	word.clip_text = true
	word.size = Vector2(26, 16)
	place(box, word, Vector2(287 if is_left else 319, 120))


## Mondsichel vor Traum-Einträgen.
class SmallMoon:
	extends Control

	func _init() -> void:
		custom_minimum_size = Vector2(9, 9)

	func _draw() -> void:
		for y in range(-3, 4):
			for x in range(-3, 4):
				if Vector2(x, y).length() <= 3.2 and Vector2(x + 2, y - 1).length() > 2.6:
					draw_rect(Rect2(x + 4, y + 5, 1, 1), BookStyle.MAGENTA)
