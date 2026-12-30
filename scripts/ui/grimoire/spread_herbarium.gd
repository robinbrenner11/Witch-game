class_name SpreadHerbarium
extends SpreadEntries

## Herbarium und Bestiarium: alles, was die Spielerin selbst entdeckt hat,
## in ihrer Tinte. Die Übersicht ist nach Seiten gruppiert (Garten, Wald …);
## eine volle Seite bringt eine Belohnung. Auf der Doppelseite eines Eintrags
## stehen die Fakten, bei Gartenpflanzen der Wuchs, und was man daraus braut.
## Design: docs/design/grimoire.md, Abschnitt 1.

static func seen_key(entry: EntryData) -> String:
	return "entry/%s/%d" % [entry.id, Grimoire.revealed_facts(entry)]


func entries() -> Array:
	return EntryData.in_chapter(chapter.id)


func state_of_entry(entry: Variant) -> BookSlot.State:
	return BookSlot.State.KNOWN if Grimoire.is_discovered(entry) else BookSlot.State.UNKNOWN


## Ohne eigenes Bild nimmt der Eintrag das Icon seines ersten Items.
func icon_of(entry: Variant) -> Texture2D:
	return entry.icon if entry.icon else Inventory.icon_for(entry.item_ids[0])


func title_of(entry: Variant) -> String:
	return entry.title_key


func title_ink(_entry: Variant) -> Color:
	return BookStyle.INK_PLAYER


func subtitle_of(entry: Variant) -> String:
	return "%s · %s" % [tr(chapter.title_key), tr("BOOK_GROUP_" + entry.page_group.to_upper())]


func plate_name(entry: Variant) -> String:
	return entry.id


func seen_key_of(entry: Variant) -> String:
	return seen_key(entry)


## Goldener Punkt: alle Fakten aufgedeckt.
func is_marked(entry: Variant) -> bool:
	return Grimoire.is_entry_complete(entry)


## Aus einem Rezept heraus direkt zu einer Zutat springen.
func select_item(item_id: String) -> void:
	var entry := EntryData.for_item(item_id)
	if entry:
		open_entry(entry)


func groups() -> Array:
	var names: Array[String] = []
	for entry: EntryData in entries():
		if not names.has(entry.page_group):
			names.append(entry.page_group)
	var result := []
	for group in names:
		result.append([_group_title(group),
				entries().filter(func(e: EntryData) -> bool: return e.page_group == group)])
	return result


## Name links, Belohnung knapp rechts daneben (ganzer Satz als Tooltip).
func _group_title(group: String) -> Control:
	var complete := Grimoire.is_group_complete(chapter.id, group)
	var row := HBoxContainer.new()
	row.custom_minimum_size.x = text_width
	row.add_child(BookStyle.label("BOOK_GROUP_" + group.to_upper(), BookStyle.INK_NUMBER if complete else BookStyle.INK))
	var reward := _group_reward(group)
	if complete:
		row.add_child(SpreadDiscipline.Check.new())
	elif reward:
		row.add_child(_spacer())
		var text := BookStyle.label(SpreadDiscipline.reward_text(reward), BookStyle.INK_NUMBER)
		text.tooltip_text = tr("BOOK_PAGE_REWARD") % SpreadDiscipline.reward_text(reward)
		text.mouse_filter = Control.MOUSE_FILTER_PASS
		row.add_child(text)
	return row


func _group_reward(group: String) -> RewardData:
	for entry: EntryData in entries():
		if entry.page_group == group and entry.page_reward:
			return entry.page_reward
	return null


func build_details(page: Control, entry: Variant) -> void:
	var revealed := Grimoire.revealed_facts(entry)
	var plant := _plant_of(entry)
	add_header(page, BookStyle.title("BOOK_GROWTH" if plant else "BOOK_NOTES", BookStyle.INK_VESPERA_TITLE),
			[BookStyle.label(tr("BOOK_FACTS") % [revealed, entry.facts.size()], BookStyle.INK_FAINT)])
	if plant:
		page.add_child(GrowthRow.new(plant, text_width))
	for i: int in entry.facts.size():
		if i < revealed:
			page.add_child(BookStyle.label(entry.facts[i], BookStyle.INK_PLAYER, text_width))
		else:
			page.add_child(BookStyle.smudge(text_width - 20.0 * i, entry.id.hash() + i))
	_add_uses(page, entry)


