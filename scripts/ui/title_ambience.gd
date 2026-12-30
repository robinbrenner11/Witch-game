class_name TitleAmbience
extends Control

## Stimmung hinter dem Titelmenü: das Titelbild (docs/art/baumstil/titel.py)
## mit Baumhaus, Hexe und Laternen, deren Licht leicht flackert, dazu magenta
## Funken, die langsam aufsteigen.
## Koordinaten in 1×-Pixeln (320×180), die Szene skaliert ×2.

const SIZE := Vector2(320, 180)
const MAGIC := Color("#E458B1")
# 640×360, also doppelt so fein wie die Koordinaten hier.
const PICTURE := preload("res://assets/ui/title_background.png")
const PICTURE_GLOW := preload("res://assets/ui/title_background_glow.png")
const MOTES := 14
# Wie oft die Lichter ihre Helligkeit wechseln (Sekunden).
const FLICKER_STEP := 0.14

var _time := 0.0
var _flicker := 0.0
var _glow_level := 0
var _motes: Array[Vector3] = []  # x, y, Tempo
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = SIZE
	_rng.seed = 7
	for i in MOTES:
		_motes.append(Vector3(_rng.randf_range(10, 310), _rng.randf_range(20, 170), _rng.randf_range(3.0, 8.0)))


func _process(delta: float) -> void:
	_time += delta
	_flicker += delta
	if _flicker >= FLICKER_STEP:
		_flicker = 0.0
		_glow_level = _rng.randi_range(0, 2)
	for i in _motes.size():
		var mote := _motes[i]
		mote.y -= mote.z * delta
		mote.x += sin(_time * 0.8 + i) * 2.0 * delta
		if mote.y < 12:
			mote = Vector3(_rng.randf_range(10, 310), 172, _rng.randf_range(3.0, 8.0))
		_motes[i] = mote
	queue_redraw()


func _draw() -> void:
	var area := Rect2(Vector2.ZERO, SIZE)
	draw_texture_rect(PICTURE, area, false)
	# Fenster und Laternen: in drei harten Stufen heller, statt weich zu blenden.
	draw_texture_rect(PICTURE_GLOW, area, false, Color.WHITE * (1.0 + 0.12 * _glow_level))
	for i in _motes.size():
		# Funken glimmen auf und ab, in harten Stufen statt weich.
		var bright := 0.4 if sin(_time * 3.0 + i * 1.7) < 0.0 else 0.9
		draw_rect(Rect2(Vector2(_motes[i].x, _motes[i].y).floor(), Vector2.ONE), Color(MAGIC, bright))
