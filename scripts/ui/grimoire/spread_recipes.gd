class_name SpreadRecipes
extends SpreadEntries

## Kapitel Rezepte: Übersicht mit Filtern, dann jedes Rezept auf seiner
## eigenen Doppelseite. Angedeutete Rezepte (Gerücht) zeigen die bekannten
## Zutaten, der Rest bleibt Silhouette. Klick auf eine Zutat springt ins
## Herbarium. Am Kessel gibt es "Das brauen".
## Design: docs/design/grimoire.md, Abschnitt 1 (Recipes).

const FILTERS: Array[String] = ["all", "pour", "drink", "throw", "gift"]

var filter := "all"


static func sorted_recipes() -> Array[RecipeData]:
	var recipes := RecipeData.all().duplicate()
	# Zweier-Rezepte zuerst, dann die stärkeren Dreier-Rezepte.
	recipes.sort_custom(func(a: RecipeData, b: RecipeData) -> bool:
		if a.ingredients.size() != b.ingredients.size():
			return a.ingredients.size() < b.ingredients.size()
		return a.result_item_id < b.result_item_id)
	return recipes


static func seen_key(recipe: RecipeData) -> String:
	return "recipe/" + recipe.result_item_id


static func state_of(recipe: RecipeData) -> BookSlot.State:
	if Grimoire.knows_recipe(recipe):
		return BookSlot.State.KNOWN
	if not Grimoire.hinted_ingredients(recipe.result_item_id).is_empty():
		return BookSlot.State.HINTED
	return BookSlot.State.UNKNOWN


## Wofür der Trank ist; bestimmt den Filter. Geschenk kommt mit den NPC-Tränken.
static func category_of(recipe: RecipeData) -> String:
	var item := ItemData.from_id(recipe.result_item_id)
	if item and item.use == ItemData.Use.DRINK:
		return "drink"
	if item and item.use == ItemData.Use.THROW:
		return "throw"
	return "pour"


## Liegen alle Zutaten im Inventar? (Später auch die Truhe.)
static func is_ready(recipe: RecipeData) -> bool:
	for item_id in recipe.ingredients:
		if Inventory.count(item_id) < recipe.ingredients.count(item_id):
			return false
	return true


func entries() -> Array:
	return sorted_recipes()


func state_of_entry(recipe: Variant) -> BookSlot.State:
	return state_of(recipe)


func icon_of(recipe: Variant) -> Texture2D:
	return Inventory.icon_for(recipe.result_item_id)


func title_of(recipe: Variant) -> String:
	return Inventory.display_name_for(recipe.result_item_id)


## Selbst erbraut steht es in der Tinte der Spielerin, gelesen in Vesperas.
func title_ink(recipe: Variant) -> Color:
	return BookStyle.INK_PLAYER if Grimoire.learned_by_experiment(recipe) else BookStyle.INK_VESPERA_TITLE


func subtitle_of(recipe: Variant) -> String:
	return "%s · %s" % [tr(chapter.title_key), tr("BOOK_FILTER_" + category_of(recipe).to_upper())] \
			if state_of(recipe) == BookSlot.State.KNOWN else tr(chapter.title_key)


func plate_name(recipe: Variant) -> String:
	return recipe.result_item_id


func seen_key_of(recipe: Variant) -> String:
	return seen_key(recipe)


## Goldener Punkt: alle Zutaten liegen bereit.
func is_marked(recipe: Variant) -> bool:
	return is_ready(recipe)


func is_dimmed(recipe: Variant) -> bool:
	return filter != "all" and category_of(recipe) != filter


## Filter: der gewählte unterstrichen; ohne passende Rezepte gesperrt.
func build_tools(page: Control) -> void:
	var filters := HFlowContainer.new()
	filters.custom_minimum_size.x = text_width
	filters.add_theme_constant_override("h_separation", 8)
	filters.add_theme_constant_override("v_separation", 0)
	for f in FILTERS:
		var count := entries().filter(func(r: RecipeData) -> bool: return f == "all" or category_of(r) == f).size()
		if count == 0:
			continue
		var button := BookStyle.text_button("BOOK_FILTER_" + f.to_upper(), BookStyle.INK if f == filter else BookStyle.INK_NUMBER)
		if f == filter:
			button.add_child(Underline.new())
		button.pressed.connect(func() -> void:
			filter = f
			book.refresh())
		filters.add_child(button)
	page.add_child(filters)


func activate() -> bool:
	if current >= 0 and book.opened_from_cauldron:
		var recipe: RecipeData = entries()[current]
		if state_of(recipe) == BookSlot.State.KNOWN and is_ready(recipe):
			book.brew_this(recipe)
			return true
	return super()


# --- Rechte Seite eines Rezepts ------------------------------------------------------

