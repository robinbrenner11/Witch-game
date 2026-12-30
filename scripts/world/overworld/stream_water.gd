@tool
class_name StreamWater
extends AnimatedSprite2D

## Der Bach mit seinen Wasserfällen als Animation (assets/environment/world/bach.png,
## 3 × 2 Bilder). Das Rauschen kommt vom großen Fall in den See.

@export var sheet: Texture2D
## Position des großen Wasserfalls relativ zu diesem Node.
@export var sound_spot: Vector2 = Vector2.ZERO
@export var sound_distance: float = 460.0

const COLUMNS := 3
const ROWS := 2
const FPS := 10.0


func _ready() -> void:
	if sheet == null:
		return
	var frames := SpriteFrames.new()
	frames.set_animation_speed(&"default", FPS)
	var size := Vector2(sheet.get_width() / float(COLUMNS), sheet.get_height() / float(ROWS))
	for i in COLUMNS * ROWS:
		var atlas := AtlasTexture.new()
		atlas.atlas = sheet
		atlas.region = Rect2(Vector2(i % COLUMNS, i / COLUMNS) * size, size)
		frames.add_frame(&"default", atlas)
	sprite_frames = frames
	centered = false
	play()
	if Engine.is_editor_hint():
		return
	var sound := Sfx.make_loop_player("world/waterfall_loop", 0.0, sound_distance)
	sound.position = sound_spot
	add_child(sound)
