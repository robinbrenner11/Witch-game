class_name BookStyle

## Farben, Maße und kleine Bausteine für das Grimoire, damit alle Seiten
## gleich aussehen. Alles aus docs/design/grimoire.md, Abschnitt 4 (Optik).
## Die Buchgrafiken liegen in assets/ui/grimoire/ und entstehen in
## docs/art/baumstil/ (buch_export.py, baum_export.py, tafeln.py, hexenhand.py).

# --- Palette (docs/art/hexen_palette.gpl) ---
const BLACK := Color("#0E0A14")
const AUBERGINE := Color("#2B1633")
const BORDEAUX := Color("#6E1830")
const BORDEAUX_DARK := Color("#4D1230")
const BORDEAUX_DEEP := Color("#360E24")
const MAGENTA := Color("#C2307A")
const GOLD := Color("#D9A441")
const GOLD_DARK := Color("#9C6834")
const BONE := Color("#EADFCB")
const SHEET_SHADOW := Color("#C6B8BE")
const SHEET_SHADOW_DEEP := Color("#9688A0")
const LEAF_DARK := Color("#1D3436")
const WILT_OLIVE := Color("#7C7C68")
const WILT_DARK := Color("#181A28")
const MISSING := Color("#A3243C")

# --- Tinten ---
const INK := AUBERGINE                 # Fließtext
const INK_VESPERA := BORDEAUX_DEEP     # was von Vesperas Seiten stammt
const INK_VESPERA_TITLE := BORDEAUX
const INK_PLAYER := Color("#8A1C55")   # was die Spielerin selbst entdeckt
const INK_FAINT := Color("#47291C")    # Nebeninfos: dunkles Sepia, nie blass
const INK_NUMBER := Color("#7A4E22")   # Zahlen
const PENCIL := Color("#92745A")       # feine Striche und Rahmen auf dem Papier

# --- Maße (1×, Viewport 640×360): Das Buch füllt den ganzen Bildschirm ---
const GRAPHICS := "res://assets/ui/grimoire/"
const LEFT_PAGE := Rect2(14, 12, 298, 326)
const RIGHT_PAGE := Rect2(316, 12, 298, 326)
# Hier steht Text, mit Abstand zu Ecken, Falz und Doppelrahmen.
const TEXT_LEFT := Rect2(32, 24, 252, 288)
const TEXT_RIGHT := Rect2(336, 24, 252, 288)
const TEXT_WIDTH := 252.0
const NUMBER_Y := 316.0
const HINT_Y := 339.0
# Bänder am rechten Rand: Ecke des ersten und Abstand.
const TAB_X := 614.0
const TAB_TOP := 45.0
const TAB_STEP := 21.0
const TAB_GROUP_GAP := 6.0
const SLOT_SIZE := 28.0
const LABEL_LIGHT := BONE
const LABEL_DIM := Color("#6E6478")
# Seitentext in der Textschrift, Überschriften und Lesezeichen in der
# Zierschrift aus dem Theme. Beides ist zurzeit Alagard; die Textschrift hat
# 1 px engere Zeilen, damit die Seiten reichen.
const TEXT_FONT := preload("res://assets/ui/fonts/text_font.tres")
const TITLE_FONT := preload("res://assets/ui/fonts/game_font.tres")


## Ein Label in Buchtinte. text darf ein Übersetzungsschlüssel sein.
static func label(text: String, color: Color = INK, width: float = 0.0) -> Label:
	var result := title(text, color, width)
	result.add_theme_font_override("font", TEXT_FONT)
	return result


## Wie label(), aber in der Zierschrift: für Überschriften und Namen.
static func title(text: String, color: Color = INK, width: float = 0.0) -> Label:
	var result := Label.new()
	result.text = text
	result.add_theme_color_override("font_color", color)
	if width > 0.0:
		result.custom_minimum_size.x = width
		result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	result.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return result


## Eine Überschrift mit Goldlinie darunter.
static func heading(text: String, color: Color, width: float) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 1)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(title(text, color, width))
	box.add_child(rule(width))
	return box


## Eine Goldlinie unter Überschriften, mit einer kleinen Raute in der Mitte.
static func rule(width: float) -> Control:
	var line := Rule.new()
	line.custom_minimum_size = Vector2(width, 9)
	return line


