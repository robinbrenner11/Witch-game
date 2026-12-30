class_name ActionKeys
extends Control

## Was die Tasten gerade tun, unten rechts neben der Hotbar. Q und R bedeuten
## im Kampf etwas anderes als sonst; hier steht immer, was im Moment gilt.
##
## Im Alltag erscheint nur, was gerade möglich ist (Trank in der Hand, Erde
## vor den Füßen). Im Kampf steht die ganze Belegung da.

const PLATE := preload("res://assets/ui/plate_style.tres")
const FONT := preload("res://assets/ui/fonts/game_font.tres")
const FONT_SIZE := 16
const ROW := 16
const KEY_COLOR := Color("#D9A441")
const TEXT_COLOR := Color("#EADFCB")
const OFF_COLOR := Color("#7A6B84")
const KEY_GAP := 6
const EDGE := Vector2(8, 8)
const FADE := 6.0

## Eine Zeile: Aktion aus der Eingabe-Zuordnung, Text, gerade möglich?
var _rows: Array[Dictionary] = []
var _alpha := 0.0
var _player: Player


func _ready() -> void:
	add_to_group("clock")  # Fenster blenden sie zusammen mit der Uhr aus.
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)


func _process(delta: float) -> void:
	if _player == null:
		_player = get_tree().get_first_node_in_group("player") as Player
		if _player == null:
			return
	var rows := rows_for(_player)
	if not rows.is_empty():
		_rows = rows
	_alpha = move_toward(_alpha, 1.0 if not rows.is_empty() else 0.0, FADE * delta)
	queue_redraw()


static func rows_for(player: Player) -> Array[Dictionary]:
	if player.combat_mode:
		return _combat_rows(player)
	var rows: Array[Dictionary] = []
	if not player.can_act():
		return rows
	var item := ItemData.from_id(Inventory.selected_item_id())
	if item and item.use == ItemData.Use.DRINK:
		rows.append(_row("use_item", "KEYS_DRINK"))
	if item and item.use == ItemData.Use.THROW:
		rows.append(_row("combat", "KEYS_DRAW"))
	var earth := player.get_node("EarthMagic")
	var cell := Garden.cell_at(player.interaction_area.global_position)
	if earth.can_wake_at(cell):
		rows.append(_row("snap", "KEYS_WAKE"))
	elif earth.can_rest_at(cell):
		rows.append(_row("snap", "KEYS_REST_BED"))
	return rows


static func _combat_rows(player: Player) -> Array[Dictionary]:
	var potions := player.get_node("CombatPotions") as CombatPotions
	var potion := ItemData.from_id(potions.selected_id)
	var rows: Array[Dictionary] = [
		_row("attack_light", "KEYS_LIGHT"),
		_row("attack_heavy", "KEYS_HEAVY"),
		_row("float", "KEYS_DASH"),
	]
	# Q sagt, was es mit genau diesem Trank tut.
	var use_key := "KEYS_POTION_NONE"
	if potion:
		use_key = "KEYS_THROW" if potion.use == ItemData.Use.THROW else "KEYS_DRINK"
	rows.append(_row("potion_quick", use_key, potion != null))
	rows.append(_row("potion_next", "KEYS_NEXT_POTION", potions.available().size() > 1))
	rows.append(_row("combat", "KEYS_SHEATHE"))
	return rows


static func _row(action: String, text_key: String, possible: bool = true) -> Dictionary:
	return {"key": InputHints.key_for(action), "text": TranslationServer.translate(text_key), "possible": possible}


func _draw() -> void:
	if _alpha <= 0.0:
		return
	var width := 0.0
	for row in _rows:
		width = maxf(width, _width(row["key"]) + KEY_GAP + _width(row["text"]))
	var plate := Rect2(-EDGE.x - width - 16, -EDGE.y - _rows.size() * ROW - 4, width + 16, _rows.size() * ROW + 4)
	draw_set_transform(Vector2.ZERO)
	modulate.a = _alpha
	draw_style_box(PLATE, plate)
	for i in _rows.size():
		var row := _rows[i]
		var base := Vector2(plate.position.x + 8, plate.position.y + i * ROW + 13)
		var possible: bool = row["possible"]
		draw_string(FONT, base, row["key"], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE, KEY_COLOR if possible else OFF_COLOR)
		draw_string(FONT, base + Vector2(_width(row["key"]) + KEY_GAP, 0), row["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE, TEXT_COLOR if possible else OFF_COLOR)


func _width(text: String) -> float:
	return FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE).x
