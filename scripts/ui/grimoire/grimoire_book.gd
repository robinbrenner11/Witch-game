class_name GrimoireBook
extends Control

## Vesperas Grimoire als aufgeschlagenes Buch (Taste B, sobald gefunden).
## Jede Ansicht ist eine Doppelseite; welches Kapitel welche Vorlage benutzt,
## steht in den Kapitel-Dateien (data/grimoire/chapters/). Solange das Buch
## offen ist, ist das Spiel pausiert. Design: docs/design/grimoire.md.
##
## Bedienung: B/Esc schließen, A/D blättern, W/S Kapitel, Pfeiltasten bewegen
## die Auswahl auf der Seite (gibt es nichts auszuwählen, blättern sie auch),
## E schlägt auf, nimmt oder wählt. Maus auf alles, Mausrad blättert.

# Der Buchblock wird mit den gefundenen Seiten dicker: ab so vielen Seiten
# das nächste Bild.
const THICKNESS := [
	[0, preload("res://assets/ui/grimoire/book_1.png")],
	[3, preload("res://assets/ui/grimoire/book_2.png")],
	[6, preload("res://assets/ui/grimoire/book_3.png")],
]

## Am Kessel geöffnet? Dann zeigt Recipes "Brew this".
var opened_from_cauldron := false
## Am Lesepult geöffnet? Dann lassen sich Pfade wechseln.
var opened_at_lectern := false

var _chapters: Array[ChapterData] = []
var _index := 0
# Kapitel-ID -> Doppelseite. Bleibt bestehen, damit z. B. der gewählte
# Eintrag erhalten bleibt, wenn man das Kapitel wechselt und zurückkommt.
var _spreads: Dictionary = {}
var _tabs: Array[BookTab] = []
var _paused_before := false
var _hid_hotbar := false
var _refresh_queued := false
# Eine Ansicht ohne eigenes Lesezeichen (das Opfer am Lesepult). Solange sie
# gesetzt ist, zeigt das Buch sie statt des Kapitels.
var _special: GrimoireSpread
# Richtung des nächsten Umblätterns (-1 zurück, 1 vor, 0 = nur neu aufbauen).
var _pending_flip := 0

# Wie viele Blätter beim nächsten Umblättern laufen (Kapitelwechsel: zwei).
var _pending_sheets := 1

var _frame: TextureRect
var _pages: Control
var _turn: PageTurn
var _hints: Array[Label] = []


func _ready() -> void:
	hide()
	add_to_group("grimoire_book")
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_chapters = ChapterData.all()

	_frame = TextureRect.new()
	_frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	# Fängt Klicks ab, damit nichts dahinter reagiert.
	_frame.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_frame)
	_pages = Control.new()
	_pages.set_anchors_preset(Control.PRESET_FULL_RECT)
	_pages.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_pages)
	_turn = PageTurn.new()
	_turn.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_turn)
	# Bedienzeile in Gold auf dem Leder, links und rechts vom Buchrücken.
	for area: Rect2 in [Rect2(70, BookStyle.HINT_Y, 222, 16), Rect2(342, BookStyle.HINT_Y, 252, 16)]:
		var hint := Label.new()
		hint.position = area.position
		hint.size = area.size
		hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hint.add_theme_color_override("font_color", BookStyle.GOLD)
		add_child(hint)
		_hints.append(hint)
	_build_tabs()
	Grimoire.changed.connect(refresh)
	# Das kleine Buch im HUD hängt neben dem Buch in der UI, damit es sichtbar
	# bleibt, während das Buch zu ist.
	var indicator := BookIndicator.new()
	indicator.book = self
	get_parent().add_child.call_deferred(indicator)


## chapter_id leer: dort öffnen, wo es Neues gibt, sonst auf der zuletzt
## gelesenen Seite.
func open(chapter_id: String = "", from_cauldron: bool = false, at_lectern: bool = false) -> void:
	if not Grimoire.has_book:
		return
	opened_from_cauldron = from_cauldron
	opened_at_lectern = at_lectern
	_special = null
	if chapter_id != "":
		_index = _find(chapter_id)
	else:
		var with_news := _first_with_news()
		if with_news >= 0:
			_index = with_news
	if not Grimoire.is_unlocked(_chapters[_index]):
		_index = 0
	_paused_before = get_tree().paused
	get_tree().paused = true
	# Die Hotbar ragt sonst unten ins Buch. Am Kessel ist sie schon weg.
	_hid_hotbar = not from_cauldron
	if _hid_hotbar:
		get_tree().call_group("hotbar", "hide")
	# Uhr und Mondphase lägen oben rechts unter den Lesezeichen.
	get_tree().call_group("clock", "hide")
	# Am Kessel liegt das Brau-Fenster darunter und schimmert sonst durch.
	if from_cauldron:
		get_tree().call_group("brew_window", "hide")
	_hints[0].text = tr("BOOK_HINT_TURN") % [InputHints.key_for("move_left"), InputHints.key_for("move_right"),
			InputHints.key_for("move_up"), InputHints.key_for("move_down")]
	_hints[1].text = tr("BOOK_HINT_ACT") % [InputHints.key_for("interact"), InputHints.key_for("book")]
	for step: Array in THICKNESS:
		if Grimoire.found_page_count() >= step[0]:
			_frame.texture = step[1]
	show()
	Sfx.play("ui/open")
	_rebuild()


