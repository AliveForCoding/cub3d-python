from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

Color: TypeAlias = tuple[int, int, int]
Position: TypeAlias = tuple[float, float]


@dataclass
class Scene:
    """Stores all data describing the game scene."""

    map_data: list[str]
    textures: dict[str, Path]
    floor_color: Color
    ceiling_color: Color
    player_start: Position
    player_direction: str
