import pygame
import sys
import numpy as np

from ball import Ball
# from surface import Surface
# from spring import Spring

from onscreen_objects import balls, environment, springs

# Initialize Pygame
pygame.init()

# Set up display
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Phyziks")

# Define colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (200, 200, 200)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
SKY_BLUE = (135, 206, 235)

# Define fonts
FONT = pygame.font.SysFont("Arial", 24)
BIG_FONT = pygame.font.SysFont("Arial", 48)
TITLE_FONT = pygame.font.SysFont("Arial", 72)

FPS = 120
SUBSTEPS = 5


GRAVITY = pygame.math.Vector2(0, 100)  # pixels per second squared


def render(balls):

    screen.fill(SKY_BLUE)
    for obj in balls:
        obj.draw(screen)

def simulate(balls, environment, springs):

    dt = 2.0 / (FPS * SUBSTEPS)

    for obj in balls:
        #if out of bounds, delete
        if obj.y - obj.radius > HEIGHT or obj.x + obj.radius < 0 or obj.x - obj.radius > WIDTH:
            balls = np.delete(balls, np.where(balls == obj))
            # print("Object removed for being out of bounds")
            continue



        for surface in environment:
            obj.handle_collision_surface(surface)
        for other_ball in balls:
            if other_ball != obj:
                obj.handle_collision_object(other_ball)
        
        if obj.state == 'active':
            obj.acc += GRAVITY
            obj.simulate(dt)
    
    for spring in springs:
        spring.apply_force()
 



#game loop
def main():
    clock = pygame.time.Clock()
    running = True

    global balls
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_press_pos = pygame.mouse.get_pos()
                new_ball = Ball(mouse_press_pos, radius=15, color=WHITE)
                balls = np.append(balls, new_ball)
                
            
            if event.type == pygame.MOUSEBUTTONUP:
                if balls.size > 0:
                    mouse_release_pos = pygame.mouse.get_pos()
                    last_ball = balls[-1]
                    # Calculate velocity based on drag distance
                    velocity = pygame.math.Vector2(
                        mouse_release_pos[0] - mouse_press_pos[0],
                        mouse_release_pos[1] - mouse_press_pos[1]
                    ) 
                    last_ball.vel = velocity
                    last_ball.state = 'active'
                
        for _ in range(SUBSTEPS):  # Sub-steps for stability
            simulate(balls, environment, springs)
        all_entities = np.concatenate((balls, environment, springs))
        render(all_entities)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()