# CLI themes

Five original themes for Claude Code and Cursor CLI: Spock, TARDIS, Rebel, Dune, and Monolith. Each theme shares one palette, one pixel banner, and one painted wallpaper. The `themes` command installs them and switches the active theme.

This pack is unofficial. It is not affiliated with Paramount, the BBC, Lucasfilm, or the Dune rights holders. The wording and pictures are original.

## Commands

- `themes list` prints the emoji, id, display name, and tagline of each theme.
- `themes install` copies the themes, writes the Claude Code and terminal palettes, and attaches the shared status line. It leaves the active theme unchanged.
- `themes use <id>` points the installed adapters at that theme.
- `themes preview <id>` prints the four pixel frames and the palette swatches. It writes nothing.

`install` and `use` take `--home` when you want a directory other than the user home. From a checkout the same commands run as `python3 -m themes_cli`.

Theme ids: `spock`, `tardis`, `rebel`, `dune`, `monolith`. Persona text is stored with each theme and left off.
