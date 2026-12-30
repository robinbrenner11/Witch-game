class_name WitchView
extends Node

## Wie die Hexe aussieht, während sie steht, läuft und schwebt: die acht
## Ansichten, das Abheben und Landen und das Tempo der Schritte.
##
## Player.facing bleibt vierteilig, weil Kampf und Ausgießen damit rechnen.
## Hier geht es nur um die Darstellung: look kennt auch die Schrägen.

## Lässt man beim schrägen Laufen die zwei Tasten nicht genau gleichzeitig
## los, bleibt die schräge Ansicht so lange stehen (Sekunden).
const DIAGONAL_GRACE := 0.09
## Mit dem Stick schaltet die Ansicht erst um, wenn die Richtung deutlich über
## die Grenze hinausgeht. Sonst flackert sie zwischen zwei Bildern.
const STICKY_ANGLE := PI / 8.0 + 0.12

## Grundversatz des Sprites: Füße auf dem Ursprung, siehe docs/ASSETS.md.
const SPRITE_OFFSET_Y := -32
const FLOAT_HEIGHT := 4.0
## So lange dauern Abheben und Landen (Sekunden, je zwei Bilder).
const RISE_TIME := 0.16
const LAND_TIME := 0.16
const SHADOW_ALPHA := 0.5
const SHADOW_ALPHA_HIGH := 0.3
const WALK_THRESHOLD := 0.2

enum Air { GROUND, RISING, FLOATING, LANDING }

## Eine von acht Richtungen, jede Achse -1, 0 oder 1.
var look := Vector2.DOWN

var _air := Air.GROUND
var _air_time := 0.0
var _height := 0.0
var _hover_time := 0.0
var _grace := 0.0

@onready var player: Player = get_parent()
@onready var _shadow: Sprite2D = player.get_node("Shadow")


## Die Richtung, in die sie bei dieser Eingabe schauen soll. Beim Loslassen
## einer von zwei Tasten kommt für einen Moment noch die alte Schräge zurück.
func steady_direction(direction: Vector2, delta: float) -> Vector2:
	if direction == Vector2.ZERO:
		_grace = 0.0
		return look
	var next := to_eight(direction)
	if next.x != 0.0 and next.y != 0.0:
		_grace = DIAGONAL_GRACE
		return direction
	# Nur wenn die übrige Taste zur bisherigen Schräge gehört, ist es ein
	# ungleiches Loslassen und keine neue Richtung.
	if _grace > 0.0 and look.x != 0.0 and look.y != 0.0 and look.dot(next) > 0.0:
		_grace -= delta
		return look
	_grace = 0.0
	return direction


## Nächste der acht Richtungen, mit etwas Beharrung auf der jetzigen.
func to_eight(direction: Vector2) -> Vector2:
	if absf(angle_difference(look.angle(), direction.angle())) < STICKY_ANGLE and not _on_axis(direction):
		return look
	var snapped := Vector2.from_angle(roundf(direction.angle() / (PI / 4.0)) * PI / 4.0)
	return snapped.round()


# Genau waagerecht, senkrecht oder diagonal (Tastatur): Hier gibt es nichts
# zu glätten, die neue Richtung gilt sofort.
func _on_axis(direction: Vector2) -> bool:
	var steps := direction.angle() / (PI / 4.0)
	return absf(steps - roundf(steps)) < 0.01


func is_in_air() -> bool:
	return _air != Air.GROUND


func landing() -> bool:
	return _air == Air.LANDING


func update(delta: float, floating: bool) -> void:
	_update_air(delta, floating)
	if player.is_busy():
		return
	var sprite := player.animated_sprite
	sprite.flip_h = look.x < 0.0
	var pace := player.get_real_velocity().length() / player.speed
	var state := "idle_"
	sprite.speed_scale = 1.0
	match _air:
		Air.RISING:
			state = "float_start_"
		Air.FLOATING:
			state = "float_"
		Air.LANDING:
			state = "float_end_"
		_:
			if pace > WALK_THRESHOLD:
				state = "walk_"
				# Die Füße halten Schritt: langsamer im Dornennebel, langsamer beim Anlaufen.
				sprite.speed_scale = clampf(pace, 0.45, 1.3)
	# play() mit der laufenden Animation startet sie nicht neu, daher darf das
	# jeden Frame aufgerufen werden. Beim Wechsel der Ansicht läuft der Schritt
	# weiter, statt wieder beim ersten Bild anzufangen.
	var next := state + name_of(look)
	if sprite.animation != next or not sprite.is_playing():
		var keep := state != "idle_" and String(sprite.animation).begins_with(state)
		var frame := sprite.frame
		var progress := sprite.frame_progress
		sprite.play(next)
		if keep:
			sprite.set_frame_and_progress(frame, progress)


## Sofort auf den Boden, ohne Landung (Aktion beginnt, Ortswechsel, Schlaf).
func ground() -> void:
	_air = Air.GROUND
	_height = 0.0
	player.animated_sprite.speed_scale = 1.0
	_apply_height()


static func name_of(direction: Vector2) -> String:
	if direction.y == 0.0:
		return "side"
	return ("diag_" if direction.x != 0.0 else "") + ("down" if direction.y > 0.0 else "up")


func _update_air(delta: float, floating: bool) -> void:
	_air_time += delta
	match _air:
		Air.GROUND, Air.LANDING:
			if floating:
				_enter(Air.RISING)
				_ring(FloatRing.MAGIC)
			elif _air == Air.LANDING and _air_time >= LAND_TIME:
				_enter(Air.GROUND)
		Air.RISING, Air.FLOATING:
			if not floating:
				_enter(Air.LANDING)
			elif _air == Air.RISING and _air_time >= RISE_TIME:
				_enter(Air.FLOATING)
				_hover_time = 0.0
	var before := _height
	if _air == Air.RISING or _air == Air.FLOATING:
		_height = move_toward(_height, FLOAT_HEIGHT, FLOAT_HEIGHT / RISE_TIME * delta)
	else:
		_height = move_toward(_height, 0.0, FLOAT_HEIGHT / LAND_TIME * delta)
		if before > 0.0 and _height == 0.0:
			_ring(FloatRing.DUST)
	_hover_time += delta
	_apply_height()


func _enter(air: Air) -> void:
	_air = air
	_air_time = 0.0


func _apply_height() -> void:
	# Oben angekommen wippt sie sanft um einen Pixel.
	var bob := roundf(sin(_hover_time * 5.0)) if _air == Air.FLOATING else 0.0
	player.animated_sprite.offset.y = SPRITE_OFFSET_Y - roundf(_height) + bob
	# Der Schatten wird schwächer, je höher sie ist.
	_shadow.modulate.a = lerpf(SHADOW_ALPHA, SHADOW_ALPHA_HIGH, _height / FLOAT_HEIGHT)


func _ring(color: Color) -> void:
	var ring := FloatRing.new()
	ring.color = color
	ring.position = player.global_position.round()
	player.get_parent().add_child(ring)
