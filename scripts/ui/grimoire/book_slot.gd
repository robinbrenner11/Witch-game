class_name BookSlot
extends Control

## Ein Platz in der Übersicht eines Kapitels: ein Tuschekreis mit Icon.
## Zustände: unbekannt (schraffierte Silhouette), angedeutet (dunkle
## Silhouette), bekannt (Bild). Ein goldener Punkt markiert etwas Besonderes,
## bei Rezepten "alle Zutaten sind da". Neues glimmt magenta, bis es
## angesehen wurde.

signal chosen(slot: BookSlot)
signal hovered(slot: BookSlot, inside: bool)

enum State { EMPTY, UNKNOWN, HINTED, KNOWN }

const RINGS := preload("res://assets/ui/grimoire/slots.png")
const ICON := Vector2(16, 16)

# Was der Platz zeigt (RecipeData, EntryData …); das Raster weiß, was es ist.
var data: Variant
# Das Bild des Eintrags. Der Platz hält die Textur selbst fest: draw_texture
# merkt sich nur einen Verweis für die Grafikkarte, und würde die Datei mit
# dem Bild freigegeben, erschiene ein weißes Quadrat.
var icon: Texture2D
var state := State.EMPTY
var selected := false:
	set(value):
		selected = value
		queue_redraw()
var marked := false
var is_new := false

var _time := 0.0
var _over := false


func _ready() -> void:
	custom_minimum_size = Vector2.ONE * BookStyle.SLOT_SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP if state != State.EMPTY else Control.MOUSE_FILTER_IGNORE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	mouse_entered.connect(_set_over.bind(true))
	mouse_exited.connect(_set_over.bind(false))
	set_process(is_new)
	if icon and state != State.EMPTY:
		var picture := TextureRect.new()
		# Manche Icons sind Streifen mit mehreren Bildern: nur das erste.
		var atlas := AtlasTexture.new()
		atlas.atlas = icon
		atlas.region = Rect2(Vector2.ZERO, ICON)
		picture.texture = atlas if icon.get_width() > ICON.x else icon
		picture.position = ((custom_minimum_size - ICON) / 2.0).floor()
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if state == State.UNKNOWN:
			picture.material = BookStyle.hatched()
		elif state == State.HINTED:
			picture.modulate = Color(BookStyle.AUBERGINE, 0.85)
		add_child(picture)


func _set_over(value: bool) -> void:
	_over = value
	hovered.emit(self, value)
	queue_redraw()


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		chosen.emit(self)
		accept_event()


func _draw() -> void:
	if is_new:
		# Leises Leuchten in zwei Stufen hinter dem Kreis.
		var pulse := 0.5 + 0.5 * sin(_time * 3.0)
		var center := size / 2.0
		draw_circle(center, 15.0, Color(BookStyle.MAGENTA, 0.10 + 0.12 * pulse), true, -1.0, false)
		draw_circle(center, 13.0, Color(BookStyle.MAGENTA, 0.14 + 0.16 * pulse), true, -1.0, false)
	var column := 0 if state == State.EMPTY else (3 if selected else (2 if _over else 1))
	draw_texture_rect_region(RINGS, Rect2(Vector2.ZERO, size), Rect2(column * 28, 0, 28, 28))
	if marked:
		draw_rect(Rect2(20, 2, 6, 6), BookStyle.INK_FAINT)
		draw_rect(Rect2(21, 3, 4, 4), BookStyle.GOLD)
		draw_rect(Rect2(21, 3, 2, 2), Color("#FFF2CC"))
