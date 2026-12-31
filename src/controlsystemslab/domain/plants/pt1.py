"""First order lag with unit gain."""

from math import exp


def pt1_step(state: float, action: float, *, dt: float, tau: float) -> float:
    """Advance the plant by one sample with the action held constant.

    Args:
        state: Plant output at the start of the sample.
        action: Actuator value during the sample.
        dt: Sample time.
        tau: Time constant of the plant.

    Returns:
        The plant output at the end of the sample.
    """
    decay = exp(-dt / tau)
    return decay * state + (1 - decay) * action
