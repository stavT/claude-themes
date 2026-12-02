from themes_cli.terminal_theme import ghostty_body, iterm_guid, iterm_profile, osc_payload
from themes_cli.theme import Theme


def _theme() -> Theme:
    return Theme(
        id="spock",
        name="Spock",
        emoji="🖖",
        tagline="Logic in a dark console",
        raw={
            "terminal": {
                "background": "#0B1020",
                "foreground": "#D6E4F0",
                "cursorColor": "#7EB6D9",
                "selectionBackground": "#243549",
                "black": "#1B2131",
                "red": "#E06B6B",
                "green": "#7DCEA0",
                "yellow": "#E6C36A",
                "blue": "#7EB6D9",
                "purple": "#B7A4E0",
                "cyan": "#8FD0D0",
                "white": "#D6E4F0",
                "brightBlack": "#6B6F79",
                "brightRed": "#EB9F9F",
                "brightGreen": "#AADFC1",
                "brightYellow": "#EFD89E",
                "brightBlue": "#ABD0E6",
                "brightPurple": "#D0C4EB",
                "brightCyan": "#B6E0E0",
                "brightWhite": "#FFFFFF",
            }
        },
    )


def test_ghostty_palette_ends_at_15():
    body = ghostty_body(_theme())
    assert "background = #0B1020" in body
    assert "palette = 0=#1B2131" in body
    assert "palette = 15=#FFFFFF" in body
    assert "selection-foreground = #D6E4F0" in body


def test_iterm_background_components_and_stable_guid():
    profile = iterm_profile(_theme())
    assert profile["Name"] == "Spock"
    assert profile["Guid"] == iterm_guid("spock")
    red = profile["Background Color"]["Red Component"]
    assert abs(red - (0x0B / 255)) < 0.001
    assert profile["Ansi 1 Color"]["Color Space"] == "sRGB"


def test_osc_sets_background():
    payload = osc_payload(_theme())
    assert "\033]11;#0B1020\033\\" in payload
    assert "\033]4;15;#FFFFFF\033\\" in payload
