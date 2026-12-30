class_name PotionEffects
extends Node2D

## Getrunkene Tränke und ihre Wirkung auf die Hexe. Eigener Node unter dem
## Player, damit player.gd klein bleibt. Q oder Rechtsklick trinkt das Item
## in der Hand, falls es ein Trank zum Trinken ist (ItemData.use = DRINK).
##
## Alle Wirkungen halten bis zum Ende der Nacht, also bis zum nächsten
## Tageswechsel (Schlafen oder 18 Uhr).

# Wo das Irrlicht relativ zu den Füßen der Hexe schwebt: oben links neben dem Kopf.
const WISP_OFFSET := Vector2(-14, -46)
# Wie schnell es hinterherkommt (höher = enger an der Hexe).
const WISP_FOLLOW := 3.0
const ENDLESS_NIGHT_FACTOR := 1.5
# So viel Hexenkraft gibt jeder getrunkene Trank zurück.
const POTION_POWER := 5.0

var _time := 0.0
var _wisp_position := Vector2.ZERO
# Dämmertrank: Befallene Wesen bemerken die Hexe später (BlightBeetle).
var _dusk := false
var _wisp_attack: WispAttack

# Das Irrlicht ist "top_level": Es bewegt sich nicht automatisch mit der Hexe,
# sondern fliegt ihr in _process mit etwas Verzögerung hinterher.
@onready var wisp: Node2D = $Wisp
@onready var moonlight: NightLight = $Moonlight


func _ready() -> void:
	DayCycle.day_passed.connect(_on_day_passed)
	# Im Kampf schießt das Irrlicht von selbst mit (WispAttack).
	_wisp_attack = WispAttack.new()
	wisp.add_child(_wisp_attack)
	_end_all()


func _unhandled_input(event: InputEvent) -> void:
	# Beim Schlafen oder Ortswechsel ist die Steuerung aus.
	var player := get_parent() as Player
	# Im Kampf gelten andere Tasten (game_design.md, Abschnitt 7): Rechtsklick
	# ist der starke Angriff, Q der Trank-Schnellzugriff (CombatPotions).
	if player.combat_mode:
		return
	if event.is_action_pressed("use_item") and player.can_act():
		_drink_selected()


func _process(delta: float) -> void:
	if not wisp.visible:
		return
	_time += delta
	var target := global_position + WISP_OFFSET + Vector2(0, sin(_time * 2.5) * 3.0)
	# Nähert sich dem Ziel jeden Frame ein Stück: weiches Hinterherschweben,
	# unabhängig von der Bildrate.
	_wisp_position = _wisp_position.lerp(target, 1.0 - exp(-delta * WISP_FOLLOW))
	wisp.global_position = _wisp_position.round()


func _drink_selected() -> void:
	var item := ItemData.from_id(Inventory.selected_item_id())
	if item == null:
		return
	if item.use != ItemData.Use.DRINK:
		_say_why_not(item)
		return
	# Sofort aus dem Inventar, damit derselbe Trank nicht doppelt getrunken wird.
	Inventory.remove(item.id)
	var player := get_parent() as Player
	player.play_action("drink")
	# Die Wirkung setzt ein, wenn sie das Fläschchen absetzt (Frame 4).
	await player.wait_for_action_frame(3)
	# Jeder Trank gibt etwas Hexenkraft zurück (game_design.md, Magie).
	var vitals: Vitals = $"../Vitals"
	vitals.restore_power(POTION_POWER)
	# Heilen ist nur eine Zahl in den Item-Daten (Heiltrank).
	if item.heal > 0:
		vitals.heal(item.heal)
		Messages.post(tr("MSG_HEALED"))
	# Jede Trinkwirkung ist eigenes Verhalten, deshalb hier im Code statt
	# als Zahlen in den Item-Daten.
	match item.id:
		"potion_will_o_wisp", "potion_will_o_wisp_bright":
			_wisp_position = global_position + WISP_OFFSET
			wisp.show()
			# Ein Sumpfirrlicht bleibt stark, bis die Nacht endet.
			_wisp_attack.strong = _wisp_attack.strong or item.id == "potion_will_o_wisp_bright"
			Sfx.play("brewing/wisp_appear")
			Messages.post(tr("MSG_WISP_JOINS"))
		"potion_liquid_moonlight":
			moonlight.enabled = true
			Sfx.play("brewing/moonlight")
			Messages.post(tr("MSG_NIGHT_CLEAR"))
		"potion_dusk":
			_dusk = true
			Sfx.play("brewing/wisp_appear")
			Messages.post(tr("MSG_DUSK_CLOAK"))
		"potion_endless_night":
			DayCycle.lengthen_night(ENDLESS_NIGHT_FACTOR)
			Sfx.play("brewing/endless_night")
			Messages.post(tr("MSG_NIGHT_STRETCHES"))


## Q mit etwas in der Hand, das man nicht trinken kann: sagen, wie es
## stattdessen geht, statt einfach nichts zu tun.
func _say_why_not(item: ItemData) -> void:
	match item.use:
		ItemData.Use.POUR:
			Messages.deny(tr("MSG_USE_POUR") % InputHints.key_for("interact"))
		ItemData.Use.THROW:
			Messages.deny(tr("MSG_USE_THROW") % [InputHints.key_for("combat"), InputHints.key_for("potion_quick")])
		_:
			Messages.deny(tr("MSG_NOT_DRINKABLE"))


## Wirkt gerade dieser Trank? Für Dinge in der Welt, die darauf reagieren
## (z. B. ein Gate, das sich nur mit Licht öffnet). Namen: "wisp" (Irrlicht),
## "moonlight" (Flüssiges Mondlicht), "endless_night" (Ewige Nacht),
## "dusk" (Dämmertrank).
func is_active(effect: String) -> bool:
	match effect:
		"wisp":
			return wisp.visible
		"moonlight":
			return moonlight.enabled
		"endless_night":
			return DayCycle.night_slowdown > 1.0
		"dusk":
			return _dusk
	return false


## Welche Trinkwirkungen gerade laufen (alle halten bis zum Ende der Nacht).
## Ewige Nacht steckt im DayCycle und wird dort gespeichert.
func get_save_data() -> Dictionary:
	var active: Array[String] = []
	for effect in ["wisp", "moonlight", "dusk"]:
		if is_active(effect):
			active.append(effect)
	return {"active": active}


## Stellt Wirkungen still wieder her (ohne Klang und Meldung wie beim Trinken).
func load_save_data(data: Dictionary) -> void:
	_end_all()
	var active: Variant = data.get("active", [])
	if not active is Array:
		return
	if active.has("wisp"):
		_wisp_position = global_position + WISP_OFFSET
		wisp.show()
	moonlight.enabled = active.has("moonlight")
	_dusk = active.has("dusk")


func _on_day_passed(_day: int) -> void:
	_end_all()


func _end_all() -> void:
	wisp.hide()
	_wisp_attack.strong = false
	moonlight.enabled = false
	_dusk = false
