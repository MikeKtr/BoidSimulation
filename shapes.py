import pygame


class Circle:
    def __init__(self, pos, radius):
        self.pos = pos
        self.radius = radius
        self.surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)

    def draw(self):
        color_with_alpha = (0, 128, 255)
        pygame.draw.circle(self.surface, color_with_alpha, (self.radius, self.radius), self.radius)


class Triangle:
    def __init__(self, pos, v):
        self.pos = pos
        self.v = v
        self.destroyed = False
        self.points = []
        self.offsets = [
            pygame.math.Vector2(0, -10),
            pygame.math.Vector2(-7, 10),
            pygame.math.Vector2(0, 3),
            pygame.math.Vector2(7, 10),
        ]

    def update(self, circles, win_width=1500, win_height=1000):
        angle = pygame.math.Vector2(0, -1).angle_to(self.v)
        self.pos += self.v
        self.points = [self.pos + offset.rotate(angle) for offset in self.offsets]

        # Check collision with obstacles and bounds
        for circle in circles:
            c_pos = circle.pos
            c_rad = circle.radius
            if (c_pos + pygame.math.Vector2(c_rad, c_rad)).distance_to(self.pos) < c_rad + 5 or (
                self.pos[0] < 0 or self.pos[0] > win_width or self.pos[1] < 0 or self.pos[1] > win_height
            ):
                self.destroyed = True

    def update_forces(self, circles, v1, v2, v3, v4, v5, forces, win_width=1500, win_height=1000):
        steering = forces[0] * v1 + forces[1] * v2 + forces[2] * v3 + forces[3] * v4 + forces[4] * v5        
        target_v = self.v + steering

        speed = target_v.length()
        max_speed = 15.0
        min_speed = 10.0

        if speed > max_speed:
            target_v.scale_to_length(max_speed)
        elif speed < min_speed and speed > 0:
            target_v.scale_to_length(min_speed)

        self.v = target_v
        self.pos += self.v
        angle = pygame.math.Vector2(0, -1).angle_to(self.v)
        self.points = [self.pos + offset.rotate(angle) for offset in self.offsets]

        # Check collision with obstacles and bounds
        for circle in circles:
            c_pos = circle.pos
            c_rad = circle.radius
            if (c_pos + pygame.math.Vector2(c_rad, c_rad)).distance_to(self.pos) < c_rad + 5 or (
                self.pos[0] < 0 or self.pos[0] > win_width or self.pos[1] < 0 or self.pos[1] > win_height
            ):
                self.destroyed = True

    def draw(self, screen):
        if self.points:
            pygame.draw.polygon(screen, (255, 0, 0), self.points)
