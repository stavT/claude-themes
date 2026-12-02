<p align="center">
  <img src="docs/banner.png" alt="claude-themes banner. A chunky orange pixel title sits beside five staggered cards: Spock, Great Wave, Rebel, Dune, and Drone." width="1280">
</p>

### Give every Claude Code session its own world, so you always know which one you're in.

<p align="center">
  <img src="docs/showcase.png" alt="Five theme windows. Top row: Spock, Great Wave, and Rebel. Bottom row: Dune and Drone. Each window is a full-bleed photograph, a mascot, and a footer." width="1280">
</p>

<p align="center">
  <img src="docs/demo.gif" alt="A 29 second composite of the Spock window. The ship pulses, the card settles, and the footer line changes. It is not a recording of a live terminal." width="720">
</p>

## Why

A terminal full of Claude sessions looks the same. The prompt, the footer, and the wallpaper do not say which project you opened.

A theme is one place. Spock is a science station: a NASA photograph of Mars, a small original ship, and short lines that stay on that bridge. The palette comes from that photograph. Text stays readable on the dark sky.

The picture above is drawn by the preview script. It is a composite, not a screen recording of Ghostty or Claude Code.

## Install

In Claude Code:

```bash
claude plugin marketplace add stavT/claude-themes
claude plugin install theme@claude-themes
```

Then `/theme:set spock`.

In the terminal:

```bash
uv tool install git+https://github.com/stavT/claude-themes@main
themes install
themes use spock
```

`themes install` writes the status line and the theme files. It does not install any other plugin.

## What a theme changes

| In Claude Code (plugin) | In the terminal (CLI) |
| --- | --- |
| Footer label: emoji, name, and where you are | 16-color palette, plus foreground, background, and cursor |
| Status-line mood after a check passes or fails | Wallpaper on the terminal background |
| Mascot and a three-line intro card | Ghostty shader, when Ghostty is installed |
| Spinner verbs | Terminal profiles for Ghostty, iTerm2, and Terminal.app |
| Moods on test pass and fail | A one-time backup, and `themes uninstall` to put it back |

## Themes

Each theme is the same window: a full-bleed photograph, a mascot, and text that clears 4.5:1. The pictures are composites from the preview script, not recordings of a live terminal.

### 🖖 Spock

A science station over Mars, with a small ship beside the card.

<img src="docs/previews/spock-window.png" alt="Spock window. Mars fills the right side, the ship and card sit above the input, and the footer reads Spock." width="960">

<img src="docs/previews/spock-mascot.png" alt="Spock mascot, a small ship." width="180">

`Considering the variables` · `Discarding the unlikely` · `Checking the premise` · `Sweeping the scanner` · `Running the calculation`

```
/theme:set spock
```

### 🌊 Great Wave

Under the curl of the print, with a crest beside the card.

<img src="docs/previews/great-wave-window.png" alt="Great Wave window. The print fills the frame, the crest sits beside the card, and the footer reads Great Wave." width="960">

<img src="docs/previews/great-wave-mascot.png" alt="Great Wave mascot, a pixel crest." width="180">

`Reading the swell` · `Holding the oar` · `Watching the curl` · `Counting the boats` · `Waiting on the tide`

```
/theme:set great-wave
```

### ✨ Rebel

One pass over a pale moon in an original starfighter.

<img src="docs/previews/rebel-window.png" alt="Rebel window. Mimas fills the right side, an X-wing sits beside the card, and the footer reads Rebel." width="960">

<img src="docs/previews/rebel-mascot.png" alt="Rebel mascot, an X-wing." width="180">

`Locking the foils` · `Dropping toward the moon` · `Reading the scope` · `Holding the approach` · `Checking the hull`

```
/theme:set rebel
```

### 🏜️ Dune

A sandworm crossing the Namib dunes.

<img src="docs/previews/dune-window.png" alt="Dune window. The Namib dunes fill the frame, a sandworm sits beside the card, and the footer reads Dune." width="960">

<img src="docs/previews/dune-mascot.png" alt="Dune mascot, a sandworm." width="180">

`Sealing the suit` · `Crossing the ridge` · `Watching the sand` · `Saving the moisture` · `Reading the wind`

```
/theme:set dune
```

### 🚁 Drone

A quadcopter holding over desert fields.

