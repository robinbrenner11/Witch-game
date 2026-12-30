## Skilltree im Grimoire: Knoten, Zustände, Geschenke, Pfadwahl mit Rückfrage
## und die Bedienung des Buchs (Übersicht, Einträge, Pfeiltasten).
extends TestCase

var book: GrimoireBook


func before_each() -> void:
	SaveGame.new_game()
	Grimoire.find_book()


func _open(chapter_id: String) -> void:
	book = (load("res://scenes/ui/grimoire_book.tscn") as PackedScene).instantiate() as GrimoireBook
	tree.root.add_child(book)
	await tree.process_frame
	book.open(chapter_id)
	await _settle()


func _settle() -> void:
	await tree.process_frame
	await tree.process_frame


func _close() -> void:
	if book.visible:
		book.close()
	book.queue_free()
	await tree.process_frame


func _state(id: String, nodes: Array) -> int:
	for node: SkillTree.TreeNode in nodes:
		if node.id == id:
			return node.state
	return -1


## Alles aus den Daten taucht im Baum auf, und jede Grafik dafür gibt es.
func test_every_level_and_path_has_a_node_and_picture() -> void:
	for discipline: DisciplineData in DisciplineData.all().values():
		var nodes := SkillTree.build_nodes(discipline)
		for level in range(1, discipline.max_level):
			if discipline.reward_for_level(level) and not level in discipline.milestone_levels:
				check(_state("level/%d" % level, nodes) >= 0, "%s: Stufe %d ist im Baum" % [discipline.id, level])
		for path in PathData.all():
			if path.discipline_id == discipline.id:
				check(_state("path/" + path.id, nodes) >= 0, "%s ist im Baum" % path.id)
				for file in ["tree/path_%s", "tree/path_%s_big"]:
					check(BookStyle.graphic(file % path.id) != null, "Bild %s gibt es" % (file % path.id))
		check(BookStyle.graphic("tree/%s_levels" % discipline.id) != null, "Stufen-Bilder für %s" % discipline.id)
		# Wo es noch keine Pfade gibt, sitzt eine versiegelte Knospe statt einer Lücke.
		if not 10 in discipline.milestone_levels:
			check_eq(nodes.filter(func(n: SkillTree.TreeNode) -> bool: return n.state == SkillTree.State.SEALED).size(), 4,
					"%s: vier versiegelte Äste" % discipline.id)


func test_states_follow_progress() -> void:
	var data := DisciplineData.from_id("herbalism")
	Grimoire._xp["herbalism"] = data.xp_for_level(5)
	var nodes := SkillTree.build_nodes(data)
	check_eq(_state("level/1", nodes), SkillTree.State.REACHED, "Bonus auf Stufe 1 gilt")
	check_eq(_state("level/2", nodes), SkillTree.State.GIFT, "Geschenk auf Stufe 2 wartet")
	check_eq(_state("level/6", nodes), SkillTree.State.NEXT, "Stufe 6 kommt als Nächstes")
	check_eq(_state("level/7", nodes), SkillTree.State.LOCKED, "Stufe 7 ist noch zu")
	check_eq(_state("path/herbalism_wildheart", nodes), SkillTree.State.OPEN, "Pfad ist wählbar")
	check_eq(_state("path/herbalism_overgrowth", nodes), SkillTree.State.LOCKED, "Zweiter Pfad noch nicht")
	Grimoire.choose_path(PathData.from_id("herbalism_wildheart"))
	nodes = SkillTree.build_nodes(data)
	check_eq(_state("path/herbalism_wildheart", nodes), SkillTree.State.CHOSEN, "Gewählter Pfad blüht")
	check_eq(_state("path/herbalism_rootwise", nodes), SkillTree.State.WILTED, "Der andere verwelkt")
	check_eq(_state("path/herbalism_moonblood", nodes), SkillTree.State.WILTED, "und alles, was aus ihm wüchse")


## Die Ranke wächst mit jeder Stufe weiter nach oben.
func test_vine_grows() -> void:
	var last := INF
	for step in 21:
		var top := SkillTree.grown_to(step * 0.5)
		check(top < last, "Bei Stufe %.1f höher als davor" % (step * 0.5))
		last = top


