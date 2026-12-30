class_name Player
extends CharacterBody2D

## Kommt, wenn eine Aktion (Ausgießen, Ernten, Trinken, Schnippen) zu Ende
## gespielt ist. Wer auf das Ende warten will, nutzt await action_finished.
signal action_finished(action: String)
## Kommt, wenn sie zu schweben beginnt oder wieder landet (für den Klang).
signal float_changed(floating: bool)

# Pixel pro Sekunde. Mit @export lässt sich der Wert im Inspector anpassen,
# ohne das Script zu öffnen.
@export var speed: float = 80.0
# Mit Shift schwebt sie per Magie so viel schneller über den Boden.
@export var float_speed_factor: float = 2.5
# Wie weit vor den Füßen nach etwas gesucht wird, womit man interagieren kann.
@export var interaction_distance: float = 16.0

# Anlaufen und Abbremsen in Pixeln pro Sekunde². Auf vollem Tempo ist sie nach
# etwa 0,07 Sekunden: spürbar weich, aber ohne Verzögerung beim Lenken.
const ACCELERATION := 1150.0
const BRAKING := 1500.0
# Bleibt sie an einer Ecke oder einem Stamm hängen, rutscht sie bis zu so viele
# Pixel seitlich daran vorbei.
const CORNER_REACH := 9
# Wie viele Pixel Umweg ein Ziel genau hinter ihr wert wäre (mal zwei).
const LOOK_WEIGHT := 22.0

# Blickrichtung, immer eine der vier Hauptrichtungen. Kampf und Ausgießen
# benutzen sie als Schlüssel. Die acht Ansichten beim Laufen kennt nur
# WitchView (look); wer facing setzt, dreht auch die Ansicht.
var facing := Vector2.DOWN:
	set(value):
		facing = value
		if view:
			view.look = value
# Welche Samen die Hexe gerade "in der Hand" hat und per E pflanzt. Ergibt
# sich aus dem gewählten Hotbar-Platz; null, wenn dort keine Samen liegen.
var selected_seed: PlantData:
	get:
		var item := ItemData.from_id(Inventory.selected_item_id())
		return item.plant() if item else null

# Digitalis gezogen (Combat setzt das). Dann schaut die Hexe zur Maus statt
# in Laufrichtung, Shift ist ein Dash statt Schweben, E ruht.
var combat_mode := false
# Dash: feste Geschwindigkeit für kurze Zeit, die das Laufen ersetzt.
var _dash_velocity := Vector2.ZERO
var _dash_time := 0.0
# Läuft gerade eine Aktion, steht hier ihr Name ("pour", "harvest" …), sonst "".
var _action := ""
var _floating := false
# Bremsen auf das Lauftempo, je Quelle ein Faktor (z. B. "windup" beim
# Ausholen, "thorns" im Dornennebel). Alle werden multipliziert; so stören
# sich verschiedene Effekte nicht gegenseitig beim Zurücksetzen.
var _speed_modifiers: Dictionary = {}

@onready var body_shape: CollisionShape2D = $CollisionShape2D
@onready var interaction_area: Area2D = $InteractionArea
@onready var animated_sprite: AnimatedSprite2D = $AnimatedSprite2D
@onready var camera: Camera2D = $Camera2D
@onready var float_sparkles: CPUParticles2D = $FloatSparkles
@onready var pour_magic: PourMagic = $PourMagic

## Ansichten, Abheben und Landen (eigener Node, damit player.gd klein bleibt).
var view: WitchView


func _ready() -> void:
	# Damit z. B. das Pausemenü die Hexe findet, ohne ihren Pfad zu kennen.
	add_to_group("player")
	animated_sprite.animation_finished.connect(_on_animation_finished)
	view = WitchView.new()
	view.name = "WitchView"
	add_child(view)
	# Die Geräusche der Hexe (Schritte, Schweben, Aktionen) in einem eigenen
	# Node, damit player.gd klein bleibt. Er wird hier im Code angehängt statt
	# in player.tscn, weil er nichts zum Einstellen im Editor hat.
	add_child(PlayerSounds.new())
	# Die Sonne brennt ab 6 Uhr draußen (eigener Node aus demselben Grund).
	add_child(SunExposure.new())
	# Treffer und Heilen sichtbar machen (Aufblitzen, Wackeln, Funken).
	add_child(VitalsFeedback.new())
	add_child(ProgressFeedback.new())
	add_child(LongShadow.new())
	# Trank-Schnellzugriff im Kampf (Q, R). Braucht Combat und Vitals, die als
	# Kinder aus player.tscn hier schon bereit sind.
	var potions := CombatPotions.new()
	# Fester Name, damit die Kampfleiste ihn findet.
	potions.name = "CombatPotions"
	add_child(potions)
	# Fortsetzen: Leben, Hexenkraft und Trankwirkungen wie beim Speichern.
	load_save_data(SaveGame.take_player_data())