func build_details(page: Control, entry: Variant) -> void:
	var recipe: RecipeData = entry
	var state := state_of(recipe)
	if state != BookSlot.State.KNOWN:
		_build_unknown(page, recipe)
		return
	var potion := ItemData.from_id(recipe.result_item_id)
	page.add_child(BookStyle.heading("BOOK_INGREDIENTS", BookStyle.INK_VESPERA_TITLE, text_width))
	var missing: Array[String] = []
	var counted: Array[String] = []
	for item_id in recipe.ingredients:
		if counted.has(item_id):
			continue
		counted.append(item_id)
		var need := recipe.ingredients.count(item_id)
		var have := Inventory.count(item_id)
		if have < need:
			missing.append(item_id)
		page.add_child(_ingredient_row(item_id, have, need))

	page.add_child(BookStyle.rule(text_width))
	var result := HBoxContainer.new()
	var kind: String = {"drink": "BOOK_USE_DRINK_SHORT", "throw": "BOOK_USE_THROW_SHORT"}.get(category_of(recipe), "BOOK_USE_POUR_SHORT")
	result.add_child(BookStyle.label(kind, BookStyle.INK_NUMBER))
	var count := Brewing.brew_count(recipe.result_item_id)
	if count > 0:
		result.add_child(_spacer())
		result.add_child(BookStyle.label(tr("BOOK_BREWED") % count, BookStyle.INK_FAINT))
	result.custom_minimum_size.x = text_width
	page.add_child(result)
	page.add_child(BookStyle.label(potion.description, BookStyle.INK, text_width))
	if recipe.margin_note_key != "":
		page.add_child(BookStyle.margin_note(recipe.margin_note_key, text_width))
	# Merken: das HUD zeigt dann, welche Zutaten noch fehlen.
	var is_pinned := Brewing.pinned == recipe.result_item_id
	var pin := BookStyle.text_button("BOOK_UNPIN" if is_pinned else "BOOK_PIN", BookStyle.INK_PLAYER)
	pin.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	pin.tooltip_text = "BOOK_PIN_TOOLTIP"
	pin.pressed.connect(func() -> void:
		Brewing.toggle_pin(recipe.result_item_id)
		book.refresh())
	page.add_child(pin)
	if book.opened_from_cauldron:
		var brew := BookStyle.button("BOOK_BREW_THIS")
		brew.disabled = not missing.is_empty()
		brew.pressed.connect(func() -> void: book.brew_this(recipe))
		page.add_child(brew)


## Eine Zutat: wie viele nötig sind, und rechts ein Häkchen, wenn genug in
## der Tasche ist, sonst "fehlt" in Rot. Ein Klick auf den Namen führt ins
## Herbarium, wo man erfährt, wo sie wächst.
func _ingredient_row(item_id: String, have: int, need: int) -> Control:
	var row := HBoxContainer.new()
	var ring := BookSlot.new()
	ring.icon = Inventory.icon_for(item_id)
	ring.state = BookSlot.State.KNOWN
	ring.chosen.connect(func(_s: BookSlot) -> void: book.show_item_entry(item_id))
	row.add_child(ring)
	if need > 1:
		row.add_child(BookStyle.label(tr("BOOK_NEED") % need, BookStyle.INK_NUMBER))
	var name := BookStyle.text_button(Inventory.display_name_for(item_id), BookStyle.INK)
	name.tooltip_text = "BOOK_TO_HERBARIUM"
	name.pressed.connect(func() -> void: book.show_item_entry(item_id))
	row.add_child(name)
	row.add_child(_spacer())
	if have >= need:
		row.add_child(SpreadDiscipline.Check.new())
	else:
		row.add_child(BookStyle.label("BOOK_HAVE_MISSING", BookStyle.MISSING))
	row.custom_minimum_size.x = text_width
	return row


func _build_unknown(page: Control, recipe: RecipeData) -> void:
	page.add_child(BookStyle.heading("BOOK_INGREDIENTS", BookStyle.INK_VESPERA_TITLE, text_width))
	var hinted := Grimoire.hinted_ingredients(recipe.result_item_id)
	for item_id in recipe.ingredients:
		var row := HBoxContainer.new()
		var ring := BookSlot.new()
		ring.icon = Inventory.icon_for(item_id)
		ring.state = BookSlot.State.KNOWN if hinted.has(item_id) else BookSlot.State.UNKNOWN
		ring.mouse_default_cursor_shape = Control.CURSOR_ARROW
		row.add_child(ring)
		if hinted.has(item_id):
			row.add_child(BookStyle.label(Inventory.display_name_for(item_id), BookStyle.INK_PLAYER))
		else:
			row.add_child(BookStyle.smudge(120, item_id.hash()))
		page.add_child(row)
	page.add_child(BookStyle.label("BOOK_RUMOR", BookStyle.INK_PLAYER, text_width))


## Strich unter dem gewählten Filter.
class Underline:
	extends Control

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
		offset_top = -2
		offset_bottom = -1

	func _draw() -> void:
		draw_rect(Rect2(0, 0, size.x, 1), BookStyle.GOLD_DARK)
