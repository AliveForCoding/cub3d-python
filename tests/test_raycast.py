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
    wall_facing,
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


@pytest.mark.parametrize(
    ("map_x", "map_y"),
    [
        (-1, 2),
        (100, 2),
        (2, -1),
        (2, 100),
    ],
)
def test_is_wall_out_of_bounds(
    scene_map: list[str],
    map_x: int,
    map_y: int,
) -> None:
    assert is_wall(scene_map, map_x, map_y)


def test_delta_distances_with_zero_x() -> None:
    delta_x, delta_y = delta_distances(0.0, 2.0)

    assert delta_x == float("inf")
    assert delta_y == pytest.approx(0.5)


@pytest.mark.parametrize(
    ("side", "ray_x", "ray_y", "expected"),
    [
        (0, 1.0, 0.0, "EA"),
        (0, -1.0, 0.0, "WE"),
        (1, 0.0, 1.0, "SO"),
        (1, 0.0, -1.0, "NO"),
    ],
)
def test_wall_facing(
    side: int,
    ray_x: float,
    ray_y: float,
    expected: str,
) -> None:
    assert wall_facing(side, ray_x, ray_y) == expected
