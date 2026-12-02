<p align="center">
  <img src="docs/banner.png" alt="claude-themes banner. A chunky orange pixel title sits beside five staggered cards: Spock, Great Wave, Rebel, Dune, and Drone." width="1280">
</p>

### Give every Claude Code session its own world, so you always know which one you're in.

[Install](#install) · [Themes](#themes) · [Make your own](#make-your-own) · [Details](docs/THEMES.md)

<p align="center">
  <img src="docs/showcase.png" alt="Five Terminal.app windows. Each one is the theme wallpaper with the real status line painted on it." width="1280">
</p>

Terminal.app, with the profile's darkened wallpaper. Terminal.app can show that image full-bleed, but it cannot tint a photo, so the profile uses a darkened copy. Ghostty uses the original photograph.

## Install

```bash
claude plugin marketplace add stavT/claude-themes
claude plugin install theme@claude-themes
```

Quit and reopen Claude Code, then `/theme:set spock`. Restart once more to see colors and the status line. In Terminal.app, open a new window for the profile. Claude Code's built-in welcome mascot can't be replaced; the theme mascot shows in the status line. `custom:spock` is a real Claude Code theme: `~/.claude/themes/spock.json`.

Already installed: `claude plugin marketplace update claude-themes`, then `claude plugin update theme@claude-themes`, then restart. `/theme:set restore` puts Terminal.app back on the saved profile.

## Themes

| | Theme | |
| --- | --- | --- |
| <img src="docs/previews/spock-mascot.png" alt="" width="96"> | **🖖 Spock** — Science on the bridge | `/theme:set spock` |
| <img src="docs/previews/great-wave-mascot.png" alt="" width="96"> | **🌊 Great Wave** — Under the curl | `/theme:set great-wave` |
| <img src="docs/previews/rebel-mascot.png" alt="" width="96"> | **✨ Rebel** — One pass over a pale moon | `/theme:set rebel` |
| <img src="docs/previews/dune-mascot.png" alt="" width="96"> | **🏜️ Dune** — A sealed suit on the ridge | `/theme:set dune` |
| <img src="docs/previews/drone-mascot.png" alt="" width="96"> | **🚁 Drone** — Autonomy online | `/theme:set drone` |

Windows, spinner verbs, and the project-file options are in [docs/THEMES.md](docs/THEMES.md).

## Make your own

A theme is one world: photograph, mascot, palette, tagline, quotes, spinner verbs, footer, and moods. The checklist is [docs/subject-checklist.md](docs/subject-checklist.md). The fields are [docs/theme.schema.json](docs/theme.schema.json). How the pieces fit is in [docs/THEMES.md](docs/THEMES.md).

## Credits and license

MIT. Photograph credits and mascot notes are in [docs/CREDITS.md](docs/CREDITS.md).

This pack is unofficial. It is not affiliated with or endorsed by Paramount, CBS, the BBC, Lucasfilm, the Dune rights holders, or Anthropic. Star Trek and the USS Enterprise are trademarks of Paramount and CBS. Claude and Claude Code are trademarks of Anthropic.
