import pygame
import math
import random
from utils.constants import RESOLUTION
from .base import MicrogameTemplate, WhiteBoxSprite

class CarGame(MicrogameTemplate):
    """ Survive for 10 seconds. Avoid Pubsafe. """
    time_limit = 10.0
    
    def setup(self):
        self.player = WhiteBoxSprite("star.png", (0, 255, 0), (100, RESOLUTION[1]//2))
        self.accel = 800.0
        self.max_speed = 300.0
        
        self.enemy = WhiteBoxSprite("orb.png", (255, 0, 0), (RESOLUTION[0] - 100, RESOLUTION[1]//2))
        angle = random.uniform(math.pi/2, 3*math.pi/2)
        self.enemy.velocity = [math.cos(angle) * 250.0, math.sin(angle) * 250.0]

    def update(self, seconds):
        self.timer += seconds
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_LEFT]:  self.player.velocity[0] -= self.accel * seconds
        if keys[pygame.K_RIGHT]: self.player.velocity[0] += self.accel * seconds
        if keys[pygame.K_UP]:    self.player.velocity[1] -= self.accel * seconds
        if keys[pygame.K_DOWN]:  self.player.velocity[1] += self.accel * seconds

        speed = math.hypot(*self.player.velocity)
        if speed > self.max_speed:
            scale = self.max_speed / speed
            self.player.velocity[0] *= scale
            self.player.velocity[1] *= scale
            
        self.player.velocity[0] *= 0.95
        self.player.velocity[1] *= 0.95

        self.player.update(seconds)
        self.player.enforce_boundaries(RESOLUTION[0], RESOLUTION[1], bounce=False)
        
        self.enemy.update(seconds)
        self.enemy.enforce_boundaries(RESOLUTION[0], RESOLUTION[1], bounce=True)

        if self.player.rect.colliderect(self.enemy.rect):
            self.engine.lose_current_minigame()
            
        if self.timer >= self.time_limit:
            self.engine.win_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Dodge Pubsafe (Arrow Keys)!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 180, 50))
        self.player.draw(drawSurf)
        self.enemy.draw(drawSurf)