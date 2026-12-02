# CLI themes

### A nebula, a small ship, a science station.

Spock is the theme in progress: a NASA nebula photograph as the window, a small original ship beside a three-line card, and a one-line footer. The other five themes are the earlier set. They still install, and their art is unchanged.

## Spock

![Spock](docs/hero.png)

![Spock in the terminal](docs/demo.gif)

![Passing check](docs/previews/spock-mood-proud.png)
![Failing check](docs/previews/spock-mood-angry.png)

The starfield behind text, and three frames of it moving: [still](docs/previews/spock-shader.png), [strip](docs/previews/spock-shader-strip.png).

```bash
claude plugin marketplace add stavT/claude-themes
claude plugin install theme@claude-themes
```

Then, in Claude Code, `/theme:set spock`.

Terminal colors and the shader, if you want them too:

```bash
uv tool install git+https://github.com/stavT/claude-themes@feat/cli-themes
```

**[Quick start](#quick-start)** · **[Themes](#themes)** · **[Banner and moods](#banner-and-moods)** · **[Commands](#commands)**

## Quick start

Claude Code plugin, then the terminal CLI.

```bash
claude plugin marketplace add stavT/claude-themes
claude plugin install theme@claude-themes
```

In a Claude Code session the command is `/theme:set spock`. Claude Code namespaces plugin commands, and `/theme` is already the built-in theme picker, so this pack uses the plugin name `theme` and the command `set`. `themes install` also writes `~/.claude/commands/theme-set.md`, which runs as `/theme-set`.

Terminal colors, the status line, and the shaders come from the Python CLI:

```bash
uv tool install git+https://github.com/stavT/claude-themes@feat/cli-themes
themes install
themes use spock
```

`pipx` is the same install:

```bash
pipx install git+https://github.com/stavT/claude-themes@feat/cli-themes
```

Or one readable script. It installs this repo with `uv` or `pipx`, then runs `themes install`. It does not register the marketplace. Read it first if you like: [scripts/install.sh](scripts/install.sh).

```bash
curl -fsSL https://raw.githubusercontent.com/stavT/claude-themes/feat/cli-themes/scripts/install.sh | sh
```

Try a spare home before your own:

```bash
themes --home /tmp/themes-try install
themes --home /tmp/themes-try use tardis
themes --home /tmp/themes-try banner
```

`themes install` may print a third-party `claude plugin install` line when that other plugin is missing. Do not run it. This pack does not install it.

## Themes

The small picture is the first banner frame. The picture under it is the right side of the wallpaper. The full file is a 2560×1440 JPEG. The left side stays dark so terminal text can sit on it. The id under the name is what you pass to `themes use`.

<table>
<tr>
<td align="center" width="16%">
<img src="docs/previews/spock-banner.png" width="140" alt="Spock pixel banner"><br>
<img src="docs/previews/spock-scene.jpg" width="140" alt="Spock wallpaper"><br>
<b>🖖 Spock</b><br>
<code>spock</code><br>
Logic in a dark console<br>
starfield
</td>
<td align="center" width="16%">
<img src="docs/previews/tardis-banner.png" width="140" alt="TARDIS pixel banner"><br>
<img src="docs/previews/tardis-scene.jpg" width="140" alt="TARDIS wallpaper"><br>
<b>💙 TARDIS</b><br>
<code>tardis</code><br>
A blue box with the lamp on<br>
glow
</td>
<td align="center" width="16%">
<img src="docs/previews/rebel-banner.png" width="140" alt="Rebel pixel banner"><br>
<img src="docs/previews/rebel-scene.jpg" width="140" alt="Rebel wallpaper"><br>
<b>✨ Rebel</b><br>
<code>rebel</code><br>
One pass over a pale moon<br>
rain
</td>
<td align="center" width="16%">
<img src="docs/previews/dune-banner.png" width="140" alt="Dune pixel banner"><br>
<img src="docs/previews/dune-scene.jpg" width="140" alt="Dune wallpaper"><br>
<b>🏜️ Dune</b><br>
<code>dune</code><br>
A sealed suit on the ridge<br>
sand
</td>
<td align="center" width="16%">
<img src="docs/previews/monolith-banner.png" width="140" alt="Monolith pixel banner"><br>
<img src="docs/previews/monolith-scene.jpg" width="140" alt="Monolith wallpaper"><br>
<b>🔴 Monolith</b><br>
<code>monolith</code><br>
A black slab and one red eye<br>
CRT
</td>
<td align="center" width="16%">
<img src="docs/previews/jungle-banner.png" width="140" alt="Jungle pixel banner"><br>
<img src="docs/previews/jungle-scene.jpg" width="140" alt="Jungle wallpaper"><br>
<b>🌿 Jungle</b><br>
<code>jungle</code><br>
Fireflies under a dark canopy<br>
fireflies
</td>
</tr>
</table>

A mock terminal for Spock, and a still of its starfield shader:

<img src="docs/previews/terminal-spock.png" width="640" alt="Spock banner, status line, and spinner verb">

<img src="docs/previews/spock-shader.png" width="640" alt="Spock starfield shader">

## Banner and moods

The status line prints the banner above its text row. Frames advance with the clock. `themes banner` switches the size:

| Style | What you see |
| --- | --- |
| `full` | The whole picture, drawn with half-block rows |
| `compact` | The middle of the picture |
| `minimal` | No picture. The status row stays |

`themes use` starts on `full` and, in a terminal, plays the banner for three loops, then holds the last frame. The status line does the same when it knows when the theme was selected. Claude Code reruns that line about once a second.

A committed `.claude-theme.json` picks the theme for that project. Copy [docs/claude-theme.example.json](docs/claude-theme.example.json). `themes use jungle --project` writes one in the current directory. The status line prefers that file over the machine default. The label field is the session name in the footer.

The footer row is the name, an optional mark, a session pill, a mood pill, then dimmer model, folder, branch, and context percent. Narrow windows drop that tail from the right. The mood pill is green for a passing check and amber for a failing one. Set `THEMES_NERD=1` for Nerd Font icons and a powerline separator. The plain line uses a middle dot for the dimmer fields. After a Bash test or build, a plugin hook sets the phrase for two minutes. The Stop hook adds one end-of-turn line such as `Considered for this turn`.

`themes use` writes Claude Code `spinnerVerbs` in replace mode from the theme. Persona text stays in the JSON. `themes persona enable` is the only switch that turns it on, and `themes persona disable` turns it off.

## Terminal

Ghostty is the primary terminal. When `~/.config/ghostty/` already exists, `themes use` sets `theme`, `custom-shader`, and `background-image`, and leaves every other line alone. Shaders live in [shaders/](shaders/): starfield, glow, rain, sand, crt, fireflies.

iTerm2 gets a dynamic profile when its support directory exists. The default profile is not changed. Terminal.app gets a `.terminal` palette under `~/.themes/terminals/terminal/`. On a Mac, open that file and import the settings.

The first time a settings file or Ghostty config is edited, a copy is saved beside it as `<file>.themes-bak`. Every edit also writes `<file>.themes-bak.<timestamp>`. `themes uninstall` puts the first backup back and deletes the files this tool added.

## Commands

```text
themes list                     emoji, id, name, tagline
themes preview <id>             pixel frames and swatches, writes nothing
themes install                  copy themes, shaders, status line, and /theme
themes use <id>                 point Claude Code and the terminal at <id>
themes use <id> --project       also write .claude-theme.json here
themes banner [full|compact|minimal]
themes persona status|enable|disable
themes uninstall
themes --home <dir> …           use <dir> instead of your home
```

From a checkout: `python3 -m themes_cli list`.

Unknown id exits 1. Settings JSON that must be merged, and is not valid JSON, exits 2 before any write. A text color under 4.5:1 exits 1 before any write.

## What a theme changes

| Claude Code | Cursor CLI | Terminal |
| --- | --- | --- |
| `custom:<id>`, spinner verbs, `/theme` | The status line in `~/.cursor/cli-config.json` | Ghostty palette, shader, and wallpaper |
| Pixel banner and mood phrase on the status line | Heading colors stay on Cursor's side | iTerm2 dynamic profile and a Terminal.app palette |
| Optional persona, off until you enable it | | OSC colors when `themes use` runs in a terminal |

## FAQ

**Does this install another project?**

No. The marketplace command above adds this repository. If `themes install` prints a different plugin command, leave it unrun.

**Does the persona reach the model?**

Only after `themes persona enable`. The installer does not set it.

**Where is the art?**

`pack/<id>/theme.json` is the theme. `pack/<id>/assets/wallpaper.jpg` is the wallpaper. `shaders/*.glsl` is the Ghostty background. The schema is [docs/theme.schema.json](docs/theme.schema.json).

## Credits

Pictures, shaders, and lines in this pack are original, except the Spock wallpaper, which is a graded NASA photograph. See [docs/CREDITS.md](docs/CREDITS.md). No logos, film stills, or copied dialogue. New themes follow [docs/subject-checklist.md](docs/subject-checklist.md): the photograph, mascot, palette, tagline, quotes, spinner verbs, footer phrases, and moods come from one world.

This is an unofficial fan tribute. It is not affiliated with or endorsed by Paramount or CBS. Star Trek and USS Enterprise are trademarks of Paramount and CBS. It is also not affiliated with the BBC, Lucasfilm, the Dune rights holders, or Anthropic. Claude and Claude Code are trademarks of Anthropic.
