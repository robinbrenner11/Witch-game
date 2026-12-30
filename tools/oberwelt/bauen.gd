extends SceneTree

## Baut aus dem gemalten Gelände (maler.py, objekte.py, setzen.py) die Szene
## scenes/world/test/oberwelt.tscn. Aufruf im Projektordner:
##   godot --headless --script res://tools/oberwelt/bauen.gd
## Die Szene wird jedes Mal komplett neu erzeugt, Handarbeit darin geht verloren.

const SCENE := "res://scenes/world/test/oberwelt.tscn"
const SCATTER := "res://data/world/oberwelt_scatter.tres"
const DATA := "res://tools/oberwelt/daten/"
const ART := "res://assets/environment/world/"
const CHUNK := 256
const LIGHT := preload("res://assets/effects/lights/light_round_64.png")

var _root: Node2D


func _initialize() -> void:
	await process_frame
	_build()
	quit()


func _json(file: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(DATA + file))


func _add(parent: Node, node: Node, node_name: String) -> Node:
	node.name = node_name
	parent.add_child(node, true)
	node.owner = _root
	return node


func _build() -> void:
	var land: Dictionary = _json("gelaende.json")
	var things: Dictionary = _json("objekte.json")
	var size := Vector2(land["size"][0], land["size"][1])
	_root = Node2D.new()
	_root.name = "Oberwelt"
	_root.set_script(load("res://scripts/world/level.gd"))
	_root.set("safe_zone", true)
	_root.set("hud_margin_bottom", 64.0)
	_root.set("ambience", "world/night_ambience_loop")

	# Unsichtbare Boden-Kacheln: Schrittgeräusche, Beete, Kameragrenzen.
	var ground := TileMapLayer.new()
	var garden: Node = (load("res://scenes/world/garden.tscn") as PackedScene).instantiate()
	ground.tile_set = (garden.get_node("Ground") as TileMapLayer).tile_set
	garden.free()
	ground.visible = false
	_add(_root, ground, "Ground")

	# Gelände in Felder geschnitten: So beleuchtet Godot nur, was ein Licht trifft.
	var terrain := _add(_root, Node2D.new(), "Terrain") as Node2D
	terrain.z_index = -10
	var picture: Texture2D = load(ART + "oberwelt_boden.png")
	for x in range(0, int(size.x), CHUNK):
		for y in range(0, int(size.y), CHUNK):
			var part := Sprite2D.new()
			part.texture = picture
			part.centered = false
			part.region_enabled = true
			part.region_rect = Rect2(x, y, mini(CHUNK, int(size.x) - x), mini(CHUNK, int(size.y) - y))
			part.position = Vector2(x, y)
			_add(terrain, part, "Feld_%d_%d" % [x / CHUNK, y / CHUNK])

	var stream_info: Dictionary = _json("bach.json")
	var stream := AnimatedSprite2D.new()
	stream.set_script(load("res://scripts/world/overworld/stream_water.gd"))
	stream.position = Vector2(stream_info["p"][0], stream_info["p"][1])
	stream.z_index = -9
	stream.set("sheet", load(ART + "bach.png"))
	stream.set("sound_spot", Vector2(896, 950) - stream.position)
	_add(_root, stream, "Bach")
	var glints := Node2D.new()
	glints.set_script(load("res://scripts/world/overworld/water_glints.gd"))
	glints.z_index = -9
	var points := PackedVector3Array()
	for g: Array in _json("glitzern.json"):
		points.append(Vector3(g[0], g[1], g[2]))
	glints.set("glints", points)
	_add(_root, glints, "Glitzern")

	# Klippen, Wasser und Dickicht als Linien auf dem Klippen-Layer: Zauber
	# fliegen darüber, Hexe, Bewohner und Gegner bleiben stehen.
	_edges(_root, "Kanten", land["seg"])

	var objects := _add(_root, Node2D.new(), "Objects") as Node2D
	objects.y_sort_enabled = true
	_scatter(objects, things["objekte"])
	_buildings(objects, things["bauten"])
	_fence(objects)
	_plants(objects, things["pflanzen"])

	var flies := _add(_root, Node2D.new(), "Fireflies")
	var firefly: PackedScene = load("res://scenes/world/firefly.tscn")
	for spot: Array in things["gluehwuermchen"]:
		var fly: Node2D = firefly.instantiate()
		fly.position = Vector2(spot[0], spot[1])
		_add(flies, fly, "Firefly")
	_add(_root, (load("res://scenes/world/bat_flyer.tscn") as PackedScene).instantiate(), "BatFlyer")

	var tree: Node2D = objects.get_node("HollowTree")
	var leaves := Node2D.new()
	leaves.set_script(load("res://scripts/world/overworld/falling_leaves.gd"))
	leaves.position = tree.position
	leaves.z_index = 5
	_add(_root, leaves, "FallendeBlaetter")
	var mist := Node2D.new()
	mist.set_script(load("res://scripts/world/overworld/lake_mist.gd"))
	mist.z_index = -6
	var spots := PackedVector2Array()
	for spot: Array in things["nebel"]:
		spots.append(Vector2(spot[0], spot[1]))
	mist.set("spots", spots)
	_add(_root, mist, "Nebel")
	var door: Node2D = (load("res://scenes/world/exit.tscn") as PackedScene).instantiate()
	door.position = tree.position + Vector2(0, -2)
	door.set("target_scene", "res://scenes/world/shelter.tscn")
	door.set("target_exit", "ToGarden")
	door.set("size", Vector2(16, 8))
	door.set("spawn_offset", Vector2(0, 48))
	_add(_root, door, "ToShelter")

	var packed := PackedScene.new()
	packed.pack(_root)
	ResourceSaver.save(packed, SCENE)
	_root.free()
	var builder := WorldBuilder.new()
	builder.build("res://tools/world_builder/plans/oberwelt")
	print("\n".join(builder.report))
	_drop_unused_layers()


