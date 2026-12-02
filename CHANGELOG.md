# Changelog

## Unreleased

- `/theme:set` runs from the plugin alone. `themes use` installs the theme file and status line when they are missing, and it says to restart Claude Code.
- Plugin 0.2.1 vendors the theme package so a cached plugin install can switch themes. Update with `claude plugin marketplace update claude-themes` and `claude plugin update theme@claude-themes`.
- Plugin 0.2.2 draws a six-row status mascot with transparent pixels, and applies the Terminal.app profile on `themes use`.
- Plugin 0.2.3 rewrites a stale `~/.themes/statusline` and the Claude theme files on `themes use`.
- Plugin 0.2.4 writes the Terminal.app profile into Window Settings, paints the mascot on the profile background, and adds `themes restore`.
- Removed TARDIS, Monolith, and Jungle. The pack is Spock, Great Wave, Rebel, Dune, and Drone.
- Great Wave keeps the dim full-bleed print. The crest, the Rebel X-wing, and the Dune sandworm are larger original pixel drawings.
- Rebel, Dune, and Drone use the same window: a full-bleed public-domain photograph, a feathered scrim, and a small mascot. Rebel crosses Mimas in an original X-wing, Dune crosses the Namib dunes on a sandworm, and Drone holds over NASA desert fields.
- The README header is `docs/banner.png` (with `docs/banner-1280.png`): a night banner, a chunky orange pixel title, and five staggered theme cards.
- The README stays short. Full windows, spinner verbs, and the longer usage notes live in `docs/THEMES.md`. `docs/showcase.png` is the five windows in one grid.
- The Spock, Great Wave, Rebel, Dune, and Drone mascots are pixel art provided by the project author.
- Spock's banner is a viewscreen and a nebula behind the theme cards.
- The plugin command is `/theme:set`. The plugin name is `theme` and the command file is `set`, because `/theme` is Claude Code's built-in picker.

## 0.2.0

- Claude Code marketplace `claude-themes` and plugin `themes`, with `/themes:theme` and a user-level `/theme` command installed by `themes install`.
- Animated half-block banner in the status line. Styles: `full`, `compact`, `minimal`.
- Session label and a per-project `.claude-theme.json`.
- Status-line moods from Bash test hooks, plus an end-of-turn line.
- Themed `spinnerVerbs` on `themes use`. Persona stays off unless `themes persona enable`.
- Ghostty `custom-shader`, iTerm2 profile, and Terminal.app palette export. Timestamped backups and `themes uninstall`.
- Sixth theme, `jungle`, with a fireflies shader.

## 0.1.0

- `themes list`, `themes install`, `themes use`, and `themes preview`.
- Spock, TARDIS, Rebel, Dune, and Monolith.
