import pygame
import random
from utils.constants import RESOLUTION
from .base import MicrogameTemplate, WhiteBoxSprite

class MatchGame(MicrogameTemplate):
    """ High-speed matching game (<2 seconds). Find the Star! """
    time_limit = 2.0
    
    def setup(self):
        self.cards = []
        positions = [(RESOLUTION[0]//4, RESOLUTION[1]//2),
                     (RESOLUTION[0]//2, RESOLUTION[1]//2),
                     (RESOLUTION[0]*3//4, RESOLUTION[1]//2)]
                     
        correct_index = random.randint(0, 2)
        
        for i in range(3):
            if i == correct_index:
                card = WhiteBoxSprite("star.png", (255, 255, 0), positions[i], (100, 100))
                card.is_target = True
            else:
                card = WhiteBoxSprite("orb.png", (100, 100, 255), positions[i], (100, 100))
                card.is_target = False
            self.cards.append(card)

    def handleEvent(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for card in self.cards:
                if card.rect.collidepoint(event.pos):
                    if card.is_target:
                        self.engine.win_current_minigame()
                    else:
                        self.engine.lose_current_minigame()

    def update(self, seconds):
        self.timer += seconds
        if self.timer >= self.time_limit:
            self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Click the Star!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 80, 50))
        for card in self.cards:
            card.draw(drawSurf)