## Zustand der Hexe für den Spielstand (SaveGame sammelt ihn ein).
func get_save_data() -> Dictionary:
	return {
		"vitals": ($Vitals as Vitals).get_save_data(),
		"effects": ($PotionEffects as PotionEffects).get_save_data(),
	}


func load_save_data(data: Dictionary) -> void:
	var vitals: Variant = data.get("vitals", {})
	if vitals is Dictionary:
		($Vitals as Vitals).load_save_data(vitals)
	var effects: Variant = data.get("effects", {})
	if effects is Dictionary:
		($PotionEffects as PotionEffects).load_save_data(effects)


func _physics_process(delta: float) -> void:
	# Während einer Aktion steht sie still. Die Aktionen sind kurz, deshalb
	# lohnt sich kein Abbrechen per Laufen.
	if is_busy():
		velocity = Vector2.ZERO
		return
	if _dash_time > 0.0:
		_dash_time -= delta
		velocity = _dash_velocity
		move_and_slide()
		if _dash_time <= 0.0:
			velocity = velocity.limit_length(speed * speed_factor())
		return
	# get_vector liefert die Richtung schon normalisiert, damit die Hexe
	# diagonal nicht schneller läuft als gerade.
	var direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var floating := Input.is_action_pressed("float") and direction != Vector2.ZERO and not combat_mode
	var top_speed := speed * (float_speed_factor if floating else 1.0) * speed_factor()
	_accelerate(direction * top_speed, delta)
	var before := position
	# move_and_slide rechnet delta selbst ein und berücksichtigt Kollisionen.
	move_and_slide()
	if direction != Vector2.ZERO:
		if position.distance_to(before) < top_speed * delta * 0.2:
			_slip_past_corner(direction, top_speed * delta)
		elif get_slide_collision_count() == 0:
			_keep_diagonal_smooth()

	# Beim Stehenbleiben die letzte Richtung behalten. Im Kampf bestimmt das
	# Zielen die Blickrichtung (Combat ruft face_towards auf).
	if direction != Vector2.ZERO and not combat_mode:
		face_towards(view.steady_direction(direction, delta))
	view.update(delta, floating)
	_update_float(floating)


# Zügig auf Tempo kommen und zügig stehen. Beim Umdrehen fällt das alte Tempo
# sofort weg, sonst rutscht sie noch ein Stück in die falsche Richtung.
func _accelerate(target: Vector2, delta: float) -> void:
	if target != Vector2.ZERO and velocity.dot(target) < 0.0:
		velocity = Vector2.ZERO
	var rate := ACCELERATION if target.length() >= velocity.length() else BRAKING
	velocity = velocity.move_toward(target, rate * maxf(1.0, target.length() / speed) * delta)


# Läuft sie gerade gegen eine Ecke oder einen Baumstamm, wird sie seitlich
# daran vorbeigeschoben, wenn dort in Reichweite frei ist. An einer langen
# Wand ist nirgends frei, dort bleibt sie stehen.
func _slip_past_corner(direction: Vector2, step: float) -> void:
	if direction.x != 0.0 and direction.y != 0.0:
		return
	var side := direction.orthogonal()
	for reach in range(2, CORNER_REACH + 1):
		for sign: float in [1.0, -1.0]:
			var offset := side * sign * reach
			if not test_move(global_transform, offset) and not test_move(global_transform.translated(offset), direction * 3.0):
				move_and_collide(side * sign * minf(reach, step))
				return


# Schräg springen die beiden Achsen sonst zu verschiedenen Zeiten auf den
# nächsten Pixel, und das Bild zittert treppenförmig. Hier bekommen beide
# denselben Pixelbruchteil (verschiebt höchstens einmal um einen halben Pixel).
func _keep_diagonal_smooth() -> void:
	if absf(absf(velocity.x) - absf(velocity.y)) > 0.5 or is_zero_approx(velocity.x):
		return
	var ahead_x := fposmod(position.x * signf(velocity.x), 1.0)
	var ahead_y := fposmod(position.y * signf(velocity.y), 1.0)
	position.y += (fposmod(ahead_x - ahead_y + 0.5, 1.0) - 0.5) * signf(velocity.y)


## Schaut in diese Richtung: facing in die nächste der vier Hauptrichtungen, die
## Ansicht in die nächste der acht. Im Kampf zählen nur die vier, weil Stab und
## Sichel feste Plätze an der Hand haben.
func face_towards(direction: Vector2) -> void:
	var look := facing if combat_mode else view.to_eight(direction)
	facing = _to_four_directions(direction)
	view.look = facing if combat_mode else look
	interaction_area.position = body_shape.position + view.look.normalized() * interaction_distance


## Setzt eine Tempo-Bremse (1.0 oder remove_speed_modifier = keine).
func set_speed_modifier(source: String, factor: float) -> void:
	_speed_modifiers[source] = factor


