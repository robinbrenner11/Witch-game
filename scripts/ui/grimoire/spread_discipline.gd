class_name SpreadDiscipline
extends GrimoireSpread

## Disziplin (Kräuterkunde, Braukunst …): links der Skilltree, rechts die
## Einzelheiten zu dem, was gerade gewählt oder überfahren ist. Geschenke holt
## man hier ab; Werte und Rezepte gelten sofort. Eine Pfadwahl braucht einen
## zweiten Klick. Am Lesepult lassen sich Pfade wechseln.
## Design: docs/design/grimoire.md, Abschnitte 3 und 4.

## Werte, die ein Pfad verspricht, die aber noch kein System im Spiel abfragt.
## Das Buch sagt das ehrlich dazu (tests/test_skill_tree.gd prüft die Liste).
const DORMANT_STATS: Array[String] = ["potency", "quality_bonus", "rare_variants", "pathfinder"]
## Wirkt bisher nur zum Teil: Text-Schlüssel mit der Einschränkung.
const PARTIAL_STATS: Dictionary[String, String] = {"lingering": "BOOK_PATH_PARTIAL_LINGERING"}
const BIG_CELL := 92.0

var discipline: DisciplineData

var _tree: SkillTree
var _right: Control
# Bleibt über einen Neuaufbau hinweg gewählt.
var _selected_id := ""
# Pfad, bei dem "Wählen" einmal geklickt wurde und auf Bestätigung wartet.
var _confirming := ""
# Was nach dem Neuaufbau aufblühen soll.
var _celebrate := ""


func _init(owner_book: GrimoireBook, for_chapter: ChapterData) -> void:
	super(owner_book, for_chapter)
	discipline = DisciplineData.from_id(chapter.id)


static func seen_key(discipline_id: String, level: int) -> String:
	return "level/%s/%d" % [discipline_id, level]


func has_new() -> bool:
	if Grimoire.claimable_count(discipline.id) > 0:
		return true
	for milestone in discipline.milestone_levels:
		if Grimoire.is_choice_pending(discipline.id, milestone):
			return true
	var level := Grimoire.level(discipline.id)
	return level > 0 and not Grimoire.is_seen(seen_key(discipline.id, level))


func on_close() -> void:
	_confirming = ""


func move_selection(direction: Vector2) -> bool:
	_confirming = ""
	_tree.move(direction)
	return true


func activate() -> bool:
	return _activate(_tree.selected)


func cancel() -> bool:
	if _confirming == "":
		return false
	_confirming = ""
	_show_details(_tree.focused())
	return true


func build(left: Control, right: Control) -> void:
	_right = right
	var level := Grimoire.level(discipline.id)
	_build_header(left, level)
	_tree = SkillTree.new(discipline)
	place(left, _tree, Vector2.ZERO)
	var start := _tree.find(_selected_id)
	_tree.selected = start if start else _tree.most_relevant()
	_tree.focus_changed.connect(_on_focus_changed)
	_tree.activated.connect(_activate)
	_show_details(_tree.selected)
	if _celebrate != "":
		_tree.celebrate(_celebrate)
		_celebrate = ""
	if level > 0:
		Grimoire.mark_seen(seen_key(discipline.id, level))


func _build_header(page: Control, level: int) -> void:
	var mastered := level >= discipline.max_level
	add_header(page, BookStyle.title(chapter.title_key, BookStyle.INK_VESPERA_TITLE),
			[BookStyle.title(tr("BOOK_LEVEL") % level, BookStyle.INK)])
	var row := HBoxContainer.new()
	row.custom_minimum_size.x = text_width
	if mastered:
		# Mittig: links und rechts stehen schon die obersten Knospen.
		var done := BookStyle.label("BOOK_MASTERED", BookStyle.INK_PLAYER, text_width)
		done.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		row.add_child(done)
	else:
		var xp := Grimoire.xp(discipline.id)
		var bar := BookStyle.progress_bar(_tree_progress(level, xp), 150, SkillTree.TONES.get(discipline.id, BookStyle.GOLD))
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(bar)
		row.add_child(_spacer())
		row.add_child(BookStyle.label("%d / %d" % [xp, discipline.xp_for_level(level + 1)], BookStyle.INK_FAINT))
	page.add_child(row)


func _tree_progress(level: int, xp: int) -> float:
	var from := discipline.xp_for_level(level)
	return float(xp - from) / maxf(discipline.xp_for_level(level + 1) - from, 1)


