class_name SpreadEntries
extends GrimoireSpread

## Grundlage für Kapitel aus vielen Einträgen (Rezepte, Digitalis, Leute,
## Herbarium, Bestiarium). Erste Doppelseite: links alle Einträge als Raster,
## rechts eine Vorschau. Danach bekommt jeder Eintrag seine eigene Doppelseite
## mit großer Tafel links und den Einzelheiten rechts. Unentdeckte Einträge
## stehen in der Übersicht als Silhouette und werden beim Blättern übersprungen.
## Design: docs/design/grimoire.md, Abschnitt 5c.

const COLUMNS := 7
const PLATE_AT := Vector2(72, 68)
const PREVIEW_AT := Vector2(374, 50)
# Kleine Tuscheskizze unter dem Raster, wenn dort Platz ist.
const SKETCH_AT := Vector2(40, 218)

# Aufgeschlagener Eintrag, -1 = Übersicht.
var current := -1
# In der Übersicht ausgewählt (Pfeiltasten, Klick auf Unbekanntes).
var focus := -1

var _slots: Dictionary[int, BookSlot] = {}
var _preview: Array[Node] = []
var _right: Control


# --- Das füllt jedes Kapitel selbst ----------------------------------------------

func entries() -> Array:
	return []


func state_of_entry(_entry: Variant) -> BookSlot.State:
	return BookSlot.State.UNKNOWN


func icon_of(_entry: Variant) -> Texture2D:
	return null


func title_of(_entry: Variant) -> String:
	return ""


func title_ink(_entry: Variant) -> Color:
	return BookStyle.INK_VESPERA_TITLE


## Kleine Zeile über dem Namen, z. B. "Herbarium · Garten".
func subtitle_of(_entry: Variant) -> String:
	return tr(chapter.title_key)


## Name der Tafel unter assets/ui/grimoire/plates/.
func plate_name(_entry: Variant) -> String:
	return ""


func seen_key_of(_entry: Variant) -> String:
	return ""


func is_marked(_entry: Variant) -> bool:
	return false


## Was in der Vorschau unter der Silhouette steht.
func unknown_text(_entry: Variant) -> String:
	return "BOOK_UNDISCOVERED"


## Rechte Seite eines Eintrags.
func build_details(_page: Control, _entry: Variant) -> void:
	pass


## Zwischen Kopfzeile und Raster, z. B. Filter.
func build_tools(_page: Control) -> void:
	pass


## Gruppen im Raster: [[Kopfzeile (Control oder null), [Einträge]], …].
func groups() -> Array:
	return [[null, entries()]]


## Eintrag im Raster abblenden (Filter).
func is_dimmed(_entry: Variant) -> bool:
	return false


# --- Blättern und Auswahl -----------------------------------------------------------

## Lässt sich der Eintrag aufschlagen? Auch Angedeutetes.
func is_open(entry: Variant) -> bool:
	return state_of_entry(entry) in [BookSlot.State.KNOWN, BookSlot.State.HINTED]


func is_entry_new(entry: Variant) -> bool:
	return is_open(entry) and not Grimoire.is_seen(seen_key_of(entry))


func has_new() -> bool:
	return entries().any(is_entry_new)


func page_count() -> int:
	return 1 + entries().size()


func page_index() -> int:
	return current + 1


func to_first_page() -> void:
	if current >= 0:
		focus = current
	current = -1


func flip(direction: int) -> bool:
	var list := entries()
	var next := current + direction
	while next >= 0 and next < list.size():
		if is_open(list[next]):
			current = next
			return true
		next += direction
	if direction < 0 and current >= 0:
		to_first_page()
		return true
	return false


func open_entry(entry: Variant) -> void:
	var index := entries().find(entry)
	if index >= 0 and is_open(entry):
		current = index
		focus = index
	else:
		current = -1
		focus = index


func move_selection(direction: Vector2) -> bool:
	if current >= 0 or _slots.is_empty():
		return false
	var indices := _slots.keys()
	var points: Array[Vector2] = []
	for index: int in indices:
		points.append(_slots[index].global_position)
	var from: Vector2 = _slots[focus].global_position if _slots.has(focus) else points[0]
	var next := nearest_in(from, points, direction)
	if next >= 0:
		Sfx.play("ui/hover")
		_set_focus(indices[next])
	return true


func activate() -> bool:
	if current >= 0 or focus < 0 or not is_open(entries()[focus]):
		return false
	_open(focus)
	return true


func _open(index: int) -> void:
	current = index
	focus = index
	book.turn_page(1)


func _set_focus(index: int) -> void:
	if _slots.has(focus):
		_slots[focus].selected = false
	focus = index
	if _slots.has(focus):
		_slots[focus].selected = true
	_show_preview(index)


# --- Aufbau -------------------------------------------------------------------------

func build(left: Control, right: Control) -> void:
	_right = right
	_slots.clear()
	_preview.clear()
	var list := entries()
	if current >= list.size() or (current >= 0 and not is_open(list[current])):
		current = -1
	if current >= 0:
		_build_entry(left, right, list[current])
	else:
		_build_overview(left, list)


