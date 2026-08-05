import random
import sys
import pygame
import pygame_gui

import boids
from shapes import Circle, Triangle

WIN_WIDTH = 1500
WIN_HEIGHT = 1000
PANEL_WIDTH = 650
NUM_CIRCLES = 1
NUM_TRIANGLES = 100
VISION_RADIUS = 50
FPS = 60


def allocate_circles(n, min_rad, max_rad, width, height):
    circles = []
    for _ in range(n):
        radius = random.randrange(min_rad, max_rad, 10)
        position = pygame.math.Vector2(
            random.randint(0, max(1, width - (2 * radius))),
            random.randint(0, max(1, height - (2 * radius))),
        )
        circle = Circle(position, radius)
        circle.draw()
        circles.append(circle)
    return circles


def allocate_triangles(n, width, height):
    return [
        Triangle(
            pos=pygame.math.Vector2(random.randint(0, width), random.randint(0, height)),
            v=pygame.math.Vector2(random.randint(-5, 5), random.randint(-5, 5)),
        )
        for _ in range(n)
    ]

def allocate_sliders(manager):
    slider_data = [
        ("Alignment", 0.5, (0.0, 1.0)),
        ("Cohesion", 0.01, (0.0, 0.02)),
        ("Separation", 10.0, (0.0, 20.0)),
        ("Obstacle Avoidance", 2.0, (0.0, 4.0)),
        ("Boundary Avoidance", 1.5, (0.0, 3.0)),
    ]

    font = pygame.font.Font(None, 36)
    sliders = []
    labels = []
    margin = 40
    slider_w = PANEL_WIDTH - 2 * margin
    y_offset = 50
    for label_text, start_val, val_range in slider_data:
        text_surface = font.render(label_text, True, (255, 255, 255))
        labels.append((text_surface, (WIN_WIDTH + margin, y_offset)))

        slider = pygame_gui.elements.UIHorizontalSlider(
            relative_rect=pygame.Rect((WIN_WIDTH + margin, y_offset + 35), (slider_w, 45)),
            start_value=start_val,
            value_range=val_range,
            manager=manager,
        )
        sliders.append(slider)
        y_offset += 120

    return sliders, labels


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_WIDTH + PANEL_WIDTH, WIN_HEIGHT))
    pygame.display.set_caption("Boid Simulation")
    clock = pygame.time.Clock()

    circles = allocate_circles(NUM_CIRCLES, 50, 150, WIN_WIDTH, WIN_HEIGHT)
    triangles = allocate_triangles(NUM_TRIANGLES, WIN_WIDTH, WIN_HEIGHT)

    controlPanel = pygame.Surface((PANEL_WIDTH, WIN_HEIGHT))
    controlPanel.fill((69,69,69))

    manager = pygame_gui.UIManager((WIN_WIDTH + PANEL_WIDTH, WIN_HEIGHT))

    sliders, labels = allocate_sliders(manager)

    running = True
    while running:
        screen.fill((24,24,24))
        screen.blit(controlPanel, ((WIN_WIDTH, 0)))
        for text_surface, text_pos in labels:
            screen.blit(text_surface, text_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            manager.process_events(event)

        forces = [slider.get_current_value() for slider in sliders]
        print(forces)
        if triangles:
            boids.update_flock(triangles, circles, VISION_RADIUS, forces, WIN_WIDTH, WIN_HEIGHT)
            triangles = [t for t in triangles if not t.destroyed]
        else:
            running = False

        for circle in circles:
            screen.blit(circle.surface, (circle.pos[0], circle.pos[1]))

        for triangle in triangles:
            triangle.draw(screen)

        manager.draw_ui(screen)

        pygame.display.update()

        time_delta = clock.tick(FPS) / 1000.0
        manager.update(time_delta)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
