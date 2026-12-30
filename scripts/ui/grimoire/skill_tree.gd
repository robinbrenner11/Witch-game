class_name SkillTree
extends Control

## Der gewachsene Baum einer Disziplin auf der linken Buchseite: eine Ranke mit
## den Stufen als Knoten. Auf Stufe 5 gabelt sie sich in zwei Hexenpfade, auf
## Stufe 10 jeder davon noch einmal. Die Ranke wächst mit der Erfahrung, der
## nicht gewählte Ast verwelkt, die gewählte Knospe blüht auf.
##
## Was es gibt und was es bringt, steht in DisciplineData und PathData; dieser
## Node zeigt es nur und meldet, was ausgewählt wird (chosen/activated).
## Grafiken: assets/ui/grimoire/tree/, aus docs/art/baumstil/baum_export.py.

signal focus_changed(node: TreeNode)
signal activated(node: TreeNode)

enum State { LOCKED, NEXT, REACHED, GIFT, OPEN, CHOSEN, WILTED, SEALED }

const DIR := "tree/"
## Leitfarbe je Disziplin, auch für Balken und Übersicht.
const TONES: Dictionary[String, Color] = {
	"herbalism": Color("#35954C"), "brewing": Color("#D06C1C"),
	"wildcraft": Color("#2C9C9C"), "warding": Color("#5C68D0"), "bonding": Color("#D04A64"),
}
# Linke obere Ecke jedes Rankenstücks (RE in baum_export.py).
const PIECES: Dictionary[String, Vector2] = {
	"trunk": Vector2(92, 70), "side_a": Vector2(44, 162), "side_b": Vector2(140, 162),
	"top_a1": Vector2(28, 72), "top_a2": Vector2(52, 66), "top_b1": Vector2(196, 66), "top_b2": Vector2(218, 72),
}
const SIDE_AT: Dictionary[String, Vector2] = {"a": Vector2(66, 178), "b": Vector2(246, 178)}
const TOP_AT: Dictionary[String, Array] = {
	"a": [Vector2(42, 96), Vector2(98, 84)], "b": [Vector2(214, 84), Vector2(270, 96)],
}
const TRUNK_X := 156.0
const FIRST_Y := 300.0
const STEP_Y := 25.0
const ROOT_Y := 328.0
const LEVEL_CELL := 48.0
const PATH_CELL := 64.0
# Spalte im Bild je Zustand.
const LEVEL_COLUMNS := {State.LOCKED: 0, State.NEXT: 1, State.REACHED: 2, State.GIFT: 3}
const PATH_COLUMNS := {State.LOCKED: 0, State.OPEN: 1, State.CHOSEN: 2, State.WILTED: 3}
const BLOOM_FRAMES := 4
const BLOOM_TIME := 0.5
const SPARKS := 26


class TreeNode:
	var id := ""
	var level := 0
	var path: PathData
	var at := Vector2.ZERO
	var radius := 11.0
	var state := State.LOCKED
	# "a" links, "b" rechts, "" am Stamm.
	var side := ""


var discipline: DisciplineData
var nodes: Array[TreeNode] = []
# Per Klick oder Tastatur gewählt; Überfahren zeigt nur vorübergehend anderes.
var selected: TreeNode

var _hovered: TreeNode
var _textures: Dictionary[String, Texture2D] = {}
var _time := 0.0
var _bloom_node: TreeNode
var _bloom_time := 0.0
# Je Funke: Ort, Geschwindigkeit, Restzeit.
var _sparks: Array[Dictionary] = []


func _init(for_discipline: DisciplineData) -> void:
	discipline = for_discipline
	nodes = build_nodes(discipline)
	size = Vector2(312, 340)
	mouse_exited.connect(func() -> void: _hover(null))


# --- Aufbau -------------------------------------------------------------------------

static func level_position(level: int) -> Vector2:
	var swing := 0.0
	if level != 5:
		swing = (11.0 if level % 2 else -11.0) * (1.0 if level < 5 else 0.8)
	return Vector2(TRUNK_X + swing, FIRST_Y - (level - 1) * STEP_Y)


