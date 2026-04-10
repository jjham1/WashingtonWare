import pygame
import os
from utils.constants import RESOLUTION
from gameObjects import Drawable


class MicrogameTemplate(object):

    _border_overlay = None  

    @classmethod
    def _build_border_overlay(cls):
        """Build a border overlay from car-background.jpg with a transparent centre hole."""

        bg = pygame.image.load(os.path.join("images", "car", "car-background.jpg")).convert()
        w, h = int(RESOLUTION[0]), int(RESOLUTION[1])
        bg_scaled = pygame.transform.scale(bg, (w, h))
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.blit(bg_scaled, (0, 0))

        ix = int(w * 23 / 240)
        iy = int(h * 15 / 160)
        iw = int(w * 217 / 240) - ix
        ih = int(h * 145 / 160) - iy
        overlay.fill((0, 0, 0, 0), pygame.Rect(ix, iy, iw, ih))
        cls._border_overlay = overlay

    def draw_border(self, drawSurf):
        """Blit the checkerboard border on top of all game content."""
        if MicrogameTemplate._border_overlay is None:
            MicrogameTemplate._build_border_overlay()
        drawSurf.blit(MicrogameTemplate._border_overlay, (0, 0))

    def draw_timer_bar(self, drawSurf):
        """Draw a countdown bar just inside the top of the inner border area."""
        ix = int(RESOLUTION[0] * 23 / 240)  
        iy = int(RESOLUTION[1] * 15 / 160)   
        iw = int(RESOLUTION[0] * 217 / 240) - ix  
        bar_x = ix + 8
        bar_w = iw - 16
        bar_y = iy + 8
        bar_h = 14
        frac = max(0.0, 1.0 - self.timer / self.time_limit)

        r = int(255 * min(1.0, 2.0 * (1.0 - frac)))
        g = int(220 * min(1.0, 2.0 * frac))
        fill_color = (r, g, 0)

        pygame.draw.rect(drawSurf, (30, 30, 30), (bar_x, bar_y, bar_w, bar_h), border_radius=4)

        fill_w = int(frac * bar_w)
        if fill_w > 0:
            pygame.draw.rect(drawSurf, fill_color, (bar_x, bar_y, fill_w, bar_h), border_radius=4)

        pygame.draw.rect(drawSurf, (180, 180, 180), (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4)

    def __init__(self, engine):
        self.engine = engine
        self.font = pygame.font.Font(None, 36)
        self.reset()

    def reset(self):
        self.timer = 0.0
        self.setup()
        
    def setup(self): pass
    def handleEvent(self, event): pass
    def update(self, seconds): pass
    
    def draw(self, drawSurf):
        import os
        bg_path = os.path.join("images", "car", "car-background.jpg")
        try:
            bg = pygame.image.load(bg_path).convert()
            drawSurf.blit(pygame.transform.scale(bg, list(map(int, RESOLUTION))), (0, 0))
        except Exception:
            drawSurf.fill((40, 40, 60))

        self.draw_timer_bar(drawSurf)