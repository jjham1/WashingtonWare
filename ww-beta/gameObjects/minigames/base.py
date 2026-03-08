import pygame
from utils.constants import RESOLUTION
from gameObjects import Drawable # <--- Importing your existing Drawable!

class WhiteBoxSprite(Drawable):
    """ Inherits from your existing Drawable but adds velocity, boundaries, and a fallback. """
    def __init__(self, image_name, fallback_color, position, size=(50, 50)):
        self.size = size
        self.velocity = [0.0, 0.0]
        
        try:
            # Uses the __init__ from your original drawable.py
            super().__init__(position, f"{image_name}")
            self.image = pygame.transform.scale(self.image, size)
        except Exception:
            # Fallback: Create a colored square if the image file is missing
            self.position = list(position)
            self.image = pygame.Surface(size)
            self.image.fill(fallback_color)
            
        self.rect = self.image.get_rect()
        self.rect.center = self.position

    def update(self, seconds):
        self.position[0] += self.velocity[0] * seconds
        self.position[1] += self.velocity[1] * seconds
        self.rect.center = self.position

    # Overriding draw() to use the rect for precise collision and positioning
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        
    def enforce_boundaries(self, width, height, bounce=False):
        if self.rect.left < 0:
            self.position[0] = self.size[0] / 2
            if bounce: self.velocity[0] = abs(self.velocity[0])
            else: self.velocity[0] = 0
                
        elif self.rect.right > width:
            self.position[0] = width - self.size[0] / 2
            if bounce: self.velocity[0] = -abs(self.velocity[0])
            else: self.velocity[0] = 0

        if self.rect.top < 0:
            self.position[1] = self.size[1] / 2
            if bounce: self.velocity[1] = abs(self.velocity[1])
            else: self.velocity[1] = 0
            
        elif self.rect.bottom > height:
            self.position[1] = height - self.size[1] / 2
            if bounce: self.velocity[1] = -abs(self.velocity[1])
            else: self.velocity[1] = 0

class MicrogameTemplate(object):
    """Base class to ensure all minigames interface with the Engine."""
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
        drawSurf.fill((40, 40, 60))
        time_text = self.font.render(f"Time: {max(0, self.time_limit - self.timer):.1f}", True, (255, 255, 255))
        drawSurf.blit(time_text, (10, 10))