## Alle Knoten mit Ort und Zustand: Stufen am Stamm, Pfade an den Ästen.
static func build_nodes(discipline: DisciplineData) -> Array[TreeNode]:
	var result: Array[TreeNode] = []
	var id := discipline.id
	var reached := Grimoire.level(id)
	for level in range(1, discipline.max_level):
		if level in discipline.milestone_levels or discipline.reward_for_level(level) == null:
			continue
		var node := TreeNode.new()
		node.id = "level/%d" % level
		node.level = level
		node.at = level_position(level)
		if Grimoire.is_reward_claimable(id, level):
			node.state = State.GIFT
		elif level <= reached:
			node.state = State.REACHED
		elif level == reached + 1:
			node.state = State.NEXT
		result.append(node)
	var first := PathData.options(id, 5, "")
	var chosen := Grimoire.chosen_path(id, 5)
	for i in mini(first.size(), 2):
		var side := "a" if i == 0 else "b"
		var node := _path_node(first[i], side, SIDE_AT[side], 15.0)
		node.state = _path_state(first[i], chosen, false)
		result.append(node)
		var later: Array[PathData] = []
		if 10 in discipline.milestone_levels:
			later = PathData.options(id, 10, first[i].id)
		for k in 2:
			var top: TreeNode
			if k < later.size():
				top = _path_node(later[k], side, TOP_AT[side][k], 14.0)
				top.state = _path_state(later[k], Grimoire.chosen_path(id, 10), node.state == State.WILTED)
			else:
				# Ast, für den es noch keine Pfade gibt.
				top = TreeNode.new()
				top.id = "sealed/%s%d" % [side, k]
				top.level = 10
				top.side = side
				top.at = TOP_AT[side][k]
				top.radius = 14.0
				top.state = State.SEALED
			result.append(top)
	return result


static func _path_node(path: PathData, side: String, at: Vector2, radius: float) -> TreeNode:
	var node := TreeNode.new()
	node.id = "path/" + path.id
	node.level = path.level
	node.path = path
	node.side = side
	node.at = at
	node.radius = radius
	return node


static func _path_state(path: PathData, chosen: String, parent_wilted: bool) -> State:
	if chosen == path.id:
		return State.CHOSEN
	if chosen != "" or parent_wilted:
		return State.WILTED
	return State.OPEN if Grimoire.can_choose(path) else State.LOCKED


func find(id: String) -> TreeNode:
	for node in nodes:
		if node.id == id:
			return node
	return null


## Womit die Seite aufgeht: erst was wartet (Geschenk, Wahl), sonst das Nächste.
func most_relevant() -> TreeNode:
	for wanted: State in [State.GIFT, State.OPEN, State.NEXT, State.CHOSEN]:
		for node in nodes:
			if node.state == wanted:
				return node
	return nodes[0] if not nodes.is_empty() else null


# --- Auswahl ------------------------------------------------------------------------

func focused() -> TreeNode:
	return _hovered if _hovered else selected


func select(node: TreeNode) -> void:
	selected = node
	queue_redraw()
	focus_changed.emit(focused())


func move(direction: Vector2) -> void:
	if selected == null:
		return
	var points: Array[Vector2] = []
	for node in nodes:
		points.append(node.at)
	var next := GrimoireSpread.nearest_in(selected.at, points, direction)
	if next >= 0:
		Sfx.play("ui/hover")
		_hovered = null
		select(nodes[next])


func _hover(node: TreeNode) -> void:
	if node == _hovered:
		return
	_hovered = node
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if node else Control.CURSOR_ARROW
	queue_redraw()
	focus_changed.emit(focused())


func _node_at(at: Vector2) -> TreeNode:
	for node in nodes:
		if node.at.distance_to(at) <= node.radius + 3.0:
			return node
	return null


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_hover(_node_at(event.position))
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var node := _node_at(event.position)
		if node:
			# Geschenke nimmt schon der erste Klick, alles andere wird gewählt.
			if node.state == State.GIFT:
				activated.emit(node)
			else:
				Sfx.play("ui/click")
				select(node)
			accept_event()


# --- Aufblühen ----------------------------------------------------------------------

## Nach einer Wahl oder einem Geschenk: Blütenblätter gehen auf, Funken fliegen.
func celebrate(id: String) -> void:
	_bloom_node = find(id)
	if _bloom_node == null:
		return
	_bloom_time = 0.0
	var is_path := _bloom_node.path != null
	for i in SPARKS if is_path else SPARKS / 2:
		var angle := randf() * TAU
		_sparks.append({
			"at": _bloom_node.at + Vector2.from_angle(angle) * _bloom_node.radius,
			"speed": Vector2.from_angle(angle) * randf_range(18.0, 60.0 if is_path else 40.0) + Vector2(0, -14),
			"life": randf_range(0.4, 0.95),
			"gold": randf() < 0.6,
		})
	# Beim Geschenk klingt es schon in Grimoire.claim_reward().
	if is_path:
		Sfx.play("garden/grow_magic")


