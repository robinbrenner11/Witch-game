# Feinschliff: Mängelliste (Phase 0, 30.12.2026)

Stand: `claude/oberwelt`, 102 Tests grün, 25 Vorher-Bilder in `docs/vorher_nachher/feinschliff/vorher/`.
Reihenfolge = stört am meisten zuerst. In Klammern die Phase, in der es behoben wird.

## Stört sofort

1. **Buch wirkt wie ein Platzhalter (5).** Flacher Rahmen, leeres Papier, Farbkästchen statt Lesezeichen, blassgraue Schrift auf Pergament.
2. **Text im Buch ist abgeschnitten oder klebt zusammen (5).** „1+5 %“, „2 2× Mondkelchs…“ läuft in den Knopf „Nehmen“, „Laternenbeerensamer“ ohne n.
3. **Skilltree ist eine Liste (5).** Man sieht nicht, wo man steht, was als Nächstes kommt und was die Wahl ausschließt.
4. **Sachen stehen auf Wegen (1).** Von 1769 Objekten 13 mit der Standfläche auf Weg, Treppe oder Steg: 10 Laternen, die Trauerweide am See, ein Kirschbaum, ein Busch. Ursache: Die Liste von Hand und die Laternen werden nie gegen Wege geprüft.
5. **Objekte stecken ineinander (1).** 56 Paare fast an derselben Stelle, dazu das Lagerfeuer im Zaun.
6. **Wald ist Tapete (1).** 936 Bäume gleichmäßig verteilt (40 % Tannen, 21 % petrol, 11 % Eichen, 9 % Ahorn), kein dichtes Inneres, kein Rand, keine Lichtung.
7. **Überall dieselben Blumenbüschel (1).** Auch zwischen den Beeten. Keine ruhige Fläche, kein Blickpunkt.

## Stört beim Spielen

8. **Schräg laufen zeigt nur vier Ansichten (3).**
9. **Hexe startet und stoppt hart (3).** Volle Geschwindigkeit ab dem ersten Bild, Schweben ohne Abheben und Landen.
10. **E nimmt das nächste Objekt, nicht das angeschaute (4).** Fällt bei Beeten nebeneinander auf.
11. **Q und R wechseln im Kampf ihre Bedeutung, ohne dass man es sieht (4).**
12. **Inventar ohne Titel und ohne Angaben zum Item (4).**
13. **Fenster sehen nicht nach einer Familie aus (4).** Brau-Fenster und Schnellleiste haben verschiedene Rahmen.
14. **Meldungen überlappen (4).** „Wildkunde ist auf Stufe 1 gestiegen“ liegt auf anderem Text.

## Stört beim Hinsehen

15. **Wege (2).** Das Steinmuster wiederholt sich sichtbar, die Kante zur Wiese ist hart.
16. **Garten wirkt unbewohnt (1).** Kessel, Feuer, Gewächshaus und Brunnen stehen einfach da.
17. **Unterschlupf (2).** Klein und sehr dunkel, hart schwarze Umgebung, die Truhe geht unter.
18. **Felsen am Schluchtrand sind dunkle Klumpen (2).**
19. **Welt steht still (2).** Bäume und Büsche bewegen sich kaum, kein Laub, kein Nebel.
20. **Buch: viel Leere (5).** Bewohner, Rezepte und Herbarium bestehen fast nur aus „?“-Kästchen. Bannkunst Stufe 10 ist eine leere Zeile, Bindung und Tagebuch springen nur auf eine Notizseite.

## Hexenpfade: Text gegen Wirkung

Vier Pfade tun noch nichts, weil keine Stelle im Code ihren Wert abfragt:

| Pfad | Disziplin | Wert |
|---|---|---|
| Wurzelweise | Kräuterkunde 5 | `quality_bonus` |
| Mondblut | Kräuterkunde 10 | `rare_variants` |
| Wirksam | Braukunst | `potency` |
| Pfadfinderin | Wildkunde | `pathfinder` |

**Nachklang** tut weniger, als sein Text verspricht: Nur Zonen von Wurftränken halten länger, getrunkene Tränke nicht.
Phase 5 kennzeichnet das im Buch ehrlich. Lösungen kommen als Vorschlag in `docs/BACKLOG.md`, gebaut wird davon nichts.
