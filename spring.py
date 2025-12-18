import pygame
# from pygame.math import Vector2

class Spring:
    def __init__(self, ball_a, ball_b, rest_length, stiffness,damping = 0.2, visible = False):
        self.ball_a = ball_a
        self.ball_b = ball_b
        self.rest_length = rest_length
        self.stiffness = stiffness
        self.damping = damping
        self.visible = visible
    def apply_force(self):
        # Vector from ball A to ball B
        delta = self.ball_b.pos - self.ball_a.pos
        dist = delta.length()
        if dist == 0:
            return  # Prevent division by zero
        # Calculate spring force magnitude
        x = dist - self.rest_length
        force_magnitude = -self.stiffness * x
        # Normalize delta to get direction
        force_direction = delta.normalize()
        force = force_direction * force_magnitude
        
        # Apply damping based on relative velocity
        velocity_delta = self.ball_b.vel - self.ball_a.vel
        damping_force = self.damping * velocity_delta.dot(force_direction) * force_direction
        
        # Apply equal and opposite forces to both balls
        self.ball_a.acc += (damping_force - force) / self.ball_a.mass
        self.ball_b.acc += (-damping_force + force) / self.ball_b.mass

    def draw(self, screen):
        if self.visible:
            pygame.draw.line(screen, (200, 200, 200), (int(self.ball_a.x), int(self.ball_a.y)), (int(self.ball_b.x), int(self.ball_b.y)), 2)
    