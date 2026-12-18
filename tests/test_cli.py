import sys

import main
from cub3d.errors import CubError


def test_main_without_arguments(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py"])

    result = main.main()

    captured = capsys.readouterr()

    assert result == 2
    assert "Usage:" in captured.err


def test_main_with_too_many_arguments(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py", "first.cub", "second.cub"])

    result = main.main()

    captured = capsys.readouterr()

    assert result == 2
    assert "Usage:" in captured.err


def test_main_with_missing_file(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py", "missing.cub"])

    def raise_file_error(path):
        raise FileNotFoundError("File not found")

    monkeypatch.setattr(main, "parse_scene", raise_file_error)

    result = main.main()

    captured = capsys.readouterr()

    assert result == 1
    assert "Error:" in captured.err
    assert "File not found" in captured.err


def test_main_with_scene_format_error(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py", "bad.cub"])

    def raise_scene_error(path):
        raise CubError("Invalid scene")

    monkeypatch.setattr(main, "parse_scene", raise_scene_error)

    result = main.main()

    captured = capsys.readouterr()

    assert result == 1
    assert "Error:" in captured.err
    assert "Invalid scene" in captured.err


def test_main_success(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "maps/simple.cub"])

    expected_scene = object()
    received = []

    monkeypatch.setattr(main, "parse_scene", lambda path: expected_scene)
    monkeypatch.setattr(main, "run_game", lambda scene: received.append(scene))

    result = main.main()

    assert result == 0
    assert received == [expected_scene]
