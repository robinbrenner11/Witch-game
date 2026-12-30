extends TestCase

## Das Siegel der Hexenstärke auf dem Innendeckel: Stufen, Bilder, Bewegung.


func test_stages_follow_strength() -> void:
	for i in SpreadCover.SEAL_STEPS.size():
		check_eq(SpreadCover.seal_stage(SpreadCover.SEAL_STEPS[i]), i, "Stufe %d beginnt bei ihrer Schwelle" % (i + 1))
	check_eq(SpreadCover.seal_stage(4), 0, "knapp darunter bleibt es Stufe 1")


## Sonst malt man eine letzte Stufe, die niemand je sieht.
func test_last_stage_is_reachable() -> void:
	var most := 0
	for chapter in ChapterData.all():
		var discipline := DisciplineData.from_id(chapter.id)
		if discipline:
			most += discipline.xp_curve.size()
	check(SpreadCover.SEAL_STEPS.back() <= most, "Letzte Stufe erreichbar (höchstens %d)" % most)


func test_sheet_and_motion() -> void:
	var size := SpreadCover.Seal.SHEET.get_size()
	check_eq(size, SpreadCover.Seal.FRAME * Vector2(SpreadCover.Seal.FRAMES, SpreadCover.SEAL_STEPS.size()), "Bilder passen zum Raster")
	var still := SpreadCover.Seal.new(0)
	check(not still.is_processing(), "Frühe Stufen stehen still")
	still.free()
	var living := SpreadCover.Seal.new(5)
	living._process(1.0 / SpreadCover.Seal.FPS + 0.001)
	check_eq(living.frame, 1, "Späte Stufen bewegen sich")
	living._process(float(SpreadCover.Seal.FRAMES) / SpreadCover.Seal.FPS)
	check_eq(living.frame, 1, "Die Schleife beginnt von vorn")
	living.free()
