"""Top-level run state. Holds the player's persistent deck and run progress.

In a full game this also tracks gold, relics, the current map node, etc.
"""
from dataclasses import dataclass, field

from ..models import Player, Card


@dataclass
class GameState:
    player: Player
    deck: list[Card] = field(default_factory=list)  # the persistent master deck
    floor: int = 0
    seed: int | None = None

    def fresh_combat_piles(self) -> None:
        """Reset hand/draw/discard from the master deck before a fight."""
        import random
        self.player.hand.clear()
        self.player.discard_pile.clear()
        self.player.draw_pile = list(self.deck)
        random.shuffle(self.player.draw_pile)
