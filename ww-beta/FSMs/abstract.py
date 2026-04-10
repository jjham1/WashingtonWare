from statemachine import StateMachine

class AbstractGameFSM(StateMachine):
    def __init__(self, obj):
        self.obj = obj
        super().__init__()
    
    def updateState(self):
        pass
    
    def update(self, seconds=0):
        pass
    
    def __eq__(self, other):
        
        if type(self) == type(other):
            return self.current_state.id == other.current_state.id
        else:
            return self.current_state.id == other