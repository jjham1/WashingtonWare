import os
import pygame
from utils.constants import RESOLUTION
from . import Drawable
from utils import SpriteManager

class Animated(Drawable):
    
    def __init__(self, position=(0,0), fileName=""):
        super().__init__(position, fileName, (0,0))
        self.fileName = fileName
        self.row = 0
        self.frame = 0
        self.nFrames = 1
        self.animate = True
        self.framesPerSecond = 8
        self.animationTimer = 0
        self.FSManimated = None
    
    def update(self, seconds):
        if self.FSManimated:
            self.FSManimated.updateState()
            
        if not self.animate:
            return
        
        self.animationTimer += seconds 
           
        if self.animationTimer > 1 / self.framesPerSecond:
            self.frame += 1
            self.frame %= self.nFrames
            self.animationTimer -= 1 / self.framesPerSecond
            self.image = SpriteManager.getInstance().getSprite(self.fileName,
                                        (self.frame, self.row))


class AnimatedBackground(Drawable):
    """ An animated fullscreen background that manages its own frames and timer. """
    def __init__(self, subfolder, file_list, fps=10):
        super().__init__((0,0), "")
        
        self.frames = self.load_specific_frames(subfolder, file_list)
        self.image = self.frames[0] 
        
        self.nFrames = len(self.frames)
        self.fps = fps
        self.animationTimer = 0.0
        self.frame_index = 0

    def load_specific_frames(self, subfolder, file_list):
        frames = []
        for filename in file_list:
            try:
                filepath = os.path.join("images", subfolder, filename)
                img = pygame.image.load(filepath).convert()
                img = pygame.transform.scale(img, list(map(int, RESOLUTION)))
                frames.append(img)
            except Exception as e:
                print(f"Could not load {filepath}: {e}")
                
        if not frames:
            fallback = pygame.Surface(list(map(int, RESOLUTION)))
            fallback.fill((0, 0, 0))
            return [fallback]
        return frames

    def update(self, seconds):
        self.animationTimer += seconds
        if self.animationTimer >= 1.0 / self.fps:
            self.frame_index = (self.frame_index + 1) % self.nFrames
            self.animationTimer -= 1.0 / self.fps
            self.image = self.frames[self.frame_index]


class AnimatedSpriteBackground(Animated):
    """ An animated background that reads from a Sprite Sheet and scales UNIFORMLY """
    def __init__(self, fileName, nFrames, fps=10):
        super().__init__((0,0), fileName)
        self.nFrames = nFrames
        self.framesPerSecond = fps
        
        self._scale_and_center()

    def update(self, seconds):
        super().update(seconds)
        self._scale_and_center()
        
    def _scale_and_center(self):
        """ Scales the image to fit the screen without stretching it, and centers it. """
        raw_width, raw_height = self.image.get_size()

        scale_factor = min(RESOLUTION[0] / raw_width, RESOLUTION[1] / raw_height)
        
        new_width = int(raw_width * scale_factor)
        new_height = int(raw_height * scale_factor)
        
        self.image = pygame.transform.scale(self.image, (new_width, new_height))
        
        self.position[0] = (RESOLUTION[0] - new_width) // 2
        self.position[1] = (RESOLUTION[1] - new_height) // 2