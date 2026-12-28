class_name ScatterData
extends Resource

## Wo in einer großen Landschaft welche Deko steht (Bäume, Büsche, Laternen).
## Als Listen statt als tausend Nodes in der Szene: So lädt der Ort schnell,
## und Scatter kann nur das aufbauen, was in der Nähe ist.
## Erzeugt von tools/oberwelt/bauen.gd.

@export var scenes: Array[PackedScene] = []
## Je Objekt: Index in scenes, Position, gespiegelt (0/1).
@export var kinds: PackedInt32Array = []
@export var positions: PackedVector2Array = []
@export var flips: PackedByteArray = []
