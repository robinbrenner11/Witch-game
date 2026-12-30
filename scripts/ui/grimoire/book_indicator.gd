class_name BookIndicator
extends Control

## Kleines Buch oben links im HUD, sobald die Hexe das Grimoire hat. Wartet
## darin etwas Neues (ein Geschenk, eine Pfadwahl, ein neuer Eintrag), glimmt
## es magenta. Ein Klick öffnet das Buch, sonst Taste B.

# Wie oft nachgeschaut wird, ob es Neues gibt. Jeden Frame wäre unnötig.
const CHECK_INTERVAL := 0.5
const BOOK := preload("res://assets/ui/grimoire/book_small.png")

var book: GrimoireBook

var _has_news := false
var _time := 0.0
var _since_check := CHECK_INTERVAL


func _ready() -> void:
	add_to_group("clock")
	position = Vector2(6, 6)
	size = Vector2(34, 20)
	tooltip_text = tr("BOOK_INDICATOR") % InputHints.key_for("book")
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var key := Label.new()
	key.text = InputHints.key_for("book")
	key.position = Vector2(22, 1)
	key.add_theme_color_override("font_color", Color("#B4A8C0"))
	key.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(key)


func _process(delta: float) -> void:
	# Das Buch hängt den Hinweis ins HUD; ist das Buch weg (z. B. beim
	# Szenenwechsel), räumt er sich selbst auf.
	if not is_instance_valid(book):
		queue_free()
		return
	modulate.a = 1.0 if Grimoire.has_book and not book.visible else 0.0
	_since_check += delta
	if _since_check >= CHECK_INTERVAL and Grimoire.has_book:
		_since_check = 0.0
		_has_news = book.any_news()
	if _has_news:
		_time += delta
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and Grimoire.has_book and not get_tree().paused:
		book.open()
		accept_event()


func _draw() -> void:
	if not Grimoire.has_book:
		return
	if _has_news:
		# Magenta-Saum um das Buch: derselbe Umriss, ein Pixel größer.
		var pulse := 0.5 + 0.5 * sin(_time * 3.0)
		for offset: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			draw_texture(BOOK, offset + Vector2(1, 0), Color(3.0, 0.9, 2.0, 0.35 + 0.5 * pulse))
	draw_texture(BOOK, Vector2(1, 0))
	if _has_news:
		draw_rect(Rect2(14, -1, 5, 5), BookStyle.BLACK)
		draw_rect(Rect2(15, 0, 3, 3), BookStyle.MAGENTA)
		draw_rect(Rect2(15, 0, 1, 1), Color("#FFC8E4"))
