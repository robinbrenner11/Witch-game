class_name ItemTip
extends PanelContainer

## Die Tafel zu einem Item: Name, wofür es gut ist, Beschreibung. Erscheint in
## jedem Fenster gleich (Tasche, Truhe, Kessel), sobald die Maus über einem
## Platz steht. Die Plätze rufen sie über ItemTip.show_for() auf und müssen
## sie nicht kennen.

const PANEL := preload("res://assets/ui/panel_style.tres")
const NAME_FONT := preload("res://assets/ui/fonts/game_font.tres")
const TEXT_FONT := preload("res://assets/ui/fonts/text_font.tres")
const NAME_COLOR := Color("#EADFCB")
const USE_COLOR := Color("#D9A441")
const TEXT_COLOR := Color("#C6B8BE")
const HINT_COLOR := Color("#99879E")
const TEXT_WIDTH := 210.0
const GAP := 4.0

var _name: Label
var _use: Label
var _description: Label
var _split: Label


func _ready() -> void:
	add_to_group("item_tip")
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 20
	add_theme_stylebox_override("panel", PANEL)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_theme_constant_override("separation", 0)
	add_child(box)
	_name = _label(box, NAME_FONT, NAME_COLOR)
	_use = _label(box, TEXT_FONT, USE_COLOR)
	_description = _label(box, TEXT_FONT, TEXT_COLOR)
	_split = _label(box, TEXT_FONT, HINT_COLOR)
	_split.text = "TIP_SPLIT"
	hide()


func _process(_delta: float) -> void:
	# Beim Ziehen und nach dem Schließen eines Fensters stört sie nur.
	if visible and (get_viewport().gui_is_dragging() or not get_tree().paused):
		hide()


## Zeigt die Tafel zu diesem Item neben slot. Leeres Item: Tafel weg.
static func show_for(slot: Control, item_id: String) -> void:
	slot.get_tree().call_group("item_tip", "present", slot, item_id)


static func hide_for(slot: Control) -> void:
	slot.get_tree().call_group("item_tip", "hide")


func present(slot: Control, item_id: String) -> void:
	var item := ItemData.from_id(item_id)
	if item == null or not get_tree().paused or get_viewport().gui_is_dragging():
		hide()
		return
	_name.text = Inventory.display_name_for(item_id)
	_use.text = use_text(item)
	_use.visible = _use.text != ""
	_description.text = tr(item.description) if item.description != "" else ""
	_description.visible = _description.text != ""
	_split.visible = slot is InventorySlot and Inventory.count_in_slot((slot as InventorySlot).slot_index) > 1
	show()
	reset_size()
	var shape := slot.get_global_transform() * Rect2(Vector2.ZERO, slot.size)
	var screen := get_viewport_rect().size
	# Über dem Platz; ist dort kein Raum, darunter.
	var at := Vector2(shape.get_center().x - size.x / 2.0, shape.position.y - size.y - GAP)
	if at.y < 2.0:
		at.y = shape.end.y + GAP
	position = at.clamp(Vector2(2, 2), (screen - size - Vector2(2, 2)).max(Vector2(2, 2))).round()


## Wofür das Item gut ist und mit welcher Taste, z. B. "Zum Trinken.  ·  Q".
static func use_text(item: ItemData) -> String:
	if item == null:
		return ""
	match item.use:
		ItemData.Use.DRINK:
			return "%s  ·  %s" % [_translated("BOOK_USE_DRINK"), InputHints.key_for("use_item")]
		ItemData.Use.POUR:
			return "%s  ·  %s" % [_translated("BOOK_USE_POUR"), InputHints.key_for("interact")]
		ItemData.Use.THROW:
			return "%s  ·  %s" % [_translated("BOOK_USE_THROW"), InputHints.key_for("potion_quick")]
	match item.type:
		ItemData.Type.SEED:
			return "%s  ·  %s" % [_translated("ITEM_USE_SEED"), InputHints.key_for("interact")]
		ItemData.Type.INGREDIENT:
			return _translated("ITEM_USE_INGREDIENT")
	return ""


static func _translated(key: String) -> String:
	return TranslationServer.translate(key)


func _label(parent: Control, font: Font, color: Color) -> Label:
	var label := Label.new()
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override("font", font)
	label.add_theme_font_size_override("font_size", 16)
	label.add_theme_color_override("font_color", color)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x = TEXT_WIDTH
	parent.add_child(label)
	return label
