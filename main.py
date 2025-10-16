import pygame
from game.game_engine import GameEngine

# Initialize pygame/Start application
pygame.init()

# SCREEN dimensions
WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong - Pygame Version")

# Colors
BLACK = (0, 0, 0)

# Clock
clock = pygame.time.Clock()
FPS = 60

# Game engine
engine = GameEngine(WIDTH, HEIGHT)

def main():
    running = True
    while running:
        # Handle quit event
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Fill background
        SCREEN.fill(BLACK)

        # Update game logic
        engine.handle_input()
        engine.update()

        # Render game frame
        engine.render(SCREEN)
        pygame.display.flip()

        # Check for win condition
        engine.check_game_over(SCREEN)

        # Cap FPS
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()

