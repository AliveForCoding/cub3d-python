from pathlib import Path

import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_scene, parse_texture_path


def test_parse_texture_path_relative_to_scene(tmp_path: Path) -> None:
    texture = tmp_path / "north.png"
    texture.touch()

    result = parse_texture_path("north.png", tmp_path)

    assert result == texture.resolve()


def test_parse_texture_path_absolute(tmp_path: Path) -> None:
    texture = tmp_path / "south.png"
    texture.touch()

    result = parse_texture_path(str(texture), tmp_path)

    assert result == texture.resolve()


def test_parse_texture_path_rejects_jpg(tmp_path: Path) -> None:
    with pytest.raises(SceneFormatError, match="PNG"):
        parse_texture_path("wall.jpg", tmp_path)


def test_parse_texture_path_missing_file(tmp_path: Path) -> None:
    with pytest.raises(SceneFormatError, match="not found"):
        parse_texture_path("missing.png", tmp_path)


def test_parse_scene_valid_file(tmp_path: Path) -> None:
    for name in ("north", "south", "west", "east"):
        (tmp_path / f"{name}.png").touch()

    scene_file = tmp_path / "valid.cub"
    scene_file.write_text(
        "NO north.png\n"
        "SO south.png\n"
        "WE west.png\n"
        "EA east.png\n"
        "F 60,60,70\n"
        "C 150,190,230\n"
        "\n"
        "11111\n"
        "10001\n"
        "10N01\n"
        "10001\n"
        "11111\n",
        encoding="utf-8",
    )

    scene = parse_scene(scene_file)

    assert scene.player_start == (2.5, 2.5)
    assert scene.player_direction == "N"
    assert scene.floor_color == (60, 60, 70)
    assert scene.ceiling_color == (150, 190, 230)


def test_parse_scene_rejects_duplicate_element(tmp_path: Path) -> None:
    (tmp_path / "north.png").touch()

    scene_file = tmp_path / "duplicate.cub"
    scene_file.write_text(
        "NO north.png\nNO another.png\n",
        encoding="utf-8",
    )

    with pytest.raises(SceneFormatError, match="Duplicate"):
        parse_scene(scene_file)


def test_parse_scene_rejects_unknown_element(tmp_path: Path) -> None:
    scene_file = tmp_path / "unknown.cub"
    scene_file.write_text(
        "XX unknown.png\n",
        encoding="utf-8",
    )

    with pytest.raises(SceneFormatError, match="Unknown"):
        parse_scene(scene_file)


def test_parse_scene_rejects_missing_elements(tmp_path: Path) -> None:
    (tmp_path / "north.png").touch()

    scene_file = tmp_path / "missing.cub"
    scene_file.write_text(
        "NO north.png\n",
        encoding="utf-8",
    )

    with pytest.raises(SceneFormatError, match="Missing"):
        parse_scene(scene_file)


def test_parse_scene_rejects_missing_map(tmp_path: Path) -> None:
    for name in ("north", "south", "west", "east"):
        (tmp_path / f"{name}.png").touch()

    scene_file = tmp_path / "no_map.cub"
    scene_file.write_text(
        "NO north.png\n"
        "SO south.png\n"
        "WE west.png\n"
        "EA east.png\n"
        "F 60,60,70\n"
        "C 150,190,230\n",
        encoding="utf-8",
    )

    with pytest.raises(SceneFormatError, match="Map is missing"):
        parse_scene(scene_file)
