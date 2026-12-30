class_name WaterGlints
extends Node2D

## Kleine Lichtstriche auf dem See, die aufblitzen und verlöschen. Bei
## Vollmond sind sie hell und silbrig, bei Neumond kaum zu sehen.

const SILVER := Color("#C8D4E8")
const STEPS_PER_SECOND := 5.0

## Je Strich: x, y, Länge.
@export var glints: PackedVector3Array = []

var _step := 0
var _time := 0.0
var _strength := 0.5


func _ready() -> void:
	var unshaded := CanvasItemMaterial.new()
	unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = unshaded
	Moon.phase_changed.connect(func(_phase: int) -> void: _update_strength())
	_update_strength()


func _update_strength() -> void:
	_strength = lerpf(0.22, 0.75, Moon.brightness())


func _process(delta: float) -> void:
	_time += delta
	var step := int(_time * STEPS_PER_SECOND)
	if step != _step:
		_step = step
		queue_redraw()


func _draw() -> void:
	for i in glints.size():
		# Jeder Strich leuchtet 4 von 16 Schritten, versetzt zu den anderen.
		var phase := (_step + i * 7) % 16
		if phase > 3:
			continue
		var g := glints[i]
		var width := g.z * (0.5 if phase == 0 or phase == 3 else 1.0)
		var alpha := _strength * (0.45 if phase == 0 or phase == 3 else 1.0)
		draw_rect(Rect2(roundf(g.x - width / 2.0), g.y, roundf(width), 1), Color(SILVER, alpha))
