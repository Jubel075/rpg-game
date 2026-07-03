"""All Rich rendering lives here, isolated from game logic.

The combat screen is drawn as ONE renderable redrawn in place via `rich.Live`
(alternate screen, so nothing scrolls). Animation helpers recompose that same
frame across a few timed frames. Swap this file out to change the entire look
(or move to Textual) without touching the engine.
"""
import time

from rich.align import Align
from rich.console import Console, Group
from rich.columns import Columns
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

from . import art
from ..models import Player, Enemy

console = Console()

# Tweak to taste; set to 0 to disable all motion.
ANIMATION_SPEED = 1.0

# The active full-screen combat display, plus the latest state to redraw from.
_live: Live | None = None
_ctx: dict = {}


# --- combat session ----------------------------------------------------------
def begin_combat() -> None:
    """Enter the alternate-screen live display for a fight."""
    global _live
    if _live is None:
        _live = Live(console=console, screen=True, auto_refresh=False)
        _live.start()


def end_combat() -> None:
    """Leave the alternate screen, restoring the normal terminal."""
    global _live
    if _live is not None:
        _live.stop()
        _live = None


def _refresh(group: Group) -> None:
    if _live is not None:
        _live.update(group)
        _live.refresh()


def _sleep(seconds: float) -> None:
    if ANIMATION_SPEED > 0:
        time.sleep(seconds * ANIMATION_SPEED)


# --- small render helpers ----------------------------------------------------
def hp_bar(cur: int, mx: int, width: int = 16, color: str = "green") -> Text:
    cur = max(0, cur)
    filled = round(width * cur / mx) if mx > 0 else 0
    filled = min(width, filled)
    bar = Text()
    bar.append("█" * filled, style=color)
    bar.append("░" * (width - filled), style="bright_black")
    bar.append(f" {cur}/{mx}", style="bold")
    return bar


def _status_glyphs(entity) -> Text:
    out = Text()
    for name, stacks in entity.statuses.items():
        glyph, color = art.STATUS_GLYPHS.get(name, ("•", "white"))
        out.append(f"{glyph}{stacks} ", style=color)
    return out


def _indent(sprite: str, shake: int) -> str:
    if shake <= 0:
        return sprite
    pad = " " * shake
    return "\n".join(pad + line for line in sprite.splitlines())


def _intent_text(intent: dict | None) -> Text:
    if not intent:
        return Text("")
    kind = intent.get("kind", "")
    glyph, color = art.INTENT_ICONS.get(kind, ("…", "white"))
    t = Text("Intent ", style="bold")
    t.append(glyph + " ", style=color)
    if kind == "damage":
        t.append(str(intent.get("amount", "")), style=f"bold {color}")
    else:
        t.append(kind, style=color)
    return t


def _enemy_panel(enemy: Enemy, intent, *, flash: bool, shake: int, hp: int) -> Panel:
    border = "bright_white" if flash else "red"
    body = Group(
        Align.center(Text(_indent(art.sprite_for(enemy), shake),
                          style="red" if not flash else "bold bright_white")),
        Align.center(hp_bar(hp, enemy.max_hp, color="red")),
        Align.center(Text.assemble(
            (f"{art.BLOCK_GLYPH} {enemy.block}   ", "cyan"), _status_glyphs(enemy))),
        Align.center(_intent_text(intent)),
    )
    return Panel(body, title=f"[bold]{enemy.name}", border_style=border)


def _player_panel(player: Player, *, flash: bool, shake: int, hp: int) -> Panel:
    border = "bright_white" if flash else "green"
    pips = (art.ENERGY_PIP * player.energy
            + art.ENERGY_EMPTY * (player.max_energy - player.energy))
    stats = Text.assemble(
        (f"{art.BLOCK_GLYPH} {player.block}   ", "cyan"),
        (f"{pips} {player.energy}/{player.max_energy}   ", "yellow"),
        _status_glyphs(player),
    )
    body = Group(
        Align.center(Text(_indent(art.HERO_SPRITE, shake), style="green")),
        Align.center(hp_bar(hp, player.max_hp, color="green")),
        Align.center(stats),
    )
    return Panel(body, title=f"[bold]{player.name}", border_style=border)


