class MicrogameTemplate(object):
    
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

    def handleEvent(self, event):
        pass

class MatchGame(MicrogameTemplate):
    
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