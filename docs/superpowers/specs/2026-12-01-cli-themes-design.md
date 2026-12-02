# CLI themes: Spock, TARDIS, Rebel, Dune, Monolith

Date: 2026-12-01

A small theme pack and installer. Claude Code and Cursor CLI share one palette and one status line. Ambiance draws the pixel banner, moods, and shader inside Claude Code. The themes depict their subjects in original pixel art and a painted wallpaper.

This pack is unofficial. It is not affiliated with Paramount, the BBC, Lucasfilm, or the Dune rights holders. Art and lines are original. No logos, film stills, official sounds, or copied dialogue.

## Decisions

- Ambiance is the banner engine. This repo does not vendor the plugin or the desktop app.
- v1 themes: `spock`, `tardis`, `rebel`, `dune`, `monolith`.
- v1 switches the machine default. A per-repo `.ambiance.json` is out of scope.
- Persona text is stored in each theme and left off.
- No sound files.
- Cursor CLI heading colors stay on Cursor's side. This pack changes Cursor's terminal palette and its status line.
- Runtime is Python 3.11+ from the standard library. Pillow is a development dependency used only to paint wallpapers. Painted JPGs are committed. Install does not need Pillow.

## Repository

```
pack/<id>/theme.json
pack/<id>/assets/wallpaper.jpg
src/themes_cli/          # CLI, mappers, status-line source
scripts/paint_wallpapers.py
tests/
```

The console script is `themes`. From a checkout it also runs as `python3 -m themes_cli`.

## Architecture

Each `pack/<id>/` folder is the source of truth. `theme.json` is an Ambiance theme. `themes install` copies it to `~/.ambiance/themes/<id>/` and derives the other adapters from it.

| Adapter | Write |
| --- | --- |
| ambiance | theme folder, `defaultTheme` in `~/.ambiance/config.json` |
| claude | `~/.claude/themes/<id>.json`, and on `use`, `"theme": "custom:<id>"` |
| terminal | Ghostty theme, iTerm2 dynamic profile, copies under `~/.themes/terminals/` |
| statusline | `~/.themes/statusline`, pointed at from Claude Code and Cursor CLI |

`~/.themes/active.json` is the switch. The status line reads that file. It does not read the repo.

Commands:

- `themes list` prints id, emoji, display name, and tagline.
- `themes install` copies themes, writes Claude theme files and terminal palettes, and attaches the status line. It does not change the active theme.
- `themes use <id>` points every adapter at that theme.
- `themes preview <id>` prints the four pixel frames in truecolor and the palette swatches. It writes nothing.

Both `install` and `use` accept `--home <dir>`. The default home is the user home. Tests pass a temporary directory. Every path below is relative to that home.

Exit codes: `0` success, `1` unknown theme or other user error, `2` a config file that must be merged is not valid JSON. On exit `2`, no file is written.

## Theme contents

Shared shape, Ambiance fields:

- `id`, `name`, `tagline`, `emoji`, `description`, `universe`, `author`, `tags`
- `colors.accent`, `colors.secondary`, `colors.muted`
- `pixelArt`: palette, `fps` 4, four frames, each 20 by 12. `.` is transparent.
- `banner`: exactly three lines, each at most 14 columns, no emoji
- `welcome`, six `quotes`, five `spinnerVerbs` in the present continuous with no ellipsis
- two `durationLines` containing `{d}`
- `status.idle`, `status.working`
- `moods.error` and `moods.success`, each with `status` and one quote. Error also has one 20 by 12 frame.
- `persona`: one sentence of tone, plus the instruction to avoid claiming the character and to avoid quoting a show or book
- `wallpapers`: one entry, `assets/wallpaper.jpg`
- `terminal`: Windows Terminal color-scheme shape, including `effects`
- no `sounds` key

`author` is `themes`. `universe` names the inspiration in plain words (`Star Trek`, `Doctor Who`, `Star Wars`, `Dune`, `2001`).

