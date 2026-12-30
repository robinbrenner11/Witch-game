class_name FloatRing
extends Node2D

## Ein kleiner Ring am Boden, wenn die Hexe abhebt (Magie) oder landet
## (aufgewirbelter Staub). Löst sich in Punkte auf und verschwindet.

const MAGIC := Color("#E458B1")
const DUST := Color("#A48060")
const LIFE := 0.34
const POINTS := 22

var color := MAGIC

var _time := 0.0


func _ready() -> void:
	z_index = -4
	if color == MAGIC:
		var unshaded := CanvasItemMaterial.new()
		unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
		material = unshaded


func _process(delta: float) -> void:
	_time += delta
	if _time >= LIFE:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var t := _time / LIFE
	var radius := lerpf(5.0, 17.0, 1.0 - (1.0 - t) * (1.0 - t))
	for i in POINTS:
		# Nach und nach fallen Punkte weg, statt dass der Ring blasser wird.
		if (i * 7) % POINTS < t * POINTS * 0.9:
			continue
		var angle := TAU * i / POINTS
		var at := (Vector2(cos(angle), sin(angle) * 0.42) * radius).round()
		draw_rect(Rect2(at, Vector2(2 if t < 0.5 else 1, 1)), color)
