class_name BookTab
extends Control

## Ein Lesezeichen am rechten Buchrand: ein Stoffband mit dem Zeichen des
## Kapitels. Das aktive ragt weit ins Buch, beim Drüberfahren rutscht ein Band
## etwas heraus und sein Name erscheint daneben. Gesperrte Kapitel sind von
## der Bitterblüte überwuchert, Kapitel mit Neuem glimmen magenta.

signal chosen(chapter: ChapterData)

const TABS := preload("res://assets/ui/grimoire/tabs.png")
const PLATE := preload("res://assets/ui/plate_style.tres")
const CELL := Vector2(50, 28)
# So weit schauen Bänder im Ruhezustand und beim Drüberfahren heraus.
const REST := 26.0
const HOVER_SHIFT := 4.0
const SLIDE_TIME := 0.16

var chapter: ChapterData
var active := false
var locked := false
var has_new := false

var _hovered := false
var _time := 0.0
# 0 = im Buchrand, 1 = ganz herausgezogen.
var _slide := 0.0
var _name: Label


func _init(for_chapter: ChapterData) -> void:
	chapter = for_chapter
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	size = Vector2(REST, 20)
	_name = Label.new()
	_name.text = chapter.title_key.replace("CHAPTER_", "TAB_")
	_name.add_theme_stylebox_override("normal", PLATE)
	_name.add_theme_color_override("font_color", BookStyle.GOLD)
	_name.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name.z_index = 1
	_name.hide()
	add_child(_name)
	mouse_entered.connect(_set_hovered.bind(true))
	mouse_exited.connect(_set_hovered.bind(false))


func _set_hovered(value: bool) -> void:
	_hovered = value
	_name.visible = value
	_name.reset_size()
	_name.position = Vector2(-_name.size.x - (24.0 if active else 6.0), roundf((20.0 - _name.size.y) / 2.0))
	queue_redraw()


func refresh() -> void:
	var was := _slide > 0.0
	if active and not was:
		create_tween().tween_method(_set_slide, 0.0, 1.0, SLIDE_TIME).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	elif not active:
		_slide = 0.0
	set_process(has_new)
	queue_redraw()


func _set_slide(value: float) -> void:
	_slide = maxf(value, 0.01) if active else 0.0
	queue_redraw()


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		chosen.emit(chapter)
		accept_event()


## Das Band ist im Bild rechtsbündig; der Ursprung dieses Nodes ist seine
## obere linke Ecke im Ruhezustand.
func _draw() -> void:
	var row := ChapterData.all().find(chapter)
	var column := 2 if locked else (1 if active else 0)
	var shift := 0.0
	if active:
		shift = roundf((1.0 - _slide) * 20.0)
	elif _hovered:
		shift = -HOVER_SHIFT
	var at := Vector2(REST - CELL.x + shift, -4.0)
	if has_new and not locked:
		var pulse := 0.5 + 0.5 * sin(_time * 3.0)
		var left := at.x + (CELL.x - REST if not active else 4.0) - 3.0
		draw_rect(Rect2(left, -2, REST - left, 24), Color(BookStyle.MAGENTA, 0.20 + 0.25 * pulse))
		draw_rect(Rect2(left + 1, -1, REST - left - 1, 22), Color("#E458B1", 0.25 + 0.35 * pulse))
	draw_texture_rect_region(TABS, Rect2(at, CELL), Rect2(Vector2(column * CELL.x, row * CELL.y), CELL))
	if shift < 0.0:
		# Lücke am Bildrand mit dem Ende des Bandes füllen.
		draw_texture_rect_region(TABS, Rect2(at + Vector2(CELL.x, 0), Vector2(-shift, CELL.y)),
				Rect2(Vector2(column * CELL.x + CELL.x + shift, row * CELL.y), Vector2(-shift, CELL.y)))