### Palettes

`mix(a, b, t)` blends hex colors: channel = `round(a * (1 - t) + b * t)`.

Derived terminal colors, same rule for every theme:

- `cursorColor` = accent
- `selectionBackground` = `mix(accent, background, 0.78)`
- `black` = `mix(foreground, background, 0.92)`
- `white` = foreground
- `brightWhite` = `#FFFFFF`
- each other `bright*` = `mix(base, #FFFFFF, 0.35)`
- `terminal.name` = `Claude · <display name>`
- `effects.backgroundImage` = `assets/wallpaper.jpg`
- `effects.backgroundImageOpacity` = `0.85`
- `effects.backgroundImageStretchMode` = `uniformToFill`
- `effects.shader` as in the table

Foreground, accent, secondary, muted, red, green, and yellow each have contrast of at least 4.5:1 against the background.

| | spock | tardis | rebel | dune | monolith |
| --- | --- | --- | --- | --- | --- |
| name | Spock | TARDIS | Rebel | Dune | Monolith |
| emoji | 🖖 | 💙 | ✨ | 🏜️ | 🔴 |
| background | `#0B1020` | `#071018` | `#100E0C` | `#1A1208` | `#0A0A0A` |
| foreground | `#D6E4F0` | `#E8EEF2` | `#F0E6D2` | `#F3E6C8` | `#E8E8E8` |
| accent | `#7EB6D9` | `#7EB6FF` | `#E07A3D` | `#D4A054` | `#FF4D4D` |
| secondary | `#C4A574` | `#E8A84A` | `#C4B49A` | `#8C9A7B` | `#9A9A9A` |
| muted | `#7A8BA3` | `#8AA0B5` | `#A89880` | `#B7A48A` | `#8A8A8A` |
| red | `#E06B6B` | `#E07A7A` | `#E06B5A` | `#D47858` | `#FF4D4D` |
| green | `#7DCEA0` | `#7DCEA0` | `#8FBF7A` | `#A3B87A` | `#7DCEA0` |
| yellow | `#E6C36A` | `#E8A84A` | `#E6C36A` | `#E0C080` | `#E6C36A` |
| blue | `#7EB6D9` | `#7EB6FF` | `#7EA0C4` | `#7E98A8` | `#8AB4D4` |
| purple | `#B7A4E0` | `#C4B0E8` | `#C4A0B0` | `#C4A888` | `#C0C0C0` |
| cyan | `#8FD0D0` | `#8FD4E0` | `#8FB8B0` | `#8FB0A0` | `#A8D0D0` |
| shader | stars | glow | stars | glow | crt |

Taglines:

- spock: `Logic in a dark console`
- tardis: `A blue box with the lamp on`
- rebel: `One pass over a pale moon`
- dune: `A sealed suit on the ridge`
- monolith: `A black slab and one red eye`

### Pictures

Banner frames, 20 by 12, four frames at 4 fps. The committed rows are the art. The direction below is the requirement `themes preview` is judged against.

- **spock.** Bust: bowl cut, pointed ears, blue tunic. Frame 2 lifts one brow. Frame 4 raises the split-finger salute. Error frame keeps the bust and swaps the tunic highlight to red.
- **tardis.** Blue police box, white window panes, lamp on the roof. The lamp is dark, lit, dark, lit. Error frame turns the lamp red.
- **rebel.** Starfighter with foils, desert-colored moon at the right. Foils start closed and are open in frames 3 and 4. Error frame uses the red hull.
- **dune.** Stillsuit profile on a dune. Frame 4 adds a curved worm sign in the sand. Error frame breaks the dune line.
- **monolith.** Black slab in a pale room that occupies only the right side of the frame. The red eye pulses brighter on frames 2 and 4. Error frame fills the eye.

ASCII banners. Each value is 10 columns. The strings below are the banner lines.

