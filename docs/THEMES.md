# Themes

Each theme is the same window: a full-bleed photograph, a mascot, and text that clears 4.5:1. The pictures are composites from the preview script, not recordings of a live terminal.

## 🖖 Spock

A science station over Mars. Spock holds a tricorder beside the card.

<img src="previews/spock-window.png" alt="Spock window. Mars fills the right side, the mascot and card sit above the input, and the footer reads Spock." width="960">

<img src="previews/spock-mascot.png" alt="Spock mascot." width="180">

`Considering the variables` · `Discarding the unlikely` · `Checking the premise` · `Sweeping the scanner` · `Running the calculation`

```
/theme:set spock
```

## 🌊 Great Wave

Under the curl of the print, with the wave beside the card.

<img src="previews/great-wave-window.png" alt="Great Wave window. The print fills the frame, the wave sits beside the card, and the footer reads Great Wave." width="960">

<img src="previews/great-wave-mascot.png" alt="Great Wave mascot." width="180">

`Reading the swell` · `Holding the oar` · `Watching the curl` · `Counting the boats` · `Waiting on the tide`

```
/theme:set great-wave
```

## ✨ Rebel

One pass over a pale moon in an X-wing.

<img src="previews/rebel-window.png" alt="Rebel window. Mimas fills the right side, an X-wing sits beside the card, and the footer reads Rebel." width="960">

<img src="previews/rebel-mascot.png" alt="Rebel mascot, an X-wing." width="180">

`Locking the foils` · `Dropping toward the moon` · `Reading the scope` · `Holding the approach` · `Checking the hull`

```
/theme:set rebel
```

## 🏜️ Dune

A sandworm crossing the Namib dunes.

<img src="previews/dune-window.png" alt="Dune window. The Namib dunes fill the frame, a sandworm sits beside the card, and the footer reads Dune." width="960">

<img src="previews/dune-mascot.png" alt="Dune mascot, a sandworm." width="180">

`Sealing the suit` · `Crossing the ridge` · `Watching the sand` · `Saving the moisture` · `Reading the wind`

```
/theme:set dune
```

## 🚁 Drone

A quadcopter holding over desert fields.

<img src="previews/drone-window.png" alt="Drone window. Desert fields fill the frame, a quadcopter sits beside the card, and the footer reads Drone." width="960">

<img src="previews/drone-mascot.png" alt="Drone mascot, a quadcopter." width="180">

`Arming motors` · `Acquiring GPS lock` · `Holding position` · `Planning waypoints` · `Fusing IMU data`

```
/theme:set drone
```

## What a theme changes

| In Claude Code (plugin) | In the terminal (CLI) |
| --- | --- |
| Footer label: emoji, name, and where you are | 16-color palette, plus foreground, background, and cursor |
| Status-line mood after a check passes or fails | Wallpaper on the terminal background |
| Mascot and a three-line intro card | Ghostty shader, when Ghostty is installed |
| Spinner verbs | Terminal profiles for Ghostty, iTerm2, and Terminal.app |
| Moods on test pass and fail | A one-time backup, and `themes uninstall` to put it back |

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

`scripts/make_wallpaper.py` grades the photograph. It does not draw the mascot into the photo.

The mascot is a small pixel grid. `scripts/build_pack.py` writes `theme.json`. `scripts/render_window.py` draws the 960×540 window, the 480×270 mascot plate, the one-color silhouette, and the demo GIF.

## FAQ

**Is it safe to uninstall?**

Yes. The first time a config file is changed, a `.themes-bak` copy is kept. `themes uninstall` puts those copies back and removes the files this pack wrote.

**Does it change Claude's behavior?**

It changes the theme name, the spinner verbs, and the status line. It does not change the model. Persona stays off until you run `themes persona enable`.

**Why `/theme:set` and not `/theme`?**

`/theme` is Claude Code's own picker. This plugin is named `theme` and the command is `set`, so the name is `/theme:set`. The user command file is `/theme-set`.

**What about Windows and Linux?**

The plugin and the status line are Python. Ghostty profiles apply where Ghostty is installed. iTerm2 and Terminal.app are macOS. The pack is not tested on Windows.
