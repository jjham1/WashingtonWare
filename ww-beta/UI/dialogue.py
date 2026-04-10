import pygame
from utils.constants import RESOLUTION, SCALE

class DialogueBox(object):
    def __init__(self, dialogue_list):
        self.dialogue_list = dialogue_list
        self.current_page = 0
        
        self.current_char_index = 0.0
        self.chars_per_second = 45.0 
        self.is_typing = True
        self.is_finished = False 
        
        self.font = pygame.font.Font(None, 24)
        self.box_height = 60
        self.box_rect = pygame.Rect(0, RESOLUTION[1] - self.box_height, RESOLUTION[0], self.box_height)
        self.bg_color = (20, 20, 40)
        self.border_color = (200, 200, 200)
        self.text_color = (255, 255, 255)

    def reset(self, new_dialogue=None):
        if new_dialogue:
            self.dialogue_list = new_dialogue
        self.current_page = 0
        self.current_char_index = 0.0
        self.is_typing = True
        self.is_finished = False

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN and event.key in [pygame.K_SPACE, pygame.K_RETURN] or \
           event.type == pygame.MOUSEBUTTONDOWN:
            
            if self.is_typing:
                self.current_char_index = len(self.dialogue_list[self.current_page])
                self.is_typing = False
            else:
                self.current_page += 1
                self.current_char_index = 0.0
                self.is_typing = True
                
                if self.current_page >= len(self.dialogue_list):
                    self.is_finished = True

    def update(self, seconds):
        if not self.is_finished and self.is_typing:
            self.current_char_index += self.chars_per_second * seconds
            
            target_text = self.dialogue_list[self.current_page]
            if self.current_char_index >= len(target_text):
                self.current_char_index = len(target_text)
                self.is_typing = False

    def draw(self, drawSurf):
        if self.is_finished:
            return

        pygame.draw.rect(drawSurf, self.bg_color, self.box_rect)
        pygame.draw.rect(drawSurf, self.border_color, self.box_rect, 2) 

        full_text = self.dialogue_list[self.current_page]
        display_text = full_text[:int(self.current_char_index)]

        text_surface = self.font.render(display_text, True, self.text_color)
        drawSurf.blit(text_surface, (self.box_rect.x + 10, self.box_rect.y + 10))
        
        if not self.is_typing and (pygame.time.get_ticks() % 1000) < 500:
            cursor = self.font.render(">", True, (255, 255, 0))
            drawSurf.blit(cursor, (self.box_rect.right - 20, self.box_rect.bottom - 25))