class Rule:
	extends Control

	const TEXTURE := preload("res://assets/ui/grimoire/rule.png")

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	## Die Raute sitzt in der Mitte des Bildes, die Enden werden abgeschnitten.
	func _draw() -> void:
		var width := minf(size.x, TEXTURE.get_width())
		var from := floorf((TEXTURE.get_width() - width) / 2.0)
		draw_texture_rect_region(TEXTURE, Rect2(floorf((size.x - width) / 2.0), 0, width, 9), Rect2(from, 0, width, 9))


## Kleines Häkchen (die Schrift hat keins), 7×5 Pixel.
static func draw_check(canvas: CanvasItem, origin: Vector2, color: Color) -> void:
	for p: Vector2 in [Vector2(0, 2), Vector2(1, 3), Vector2(2, 4), Vector2(3, 3), Vector2(4, 2), Vector2(5, 1), Vector2(6, 0)]:
		canvas.draw_rect(Rect2(origin + p, Vector2(1, 1)), color)


static func icon(texture: Texture2D, tint: Color = Color.WHITE) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = texture
	rect.modulate = tint
	rect.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	rect.custom_minimum_size = Vector2(16, 16)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return rect


## Ein Textknopf ohne Rahmen in Buchtinte, z. B. für Filter und Verweise.
static func text_button(text: String, color: Color = INK) -> Button:
	var button := Button.new()
	button.text = text
	button.flat = true
	button.focus_mode = Control.FOCUS_NONE
	# Steht mitten im Seitentext, also in dessen Schrift.
	button.add_theme_font_override("font", TEXT_FONT)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		button.add_theme_color_override(state, color)
	button.add_theme_color_override("font_hover_color", MAGENTA)
	# Gesperrt (z. B. "Offer", solange etwas fehlt): blass.
	button.add_theme_color_override("font_disabled_color", INK_FAINT)
	var empty := StyleBoxEmpty.new()
	for style in ["normal", "hover", "pressed", "focus", "disabled"]:
		button.add_theme_stylebox_override(style, empty)
	return button


## Ein Rahmen aus 1-Pixel-Linien (draw_rect mit filled = false wäre unscharf).
static func draw_frame(canvas: CanvasItem, rect: Rect2, color: Color) -> void:
	canvas.draw_rect(Rect2(rect.position, Vector2(rect.size.x, 1)), color)
	canvas.draw_rect(Rect2(rect.position.x, rect.end.y - 1, rect.size.x, 1), color)
	canvas.draw_rect(Rect2(rect.position, Vector2(1, rect.size.y)), color)
	canvas.draw_rect(Rect2(rect.end.x - 1, rect.position.y, 1, rect.size.y), color)


