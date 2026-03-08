from FSMs.screen import ScreenManagerFSM
from gameObjects.engine import GameEngine
from . import TextEntry, EventMenu
from gameObjects import GameEngine
from utils.vector import vec
from utils.constants import RESOLUTION

from pygame.locals import *

class ScreenManager(object):
      
    def __init__(self):
        self.state = ScreenManagerFSM(self)

        self.game = GameEngine(self.state)

        self.pausedText = TextEntry(vec(0,0),
                                    "Paused")
        
        size = self.pausedText.getSize()
        midpoint = RESOLUTION // 2 - size
        self.pausedText.position = vec(*midpoint)
        
        # --- MENUS ---
        # 1. Main Menu
        self.mainMenu = EventMenu("background.png", 
                                  fontName="default8")
        
        self.mainMenu.addOption("start", 
                                "Start Registration",
                                 RESOLUTION // 2 - vec(0,50),
                                 lambda x: x.type == KEYDOWN and x.key in [K_s, K_SPACE, K_RETURN],
                                 center="both")
        
        # 2. Win Menu
        self.winMenu = EventMenu("background.png", 
                                  fontName="default8")
        
        self.winMenu.addOption("reset", 
                                "You got your Class! Now Shoo.",
                                 RESOLUTION // 2,
                                 lambda x: x.type == KEYDOWN and x.key == K_r,
                                 center="both")
        
        # 3. Lose Menu
        self.loseMenu = EventMenu("background.png", 
                                  fontName="default8")
        
        self.loseMenu.addOption("reset", 
                                "Failed to Register - You're screwed! Retry?",
                                 RESOLUTION // 2,
                                 lambda x: x.type == KEYDOWN and x.key ==K_r,
                                 center="both")
    
    
    def draw(self, drawSurf):
        if self.state.isInGame():
            self.game.draw(drawSurf)
        
            if self.state == "paused":
                self.pausedText.draw(drawSurf)
        
        elif self.state == "mainMenu":
            self.mainMenu.draw(drawSurf)

        elif self.state == "gameWon":
            self.winMenu.draw(drawSurf)
            
        elif self.state == "gameOver":
            self.loseMenu.draw(drawSurf)
    
    def handleEvent(self, event):
        if self.state in ["game", "paused"]:
            if event.type == KEYDOWN and event.key == K_m:
                self.state.quitGame()

            elif event.type == KEYDOWN and event.key == K_p:
                self.state.pause()
            else:
                self.game.handleEvent(event)

        elif self.state == "mainMenu":
            choice = self.mainMenu.handleEvent(event)
            
            if choice == "start":
                self.game.reset()
                self.state.startGame()
        
        elif self.state in ["gameWon", "gameOver"]:
            menu = self.winMenu if self.state == "gameWon" else self.looseMenu
            choice = menu.handleEvent(event)

            if choice == "reset":
                self.game.reset()
                self.state.startGame()
     
    
    def update(self, seconds):      
        if self.state == "game":
            self.game.update(seconds)
        elif self.state == "mainMenu":
            self.mainMenu.update(seconds)
    