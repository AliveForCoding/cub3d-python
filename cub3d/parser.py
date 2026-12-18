from pathlib import Path

from cub3d.errors import SceneFormatError
from cub3d.scene import Color, Position, Scene


def parse_color(value: str) -> Color:
    """Parse an RGB color from a string."""

    parts = value.split(",")

    if len(parts) != 3:
        raise SceneFormatError(f"Invalid color format: {value}")

    try:
        red, green, blue = (int(part.strip()) for part in parts)
    except ValueError as error:
        raise SceneFormatError(f"Color values must be integers: {value}") from error

    if any(component < 0 or component > 255 for component in (red, green, blue)):
        raise SceneFormatError(f"Color values must be between 0 and 255: {value}")

    return red, green, blue


def parse_texture_path(value: str, scene_dir: Path) -> Path:
    """Find and validate a PNG texture."""

    texture_path = Path(value)

    if texture_path.suffix.lower() != ".png":
        raise SceneFormatError(f"Texture must be a PNG file: {value}")

    if texture_path.is_absolute():
        candidates = [texture_path]
    else:
        candidates = [
            texture_path,
            scene_dir / texture_path,
        ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()

    raise SceneFormatError(f"Texture file not found: {value}")


def parse_map(
    lines: list[str],
) -> tuple[list[str], Position, str]:
    """Parse map rows and find the player's starting position."""

    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        raise SceneFormatError("Map is empty")

    if any(not line.strip() for line in lines):
        raise SceneFormatError("Empty line inside map")

    width = max(len(line) for line in lines)
    map_data = [line.ljust(width) for line in lines]

    allowed = {"1", "0", "N", "S", "E", "W", " "}

    player_positions: list[tuple[int, int, str]] = []

    for y, row in enumerate(map_data):
        for x, char in enumerate(row):
            if char not in allowed:
                raise SceneFormatError(
                    f"Invalid map character '{char}' at row {y + 1}, column {x + 1}"
                )

            if char in {"N", "S", "E", "W"}:
                player_positions.append((x, y, char))

    if len(player_positions) != 1:
        raise SceneFormatError("Map must contain exactly one player")

    x, y, direction = player_positions[0]

    mutable_map = [list(row) for row in map_data]
    mutable_map[y][x] = "0"

    map_data = ["".join(row) for row in mutable_map]

    player_start = (x + 0.5, y + 0.5)

    return map_data, player_start, direction


def validate_map_closed(map_data: list[str]) -> None:
    """Check that every floor cell is surrounded by walls."""

    height = len(map_data)
    width = len(map_data[0])

    for y, row in enumerate(map_data):
        for x, char in enumerate(row):
            if char != "0":
                continue

            if x == 0 or y == 0 or x == width - 1 or y == height - 1:
                raise SceneFormatError(
                    f"Map is not closed: cell at row {y + 1}, "
                    f"column {x + 1} is on the map edge"
                )

            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue

                    neighbor = map_data[y + dy][x + dx]

                    if neighbor == " ":
                        raise SceneFormatError(
                            f"Map is not closed: cell at row {y + 1}, "
                            f"column {x + 1} is adjacent to empty space"
                        )


def parse_scene(path: Path) -> Scene:
    """Read and validate a complete .cub scene file."""

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    texture_ids = {"NO", "SO", "WE", "EA"}
    required_ids = texture_ids | {"F", "C"}
    map_symbols = {"1", "0", "N", "S", "E", "W", " "}

    textures: dict[str, Path] = {}
    floor_color: Color | None = None
    ceiling_color: Color | None = None

    seen: set[str] = set()
    map_lines: list[str] = []
    map_started = False

    for line in lines:
        if map_started:
            map_lines.append(line)
            continue

        if not line.strip():
            continue

        is_map_line = bool(line.strip()) and all(char in map_symbols for char in line)

        if is_map_line and seen == required_ids:
            map_started = True
            map_lines.append(line)
            continue

        parts = line.split(maxsplit=1)

        if len(parts) != 2:
            raise SceneFormatError(f"Invalid scene element: {line}")

        identifier, value = parts

        if identifier not in required_ids:
            raise SceneFormatError(f"Unknown scene element: {identifier}")

        if identifier in seen:
            raise SceneFormatError(f"Duplicate scene element: {identifier}")

        seen.add(identifier)

        if identifier in texture_ids:
            textures[identifier] = parse_texture_path(value, path.parent)
        elif identifier == "F":
            floor_color = parse_color(value)
        elif identifier == "C":
            ceiling_color = parse_color(value)

    missing = required_ids - seen

    if missing:
        raise SceneFormatError(f"Missing scene elements: {', '.join(sorted(missing))}")

    if not map_lines:
        raise SceneFormatError("Map is missing")

    map_data, player_start, player_direction = parse_map(map_lines)

    validate_map_closed(map_data)

    if floor_color is None or ceiling_color is None:
        raise SceneFormatError("Missing floor or ceiling color")

    return Scene(
        map_data=map_data,
        textures=textures,
        floor_color=floor_color,
        ceiling_color=ceiling_color,
        player_start=player_start,
        player_direction=player_direction,
    )
