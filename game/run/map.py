"""Run progression: the map of nodes you travel through.

This is a stub showing the shape. A real implementation generates a branching
graph (combat / elite / shop / rest / treasure / boss). For now it's a simple
linear list so the loop has something to walk through.
"""
from dataclasses import dataclass
from enum import Enum


class NodeType(str, Enum):
    COMBAT = "combat"
    ELITE = "elite"
    REST = "rest"
    SHOP = "shop"
    TREASURE = "treasure"
    BOSS = "boss"


@dataclass
class MapNode:
    type: NodeType
    enemy_key: str | None = None  # which enemy template, for combat nodes


def default_run() -> list[MapNode]:
    return [
        MapNode(NodeType.COMBAT, enemy_key="jaw_worm"),
        MapNode(NodeType.REST),
        MapNode(NodeType.COMBAT, enemy_key="cultist"),
        MapNode(NodeType.BOSS, enemy_key="jaw_worm"),
    ]
