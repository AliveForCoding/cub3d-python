
from pathlib import Path

import pygame
import pytest

from cub3d.renderer import draw_frame, load_textures
from cub3d.scene import Scene


@pytest.fixture
def pygame_display():
    pygame.display.init()
    screen = pygame.display.set_mode((64, 48))
    yield screen
    pygame.display.quit()


@pytest.fixture
def scene(tmp_path: Path) -> Scene:
    texture_paths: dict[str, Path] = {}

    for name, color in [
        ("NO", (255, 0, 0)),
        ("SO", (0, 255, 0)),
        ("WE", (0, 0, 255)),
        ("EA", (255, 255, 0)),
    ]:
        image = pygame.Surface((64, 64))
        image.fill(color)
        path = tmp_path / f"{name}.png"
        pygame.image.save(image, path)
        texture_paths[name] = path

    return Scene(
        map_data=[
            "11111",
            "10001",
            "10001",
            "10001",
            "11111",
        ],
        textures=texture_paths,
        floor_color=(60, 60, 70),
        ceiling_color=(150, 190, 230),
        player_start=(2.5, 2.5),
        player_direction="N",
    )


def test_load_textures_returns_four_directions(scene: Scene) -> None:
    pygame.display.init()
    pygame.display.set_mode((1, 1))

    textures = load_textures(scene)

    assert set(textures) == {"NO", "SO", "WE", "EA"}

    pygame.display.quit()


def test_load_textures_splits_into_64_columns(scene: Scene) -> None:
    pygame.display.init()
    pygame.display.set_mode((1, 1))

    textures = load_textures(scene)

    for columns in textures.values():
        assert len(columns) == 64
        assert all(column.get_size() == (1, 64) for column in columns)

    pygame.display.quit()


def test_load_textures_rejects_wrong_size(tmp_path: Path) -> None:
    pygame.display.init()
    pygame.display.set_mode((1, 1))

    image = pygame.Surface((32, 32))
    path = tmp_path / "wrong.png"
    pygame.image.save(image, path)

    invalid_scene = Scene(
        map_data=["111", "1N1", "111"],
        textures={"NO": path},
        floor_color=(0, 0, 0),
        ceiling_color=(255, 255, 255),
        player_start=(1.5, 1.5),
        player_direction="N",
    )

    with pytest.raises(ValueError, match="64x64"):
        load_textures(invalid_scene)

    pygame.display.quit()


def test_draw_frame_renders_floor_and_ceiling(
    pygame_display: pygame.Surface,
    scene: Scene,
) -> None:
    textures = {
        name: [
            pygame.Surface((1, 64))
            for _ in range(64)
        ]
        for name in ("NO", "SO", "WE", "EA")
    }

    draw_frame(
        pygame_display,
        scene,
        scene.player_start,
        (0.0, -1.0),
        (0.66, 0.0),
        textures,
    )

    assert pygame_display.get_at((0, 0))[:3] == scene.ceiling_color
    assert pygame_display.get_at((0, 47))[:3] == scene.floor_color
