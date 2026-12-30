extends Control

## Inventar-Fenster (Tab): zeigt die Plätze 9–24 direkt über der Hotbar. Die
## Hotbar bleibt sichtbar und ist die unterste Reihe; Items lassen sich
## zwischen allen Plätzen ziehen, ein Doppelklick schiebt den Stapel zwischen
## Hotbar und Tasche. Zum Item unter der Maus zeigt ItemTip Namen und Nutzen.
##
## Solange das Fenster offen ist, ist das Spiel pausiert: Zeit, Hexe und
## Pflanzen stehen. Das Fenster selbst läuft weiter (process_mode = Always).


func _ready() -> void:
	hide()
	add_to_group("inventory_window")


func _unhandled_input(event: InputEvent) -> void:
	# Ist schon ein anderes Fenster offen (Spiel pausiert), nicht öffnen.
	if not visible and get_tree().paused:
		return
	if event.is_action_pressed("inventory") or (visible and event.is_action_pressed("ui_cancel")):
		_set_open(not visible)
		get_viewport().set_input_as_handled()


func _set_open(open: bool) -> void:
	Sfx.play("ui/open" if open else "ui/close")
	visible = open
	# Pausiert alle Nodes, deren process_mode nicht "Always" ist.
	get_tree().paused = open


## Doppelklick auf einen Platz (siehe InventorySlot): zwischen Hotbar und Tasche.
func quick_move(slot: int) -> void:
	if not visible or Inventory.item_in_slot(slot) == "":
		return
	if Inventory.transfer_hotbar(slot):
		Sfx.play("ui/item_drop")
	else:
		Sfx.play("ui/denied")