func _build_overview(left: Control, list: Array) -> void:
	if focus < 0 or focus >= list.size():
		focus = _first_interesting(list)
	var known := list.filter(func(e: Variant) -> bool: return state_of_entry(e) == BookSlot.State.KNOWN).size()
	var moon := CompletionMoon.new()
	moon.fraction = float(known) / maxf(list.size(), 1)
	add_header(left, BookStyle.title(chapter.title_key, BookStyle.INK_VESPERA_TITLE),
			[BookStyle.label("%d/%d" % [known, list.size()], BookStyle.INK_NUMBER), moon])
	build_tools(left)
	for group: Array in groups():
		if group[0]:
			left.add_child(group[0])
		var grid := GridContainer.new()
		grid.columns = COLUMNS
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 7)
		for entry: Variant in group[1]:
			var index := list.find(entry)
			var slot := _make_slot(entry, index)
			_slots[index] = slot
			grid.add_child(slot)
		left.add_child(grid)
	_add_sketch(left)
	_show_preview(focus)


## Höhe des Inhalts steht erst nach dem Aufbau fest, deshalb hier gemessen.
func _add_sketch(left: Control) -> void:
	var texture := BookStyle.graphic("sketch_" + chapter.id)
	if texture == null or left.position.y + left.get_combined_minimum_size().y > SKETCH_AT.y:
		return
	var sketch := TextureRect.new()
	sketch.texture = texture
	sketch.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(left, sketch, SKETCH_AT)


func _make_slot(entry: Variant, index: int) -> BookSlot:
	var slot := BookSlot.new()
	slot.data = entry
	slot.icon = icon_of(entry)
	slot.state = state_of_entry(entry)
	slot.selected = index == focus
	slot.marked = slot.state == BookSlot.State.KNOWN and is_marked(entry)
	slot.is_new = is_entry_new(entry)
	if is_dimmed(entry):
		slot.modulate.a = 0.35
	slot.chosen.connect(func(_s: BookSlot) -> void:
		Sfx.play("ui/click")
		if is_open(entry):
			_open(index)
		else:
			_set_focus(index))
	# Überfahren zeigt die Vorschau, danach gilt wieder die Auswahl.
	slot.hovered.connect(func(_s: BookSlot, inside: bool) -> void: _show_preview(index if inside else focus))
	return slot


## Am liebsten etwas Neues, sonst das erste Bekannte.
func _first_interesting(list: Array) -> int:
	for i in list.size():
		if is_entry_new(list[i]):
			return i
	for i in list.size():
		if is_open(list[i]):
			return i
	return 0 if not list.is_empty() else -1


## Rechte Seite der Übersicht: der Eintrag im Großen.
func _show_preview(index: int) -> void:
	for node in _preview:
		if is_instance_valid(node):
			node.queue_free()
	_preview.clear()
	var list := entries()
	if index < 0 or index >= list.size() or not is_instance_valid(_right):
		return
	var entry: Variant = list[index]
	var state := state_of_entry(entry)
	var known := state == BookSlot.State.KNOWN
	var title := BookStyle.title(title_of(entry) if known else "BOOK_UNDISCOVERED", title_ink(entry) if known else BookStyle.INK_FAINT)
	title.custom_minimum_size.x = text_width
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_right.add_child(title)
	var plate := _plate(entry, not known)
	place(_right, plate, PREVIEW_AT)
	_preview = [title, plate]
	if known:
		return
	# Unter der Tafel, was man tun kann. Bekanntes braucht keinen Hinweis.
	var hint := BookStyle.label("BOOK_RUMOR" if state == BookSlot.State.HINTED else unknown_text(entry), BookStyle.INK_FAINT, text_width)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if hint.text != title.text:
		place(_right, hint, Vector2(BookStyle.TEXT_RIGHT.position.x, 290))
		_preview.append(hint)


func _build_entry(left: Control, right: Control, entry: Variant) -> void:
	var known := state_of_entry(entry) == BookSlot.State.KNOWN
	var top := VBoxContainer.new()
	top.add_theme_constant_override("separation", 0)
	top.add_child(BookStyle.label(subtitle_of(entry), BookStyle.INK_FAINT))
	top.add_child(BookStyle.heading(title_of(entry) if known else "BOOK_UNDISCOVERED",
			title_ink(entry) if known else BookStyle.INK_FAINT, text_width))
	left.add_child(top)
	place(left, _plate(entry, not known), PLATE_AT)
	build_details(right, entry)
	Grimoire.mark_seen(seen_key_of(entry))


func _plate(entry: Variant, unknown: bool) -> BookPlate:
	var picture := BookStyle.graphic("plates/" + plate_name(entry))
	return BookPlate.new(picture if picture else icon_of(entry), unknown)


## Vollständigkeit als Mond: Neumond (nichts) bis Vollmond (alles), 8 Stufen.
class CompletionMoon:
	extends Control

	var fraction := 0.0

	func _ready() -> void:
		custom_minimum_size = Vector2(15, 13)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var stage := floorf(clampf(fraction, 0.0, 1.0) * 7.0) / 7.0
		draw_circle(Vector2(7.5, 7.5), 7.0, BookStyle.INK_FAINT, true, -1.0, false)
		MoonIcon.draw_moon(self, Vector2(2, 2), stage * 0.5, 5, 1, BookStyle.GOLD, Color("#141B3A"))


## Eine Zeile mit Icon im Tuschekreis und Text, wahlweise anklickbar.
func linked_row(icon: Texture2D, text: String, tooltip: String, action: Callable) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var slot := BookSlot.new()
	slot.icon = icon
	slot.state = BookSlot.State.KNOWN
	row.add_child(slot)
	if action.is_valid():
		slot.chosen.connect(func(_s: BookSlot) -> void: action.call())
		var button := BookStyle.text_button(text, BookStyle.INK)
		button.tooltip_text = tooltip
		button.pressed.connect(action)
		row.add_child(button)
	else:
		slot.mouse_default_cursor_shape = Control.CURSOR_ARROW
		row.add_child(BookStyle.label(text, BookStyle.INK))
	return row
