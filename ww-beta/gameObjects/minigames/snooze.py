import pygame
import random
import math
from utils.constants import RESOLUTION
from .base import MicrogameTemplate, WhiteBoxSprite

class SnoozeGame(MicrogameTemplate):
    """ Drag Wario’s arm away from the Snooze button! """
    time_limit = 4.0
    
    def setup(self):
        self.boogers = []
        for i in range(3):
            # FIXED: Cast RESOLUTION[0] to an int so random.randint doesn't panic
            x_pos = random.randint(100, int(RESOLUTION[0]) - 100)
            y_pos = random.randint(-150, -50)
            booger = WhiteBoxSprite("orb.png", (0, 200, 0), (x_pos, y_pos), (40, 40))
            booger.velocity[1] = random.uniform(100, 150) # Falling down
            self.boogers.append(booger)

    def handleEvent(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.arm.rect.collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.arm.position = list(event.pos)

    def update(self, seconds):
        self.timer += seconds
        self.arm.update(seconds)
        
        dist = math.hypot(self.arm.position[0] - self.button.position[0], 
                          self.arm.position[1] - self.button.position[1])
                          
        if dist > 250:
            self.engine.win_current_minigame()
        elif self.timer >= self.time_limit:
            self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Drag the arm off the snooze!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 150, 50))
        self.button.draw(drawSurf)
        self.arm.draw(drawSurf)