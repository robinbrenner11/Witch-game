@tool
class_name Scatter
extends Node2D

## Stellt die Deko aus einer ScatterData auf, aber nur rund um die Kamera.
## Was weit weg ist, wird wieder abgebaut. So darf die Welt beliebig groß
## werden, ohne dass tausend Bäume gleichzeitig wippen und Kollision prüfen.
##
## Der Node muss unter Objects liegen und selbst y_sort_enabled haben, dann
## steht die Hexe richtig vor und hinter den Bäumen.

const CHUNK := 256.0
## So weit über den Bildrand hinaus wird aufgebaut. Mehr als eine Baumhöhe,
## damit unten keine Kronen ins Bild springen.
const MARGIN := 210.0
## Höchstens so viele Objekte pro Bild, sonst ruckelt es beim Laufen.
const PER_FRAME := 14

@export var data: ScatterData

var _by_chunk: Dictionary[Vector2i, PackedInt32Array] = {}
var _loaded: Dictionary[Vector2i, Array] = {}
var _queue: Array[Array] = []  # [Feld, Index]


func _ready() -> void:
	if data == null:
		return
	for i in data.positions.size():
		var chunk := Vector2i((data.positions[i] / CHUNK).floor())
		if not _by_chunk.has(chunk):
			_by_chunk[chunk] = PackedInt32Array()
		_by_chunk[chunk].append(i)
	if Engine.is_editor_hint():
		# Im Editor alles zeigen, ohne es mitzuspeichern (kein owner).
		set_process(false)
		for i in data.positions.size():
			add_child(_make(i))


func _process(_delta: float) -> void:
	var view := _view_rect()
	if view.size == Vector2.ZERO:
		return
	var first := _loaded.is_empty()
	var near := view.grow(MARGIN)
	var from := Vector2i((near.position / CHUNK).floor())
	var to := Vector2i((near.end / CHUNK).floor())
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			var chunk := Vector2i(x, y)
			if _by_chunk.has(chunk) and not _loaded.has(chunk):
				_loaded[chunk] = []
				for i in _by_chunk[chunk]:
					_queue.append([chunk, i])
	# Abbauen erst ein Feld später als aufbauen, sonst flattert es am Rand.
	var keep := near.grow(CHUNK)
	for chunk: Vector2i in _loaded.keys():
		if not keep.intersects(Rect2(Vector2(chunk) * CHUNK, Vector2.ONE * CHUNK)):
			for node: Node in _loaded[chunk]:
				node.queue_free()
			_loaded.erase(chunk)
	# Beim Betreten sofort alles, danach in kleinen Häppchen.
	var budget := _queue.size() if first else PER_FRAME
	while budget > 0 and not _queue.is_empty():
		var entry: Array = _queue.pop_front()
		if _loaded.has(entry[0]):
			var node := _make(entry[1])
			add_child(node)
			_loaded[entry[0]].append(node)
		budget -= 1


func _make(index: int) -> Node2D:
	var node: Node2D = data.scenes[data.kinds[index]].instantiate()
	node.position = data.positions[index]
	if data.flips[index] == 1 and "flip" in node:
		node.set("flip", true)
	return node


## Was die Kamera gerade zeigt, in Koordinaten dieses Nodes.
func _view_rect() -> Rect2:
	var camera := get_viewport().get_camera_2d()
	if camera == null:
		return Rect2()
	var size := get_viewport_rect().size / camera.zoom
	return Rect2(to_local(camera.get_screen_center_position()) - size / 2.0, size)
