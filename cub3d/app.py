from time import perf_counter

import pygame

from cub3d.player import move_player, rotate_camera
from cub3d.renderer import draw_frame, load_textures
from cub3d.scene import Scene


def run_game(scene: Scene) -> None:
    """Run the main game loop."""

    pygame.init()

    screen = pygame.display.set_mode((960, 600))
    pygame.display.set_caption("cub3D - Python")

    clock = pygame.time.Clock()
    textures = load_textures(scene)

    player_pos = scene.player_start

    if scene.player_direction == "N":
        direction = (0.0, -1.0)
    elif scene.player_direction == "S":
        direction = (0.0, 1.0)
    elif scene.player_direction == "E":
        direction = (1.0, 0.0)
    else:
        direction = (-1.0, 0.0)

    plane = (-0.66 * direction[1], 0.66 * direction[0])

    rotation_speed = 2.0
    fps_timer = 0.0
    render_ms = 0.0
    running = True

    while running:
        delta_time = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False
        keys = pygame.key.get_pressed()

        forward = 0.0
        strafe = 0.0
        rotation = 0.0

        if keys[pygame.K_w]:
            forward += 1.0
        if keys[pygame.K_s]:
            forward -= 1.0
        if keys[pygame.K_d]:
            strafe += 1.0
        if keys[pygame.K_a]:
            strafe -= 1.0

        if keys[pygame.K_RIGHT]:
            rotation += 1.0
        if keys[pygame.K_LEFT]:
            rotation -= 1.0

        if rotation != 0.0:
            angle = rotation * rotation_speed * delta_time
            direction, plane = rotate_camera(direction, plane, angle)

        player_pos = move_player(
            scene.map_data,
            player_pos,
            direction,
            forward,
            strafe,
            delta_time,
        )

        render_start = perf_counter()

        draw_frame(screen, scene, player_pos, direction, plane, textures)

        render_ms = (perf_counter() - render_start) * 1000.0

        pygame.display.flip()

        fps_timer += delta_time

        if fps_timer >= 0.5:
            fps = clock.get_fps()
            pygame.display.set_caption(
                f"cub3D - Python | FPS: {fps:.1f} | Render: {render_ms:.2f} ms"
            )
    fps_timer = 0.0

    pygame.quit()
