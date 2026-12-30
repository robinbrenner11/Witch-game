@tool
class_name FallingLeaves
extends Node2D

## Einzelne Blätter, die aus einer Baumkrone segeln: Sie pendeln beim Fallen,
## bleiben kurz auf dem Boden liegen und verschwinden dann. Gezeichnet statt
## als Partikel, damit jedes Blatt auf ganzen Pixeln sitzt.

## Wo die Blätter entstehen, relativ zu diesem Node.
@export var crown := Rect2(-150, -190, 300, 110)
## So tief fallen sie höchstens (Boden unter der Krone).
@export var ground := Vector2(-20, 90)
@export var count := 12
@export var colors: Array[Color] = [Color("#C03C48"), Color("#E85A6C"), Color("#9A2660"), Color("#D4605A")]

const FALL_SPEED := Vector2(11.0, 19.0)
const REST_TIME := 3.0
## Vier Haltungen eines Blatts, je drei bis vier Pixel.
const SHAPES: Array[Array] = [
	[Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, -1)],
	[Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1)],
	[Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)],
	[Vector2i(0, 0), Vector2i(1, 1), Vector2i(2, 1)],
]

var _leaves: Array[Dictionary] = []


func _ready() -> void:
	for i in count:
		var leaf := _new_leaf()
		# Am Anfang schon verteilt, sonst fallen alle gleichzeitig los.
		leaf["y"] = lerpf(leaf["y"], leaf["end"], randf())
		_leaves.append(leaf)


func _new_leaf() -> Dictionary:
	return {
		"x": crown.position.x + randf() * crown.size.x,
		"y": crown.position.y + randf() * crown.size.y,
		"end": randf_range(ground.x, ground.y),
		"speed": randf_range(FALL_SPEED.x, FALL_SPEED.y),
		"swing": randf_range(5.0, 11.0),
		"tempo": randf_range(1.1, 1.9),
		"time": randf() * 10.0,
		"rest": 0.0,
		"wait": randf() * 5.0,
		"color": colors.pick_random(),
	}


func _process(delta: float) -> void:
	for i in _leaves.size():
		var leaf := _leaves[i]
		if leaf["wait"] > 0.0:
			leaf["wait"] -= delta
		elif leaf["y"] < leaf["end"]:
			leaf["time"] += delta
			# Am Ende des Schwungs fällt ein Blatt langsamer, in der Mitte schneller.
			leaf["y"] += leaf["speed"] * delta * (0.55 + 0.9 * absf(cos(leaf["time"] * leaf["tempo"])))
			leaf["x"] += delta * 3.0
		else:
			leaf["rest"] += delta
			if leaf["rest"] > REST_TIME:
				_leaves[i] = _new_leaf()
	queue_redraw()


func _draw() -> void:
	for leaf in _leaves:
		if leaf["wait"] > 0.0:
			continue
		var phase: float = leaf["time"] * leaf["tempo"]
		var at := Vector2i(roundi(leaf["x"] + sin(phase) * leaf["swing"]), roundi(leaf["y"]))
		var shape := SHAPES[int(phase / PI * 2.0) % SHAPES.size()]
		var color: Color = leaf["color"]
		if leaf["rest"] > 0.0:
			shape = SHAPES[0]
			# Verschwindet in zwei Stufen statt weich auszublenden.
			color.a = 1.0 if leaf["rest"] < REST_TIME * 0.6 else 0.5
		for j in shape.size():
			draw_rect(Rect2(at + shape[j], Vector2.ONE), color if j > 0 else color.lightened(0.18))
