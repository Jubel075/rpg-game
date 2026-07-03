# Terminal Roguelike Deckbuilder

A small, data-driven roguelike deckbuilder for the terminal (think Slay the
Spire, in text). Built to be extended: cards and enemies are **data**, not code.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # optional
pip install -r requirements.txt
python main.py        # play
pytest                # run the combat tests
```

Controls: number keys play the matching card, `e` ends your turn, `q` quits.

## Project layout

```
rpg_deckbuilder/
├── main.py                  # entry point: wires content + engine + UI
├── requirements.txt
├── game/
│   ├── models/              # pure data structures (no logic, no I/O)
│   │   ├── enums.py         #   Target, CardType, EffectKind
│   │   ├── card.py          #   Card + Effect
│   │   └── entity.py        #   Entity, Player, Enemy
│   ├── engine/              # rules: how state changes (UI-agnostic)
│   │   ├── effect_resolver.py  #  the one place each effect is implemented
│   │   ├── combat.py           #  turns, piles, playing cards
│   │   └── game_state.py       #  overall run state
│   ├── content/             # load JSON content into model objects
│   │   └── loader.py
│   ├── data/                # the actual content — edit these freely
│   │   ├── cards.json
│   │   └── enemies.json
│   ├── ui/                  # all Rich rendering, isolated here
│   │   └── renderer.py
│   └── run/                 # map / run progression (currently a stub)
│       └── map.py
└── tests/
    └── test_combat.py
```

## The core idea: cards are data

A card is a cost, a target, and a list of small effects. Resolving it just
loops over those effects and applies each one. So **adding a card means adding
data**, not writing new logic:

```json
"bash": {
  "name": "Bash", "cost": 2, "type": "attack", "target": "enemy",
  "effects": [
    {"kind": "damage", "amount": 8},
    {"kind": "vulnerable", "amount": 2}
  ],
  "description": "Deal 8 damage. Apply 2 Vulnerable."
}
```

To add a brand-new *mechanic* (e.g. "poison"), you add one `EffectKind` and one
branch in `effect_resolver.py` — then every card that references it works.

## Where to take it next

- **More effects:** poison, strength, energy gain, multi-hit, card exhaust.
- **Real map:** make `run/map.py` generate a branching graph with shops, rests,
  elites, and a boss.
- **Card rewards:** after each combat, offer a choice of cards to add to the deck.
- **Relics / items:** persistent modifiers that hook into combat events.
- **Save/load:** dump `GameState` to JSON between nodes.
- **Go interactive:** swap `ui/renderer.py` for a Textual app with live,
  redrawing screens and mouse support — the engine doesn't change.
```