## Der World-Builder legt Wasser- und Klippen-Kacheln an, die hier gemalt sind.
func _drop_unused_layers() -> void:
	var root: Node = (load(SCENE) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_MAIN)
	for path in ["Water", "Cliffs", "Depth", "Objects/Generated"]:
		var node := root.get_node_or_null(path)
		if node:
			node.get_parent().remove_child(node)
			node.free()
	var packed := PackedScene.new()
	packed.pack(root)
	print("gespeichert: ", error_string(ResourceSaver.save(packed, SCENE)))
	root.free()


func _edges(parent: Node, node_name: String, numbers: Array) -> void:
	var body := StaticBody2D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	_add(parent, body, node_name)
	var shape := ConcavePolygonShape2D.new()
	var points := PackedVector2Array()
	for i in range(0, numbers.size(), 2):
		points.append(Vector2(numbers[i], numbers[i + 1]))
	shape.segments = points
	var node := CollisionShape2D.new()
	node.shape = shape
	_add(body, node, "Linien")


func _scatter(objects: Node2D, list: Array) -> void:
	var data := ScatterData.new()
	var index: Dictionary[String, int] = {}
	var scenes: Array[PackedScene] = []
	for entry: Dictionary in list:
		var position := Vector2(entry["p"][0], entry["p"][1])
		var path: String = entry["s"]
		if not "/decor/" in path:
			# Einzelstücke (Baumhaus, Kessel, Feuer) stehen direkt in der Szene.
			var node: Node2D = (load(path) as PackedScene).instantiate()
			node.position = position
			_add(objects, node, entry.get("name", path.get_file().get_basename().to_pascal_case()))
			continue
		if not index.has(path):
			index[path] = scenes.size()
			scenes.append(load(path))
		data.kinds.append(index[path])
		data.positions.append(position)
		data.flips.append(1 if entry.get("flip", false) else 0)
	data.scenes = scenes
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SCATTER.get_base_dir()))
	ResourceSaver.save(data, SCATTER)
	var node := Node2D.new()
	node.set_script(load("res://scripts/world/overworld/scatter.gd"))
	node.y_sort_enabled = true
	node.set("data", load(SCATTER))
	_add(objects, node, "Bewuchs")


