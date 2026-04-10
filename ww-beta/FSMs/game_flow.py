from .abstract import AbstractGameFSM
from statemachine import State

class GameFlowFSM(AbstractGameFSM):

    snooze  = State(initial=True)
    car     = State()
    booger  = State()
    match   = State()
    run     = State()
    done    = State()

    # Success transitions: snooze → car → booger → match → run
    win_snooze  = snooze.to(car)
    win_car     = car.to(booger)
    win_booger  = booger.to(match)
    win_match   = match.to(run)
    win_run     = run.to(done)

    # Failure transition
    fail = snooze.to(snooze) | match.to(match) | car.to(car) | booger.to(booger) | run.to(run)

    # Reset
    reset_flow = done.to(snooze) | run.to(snooze) | booger.to(snooze) | car.to(snooze) | match.to(snooze) | snooze.to(snooze)