## Überwucherung der Bitterblüte (gesperrte Kapitel, befallene Seiten):
## einzelne welke Ranken, die vom oberen Rand und von den Seiten
## hineinwachsen, mit Blättern und Magenta-Knospen. Wie dicht, hängt von der
## Fläche ab; auf einem Lesezeichen sind es nur ein, zwei Ranken.
static func draw_blight(canvas: CanvasItem, rect: Rect2, seed_value: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var strands := maxi(1, int(rect.size.x * rect.size.y / 2500.0))
	for i in strands:
		# Start an einem Rand, Richtung nach innen.
		var from_side := rng.randf() < 0.35
		var pos := Vector2(rng.randf_range(rect.position.x, rect.end.x), rect.position.y)
		var direction := Vector2(rng.randf_range(-0.4, 0.4), 1.0)
		if from_side:
			var left := rng.randf() < 0.5
			pos = Vector2(rect.position.x if left else rect.end.x - 1, rng.randf_range(rect.position.y, rect.end.y))
			direction = Vector2(1.0 if left else -1.0, rng.randf_range(-0.3, 0.6))
		var length := rng.randf_range(0.3, 0.75) * (rect.size.x if from_side else rect.size.y)
		for step in int(length):
			direction = (direction + Vector2(rng.randf_range(-0.35, 0.35), rng.randf_range(-0.2, 0.2))).normalized()
			pos += direction
			if not rect.has_point(pos):
				break
			var pixel := Rect2(pos.floor(), Vector2.ONE)
			canvas.draw_rect(pixel, LEAF_DARK if step % 3 else WILT_OLIVE)
			if rng.randf() < 0.05:
				# Ein welkes Blatt seitlich an der Ranke.
				var side := Vector2(-direction.y, direction.x) * (1 if rng.randf() < 0.5 else -1)
				canvas.draw_rect(Rect2((pos + side).floor(), Vector2(2, 2)), WILT_OLIVE)
				canvas.draw_rect(Rect2((pos + side * 2).floor(), Vector2.ONE), LEAF_DARK)
			elif rng.randf() < 0.025:
				canvas.draw_rect(Rect2(pos.floor() + Vector2(1, 0), Vector2(2, 2)), MAGENTA)


## Ein richtiger Knopf im Buch (z. B. "Das brauen", "Nehmen"): nachtblaues
## Leder mit Goldrand wie der Einband. Für wichtige Handlungen; Verweise und
## Filter bleiben text_button.
static func button(text: String) -> Button:
	var result := Button.new()
	result.text = text
	result.focus_mode = Control.FOCUS_NONE
	# Textschrift: Die Knöpfe stehen in schmalen Zeilen (Nehmen, Wählen).
	result.add_theme_font_override("font", TEXT_FONT)
	result.add_theme_color_override("font_color", Color("#F0C870"))
	result.add_theme_color_override("font_hover_color", BONE)
	result.add_theme_color_override("font_pressed_color", BONE)
	result.add_theme_color_override("font_disabled_color", Color("#B8B0C0"))
	for i in 4:
		result.add_theme_stylebox_override(["normal", "hover", "pressed", "disabled"][i], _box(i))
	result.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	result.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	return result


static func _box(column: int) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = preload("res://assets/ui/grimoire/button.png")
	box.region_rect = Rect2(column * 24, 0, 24, 19)
	box.set_texture_margin_all(5)
	box.content_margin_left = 8
	box.content_margin_right = 8
	box.content_margin_top = 1
	box.content_margin_bottom = 3
	return box


## Ein Balken für Fortschritt (Erfahrung bis zur nächsten Stufe).
static func progress_bar(fraction: float, width: float, color: Color = GOLD) -> Control:
	var bar := Bar.new()
	bar.fraction = clampf(fraction, 0.0, 1.0)
	bar.custom_minimum_size = Vector2(width, 7)
	bar.color = color
	return bar


class Bar:
	extends Control

	var fraction := 0.0
	var color := BookStyle.GOLD

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var rect := Rect2(Vector2.ZERO, size)
		draw_rect(rect, BookStyle.INK_FAINT)
		draw_rect(rect.grow(-1), Color("#B0947A"))
		var filled := floorf((size.x - 2) * fraction)
		if filled > 0:
			draw_rect(Rect2(1, 1, filled, size.y - 2), color)
			# Licht oben, Schatten unten.
			draw_rect(Rect2(1, 1, filled, 1), color.lightened(0.4))
			draw_rect(Rect2(1, size.y - 2, filled, 1), color.darkened(0.35))


## Eine schlichte, dünne Trennlinie (ohne Raute).
static func rule_plain(width: float) -> ColorRect:
	var line := ColorRect.new()
	line.color = PENCIL
	line.custom_minimum_size = Vector2(width, 1)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return line


## Vesperas Randnotiz: eingerückt, mit einer Bordeaux-Linie am Rand, in
## ihrer Tinte.
static func margin_note(text: String, width: float) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 5)
	var line := ColorRect.new()
	line.color = BORDEAUX
	line.custom_minimum_size = Vector2(1, 1)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(line)
	row.add_child(label(text, INK_VESPERA, width - 8))
	return row


## Macht aus einem Bild eine schraffierte Silhouette (Unentdecktes).
static func hatched() -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = preload("res://assets/effects/shaders/hatch.gdshader")
	return material


## Ein Bild aus assets/ui/grimoire/, oder null, wenn es (noch) keins gibt.
static func graphic(path: String) -> Texture2D:
	var full := GRAPHICS + path + ".png"
	return load(full) as Texture2D if ResourceLoader.exists(full) else null


## Eine noch verborgene Textzeile: verwischte Tuschestriche statt Fragezeichen.
static func smudge(width: float, seed_value: int) -> Control:
	var line := Smudge.new()
	line.custom_minimum_size = Vector2(width, 14)
	line.seed_value = seed_value
	return line


class Smudge:
	extends Control

	var seed_value := 0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	## Wörter als schraffierte Kästchen, wie durchgestrichen.
	func _draw() -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = seed_value
		var x := 0.0
		while x < size.x - 14.0:
			var width := minf(float(rng.randi_range(12, 44)), size.x - x)
			for i in range(0, int(width) + 5, 3):
				for d in 6:
					var at := Vector2(x + i - d, 4 + d)
					if at.x >= x and at.x < x + width:
						draw_rect(Rect2(at, Vector2.ONE), BookStyle.PENCIL)
			draw_rect(Rect2(x, 10, width, 1), BookStyle.INK_FAINT)
			x += width + 5.0