## Am Lesepult mit befallenen Seiten: gleich die Opfer-Ansicht zeigen.
func open_offering() -> void:
	open("", false, true)
	_special = SpreadOffering.new(self, null)
	_rebuild()


func close() -> void:
	_current_spread().on_close()
	Sfx.play("ui/close")
	hide()
	if not _paused_before:
		get_tree().paused = false
	if _hid_hotbar:
		get_tree().call_group("hotbar", "show")
	else:
		get_tree().call_group("brew_window", "show")
	# Die Uhr bleibt aus, solange am Kessel das Brau-Fenster offen ist.
	if not opened_from_cauldron:
		get_tree().call_group("clock", "show")


func go_to(chapter_id: String) -> void:
	_leave_special()
	var target := _find(chapter_id)
	# Das Lesezeichen führt immer auf die erste Seite des Kapitels zurück.
	var spread := _spread_for(_chapters[target])
	var was_deeper := spread.page_index() > 0
	spread.to_first_page()
	_pending_flip = signi(target - _index) if target != _index else (-1 if was_deeper else 0)
	_pending_sheets = 2 if target != _index else 1
	_index = target
	refresh()


## Eine Vorlage hat selbst weitergeblättert (z. B. einen Eintrag aufgeschlagen).
func turn_page(direction: int) -> void:
	_pending_flip = direction
	_pending_sheets = 1
	refresh()


## Zum Herbarium-Eintrag einer Zutat (Klick im Rezept).
func show_item_entry(item_id: String) -> void:
	go_to("herbarium")
	var spread := _spread_for(_chapters[_index])
	if spread is SpreadHerbarium:
		(spread as SpreadHerbarium).select_item(item_id)


## Zum Rezept (Klick auf "Daraus wird" im Herbarium).
func show_recipe(recipe: RecipeData) -> void:
	go_to("recipes")
	(_spread_for(_chapters[_index]) as SpreadRecipes).open_entry(recipe)


## Baut die Doppelseite neu auf, am Ende des Frames: So darf ein Knopf auf
## der Seite das auslösen, ohne sich selbst mitten im Klick zu löschen.
func refresh() -> void:
	if visible and not _refresh_queued:
		_refresh_queued = true
		_rebuild.call_deferred()


## Gibt es irgendwo im Buch etwas Neues? (Für das kleine Buch im HUD.)
func any_news() -> bool:
	return _first_with_news() >= 0


## "Brew this": Zutaten aus dem Inventar in den Kessel legen.
func brew_this(recipe: RecipeData) -> void:
	close()
	get_tree().call_group("brew_window", "fill_with", recipe.ingredients)


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		if event.is_action_pressed("book") and not get_tree().paused:
			open()
			get_viewport().set_input_as_handled()
		return
	var handled := true
	if event.is_action_pressed("ui_cancel") and _current_spread().cancel():
		pass
	elif event.is_action_pressed("book") or event.is_action_pressed("ui_cancel"):
		close()
	elif event.is_action_pressed("move_left"):
		_flip(-1)
	elif event.is_action_pressed("move_right"):
		_flip(1)
	elif event.is_action_pressed("move_up"):
		_change_chapter(-1)
	elif event.is_action_pressed("move_down"):
		_change_chapter(1)
	elif event.is_action_pressed("ui_left"):
		_arrow(Vector2.LEFT)
	elif event.is_action_pressed("ui_right"):
		_arrow(Vector2.RIGHT)
	elif event.is_action_pressed("ui_up"):
		_arrow(Vector2.UP)
	elif event.is_action_pressed("ui_down"):
		_arrow(Vector2.DOWN)
	elif event.is_action_pressed("interact") or event.is_action_pressed("ui_accept"):
		_current_spread().activate()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
		_flip(-1)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		_flip(1)
	else:
		handled = false
	if handled:
		get_viewport().set_input_as_handled()


## Pfeiltasten: erst die Auswahl auf der Seite, sonst wie A/D und W/S.
func _arrow(direction: Vector2) -> void:
	if _current_spread().move_selection(direction):
		return
	if direction.x != 0.0:
		_flip(int(direction.x))
	else:
		_change_chapter(int(direction.y))


## Erst innerhalb des Kapitels, am Ende ins nächste offene Kapitel.
func _flip(direction: int) -> void:
	if _special:
		return
	if not _spread_for(_chapters[_index]).flip(direction):
		_change_chapter(direction)
	else:
		turn_page(direction)


