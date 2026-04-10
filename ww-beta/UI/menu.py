from gameObjects import Drawable
from utils.vector import vec, magnitude
from utils.constants import RESOLUTION
from . import TextEntry

import pygame
import math


class AbstractMenu(Drawable):
    def __init__(self,
                 background,
                 fontName = "default",
                 color    = (255, 255, 255)):
        super().__init__((0, 0), background)

        self.image = pygame.transform.scale(self.image, list(map(int, RESOLUTION)))

        self.options = {}

        self.color = color
        self.font = fontName

    def addOption(self,
                  key,
                  text,
                  position,
                  center = None):
        self.options[key] = TextEntry(position,
                                      text,
                                      self.font,
                                      self.color)
        optionSize = self.options[key].getSize()

        if center is not None:
            if center == "both":
                offset = optionSize // 2
            elif center == "horizontal":
                offset = vec(optionSize[0] // 2, 0)
            elif center == "vertical":
                offset = vec(0, optionSize[1] // 2)
            else:
                offset = vec(0, 0)

            self.options[key].position -= offset

    def update(self, seconds):
        pass

    def draw(self, surface):
        super().draw(surface)

        for item in self.options.values():
            item.draw(surface)


class EventMenu(AbstractMenu):
    def __init__(self,
                 background,
                 fontName = "default",
                 color    = (255, 255, 255)):
        super().__init__(background, fontName, color)

        self.eventMap = {}

        self._pulse_time = 0.0          
        self._pulse_keys = set()        

    def addOption(self,
                  key,
                  text,
                  position,
                  eventLambda,
                  center = None,
                  pulse  = False):

        super().addOption(key, text, position, center)
        self.eventMap[key] = eventLambda

        if pulse:
            self._pulse_keys.add(key)

    def update(self, seconds):
        self._pulse_time += seconds

    def handleEvent(self, event):
        for key in self.eventMap.keys():
            function = self.eventMap[key]
            if function(event):
                return key

    def draw(self, surface):
        surface.blit(self.image, (0, 0))

        for key, item in self.options.items():
            if key in self._pulse_keys:
                alpha = int(120 + 135 * (0.5 + 0.5 * math.sin(self._pulse_time * 3.0)))
                tmp = item.image.copy()
                tmp.set_alpha(alpha)
                surface.blit(tmp, tuple(item.position))
            else:
                item.draw(surface)
