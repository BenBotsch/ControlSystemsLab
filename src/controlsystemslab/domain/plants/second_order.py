"""Second order lag and spring-mass-damper."""

from math import inf, isfinite

from controlsystemslab.domain.plants.linear import LinearSystem, linear_system


def pt2(*, gain: float, natural_frequency: float, damping_ratio: float) -> LinearSystem:
    """Create a second order lag whose states are the output and its derivative.

    Args:
        gain: Stationary gain.
        natural_frequency: Undamped natural angular frequency in radians per unit of time.
        damping_ratio: Zero oscillates forever, below one overshoots, from one on does not.

    Raises:
        ValueError: If the frequency is not positive, the damping ratio is
            negative or a value is not finite.
    """
    if not isfinite(gain):
        raise ValueError(f"gain must be finite, got {gain}")
    _require_positive("natural_frequency", natural_frequency)
    _require_not_negative("damping_ratio", damping_ratio)
    squared = natural_frequency**2
    return linear_system(
        [[0.0, 1.0], [-squared, -2 * damping_ratio * natural_frequency]],
        [[0.0], [gain * squared]],
        [[1.0, 0.0]],
    )


def mass_spring_damper(*, mass: float, damping: float, stiffness: float) -> LinearSystem:
    """Create a mass on a spring and a damper, driven by a force.

    The states are position and velocity, and the output is the position. The
    spring is relaxed at position zero. Without a spring the plant has no rest
    position.

    Args:
        mass: Moving mass.
        damping: Force of the damper per velocity.
        stiffness: Force of the spring per displacement.

    Raises:
        ValueError: If the mass is not positive, another value is negative or a
            value is not finite.
    """
    _require_positive("mass", mass)
    _require_not_negative("damping", damping)
    _require_not_negative("stiffness", stiffness)
    return linear_system(
        [[0.0, 1.0], [-stiffness / mass, -damping / mass]],
        [[0.0], [1 / mass]],
        [[1.0, 0.0]],
    )


def _require_positive(name: str, value: float) -> None:
    if not 0 < value < inf:
        raise ValueError(f"{name} must be positive and finite, got {value}")


def _require_not_negative(name: str, value: float) -> None:
    if not 0 <= value < inf:
        raise ValueError(f"{name} must be finite and not negative, got {value}")
