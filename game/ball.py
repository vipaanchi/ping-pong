# ball.py
import pygame
import random

class Ball:
    def __init__(self, x, y, width, height, screen_width, screen_height):
        self.original_x = x
        self.original_y = y
        self.x = x
        self.y = y
        self.prev_x = x
        self.prev_y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.velocity_x = random.choice([-5, 5])
        self.velocity_y = random.choice([-3, 3])

    def move(self):
        # remember previous position (for swept test)
        self.prev_x = self.x
        self.prev_y = self.y

        # integrate
        self.x += self.velocity_x
        self.y += self.velocity_y

        # top/bottom bounce
        if self.y <= 0 or self.y + self.height >= self.screen_height:
            self.velocity_y *= -1

    def _swept_hit_x(self, paddle_rect: pygame.Rect) -> bool:
        """
        Returns True if during this frame the ball crossed the paddle's x-plane
        while vertically overlapping the paddle.
        """
        ball_prev_left   = self.prev_x
        ball_prev_right  = self.prev_x + self.width
        ball_left        = self.x
        ball_right       = self.x + self.width

        # vertical overlap required for a paddle hit
        vertically_overlaps = (
            (self.y + self.height) > paddle_rect.top and
            self.y < paddle_rect.bottom
        )
        if not vertically_overlaps:
            return False

        if self.velocity_x > 0:
            # moving right: crossed paddle's left edge this frame?
            return ball_prev_right <= paddle_rect.left and ball_right >= paddle_rect.left
        elif self.velocity_x < 0:
            # moving left: crossed paddle's right edge this frame?
            return ball_prev_left >= paddle_rect.right and ball_left <= paddle_rect.right
        return False  # no horizontal movement

    def check_collision(self, player, ai):
        """
        Robust collision:
        1) Prefer swept-x crossing to catch high-speed tunneling.
        2) Fallback to overlap check if speeds are low / already intersecting.
        3) Positional correction so the ball never sits inside the paddle.
        """
        player_rect = player.rect()
        ai_rect = ai.rect()

        hit = False

        # Swept test first (best for high speeds)
        if self._swept_hit_x(player_rect):
            # place ball just outside player's paddle
            self.x = player_rect.left - self.width - 0.01 if self.velocity_x > 0 else self.x
            self.velocity_x *= -1
            hit = True

        elif self._swept_hit_x(ai_rect):
            # place ball just outside AI paddle
            self.x = ai_rect.right + 0.01 if self.velocity_x < 0 else self.x
            self.velocity_x *= -1
            hit = True

        # Fallback: overlap test (covers slow or already-overlapping cases)
        if not hit:
            brect = self.rect()
            if brect.colliderect(player_rect):
                # push out on the correct side and flip
                self.x = player_rect.left - self.width - 0.01 if self.velocity_x > 0 else player_rect.right + 0.01
                self.velocity_x *= -1
                hit = True
            elif brect.colliderect(ai_rect):
                self.x = ai_rect.right + 0.01 if self.velocity_x < 0 else ai_rect.left - self.width - 0.01
                self.velocity_x *= -1
                hit = True

        # optional: add a tiny vertical tweak based on where it hit to avoid straight ping-ponging
        if hit:
            # center offsets vs. paddle to add a touch of "spin"
            paddle = player_rect if self.x < self.screen_width / 2 else ai_rect
            ball_center_y = self.y + self.height * 0.5
            paddle_center_y = paddle.centery
            self.velocity_y += (ball_center_y - paddle_center_y) * 0.03

    def reset(self):
        self.x = self.original_x
        self.y = self.original_y
        self.prev_x = self.x
        self.prev_y = self.y
        self.velocity_x = random.choice([-5, 5])
        self.velocity_y = random.choice([-3, 3])

    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
