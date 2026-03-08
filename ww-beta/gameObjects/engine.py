from FSMs.game_flow import GameFlowFSM
from .minigames import SnoozeGame, MatchGame, CarGame, BoogerGame, RunGame

class GameEngine(object):
    def __init__(self, screen_fsm):
        self.screen_fsm = screen_fsm
        self.flow_state = GameFlowFSM(self)

        self.lives = 3

        # Instantiate mini-games
        self.games = {
            "snooze": SnoozeGame(self),
            "match": MatchGame(self),
            "car": CarGame(self),
            "booger": BoogerGame(self),
            "run": RunGame(self)
        }

    def current_game(self):
        """ Returns the active micro-game object based on current state. """
        return self.games.get(self.flow_state.current_state.id)
    
    def reset(self):
        self.lives = 3
        self.flow_state.reset_flow()

        for game in self.games.values():
            game.reset()
    
    def draw(self, drawSurf):
        if self.current_game():
            self.current_game().draw(drawSurf)

    def handleEvent(self, event):
        if self.current_game():
            self.current_game().handleEvent(event)

    def update(self, seconds):
        if self.current_game():
            self.current_game().update(seconds)
    
    def win_current_minigame(self):
        if self.flow_state == "snooze": 
            self.flow_state.win_snooze()
        elif self.flow_state == "match":
            self.flow_state.win_match()
        elif self.flow_state == "car":
            self.flow_state.win_car()
        elif self.flow_state == "booger":
            self.flow_state.win_booger()
        elif self.flow_state == "run":
            self.flow_state.win_run()
            self.screen_fsm.winGame()
    
    def lose_current_minigame(self):
        """ Called by a microgame when the player fails/timer runs out. """

        self.lives -= 1
        if self.lives <= 0:
            self.screen_fsm.loseGame()
        else:
            self.flow_state.fail()
