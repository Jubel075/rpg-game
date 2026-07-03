"""Cards as data, not code.

A card is a cost + a target + a list of small effects. Adding a new card is
adding data (here or in data/cards.json), never new control flow.
"""
from dataclasses import dataclass, field

from .enums import Target, CardType, EffectKind


@dataclass
class Effect:
    kind: EffectKind
    amount: int


@dataclass
class Card:
    name: str
    cost: int
    type: CardType
    target: Target
    effects: list[Effect] = field(default_factory=list)
    description: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> "Card":
        return cls(
            name=d["name"],
            cost=d["cost"],
            type=CardType(d["type"]),
            target=Target(d["target"]),
            effects=[Effect(EffectKind(e["kind"]), e["amount"]) for e in d["effects"]],
            description=d.get("description", ""),
        )
