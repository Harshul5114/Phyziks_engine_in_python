from ball import Ball
from surface import Surface
from spring import Spring
from configz import Colors
from configz import Dimensions
import numpy as np
from pygame.math import Vector2

YELLOW = Colors.YELLOW
ORANGE = Colors.ORANGE
RED = Colors.RED
BLUE = Colors.BLUE
PURPLE = Colors.PURPLE
GREEN = Colors.GREEN
GRAY = Colors.GRAY
WHITE = Colors.WHITE

WIDTH = Dimensions.WIDTH
HEIGHT = Dimensions.HEIGHT


def generate_soft_tire(center, inner_radius=40, outer_radius=70, n_inner=12, n_outer=24,
                       inner_ball_radius=6, outer_ball_radius=6,
                       inner_color=(200,200,200), outer_color=(150,150,250),
                       ring_stiffness=80.0, radial_stiffness=60.0, cross_stiffness=12.0):
    """
    Generate objects (Ball instances) and springs (Spring instances) forming a soft-body tire:
      - Two concentric rings of small balls (inner and outer).
      - Each inner-ring ball connects to two nearby outer-ring balls with a small angular offset
        (one 'forward' and one 'backward' relative to the inner ball), creating a staggered radial pattern.
      - Outer ring has ring springs (neighbors).
      - Inner ring has ring springs (neighbors).
      - Some cross springs for shear stability.

    Returns:
        objects: list of Ball(...) instances (inner ring first, then outer ring)
        springs: list of Spring(...) instances connecting those balls
    Notes:
      - Assumes Ball(pos, radius, color, state='active') signature.
      - Assumes Spring(a, b, rest_length=<>, stiffness=<>) signature (rest_length and stiffness keywords).
    """
    objects = []
    springs = []

    center_v = Vector2(float(center[0]), float(center[1]))
    rng = np.random.default_rng()

    inner_angles = np.linspace(0, 2 * np.pi, num=n_inner, endpoint=False)
    outer_angles = np.linspace(0, 2 * np.pi, num=n_outer, endpoint=False)

    inner_positions = [center_v + Vector2(np.cos(a), np.sin(a)) * inner_radius for a in inner_angles]
    outer_positions = [center_v + Vector2(np.cos(a), np.sin(a)) * outer_radius for a in outer_angles]

    inner_balls = []
    for pos in inner_positions:
        b = Ball(pos, radius=inner_ball_radius, color=inner_color, state='active')
        inner_balls.append(b)
        objects.append(b)

    outer_balls = []
    for pos in outer_positions:
        b = Ball(pos, radius=outer_ball_radius, color=outer_color, state='active')
        outer_balls.append(b)
        objects.append(b)

    # ring springs: connect neighbors in each ring (make rings continuous)
    for i in range(n_inner):
        a = inner_balls[i]
        b = inner_balls[(i + 1) % n_inner]
        rest = (a.pos - b.pos).length()
        springs.append(Spring(a, b, rest_length=rest, stiffness=ring_stiffness))

    for i in range(n_outer):
        a = outer_balls[i]
        b = outer_balls[(i + 1) % n_outer]
        rest = (a.pos - b.pos).length()
        springs.append(Spring(a, b, rest_length=rest, stiffness=ring_stiffness))

    # radial connections: each inner ball connects to two outer balls with forward/backward offset
    # We'll find the closest outer index for each inner angle, then offset by +/- step to create stagger.
    outer_step = n_outer / n_inner  # usually >1
    for i, ia in enumerate(inner_angles):
        # approximate matching outer index (float)
        base_idx = int(np.round((ia / (2 * np.pi)) * n_outer)) % n_outer

        # offset in indices to choose two outer neighbors (front/back). add a small randomized jitter to avoid perfect symmetry
        front_idx = (base_idx + int(round(outer_step/2))) % n_outer
        back_idx = (base_idx - int(round(outer_step/2))) % n_outer

        # add slight extra offset to "front" and "back" so connections aren't radially perfect
        # compute slightly advanced angles for front/back
        # compute target outer balls (we'll pick the nearest actual outer ball index)
        front_ball = outer_balls[front_idx]
        back_ball = outer_balls[back_idx]

        inner_ball = inner_balls[i]

        # radial rest lengths (a bit shorter/longer to create pre-tension)
        rest_f = (inner_positions[i] - outer_positions[front_idx]).length() * (0.96 + rng.uniform(-0.02, 0.02))
        rest_b = (inner_positions[i] - outer_positions[back_idx]).length() * (0.96 + rng.uniform(-0.02, 0.02))

        springs.append(Spring(inner_ball, front_ball, rest_length=rest_f, stiffness=radial_stiffness))
        springs.append(Spring(inner_ball, back_ball, rest_length=rest_b, stiffness=radial_stiffness))

        # optionally add a small cross spring between the two outer balls near this inner ball
        # to provide extra local stiffness (makes tire keep shape)
        cross_rest = (outer_positions[front_idx] - outer_positions[back_idx]).length()
        springs.append(Spring(front_ball, back_ball, rest_length=cross_rest * 0.9, stiffness=cross_stiffness))

    # optional diagonal cross links between inner ring balls to increase shear strength
    # connect inner i to inner i+2 (skip-1 diagonals), but make them weaker
    diag_stiff = ring_stiffness * 0.25
    for i in range(n_inner):
        a = inner_balls[i]
        b = inner_balls[(i + 2) % n_inner]
        rest = (a.pos - b.pos).length()
        springs.append(Spring(a, b, rest_length=rest, stiffness=diag_stiff))

    # optional radial spokes from outer ring across to outer ring opposite side for extra rigidity (sparse)
    cross_outer_stiff = ring_stiffness * 0.2
    for i in range(0, n_outer, max(1, n_outer // 8)):  # pick ~8 spokes
        a = outer_balls[i]
        b = outer_balls[(i + n_outer//2) % n_outer]  # opposite
        rest = (a.pos - b.pos).length()
        springs.append(Spring(a, b, rest_length=rest, stiffness=cross_outer_stiff))

    return objects, springs



# balls = [
    # Ball((100, 120), radius=14, color=YELLOW, state='active'),            # 0 - small active
    # Ball((220, 100), radius=18, color=ORANGE, state='active'),            # 1 - connected chain
    # Ball((340, 120), radius=18, color=RED, state='active'),               # 2
    # Ball((460, 100), radius=22, color=BLUE, state='active'),              # 3 - heavier-looking
    # Ball((580, 140), radius=16, color=PURPLE, state='active'),            # 4 - offset
    # Ball((500, 100), radius=20, color=GREEN, state='static'),             # 5 - static anchor (acts like an anchor)
    # Ball((WIDTH*0.5, HEIGHT*0.25), radius=12, color=GRAY, state='active'),# 6 - suspended in center
    # Ball((WIDTH*0.75, HEIGHT*0.18), radius=10, color=WHITE, state='active')# 7 - light bob
# ]

balls = np.array([], dtype=Ball)

environment = np.array([
    # floor (wide)
    Surface((0, HEIGHT - 100), (WIDTH, HEIGHT - 40), color=GREEN, width=6, restitution=0.85, friction=0.8),
    # left wall
    Surface((40, 0), (40, HEIGHT), color=GRAY, width=10),
    # right wall
    Surface((WIDTH - 40, 0), (WIDTH - 40, HEIGHT), color=GRAY, width=10, facing_up=False),
    # # sloped ramp (gentle slope)
    # Surface((150, HEIGHT - 200), (420, HEIGHT - 320), color=ORANGE, width=6, restitution=0.6),
    # # small elevated platform
    # Surface((520, HEIGHT - 260), (700, HEIGHT - 260), color=YELLOW, width=6, restitution=0.7),
    # # short vertical divider (middle)
    # Surface((WIDTH*0.5, HEIGHT - 300), (WIDTH*0.5, HEIGHT - 180), color=GRAY, width=8),
    # ceiling
    Surface((0, 20), (WIDTH, 20), color=GRAY, width=6, restitution=0.2, facing_up=False)
], dtype=Surface)

springs = np.array([
    # chain connecting 0-1-2-3-4 (series)
    # Spring(balls[0], balls[1], rest_length=120, stiffness=30.0),
    # Spring(balls[1], balls[2], rest_length=120, stiffness=30.0),
    # Spring(balls[2], balls[3], rest_length=120, stiffness=28.0),
    # Spring(balls[3], balls[4], rest_length=140, stiffness=25.0),

    # # anchor spring from 4 -> static anchor at index 5 (to hold chain)
    # Spring(balls[4], balls[5], rest_length=180, stiffness=18.0),

    # # a cross connection for stability (2 -> 0)
    # Spring(balls[2], balls[0], rest_length=240, stiffness=12.0),

    # # a pair of small springs forming a V with central suspended ball (6)
    # Spring(balls[6], balls[1], rest_length=160, stiffness=22.0),
    # Spring(balls[6], balls[3], rest_length=160, stiffness=22.0),

    # # light bob connected to the anchor (7 -> 5) and to center (7 -> 6)
    # Spring(balls[7], balls[5], rest_length=140, stiffness=12.0),
    # Spring(balls[7], balls[6], rest_length=90, stiffness=10.0)
], dtype=Spring)

# Example usage:
# (This example call produces two lists `tire_objects` and `tire_springs`.)
center = (WIDTH/2, HEIGHT/2)  # or any (x,y)
tire_objects, tire_springs = generate_soft_tire(center, inner_radius=48, outer_radius=88,
                                                n_inner=16, n_outer=32,
                                                inner_ball_radius=5, outer_ball_radius=6, ring_stiffness=700.0,
                                                radial_stiffness=600.0, cross_stiffness=600.0)

# Then append these lists to your global objects/springs lists:
balls = np.concatenate((balls, np.array(tire_objects, dtype=Ball)))
springs = np.concatenate((springs, np.array(tire_springs, dtype=Spring)))