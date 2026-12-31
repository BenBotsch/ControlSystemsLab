"""PI controller with actuator limits and anti-windup by conditional integration."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PiSettings:
    """Fixed settings of a PI controller.

    Attributes:
        kp: Proportional gain.
        ki: Integral gain.
        dt: Sample time.
        low: Lower actuator limit.
        high: Upper actuator limit.
    """

    kp: float
    ki: float
    dt: float
    low: float
    high: float


@dataclass(frozen=True)
class PiStep:
    """Result of one controller step.

    Attributes:
        requested: Actuator value the control law asks for.
        executed: Requested value after the actuator limits.
        integral: Integrator state for the next step.
    """

    requested: float
    executed: float
    integral: float


def pi_step(error: float, integral: float, settings: PiSettings) -> PiStep:
    """Compute one PI step.

    The integrator holds while the actuator is limited and the error would push
    the requested value further beyond the limit.

    Args:
        error: Set point minus measured value at the time of the decision.
        integral: Integrator state before the step.
        settings: Gains, sample time and actuator limits.

    Returns:
        The requested and executed actuator values and the new integrator state.
    """
    requested = settings.kp * error + integral
    executed = max(settings.low, min(settings.high, requested))
    if requested == executed or (requested - executed) * settings.ki * error < 0:
        integral += settings.dt * settings.ki * error
    return PiStep(requested, executed, integral)
