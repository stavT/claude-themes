from themes_cli.color import mix
from themes_cli.theme import Theme


def claude_document(theme: Theme) -> dict:
    colors = theme.raw["colors"]
    terminal = theme.raw["terminal"]
    accent = colors["accent"]
    secondary = colors["secondary"]
    muted = colors["muted"]
    background = terminal["background"]
    green = terminal["green"]
    red = terminal["red"]
    return {
        "name": theme.name,
        "base": "dark",
        "overrides": {
            "claude": accent,
            "promptBorder": accent,
            "briefLabelClaude": accent,
            "rate_limit_fill": accent,
            "claudeShimmer": mix(accent, "#FFFFFF", 0.35),
            "promptBorderShimmer": mix(accent, "#FFFFFF", 0.35),
            "text": terminal["foreground"],
            "inverseText": background,
            "inactive": muted,
            "subtle": muted,
            "rate_limit_empty": muted,
            "suggestion": secondary,
            "permission": secondary,
            "planMode": secondary,
            "briefLabelYou": secondary,
            "permissionShimmer": mix(secondary, "#FFFFFF", 0.35),
            "success": green,
            "error": red,
            "warning": terminal["yellow"],
            "diffAdded": mix(green, background, 0.75),
            "diffRemoved": mix(red, background, 0.75),
            "diffAddedWord": mix(green, background, 0.55),
            "diffRemovedWord": mix(red, background, 0.55),
            "userMessageBackground": terminal["selectionBackground"],
        },
    }
