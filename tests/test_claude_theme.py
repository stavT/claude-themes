from themes_cli.claude_theme import claude_document
from themes_cli.color import mix
from themes_cli.theme import Theme


def test_claude_document_maps_accent_and_diff():
    theme = Theme(
        id="spock",
        name="Spock",
        emoji="🖖",
        tagline="Logic in a dark console",
        raw={
            "colors": {"accent": "#7EB6D9", "secondary": "#C4A574", "muted": "#7A8BA3"},
            "terminal": {
                "background": "#0B1020",
                "foreground": "#D6E4F0",
                "selectionBackground": "#243549",
                "red": "#E06B6B",
                "green": "#7DCEA0",
                "yellow": "#E6C36A",
            },
        },
    )
    doc = claude_document(theme)
    assert doc["base"] == "dark"
    assert doc["name"] == "Spock"
    assert doc["overrides"]["claude"] == "#7EB6D9"
    assert doc["overrides"]["claudeShimmer"] == mix("#7EB6D9", "#FFFFFF", 0.35)
    assert doc["overrides"]["diffAdded"] == mix("#7DCEA0", "#0B1020", 0.75)
    assert doc["overrides"]["userMessageBackground"] == "#243549"