def _hand_panel(player: Player) -> Columns | Text:
    cards = []
    for i, card in enumerate(player.hand, start=1):
        affordable = card.cost <= player.energy
        style = "cyan" if affordable else "bright_black"
        body = Text()
        body.append(f"[{card.cost}] ", style="yellow")
        body.append(f"{art.card_icon(card.type)} ", style="bold")
        body.append(card.name + "\n", style="bold")
        body.append(card.description, style="dim")
        cards.append(Panel(body, border_style=style, width=24, title=f"{i}"))
    if not cards:
        return Text("Your hand is empty.", style="dim")
    return Columns(cards)


def _footer(log_lines: list[str]) -> Panel:
    body = Text()
    for line in log_lines[-3:]:
        body.append(f"› {line}\n", style="dim")
    body.append("[1-9] play card   [e] end turn   [q] quit", style="bold")
    return Panel(body, border_style="bright_black")


def _compose(player, enemy, intent, log_lines, *, stage="",
             enemy_flash=False, player_flash=False, enemy_shake=0, player_shake=0,
             enemy_hp=None, player_hp=None) -> Group:
    enemy_hp = enemy.hp if enemy_hp is None else enemy_hp
    player_hp = player.hp if player_hp is None else player_hp
    stage_row = Align.center(Text(stage, style="bold yellow"))
    return Group(
        _enemy_panel(enemy, intent, flash=enemy_flash, shake=enemy_shake, hp=enemy_hp),
        stage_row,
        _player_panel(player, flash=player_flash, shake=player_shake, hp=player_hp),
        _hand_panel(player),
        _footer(log_lines),
    )


# --- public render + animation ----------------------------------------------
def render_combat(player: Player, enemy: Enemy, intent: dict | None = None,
                  log_lines: list[str] | None = None) -> None:
    log_lines = log_lines or []
    _ctx.update(player=player, enemy=enemy, intent=intent, log=log_lines)
    _refresh(_compose(player, enemy, intent, log_lines))


def animate_attack(target_side: str, target, damage: int) -> None:
    """Flash + shake the struck side, float the damage, then drain its HP bar."""
    if _live is None or damage <= 0:
        return
    p, e = _ctx.get("player"), _ctx.get("enemy")
    intent, log = _ctx.get("intent"), _ctx.get("log", [])
    is_enemy = target_side == "enemy"
    old_hp = target.hp + damage  # bar starts at pre-hit value, drains to current
    fl = {"enemy_flash": True} if is_enemy else {"player_flash": True}
    sh = {"enemy_shake": 2} if is_enemy else {"player_shake": 2}
    hp_key = "enemy_hp" if is_enemy else "player_hp"

    # Impact: flash, shake, floating damage number.
    for shake in (sh, {}):
        kw = {**fl, **shake, hp_key: old_hp, "stage": f"-{damage}"}
        _refresh(_compose(p, e, intent, log, **kw))
        _sleep(0.09)

    # Drain the bar from old_hp down to the real value.
    steps = 4
    for s in range(1, steps + 1):
        hp = round(old_hp + (target.hp - old_hp) * s / steps)
        _refresh(_compose(p, e, intent, log, **{hp_key: hp, "stage": f"-{damage}"}))
        _sleep(0.05)
    _refresh(_compose(p, e, intent, log))


def flash_intent(enemy: Enemy) -> None:
    """Briefly telegraph the enemy's upcoming move before it acts."""
    if _live is None:
        return
    p, e = _ctx.get("player"), _ctx.get("enemy", enemy)
    intent, log = _ctx.get("intent"), _ctx.get("log", [])
    _refresh(_compose(p, e, intent, log, enemy_flash=True, stage="!"))
    _sleep(0.18)
    _refresh(_compose(p, e, intent, log))


def log(lines: list[str]) -> None:
    """Append action lines to the in-frame log (or print if no live screen)."""
    existing = _ctx.get("log", [])
    existing.extend(lines)
    _ctx["log"] = existing
    if _live is not None and "player" in _ctx:
        _refresh(_compose(_ctx["player"], _ctx["enemy"], _ctx.get("intent"), existing))
    else:
        for line in lines:
            console.print(f"[dim]› {line}[/dim]")


def announce(text: str, style: str = "bold magenta") -> None:
    """A big message. Overlays the live screen if one is active, else prints."""
    if _live is not None:
        overlay = Align.center(Panel(Text(text, style=style, justify="center"),
                                     border_style=style, padding=(1, 4)),
                               vertical="middle")
        _live.update(overlay)
        _live.refresh()
        _sleep(1.1)
    else:
        console.print(f"[{style}]{text}[/{style}]")
