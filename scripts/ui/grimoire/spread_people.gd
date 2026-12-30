class_name SpreadPeople
extends SpreadEntries

## Kapitel Leute: wer der Hexe begegnet ist, mit einer Skizze des Ortes. Auf
## der Doppelseite steht, wo man die Person findet, ihr Eindruck in der
## Handschrift der Spielerin und was sie tauscht. Wer jemanden kennt, steht
## als Flag "met_<id>" in WorldState (setzt der NPC beim ersten Gespräch).
## Freundschaft (5 Herzen) kommt mit dem Social-System.
## Design: docs/design/grimoire.md, Abschnitt 1 (People).

static func people() -> Array[NpcData]:
	var list: Array[NpcData] = []
	for resource in DataFolder.load_all(NpcData.FOLDER):
		list.append(resource as NpcData)
	list.sort_custom(func(a: NpcData, b: NpcData) -> bool: return a.book_order < b.book_order)
	return list


static func is_met(npc: NpcData) -> bool:
	return WorldState.has_flag("met_" + npc.id)


func entries() -> Array:
	return people()


func state_of_entry(npc: Variant) -> BookSlot.State:
	return BookSlot.State.KNOWN if is_met(npc) else BookSlot.State.UNKNOWN


func icon_of(npc: Variant) -> Texture2D:
	return npc.book_icon


func title_of(npc: Variant) -> String:
	return npc.name_key


func plate_name(npc: Variant) -> String:
	return npc.id


func seen_key_of(npc: Variant) -> String:
	return "person/" + npc.id


func unknown_text(_npc: Variant) -> String:
	return "PEOPLE_NOT_MET" if not people().any(is_met) else "BOOK_PERSON_UNKNOWN"


func build_details(page: Control, npc: Variant) -> void:
	page.add_child(BookStyle.heading(npc.role_key, BookStyle.INK_VESPERA_TITLE, text_width))
	if npc.impression_key != "":
		page.add_child(BookStyle.label(npc.impression_key, BookStyle.INK_PLAYER, text_width))
	var places := _places(npc)
	if not places.is_empty():
		page.add_child(BookStyle.rule(text_width))
		page.add_child(BookStyle.label(tr("BOOK_PERSON_WHERE") % ", ".join(places), BookStyle.INK, text_width))
	var goods := _trade_goods(npc)
	var upgrades := TradeOffer.all_for(npc.id).any(func(o: TradeOffer) -> bool:
		return o.reward != null and o.reward.type == RewardData.Type.UPGRADE)
	if goods.is_empty() and not upgrades:
		return
	page.add_child(BookStyle.rule(text_width))
	var names: PackedStringArray = []
	if upgrades:
		names.append(tr("BOOK_PERSON_UPGRADES"))
	for item_id in goods:
		names.append(Inventory.display_name_for(item_id))
	page.add_child(BookStyle.label(tr("BOOK_PERSON_TRADES") % ", ".join(names), BookStyle.INK, text_width))
	var row := HFlowContainer.new()
	row.custom_minimum_size.x = text_width
	row.add_theme_constant_override("h_separation", 6)
	row.add_theme_constant_override("v_separation", 4)
	for item_id in goods:
		var slot := BookSlot.new()
		slot.icon = Inventory.icon_for(item_id)
		slot.state = BookSlot.State.KNOWN
		slot.tooltip_text = Inventory.display_name_for(item_id)
		slot.mouse_default_cursor_shape = Control.CURSOR_ARROW
		row.add_child(slot)
	page.add_child(row)


## Orte aus der Tagesroutine, ohne doppelte und ohne "drinnen".
func _places(npc: NpcData) -> PackedStringArray:
	var result: PackedStringArray = []
	for entry in npc.schedule:
		if entry.level == "" or entry.spot == "" and entry.patrol.is_empty():
			continue
		if entry.requires_flag != "" and not WorldState.has_flag(entry.requires_flag):
			continue
		if entry.blocked_by_flag != "" and WorldState.has_flag(entry.blocked_by_flag):
			continue
		var place_name := tr("PLACE_" + entry.level.to_upper())
		if not result.has(place_name):
			result.append(place_name)
	return result


## Welche Items die Person hergibt, ohne doppelte.
func _trade_goods(npc: NpcData) -> Array[String]:
	var result: Array[String] = []
	for offer in TradeOffer.all_for(npc.id):
		if offer.gives_item != "" and not result.has(offer.gives_item) \
				and not (offer.reward and offer.reward.type == RewardData.Type.UPGRADE):
			result.append(offer.gives_item)
	return result