func _on_focus_changed(node: SkillTree.TreeNode) -> void:
	if _tree.selected and _tree.selected.id != _selected_id:
		_selected_id = _tree.selected.id
		_confirming = ""
	_show_details(node)


## Klick oder E: Geschenk nehmen, Pfad wählen (mit Rückfrage).
func _activate(node: SkillTree.TreeNode) -> bool:
	if node == null:
		return false
	_selected_id = node.id
	match node.state:
		SkillTree.State.GIFT:
			_claim(node.level)
			return true
		SkillTree.State.OPEN:
			if _confirming == node.path.id:
				_confirming = ""
				_celebrate = node.id
				Grimoire.choose_path(node.path)
			else:
				Sfx.play("ui/click")
				_confirming = node.path.id
				_show_details(node)
			return true
	return false


func _claim(level: int) -> void:
	_celebrate = "level/%d" % level
	if not Grimoire.claim_reward(discipline.id, level):
		# Tasche voll: Grimoire hat es schon gemeldet, es gibt nichts zu feiern.
		_celebrate = ""


# --- Rechte Seite -------------------------------------------------------------------

func _show_details(node: SkillTree.TreeNode) -> void:
	if not is_instance_valid(_right):
		return
	for child in _right.get_children():
		_right.remove_child(child)
		child.queue_free()
	if node == null:
		return
	if node.state == SkillTree.State.SEALED:
		_level_header("BOOK_BRANCH_SEALED", node.level)
		_right.add_child(BookStyle.label("BOOK_BRANCH_SEALED_TEXT", BookStyle.INK_FAINT, text_width))
	elif node.path:
		_path_details(node)
	else:
		_level_details(node)
	_add_overview(node)


func _level_header(title: String, level: int) -> void:
	add_header(_right, BookStyle.title(title, BookStyle.INK_VESPERA_TITLE),
			[BookStyle.title(tr("BOOK_LEVEL") % level, BookStyle.INK_NUMBER)])


func _level_details(node: SkillTree.TreeNode) -> void:
	var titles := {
		SkillTree.State.GIFT: "BOOK_GIFT_WAITS", SkillTree.State.NEXT: "BOOK_NODE_NEXT",
		SkillTree.State.REACHED: "BOOK_NODE_REACHED", SkillTree.State.LOCKED: "BOOK_NODE_LOCKED",
	}
	_level_header(titles[node.state], node.level)
	var reward := discipline.reward_for_level(node.level)
	_right.add_child(_reward_row(node, BookStyle.INK))
	if node.state == SkillTree.State.GIFT:
		_right.add_child(_claim_button(node.level))
	elif node.state == SkillTree.State.REACHED:
		_right.add_child(BookStyle.label("BOOK_TAKEN" if reward.type == RewardData.Type.ITEM else "BOOK_WORKS_ALWAYS", BookStyle.INK_FAINT, text_width))
	else:
		var missing := discipline.xp_for_level(node.level) - Grimoire.xp(discipline.id)
		_right.add_child(BookStyle.label(tr("BOOK_XP_LEFT") % missing, BookStyle.INK_FAINT, text_width))


## Der Knoten noch einmal und daneben, was er bringt.
func _reward_row(node: SkillTree.TreeNode, color: Color) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 2)
	var texture := BookStyle.graphic("tree/%s_levels" % discipline.id)
	if texture:
		var cell := SkillTree.LEVEL_CELL
		row.add_child(_cell(texture, Rect2(SkillTree.LEVEL_COLUMNS[node.state] * cell,
				(node.level - 1 if node.level < 5 else node.level - 2) * cell, cell, cell)))
	var text := BookStyle.label(reward_text(discipline.reward_for_level(node.level)), color, text_width - 50)
	text.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(text)
	return row


func _cell(texture: Texture2D, region: Rect2) -> TextureRect:
	var atlas := AtlasTexture.new()
	atlas.atlas = texture
	atlas.region = region
	var rect := TextureRect.new()
	rect.texture = atlas
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return rect


func _claim_button(level: int) -> Button:
	var take := BookStyle.button("BOOK_CLAIM")
	take.size_flags_horizontal = Control.SIZE_SHRINK_END
	take.pressed.connect(_claim.bind(level))
	return take


