"""Integrators with a fixed step for an action held constant."""

from collections.abc import Callable

from controlsystemslab.domain.arrays import Vector

type Derivative = Callable[[Vector, Vector], Vector]
type Integrator = Callable[[Derivative, Vector, Vector, float], Vector]


def euler_step(derivative: Derivative, state: Vector, action: Vector, step: float) -> Vector:
    """Advance the state by one explicit Euler step of first order."""
    return state + step * derivative(state, action)


def rk4_step(derivative: Derivative, state: Vector, action: Vector, step: float) -> Vector:
    """Advance the state by one classic Runge-Kutta step of fourth order."""
    k1 = derivative(state, action)
    k2 = derivative(state + step / 2 * k1, action)
    k3 = derivative(state + step / 2 * k2, action)
    k4 = derivative(state + step * k3, action)
    return state + step / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
