from pathlib import Path

import pytest

from cub3d.parser import parse_scene
from cub3d.raycast import (
    camera_x,
    cast_ray,
    delta_distances,
    is_wall,
    ray_direction,
    step_direction,
)


@pytest.fixture
def scene_map() -> list[str]:
    scene = parse_scene(Path("maps/simple.cub"))
    return scene.map_data


def test_camera_x() -> None:
    assert camera_x(0, 960) == -1.0
    assert camera_x(480, 960) == 0.0


def test_ray_direction() -> None:
    assert ray_direction((0.0, -1.0), (0.66, 0.0), 1.0) == (0.66, -1.0)


def test_delta_distances() -> None:
    assert delta_distances(1.0, 0.5) == (1.0, 2.0)


def test_step_direction() -> None:
    assert step_direction(1.0, -1.0) == (1, -1)


def test_is_wall(scene_map: list[str]) -> None:
    assert is_wall(scene_map, 0, 0)
    assert not is_wall(scene_map, 2, 2)


def test_cast_ray_up(scene_map: list[str]) -> None:
    hit = cast_ray(scene_map, 2.5, 2.5, 0.0, -1.0)

    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 1
    assert (hit.map_x, hit.map_y) == (2, 0)
    assert hit.wall_x == pytest.approx(0.5)


def test_cast_ray_right(scene_map: list[str]) -> None:
    hit = cast_ray(scene_map, 2.5, 2.5, 1.0, 0.0)

    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 0
    assert (hit.map_x, hit.map_y) == (4, 2)
    assert hit.wall_x == pytest.approx(0.5)


def test_cast_ray_zero_direction(scene_map: list[str]) -> None:
    with pytest.raises(ValueError):
        cast_ray(scene_map, 2.5, 2.5, 0.0, 0.0)
