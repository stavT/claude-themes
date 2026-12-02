from themes_cli.color import contrast, mix


def test_mix_uppercase_hex():
    assert mix("#000000", "#FFFFFF", 0.35) == "#595959"


def test_contrast_known_pair():
    ratio = contrast("#D6E4F0", "#0B1020")
    assert ratio > 14
