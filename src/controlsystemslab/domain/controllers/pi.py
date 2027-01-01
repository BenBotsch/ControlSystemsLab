"""PI controller with actuator limits and anti-windup by conditional integration."""

from dataclasses import dataclass

from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Vector
from controlsystemslab.domain.simulation.roles import Information, NoActionError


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
    increment = settings.dt * settings.ki * error
    integral = conditional_integral(integral, increment, requested=requested, executed=executed)
    return PiStep(requested, executed, integral)


def conditional_integral(
    integral: float, increment: float, *, requested: float, executed: float
) -> float:
    """Return the integrator state after a sample with a known executed action.

    The state is held if the action was limited and the increment would push the request
    further beyond the limit.

    Args:
        integral: Integrator state before the sample.
        increment: Sample time times integral gain times error of the decision.
        requested: Actuator value the control law asked for.
        executed: Actuator value that acted.
    """
    if requested == executed or (requested - executed) * increment < 0:
        return integral + increment
    return integral


class PiAntiWindup:
    """PI controller for a loop that applies the limits itself.

    It integrates the error of a sample only after the loop has reported which action
    was executed. So it needs no limits of its own and notices a fallback as well.
    """

    def __init__(self, *, kp: float, ki: float, dt: float, output_unit: str) -> None:
        """Fix the gains, the sample time and the unit of the measured output."""
        self._kp = kp
        self._integral_gain = dt * ki
        self._units = (output_unit,)
        self.reset()

    def reset(self) -> None:
        """Clear the integrator."""
        self._integral = 0.0
        self._pending: tuple[float, float] | None = None

    def step(self, information: Information, estimate: Vector | None) -> ArrayLike:
        """Return the requested action, which may be outside the limits.

        The estimate is ignored, because the control law needs the output only.

        Raises:
            NoActionError: If there is no measurement or the newest one has no value.
                The integrator is held during this time.
            ValueError: If the measurement has another unit.
        """
        if self._pending is not None:
            error, requested = self._pending
            self._integral = conditional_integral(
                self._integral,
                self._integral_gain * error,
                requested=requested,
                executed=float(information.previous_action[0]),
            )
            self._pending = None
        measurement = information.measurement
        if measurement is None or measurement.value is None:
            raise NoActionError("no_measurement")
        error = float(information.set_point[0] - measurement.read(units=self._units)[0])
        requested = self._kp * error + self._integral
        self._pending = (error, requested)
        return [requested]
