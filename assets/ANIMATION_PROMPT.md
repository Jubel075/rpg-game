# Animation Asset Prompt

## Priority: Hero (player character)

The Hero appears in **every** combat and is the player's avatar. Animating it first gives the biggest visual payoff.

Current sprite for reference (in `game/ui/art.py`):

```
   ___
  /. .\
  \_-_/
 <|   |>
  /| |\
  d   b
```

## What to generate

Create **4 ASCII animation frame-sets** for the Hero, each as a multi-line string:

| Animation | Frames | Purpose |
|-----------|--------|---------|
| `idle` | 2-3 | Gentle breathing/standing, looped each render |
| `attack` | 3-4 | Weapon swing / lunge forward |
| `block` | 2-3 | Raising a shield / bracing |
| `hurt` | 1-2 | Flinching from a hit |

Each frame should be the same dimensions so they swap cleanly. Keep the style consistent with the existing art (box-drawing characters `/\|-_<>`, simple lines).

## How it'll be consumed

The renderer will cycle `idle` frames each render tick. On actions it will play the appropriate sequence once, then return to `idle`. The `assets/` folder will hold the raw frames; a future code change will load them and plumb them into the renderer.

## Second priority (optional): Jaw Worm

If you want more, the Jaw Worm appears in 2/3 encounters:

```
   _______
  /  ^ ^  \
 | (  o o ) |
  \  \_v_/ /
   \\_____//
    >VVVVV<
```

Same frame-set: `idle`, `attack`, `block`, `hurt`.
