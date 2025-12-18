import pygame
from pygame.math import Vector2

class Surface:
    def __init__(self, start_pos, end_pos, color=(0, 0, 0), width=5, restitution=0.5, friction=0.01, facing_up=True):
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.color = color
        self.width = width
        self.normal = Vector2(end_pos[1] - start_pos[1], start_pos[0] - end_pos[0]).normalize()
        if not facing_up:
            self.normal = -self.normal
        self.restitution = restitution
        self.friction = friction

    def draw(self, screen):
        pygame.draw.line(screen, self.color, self.start_pos, self.end_pos, self.width)