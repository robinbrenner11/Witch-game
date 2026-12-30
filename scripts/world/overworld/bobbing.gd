class_name Bobbing
extends Node2D

## Lässt etwas auf dem Wasser schaukeln: ein Pixel auf und ab.

var _time := randf() * TAU
var _home := 0.0


func _ready() -> void:
	_home = position.y


func _process(delta: float) -> void:
	_time += delta * 1.6
	position.y = _home + roundf(sin(_time))
