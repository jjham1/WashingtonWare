import pygame
import random
from utils.constants import RESOLUTION
from .base import MicrogameTemplate, WhiteBoxSprite

class BoogerGame(MicrogameTemplate):
    """ Visual Game: Swipe boogers before they fall onto keyboard. """
    time_limit = 5.0
    
    def setup(self):
        self.boogers = []
        for i in range(3):
            x_pos = random.randint(100, RESOLUTION[0] - 100)
            y_pos = random.randint(-150, -50)
            booger = WhiteBoxSprite("orb.png", (0, 200, 0), (x_pos, y_pos), (40, 40))
            booger.velocity[1] = random.uniform(100, 150)
            self.boogers.append(booger)

    def handleEvent(self, event):
        if event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
            self.check_hit(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.check_hit(event.pos)
            
    def check_hit(self, mouse_pos):
        for booger in self.boogers[:]:
            if booger.rect.collidepoint(mouse_pos):
                self.boogers.remove(booger)

    def update(self, seconds):
        self.timer += seconds
        
        if not self.boogers:
            self.engine.win_current_minigame()
            
        for booger in self.boogers:
            booger.update(seconds)
            if booger.rect.bottom > RESOLUTION[1]:
                self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Swipe the falling Boogers!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 160, 50))
        for booger in self.boogers:
            booger.draw(drawSurf)