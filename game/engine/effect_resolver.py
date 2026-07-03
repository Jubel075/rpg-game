"""Effect resolution: the one place that knows how each EffectKind works.

This is the payoff of the data-driven design. Cards and enemy moves are just
lists of (kind, amount); this module turns them into state changes. Add a new
mechanic here once, and every card that references it works.
"""
import math

from ..models import Entity, EffectKind, Player
from ..models.card import Effect


def compute_damage(attacker: Entity, target: Entity, base: int) -> int:
    dmg = base
    if attacker.has("weak"):
        dmg = math.floor(dmg * 0.75)
    if target.has("vulnerable"):
        dmg = math.floor(dmg * 1.5)
    return max(0, dmg)


def deal_damage(attacker: Entity, target: Entity, base: int) -> None:
    dmg = compute_damage(attacker, target, base)
    absorbed = min(target.block, dmg)
    target.block -= absorbed
    target.hp -= (dmg - absorbed)


def apply_effect(effect: Effect, source: Entity, target: Entity,
                 player: Player | None = None) -> None:
    """Apply a single effect from `source` aimed at `target`."""
    kind, amount = effect.kind, effect.amount

    if kind == EffectKind.DAMAGE:
        deal_damage(source, target, amount)
    elif kind == EffectKind.BLOCK:
        source.block += amount
    elif kind == EffectKind.WEAK:
        target.add_status("weak", amount)
    elif kind == EffectKind.VULNERABLE:
        target.add_status("vulnerable", amount)
    elif kind == EffectKind.HEAL:
        source.hp = min(source.max_hp, source.hp + amount)
    elif kind == EffectKind.DRAW:
        if player is not None:
            from .combat import draw_cards  # local import avoids cycle
            draw_cards(player, amount)
    else:
        raise ValueError(f"Unknown effect kind: {kind}")
