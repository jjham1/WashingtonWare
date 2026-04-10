import pygame
import os
from utils.constants import RESOLUTION
from .base import MicrogameTemplate

BAR_W = 400
BAR_H = 44
BAR_X = RESOLUTION[0] // 2 - BAR_W // 2
PLAYER_BAR_Y = 220
SERVER_BAR_Y = 370


def _draw_bar(drawSurf, x, y, w, h, frac, fill_color, label, font, label_color=(200, 200, 200)):
    """Draw a labelled progress bar."""

    label_surf = font.render(label, True, label_color)
    drawSurf.blit(label_surf, (x, y - label_surf.get_height() - 6))

    # Track
    pygame.draw.rect(drawSurf, (60, 60, 60), (x, y, w, h), border_radius=6)

    # Fill
    fill_w = int(min(1.0, frac) * w)
    if fill_w > 0:
        pygame.draw.rect(drawSurf, fill_color, (x, y, fill_w, h), border_radius=6)

    # Border
    pygame.draw.rect(drawSurf, (160, 160, 160), (x, y, w, h), 2, border_radius=6)

    # Percentage text inside bar
    pct_surf = font.render(f"{int(frac * 100)}%", True, (255, 255, 255))
    pct_x = x + w // 2 - pct_surf.get_width() // 2
    pct_y = y + h // 2 - pct_surf.get_height() // 2
    drawSurf.blit(pct_surf, (pct_x, pct_y))


class RunGame(MicrogameTemplate):
    time_limit = 8.0

    def setup(self):
        self.progress = 0.0
        self.server_progress = 0.0
        self.goal = 100.0
        self._last_mash_flash = 0.0

        self.bg_image = pygame.transform.scale(
            pygame.image.load(os.path.join("images", "background.jpg")).convert(),
            list(map(int, RESOLUTION))
        )

        sheet = pygame.image.load(
            os.path.join("images", "ui", "keyboard_mouse.png")
        ).convert_alpha()
        _s = 3

        self._space_frames = [
            pygame.transform.scale(sheet.subsurface(pygame.Rect(36,  608, 104, 16)), (104*_s, 16*_s)),  # up
            pygame.transform.scale(sheet.subsurface(pygame.Rect(148, 608, 104, 16)), (104*_s, 16*_s)),  # down
        ]
        self._space_pressed = self._space_frames[1]

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.progress += 8.0
            self._last_mash_flash = 0.15 

    def update(self, seconds):
        self.timer += seconds
        if self.timer >= self.time_limit:
            self.engine.lose_current_minigame()
            return

        self.server_progress += 25.0 * seconds

        if self._last_mash_flash > 0:
            self._last_mash_flash -= seconds

        if self.server_progress >= self.goal:
            self.engine.lose_current_minigame()
            return

        if self.progress >= self.goal:
            self.engine.win_current_minigame()

    def draw(self, drawSurf):
        drawSurf.blit(self.bg_image, (0, 0))

        self.draw_timer_bar(drawSurf)

        _iy = int(RESOLUTION[1] * 15 / 160)   
        _sy = _iy + 8 + 14 + 8                
        if self._last_mash_flash > 0:
            space_frame = self._space_pressed
        else:
            space_frame = self._space_frames[int(self.timer * 3) % 2]
        sx = RESOLUTION[0] // 2 - space_frame.get_width() // 2
        drawSurf.blit(space_frame, (sx, _sy))

        # --- Player progress bar ---
        g = 200 + int(55 * min(1.0, self._last_mash_flash / 0.15))
        player_color = (0, g, 80)
        _draw_bar(
            drawSurf,
            BAR_X, PLAYER_BAR_Y, BAR_W, BAR_H,
            self.progress / self.goal,
            player_color,
            "YOUR REGISTRATION",
            self.font,
            label_color=(100, 255, 150)
        )

        pygame.draw.rect(drawSurf, (255, 255, 0), (BAR_X + BAR_W - 3, PLAYER_BAR_Y, 3, BAR_H))

        srv_frac = self.server_progress / self.goal
        r = int(255 * min(1.0, srv_frac * 1.5))
        g2 = int(200 * max(0.0, 1.0 - srv_frac))
        server_color = (r, g2, 0)

        _draw_bar(
            drawSurf,
            BAR_X, SERVER_BAR_Y, BAR_W, BAR_H,
            srv_frac,
            server_color,
            "SERVER LOAD",
            self.font,
            label_color=(255, 120, 120)
        )

        if srv_frac > 0.75:
            warn = self.font.render("!! OVERLOADING !!", True, (255, 60, 60))
            drawSurf.blit(warn, (RESOLUTION[0] // 2 - warn.get_width() // 2,
                                  SERVER_BAR_Y + BAR_H + 10))
        self.draw_border(drawSurf)
