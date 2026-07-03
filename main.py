"""Entry point. Wires content + engine + UI into a playable combat loop.

Run:  python main.py
Controls: press a card's number to play it, [e] to end turn, [q] to quit.
"""
import random
import sys

import readchar

from game.content import load_cards, load_enemies, make_enemy, build_starter_deck
from game.engine import GameState, start_player_turn, end_player_turn, play_card, \
    enemy_turn, is_combat_over
from game.models import Player
from game.run import default_run, NodeType
from game.ui import renderer


def setup_run(seed: int | None = None) -> tuple[GameState, dict]:
    if seed is not None:
        random.seed(seed)
    cards = load_cards()
    enemies = load_enemies()
    player = Player(name="Hero", max_hp=70)
    state = GameState(player=player, deck=build_starter_deck(cards), seed=seed)
    return state, enemies


def run_combat(state: GameState, enemy) -> bool:
    """Play one combat to the finish. Returns True if the player won."""
    player = state.player
    state.fresh_combat_piles()
    combat_log: list[str] = []

    renderer.begin_combat()
    try:
        renderer.announce(f"A {enemy.name} blocks your path!", "bold yellow")

        while not is_combat_over(player, enemy):
            start_player_turn(player)
            upcoming = enemy.moves[enemy._move_index % len(enemy.moves)] if enemy.moves else None

            # Player acts until they end their turn or the fight ends.
            while True:
                renderer.render_combat(player, enemy, intent=upcoming, log_lines=combat_log)
                key = readchar.readkey()

                if key == "q":
                    sys.exit(0)
                if key == "e":
                    break
                if key.isdigit():
                    idx = int(key) - 1
                    if 0 <= idx < len(player.hand):
                        before = enemy.hp
                        combat_log.extend(play_card(player, enemy, player.hand[idx]))
                        renderer.animate_attack("enemy", enemy, before - enemy.hp)
                    else:
                        combat_log.append("No card in that slot.")
                if is_combat_over(player, enemy):
                    break

            if is_combat_over(player, enemy):
                break

            end_player_turn(player)
            if enemy.alive:
                renderer.render_combat(player, enemy, intent=upcoming, log_lines=combat_log)
                renderer.flash_intent(enemy)
                before = player.hp
                combat_log.extend(enemy_turn(player, enemy))
                renderer.animate_attack("player", player, before - player.hp)

        won = player.alive
        renderer.announce("Victory!" if won else "You have fallen...",
                          "bold green" if won else "bold red")
    finally:
        renderer.end_combat()
    return won


def main() -> None:
    state, enemies = setup_run(seed=None)
    renderer.announce("=== TERMINAL ROGUELIKE DECKBUILDER ===", "bold cyan")

    for node in default_run():
        if node.type in (NodeType.COMBAT, NodeType.ELITE, NodeType.BOSS):
            enemy = make_enemy(enemies[node.enemy_key])
            if not run_combat(state, enemy):
                return
        elif node.type == NodeType.REST:
            heal = state.player.max_hp // 3
            state.player.hp = min(state.player.max_hp, state.player.hp + heal)
            renderer.announce(f"\nYou rest and recover {heal} HP.\n", "green")

    renderer.announce("\nYou cleared the run! 🎉", "bold cyan")


if __name__ == "__main__":
    main()
