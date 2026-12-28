# Werkzeuge

Stand: 28.12.2026. Was im Repo steckt und was einmalig auf dem PC eingerichtet wird.

## Schon im Repo

| Werkzeug | Wo | Wofür |
|---|---|---|
| Tests auf GitHub | `.github/workflows/tests.yml` | Lässt bei jedem Push alle Tests laufen |
| Aseprite Wizard 9.8.0 (MIT) | `addons/AsepriteWizard/` | Importiert `.aseprite`-Dateien samt Animationen und Tilesets |
| GodotPrompter | `.claude/settings.json` | Godot-Wissen für Claude Code. Bei Widersprüchen gilt `CLAUDE.md` |

Der automatische Import von Aseprite Wizard steht auf „No Import“. Bestehende Grafiken bleiben also, wie sie sind.

## Einmalig am PC (Windows)

Zuerst offene lokale Änderungen committen. Dann in PowerShell:

```powershell
cd "C:\dev\Witch Game"
git fetch
git switch claude/werkzeuge
```

### 1. GodotPrompter
`claude` im Projektordner starten und die Rückfrage zum Plugin bestätigen. Kommt keine:

```powershell
claude plugin marketplace add jame581/skillsmith
claude plugin install godot-prompter@skillsmith --scope project
```

### 2. Aseprite Wizard
In Godot: Projekt → Werkzeuge → Aseprite Wizard → Config… und dort den Pfad zu `Aseprite.exe` eintragen.

### 3. Godot AI (Claude Code steuert den offenen Editor)
1. `uv` installieren und Telemetrie abschalten, danach Godot und Terminal neu starten:
   ```powershell
   irm https://astral.sh/uv/install.ps1 | iex
   setx GODOT_AI_DISABLE_TELEMETRY true
   ```
2. In Godot im Tab „Asset Store“ nach „Godot AI“ suchen und installieren.
3. Projekt → Projekteinstellungen → Plugins: „Godot AI“ aktivieren.
4. Im Dock „Godot AI“ → „Clients & Tools“ bei Claude Code auf „Configure“ klicken.
5. `claude` im Projektordner starten, den Server bestätigen und fragen: „Welches Godot-Projekt ist offen?“

### 4. aseprite-mcp (prüft Sprites gegen Palette und Stilregeln)
Braucht `uv` aus Schritt 3. Den Pfad zu Aseprite anpassen:

```powershell
git clone https://github.com/diivi/aseprite-mcp C:\dev\tools\aseprite-mcp
claude mcp add aseprite-studio --scope user -e "ASEPRITE_PATH=C:\Program Files\Aseprite\Aseprite.exe" -- uv --directory C:\dev\tools\aseprite-mcp run -m aseprite_mcp
```

Zum Ausprobieren das pixel-plugin deaktivieren, damit nicht zwei Aseprite-Server gleichzeitig laufen.
