from .abstract import AbstractGameFSM  
from statemachine import State

class ScreenManagerFSM(AbstractGameFSM):
    mainMenu = State(initial=True)
    game     = State()
    paused   = State()
    gameWon  = State()
    gameOver = State()
    
    # Standard play/pause transitions
    pause = game.to(paused) | paused.to(game) | mainMenu.to.itself(internal=True)
    startGame = mainMenu.to(game) | gameWon.to(game) | gameOver.to(game)
    
    # End state transitions triggered by the Game Engine
    winGame = game.to(gameWon)
    loseGame = game.to(gameOver)
    
    # Quit back to menu
    quitGame  = game.to(mainMenu) | paused.to(mainMenu) | gameWon.to(mainMenu) | gameOver.to(mainMenu)
    
    def isInGame(self):
        return self == "game" or self == "paused"
    