func _plant_of(entry: EntryData) -> PlantData:
	return PlantData.from_id(entry.id) if entry.page_group == "garden" else null


## "Daraus wird": bekannte Rezepte mit dieser Zutat. Unbekannte verrät das
## Buch nicht, es sagt nur, dass es noch mehr gibt.
func _add_uses(page: Control, entry: EntryData) -> void:
	var known: Array[RecipeData] = []
	var hidden := false
	for recipe in SpreadRecipes.sorted_recipes():
		if entry.item_ids.any(func(id: String) -> bool: return recipe.ingredients.has(id)):
			if Grimoire.knows_recipe(recipe):
				known.append(recipe)
			else:
				hidden = true
	if known.is_empty() and not hidden:
		return
	page.add_child(BookStyle.rule(text_width))
	page.add_child(BookStyle.title("BOOK_MAKES", BookStyle.INK_VESPERA_TITLE))
	if known.is_empty():
		page.add_child(BookStyle.label("BOOK_MAKES_NONE", BookStyle.INK_FAINT, text_width))
		return
	# Bis zu drei stehen mit Namen da, mehr nur als Icons.
	if known.size() <= 2:
		for recipe in known:
			page.add_child(linked_row(Inventory.icon_for(recipe.result_item_id), Inventory.display_name_for(recipe.result_item_id),
					"BOOK_TO_RECIPE", book.show_recipe.bind(recipe)))
		return
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	for recipe in known:
		var slot := BookSlot.new()
		slot.icon = Inventory.icon_for(recipe.result_item_id)
		slot.state = BookSlot.State.KNOWN
		slot.tooltip_text = Inventory.display_name_for(recipe.result_item_id)
		slot.chosen.connect(func(_s: BookSlot) -> void: book.show_recipe(recipe))
		row.add_child(slot)
	page.add_child(row)


## Alle Wachstumsstufen nebeneinander auf einer Tuschelinie, mit Pfeilen.
class GrowthRow:
	extends Control

	var _plant: PlantData
	# Leere Zeilen unter der Pflanze im Bild.
	var _foot := 0.0

	func _init(plant: PlantData, width: float) -> void:
		_plant = plant
		var tallest := 40.0
		var image := plant.stages_texture.get_image()
		if image:
			if image.is_compressed():
				image.decompress()
			var used := image.get_used_rect()
			tallest = used.size.y
			_foot = image.get_height() - float(used.end.y)
		custom_minimum_size = Vector2(width, tallest + 14.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var texture := _plant.stages_texture
		var frame := Vector2(texture.get_width() / float(_plant.stage_count), texture.get_height())
		var step := size.x / _plant.stage_count
		var ground := size.y - 6.0
		for i in _plant.stage_count:
			var center := roundf(step * (i + 0.5))
			for x in range(-20, 21):
				if (x * 7 + i * 3) % 11 != 0:
					draw_rect(Rect2(center + x, ground + (1 if x % 9 == 0 else 0), 1, 1), BookStyle.INK_FAINT)
			draw_texture_rect_region(texture, Rect2(Vector2(center - frame.x / 2.0, ground - frame.y + _foot).round(), frame),
					Rect2(Vector2(frame.x * i, 0), frame))
			if i > 0:
				var at := Vector2(roundf(step * i), ground - 8)
				draw_rect(Rect2(at + Vector2(-5, 0), Vector2(9, 1)), BookStyle.PENCIL)
				for d in 3:
					draw_rect(Rect2(at + Vector2(3 - d, -d), Vector2.ONE), BookStyle.PENCIL)
					draw_rect(Rect2(at + Vector2(3 - d, d), Vector2.ONE), BookStyle.PENCIL)
