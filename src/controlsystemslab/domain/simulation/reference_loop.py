"""CPU reference loop with a PI controller on a PT1 plant."""

from dataclasses import dataclass
from math import isfinite

from controlsystemslab.domain.controllers.pi import PiSettings, PiStep, pi_step
from controlsystemslab.domain.plants.pt1 import pt1_step

SET_POINT = 1.0
ACTUATOR_LOW = 0.0
ACTUATOR_HIGH = 1.2


@dataclass(frozen=True)
class ReferenceResult:
    """Result of one run of the reference loop.

    Attributes:
        final_output: Plant output after the last step.
        iae: Integral of the absolute control error.
        effort: Integral of the squared executed actuator value.
        actions: Controller result of each step in time order.
    """

    final_output: float
    iae: float
    effort: float
    actions: tuple[PiStep, ...]


def run_reference_loop(
    *,
    kp: float = 1.5,
    ki: float = 0.8,
    dt: float = 0.1,
    tau: float = 2.0,
    steps: int = 200,
) -> ReferenceResult:
    """Simulate a set point step from rest.

    Args:
        kp: Proportional gain.
        ki: Integral gain.
        dt: Sample time.
        tau: Time constant of the plant.
        steps: Number of samples.

    Returns:
        The final output, the metrics and the actions of the run.

    Raises:
        ValueError: If a parameter is not finite, the sample time or the time
            constant is not positive or there is less than one step.
    """
    if not all(map(isfinite, (kp, ki, dt, tau))) or min(dt, tau) <= 0 or steps < 1:
        raise ValueError(f"invalid config: kp={kp}, ki={ki}, dt={dt}, tau={tau}, steps={steps}")
    settings = PiSettings(kp, ki, dt, ACTUATOR_LOW, ACTUATOR_HIGH)
    output = integral = iae = effort = 0.0
    actions = []
    for _ in range(steps):
        error = SET_POINT - output
        action = pi_step(error, integral, settings)
        integral = action.integral
        iae += abs(error) * dt
        effort += action.executed * action.executed * dt
        output = pt1_step(output, action.executed, dt=dt, tau=tau)
        actions.append(action)
    return ReferenceResult(output, iae, effort, tuple(actions))
