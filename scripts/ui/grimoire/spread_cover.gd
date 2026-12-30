class_name SpreadCover
extends GrimoireSpread

## Innendeckel: links Vesperas Notiz mit den ersten Zielen (durchgestrichen,
## sobald erledigt). Rechts die Übersicht der neuen Besitzerin: das Siegel vom
## Einband, das mit der Hexenstärke erwacht (Summe aller Disziplin-Stufen),
## daneben alle Disziplinen, darunter wie viel vom Buch schon gefunden ist. Design: docs/design/grimoire.md, Abschnitte 1 und 3.

const NOTE_KEY := "BOOK_NOTE_START"
const GOAL_KEYS := {
	"plant": "GOAL_PLANT",
	"brew": "GOAL_BREW",
	"sleep": "GOAL_SLEEP",
	"wake": "GOAL_WAKE",
}
# Ab so viel Hexenstärke wird die nächste der 6 Stufen des Siegels erreicht.
# Die letzte heißt: alle vier Disziplinen gemeistert (4 × 10). Kommt Bindung
# dazu, kann sie steigen.
const SEAL_STEPS: Array[int] = [0, 5, 12, 20, 30, 40]
# Platz auf der Seite. Die Bilder sind größer, damit Ringe und Lichthof
# überstehen können, ohne dass der Text ausweichen muss.
const SEAL_SIZE := Vector2(120, 120)


func build(left: Control, right: Control) -> void:
	add_title(left)
	_build_note(left)
	_build_overview(right)


func _build_note(page: Control) -> void:
	var note := RichTextLabel.new()
	note.bbcode_enabled = true
	note.fit_content = true
	note.scroll_active = false
	note.custom_minimum_size.x = text_width
	note.mouse_filter = Control.MOUSE_FILTER_IGNORE
	note.add_theme_color_override("default_color", BookStyle.INK_VESPERA)
	note.add_theme_font_override("normal_font", BookStyle.TEXT_FONT)
	# Zusammengesetzter Text, deshalb tr() von Hand: Godot übersetzt nur
	# Texte automatisch, die genau ein Schlüssel sind.
	var text := tr(NOTE_KEY)
	for goal in Grimoire.GOALS:
		var line := tr(GOAL_KEYS[goal])
		if goal == "wake":
			# Taste nie fest im Text: Sie stimmt dann auch nach dem Umbelegen.
			line = line % InputHints.key_for("snap")
		if Grimoire.is_goal_done(goal):
			line = "[s][color=#%s]%s[/color][/s]" % [BookStyle.INK_FAINT.to_html(false), line]
		text += "\n· " + line
	note.text = text
	page.add_child(note)
	var signature := BookStyle.title("BOOK_SIGNATURE", BookStyle.INK_VESPERA_TITLE, text_width)
	signature.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	page.add_child(signature)
	# Darunter antwortet die neue Besitzerin, in ihrer eigenen Tinte.
	# Hat sie einen Namen, unterschreibt sie darunter wie Vespera mit "V.":
	# Die Unterschrift sagt "jetzt meins" und bleibt immer eine Zeile.
	if Grimoire.witch_name != "":
		var owner_signature := BookStyle.label(Grimoire.witch_name, BookStyle.INK_PLAYER, text_width)
		owner_signature.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		page.add_child(owner_signature)
	else:
		page.add_child(BookStyle.label("COVER_OWNER", BookStyle.INK_PLAYER, text_width))


