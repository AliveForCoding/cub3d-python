import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import (
    parse_color,
    parse_map,
    validate_map_closed,
)


def test_parse_valid_color() -> None:
    assert parse_color("60,60,70") == (60, 60, 70)


def test_parse_color_with_spaces() -> None:
    assert parse_color(" 60, 70, 80 ") == (60, 70, 80)


@pytest.mark.parametrize(
    "value",
    [
        "60,70",
        "60,70,80,90",
        "abc,70,80",
        "300,70,80",
        "-1,70,80",
    ],
)
def test_parse_invalid_color(value: str) -> None:
    with pytest.raises(SceneFormatError):
        parse_color(value)


def test_parse_map_player_position() -> None:
    result = parse_map(
        [
            "11111",
            "10001",
            "10N01",
            "10001",
            "11111",
        ]
    )

    map_data, position, direction = result

    assert position == (2.5, 2.5)
    assert direction == "N"
    assert map_data[2][2] == "0"


def test_parse_map_without_player() -> None:
    with pytest.raises(SceneFormatError):
        parse_map(["111", "101", "111"])


def test_parse_map_with_two_players() -> None:
    with pytest.raises(SceneFormatError):
        parse_map(["11111", "1N0S1", "11111"])


def test_validate_closed_map() -> None:
    map_data = [
        "11111",
        "10001",
        "10001",
        "11111",
    ]

    validate_map_closed(map_data)


def test_validate_open_map() -> None:
    map_data = [
        "11111",
        "10001",
        "100 1",
        "11111",
    ]

    with pytest.raises(SceneFormatError):
        validate_map_closed(map_data)
