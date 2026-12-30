extends TestCase

## Bedienung: Fenster verhalten sich gleich, E nimmt das angeschaute Ziel,
## und die Tastenanzeige sagt, was Q und R gerade tun.


func before_each() -> void:
	SaveGame.new_game()


func after_each() -> void:
	tree.paused = false


func _press(node: Node, action: String) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = true
	node._unhandled_input(event)


func _main() -> Node:
	var main: Node = load("res://scenes/main.tscn").instantiate()
	tree.root.add_child(main)
	for i in 3:
		await tree.process_frame
	return main


func test_windows_open_and_close_alike() -> void:
	var main := await _main()
	var bag := main.get_node("UI/InventoryWindow") as Control
	var chest := main.get_node("UI/ChestWindow") as ChestWindow
	var brew := main.get_node("UI/BrewWindow") as BrewWindow
	_press(bag, "inventory")
	check(bag.visible and tree.paused, "Tab öffnet die Tasche")
	_press(bag, "inventory")
	check(not bag.visible and not tree.paused, "Tab schließt die Tasche")
	for window: Control in [chest, brew]:
		for action in ["interact", "ui_cancel", "inventory"]:
			window.call("open")
			check(window.visible, "%s ist offen" % window.name)
			_press(window, action)
			check(not window.visible and not tree.paused, "%s schließt mit %s" % [window.name, action])
	main.queue_free()
	await tree.process_frame


func test_double_click_moves_between_hotbar_and_bag() -> void:
	var before := Inventory.count("seed_mandrake")
	check(Inventory.transfer_hotbar(0), "Stapel wandert in die Tasche")
	check_eq(Inventory.item_in_slot(0), "", "Hotbar-Platz ist frei")
	check_eq(Inventory.item_in_slot(Inventory.HOTBAR_SIZE), "seed_mandrake", "liegt auf dem ersten Taschenplatz")
	check(Inventory.transfer_hotbar(Inventory.HOTBAR_SIZE), "und wieder zurück")
	check_eq(Inventory.item_in_slot(0), "seed_mandrake", "wieder in der Hotbar")
	check_eq(Inventory.count("seed_mandrake"), before, "nichts verloren")


func test_item_tip_shows_name_and_use() -> void:
	var main := await _main()
	Inventory.add("potion_mending", 2)
	var tip := main.get_node("UI/ItemTip") as ItemTip
	var bag := main.get_node("UI/InventoryWindow") as Control
	_press(bag, "inventory")
	var grid := main.get_node("UI/Hotbar/Panel/Slots")
	for slot: InventorySlot in grid.get_children():
		var item_id := Inventory.item_in_slot(slot.slot_index)
		ItemTip.show_for(slot, item_id)
		check_eq(tip.visible, item_id != "", "Tafel nur bei belegtem Platz")
		if item_id != "":
			check(ItemTip.use_text(ItemData.from_id(item_id)) != "", "sagt, wofür es gut ist: " + item_id)
			await tree.process_frame
			check(tip.get_viewport_rect().encloses(tip.get_global_rect()), "Tafel liegt im Bild: " + item_id)
	_press(bag, "ui_cancel")
	await tree.process_frame
	check(not tip.visible, "geht mit dem Fenster zu")
	main.queue_free()
	await tree.process_frame


func test_looked_at_target_wins() -> void:
	var player: Player = load("res://scenes/player/player.tscn").instantiate()
	tree.root.add_child(player)
	var ahead := _target(Vector2(0, 22))
	var beside := _target(Vector2(18, 6))
	player.face_towards(Vector2.DOWN)
	for i in 3:
		await tree.physics_frame
	check(player.find_closest_interactable() == ahead, "schaut nach unten: das Ziel unten")
	player.face_towards(Vector2.RIGHT)
	for i in 3:
		await tree.physics_frame
	check(player.find_closest_interactable() == beside, "schaut nach rechts: das Ziel rechts")
	ahead.free()
	beside.free()
	player.queue_free()
	await tree.process_frame


func test_key_legend_follows_situation() -> void:
	var main := await _main()
	var player := tree.get_first_node_in_group("player") as Player
	Inventory.add("potion_mending", 1)
	Inventory.add("potion_ember_bomb", 1)
	for slot in Inventory.HOTBAR_SIZE:
		if Inventory.item_in_slot(slot) == "potion_mending":
			Inventory.selected_slot = slot
	check(_texts(player).has(tr_key("KEYS_DRINK")), "Trank in der Hand: Q trinkt")
	Inventory.selected_slot = 0
	check(not _texts(player).has(tr_key("KEYS_DRINK")), "Samen in der Hand: kein Trinken")
	player.combat_mode = true
	var potions := player.get_node("CombatPotions") as CombatPotions
	potions.selected_id = "potion_ember_bomb"
	check(_texts(player).has(tr_key("KEYS_THROW")), "im Kampf: Q wirft die Glutbombe")
	check(_texts(player).has(tr_key("KEYS_NEXT_POTION")), "im Kampf: R wechselt den Trank")
	check(not _texts(player).has(tr_key("KEYS_WAKE")), "im Kampf weckt R keine Erde")
	potions.selected_id = "potion_mending"
	check(_texts(player).has(tr_key("KEYS_DRINK")), "im Kampf: Q trinkt den Heiltrank")
	main.queue_free()
	await tree.process_frame


func _texts(player: Player) -> Array:
	return ActionKeys.rows_for(player).map(func(row: Dictionary) -> String: return row["text"])


func tr_key(key: String) -> String:
	return TranslationServer.translate(key)


func _target(at: Vector2) -> Interactable:
	var target := Interactable.new()
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(16, 16)
	shape.shape = rect
	target.add_child(shape)
	target.position = at
	tree.root.add_child(target)
	return target
