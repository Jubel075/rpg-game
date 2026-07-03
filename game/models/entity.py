"""Combat entities: a shared base plus Player and Enemy."""
from dataclasses import dataclass, field

from .card import Card


@dataclass
class Entity:
    name: str
    max_hp: int
    hp: int = 0
    block: int = 0
    # status name -> stacks (e.g. {"weak": 2, "vulnerable": 1})
    statuses: dict[str, int] = field(default_factory=dict)

    def __post_init__(self):
        if self.hp == 0:
            self.hp = self.max_hp

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def add_status(self, name: str, amount: int) -> None:
        self.statuses[name] = self.statuses.get(name, 0) + amount

    def has(self, name: str) -> bool:
        return self.statuses.get(name, 0) > 0

    def tick_statuses(self) -> None:
        """Decrement every status by 1 at end of the entity's turn."""
        for name in list(self.statuses):
            self.statuses[name] -= 1
            if self.statuses[name] <= 0:
                del self.statuses[name]


@dataclass
class Player(Entity):
    max_energy: int = 3
    energy: int = 3
    draw_pile: list[Card] = field(default_factory=list)
    hand: list[Card] = field(default_factory=list)
    discard_pile: list[Card] = field(default_factory=list)


@dataclass
class Enemy(Entity):
    # A simple scripted intent loop: each turn picks the next move, cycling.
    moves: list[dict] = field(default_factory=list)
    _move_index: int = 0

    def next_intent(self) -> dict:
        if not self.moves:
            return {"kind": "damage", "amount": 0}
        move = self.moves[self._move_index % len(self.moves)]
        self._move_index += 1
        return move
