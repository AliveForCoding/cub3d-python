from dataclasses import dataclass


def camera_x(screen_x: int, screen_width: int) -> float:
    """Calculate camera coordinate for a screen column."""

    return 2.0 * screen_x / screen_width - 1.0


def ray_direction(
    direction: tuple[float, float],
    plane: tuple[float, float],
    cam_x: float,
) -> tuple[float, float]:
    """Calculate ray direction for a screen column."""

    return (
        direction[0] + plane[0] * cam_x,
        direction[1] + plane[1] * cam_x,
    )


@dataclass
class RayHit:
    """Stores information about a ray collision."""

    distance: float
    side: int
    map_x: int
    map_y: int
    wall_x: float


def is_wall(map_data: list[str], map_x: int, map_y: int) -> bool:
    """Check whether a map cell is a wall."""

    if map_y < 0 or map_y >= len(map_data):
        return True

    if map_x < 0 or map_x >= len(map_data[map_y]):
        return True

    return map_data[map_y][map_x] == "1"


def delta_distances(ray_x: float, ray_y: float) -> tuple[float, float]:
    """Calculate distance between grid crossings."""

    delta_x = float("inf") if ray_x == 0 else abs(1.0 / ray_x)
    delta_y = float("inf") if ray_y == 0 else abs(1.0 / ray_y)

    return delta_x, delta_y


def step_direction(ray_x: float, ray_y: float) -> tuple[int, int]:
    """Determine the direction of movement through the grid."""

    step_x = 1 if ray_x >= 0 else -1
    step_y = 1 if ray_y >= 0 else -1

    return step_x, step_y


def initial_side_distances(
    player_x: float,
    player_y: float,
    map_x: int,
    map_y: int,
    ray_x: float,
    ray_y: float,
    step_x: int,
    step_y: int,
    delta_x: float,
    delta_y: float,
) -> tuple[float, float]:
    """Calculate distance from player to the first grid boundaries."""

    if step_x < 0:
        side_dist_x = (player_x - map_x) * delta_x
    else:
        side_dist_x = (map_x + 1.0 - player_x) * delta_x

    if step_y < 0:
        side_dist_y = (player_y - map_y) * delta_y
    else:
        side_dist_y = (map_y + 1.0 - player_y) * delta_y

    return side_dist_x, side_dist_y


def cast_ray(
    map_data: list[str],
    player_x: float,
    player_y: float,
    ray_x: float,
    ray_y: float,
) -> RayHit:
    """Cast a ray and return the first wall hit."""

    if ray_x == 0.0 and ray_y == 0.0:
        raise ValueError("Ray direction cannot be zero.")

    map_x = int(player_x)
    map_y = int(player_y)

    delta_x, delta_y = delta_distances(ray_x, ray_y)
    step_x, step_y = step_direction(ray_x, ray_y)

    side_dist_x, side_dist_y = initial_side_distances(
        player_x,
        player_y,
        map_x,
        map_y,
        ray_x,
        ray_y,
        step_x,
        step_y,
        delta_x,
        delta_y,
    )

    max_steps = 2 * (max((len(row) for row in map_data), default=0) + len(map_data))

    for _ in range(max_steps):
        if side_dist_x < side_dist_y:
            side_dist_x += delta_x
            map_x += step_x
            side = 0
        else:
            side_dist_y += delta_y
            map_y += step_y
            side = 1

        if is_wall(map_data, map_x, map_y):
            if side == 0:
                distance = side_dist_x - delta_x
                wall_y = player_y + distance * ray_y
                wall_x = wall_y - int(wall_y)
            else:
                distance = side_dist_y - delta_y
                wall_x = player_x + distance * ray_x
                wall_x -= int(wall_x)

            return RayHit(
                distance=distance,
                side=side,
                map_x=map_x,
                map_y=map_y,
                wall_x=wall_x,
            )

    raise ValueError("Ray did not hit a wall.")


def wall_facing(side: int, ray_x: float, ray_y: float) -> str:
    """Determine which cardinal wall face the ray hit."""

    if side == 0:
        return "EA" if ray_x > 0 else "WE"

    return "SO" if ray_y > 0 else "NO"
