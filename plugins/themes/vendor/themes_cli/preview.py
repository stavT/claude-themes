from themes_cli.theme import Theme


def _rgb(hex_color: str) -> tuple[int, int, int]:
    raw = hex_color.lstrip("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))


def preview_text(theme: Theme) -> str:
    palette = theme.raw["pixelArt"]["palette"]
    lines = []
    for frame in theme.raw["pixelArt"]["frames"]:
        for row in frame:
            chunks = []
            for char in row:
                if char == ".":
                    chunks.append(" ")
                else:
                    red, green, blue = _rgb(palette[char])
                    chunks.append(f"\033[38;2;{red};{green};{blue}m█\033[0m")
            lines.append("".join(chunks))
        lines.append("")
    terminal = theme.raw["terminal"]
    colors = theme.raw["colors"]
    for label, hex_color in (
        ("background", terminal["background"]),
        ("foreground", terminal["foreground"]),
        ("accent", colors["accent"]),
        ("secondary", colors["secondary"]),
    ):
        red, green, blue = _rgb(hex_color)
        lines.append(f"{label} \033[38;2;{red};{green};{blue}m██\033[0m {hex_color}")
    return "\n".join(lines)
