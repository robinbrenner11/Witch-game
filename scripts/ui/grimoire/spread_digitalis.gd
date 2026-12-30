class_name SpreadDigitalis
extends SpreadEntries

## Kapitel Digitalis: jede Form auf ihrer eigenen Doppelseite, mit Stufe
## (Kerben), was Links- und Rechtsklick tun, wofür sie draußen gut ist und was
## Gnarl für die nächste Stufe will. Formen, die die Hexe noch nicht kennt,
## sind Silhouetten. Design: docs/design/grimoire.md, Abschnitt 1 (Digitalis).

# Alle Formen in Buch-Reihenfolge, auch die, die es noch nicht als Daten gibt.
const ALL_FORMS: Array[String] = ["staff", "sickle", "thornwhip", "rootmaul"]
const NOTCH := Vector2(8, 8)


func entries() -> Array:
	return ALL_FORMS


func state_of_entry(form_id: Variant) -> BookSlot.State:
	return BookSlot.State.KNOWN if Grimoire.known_forms().has(form_id) and _form(form_id) else BookSlot.State.UNKNOWN


func _form(form_id: String) -> DigitalisForm:
	return DigitalisForm.from_id(form_id, Grimoire.upgrade_level(form_id))


## Formen ohne eigene Datei haben schon ein Icon für ihre Silhouette.
func icon_of(form_id: Variant) -> Texture2D:
	var form := _form(form_id)
	return form.icon if form else BookStyle.graphic("form_" + form_id)


func title_of(form_id: Variant) -> String:
	var level := Grimoire.upgrade_level(form_id)
	return "DIGITALIS_" + form_id.to_upper() if level <= 1 else Grimoire.upgrade_key(form_id, level)


func plate_name(form_id: Variant) -> String:
	return "digitalis_" + form_id


func seen_key_of(form_id: Variant) -> String:
	return "form/%s/%d" % [form_id, Grimoire.upgrade_level(form_id)]


func is_marked(form_id: Variant) -> bool:
	return max_level(form_id) > 1 and Grimoire.upgrade_level(form_id) >= max_level(form_id)


func unknown_text(_form_id: Variant) -> String:
	return "DIGITALIS_GNARL_HINT"


func build_tools(page: Control) -> void:
	page.add_child(BookStyle.label("BOOK_FORMS_HINT", BookStyle.INK_FAINT, text_width))


## Höchste Stufe, die es als Datei gibt.
static func max_level(form_id: String) -> int:
	var top := 1
	while DigitalisForm.from_id(form_id, top + 1) != null and DigitalisForm.from_id(form_id, top + 1).level == top + 1:
		top += 1
	return top


func _plate(form_id: Variant, unknown: bool) -> BookPlate:
	var form := _form(form_id)
	return BookPlate.new(form.book_image, unknown) if form and form.book_image else super(form_id, unknown)


func build_details(page: Control, form_id: Variant) -> void:
	var level := Grimoire.upgrade_level(form_id)
	add_header(page, BookStyle.title(tr("BOOK_LEVEL") % level, BookStyle.INK_VESPERA_TITLE), [Notches.new(level, max_level(form_id))])
	var prefix: String = "DIGITALIS_" + form_id.to_upper()
	for part: String in ["LIGHT", "HEAVY", "WORLD"]:
		page.add_child(BookStyle.label(tr("BOOK_FORM_" + part) % tr(prefix + "_" + part), BookStyle.INK, text_width))
	if level > 1:
		page.add_child(BookStyle.label(Grimoire.upgrade_key(form_id, level) + "_NOTE", BookStyle.INK_PLAYER, text_width))
	page.add_child(BookStyle.rule(text_width))
	var next := TradeOffer.for_upgrade(form_id, level + 1)
	if next == null:
		page.add_child(BookStyle.label("BOOK_FORM_MAX", BookStyle.INK_FAINT, text_width))
	elif WorldState.has_flag("met_gnarl"):
		page.add_child(BookStyle.label(tr("BOOK_FORM_NEXT") % [tr(Grimoire.upgrade_key(form_id, level + 1)), next.cost_text()], BookStyle.INK_PLAYER, text_width))
	else:
		page.add_child(BookStyle.label("DIGITALIS_GNARL_HINT", BookStyle.INK_FAINT, text_width))


## Stufe als Kerben: gefüllt bis zur aktuellen Stufe, danach leer.
class Notches:
	extends Control

	var level := 1
	var top := 1

	func _init(current_level: int, highest: int) -> void:
		level = current_level
		top = highest
		custom_minimum_size = Vector2(top * (NOTCH.x + 3), NOTCH.y + 5)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		for i in top:
			var rect := Rect2(Vector2(i * (NOTCH.x + 3), 4), NOTCH)
			draw_rect(rect, BookStyle.INK_FAINT)
			draw_rect(rect.grow(-1), BookStyle.GOLD if i < level else BookStyle.BONE)
			if i < level:
				draw_rect(Rect2(rect.position + Vector2.ONE, Vector2(NOTCH.x - 2, 2)), Color("#FFF2CC"))