func _path_details(node: SkillTree.TreeNode) -> void:
	var path := node.path
	var open := node.state == SkillTree.State.OPEN
	_level_header("BOOK_PATH_CHOOSE_TITLE" if open else "BOOK_PATH_ONE", path.level)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var texture := BookStyle.graphic("tree/path_%s_big" % path.id)
	if texture:
		# Beim Überlegen schon aufgeblüht: So sähe es aus, wenn man wählt.
		var column: int = 2 if _confirming == path.id else SkillTree.PATH_COLUMNS[node.state]
		row.add_child(_cell(texture, Rect2(column * BIG_CELL, 0, BIG_CELL, BIG_CELL)))
	var names := VBoxContainer.new()
	names.add_theme_constant_override("separation", 0)
	names.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var name_width := text_width - BIG_CELL - 6
	names.add_child(BookStyle.label(path.title_key, BookStyle.INK_FAINT if node.state == SkillTree.State.WILTED else BookStyle.INK_PLAYER, name_width))
	var parent := PathData.from_id(path.requires_path_id)
	if parent:
		names.add_child(BookStyle.label(tr("BOOK_PATH_GROWS_FROM") % tr(parent.title_key), BookStyle.INK_FAINT, name_width))
	elif node.state == SkillTree.State.CHOSEN:
		names.add_child(BookStyle.label("BOOK_PATH_CHOSEN", BookStyle.INK_FAINT, name_width))
	row.add_child(names)
	_right.add_child(row)
	_right.add_child(BookStyle.label(path.description_key, BookStyle.INK, text_width))
	_add_honesty(path)
	_path_state_text(node)
	if open:
		_right.add_child(_choose_row(path))
	elif node.state == SkillTree.State.CHOSEN and book.opened_at_lectern:
		_right.add_child(_respec_button(path))


func _is_dormant(path: PathData) -> bool:
	return path.effects.any(func(e: RewardData) -> bool: return e.target_id in DORMANT_STATS or PARTIAL_STATS.has(e.target_id))


## Ehrlich sagen, wenn ein Pfad (noch) nichts oder nur teilweise etwas tut.
func _add_honesty(path: PathData) -> void:
	for effect in path.effects:
		var key := ""
		if effect.target_id in DORMANT_STATS:
			key = "BOOK_PATH_DORMANT"
		elif PARTIAL_STATS.has(effect.target_id):
			key = PARTIAL_STATS[effect.target_id]
		if key != "":
			_right.add_child(BookStyle.margin_note(key, text_width))


func _path_state_text(node: SkillTree.TreeNode) -> void:
	var path := node.path
	match node.state:
		SkillTree.State.OPEN, SkillTree.State.LOCKED:
			var rivals: PackedStringArray = []
			for other in PathData.options(path.discipline_id, path.level, path.requires_path_id):
				if other.id != path.id:
					rivals.append(tr(other.title_key))
			if not rivals.is_empty():
				_right.add_child(BookStyle.label(tr("BOOK_PATH_EXCLUDES") % ", ".join(rivals), BookStyle.INK_FAINT, text_width))
			if node.state == SkillTree.State.LOCKED:
				var parent := PathData.from_id(path.requires_path_id)
				var left := path.level - Grimoire.level(discipline.id)
				if left > 0:
					_right.add_child(BookStyle.label(tr("BOOK_LEVELS_LEFT") % left if left > 1 else "BOOK_LEVEL_LEFT", BookStyle.INK_FAINT, text_width))
				elif parent:
					_right.add_child(BookStyle.label(tr("BOOK_PATH_NEEDS") % tr(parent.title_key), BookStyle.INK_FAINT, text_width))
		SkillTree.State.WILTED:
			var chosen := PathData.from_id(Grimoire.chosen_path(path.discipline_id, path.level))
			if chosen == null:
				chosen = PathData.from_id(Grimoire.chosen_path(path.discipline_id, 5))
			_right.add_child(BookStyle.label(tr("BOOK_PATH_WILTED") % tr(chosen.title_key), BookStyle.INK_FAINT, text_width))
			_right.add_child(BookStyle.label("BOOK_PATH_RESPEC_HINT", BookStyle.INK_FAINT, text_width))