func remove_speed_modifier(source: String) -> void:
	_speed_modifiers.erase(source)


func speed_factor() -> float:
	var factor := 1.0
	for value: float in _speed_modifiers.values():
		factor *= value
	return factor


## Ein kurzer Stoß in eine Richtung (Ausweichen im Kampf).
func start_dash(dash_velocity: Vector2, seconds: float) -> void:
	_dash_velocity = dash_velocity
	_dash_time = seconds


## Spielt eine Aktion einmal in Blickrichtung ab, z. B. "pour" oder "harvest".
## Danach geht es von selbst zurück zu idle (siehe _on_animation_finished).
func play_action(action: String) -> void:
	_action = action
	velocity = Vector2.ZERO
	view.ground()
	_update_float(false)
	animated_sprite.flip_h = facing == Vector2.LEFT
	animated_sprite.play(action + "_" + _direction_name())


## Wartet, bis die laufende Aktion bei diesem Frame (ab 0) angekommen ist,
## z. B. beim Stoß des Ausgießens. Endet die Aktion vorher, geht es sofort weiter.
func wait_for_action_frame(frame: int) -> void:
	while is_busy() and animated_sprite.frame < frame:
		await animated_sprite.frame_changed


## Steht gerade eine Aktion an? Dann wird nicht gelaufen und nichts Neues begonnen.
func is_busy() -> bool:
	return _action != ""


## Darf sie gerade etwas tun? Nicht beim Schlafen oder Ortswechsel
## (Steuerung aus) und nicht mitten in einer Aktion.
func can_act() -> bool:
	return is_physics_processing() and not is_busy()


## Schaltet Laufen und Interagieren ab, z. B. während sie schläft (später
## auch bei Dialogen oder offenen Fenstern).
func set_controls_enabled(enabled: bool) -> void:
	set_physics_process(enabled)
	set_process_unhandled_input(enabled)
	# Nicht in der Luft hängen bleiben, wenn z. B. mitten im Schweben ein
	# Ortswechsel beginnt.
	velocity = Vector2.ZERO
	view.ground()
	_update_float(false)
	if enabled:
		# Sonst zeigt sie bis zum ersten Tastendruck noch die alte Animation.
		view.update(0.0, false)


# Name der Blickrichtung für Aktionen, z. B. "harvest_side". Für links gibt es
# kein eigenes Sheet, die Seitenansicht wird gespiegelt.
func _direction_name() -> String:
	if facing == Vector2.UP:
		return "up"
	if facing == Vector2.DOWN:
		return "down"
	return "side"


# Nur die Aktionen laufen ohne Loop, also endet hier immer eine Aktion.
func _on_animation_finished() -> void:
	var finished := _action
	_action = ""
	view.update(0.0, false)
	action_finished.emit(finished)


## Funken unter dem Saum, solange sie schwebt (Magenta = Magie). Das Abheben
## selbst zeigt WitchView.
func _update_float(floating: bool) -> void:
	float_sparkles.emitting = floating
	if floating != _floating:
		_floating = floating
		float_changed.emit(floating)


# _unhandled_input bekommt nur Eingaben, die nicht schon z. B. von der UI
# abgefangen wurden – so interagiert die Hexe später nicht "durch" eine
# offene Dialogbox hindurch.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and not is_busy() and not combat_mode:
		var target := find_closest_interactable()
		if target:
			target.interact(self)
			# Dieselbe E-Taste soll nicht gleich ein eben geöffnetes Fenster
			# wieder schließen.
			get_viewport().set_input_as_handled()


## Womit E gerade etwas täte. Bei mehreren Zielen in Reichweite gewinnt das,
## was sie ansieht: Jedes Ziel zählt weiter weg, je mehr es neben ihrem Blick
## liegt. Steht sie mitten darauf (Beet), zählt nur die Nähe.
func find_closest_interactable() -> Interactable:
	var best: Interactable = null
	var best_score := INF
	var feet := body_shape.global_position
	var look := view.look.normalized()
	for area in interaction_area.get_overlapping_areas():
		var target := area as Interactable
		if target == null:
			continue
		var rect := InteractionHint.target_rect(target)
		var nearest := feet.clamp(rect.position, rect.end)
		var to_target := rect.get_center() - feet
		var aside := 0.0
		if to_target.length() > 6.0:
			aside = (1.0 - look.dot(to_target.normalized())) * LOOK_WEIGHT
		var score := feet.distance_to(nearest) + interaction_area.global_position.distance_to(rect.get_center()) * 0.5 + aside
		if score < best_score:
			best = target
			best_score = score
	return best


# Diagonal zählt die stärkere Achse; bei exakt diagonal gewinnt hoch/runter.
func _to_four_directions(direction: Vector2) -> Vector2:
	if absf(direction.x) > absf(direction.y):
		return Vector2(signf(direction.x), 0)
	return Vector2(0, signf(direction.y))
