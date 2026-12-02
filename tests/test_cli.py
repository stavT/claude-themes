from themes_cli.cli import main


def test_list_prints_theme_id(tmp_path, monkeypatch, capsys):
    pack = tmp_path / "pack" / "spock"
    pack.mkdir(parents=True)
    (pack / "theme.json").write_text(
        '{"id":"spock","name":"Spock","emoji":"🖖","tagline":"Logic in a dark console"}'
    )
    monkeypatch.setenv("THEMES_PACK", str(tmp_path / "pack"))
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "spock" in out
    assert "Spock" in out


def test_preview_paints_palette_letter():
    from themes_cli.preview import preview_text
    from themes_cli.theme import Theme

    theme = Theme(
        id="spock",
        name="Spock",
        emoji="🖖",
        tagline="Logic in a dark console",
        raw={
            "colors": {"accent": "#7EB6D9", "secondary": "#C4A574"},
            "terminal": {"background": "#0B1020", "foreground": "#D6E4F0"},
            "pixelArt": {"palette": {"b": "#7EB6D9"}, "frames": [["b."]]},
        },
    )
    text = preview_text(theme)
    assert "\033[38;2;126;182;217m█\033[0m" in text
    assert "background" in text