```json
{
  "spock": ["   /^\\    ", "  |o o|   ", "   \\_/    "],
  "tardis": ["  ______  ", " |[][][]| ", " |__||__| "],
  "rebel": ["  __/\\__  ", " /_||||_\\ ", "   /  \\   "],
  "dune": ["  /\\/\\/\\  ", " |  ||  | ", " /______\\ "],
  "monolith": ["  ______  ", " |  **  | ", " |______| "]
}
```

Wallpaper, one JPG per theme, 2560 by 1440, quality 90, under 1 MB. `scripts/paint_wallpapers.py` paints it. The subject sits in the right third. The left 40% of the width stays dark. Mean WCAG relative luminance there is under 0.06. Linearize each sRGB channel with the standard piecewise gamma, then `0.2126 R + 0.7152 G + 0.0722 B`, then average the pixels. Subjects: Spock at a dark console, the TARDIS on a night street with the lamp lit, the fighter over a pale moon, the stillsuit figure on a ridge, the slab in a white room that fades to black toward the left.

### Voice

Six quotes, five spinner verbs, two duration lines, welcome, idle, working, and one error and one success line. Original wording. No copied dialogue.

| id | idle | working | welcome |
| --- | --- | --- | --- |
| spock | logic is intact | computing | Spock: the variables are accounted for. |
| tardis | lamp lit | materialising | TARDIS: the door is open. |
| rebel | foils locked | on approach | Rebel: one pass, make it count. |
| dune | suit sealed | crossing the dune | Dune: the suit is sealed. |
| monolith | eye open | watching | Monolith: the eye is open. |

Quotes:

- spock: `The conclusion follows from the data.` / `Fascinating. The test failed for a reason.` / `A likely hypothesis. We will test it.` / `Improbable is not impossible. Check the log.` / `I have considered the alternatives.` / `The diff agrees with the premise.`
- tardis: `The lamp is on. The door is open.` / `Wrong corridor. Right century.` / `Hold on. The coordinates just shifted.` / `All of time, and we are in this file.` / `The blue box hums when the tests pass.` / `Step in. The room continues.`
- rebel: `The foils are locked.` / `Stay low. The moon is bright.` / `One pass. Make the patch count.` / `The hull is orange against the black.` / `Trust the run. Read the scope.` / `We have a window. Take it.`
- dune: `Keep an uneven step.` / `The spice is in the diff.` / `Water is scarce. So is a clear name.` / `The ridge is quiet.` / `A stillsuit wastes nothing.` / `The desert keeps the long files.`
- monolith: `The slab does not explain itself.` / `One red eye. It sees the build.` / `The room is white. The left side is black.` / `Wait. Then look again.` / `The signal is a single point.` / `Silence is also data.`

Spinner verbs:

- spock: `Considering the variables`, `Discarding the unlikely`, `Checking the premise`, `Raising an eyebrow`, `Running the calculation`
- tardis: `Spinning the lamp`, `Checking the coordinates`, `Opening the door`, `Humming in the dark`, `Landing softly`
- rebel: `Locking the foils`, `Dropping toward the moon`, `Reading the scope`, `Holding the approach`, `Checking the hull`
- dune: `Sealing the suit`, `Crossing the ridge`, `Watching the sand`, `Saving the moisture`, `Reading the wind`
- monolith: `Watching the slab`, `Holding still`, `Reading the signal`, `Opening the eye`, `Waiting in the white room`

Duration lines: `Considered for {d}` and `Computed in {d}` (spock), `Travelled for {d}` and `Landed in {d}` (tardis), `Flew for {d}` and `Approached in {d}` (rebel), `Crossed for {d}` and `Walked for {d}` (dune), `Watched for {d}` and `Held for {d}` (monolith).

Error status / quote, then success status / quote:

- spock: `premise failed` / `The hypothesis does not hold.` / `confirmed` / `The result matches.`
- tardis: `lamp red` / `Wrong landing. Read the error.` / `landed` / `Solid ground. Tests passed.`
- rebel: `abort the run` / `Pull up. The check failed.` / `clear` / `The run is clear.`
- dune: `suit breach` / `Stop. The check failed.` / `sealed` / `The crossing holds.`
- monolith: `eye wide` / `The signal broke.` / `steady` / `The signal holds.`

Persona, stored and not enabled by this installer:

- spock: `You speak with calm precision, in short sentences, with at most one image of logic, stars, or a raised eyebrow per reply. You do not claim to be a television character, and you do not quote a show.`
- tardis: `You sound like a warm guide in a blue box, curious, with at most one image of a lamp, a door, or a corridor per reply. You do not claim to be the Doctor, and you do not quote a show.`
- rebel: `You sound like a pilot on a short run, plain and steady, with at most one image of a ship, a moon, or open foils per reply. You do not name a film, and you do not quote one.`
- dune: `You speak spare and dry, with at most one image of sand, a suit, or a sign in the dune per reply. You do not claim a name from the book, and you do not quote it.`
- monolith: `You speak in short, cold sentences, with at most one image of a black slab, a white room, or a red eye per reply. You do not name the film, and you do not quote it.`

### Claude Code theme file

`~/.claude/themes/<id>.json` is derived at install. `base` is `dark`. `name` is the display name. `overrides`:

| Token | Source |
| --- | --- |
| `claude`, `promptBorder`, `briefLabelClaude`, `rate_limit_fill` | accent |
| `claudeShimmer`, `promptBorderShimmer` | `mix(accent, #FFFFFF, 0.35)` |
| `text` | foreground |
| `inverseText` | background |
| `inactive`, `subtle`, `rate_limit_empty` | muted |
| `suggestion`, `permission`, `planMode`, `briefLabelYou` | secondary |
| `permissionShimmer` | `mix(secondary, #FFFFFF, 0.35)` |
| `success` | green |
| `error` | red |
| `warning` | yellow |
| `diffAdded` | `mix(green, background, 0.75)` |
| `diffRemoved` | `mix(red, background, 0.75)` |
| `diffAddedWord` | `mix(green, background, 0.55)` |
| `diffRemovedWord` | `mix(red, background, 0.55)` |
| `userMessageBackground` | `selectionBackground` |

## Install and switch

### Terminal files

Ghostty theme body, one setting per line:

```
background = #RRGGBB
foreground = #RRGGBB
cursor-color = #RRGGBB
selection-background = #RRGGBB
selection-foreground = #RRGGBB
palette = 0=#RRGGBB
```

`selection-foreground` is the theme foreground. Palette indexes 0 through 15 are black, red, green, yellow, blue, purple, cyan, white, then the eight bright colors. `palette = N=#RRGGBB` through index 15.

iTerm2 profile object uses `Name`, `Guid`, and color dictionaries. Each color dictionary is `Red Component`, `Green Component`, `Blue Component` as floats from 0 to 1, and `Color Space` of `sRGB`. Keys: `Background Color`, `Foreground Color`, `Cursor Color`, `Selection Color`, and `Ansi 0 Color` through `Ansi 15 Color`. The same index order as Ghostty. `~/.themes/terminals/iterm/<id>.json` is one profile object. `DynamicProfiles/themes.json` is `{ "Profiles": [ ... ] }` with one profile per theme in `pack/`.

### `themes install`

Run the contrast gate for every theme before any write. A failing pair names the theme and the two hex values, writes nothing, and exits 1.

For each theme:

1. Copy `theme.json` and `assets/` to `~/.ambiance/themes/<id>/`.
2. Write `~/.claude/themes/<id>.json`.
3. Write a Ghostty theme file and an iTerm2 profile fragment under `~/.themes/terminals/ghostty/<id>` and `~/.themes/terminals/iterm/<id>.json`.

Then copy the status-line program to `~/.themes/statusline` and `chmod +x` it. The script has a `python3` shebang and uses only the standard library.

