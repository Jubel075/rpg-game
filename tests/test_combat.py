"""Combat math is pure logic — exactly the kind of thing worth unit-testing.

Run with:  pytest
"""
from game.models import Player, Enemy, Card, Effect, EffectKind, Target, CardType
from game.engine import play_card, compute_damage, start_player_turn
from game.engine.effect_resolver import deal_damage


def make_player():
    return Player(name="Hero", max_hp=70)


def make_enemy():
    return Enemy(name="Dummy", max_hp=30, moves=[{"kind": "damage", "amount": 5}])


def test_damage_reduced_by_block():
    p, e = make_player(), make_enemy()
    e.block = 4
    deal_damage(p, e, 10)
    assert e.block == 0
    assert e.hp == 30 - 6  # 10 dmg, 4 absorbed


def test_vulnerable_increases_damage():
    p, e = make_player(), make_enemy()
    e.add_status("vulnerable", 1)
    assert compute_damage(p, e, 10) == 15  # 10 * 1.5


def test_weak_reduces_damage():
    p, e = make_player(), make_enemy()
    p.add_status("weak", 1)
    assert compute_damage(p, e, 10) == 7  # floor(10 * 0.75)


def test_play_card_spends_energy_and_deals_damage():
    p, e = make_player(), make_enemy()
    p.energy = 3
    strike = Card("Strike", 1, CardType.ATTACK, Target.ENEMY,
                  [Effect(EffectKind.DAMAGE, 6)])
    p.hand.append(strike)
    play_card(p, e, strike)
    assert p.energy == 2
    assert e.hp == 24
    assert strike in p.discard_pile


def test_cannot_play_without_energy():
    p, e = make_player(), make_enemy()
    p.energy = 0
    strike = Card("Strike", 1, CardType.ATTACK, Target.ENEMY,
                  [Effect(EffectKind.DAMAGE, 6)])
    p.hand.append(strike)
    play_card(p, e, strike)
    assert e.hp == 30  # unchanged
    assert strike in p.hand
