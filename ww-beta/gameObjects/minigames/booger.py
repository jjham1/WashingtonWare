import os

import pygame
import random
from utils.constants import RESOLUTION
from .base import MicrogameTemplate
from gameObjects.drawable import Drawable


class WipePop:
    def __init__(self, pos):
        self.pos = pos
        self.life = 0.25
        self.max_life = 0.25

    def update(self, seconds):
        self.life -= seconds

    def draw(self, drawSurf):
        if self.life <= 0:
            return
        frac = 1 - (self.life / self.max_life)  
        alpha = int(220 * (self.life / self.max_life))
        radius = int(6 + 18 * frac)
        pop_surf = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(pop_surf, (180, 230, 80, alpha), (radius + 1, radius + 1), radius, 3)
        drawSurf.blit(pop_surf, (self.pos[0] - radius - 1, self.pos[1] - radius - 1))

    @property
    def dead(self):
        return self.life <= 0


class BoogerGame(MicrogameTemplate):
    time_limit = 4.0

    def setup(self):
        self.boogers = []
        self.pops = []

        _ix = int(RESOLUTION[0] * 23 / 240)          
        _iy = int(RESOLUTION[1] * 15 / 160)         
        _ir = int(RESOLUTION[0] * 217 / 240)         
        _ib = int(RESOLUTION[1] * 145 / 160)         
        _pad = 25 

        for _ in range(10):
            x = random.randint(_ix + _pad, _ir - _pad)
            y = random.randint(_iy + 50, _ib - _pad)  

            b = Drawable((x, y), "Booger.webp")
            b.image = pygame.transform.scale(b.image, (50, 50))
            b.rect = b.image.get_rect(center=(x, y))
            self.boogers.append(b)

        self._total = len(self.boogers)

        self.bg_image = pygame.transform.scale(
            pygame.image.load(os.path.join("images", "keyboard-background.jpg")).convert(),
            list(map(int, RESOLUTION))
        )

        sheet = pygame.image.load(
            os.path.join("images", "ui", "keyboard_mouse.png")
        ).convert_alpha()
        self._sprite_mouse = pygame.transform.scale(
            sheet.subsurface(pygame.Rect(503, 2, 18, 29)), (18 * 4, 29 * 4)
        )

    def handleEvent(self, event):
        pass  

    def update(self, seconds):
        self.timer += seconds
        if self.timer >= self.time_limit:
            self.engine.lose_current_minigame()
            return

        raw = pygame.mouse.get_pos()
        info = pygame.display.get_surface().get_size()
        mouse_pos = (int(raw[0] * RESOLUTION[0] / info[0]),
                     int(raw[1] * RESOLUTION[1] / info[1]))
        for b in self.boogers[:]:
            if b.rect.collidepoint(mouse_pos):
                self.pops.append(WipePop(b.rect.center))
                self.boogers.remove(b)

        for p in self.pops[:]:
            p.update(seconds)
            if p.dead:
                self.pops.remove(p)

        if len(self.boogers) == 0:
            self.engine.win_current_minigame()

    def draw(self, drawSurf):
        drawSurf.blit(self.bg_image, (0, 0))

        self.draw_timer_bar(drawSurf)

        _ir = int(RESOLUTION[0] * 217 / 240)  
        _iy = int(RESOLUTION[1] * 15  / 160)  
        _sy = _iy + 8 + 14 + 8                

        remaining = len(self.boogers)
        frac = remaining / max(self._total, 1)
        counter_color = (int(255 * frac), int(255 * (1 - frac)), 0)
        counter_text = self.font.render(f"{remaining} left", True, counter_color)
        drawSurf.blit(counter_text, (_ir - counter_text.get_width() - 8, _sy))

        drawSurf.blit(self._sprite_mouse,
                      (_ir - self._sprite_mouse.get_width() - 8,
                       _sy + counter_text.get_height() + 4))

        for b in self.boogers:
            b.draw(drawSurf)

        for p in self.pops:
            p.draw(drawSurf)
        self.draw_border(drawSurf)
