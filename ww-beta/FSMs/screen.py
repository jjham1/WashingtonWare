from .abstract import AbstractGameFSM  
from statemachine import State

class ScreenManagerFSM(AbstractGameFSM):
    mainMenu = State(initial=True)
    dialogue = State()
    game     = State()
    paused   = State()
    gameWon  = State()
    gameOver = State()
    
    startDialogue = mainMenu.to(dialogue) | gameWon.to(dialogue) | gameOver.to(dialogue)
    startGame   = dialogue.to(game)       
    restartGame = gameWon.to(game) | gameOver.to(game)  

    pause = game.to(paused) | paused.to(game) | mainMenu.to.itself(internal=True)
    winGame = game.to(gameWon)
    loseGame = game.to(gameOver)
    quitGame  = game.to(mainMenu) | paused.to(mainMenu) | gameWon.to(mainMenu) | gameOver.to(mainMenu)    
    
    def isInGame(self):
        return self == "game" or self == "paused"
    