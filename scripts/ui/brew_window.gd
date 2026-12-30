class_name BrewWindow
extends Control

## Das Brau-Fenster am Kessel. Zutaten zieht man aus dem Inventar in die
## Felder über dem Kessel. Die Felder wachsen mit: Ist eins belegt, erscheint
## das nächste, bis die Kapazität des Kessels erreicht ist. Kein festes Raster,
## weil die Reihenfolge egal ist und Zweier- wie Dreier-Rezepte sich fertig
## anfühlen sollen.
##
## Alle Grafiken sind in 1× gezeichnet und liegen unter Window/Art, das doppelt
## so groß angezeigt wird (scale = 2). Positionen stammen aus
## docs/art/ui_generator/brew_window.py (window_v2). Texte und Knöpfe liegen
## daneben in 1× (Schrift wie überall in Größe 16, seit 18.10.2026).
##
## Solange es offen ist, ist das Spiel pausiert. Schließen (E oder Esc) legt
## nicht gebraute Zutaten zurück ins Inventar. Braut der Kessel schon, zeigt
## das Fenster die Zutaten nur an (gesperrt) – fertig ist der Trank am
## nächsten Morgen.

# Bewusst load() statt preload(): BrewSlot kennt das Fenster (var window:
# BrewWindow). Mit preload hingen beide Scripts beim Laden im Kreis, und je
# nach Reihenfolge meldete Godot einen Parse-Fehler.
const SLOT_SCENE_PATH := "res://scenes/ui/brew_slot.tscn"
const CAULDRON := preload("res://assets/ui/brew_cauldron.png")
const CAULDRON_READY := preload("res://assets/ui/brew_cauldron_ready.png")
const ARROW := preload("res://assets/ui/brew_arrow.png")
const ARROW_ACTIVE := preload("res://assets/ui/brew_arrow_active.png")
const PIP := preload("res://assets/ui/brew_pip.png")
const PIP_EMPTY := preload("res://assets/ui/brew_pip_empty.png")
const UNKNOWN := preload("res://assets/ui/brew_unknown.png")

# Layout in 1×-Pixeln (siehe Generator).
const CAULDRON_CENTER_X := 62
const SLOT_BASE_Y := 16
const SLOT_SPACING := 22
const PIP_Y := 76
const PIP_SPACING := 7

const RESULT_COLOR := Color("#D9A441")
const HINT_COLOR := Color("#A08CA4")

# Item-ID des bekannten Ergebnisses, für die Tafel unter der Maus.
var _result_id := ""
# Was gerade im Kessel liegt (aus dem Inventar genommen).
var _ingredients: Array[String] = []

@onready var cauldron: TextureRect = $Window/Art/Cauldron
@onready var slots: Control = $Window/Art/Slots
@onready var pips: Control = $Window/Art/Pips
@onready var result_name: Label = $Window/ResultName
@onready var arrow: TextureRect = $Window/Art/Arrow
@onready var result_icon: TextureRect = $Window/Art/ResultIcon
@onready var brew_button: Button = $Window/BrewButton
@onready var divider: TextureRect = $Window/Art/Divider


func _ready() -> void:
	hide()
	add_to_group("brew_window")
	_build_divider()
	var result_slot: Control = $Window/Art/ResultSlot
	result_slot.mouse_filter = Control.MOUSE_FILTER_STOP
	result_slot.mouse_entered.connect(func() -> void: ItemTip.show_for(result_slot, _result_id))
	result_slot.mouse_exited.connect(func() -> void: ItemTip.hide_for(result_slot))


func open() -> void:
	show()
	get_tree().paused = true
	# Das Inventar steckt im Fenster, die Hotbar wäre doppelt.
	get_tree().call_group("hotbar", "hide")
	get_tree().call_group("clock", "hide")
	Sfx.play("ui/open")
	_refresh()


func close() -> void:
	# Was nicht mehr ins Inventar passt, bleibt im Kessel liegen und ist beim
	# nächsten Öffnen wieder da, statt zu verschwinden.
	var kept: Array[String] = []
	for item_id in _ingredients:
		if not Inventory.add(item_id):
			kept.append(item_id)
	_ingredients = kept
	if not kept.is_empty():
		Messages.deny(tr("MSG_BAG_FULL"))
	Sfx.play("ui/close")
	hide()
	get_tree().paused = false
	get_tree().call_group("hotbar", "show")
	get_tree().call_group("clock", "show")


func _unhandled_input(event: InputEvent) -> void:
	# Liegt das Grimoire darüber, ist das Fenster nicht dran.
	if not visible or _book_is_open():
		return
	if event.is_action_pressed("interact") or event.is_action_pressed("inventory") \
			or event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("book"):
		_on_recipes_button_pressed()
		get_viewport().set_input_as_handled()


func _book_is_open() -> bool:
	var book := get_tree().get_first_node_in_group("grimoire_book") as Control
	return book != null and book.visible


## Das Grimoire bei den Rezepten öffnen, mit "Brew this".
func _on_recipes_button_pressed() -> void:
	var book := get_tree().get_first_node_in_group("grimoire_book") as GrimoireBook
	if book:
		book.open("recipes", true)


## "Brew this" im Grimoire: Was gerade im Kessel liegt, kommt zurück, dann
## wandern die Zutaten des Rezepts aus dem Inventar hinein.
func fill_with(ingredients: Array[String]) -> void:
	if is_locked():
		return
	# Was nicht zurück in die Tasche passt, bleibt im Kessel, statt zu
	# verschwinden. Dann wird das Rezept eben nur so weit gefüllt, wie Platz ist.
	var kept: Array[String] = []
	for item_id in _ingredients:
		if not Inventory.add(item_id):
			kept.append(item_id)
	_ingredients = kept
	for item_id in ingredients:
		for slot in Inventory.SIZE:
			if Inventory.item_in_slot(slot) == item_id:
				add_from_inventory(slot)
				break
	_refresh()


