import pygame
from pygame.math import Vector2
from surface import Surface

class Ball:
    def __init__(self, pos, radius, mass=1.0, color=(255, 255, 255), state='spawning'):
        self.pos = Vector2(pos)         # Position
        self.vel = Vector2(0, 0)        # Velocity
        self.acc = Vector2(0, 0)        # Accumulated acceleration (forces)
        self.mass = mass
        self.radius = radius
        self.color = color
        self.state = state

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
    
    def simulate(self, dt):
        # Update velocity based on acceleration
        self.vel += self.acc * dt
        # Update position based on velocity
        self.pos += self.vel * dt
        # Reset acceleration for the next frame
        self.acc = Vector2(0, 0)

    def handle_collision_surface(self, surface: Surface):
        # vector from surface point to ball center
        rel = self.pos - surface.start_pos
        # signed distance from ball center to plane
        dist = rel.dot(surface.normal)

        # if penetration (ball overlapping plane)
        if dist < self.radius:
            penetration = self.radius - dist

            # positional correction: move ball out along normal
            # distribute full correction to ball (if immovable surfaces, that's fine)
            self.pos += surface.normal * penetration

            # relative normal velocity
            vn = self.vel.dot(surface.normal)

            # only respond if moving into the surface
            if vn < 0:
                # reflect normal component with restitution
                # v' = v - (1 + e) * vn * n
                self.vel = self.vel - (1 + surface.restitution) * vn * surface.normal

                # apply simple tangential friction (dampen tangential velocity)
                # tangential component = v - (v·n) n
                tangential = self.vel - vn * surface.normal
                # reduce tangential magnitude by friction factor
                self.vel -= tangential * surface.friction
    def handle_collision_object(self, other_ball):
        # vector from other ball to this ball
        rel = self.pos - other_ball.pos
        dist = rel.length()
        # sum of radii
        radius_sum = self.radius + other_ball.radius

        # check for collision
        if dist < radius_sum:
            # normalize the relative vector
            normal = rel.normalize()
            # penetration depth
            penetration = radius_sum - dist

            # positional correction: move balls apart along normal
            self.pos += normal * (penetration / 2)
            other_ball.pos -= normal * (penetration / 2)

            # relative velocity
            rel_vel = self.vel - other_ball.vel
            vn = rel_vel.dot(normal)

            # only respond if moving towards each other
            if vn < 0:
                # compute impulse scalar
                restitution = 0.5  # average restitution
                impulse_mag = -(1 + restitution) * vn
                impulse_mag /= (1 / self.mass) + (1 / other_ball.mass)

                # apply impulse to both balls
                impulse = impulse_mag * normal
                self.vel += impulse / self.mass
                other_ball.vel -= impulse / other_ball.mass
    
    @property
    def x(self):
        return self.pos.x
    
    @property
    def y(self):
        return self.pos.y
    