func _build_overview(page: Control) -> void:
	page.add_child(BookStyle.heading("COVER_STRENGTH", BookStyle.INK_VESPERA_TITLE, text_width))
	var strength := Grimoire.witch_strength()
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	var seal := Seal.new(seal_stage(strength))
	# Der Satz zur Bedeutung steht als Tooltip am Siegel.
	seal.tooltip_text = "BOOK_STRENGTH_TOOLTIP"
	top.add_child(seal)
	var info := VBoxContainer.new()
	info.add_theme_constant_override("separation", 1)
	var number := BookStyle.title(str(strength), BookStyle.INK_NUMBER)
	number.add_theme_font_size_override("font_size", 32)
	info.add_child(number)
	# Alle Disziplinen mit ihrer Farbe und Stufe.
	for discipline_chapter in ChapterData.all():
		var discipline := DisciplineData.from_id(discipline_chapter.id)
		if discipline:
			info.add_child(_overview_row(discipline_chapter.title_key.replace("CHAPTER_", "TAB_"), str(Grimoire.level(discipline.id)),
					SkillTree.TONES.get(discipline.id, discipline_chapter.tab_color), text_width - SEAL_SIZE.x - 10))
	top.add_child(info)
	page.add_child(top)
	page.add_child(BookStyle.label("BOOK_STRENGTH_TEXT", BookStyle.INK_FAINT, text_width))
	page.add_child(BookStyle.rule(text_width))
	var pages := PageData.all().size()
	var found := 0
	for page_id: String in PageData.all():
		if Grimoire.is_page_found(page_id):
			found += 1
	var recipes := RecipeData.all()
	var known := recipes.filter(func(r: RecipeData) -> bool: return Grimoire.knows_recipe(r)).size()
	var entries := EntryData.in_chapter("herbarium")
	var discovered := entries.filter(func(e: EntryData) -> bool: return Grimoire.is_discovered(e)).size()
	var counts := _rows_block(page)
	counts.add_child(_overview_row("BOOK_OVERVIEW_PAGES", "%d/%d" % [found, pages], Color.TRANSPARENT))
	counts.add_child(_overview_row("BOOK_OVERVIEW_RECIPES", "%d/%d" % [known, recipes.size()], Color.TRANSPARENT))
	counts.add_child(_overview_row("BOOK_OVERVIEW_HERBARIUM", "%d/%d" % [discovered, entries.size()], Color.TRANSPARENT))
	page.add_child(BookStyle.rule(text_width))
	var until_full := Moon.nights_until(Moon.Phase.FULL)
	var moon_text := tr("BOOK_MOON_FULL_NOW") if until_full == 0 else tr("BOOK_MOON_FULL_IN") % until_full
	page.add_child(_overview_row(Moon.phase_name(), moon_text, Color.TRANSPARENT))


func _rows_block(page: Control) -> VBoxContainer:
	var block := VBoxContainer.new()
	block.add_theme_constant_override("separation", 0)
	block.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(block)
	return block


## Name links, Wert rechts, davor optional ein kleines Farbfeld.
func _overview_row(name_key: String, value: String, swatch: Color, width: float = text_width) -> Control:
	var row := HBoxContainer.new()
	row.custom_minimum_size.x = width
	if swatch.a > 0.0:
		row.add_child(Dot.new(swatch))
	row.add_child(BookStyle.label(name_key, BookStyle.INK))
	row.add_child(_spacer())
	row.add_child(BookStyle.label(value, BookStyle.INK_NUMBER))
	return row


static func seal_stage(strength: int) -> int:
	var stage := 0
	for i in SEAL_STEPS.size():
		if strength >= SEAL_STEPS[i]:
			stage = i
	return stage


## Das Siegel: eine Zeile je Stufe, die Bilder einer Schleife nebeneinander.
## Ab Stufe 4 bewegt es sich, vorher steht nur das erste Bild.
class Seal:
	extends Control

	const SHEET := preload("res://assets/ui/grimoire/seal.png")
	const FRAME := Vector2(164, 164)
	const FRAMES := 12
	const FPS := 9.0
	const FIRST_LIVING_STAGE := 3

	var stage: int
	var frame := 0
	var _time := 0.0

	func _init(new_stage: int) -> void:
		stage = new_stage
		custom_minimum_size = SEAL_SIZE
		size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		set_process(stage >= FIRST_LIVING_STAGE)

	func _process(delta: float) -> void:
		_time += delta
		var next := int(_time * FPS) % FRAMES
		if next != frame:
			frame = next
			queue_redraw()

	func _draw() -> void:
		var at := ((SEAL_SIZE - FRAME) / 2.0).round()
		draw_texture_rect_region(SHEET, Rect2(at, FRAME), Rect2(Vector2(frame, stage) * FRAME, FRAME))


## Kleiner Tintentropfen in der Farbe der Disziplin.
class Dot:
	extends Control

	var _color: Color

	func _init(color: Color) -> void:
		_color = color
		custom_minimum_size = Vector2(9, 9)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		draw_circle(Vector2(4.5, 4.5), 4.0, BookStyle.INK_FAINT, true, -1.0, false)
		draw_circle(Vector2(4.5, 4.5), 3.0, _color, true, -1.0, false)
		draw_rect(Rect2(3, 2, 1, 1), _color.lightened(0.6))
