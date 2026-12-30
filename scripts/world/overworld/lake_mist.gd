@tool
class_name LakeMist
extends Node2D

## Nebelschwaden über dem See. Jede Schwade zieht langsam nach rechts, taucht
## auf und verschwindet wieder. Das Bild ist gerastert (volle Pixel mit Lücken),
## damit nichts weichgezeichnet aussieht.

const TEXTURE := preload("res://assets/effects/mist.png")
const VARIANTS := 3
const DRIFT := 4.0
## So lange lebt eine Schwade (Sekunden).
const LIFE := 26.0

## Mitten der Schwaden, mit genug Abstand zum Ufer.
@export var spots: PackedVector2Array = []
@export var strength := 0.5

var _time := randf() * LIFE


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	var size := Vector2(TEXTURE.get_width(), TEXTURE.get_height() / float(VARIANTS))
	for i in spots.size():
		# Versetzt starten, damit immer nur ein Teil sichtbar ist.
		var age := fposmod(_time + i * LIFE * 0.37, LIFE) / LIFE
		var at := (spots[i] + Vector2((age - 0.5) * DRIFT * LIFE, sin(_time * 0.3 + i) * 2.0) - size / 2.0).round()
		var alpha := smoothstep(0.0, 0.3, age) * (1.0 - smoothstep(0.7, 1.0, age)) * strength
		draw_texture_rect_region(TEXTURE, Rect2(at, size), Rect2(Vector2(0, size.y * (i % VARIANTS)), size), Color(1, 1, 1, alpha))
