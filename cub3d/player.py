import math


def can_move_to(
    map_data: list[str],
    x: float,
    y: float,
    radius: float = 0.2,
) -> bool:
    """Check whether the player can occupy the given position."""

    check_points = [
        (x - radius, y - radius),
        (x + radius, y - radius),
        (x - radius, y + radius),
        (x + radius, y + radius),
    ]

    for check_x, check_y in check_points:
        map_x = int(check_x)
        map_y = int(check_y)

        if map_y < 0 or map_y >= len(map_data):
            return False

        if map_x < 0 or map_x >= len(map_data[map_y]):
            return False

        if map_data[map_y][map_x] != "0":
            return False

    return True


def move_player(
    map_data: list[str],
    position: tuple[float, float],
    direction: tuple[float, float],
    forward: float,
    strafe: float,
    delta_time: float,
    speed: float = 3.0,
) -> tuple[float, float]:
    """Move the player while checking wall collisions."""

    x, y = position

    move_x = (direction[0] * forward - direction[1] * strafe) * speed * delta_time

    move_y = (direction[1] * forward + direction[0] * strafe) * speed * delta_time

    if can_move_to(map_data, x + move_x, y):
        x += move_x

    if can_move_to(map_data, x, y + move_y):
        y += move_y

    return x, y


def rotate_camera(
    direction: tuple[float, float],
    plane: tuple[float, float],
    angle: float,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Rotate the camera direction and plane."""

    cos_angle = math.cos(angle)
    sin_angle = math.sin(angle)

    new_direction = (
        direction[0] * cos_angle - direction[1] * sin_angle,
        direction[0] * sin_angle + direction[1] * cos_angle,
    )

    new_plane = (
        plane[0] * cos_angle - plane[1] * sin_angle,
        plane[0] * sin_angle + plane[1] * cos_angle,
    )

    return new_direction, new_plane