func _choose_row(path: PathData) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var sure := _confirming == path.id
	var choose := BookStyle.button("BOOK_PATH_CONFIRM" if sure else "BOOK_PATH_CHOOSE")
	choose.pressed.connect(func() -> void: _activate(_tree.find("path/" + path.id)))
	row.add_child(choose)
	if sure:
		var back := BookStyle.text_button("BOOK_PATH_BACK", BookStyle.INK_FAINT)
		back.pressed.connect(cancel)
		row.add_child(back)
	return row


## Am Lesepult: einen gewählten Pfad gegen seltene Items zurücksetzen.
func _respec_button(path: PathData) -> Control:
	var cost: Array[String] = []
	for item_id: String in path.respec_cost:
		cost.append("%d× %s" % [path.respec_cost[item_id], Inventory.display_name_for(item_id)])
	var box := VBoxContainer.new()
	box.add_child(BookStyle.label(tr("BOOK_PATH_CHANGE_COST") % ", ".join(cost), BookStyle.INK, text_width))
	var change := BookStyle.button("BOOK_PATH_CHANGE_BUTTON")
	change.disabled = not Grimoire.can_respec(discipline.id, path.level)
	change.pressed.connect(func() -> void: Grimoire.respec(discipline.id, path.level))
	box.add_child(change)
	return box


## Darunter immer: was noch wartet und was als Nächstes kommt. So sieht man
## auch beim Stöbern sofort, wo man steht.
func _add_overview(shown: SkillTree.TreeNode) -> void:
	# Bei einem Pfad ist die Seite meist schon voll genug.
	if shown.path:
		var lines := BookStyle.TEXT_FONT.get_multiline_string_size(tr(shown.path.description_key), HORIZONTAL_ALIGNMENT_LEFT, text_width, 16).y / 14.0
		if shown.state != SkillTree.State.LOCKED or _is_dormant(shown.path) or lines > 2.5:
			return
	var rows := 0
	for node in _tree.nodes:
		var gift := node.state == SkillTree.State.GIFT
		if node == shown or node.path or not (gift or node.state == SkillTree.State.NEXT) or rows >= (1 if shown.path else 2):
			continue
		rows += 1
		_right.add_child(BookStyle.rule(text_width))
		var head := HBoxContainer.new()
		head.custom_minimum_size.x = text_width
		head.add_child(BookStyle.title("BOOK_GIFT_WAITS" if gift else "BOOK_NODE_NEXT", BookStyle.INK_VESPERA_TITLE))
		head.add_child(_spacer())
		head.add_child(BookStyle.title(tr("BOOK_LEVEL") % node.level, BookStyle.INK_NUMBER))
		_right.add_child(head)
		_right.add_child(_reward_row(node, BookStyle.INK))
	if shown.path == null and rows < 2:
		_right.add_child(BookStyle.rule(text_width))
		_right.add_child(BookStyle.label(tr("BOOK_GROWS_BY") % _sources_text(), BookStyle.INK_FAINT, text_width))


## "Pflanzen · Ernten", aus den Aktionen, die Erfahrung bringen.
func _sources_text() -> String:
	var names: Array[String] = []
	for action: String in discipline.xp_small:
		names.append(tr("ACTION_" + action.to_upper()))
	for action: String in discipline.xp_first:
		var action_name := tr("ACTION_" + action.to_upper())
		if not names.has(action_name):
			names.append(action_name)
	return " · ".join(names)


## Was eine Belohnung bringt, kurz in einer Zeile.
static func reward_text(reward: RewardData) -> String:
	if reward == null:
		return ""
	match reward.type:
		RewardData.Type.ITEM:
			return TranslationServer.translate("REWARD_ITEM") % [reward.value, Inventory.display_name_for(reward.target_id)]
		RewardData.Type.RECIPE:
			return TranslationServer.translate("REWARD_RECIPE") % Inventory.display_name_for(reward.target_id)
		RewardData.Type.STAT:
			return TranslationServer.translate("STAT_" + reward.target_id.to_upper()) % reward.value
		RewardData.Type.XP:
			return TranslationServer.translate("REWARD_XP") % [reward.value,
					TranslationServer.translate("CHAPTER_" + reward.target_id.to_upper())]
	return ""


## Häkchen für Erledigtes.
class Check:
	extends Control

	func _ready() -> void:
		custom_minimum_size = Vector2(9, 16)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		BookStyle.draw_check(self, Vector2(1, 6), BookStyle.INK_NUMBER)
		BookStyle.draw_check(self, Vector2(1, 7), BookStyle.INK_NUMBER)
