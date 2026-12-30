extends SceneTree

## Trägt die Bilder für schräges Laufen und Schweben in die SpriteFrames der
## Hexe ein (assets/characters/witch_sprite_frames.tres). Nach bewegung.py:
##   godot --headless --script res://tools/witch_frames.gd

const FRAMES := "res://assets/characters/witch_sprite_frames.tres"
const SHEETS := "res://assets/characters/witch_%s.png"
const SIZE := Vector2(32, 64)
## Schrittlänge passt zu 80 px/s: ein Doppelschritt sind gut 50 Pixel.
const WALK_FPS := 12.0


func _initialize() -> void:
	var frames: SpriteFrames = load(FRAMES)
	for look in ["down", "up", "side", "diag_down", "diag_up"]:
		if look.begins_with("diag"):
			_put(frames, "idle_" + look, "idle_diag", 0 if look == "diag_down" else 1, 1, 5.0)
			_put(frames, "walk_" + look, "walk_" + look, 0, 8, WALK_FPS)
		frames.set_animation_speed("walk_" + look, WALK_FPS)
		# Abheben und Landen dauern je WitchView.RISE_TIME; die Schleife
		# beendet nicht die Animation, sondern der Zustand in WitchView.
		_put(frames, "float_start_" + look, "float_" + look, 0, 2, 12.5)
		_put(frames, "float_" + look, "float_" + look, 2, 4, 6.0)
		_put(frames, "float_end_" + look, "float_" + look, 6, 2, 12.5)
	print("gespeichert: ", error_string(ResourceSaver.save(frames, FRAMES)))
	quit()


func _put(frames: SpriteFrames, animation: String, sheet: String, first: int, count: int, fps: float) -> void:
	if frames.has_animation(animation):
		frames.remove_animation(animation)
	frames.add_animation(animation)
	frames.set_animation_speed(animation, fps)
	frames.set_animation_loop(animation, true)
	for i in count:
		var part := AtlasTexture.new()
		part.atlas = load(SHEETS % sheet)
		part.region = Rect2(Vector2((first + i) * SIZE.x, 0), SIZE)
		frames.add_frame(animation, part)
