extends TestCase

## Oberwelt nach Robins Karte: Lädt sie, und kommt man zu
## Fuß überall hin, wo die Karte einen Weg zeigt?

const SCENE := "res://scenes/world/overworld.tscn"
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
		"Hexenring": Vector2(1875, 1490),
		"vor der Hexenpforte": Vector2(2256, 550),
		"vor dem Höhlenspalt": Vector2(720, 990),
		"Mutter Moos am Haus": Vector2(627, 1860),
		"Mondwasser": Vector2(1185, 1880),
		"Weg in den Wald": Vector2(768, 1930),
	}
	for place: String in targets:
		check(_near(reached, targets[place]), "erreichbar: " + place)
	check(not _near(reached, Vector2(1100, 1700)), "See ist nicht begehbar")
	check(not _near(reached, Vector2(1040, 1470)), "Insel ist ohne Mondsteg nicht erreichbar")
	check(not _near(reached, Vector2(50, 1260)), "Sumpfweg ist hinter den Ranken gesperrt")
	# Alle Sperren auf: Mondsteg, Ranken, Pforte.
	for gate: Gate in level.find_children("*", "Gate", true, false):
		gate._shape.disabled = true
	for i in 3:
		await tree.physics_frame
	reached = _flood(level, start)
	check(_near(reached, Vector2(1000, 1545)), "Insel über den Mondsteg erreichbar")
	check(_near(reached, Vector2(50, 1260)), "Weg über der Westtreppe offen")
	level.queue_free()
	await tree.process_frame


## Nichts steht auf Weg, Treppe, Brücke, Steg oder Beet, und nichts steckt in
## etwas anderem. Die gesperrten Flächen kommen aus tools/oberwelt/setzen.py.
func test_scenery_keeps_paths_and_beds_free() -> void:
	var data: ScatterData = load("res://data/world/oberwelt_scatter.tres")
	var free := Image.load_from_file(ProjectSettings.globalize_path("res://tools/oberwelt/daten/freiflaechen.png"))
	check(free != null and free.get_width() == 1152, "Karte der freien Flächen ist da")
	var on_path: Array[String] = []
	var inside: Array[String] = []
	var solid: Array[Rect2] = []
	var names: Array[String] = []
	for i in data.positions.size():
		var kind := data.scenes[data.kinds[i]].resource_path.get_file().get_basename()
		if kind.begins_with("grass"):
			continue  # Einzige Ausnahme: Halme dürfen in den Weg hineinwachsen.
		var foot := _foot(data.scenes[data.kinds[i]], data.positions[i])
		if _covers(free, foot):
			on_path.append("%s %s" % [kind, data.positions[i]])
		for j in solid.size():
			if solid[j].intersects(foot):
				inside.append("%s in %s %s" % [kind, names[j], data.positions[i]])
		solid.append(foot)
		names.append(kind)
	check(on_path.is_empty(), "auf Weg, Treppe, Zaun oder Beet: %s" % [on_path.slice(0, 5)])
	check(inside.is_empty(), "stecken ineinander: %s" % [inside.slice(0, 5)])


# Standfläche: Kollision, sonst die sichtbare Breite der untersten Zeilen.
var _widths: Dictionary[String, Vector2] = {}


func _foot(scene: PackedScene, at: Vector2) -> Rect2:
	var path := scene.resource_path
	if not _widths.has(path):
		var decor: Decor = scene.instantiate()
		var size := decor.collision_size
		if size == Vector2.ZERO:
			var picture := decor.texture.get_image()
			if picture.is_compressed():
				picture.decompress()
			var frame := picture.get_width() / decor.frame_count
			var left := frame
			var right := 0
			for x in frame:
				for y in range(picture.get_height() - 7, picture.get_height()):
					if picture.get_pixel(x, y).a > 0.2:
						left = mini(left, x)
						right = maxi(right, x)
			size = Vector2(maxi(right - left, 4), 5)
		_widths[path] = size
		decor.free()
	var size := _widths[path]
	return Rect2(at - Vector2(size.x / 2.0, size.y), size)


func _covers(free: Image, foot: Rect2) -> bool:
	for x in range(int(foot.position.x / 2.0), int(foot.end.x / 2.0) + 1):
		for y in range(int(foot.position.y / 2.0), int(foot.end.y / 2.0)):
			if x >= 0 and y >= 0 and x < free.get_width() and y < free.get_height() and free.get_pixel(x, y).r > 0.4:
				return true
	return false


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