func test_choice_needs_confirmation() -> void:
	Grimoire._xp["herbalism"] = DisciplineData.from_id("herbalism").xp_for_level(5)
	await _open("herbalism")
	var spread := book._current_spread() as SpreadDiscipline
	var node := spread._tree.find("path/herbalism_wildheart")
	spread._tree.select(node)
	spread.activate()
	check_eq(Grimoire.chosen_path("herbalism", 5), "", "Ein Klick wählt noch nichts")
	check(spread.cancel(), "Esc nimmt erst die Rückfrage zurück")
	spread.activate()
	spread.activate()
	check_eq(Grimoire.chosen_path("herbalism", 5), "herbalism_wildheart", "Erst der zweite Klick wählt")
	await _settle()
	check(spread._tree._bloom_node != null, "Danach blüht der Knoten auf")
	await _close()


func test_gift_is_taken_with_one_click() -> void:
	Grimoire._xp["herbalism"] = DisciplineData.from_id("herbalism").xp_for_level(2)
	await _open("herbalism")
	var spread := book._current_spread() as SpreadDiscipline
	check_eq(spread._tree.selected.id, "level/2", "Die Seite geht beim wartenden Geschenk auf")
	var reward := DisciplineData.from_id("herbalism").reward_for_level(2)
	var before := Inventory.count(reward.target_id)
	spread.activate()
	check_eq(Inventory.count(reward.target_id), before + reward.value, "Geschenk ist in der Tasche")
	check(not Grimoire.is_reward_claimable("herbalism", 2), "und nicht noch einmal abholbar")
	await _close()


## Übersicht, dann nur entdeckte Einträge, das Lesezeichen führt zurück.
func test_entries_have_their_own_pages() -> void:
	Grimoire.report("plant", {"id": "mandrake"})
	Grimoire.report("plant", {"id": "blood_rose"})
	await _open("herbarium")
	var spread := book._current_spread() as SpreadHerbarium
	check_eq(spread.current, -1, "Kapitel beginnt mit der Übersicht")
	book._flip(1)
	await _settle()
	check_eq((spread.entries()[spread.current] as EntryData).id, "mandrake", "Erster entdeckter Eintrag")
	book._flip(1)
	await _settle()
	check_eq((spread.entries()[spread.current] as EntryData).id, "blood_rose", "Unentdecktes wird übersprungen")
	book.go_to("herbarium")
	await _settle()
	check_eq(spread.current, -1, "Lesezeichen führt zur Übersicht")
	book.show_item_entry("crop_blood_rose")
	await _settle()
	check_eq((spread.entries()[spread.current] as EntryData).id, "blood_rose", "Aus dem Rezept direkt zum Eintrag")
	await _close()


func test_arrow_keys_move_the_selection() -> void:
	Grimoire.report("plant", {"id": "mandrake"})
	await _open("herbarium")
	var spread := book._current_spread() as SpreadHerbarium
	check_eq(spread.focus, 0, "Auswahl beginnt beim ersten Eintrag")
	book._arrow(Vector2.RIGHT)
	check_eq(spread.focus, 1, "Pfeil rechts")
	book._arrow(Vector2.DOWN)
	check(spread.focus > 5, "Pfeil runter geht in die nächste Gruppe")
	check(not spread.activate(), "Unentdecktes lässt sich nicht aufschlagen")
	await _close()


## Zu jedem Eintrag gibt es eine gemalte Tafel.
func test_every_entry_has_a_plate() -> void:
	for entry in EntryData.all():
		check(BookStyle.graphic("plates/" + entry.id) != null, "Tafel für %s" % entry.id)
	for recipe in RecipeData.all():
		check(BookStyle.graphic("plates/" + recipe.result_item_id) != null, "Tafel für %s" % recipe.result_item_id)
	for npc in SpreadPeople.people():
		check(BookStyle.graphic("plates/" + npc.id) != null, "Tafel für %s" % npc.id)


## Das Buch nennt Pfade "noch schlafend", die nichts bewirken. Sobald ein
## System so einen Wert abfragt, muss der Hinweis weg, und umgekehrt.
func test_dormant_paths_are_labelled_honestly() -> void:
	var code := _all_scripts("res://scripts/")
	for path in PathData.all():
		for effect in path.effects:
			var used := code.contains('get_stat("%s")' % effect.target_id) or code.contains('roll_stat("%s")' % effect.target_id)
			check_eq(effect.target_id in SpreadDiscipline.DORMANT_STATS, not used, "%s (%s): Hinweis stimmt mit dem Code überein" % [path.id, effect.target_id])


func _all_scripts(folder: String) -> String:
	var text := ""
	for file in DirAccess.get_files_at(folder):
		if file.ends_with(".gd"):
			text += FileAccess.get_file_as_string(folder + file)
	for sub in DirAccess.get_directories_at(folder):
		text += _all_scripts(folder + sub + "/")
	return text
