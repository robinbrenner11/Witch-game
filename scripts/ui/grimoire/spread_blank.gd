class_name SpreadBlank
extends GrimoireSpread

## Kapitel ohne Inhalt: noch leere Seiten, oder von der Bitterblüte
## überwuchert und versiegelt, bis sie sich öffnen.

var sealed := false


func build(left: Control, right: Control) -> void:
	if not sealed:
		add_title(left)
		left.add_child(BookStyle.label("BOOK_BLANK", BookStyle.INK_FAINT, text_width))
	else:
		place_in_gap(self, left, true, [BookStyle.title(chapter.title_key, BookStyle.INK_VESPERA_TITLE, 190),
				BookStyle.label("BOOK_SEALED", BookStyle.INK_FAINT, 190)])
		var bud := TextureRect.new()
		bud.texture = BookStyle.graphic("tree/sealed")
		bud.mouse_filter = Control.MOUSE_FILTER_IGNORE
		place(left, bud, Vector2(139, 196))
		overgrow(left, true)
		overgrow(right, false)


## Die Ranken lassen nur die Mitte einer Seite frei; dorthin kommt der Text.
static func place_in_gap(spread: GrimoireSpread, page: Control, is_left: bool, parts: Array[Control]) -> void:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	for part in parts:
		if part is Label:
			part.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		box.add_child(part)
	spread.place(page, box, Vector2(68, 142) if is_left else Vector2(352, 200))


## Legt Dornenranken mit Blüten über eine ganze Seite. Sie wachsen vom Rand
## herein und lassen die Mitte frei.
static func overgrow(page: Control, is_left: bool) -> void:
	var vines := TextureRect.new()
	vines.texture = preload("res://assets/ui/grimoire/sealed_l.png") if is_left else preload("res://assets/ui/grimoire/sealed_r.png")
	vines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.get_parent().add_child(vines)
	vines.position = (BookStyle.LEFT_PAGE if is_left else BookStyle.RIGHT_PAGE).position
	# Hinter den Text, der steht zuerst.
	page.get_parent().move_child(vines, 0)