<img src="docs/previews/drone-window.png" alt="Drone window. Desert fields fill the frame, a quadcopter sits beside the card, and the footer reads Drone." width="960">

<img src="docs/previews/drone-mascot.png" alt="Drone mascot, a quadcopter." width="180">

`Arming motors` · `Acquiring GPS lock` · `Holding position` · `Planning waypoints` · `Fusing IMU data`

```
/theme:set drone
```

## One theme per session, per project

`/theme:set spock` and `themes use spock` save the theme. Later sessions use that saved theme.

`themes use spock --project` also writes `.claude-theme.json` in the current directory. The status line walks up to twelve directories and uses the first file it finds.

```json
{
  "id": "spock",
  "banner": "full",
  "label": "bridge"
}
```

`id` picks the theme. `banner` is `full`, `compact`, or `minimal`. `label` is the short name in the footer. Without a label, the footer uses the last four characters of the Claude session id.

`CLAUDE_THEME=spock` applies for one launch when the project file does not name a theme.

The status line picks in this order:

1. `.claude-theme.json` in the project, then its parents
2. `CLAUDE_THEME`
3. The theme saved by `themes use`

## Styles

| Style | What you see |
| --- | --- |
| `full` | The mascot and the three-line card, then the card leaves and the mascot stays |
| `compact` | The mascot only |
| `minimal` | No mascot |

`themes banner full` saves the style on the active theme. A project file can set its own.

## Settings

| Option | Default | What it does |
| --- | --- | --- |
| `themes use <id>` | | Saves the theme, the palette, and the spinner verbs |
| `themes use <id> --project` | off | Also writes `.claude-theme.json` here |
| `themes banner <style>` | `full` | `full`, `compact`, or `minimal` |
| `CLAUDE_THEME` | unset | Theme for this launch, after the project file |
| `themes persona enable` | off | Writes an output style. Leave it off unless you ask for it |
| `themes --home <dir>` | your home | Installs into a spare directory |

## Terminals

| System | Colors and wallpaper | Animated effects |
| --- | --- | --- |
| Ghostty | Palette, wallpaper, and cover fit, when `~/.config/ghostty` exists | Custom shader |
| iTerm2 | Dynamic profile and wallpaper, when iTerm2's support folder exists | |
| Terminal.app | A `.terminal` file under `~/.themes/terminals/terminal` | |

Ghostty is the one that runs on Linux as well as macOS. iTerm2 and Terminal.app are macOS.

## Make your own

A theme is one world. The photograph, the mascot, the palette, the tagline, the quotes, the spinner verbs, the footer, and the moods all come from that world. The list is [docs/subject-checklist.md](docs/subject-checklist.md). The fields are [docs/theme.schema.json](docs/theme.schema.json).

`scripts/make_wallpaper.py` grades the photograph. It does not draw the mascot into the photo.

The mascot is a small original pixel grid. Spock's ship is `scripts/spock_scene.py`. `scripts/build_pack.py` writes `theme.json`. `scripts/render_window.py` draws the 960×540 window, the 480×270 mascot plate, the one-color silhouette, and the demo GIF.

## FAQ

**Is it safe to uninstall?**

Yes. The first time a config file is changed, a `.themes-bak` copy is kept. `themes uninstall` puts those copies back and removes the files this pack wrote.

**Does it change Claude's behavior?**

It changes the theme name, the spinner verbs, and the status line. It does not change the model. Persona stays off until you run `themes persona enable`.

**Why `/theme:set` and not `/theme`?**

`/theme` is Claude Code's own picker. This plugin is named `theme` and the command is `set`, so the name is `/theme:set`. The user command file is `/theme-set`.

**What about Windows and Linux?**

The plugin and the status line are Python. Ghostty profiles apply where Ghostty is installed. iTerm2 and Terminal.app are macOS. The pack is not tested on Windows.

## Contributing

Match the subject checklist before a theme goes in the table above. Keep the photograph public domain, keep the mascot original, and keep text at 4.5:1 against the terminal background. Tests run with `pytest`.

## Credits and license

MIT. Photograph credits are in [docs/CREDITS.md](docs/CREDITS.md).

This pack is unofficial. It is not affiliated with or endorsed by Paramount, CBS, the BBC, Lucasfilm, the Dune rights holders, or Anthropic. Star Trek and the USS Enterprise are trademarks of Paramount and CBS. Claude and Claude Code are trademarks of Anthropic.