func _buildings(objects: Node2D, info: Dictionary) -> void:
	for entry: Dictionary in info["tex"]:
		var holder := Node2D.new()
		if entry.get("schwimmt", false):
			holder.set_script(load("res://scripts/world/overworld/bobbing.gd"))
		holder.position = Vector2(entry["p"][0], entry["p"][1])
		if entry["z"] != null:
			holder.z_index = int(entry["z"])
		_add(objects, holder, str(entry["t"]).get_file().get_basename().to_pascal_case())
		var sprite := Sprite2D.new()
		sprite.texture = load(entry["t"])
		sprite.offset = Vector2(entry["o"][0], entry["o"][1])
		_add(holder, sprite, "Bild")
		if entry["g"] != "":
			var glow := Sprite2D.new()
			glow.texture = load(entry["g"])
			glow.offset = sprite.offset
			var material := CanvasItemMaterial.new()
			material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
			glow.material = material
			_add(holder, glow, "Leuchten")
		if entry.has("c"):
			_box(holder, Vector2(entry["c"][0], entry["c"][1]), 0.0)
		if entry.has("c2"):
			# Zwei Pfosten: Abstand von der Mitte, Breite.
			for side in [-1.0, 1.0]:
				_box(holder, Vector2(entry["c2"][1], 6), side * float(entry["c2"][0]))
	var lights := _add(_root, Node2D.new(), "Lichter")
	for l: Array in info["lichter"]:
		# Über den Pfad statt NightLight.new(): Ein --script kennt die Autoloads,
		# die NightLight braucht, beim Übersetzen noch nicht.
		var light := PointLight2D.new()
		light.set_script(load("res://scripts/systems/night_light.gd"))
		light.texture = LIGHT
		light.position = Vector2(l[0], l[1])
		light.texture_scale = float(l[2]) * 2.0 / LIGHT.get_width()
		light.set("base_energy", float(l[3]))
		light.color = Color(str(l[4]))
		light.set("flicker", 0.08)
		_add(lights, light, "Licht")


func _box(holder: Node2D, size: Vector2, x: float) -> void:
	var body := StaticBody2D.new()
	_add(holder, body, "Fuss")
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = size
	shape.shape = rect
	shape.position = Vector2(x, -size.y / 2.0)
	_add(body, shape, "Form")


## Jedes Zaunfeld ist ein eigenes Bild mit eigenem Fußpunkt, damit die Hexe
## davor und dahinter stehen kann, obwohl der Zaun im Bogen verläuft.
func _fence(objects: Node2D) -> void:
	var info: Dictionary = _json("zaun.json")
	var fence := _add(objects, Node2D.new(), "Zaun") as Node2D
	fence.y_sort_enabled = true
	for entry: Dictionary in info["felder"]:
		var part := Sprite2D.new()
		part.texture = load(ART + "zaun.png")
		part.centered = false
		part.region_enabled = true
		part.region_rect = Rect2(entry["r"][0], entry["r"][1], entry["r"][2], entry["r"][3])
		part.position = Vector2(entry["p"][0], entry["f"])
		part.offset = Vector2(0, entry["p"][1] - entry["f"])
		_add(fence, part, "Feld")
	_edges(fence, "Kanten", info["seg"])


func _plants(objects: Node2D, list: Array) -> void:
	var beds := _add(objects, Node2D.new(), "Pflanzen") as Node2D
	beds.y_sort_enabled = true
	for entry: Dictionary in list:
		var plant: PlantData = load("res://data/plants/%s.tres" % entry["a"])
		var sprite := Sprite2D.new()
		sprite.texture = plant.stages_texture
		sprite.hframes = plant.stage_count
		sprite.frame = int(entry["f"])
		sprite.offset.y = -(plant.stages_texture.get_height() / 2.0 - 11.0)
		sprite.position = Vector2(entry["p"][0], entry["p"][1])
		_add(beds, sprite, "Pflanze")
