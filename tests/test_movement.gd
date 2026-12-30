extends TestCase

## Laufgefühl: acht Ansichten ohne Flackern, facing bleibt vierteilig,
## weiches Anlaufen, Vorbeigleiten an Ecken, Abheben und Landen.

const DT := 1.0 / 60.0

var _player: Player


func before_each() -> void:
	_player = load("res://scenes/player/player.tscn").instantiate()
	tree.root.add_child(_player)
	await tree.process_frame


func after_each() -> void:
	for action in ["move_left", "move_right", "move_up", "move_down", "float"]:
		Input.action_release(action)
	_player.queue_free()
	await tree.process_frame


func _steps(count: int) -> void:
	for i in count:
		await tree.physics_frame


func test_eight_views_but_four_facings() -> void:
	Input.action_press("move_right")
	Input.action_press("move_down")
	await _steps(8)
	check_eq(_player.view.look, Vector2(1, 1), "schräg nach rechts unten")
	check(_player.facing in [Vector2.DOWN, Vector2.RIGHT], "facing bleibt eine Hauptrichtung")
	check_eq(String(_player.animated_sprite.animation), "walk_diag_down", "schräge Laufanimation")
	Input.action_release("move_right")
	Input.action_press("move_left")
	await _steps(8)
	check(_player.animated_sprite.flip_h, "nach links gespiegelt")
	Input.action_release("move_down")
	await _steps(12)
	check_eq(String(_player.animated_sprite.animation), "walk_side", "danach wieder gerade")


## Zwei Tasten lässt niemand im selben Moment los.
func test_stays_diagonal_when_keys_release_unevenly() -> void:
	Input.action_press("move_right")
	Input.action_press("move_up")
	await _steps(10)
	Input.action_release("move_up")
	await _steps(3)
	Input.action_release("move_right")
	await _steps(10)
	check_eq(_player.view.look, Vector2(1, -1), "bleibt schräg stehen")
	check_eq(String(_player.animated_sprite.animation), "idle_diag_up", "schräge Stehpose")


func test_actions_keep_four_directions() -> void:
	_player.face_towards(Vector2(-1, 1))
	_player.play_action("harvest")
	var animation := String(_player.animated_sprite.animation)
	check(animation in ["harvest_down", "harvest_side"], "Aktion in einer von vier Richtungen: " + animation)
	check(_player.animated_sprite.flip_h == (_player.facing == Vector2.LEFT), "nur links wird gespiegelt")


func test_view_does_not_flicker_on_stick() -> void:
	_player.face_towards(Vector2.RIGHT)
	var changes := 0
	var last := _player.view.look
	for i in 40:
		# Der Stick zittert um die Grenze zwischen Seite und Schräge.
		_player.face_towards(Vector2.from_angle(PI / 8.0 + (0.05 if i % 2 == 0 else -0.05)))
		if _player.view.look != last:
			changes += 1
			last = _player.view.look
	check(changes <= 1, "höchstens ein Wechsel, waren %d" % changes)


func test_starts_and_stops_smoothly_but_fast() -> void:
	Input.action_press("move_right")
	await _steps(2)
	var early := _player.velocity.x
	check(early > 0.0 and early < _player.speed, "läuft an statt zu springen: %.0f" % early)
	await _steps(6)
	check(is_equal_approx(_player.velocity.x, _player.speed), "nach 0,13 s volles Tempo")
	Input.action_release("move_right")
	await _steps(6)
	check_eq(_player.velocity, Vector2.ZERO, "steht nach 0,1 s")


func test_diagonal_moves_both_axes_on_same_frame() -> void:
	_player.position = Vector2(10.3, 20.8)
	Input.action_press("move_right")
	Input.action_press("move_down")
	await _steps(10)
	var uneven := 0
	for i in 40:
		var before := _player.position.round()
		await _steps(1)
		var step := _player.position.round() - before
		if step.x != step.y:
			uneven += 1
	check_eq(uneven, 0, "x und y springen gemeinsam auf den nächsten Pixel")


func test_slides_past_trunk_but_not_through_wall() -> void:
	var trunk := _wall(Vector2(40, -4), Vector2(16, 8))
	# Fünf Pixel versetzt: Sie streift den Stamm nur mit der Seite.
	_player.position = Vector2(0, 5)
	Input.action_press("move_right")
	await _steps(80)
	check(_player.position.x > 60.0, "gleitet am Stamm vorbei, x = %.0f" % _player.position.x)
	trunk.free()
	var wall := _wall(Vector2(120, 0), Vector2(16, 200))
	await _steps(80)
	check(_player.position.x < 105.0, "eine lange Wand hält sie auf, x = %.0f" % _player.position.x)
	wall.free()


func test_floating_rises_and_lands() -> void:
	Input.action_press("move_right")
	Input.action_press("float")
	await _steps(3)
	check_eq(String(_player.animated_sprite.animation), "float_start_side", "hebt sichtbar ab")
	await _steps(14)
	check_eq(String(_player.animated_sprite.animation), "float_side", "schwebt")
	check(_player.animated_sprite.offset.y <= -35.0, "ist über dem Boden")
	Input.action_release("float")
	await _steps(3)
	check_eq(String(_player.animated_sprite.animation), "float_end_side", "landet sichtbar")
	await _steps(14)
	check_eq(String(_player.animated_sprite.animation), "walk_side", "läuft weiter")
	check_eq(_player.animated_sprite.offset.y, -32.0, "steht wieder auf dem Boden")


func _wall(at: Vector2, size: Vector2) -> StaticBody2D:
	var body := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = size
	shape.shape = rect
	body.add_child(shape)
	body.position = at
	tree.root.add_child(body)
	return body