## Zum nächsten offenen Kapitel; versiegelte werden übersprungen.
func _change_chapter(direction: int) -> void:
	_leave_special()
	var i := _index
	for step in _chapters.size():
		i = wrapi(i + direction, 0, _chapters.size())
		if Grimoire.is_unlocked(_chapters[i]):
			_index = i
			_spread_for(_chapters[i]).to_first_page()
			_pending_flip = direction
			_pending_sheets = 2
			refresh()
			return


func _rebuild() -> void:
	_refresh_queued = false
	for child in _pages.get_children():
		child.queue_free()
	var left := _page_box(BookStyle.TEXT_LEFT)
	var right := _page_box(BookStyle.TEXT_RIGHT)
	var spread := _current_spread()
	spread.build(left, right)
	_add_page_numbers(spread)
	_update_tabs()
	if _pending_flip != 0:
		_turn.play(_pending_flip, _pending_sheets)
		Sfx.play("ui/page_turn")
		_pending_flip = 0


func _current_spread() -> GrimoireSpread:
	return _special if _special else _spread_for(_chapters[_index])


func _leave_special() -> void:
	if _special:
		_special.on_close()
		_special = null


func _page_box(area: Rect2) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.position = area.position
	box.size = area.size
	box.add_theme_constant_override("separation", 5)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pages.add_child(box)
	return box


## Seitenzahlen unten außen. Gezählt wird durchs ganze Buch, jeder Eintrag hat
## seine festen Seiten, auch wenn er noch unentdeckt ist.
func _add_page_numbers(spread: GrimoireSpread) -> void:
	var first := 1 + spread.page_index() * 2
	for i in _index:
		first += _spread_for(_chapters[i]).page_count() * 2
	for i in 2:
		var area: Rect2 = BookStyle.TEXT_LEFT if i == 0 else BookStyle.TEXT_RIGHT
		var number := BookStyle.label(str(first + i), BookStyle.INK_FAINT)
		number.position = Vector2(area.position.x, BookStyle.NUMBER_Y)
		number.size = Vector2(area.size.x, 14)
		number.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if i == 0 else HORIZONTAL_ALIGNMENT_RIGHT
		_pages.add_child(number)


func _spread_for(chapter: ChapterData) -> GrimoireSpread:
	var spread: GrimoireSpread = _spreads.get(chapter.id)
	# Neu bauen, wenn sich das Kapitel inzwischen geöffnet hat.
	var sealed := spread is SpreadBlank and (spread as SpreadBlank).sealed
	if spread == null or sealed == Grimoire.is_unlocked(chapter):
		spread = _make_spread(chapter)
		_spreads[chapter.id] = spread
	return spread


func _make_spread(chapter: ChapterData) -> GrimoireSpread:
	if not Grimoire.is_unlocked(chapter):
		var sealed := SpreadBlank.new(self, chapter)
		sealed.sealed = true
		return sealed
	match chapter.id:
		"cover":
			return SpreadCover.new(self, chapter)
		"recipes":
			return SpreadRecipes.new(self, chapter)
		"journal":
			return SpreadJournal.new(self, chapter)
		"herbarium", "bestiary":
			return SpreadHerbarium.new(self, chapter)
		"digitalis":
			return SpreadDigitalis.new(self, chapter)
		"people":
			return SpreadPeople.new(self, chapter)
	if chapter.template == ChapterData.Template.DISCIPLINE and DisciplineData.from_id(chapter.id):
		return SpreadDiscipline.new(self, chapter)
	return SpreadBlank.new(self, chapter)


# --- Lesezeichen ---------------------------------------------------------------

func _build_tabs() -> void:
	var y := BookStyle.TAB_TOP
	var last_group := -1
	for chapter in _chapters:
		if last_group != -1 and chapter.group != last_group:
			y += BookStyle.TAB_GROUP_GAP
		last_group = chapter.group
		var tab := BookTab.new(chapter)
		tab.position = Vector2(BookStyle.TAB_X, y)
		# Versiegelte Kapitel kann man aufschlagen, aber nicht lesen.
		tab.chosen.connect(func(c: ChapterData) -> void: go_to(c.id))
		add_child(tab)
		_tabs.append(tab)
		y += BookStyle.TAB_STEP


func _update_tabs() -> void:
	for i in _tabs.size():
		var tab := _tabs[i]
		tab.active = i == _index and _special == null
		tab.locked = not Grimoire.is_unlocked(tab.chapter)
		tab.has_new = not tab.locked and _spread_for(tab.chapter).has_new()
		tab.refresh()


func _find(chapter_id: String) -> int:
	for i in _chapters.size():
		if _chapters[i].id == chapter_id:
			return i
	return 0


func _first_with_news() -> int:
	for i in _chapters.size():
		if Grimoire.is_unlocked(_chapters[i]) and _spread_for(_chapters[i]).has_new():
			return i
	return -1
