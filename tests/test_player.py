
import math

import pytest

from cub3d.player import can_move_to, move_player, rotate_camera


@pytest.fixture
def game_map() -> list[str]:
    return [
        "11111",
        "10001",
        "10001",
        "10001",
        "11111",
    ]


def test_can_move_to_free_cell(game_map: list[str]) -> None:
    assert can_move_to(game_map, 2.5, 2.5)


def test_can_move_to_wall(game_map: list[str]) -> None:
    assert not can_move_to(game_map, 1.1, 2.5)


def test_can_move_outside_map(game_map: list[str]) -> None:
    assert not can_move_to(game_map, -0.5, 2.5)


def test_can_move_beyond_map_bottom(game_map: list[str]) -> None:
    assert not can_move_to(game_map, 2.5, 5.0)


def test_move_forward(game_map: list[str]) -> None:
    result = move_player(
        game_map, (2.5, 2.5), (0.0, -1.0), 1.0, 0.0, 0.1
    )
    assert result == pytest.approx((2.5, 2.2))


def test_move_backward(game_map: list[str]) -> None:
    result = move_player(
        game_map, (2.5, 2.5), (0.0, -1.0), -1.0, 0.0, 0.1
    )
    assert result == pytest.approx((2.5, 2.8))


def test_move_strafe_right(game_map: list[str]) -> None:
    result = move_player(
        game_map, (2.5, 2.5), (0.0, -1.0), 0.0, 1.0, 0.1
    )
    assert result == pytest.approx((2.8, 2.5))


def test_move_strafe_left(game_map: list[str]) -> None:
    result = move_player(
        game_map, (2.5, 2.5), (0.0, -1.0), 0.0, -1.0, 0.1
    )
    assert result == pytest.approx((2.2, 2.5))


def test_move_blocked_by_wall(game_map: list[str]) -> None:
    result = move_player(
        game_map, (1.3, 2.5), (-1.0, 0.0), 1.0, 0.0, 0.1
    )
    assert result == pytest.approx((1.3, 2.5))


def test_zero_delta_time(game_map: list[str]) -> None:
    result = move_player(
        game_map, (2.5, 2.5), (0.0, -1.0), 1.0, 0.0, 0.0
    )
    assert result == pytest.approx((2.5, 2.5))


def test_custom_movement_speed(game_map: list[str]) -> None:
    result = move_player(
        game_map, (2.5, 2.5), (0.0, -1.0), 1.0, 0.0, 0.1,
        speed=2.0,
    )
    assert result == pytest.approx((2.5, 2.3))


def test_rotate_camera_90_degrees() -> None:
    direction, plane = rotate_camera(
        (0.0, -1.0), (0.66, 0.0), math.pi / 2
    )
    assert direction == pytest.approx((1.0, 0.0))
    assert plane == pytest.approx((0.0, 0.66))


def test_rotate_camera_zero_angle() -> None:
    direction, plane = rotate_camera(
        (0.0, -1.0), (0.66, 0.0), 0.0
    )
    assert direction == pytest.approx((0.0, -1.0))
    assert plane == pytest.approx((0.66, 0.0))


def test_rotate_camera_preserves_direction_length() -> None:
    direction, _ = rotate_camera(
        (0.0, -1.0), (0.66, 0.0), 1.2
    )
    assert math.hypot(*direction) == pytest.approx(1.0)


def test_rotate_camera_preserves_plane_length() -> None:
    _, plane = rotate_camera(
        (0.0, -1.0), (0.66, 0.0), 1.2
    )
    assert math.hypot(*plane) == pytest.approx(0.66)
