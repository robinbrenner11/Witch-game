class_name PageTurn
extends Control

## Umblättern: Eine Seite hebt sich, steht kurz fast senkrecht und legt sich
## auf der anderen Seite hin; darunter liegt schon die neue Doppelseite.
## Sechs gezeichnete Bilder (page_turn.png). Beim Kapitelwechsel laufen zwei
## Seiten kurz hintereinander, damit man den Sprung spürt.

const FRAMES := preload("res://assets/ui/grimoire/page_turn.png")
const FRAME_SIZE := Vector2(640, 360)
const COUNT := 6
const FRAME_TIME := 0.036
const SHEET_DELAY := 0.07

var _time := 0.0
var _direction := 1
var _sheets := 0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(false)


func play(direction: int, sheets: int = 1) -> void:
	_direction = direction
	_sheets = sheets
	_time = 0.0
	set_process(true)
	queue_redraw()


func is_playing() -> bool:
	return _sheets > 0


func _process(delta: float) -> void:
	_time += delta
	if _time >= COUNT * FRAME_TIME + (_sheets - 1) * SHEET_DELAY:
		_sheets = 0
		set_process(false)
	queue_redraw()


func _draw() -> void:
	for i in _sheets:
		var frame := int((_time - i * SHEET_DELAY) / FRAME_TIME)
		if _time < i * SHEET_DELAY or frame >= COUNT:
			continue
		if _direction < 0:
			frame = COUNT - 1 - frame
		draw_texture_rect_region(FRAMES, Rect2(Vector2.ZERO, FRAME_SIZE), Rect2(Vector2(0, frame * FRAME_SIZE.y), FRAME_SIZE))
