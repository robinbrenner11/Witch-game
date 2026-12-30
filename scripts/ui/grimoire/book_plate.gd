class_name BookPlate
extends Control

## Eine Bildtafel im Grimoire: ein eingelegter Bogen mit vier geklebten Ecken,
## darauf das Bild. Unentdecktes steht nur als schraffierte Silhouette da.

const SHEET := preload("res://assets/ui/grimoire/sheet.png")
const SIZE := Vector2(182, 236)


func _init(picture: Texture2D, unknown: bool = false) -> void:
	custom_minimum_size = SIZE
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sheet := TextureRect.new()
	sheet.texture = SHEET
	sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(sheet)
	if picture == null:
		return
	var image := TextureRect.new()
	image.texture = picture
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	image.position = ((SIZE - picture.get_size()) / 2.0).round()
	if unknown:
		image.material = BookStyle.hatched()
	add_child(image)
