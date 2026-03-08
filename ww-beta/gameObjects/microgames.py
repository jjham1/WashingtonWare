class MicrogameTemplate(object):
    """ Base class to ensure all minigames have standard, structured methods. """
    
    def __init__(self, engine):
        self.engine = engine
        self.time = 0.0

    def reset(self):
        pass

    def handleEvent(self, event):
        pass

    def update(self, seconds):
        pass

    def draw(self, drawSurf):
        pass


class SnoozeGame(MicrogameTemplate):
    # Visual Puzzle

    def handleEvent(self, event):
        # Handle Mouse drag and drop
        pass

class MatchGame(MicrogameTemplate):
    # Matching game (3 sprite, <2 seconds)
    
    def update(self, seconds):
        self.timer += seconds
        if self.timer > 2.0:
            self.engine.lose_current_minigame()

class CarGame(MicrogameTemplate):
    def update(self, seconds):
        self.timer += seconds
        if self.timer >= 10.0:
            self.engine.win_current_minigame()

class BoogerGame(MicrogameTemplate):
    pass

class RunGame(MicrogameTemplate):
    pass