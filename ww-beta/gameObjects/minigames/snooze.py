import pygame
import os
import random
from utils.constants import RESOLUTION
from .base import MicrogameTemplate
from gameObjects.animated import Animated

class GiantAlarm(Animated):
    def __init__(self, center_position):
        super().__init__(center_position, "alarm.png")

        self.nFrames = 8
        self.framesPerSecond = 15
        self.target_size = (350, 350)

        self.image = pygame.transform.scale(self.image, self.target_size)
        self.rect = self.image.get_rect(center=self.position)

        self._flash_timer = 0.0
        self._flash_duration = 0.12

    def flash(self):
        self._flash_timer = self._flash_duration

    def update(self, seconds):
        super().update(seconds)
        self.image = pygame.transform.scale(self.image, self.target_size)
        self.rect = self.image.get_rect(center=self.position)

        if self._flash_timer > 0:
            self._flash_timer -= seconds

    def draw(self, drawSurf):
        img = self.image.copy()

        if self._flash_timer > 0:
            flash_surf = pygame.Surface(img.get_size(), pygame.SRCALPHA)
            alpha = int(180 * (self._flash_timer / self._flash_duration))
            flash_surf.fill((255, 255, 255, alpha))
            img.blit(flash_surf, (0, 0))

        drawSurf.blit(img, self.rect.topleft)


class SnoozeGame(MicrogameTemplate):
    time_limit = 3.0  

    def setup(self):
        self.alarm = GiantAlarm((RESOLUTION[0] // 2, RESOLUTION[1] // 2))
        self.clicks_needed = 3

        # Use the correct sleeping-Wario background instead of the car scene
        self.bg_image = pygame.transform.scale(
            pygame.image.load(os.path.join("images", "background.jpg")).convert(),
            list(map(int, RESOLUTION))
        )

        self._shake_timer = 0.0

        sheet = pygame.image.load(
            os.path.join("images", "ui", "keyboard_mouse.png")
        ).convert_alpha()
        _s = 4
        self._mouse_frames = [
            pygame.transform.scale(sheet.subsurface(pygame.Rect(503, 2,  18, 29)), (18*_s, 29*_s)),  
            pygame.transform.scale(sheet.subsurface(pygame.Rect(503, 34, 18, 29)), (18*_s, 29*_s)),  
        ]
        self._mouse_clicked = self._mouse_frames[1]  
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.alarm.rect.collidepoint(event.pos):
                self.clicks_needed -= 1
                self.alarm.framesPerSecond += 10
                self.alarm.flash()
                self._shake_timer = 0.08

    def update(self, seconds):
        self.timer += seconds
        if self.timer >= self.time_limit:
            self.engine.lose_current_minigame()
            return

        if self.clicks_needed <= 0:
            self.engine.win_current_minigame()
            return

        self.alarm.update(seconds)

        if self._shake_timer > 0:
            self._shake_timer -= seconds

    def draw(self, drawSurf):
        # Background (with brief screen-shake on click)
        shake_x = random.randint(-4, 4) if self._shake_timer > 0 else 0
        if self.bg_image:
            drawSurf.blit(self.bg_image, (shake_x, 0))
        else:
            drawSurf.fill((20, 10, 30))

        self.draw_timer_bar(drawSurf)

        _inner_right = int(RESOLUTION[0] * 217 / 240)  
        _inner_top   = int(RESOLUTION[1] * 15  / 160)  
        _sy = _inner_top + 8 + 14 + 8                 
        if self.alarm._flash_timer > 0:
            mouse_frame = self._mouse_clicked
        else:
            mouse_frame = self._mouse_frames[int(self.timer * 3) % 2]
        drawSurf.blit(mouse_frame, (_inner_right - mouse_frame.get_width() - 8, _sy))

        total_clicks = 3
        dot_radius = 10
        dot_spacing = 30
        dot_y = 95
        dot_x_start = RESOLUTION[0] // 2 - (total_clicks * dot_spacing) // 2
        clicked_so_far = total_clicks - self.clicks_needed

        for i in range(total_clicks):
            color = (255, 220, 0) if i < clicked_so_far else (60, 60, 60)
            pygame.draw.circle(drawSurf, color, (dot_x_start + i * dot_spacing, dot_y), dot_radius)
            pygame.draw.circle(drawSurf, (200, 200, 200), (dot_x_start + i * dot_spacing, dot_y), dot_radius, 2)

        self.alarm.draw(drawSurf)
        self.draw_border(drawSurf)
