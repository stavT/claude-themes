# CLI themes

### Five worlds for a coding CLI. Same tool. Different room.

Spock, a blue box, a starfighter, a stillsuit, and a black slab. Each theme is one palette, one pixel banner, one wallpaper, and a shared status line for Claude Code and Cursor CLI.

**[Quick start](#quick-start)** · **[Themes](#themes)** · **[What changes](#what-a-theme-changes)** · **[Commands](#commands)**

## Quick start

Python 3.11 or newer.

```bash
git clone https://github.com/stavT/claude-themes.git
cd claude-themes
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
themes list
themes preview spock
themes install
themes use spock
```

`themes preview spock` only prints. `themes install` and `themes use spock` write into your home directory:

- `~/.claude/themes/<id>.json` and a status-line command in `~/.claude/settings.json`
- a status-line command in `~/.cursor/cli-config.json`
- theme folders in `~/.ambiance/themes/<id>/`
- terminal palette copies in `~/.themes/terminals/`
- the active theme in `~/.themes/active.json`

The first time a settings file is edited, a copy is saved beside it as `<file>.themes-bak`. Later installs leave that backup alone. Other keys in those JSON files stay. If a status line from something else is already set, it is left in place and the block this pack would have written is printed instead.

`themes install` may print a third-party `claude plugin install` line when that plugin is missing. Do not run it. This pack does not install plugins, and it does not need one for the colors or the status line.

Try a theme against a spare home first:

```bash
themes --home /tmp/themes-try install
themes --home /tmp/themes-try use tardis
```

## Themes

The small picture is the pixel banner. The picture under it is the wallpaper subject. The full wallpaper is a 2560×1440 JPEG with the left side kept dark so terminal text stays readable. The id under the name is what you pass to `themes use`.

<table>
<tr>
<td align="center" width="20%">
<img src="docs/previews/spock-banner.png" width="160" alt="Spock pixel banner"><br>
<img src="docs/previews/spock-scene.jpg" width="160" alt="Spock wallpaper"><br>
<b>🖖 Spock</b><br>
<code>spock</code><br>
Logic in a dark console
</td>
<td align="center" width="20%">
<img src="docs/previews/tardis-banner.png" width="160" alt="TARDIS pixel banner"><br>
<img src="docs/previews/tardis-scene.jpg" width="160" alt="TARDIS wallpaper"><br>
<b>💙 TARDIS</b><br>
<code>tardis</code><br>
A blue box with the lamp on
</td>
<td align="center" width="20%">
<img src="docs/previews/rebel-banner.png" width="160" alt="Rebel pixel banner"><br>
<img src="docs/previews/rebel-scene.jpg" width="160" alt="Rebel wallpaper"><br>
<b>✨ Rebel</b><br>
<code>rebel</code><br>
One pass over a pale moon
</td>
<td align="center" width="20%">
<img src="docs/previews/dune-banner.png" width="160" alt="Dune pixel banner"><br>
<img src="docs/previews/dune-scene.jpg" width="160" alt="Dune wallpaper"><br>
<b>🏜️ Dune</b><br>
<code>dune</code><br>
A sealed suit on the ridge
</td>
<td align="center" width="20%">
<img src="docs/previews/monolith-banner.png" width="160" alt="Monolith pixel banner"><br>
<img src="docs/previews/monolith-scene.jpg" width="160" alt="Monolith wallpaper"><br>
<b>🔴 Monolith</b><br>
<code>monolith</code><br>
A black slab and one red eye
</td>
</tr>
</table>

Full wallpapers: [Spock](pack/spock/assets/wallpaper.jpg), [TARDIS](pack/tardis/assets/wallpaper.jpg), [Rebel](pack/rebel/assets/wallpaper.jpg), [Dune](pack/dune/assets/wallpaper.jpg), [Monolith](pack/monolith/assets/wallpaper.jpg).

## What a theme changes

| Claude Code | Cursor CLI | Terminal |
| --- | --- | --- |
| A custom dark theme, `custom:<id>` | The terminal palette, when the terminal below is in use | Ghostty theme file, when `~/.config/ghostty/` already exists |
| A status-line row. Footer badges stay | The built-in footer is replaced by this status line | iTerm2 dynamic profile, when iTerm2 is installed. The default profile is not changed |
| A theme folder a banner tool can read | Heading colors stay on Cursor's side | OSC palette colors when `themes use` runs in a terminal |

The status line always shows the idle phrase: emoji, theme name, idle line, folder, git branch, and context percent when Claude Code sends one. It does not guess whether a turn is in flight.

Persona text is stored in each theme and left off. There are no sound files. One theme is the machine default. A per-repo theme file is not part of this pack.

## Commands

```text
themes list                 emoji, id, name, tagline
themes preview <id>         pixel frames and swatches, writes nothing
themes install              copy themes and attach the status line
themes use <id>             point Claude Code, the status line, and the terminal at <id>
themes --home <dir> …       use <dir> instead of your home
```

From a checkout without installing the script: `python3 -m themes_cli list`.

Unknown id exits 1. Settings JSON that must be merged, and is not valid JSON, exits 2 before any write. A color under 4.5:1 contrast exits 1 before any write.

## FAQ

**Does this install another project?**

No. `themes install` copies this pack's files and edits the Claude Code and Cursor settings named above. If it prints a plugin install command, that command is a hint for a different project. Leave it unrun.

**Does the persona reach the model?**

No. The sentences stay in `theme.json`. Nothing in this pack turns them on.

**Where is the art?**

`pack/<id>/theme.json` is the theme. `pack/<id>/assets/wallpaper.jpg` is the wallpaper. Pixel frames live in the JSON. `themes preview <id>` prints them.

## Credits

Pictures and lines in this pack are original. No logos, film stills, or copied dialogue.

This is an unofficial pack. It is not affiliated with Paramount, the BBC, Lucasfilm, the Dune rights holders, or Anthropic. Claude and Claude Code are trademarks of Anthropic.
