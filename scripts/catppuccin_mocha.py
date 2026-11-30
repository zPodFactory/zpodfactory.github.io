"""Catppuccin Mocha palette for zcli terminal SVG screenshots.

Used by prepare_zcli_svgs.py to recolor Rich terminal exports so CLI
screenshots match the site's dark (slate) theme.
"""

from __future__ import annotations

# Palette reference: https://catppuccin.com/palette (Mocha)
BASE = "#1e1e2e"
TEXT = "#cdd6f4"
BLUE = "#89b4fa"
SKY = "#89dceb"
TEAL = "#94e2d5"
GREEN = "#a6e3a1"
YELLOW = "#f9e2af"
PEACH = "#fab387"
RED = "#f38ba8"
PINK = "#f5c2e7"
MAUVE = "#cba6f7"
MAROON = "#eba0ac"
LAVENDER = "#b4befe"
SUBTEXT0 = "#a6adc8"
OVERLAY2 = "#9399b2"
OVERLAY1 = "#7f849c"
SURFACE2 = "#585b70"
SURFACE1 = "#45475a"
# Rich's "dim" text: TEXT blended 60/40 with BASE.
DIM_TEXT = "#878ca4"

# Rich DIMMED_MONOKAI (and legacy exports) -> Catppuccin Mocha.
ZCLI_COLOR_REMAP: dict[str, str] = {
    "#191919": BASE,
    "#b9bcba": TEXT,
    "#578fa4": BLUE,
    "#d7d700": YELLOW,
    "#af87ff": MAUVE,
    "#5f87ff": BLUE,
    "#879a3b": SUBTEXT0,
    "#5faf5f": GREEN,
    "#87afff": BLUE,
    "#d7af87": PEACH,
    "#afaf5f": YELLOW,
    "#ffafaf": RED,
    "#afd7d7": BLUE,
    "#855c8d": MAUVE,
    "#d75f5f": RED,
    "#af87af": MAUVE,
    "#005fff": BLUE,
    "#00afff": SKY,
    "#00ff87": GREEN,
    "#ff5f57": RED,
    "#febc2e": PEACH,
    "#28c840": GREEN,
    # xterm-256 greys and oranges some zcli styles use.
    "#808080": OVERLAY1,
    "#949494": OVERLAY2,
    "#5f5f5f": SURFACE2,
    "#d75f00": PEACH,
    "#d78700": PEACH,
    # Dimmed colors in older exports.
    "#787eaa": OVERLAY1,
    "#58585f": SURFACE2,
    "#9f809d": OVERLAY2,
    # Rich's default SVG export theme (SVG_EXPORT_THEME), for output captured
    # with Console.save_svg(): mapped to zcli's own CATPPUCCIN_MOCHA_TERMINAL,
    # ANSI color by ANSI color, as `zcli --output-svg` renders them.
    "#292929": BASE,
    "#c5c8c6": TEXT,
    "#868887": DIM_TEXT,
    "#4b4e55": SURFACE1,
    "#cc555a": RED,
    "#98a84b": GREEN,
    "#d0b344": YELLOW,
    "#608ab1": BLUE,
    "#98729f": MAUVE,
    "#68a0b3": BLUE,
    "#9a9b99": SURFACE2,
    "#ff2627": MAROON,
    "#00823d": GREEN,
    "#d08442": YELLOW,
    "#1984e9": BLUE,
    "#ff2c7a": MAUVE,
    "#398280": SKY,
    "#fdfdc5": SUBTEXT0,
    # zcli's own CATPPUCCIN_MOCHA_TERMINAL renders cyan (every table header)
    # as teal and magenta as pink. The site keeps the library list's look:
    # cyan is blue and magenta is mauve, so no capture uses teal or pink.
    TEAL: BLUE,
    PINK: MAUVE,
}

_ZCLI_REMAP: dict[str, str] = {}
for src, dst in ZCLI_COLOR_REMAP.items():
    _ZCLI_REMAP[src.lower()] = dst
    _ZCLI_REMAP[src.upper()] = dst


def apply_zcli_theme(svg: str) -> str:
    """Replace legacy Rich terminal hex colors with Catppuccin Mocha."""
    for src, dst in _ZCLI_REMAP.items():
        svg = svg.replace(src, dst)
    return svg