## Büsche rascheln, wenn die Hexe daran vorbeiläuft, aber nur einmal je Vorbeigehen.
func test_bushes_rustle_when_passed() -> void:
	var scatter := Scatter.new()
	var data := ScatterData.new()
	data.scenes = [load("res://scenes/world/decor/bush_1.tscn"), load("res://scenes/world/decor/rock_1.tscn")]
	data.kinds = [0, 1]
	data.positions = [Vector2(100, 100), Vector2(100, 104)]
	data.flips = [0, 0]
	scatter.data = data
	tree.root.add_child(scatter)
	scatter.set_process(false)
	var bush := scatter._make(0)
	var rock := scatter._make(1)
	scatter.add_child(bush)
	scatter.add_child(rock)
	scatter._loaded[Vector2i.ZERO] = [bush, rock]
	var walker := Node2D.new()
	walker.add_to_group("player")
	tree.root.add_child(walker)
	walker.position = Vector2(300, 100)
	scatter._rustle_near_player()
	check(scatter._touching.is_empty(), "weit weg raschelt nichts")
	walker.position = Vector2(112, 100)
	scatter._rustle_near_player()
	check(scatter._touching.has(bush), "Busch neben der Hexe raschelt")
	check(not scatter._touching.has(rock), "Steine rascheln nicht")
	walker.free()
	scatter.free()
	await tree.process_frame


## Auf genau den gemalten Beeten darf man Erde wecken, nirgends sonst, und die
## Liste im Garten-Autoload (für alte Spielstände) stimmt damit überein.
func test_beds_match_painted_soil() -> void:
	var level: Level = load(SCENE).instantiate()
	level.get_node("Objects/Bewuchs").set_process(false)
	tree.root.add_child(level)
	var soil: Dictionary[Vector2i, bool] = {}
	for area in Garden.SOIL:
		for x in range(area.position.x, area.end.x):
			for y in range(area.position.y, area.end.y):
				soil[Vector2i(x, y)] = true
	var wrong: Array[Vector2i] = []
	for cell in level.ground.get_used_cells():
		if level.allows_bed_at(cell) != soil.has(cell):
			wrong.append(cell)
	check(wrong.is_empty(), "Erde und Garden.SOIL passen zusammen: %s" % [wrong.slice(0, 6)])
	for bed: Node2D in level.get_node("Objects/FarmTiles").get_children():
		check(soil.has(Garden.cell_at(bed.position)), "Startbeet %s liegt auf Erde" % bed.name)
	# Sammelbares wächst auf freien Stellen, nicht im See oder in Bäumen.
	await tree.process_frame
	await tree.process_frame
	var wild := tree.get_nodes_in_group("wild")
	check(wild.size() >= 6, "Wildgras, Rinde und Mondkelch sind gewachsen: %d" % wild.size())
	for node: Node2D in wild:
		check(level.can_grow_at(node.position), "%s steht frei" % node.name)
	level.queue_free()
	await tree.process_frame


## Spielstand aus dem alten Garten: Beete und Pflanzen ziehen mit um, keine
## geht verloren, und ein zweites Laden verschiebt nichts mehr.
func test_old_garden_moves_in() -> void:
	var plants := []
	var beds := []
	for x in range(19, 24):
		for y in [8, 10]:
			beds.append({"x": x, "y": y})
	plants.append({"x": 19, "y": 8, "plant_id": "nightshade", "stage": 2})
	plants.append({"x": 23, "y": 10, "plant_id": "mandrake", "stage": 1})
	Garden.load_save_data({"plants": plants, "beds": beds, "beds_initialized": true})
	check_eq(Garden.bed_cells().size(), 10, "Alle zehn Beete sind da")
	check_eq(Garden.stage_at(Vector2i(39, 24)), 2, "Nachtschatten steht an der entsprechenden Stelle")
	check_eq(Garden.stage_at(Vector2i(43, 26)), 1, "Alraune steht an der entsprechenden Stelle")
	var again := Garden.get_save_data()
	Garden.load_save_data(again)
	check(Garden.has_plant(Vector2i(39, 24)) and Garden.bed_cells().size() == 10, "Neuer Spielstand bleibt, wo er ist")

	# Mehr Pflanzen als Platz: Der Rest kommt als Samen zurück.
	plants.clear()
	for x in range(18, 28):
		for y in range(6, 11):
			plants.append({"x": x, "y": y, "plant_id": "mandrake", "stage": 1})
	Inventory.reset()
	var before := Inventory.count("seed_mandrake")
	Garden.load_save_data({"plants": plants, "beds": [], "beds_initialized": true})
	Garden.return_left_over()
	var planted := Garden.bed_cells().size()
	check_eq(planted + Inventory.count("seed_mandrake") - before, 50, "Keine Pflanze geht verloren (%d gepflanzt)" % planted)
	Garden.reset()
	Inventory.reset()
