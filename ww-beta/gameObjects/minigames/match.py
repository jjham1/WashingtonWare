import pygame
import os
from utils.constants import RESOLUTION
from .base import MicrogameTemplate


class MatchGame(MicrogameTemplate):
    time_limit = 5.0

    def setup(self):
        self.target_word = "I'm-A+Wario||6769"
        self.current_input = ""
        self.big_font = pygame.font.Font(None, 72)
        self._cursor_blink = 0.0

        self.bg_image = pygame.transform.scale(
            pygame.image.load(os.path.join("images", "background.jpg")).convert(),
            list(map(int, RESOLUTION))
        )

        sheet = pygame.image.load(
            os.path.join("images", "ui", "keyboard_mouse.png")
        ).convert_alpha()
        kb_raw = sheet.subsurface(pygame.Rect(0, 16, 280, 96))
        kb_sprite = pygame.transform.scale(kb_raw, (560, 192))

        _inner_bot = int(RESOLUTION[1] * 145 / 160)   
        self._kb_y  = _inner_bot - kb_sprite.get_height()  
        kb_layer = kb_sprite.copy()
        kb_layer.set_alpha(160)
        kb_x = (RESOLUTION[0] - kb_sprite.get_width()) // 2
        self.bg_image.blit(kb_layer, (kb_x, self._kb_y))

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.current_input = self.current_input[:-1]
            elif len(self.current_input) < len(self.target_word):
                if event.unicode.isprintable() and len(event.unicode) > 0:
                    self.current_input += event.unicode

    def update(self, seconds):
        self.timer += seconds
        self._cursor_blink = (self._cursor_blink + seconds) % 1.0

        if self.timer >= self.time_limit:
            self.engine.lose_current_minigame()
            return

        if self.current_input == self.target_word:
            self.engine.win_current_minigame()

    def draw(self, drawSurf):
        drawSurf.blit(self.bg_image, (0, 0))

        self.draw_timer_bar(drawSurf)

        _inner_top = int(RESOLUTION[1] * 15 / 160)   # 56
        pw_cy = (_inner_top + self._kb_y) // 2
        target_surf = self.big_font.render(self.target_word, True, (70, 80, 100))
        target_rect = target_surf.get_rect(center=(RESOLUTION[0] // 2, pw_cy))
        drawSurf.blit(target_surf, target_rect)

        on_track = self.target_word.startswith(self.current_input)
        text_color = (80, 255, 80) if on_track else (255, 60, 60)
        typed_surf = self.big_font.render(self.current_input, True, text_color)
        drawSurf.blit(typed_surf, target_rect.topleft)

        # --- Blinking cursor ---
        if self._cursor_blink < 0.5:  
            cursor_x = target_rect.left + typed_surf.get_width() + 2
            cursor_y = target_rect.top
            cursor_h = typed_surf.get_height()
            pygame.draw.rect(drawSurf, text_color, (cursor_x, cursor_y + 4, 3, cursor_h - 8))

        # --- Input box underline ---
        box_top = target_rect.bottom + 8
        box_color = (80, 255, 80) if on_track else (255, 60, 60)
        pygame.draw.rect(
            drawSurf, box_color,
            (target_rect.left, box_top, target_rect.width, 2)
        )

        # --- Progress hint: how many chars matched ---
        matched = len(self.current_input) if on_track else 0
        progress_text = self.font.render(
            f"{matched}/{len(self.target_word)} chars", True, (120, 120, 160)
        )
        drawSurf.blit(progress_text, (RESOLUTION[0] // 2 - progress_text.get_width() // 2,
                                      box_top + 14))
        self.draw_border(drawSurf)
