"""
Pong Game - A classic two-player paddle game using pygame.
Left paddle: W/S keys. Right paddle: Up/Down arrow keys.
"""

import pygame
import sys
import random

# --- Constants ---
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
PADDLE_SPEED = 8
BALL_SIZE = 15
BALL_SPEED_INITIAL = 7
SCORE_TO_WIN = 10  # Optional: game could end here, or play indefinitely

# Colors (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PADDLE_COLOR = (200, 200, 200)


class Paddle:
    """Represents a paddle that moves vertically and can deflect the ball."""

    def __init__(self, x: int, y: int, width: int = PADDLE_WIDTH, height: int = PADDLE_HEIGHT):
        self.rect = pygame.Rect(x, y, width, height)
        self.speed = PADDLE_SPEED

    def move(self, dy: int, screen_height: int) -> None:
        """Move paddle by dy, clamping to screen bounds."""
        self.rect.y += dy
        # Clamp to screen
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > screen_height:
            self.rect.bottom = screen_height

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the paddle on the given surface."""
        pygame.draw.rect(surface, PADDLE_COLOR, self.rect)


class Ball:
    """Ball that moves and bounces off walls and paddles."""

    def __init__(self, x: int, y: int, size: int = BALL_SIZE):
        self.rect = pygame.Rect(x, y, size, size)
        self.size = size
        # Random initial direction, but with horizontal component
        angle = random.uniform(-0.7, 0.7)  # Slight upward or downward
        self.vx = BALL_SPEED_INITIAL * (1 if random.random() > 0.5 else -1)
        self.vy = BALL_SPEED_INITIAL * 0.5 * (1 if random.random() > 0.5 else -1)
        # Normalize to keep speed consistent
        speed = (self.vx ** 2 + self.vy ** 2) ** 0.5
        if speed > 0:
            self.vx = (self.vx / speed) * BALL_SPEED_INITIAL
            self.vy = (self.vy / speed) * BALL_SPEED_INITIAL

    def reset(self, screen_width: int, screen_height: int) -> None:
        """Place ball at center and give new random direction."""
        self.rect.centerx = screen_width // 2
        self.rect.centery = screen_height // 2
        self.vx = BALL_SPEED_INITIAL * (1 if random.random() > 0.5 else -1)
        self.vy = BALL_SPEED_INITIAL * 0.5 * random.uniform(-1, 1)
        speed = (self.vx ** 2 + self.vy ** 2) ** 0.5
        if speed > 0:
            self.vx = (self.vx / speed) * BALL_SPEED_INITIAL
            self.vy = (self.vy / speed) * BALL_SPEED_INITIAL

    def update(self, screen_width: int, screen_height: int) -> None:
        """Move ball by velocity."""
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)
        # Bounce off top and bottom
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy = abs(self.vy)
        if self.rect.bottom >= screen_height:
            self.rect.bottom = screen_height
            self.vy = -abs(self.vy)

    def bounce_paddle(self, paddle_rect: pygame.Rect) -> bool:
        """
        If ball collides with paddle, reverse vx and optionally adjust vy.
        Returns True if a bounce occurred.
        """
        if self.rect.colliderect(paddle_rect):
            self.vx = -self.vx
            # Slight vertical nudge based on where ball hit paddle
            rel_y = (paddle_rect.centery - self.rect.centery) / (paddle_rect.height / 2)
            self.vy += rel_y * 1.5
            # Keep speed bounded
            max_vy = BALL_SPEED_INITIAL * 1.2
            self.vy = max(-max_vy, min(max_vy, self.vy))
            # Move ball out of paddle to avoid sticking
            if self.vx > 0:
                self.rect.left = paddle_rect.right
            else:
                self.rect.right = paddle_rect.left
            return True
        return False

    def is_out_left(self, screen_width: int) -> bool:
        """True if ball has passed the left edge (right player scores)."""
        return self.rect.right < 0

    def is_out_right(self, screen_width: int) -> bool:
        """True if ball has passed the right edge (left player scores)."""
        return self.rect.left > screen_width

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the ball."""
        pygame.draw.rect(surface, WHITE, self.rect)


def draw_score(surface: pygame.Surface, left_score: int, right_score: int, font: pygame.font.Font) -> None:
    """Draw left and right scores at top center of screen."""
    text_left = font.render(str(left_score), True, WHITE)
    text_right = font.render(str(right_score), True, WHITE)
    cx = surface.get_width() // 2
    margin = 80
    surface.blit(text_left, (cx - margin - text_left.get_width(), 20))
    surface.blit(text_right, (cx + margin, 20))


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Pong")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 72)

    # Create paddles (with small margin from edges)
    margin = 30
    left_paddle = Paddle(margin, WINDOW_HEIGHT // 2 - PADDLE_HEIGHT // 2)
    right_paddle = Paddle(
        WINDOW_WIDTH - margin - PADDLE_WIDTH,
        WINDOW_HEIGHT // 2 - PADDLE_HEIGHT // 2,
    )

    # Create ball and scores
    ball = Ball(
        WINDOW_WIDTH // 2 - BALL_SIZE // 2,
        WINDOW_HEIGHT // 2 - BALL_SIZE // 2,
    )
    left_score = 0
    right_score = 0
    reset_timer = 0  # Frames to wait before serving after a score

    running = True
    while running:
        # --- Event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- Input (keyboard) ---
        keys = pygame.key.get_pressed()
        left_dy = 0
        if keys[pygame.K_w]:
            left_dy -= PADDLE_SPEED
        if keys[pygame.K_s]:
            left_dy += PADDLE_SPEED
        left_paddle.move(left_dy, WINDOW_HEIGHT)

        right_dy = 0
        if keys[pygame.K_UP]:
            right_dy -= PADDLE_SPEED
        if keys[pygame.K_DOWN]:
            right_dy += PADDLE_SPEED
        right_paddle.move(right_dy, WINDOW_HEIGHT)

        # --- Game logic (only when not in reset delay) ---
        if reset_timer <= 0:
            ball.update(WINDOW_WIDTH, WINDOW_HEIGHT)
            ball.bounce_paddle(left_paddle.rect)
            ball.bounce_paddle(right_paddle.rect)

            # Check for score and reset ball
            if ball.is_out_left(WINDOW_WIDTH):
                right_score += 1
                ball.reset(WINDOW_WIDTH, WINDOW_HEIGHT)
                reset_timer = 60  # ~1 second delay before next serve
            elif ball.is_out_right(WINDOW_WIDTH):
                left_score += 1
                ball.reset(WINDOW_WIDTH, WINDOW_HEIGHT)
                reset_timer = 60
        else:
            reset_timer -= 1

        # --- Draw ---
        screen.fill(BLACK)
        left_paddle.draw(screen)
        right_paddle.draw(screen)
        ball.draw(screen)
        draw_score(screen, left_score, right_score, font)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()