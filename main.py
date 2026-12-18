import sys
from pathlib import Path

from cub3d.app import run_game
from cub3d.errors import CubError
from cub3d.parser import parse_scene


def main() -> int:
    """Load a scene and start the game."""

    if len(sys.argv) != 2:
        print("Usage: python main.py <scene.cub>", file=sys.stderr)
        return 2

    scene_path = Path(sys.argv[1])

    try:
        scene = parse_scene(scene_path)
        run_game(scene)
    except (OSError, CubError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
