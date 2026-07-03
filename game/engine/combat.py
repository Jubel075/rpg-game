"""Combat loop and card/pile mechanics.

Kept UI-agnostic on purpose: this module mutates state and returns log strings.
The renderer decides how to display them, so you could swap Rich for Textual
(or a test harness) without touching combat logic.
"""
import random

from ..models import Player, Enemy, Card, Target, EffectKind
from .effect_resolver import apply_effect, deal_damage


def draw_cards(player: Player, n: int) -> None:
    for _ in range(n):
        if not player.draw_pile:
            if not player.discard_pile:
                return  # nothing left to draw
            player.draw_pile = player.discard_pile
            player.discard_pile = []
            random.shuffle(player.draw_pile)
        player.hand.append(player.draw_pile.pop())


def start_player_turn(player: Player) -> None:
    player.block = 0
    player.energy = player.max_energy
    draw_cards(player, 5)


def end_player_turn(player: Player) -> None:
    player.discard_pile.extend(player.hand)
    player.hand.clear()
    player.tick_statuses()


def play_card(player: Player, enemy: Enemy, card: Card) -> list[str]:
    """Play a card from hand. Returns log lines. No-op list if it can't be played."""
    if card not in player.hand:
        return ["That card isn't in your hand."]
    if card.cost > player.energy:
        return [f"Not enough energy for {card.name} (need {card.cost})."]

    player.energy -= card.cost
    target = enemy if card.target == Target.ENEMY else player
    for effect in card.effects:
        apply_effect(effect, source=player, target=target, player=player)

    player.hand.remove(card)
    player.discard_pile.append(card)
    return [f"You played {card.name}."]


def enemy_turn(player: Player, enemy: Enemy) -> list[str]:
    log: list[str] = []
    enemy.block = 0
    intent = enemy.next_intent()
    kind = intent.get("kind", "damage")
    amount = intent.get("amount", 0)

    if kind == "damage":
        before = player.hp
        deal_damage(enemy, player, amount)
        log.append(f"{enemy.name} attacks for {before - player.hp} damage.")
    elif kind == "block":
        enemy.block += amount
        log.append(f"{enemy.name} braces ({amount} block).")
    elif kind == "weak":
        player.add_status("weak", amount)
        log.append(f"{enemy.name} weakens you.")
    else:
        log.append(f"{enemy.name} does nothing.")

    enemy.tick_statuses()
    return log


def is_combat_over(player: Player, enemy: Enemy) -> bool:
    return not player.alive or not enemy.alive
