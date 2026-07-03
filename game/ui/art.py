"""ASCII art and glyph constants — the *content* of the look.

Kept apart from renderer.py so that file stays about layout, not drawing. To
give a new enemy a face, add an entry to ENEMY_SPRITES keyed by its name; unknown
enemies fall back to DEFAULT_ENEMY, so nothing ever renders blank.
"""
from ..models import CardType, Enemy

# --- Sprites -----------------------------------------------------------------
# Multi-line strings. Keep them rectangular-ish; the renderer centers them.

HERO_SPRITE = r"""
   ___
  /. .\
  \_-_/
 <|   |>
  /| |\
  d   b
""".strip("\n")

DEFAULT_ENEMY = r"""
  ?????
 ( x_x )
  )   (
 /largh\
""".strip("\n")

ENEMY_SPRITES: dict[str, str] = {
    "Jaw Worm": r"""
   _______
  /  ^ ^  \
 | (  o o ) |
  \  \_v_/ /
   \\_____//
    >VVVVV<
""".strip("\n"),
    "Cultist": r"""
    ,-^-.
   ( @_@ )
    )   (
   /|>|<|\
  ' |_|_| '
     | |
""".strip("\n"),
}


def sprite_for(enemy: Enemy) -> str:
    """The sprite for an enemy, or a generic fallback."""
    return ENEMY_SPRITES.get(enemy.name, DEFAULT_ENEMY)


# --- Glyphs ------------------------------------------------------------------
ENERGY_PIP = "◆"
ENERGY_EMPTY = "◇"
BLOCK_GLYPH = "⛊"

CARD_ICONS: dict[CardType, str] = {
    CardType.ATTACK: "⚔",
    CardType.SKILL: "⛨",
    CardType.POWER: "✦",
}

# status name -> (glyph, rich color)
STATUS_GLYPHS: dict[str, tuple[str, str]] = {
    "weak": ("☠", "magenta"),
    "vulnerable": ("▼", "red"),
    "strength": ("⬆", "yellow"),
}

# enemy intent kind -> (glyph, rich color)
INTENT_ICONS: dict[str, tuple[str, str]] = {
    "damage": ("⚔", "red"),
    "block": ("⛊", "cyan"),
    "weak": ("☠", "magenta"),
}


def card_icon(card_type: CardType) -> str:
    return CARD_ICONS.get(card_type, "•")