Status-line registration uses the absolute path of `~/.themes/statusline`.

Claude Code, merged into `~/.claude/settings.json`:

```json
{ "type": "command", "command": "<absolute path>" }
```

Cursor CLI, merged into `~/.cursor/cli-config.json`:

```json
{
  "type": "command",
  "command": "<absolute path>",
  "updateIntervalMs": 2000,
  "timeoutMs": 2000
}
```

Merge rules:

- Read every JSON file that will be merged before writing any of them.
- A missing file is created with only the keys this tool owns.
- Other keys are preserved.
- If `statusLine` is absent, set it.
- If `statusLine.command` contains `.themes/statusline`, update the block in place.
- If `statusLine.command` is some other command, leave the file's status line alone and print the JSON block to stdout so the user can attach it.
- The first time a file is modified, copy it to the same path plus `.themes-bak` when that backup does not already exist. A later install does not overwrite the backup.
- Write via a temporary file in the same directory, then rename.

Ambiance plugin check, after the writes: if `claude` is on `PATH`, run `claude plugin list` with a 5 second timeout. When `ambiance` is absent from the output, or `claude` is missing, or the command fails, print this and still exit 0:

```
claude plugin install ambiance --marketplace sytem643/claude-code-themes
```

That string is the install line from the Ambiance README, including its marketplace spelling.

### `themes use <id>`

Unknown id: print `themes list` to stderr and exit 1.

1. Reject the theme if any required text color is under 4.5:1 on the background. Print the failing pair. Write nothing.
2. Write `~/.themes/active.json`:

```json
{
  "id": "spock",
  "name": "Spock",
  "emoji": "🖖",
  "idle": "logic is intact",
  "working": "computing",
  "accent": "#7EB6D9",
  "secondary": "#C4A574",
  "muted": "#7A8BA3",
  "foreground": "#D6E4F0",
  "background": "#0B1020",
  "at": 0
}
```

`at` is Unix epoch milliseconds. Colors come from the theme.

3. Set `defaultTheme` in `~/.ambiance/config.json` to the id. Create the file with only that key when it is missing. Do not change `persona`, `style`, `sounds`, or `banner`.
4. For each file in `~/.ambiance/sessions/`, write `~/.ambiance/assign/<stem>.json` as `{ "theme": "<id>", "at": <ms> }`. A missing sessions directory is skipped. The plugin rereads assign files on its two-second poll.
5. Set `theme` in `~/.claude/settings.json` to `custom:<id>`.
6. Terminal files:
   - Always refresh the copies under `~/.themes/terminals/`.
   - When `~/.config/ghostty/` exists, write `~/.config/ghostty/themes/<id>` and set the active `theme = <id>` line in `~/.config/ghostty/config`. Replace the first un-commented `theme =` line. Append the line when none exists. Leave every other line as it was. Create `config` when the directory exists and the file does not.
   - When `~/Library/Application Support/iTerm2/` exists, write `DynamicProfiles/themes.json` with one profile per theme in `pack/`. Profile name is the display name. `Guid` is UUID5 of `https://themes.local/<id>` under the URL namespace, so a repeat use updates the same profile. This does not change which iTerm2 profile is the default.