func _process(delta: float) -> void:
	_time += delta
	if _bloom_node:
		_bloom_time += delta
		if _bloom_time > 2.0:
			_bloom_node = null
	for spark in _sparks:
		spark["life"] -= delta
		spark["speed"] = (spark["speed"] as Vector2) * (1.0 - 1.8 * delta) + Vector2(0, 46) * delta
		spark["at"] = (spark["at"] as Vector2) + spark["speed"] * delta
	_sparks = _sparks.filter(func(s: Dictionary) -> bool: return s["life"] > 0.0)
	queue_redraw()


# --- Zeichnen -----------------------------------------------------------------------

func _texture(file: String) -> Texture2D:
	if not _textures.has(file):
		_textures[file] = BookStyle.graphic(DIR + file)
	return _textures[file]


func _draw() -> void:
	var level := Grimoire.level(discipline.id)
	# Verwelktes zuerst, damit der lebende Teil davor liegt.
	for wilted: bool in [true, false]:
		for side: String in ["a", "b"]:
			_draw_side(side, level, wilted)
	_draw_trunk(level)
	var font := BookStyle.TEXT_FONT
	for node in nodes:
		_draw_node(node)
		if node.path == null and node.state != State.SEALED:
			_draw_number(font, node)
	_draw_fork(level)
	# Beschriftung der Pfade zuletzt, sie darf über Blättern liegen.
	for node in nodes:
		if node.path and node.level == 5:
			_draw_name(font, node)
	_draw_focus()
	for spark in _sparks:
		var width := 2.0 if spark["life"] > 0.35 else 1.0
		draw_rect(Rect2((spark["at"] as Vector2).round(), Vector2(width, width)),
				Color("#F4CC78") if spark["gold"] else Color("#F08CC0"))


func _draw_side(side: String, level: int, wilted_pass: bool) -> void:
	var main: TreeNode
	var tops: Array[TreeNode] = []
	for node in nodes:
		if node.side == side:
			if node.level == 5:
				main = node
			else:
				tops.append(node)
	if main == null:
		return
	var wilted := main.state == State.WILTED
	for i in tops.size():
		var top := tops[i]
		var look := "sketch"
		if top.state == State.WILTED or wilted:
			look = "wilted"
		elif top.state in [State.OPEN, State.CHOSEN]:
			look = discipline.id
		if (look == "wilted") == wilted_pass:
			_draw_piece("top_%s%d" % [side, i + 1], look)
	if wilted == wilted_pass:
		_draw_piece("side_" + side, "wilted" if wilted else (discipline.id if level >= 5 else "sketch"))


func _draw_piece(piece: String, look: String) -> void:
	var texture := _texture("%s_%s" % [piece, look])
	if texture == null:
		texture = _texture("%s_herbalism" % piece)
	draw_texture(texture, PIECES[piece])


## Vorgezeichnet ist der ganze Stamm; gewachsen nur so weit wie die Erfahrung.
func _draw_trunk(level: int) -> void:
	_draw_piece("trunk", "sketch")
	var texture := _texture("trunk_" + discipline.id)
	if texture == null:
		texture = _texture("trunk_herbalism")
	var top := grown_to(float(level) + progress())
	var from := maxf(top - PIECES["trunk"].y, 0.0)
	var width := float(texture.get_width())
	var height := texture.get_height() - from
	draw_texture_rect_region(texture, Rect2(PIECES["trunk"] + Vector2(0, from), Vector2(width, height)),
			Rect2(0, from, width, height))


## Anteil der Erfahrung bis zur nächsten Stufe.
func progress() -> float:
	var level := Grimoire.level(discipline.id)
	if level >= discipline.max_level:
		return 0.0
	var from := discipline.xp_for_level(level)
	return clampf(float(Grimoire.xp(discipline.id) - from) / maxf(discipline.xp_for_level(level + 1) - from, 1), 0.0, 1.0)


## Bis zu welcher Höhe die Ranke bei dieser Stufe (mit Nachkomma) reicht.
static func grown_to(level: float) -> float:
	if level < 1.0:
		return lerpf(ROOT_Y - 6.0, FIRST_Y, level)
	return FIRST_Y - (level - 1.0) * STEP_Y