## Während der Kessel braut, kann man nichts hineinlegen oder herausnehmen.
func is_locked() -> bool:
	return Brewing.is_brewing()


## In den Kessel darf alles vom Typ Zutat (Ernte, später z. B. Kristalle).
func can_add(item_id: String) -> bool:
	var item := ItemData.from_id(item_id)
	return not is_locked() and item != null and item.type == ItemData.Type.INGREDIENT 		and _ingredients.size() < Brewing.capacity


## Doppelklick auf einen Inventar-Platz (siehe InventorySlot). Passt die
## Zutat nicht (keine Zutat, Kessel voll oder braut), nur ein leiser Ton.
func quick_add(inventory_slot: int) -> void:
	if not visible or Inventory.item_in_slot(inventory_slot) == "":
		return
	if can_add(Inventory.item_in_slot(inventory_slot)):
		add_from_inventory(inventory_slot)
	else:
		Sfx.play("ui/denied")


func add_from_inventory(inventory_slot: int) -> void:
	var item_id := Inventory.item_in_slot(inventory_slot)
	if can_add(item_id) and Inventory.remove_from_slot(inventory_slot):
		_ingredients.append(item_id)
		# "Plopp": Die Zutat fällt in den Sud.
		Sfx.play("brewing/ingredient_drop")
		_refresh()


func return_ingredient(index: int) -> void:
	if is_locked() or index >= _ingredients.size():
		return
	# Bei vollem Inventar bleibt die Zutat lieber im Kessel.
	if not Inventory.add(_ingredients[index]):
		Messages.deny(tr("MSG_BAG_FULL"))
		return
	_ingredients.remove_at(index)
	_refresh()


## Die Zutaten wandern in den Kessel und brauen über Nacht.
func _on_brew_button_pressed() -> void:
	if _ingredients.size() < Brewing.MIN_INGREDIENTS or not Brewing.can_start():
		return
	Brewing.start(_ingredients)
	Sfx.play("brewing/brew_start")
	_ingredients.clear()
	_refresh()


## Was gerade in den Feldern liegt: beim Brauen der Kesselinhalt, sonst das,
## was die Hexe gerade hineinlegt.
func _shown_ingredients() -> Array[String]:
	return Brewing.brewing_ingredients() if is_locked() else _ingredients


func _refresh() -> void:
	_build_slots()
	_build_pips()
	var ready := _shown_ingredients().size() >= Brewing.MIN_INGREDIENTS
	cauldron.texture = CAULDRON_READY if ready else CAULDRON
	arrow.texture = ARROW_ACTIVE if ready else ARROW
	brew_button.disabled = not ready or is_locked()
	brew_button.text = "BREW_BUSY" if is_locked() else "BREW_BUTTON"
	_show_result(ready)


## Bekannte Kombinationen zeigen Trank und Namen, unbekannte nur "???" –
## was herauskommt, erfährt man erst beim Brauen.
func _show_result(ready: bool) -> void:
	_result_id = ""
	result_name.add_theme_color_override("font_color", RESULT_COLOR if ready else HINT_COLOR)
	if not ready:
		# Warum der Knopf noch blass ist, steht da, wo sonst der Trank steht.
		result_icon.texture = null
		result_name.text = tr("BREW_NEEDS") % Brewing.MIN_INGREDIENTS
		return
	var known := Brewing.known_result(_shown_ingredients())
	_result_id = known
	if known == "":
		result_icon.texture = UNKNOWN
		result_name.text = "???"
	else:
		result_icon.texture = Inventory.icon_for(known)
		result_name.text = Inventory.display_name_for(known)


func _build_slots() -> void:
	for child in slots.get_children():
		child.queue_free()
	var shown := _shown_ingredients()
	# Ein leeres Feld mehr, solange noch etwas hineinpasst.
	var visible_count := shown.size() if is_locked() else mini(shown.size() + 1, Brewing.capacity)
	for i in visible_count:
		var slot: BrewSlot = (load(SLOT_SCENE_PATH) as PackedScene).instantiate()
		slot.index = i
		slot.window = self
		slot.position = _slot_position(i, visible_count)
		slots.add_child(slot)
		if i < shown.size():
			slot.show_ingredient(Inventory.icon_for(shown[i]))
			slot.item_id = shown[i]


## Felder im flachen Bogen über dem Kessel, außen etwas tiefer.
func _slot_position(i: int, count: int) -> Vector2:
	var offset := i - (count - 1) / 2.0
	var x := roundi(CAULDRON_CENTER_X + offset * SLOT_SPACING) - 10
	var y := SLOT_BASE_Y + roundi(offset * offset * 3)
	return Vector2(x, y)


## Rauten unter dem Kessel: belegt / frei.
func _build_pips() -> void:
	for child in pips.get_children():
		child.queue_free()
	var start_x := CAULDRON_CENTER_X - (Brewing.capacity * PIP_SPACING - 2) / 2
	for i in Brewing.capacity:
		var pip := TextureRect.new()
		pip.texture = PIP if i < _shown_ingredients().size() else PIP_EMPTY
		pip.position = Vector2(start_x + i * PIP_SPACING, PIP_Y)
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pips.add_child(pip)


## Gepunktete Trennlinie zwischen Kessel und Inventar, wie im Mockup.
func _build_divider() -> void:
	var image := Image.create(int(divider.size.x), 1, false, Image.FORMAT_RGBA8)
	for x in image.get_width():
		image.set_pixel(x, 0, Color("#B47E38") if x % 4 == 0 else Color("#342654"))
	divider.texture = ImageTexture.create_from_image(image)
