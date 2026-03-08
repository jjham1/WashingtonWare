from .abstract import AbstractGameFSM
from statemachine import State

class GameFlowFSM(AbstractGameFSM):
    """ Manages the chronological progression of Wario's morning. """

    snooze  = State(initial=True)
    match   = State()
    car     = State()
    booger  = State()
    run     = State()
    done    = State()

    # Success transitions
    win_snooze  = snooze.to(match)
    win_match   = match.to(car)
    win_car     = car.to(booger)
    win_booger  = booger.to(run)
    win_run     = run.to(done)

    # Failure transition
    fail = snooze.to(snooze) | match.to(match) | car.to(car) | booger.to(booger) | run.to(run)

    # Reset
    reset_flow = done.to(snooze) | run.to(snooze) | booger.to(snooze) | car.to(snooze) | match.to(snooze) | snooze.to(snooze)