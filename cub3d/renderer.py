import pygame

from cub3d.raycast import cast_ray, ray_direction, wall_facing
from cub3d.scene import Scene


def load_textures(scene: Scene) -> dict[str, list[pygame.Surface]]:
    """Load wall textures and split them into vertical columns."""

    textures: dict[str, list[pygame.Surface]] = {}

    for name, path in scene.textures.items():
        image = pygame.image.load(path).convert()

        if image.get_size() != (64, 64):
            raise ValueError(f"Texture {path} must be 64x64 pixels.")

        textures[name] = [image.subsurface((x, 0, 1, 64)).copy() for x in range(64)]

    return textures


def draw_frame(
    screen: pygame.Surface,
    scene: Scene,
    player_pos: tuple[float, float],
    direction: tuple[float, float],
    plane: tuple[float, float],
    textures: dict[str, list[pygame.Surface]],
) -> None:
    """Draw one textured frame of the 3D scene."""

    screen_width, screen_height = screen.get_size()

    screen.fill(scene.ceiling_color)

    pygame.draw.rect(
        screen,
        scene.floor_color,
        (0, screen_height // 2, screen_width, screen_height // 2),
    )

    for x in range(screen_width):
        cam_x = 2.0 * x / screen_width - 1.0
        ray_x, ray_y = ray_direction(direction, plane, cam_x)

        hit = cast_ray(
            scene.map_data,
            player_pos[0],
            player_pos[1],
            ray_x,
            ray_y,
        )

        if hit.distance <= 0.0:
            continue

        wall_height = max(1, int(screen_height / hit.distance))

        draw_start = screen_height // 2 - wall_height // 2
        draw_end = draw_start + wall_height

        visible_start = max(0, draw_start)
        visible_end = min(screen_height, draw_end)
        visible_height = visible_end - visible_start

        if visible_height <= 0:
            continue

        facing = wall_facing(hit.side, ray_x, ray_y)

        tex_x = min(63, int(hit.wall_x * 64))

        if facing in ("SO", "WE"):
            tex_x = 63 - tex_x

        texture_column = textures[facing][tex_x]

        scaled_column = pygame.transform.scale(
            texture_column,
            (1, wall_height),
        )

        crop_top = visible_start - draw_start

        visible_column = scaled_column.subsurface((0, crop_top, 1, visible_height))

        screen.blit(visible_column, (x, visible_start))
