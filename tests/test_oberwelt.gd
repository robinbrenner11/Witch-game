extends TestCase

## Neue Oberwelt (Testszene nach Robins Karte): Lädt sie, und kommt man zu
## Fuß überall hin, wo die Karte einen Weg zeigt?

const SCENE := "res://scenes/world/test/oberwelt.tscn"
const STEP := 16
## So groß ist die Hexe an den Füßen (Player-Kollision 16×8).
const FEET := Vector2(16, 8)
## Hexe stößt an Welt (1) und Klippen (8).
const MASK := 9


func test_level_builds_scenery_near_camera() -> void:
	var level: Level = load(SCENE).instantiate()
	tree.root.add_child(level)
	await tree.process_frame
	check(level.pixel_rect().size == Vector2(2304, 2048), "Größe stimmt mit dem Bild überein")
	var camera := Camera2D.new()
	camera.position = Vector2(300, 300)
	level.add_child(camera)
	camera.make_current()
	await tree.process_frame
	await tree.process_frame
	var scatter: Scatter = level.get_node("Objects/Bewuchs")
	var near := scatter.get_child_count()
	check(near > 20, "Bäume rund um die Kamera stehen")
	check(near < scatter.data.positions.size() / 2, "weit entfernte Bäume sind nicht geladen")
	level.queue_free()
	await tree.process_frame


func test_every_path_is_walkable() -> void:
	var level: Level = load(SCENE).instantiate()
	var scatter: Scatter = level.get_node("Objects/Bewuchs")
	scatter.set_process(false)
	tree.root.add_child(level)
	# Für die Prüfung alles aufstellen, was im Weg stehen könnte.
	for i in scatter.data.positions.size():
		scatter.add_child(scatter._make(i))
	for i in 3:
		await tree.physics_frame
	var start: Vector2 = (level.get_node("ToShelter") as Exit).spawn_position()
	var reached := _flood(level, start)
	var targets := {
		"Brunnen": Vector2(1561, 830),
		"Gartentor": Vector2(1561, 985),
		"unter der Gartentreppe": Vector2(1561, 1130),
		"Brücke": Vector2(643, 325),
		"Waldweg im Westen": Vector2(250, 220),
		"Dorfweg im Osten": Vector2(2140, 1520),
		"Steg": Vector2(600, 1300),
		"Südufer": Vector2(1100, 1890),
		"Westtreppe unten": Vector2(70, 1530),
		"Weg über der Westtreppe": Vector2(50, 1260),
	}
	for place: String in targets:
		check(_near(reached, targets[place]), "erreichbar: " + place)
	check(not _near(reached, Vector2(1100, 1700)), "See ist nicht begehbar")
	check(not _near(reached, Vector2(1040, 1470)), "Insel ist ohne Mondsteg nicht erreichbar")
	level.queue_free()
	await tree.process_frame


func _flood(level: Level, start: Vector2) -> Dictionary[Vector2i, bool]:
	var space := level.get_world_2d().direct_space_state
	var shape := RectangleShape2D.new()
	shape.size = FEET
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = shape
	query.collision_mask = MASK
	var area := level.pixel_rect()
	var origin := Vector2i((start / STEP).round())
	var seen: Dictionary[Vector2i, bool] = {origin: true}
	var open: Array[Vector2i] = [origin]
	while not open.is_empty():
		var cell: Vector2i = open.pop_back()
		for offset: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			var next := cell + offset
			var at := Vector2(next * STEP)
			if seen.has(next) or not area.grow(-8.0).has_point(at):
				continue
			# Den Schritt in der Mitte und am Ziel prüfen, sonst springt die
			# Suche durch dünne Linien (Klippenkanten sind nur Striche).
			var free := true
			for t: float in [0.25, 0.5, 0.75, 1.0]:
				query.transform = Transform2D(0.0, at - Vector2(offset * STEP) * (1.0 - t) + Vector2(0, -4))
				if not space.intersect_shape(query, 1).is_empty():
					free = false
					break
			if free:
				seen[next] = true
				open.append(next)
	return seen


func _near(reached: Dictionary[Vector2i, bool], spot: Vector2) -> bool:
	var cell := Vector2i((spot / STEP).round())
	for x in range(-2, 3):
		for y in range(-2, 3):
			if reached.has(cell + Vector2i(x, y)):
				return true
	return false
