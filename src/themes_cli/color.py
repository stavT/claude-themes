def mix(a: str, b: str, t: float) -> str:
    def channel(hex_color: str, index: int) -> int:
        return int(hex_color.lstrip("#")[index : index + 2], 16)

    values = [
        round(channel(a, index) * (1 - t) + channel(b, index) * t) for index in (0, 2, 4)
    ]
    return "#{:02X}{:02X}{:02X}".format(*values)


def _linear(channel: int) -> float:
    value = channel / 255
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def contrast(a: str, b: str) -> float:
    def luminance(hex_color: str) -> float:
        raw = hex_color.lstrip("#")
        red, green, blue = (int(raw[i : i + 2], 16) for i in (0, 2, 4))
        return 0.2126 * _linear(red) + 0.7152 * _linear(green) + 0.0722 * _linear(blue)

    left, right = luminance(a), luminance(b)
    high, low = max(left, right), min(left, right)
    return (high + 0.05) / (low + 0.05)
