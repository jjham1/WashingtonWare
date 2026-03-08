import pygame
from utils.constants import RESOLUTION
from .base import MicrogameTemplate, WhiteBoxSprite

class RunGame(MicrogameTemplate):
    """ Long-world obstacle game. Jump over obstacles! """
    time_limit = 15.0
    
    def setup(self):
        self.player = WhiteBoxSprite("star.png", (255, 255, 0), (100, RESOLUTION[1] - 100))
        self.gravity = 900.0
        self.is_jumping = False
        self.obstacles = []
        self.spawn_timer = 0.0

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_UP:
            if not self.is_jumping:
                self.player.velocity[1] = -500.0
                self.is_jumping = True

    def update(self, seconds):
        self.timer += seconds
        self.spawn_timer += seconds
        
        self.player.velocity[1] += self.gravity * seconds
        self.player.update(seconds)
        
        if self.player.rect.bottom >= RESOLUTION[1] - 50:
            self.player.rect.bottom = RESOLUTION[1] - 50
            self.player.position[1] = self.player.rect.center[1]
            self.player.velocity[1] = 0
            self.is_jumping = False
            
        if self.spawn_timer > 1.5:
            obs = WhiteBoxSprite("orb.png", (200, 0, 0), (RESOLUTION[0] + 50, RESOLUTION[1] - 75))
            obs.velocity[0] = -350.0
            self.obstacles.append(obs)
            self.spawn_timer = 0.0
            
        for obs in self.obstacles[:]:
            obs.update(seconds)
            if self.player.rect.colliderect(obs.rect):
                self.engine.lose_current_minigame()
            if obs.rect.right < 0:
                self.obstacles.remove(obs)
                
        if self.timer >= self.time_limit:
            self.engine.win_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Press UP to jump obstacles!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 180, 50))
        
        pygame.draw.rect(drawSurf, (100, 100, 100), (0, RESOLUTION[1]-50, RESOLUTION[0], 50))
        self.player.draw(drawSurf)
        for obs in self.obstacles:
            obs.draw(drawSurf)