"""Load game content from JSON into model objects.

Separating content (data/*.json) from code means designers can add cards and
enemies without touching Python.
"""
import json
from pathlib import Path

from ..models import Card, Enemy

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_cards() -> dict[str, Card]:
    raw = json.loads((DATA_DIR / "cards.json").read_text())
    return {key: Card.from_dict(d) for key, d in raw.items()}


def load_enemies() -> dict[str, dict]:
    """Returns raw enemy templates; call make_enemy() to instantiate a fresh one."""
    return json.loads((DATA_DIR / "enemies.json").read_text())


def make_enemy(template: dict) -> Enemy:
    return Enemy(
        name=template["name"],
        max_hp=template["max_hp"],
        moves=list(template["moves"]),
    )


def build_starter_deck(cards: dict[str, Card]) -> list[Card]:
    """A classic starter: 5 Strikes, 4 Defends, 1 Bash. Fresh copies each."""
    import copy
    deck: list[Card] = []
    deck += [copy.deepcopy(cards["strike"]) for _ in range(5)]
    deck += [copy.deepcopy(cards["defend"]) for _ in range(4)]
    deck += [copy.deepcopy(cards["bash"])]
    return deck
