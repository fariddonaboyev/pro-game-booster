"""Active.sav binar faylini tahrirlash — FPS, grafika, stil.
MK-PUBG-Mobile-Tool da isbotlangan usul asosida."""

INT_PROP_SUFFIX = b'\x00\x0c\x00\x00\x00IntProperty\x00\x04\x00\x00\x00\x00\x00\x00\x00\x00'

FPS_MAP = {
    "Low (20)": b"\x02",
    "Medium (25)": b"\x03",
    "High (30)": b"\x04",
    "Ultra (40)": b"\x05",
    "Extreme (60)": b"\x06",
    "Extreme+ (90)": b"\x07",
    "Ultra Extreme (120)": b"\x08",
}

GRAPHICS_MAP = {
    "Super Smooth": b'\x01',
    "Smooth": b'\x02',
    "Balanced": b'\x03',
    "HD": b'\x04',
    "HDR": b'\x05',
    "Ultra HD": b'\x06',
}

STYLE_MAP = {
    "Classic": b'\x01',
    "Colorful": b'\x02',
    "Realistic": b'\x03',
    "Soft": b'\x04',
    "Movie": b'\x06',
}


def _set_prop(content: bytes, name: str, value: bytes) -> bytes:
    header = name.encode('utf-8') + INT_PROP_SUFFIX
    before, sep, after = content.partition(header)
    if not sep:
        return content
    after = value + after[1:]
    return before + sep + after


def set_fps(content: bytes, fps_label: str) -> bytes:
    val = FPS_MAP.get(fps_label)
    if val is None:
        return content
    for prop in ("FPSLevel", "BattleFPS", "LobbyFPS"):
        content = _set_prop(content, prop, val)
    return content


def set_graphics(content: bytes, graphics_label: str) -> bytes:
    val = GRAPHICS_MAP.get(graphics_label, b'\x01')
    for prop in ("ArtQuality", "LobbyRenderQuality", "BattleRenderQuality"):
        content = _set_prop(content, prop, val)
    return content


def set_style(content: bytes, style_label: str) -> bytes:
    val = STYLE_MAP.get(style_label)
    if val:
        content = _set_prop(content, "BattleRenderStyle", val)
    return content