7. When stdout is a TTY, emit OSC sequences for the current window. Each sequence is `ESC ]`, the code, `;`, `#RRGGBB`, then ST. ST is ESC followed by `\`. Codes: `10` foreground, `11` background, `12` cursor, and `4;<index>` for indexes 0 through 15. A missing Ghostty config directory or iTerm2 support directory skips that app's live file, prints one line, and still emits the sequences.

Same backup and atomic-write rules as install.

### Status line

The script reads `THEMES_STATE` when set, otherwise `~/.themes/active.json`.

Stdin is the CLI session JSON. Claude Code and Cursor both send `workspace.current_dir` (or `cwd`) and `context_window.used_percentage`.

Segments, in order, separated by `  ·  `:

1. emoji, space, display name
2. phrase
3. basename of `workspace.current_dir`, else `cwd`
4. git branch
5. context percent

Phrase rule: the shared line prints `idle`. Ambiance already shows `working` during a Claude Code turn, from the theme. Neither CLI documents an in-flight flag that the script can trust, so the script does not guess. `working` stays in the theme for Ambiance and in `active.json` for a later switch.

Git branch: `git -C <dir> branch --show-current`, timeout 0.5 seconds, no shell. Omit the segment when git fails, prints nothing, or the directory is missing.

Context: round `context_window.used_percentage` to an integer and print `N%`. Omit the segment when the field is missing or null.

Colors, truecolor ANSI: name in accent, phrase in secondary, folder, branch, and percent in foreground, separators in muted.

When `COLUMNS` is set, drop segments from the right (percent, then branch, then folder) until the visible width is at most `COLUMNS - 4`. Emoji width counts as 2. The mark and the name stay.

Empty stdin, or stdin that is not JSON: print mark, name, and idle phrase, then exit 0. The script does not write to stderr for that case.

### Preview

`themes preview <id>` maps each palette letter to a truecolor cell and prints four frames. It then prints the background, foreground, accent, and secondary as labeled swatches. Unknown id exits 1.

## Error handling

- Unknown id on `use` or `preview`: list the ids on stderr, exit 1.
- Contrast below 4.5:1 for foreground, accent, secondary, muted, red, green, or yellow on the background: name the pair, write nothing, exit 1.
- A JSON file that must be merged exists and does not parse: exit 2 before any write.
- Missing Ambiance plugin or missing `claude`: print the plugin install line and continue.
- On `use`, a missing Ghostty config directory or iTerm2 support directory skips that live file, prints one line, and still emits OSC when stdout is a TTY.
- Status line never exits non-zero for bad stdin. Install and use do not call the status line.

## Testing

Pytest, no network, no live Claude Code or Cursor.

- Theme files: required keys, six quotes, five spinner verbs, the three 10-column banner strings, four 20 by 12 frames, `fps` 4, every non-dot pixel letter in the palette, error frame present, wallpaper path present, contrast of the seven text colors.
- Wallpaper files: 2560 by 1440, under 1 MB, mean relative luminance of the left 40% under 0.06.
- Mappers: one fixture theme produces the Claude overrides, the Ghostty theme file (`background`, `palette = 0` through `15`), and the iTerm2 background components within 0.001.
- Status line: a Claude-shaped payload and a Cursor-shaped payload that both include directory, branch-capable cwd, and `used_percentage`. Output contains emoji, name, idle phrase, folder, and percent. A payload missing branch and context omits those segments. Non-JSON stdin still prints the idle line and exits 0. `COLUMNS=20` keeps the mark and drops the tail.
- Install against `--home`: unrelated keys in both settings files survive. The first install creates one `.themes-bak`. The second does not replace it. A foreign `statusLine.command` is left in place. An unparseable settings file exits 2 with the file unchanged. A missing plugin command path still leaves the Claude theme file and the status-line script on disk.
- `themes use` against `--home` writes `active.json`, `defaultTheme`, `custom:<id>`, an assign file for a fake session, and the Ghostty `theme =` line when the Ghostty directory was created in the fixture.

Human check, once, not a CI gate: `themes use spock` in Ghostty or iTerm2, then open Claude Code and Cursor CLI. Palette and status line match. The pixel banner shows when the Ambiance plugin is installed. Cursor's built-in footer is replaced by this status line. Claude Code keeps its footer badges and adds this row.

## Out of scope

- Shipping or reimplementing Ambiance, its shaders, or its desktop app
- Sound files, persona enabled by the installer, per-repo theme files
- Cursor accent tokens, Apple Terminal profiles, Windows Terminal fragments
- Gallery submission
- Guessing an in-flight turn in the status line
