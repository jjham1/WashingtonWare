from gameObjects import Drawable
import pygame
import os

class TextEntry(Drawable):
    if not pygame.font.get_init():
        pygame.font.init()

    FONT_FOLDER = "fonts"
    DEFAULT_FONT = "PressStart2P.ttf"
    DEFAULT_SIZE = 16

    FONTS = {
       "title": pygame.font.Font(os.path.join(FONT_FOLDER, DEFAULT_FONT), 36),
       "default" : pygame.font.Font(os.path.join(FONT_FOLDER, DEFAULT_FONT), DEFAULT_SIZE),
       "default8" : pygame.font.Font(os.path.join(FONT_FOLDER, DEFAULT_FONT), 8)
    }

    def __init__(self, position, text, font="default", color=(255,255,255)):
        super().__init__(position, "")
        self.color = color

        shadow_offset = 4 if font == "title" else 2
        line_spacing = 6  

        lines = text.split("\n")
        font_obj = TextEntry.FONTS[font]

        line_surfaces = [font_obj.render(line, False, self.color) for line in lines]
        shadow_surfaces = [font_obj.render(line, False, (0, 0, 0)) for line in lines]

        # Calculate total surface size
        max_width = max(s.get_width() for s in line_surfaces) if line_surfaces else 0
        line_height = line_surfaces[0].get_height() if line_surfaces else 0
        total_height = line_height * len(lines) + line_spacing * (len(lines) - 1)

        self.image = pygame.Surface(
            (max_width + shadow_offset, total_height + shadow_offset),
            pygame.SRCALPHA
        )

        y = 0
        for base_surf, shadow_surf in zip(line_surfaces, shadow_surfaces):
            self.image.blit(shadow_surf, (shadow_offset, y + shadow_offset))
            self.image.blit(base_surf, (0, y))
            y += line_height + line_spacing
