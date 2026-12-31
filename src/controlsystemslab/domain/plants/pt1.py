"""First order lag."""

from math import exp, inf

from controlsystemslab.domain.plants.linear import LinearSystem, linear_system


def pt1(
    *, gain: float, tau: float, process_noise: float = 0.0, measurement_noise: float = 0.0
) -> LinearSystem:
    """Create a first order lag whose state is its output.

    Args:
        gain: Stationary gain.
        tau: Time constant.
        process_noise: Intensity of the state noise per unit of time.
        measurement_noise: Variance of the output noise per measurement.

    Raises:
        ValueError: If the time constant is not positive and finite or another
            value is invalid.
    """
    if not 0 < tau < inf:
        raise ValueError(f"tau must be positive and finite, got {tau}")
    return linear_system(
        [[-1 / tau]],
        [[gain / tau]],
        [[1.0]],
        process_noise=[[process_noise]],
        measurement_noise=[[measurement_noise]],
    )


def pt1_step(state: float, action: float, *, dt: float, tau: float) -> float:
    """Advance the lag with unit gain by one sample with the action held constant.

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
