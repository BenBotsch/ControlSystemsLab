"""Error and compute time of an integrator for shorter and shorter steps."""

from collections.abc import Callable
from dataclasses import dataclass
from math import log2
from time import perf_counter

import numpy as np
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Matrix, checked_array
from controlsystemslab.domain.plants.linear import DiscreteLinearSystem, LinearSystem, discretise
from controlsystemslab.domain.simulation.integrators import Integrator
from controlsystemslab.domain.simulation.loop import Integration, simulate


@dataclass(frozen=True)
class StepHalvingRow:
    """Result for one integrator step.

    Attributes:
        integrator_step: Length of the integrator step.
        error: Largest deviation of a state from the exact step on the sample grid.
        observed_order: Binary logarithm of the error ratio to the previous row.
            It is missing in the first row and when an error is zero.
        seconds: Time of one run including the overhead of the simulation loop.
    """

    integrator_step: float
    error: float
    observed_order: float | None
    seconds: float


def step_halving(  # noqa: PLR0913, all options are keywords
    system: LinearSystem,
    initial_state: ArrayLike,
    action: ArrayLike,
    *,
    sample_time: float,
    steps: int,
    halvings: int,
    method: Integrator,
    timer: Callable[[], float] = perf_counter,
) -> tuple[StepHalvingRow, ...]:
    """Compare an integrator with the exact step on the same time grid.

    The first run uses the sample time as integrator step, and each further run
    halves it. The action is constant and there is no noise. Once the error
    reaches the rounding error, the observed order has no meaning.

    Raises:
        ValueError: If the number of halvings is negative or the run is invalid.
    """
    if halvings < 0:
        raise ValueError(f"halvings must not be negative, got {halvings}")
    held = checked_array("action", action, (system.input_size,))

    def states(
        plant: LinearSystem | DiscreteLinearSystem, integration: Integration | None = None
    ) -> Matrix:
        return simulate(
            plant,
            lambda _step, _measurement: held,
            initial_state=initial_state,
            sample_time=sample_time,
            steps=steps,
            integration=integration,
        ).states

    exact = states(discretise(system, sample_time))
    rows: list[StepHalvingRow] = []
    for halving in range(halvings + 1):
        step = sample_time / 2**halving
        start = timer()
        numeric = states(system, Integration(method, step))
        seconds = timer() - start
        error = float(np.abs(numeric - exact).max())
        previous = rows[-1].error if rows else 0.0
        order = log2(previous / error) if previous > 0 and error > 0 else None
        rows.append(StepHalvingRow(step, error, order, seconds))
    return tuple(rows)