func _draw_node(node: TreeNode) -> void:
	if node.state == State.SEALED:
		_draw_cell(_texture("sealed"), node.at, LEVEL_CELL, Vector2.ZERO)
		return
	if node == _bloom_node and _bloom_time < BLOOM_TIME and node.path:
		var frame := mini(int(_bloom_time / BLOOM_TIME * BLOOM_FRAMES), BLOOM_FRAMES - 1)
		_draw_cell(_path_texture(node.path), node.at, PATH_CELL, Vector2(PATH_COLUMNS[State.OPEN], 0))
		_draw_cell(_texture("bloom"), node.at, PATH_CELL, Vector2(frame, 0))
		return
	if node.path:
		_draw_cell(_path_texture(node.path), node.at, PATH_CELL, Vector2(PATH_COLUMNS[node.state], 0))
	else:
		_draw_cell(_texture(discipline.id + "_levels"), node.at, LEVEL_CELL,
				Vector2(LEVEL_COLUMNS[node.state], node.level - 1 if node.level < 5 else node.level - 2))
	if node.state in [State.GIFT, State.OPEN]:
		_draw_twinkle(node)


func _path_texture(path: PathData) -> Texture2D:
	return _texture("path_" + path.id)


## cell = Spalte und Reihe im Bild.
func _draw_cell(texture: Texture2D, at: Vector2, cell_size: float, cell: Vector2) -> void:
	if texture:
		draw_texture_rect_region(texture, Rect2((at - Vector2.ONE * cell_size / 2.0).round(), Vector2.ONE * cell_size),
				Rect2(cell * cell_size, Vector2.ONE * cell_size))


## Ein Funkeln wandert um das, was auf die Spielerin wartet.
func _draw_twinkle(node: TreeNode) -> void:
	for i in 3:
		var phase := fmod(_time * 0.8 + i / 3.0, 1.0)
		var at := (node.at + Vector2.from_angle(i * 2.4 + floorf(_time * 0.8 + i / 3.0) * 1.7) * (node.radius + 6.0)).round()
		var reach := 2.0 if phase > 0.3 and phase < 0.6 else 1.0
		if phase < 0.85:
			draw_rect(Rect2(at - Vector2(reach, 0), Vector2(reach * 2 + 1, 1)), BookStyle.GOLD)
			draw_rect(Rect2(at - Vector2(0, reach), Vector2(1, reach * 2 + 1)), BookStyle.GOLD)
			draw_rect(Rect2(at, Vector2.ONE), Color("#FFF2CC"))


func _draw_number(font: Font, node: TreeNode) -> void:
	var text := str(node.level)
	var gap := 19.0 if node.state in [State.NEXT, State.GIFT] else 15.0
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	var x := node.at.x + gap if node.at.x > TRUNK_X else node.at.x - gap - width
	var done := node.state in [State.REACHED, State.GIFT]
	draw_string(font, Vector2(roundf(x), node.at.y + 5), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16,
			BookStyle.INK_NUMBER if done else BookStyle.INK_FAINT)


## Der Knoten der Gabelung am Stamm, mit der 5 darin.
func _draw_fork(level: int) -> void:
	var at := level_position(5)
	var open := level >= 5
	draw_texture_rect_region(_texture("fork"), Rect2(at - Vector2(10, 10), Vector2(20, 20)), Rect2(20 if open else 0, 0, 20, 20))
	var font := BookStyle.TEXT_FONT
	var width := font.get_string_size("5", HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	draw_string(font, Vector2(roundf(at.x - width / 2.0), at.y + 5), "5", HORIZONTAL_ALIGNMENT_LEFT, -1, 16,
			Color("#F0C870") if open else BookStyle.INK_FAINT)


## Name unter dem Pfad, innerhalb der Seite.
func _draw_name(font: Font, node: TreeNode) -> void:
	var text := tr(node.path.title_key)
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	# Nicht über den Stamm und nicht über den Seitenrand.
	var x := node.at.x - width / 2.0
	if node.side == "a":
		x = maxf(minf(x, 140.0 - width), 26.0)
	else:
		x = minf(maxf(x, 176.0), 296.0 - width)
	var color := BookStyle.INK
	if node.state == State.CHOSEN:
		color = BookStyle.INK_PLAYER
	elif node.state != State.OPEN:
		color = BookStyle.INK_FAINT
	draw_string(font, Vector2(roundf(x), node.at.y + (30 if node.state == State.LOCKED else 38)), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, color)


func _draw_focus() -> void:
	var node := focused()
	if node == null:
		return
	var radius := node.radius + (12.0 if node.state in [State.CHOSEN, State.OPEN] else 9.0 if node.state in [State.NEXT, State.GIFT] else 5.0)
	draw_circle(node.at, radius, BookStyle.MAGENTA, false, 1.0, false)
