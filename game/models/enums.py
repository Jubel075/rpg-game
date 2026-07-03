"""Core enumerations. Keeping these centralized avoids magic strings."""
from enum import Enum


class Target(str, Enum):
    ENEMY = "enemy"
    SELF = "self"


class CardType(str, Enum):
    ATTACK = "attack"
    SKILL = "skill"
    POWER = "power"


class EffectKind(str, Enum):
    DAMAGE = "damage"
    BLOCK = "block"
    WEAK = "weak"          # target deals less damage
    VULNERABLE = "vulnerable"  # target takes more damage
    DRAW = "draw"
    HEAL = "heal"
