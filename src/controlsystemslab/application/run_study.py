"""Runs a closed loop with a clock and compares two runs."""

from collections.abc import Callable
from dataclasses import dataclass, fields, is_dataclass, replace

import numpy as np

from controlsystemslab.domain.arrays import Matrix, checked_array
from controlsystemslab.domain.records import StepTrace
from controlsystemslab.domain.simulation.closed_loop import ClosedLoop, LoopSetup
from controlsystemslab.domain.simulation.roles import Information
from controlsystemslab.ports.clock import SteppedClock


@dataclass(frozen=True, eq=False)
class StudyRun:
    """Record of a run.

    Attributes:
        inputs: What was known at each decision.
        traces: Record of each decision.
        reference_states: State at each sample and after the last one, for the scorer
            only.
    """

    inputs: tuple[Information, ...]
    traces: tuple[StepTrace, ...]
    reference_states: Matrix


def run_study(
    setup: LoopSetup, clock: SteppedClock, *, timer: Callable[[], float] | None = None
) -> StudyRun:
    """Run a setup from the current time of the clock to its last set point.

    The same setup and start time give the same run, as long as `reset` clears the
    memory of observer and controller.

    Args:
        setup: Configuration of the run.
        clock: Clock with the sample time of the setup.
        timer: Source of seconds for the compute time, for example `perf_counter`.
            Without it the durations stay unknown.

    Raises:
        ValueError: If the setup is inconsistent or the clock has another sample time.
        FloatingPointError: If the state stops being finite.
    """
    loop = ClosedLoop(setup, timer=timer)
    states = [loop.state]
    records = []
    for _ in range(loop.steps):
        records.append(loop.step(clock.now(), clock.available_at(setup.sensor.delay)))
        states.append(loop.state)
        clock.advance()
    inputs, traces = zip(*records, strict=True)
    shape = (len(states), len(states[0]))
    return StudyRun(inputs, traces, checked_array("reference_states", states, shape))


def first_difference(first: StudyRun, second: StudyRun) -> int | None:
    """Return the first tick in which two runs differ, or None if they are identical.

    Numbers are compared without a tolerance. The compute time is left out, because
    it is measured in real time and no replay can repeat it.
    """
    ticks = zip(_ticks(first), _ticks(second), strict=False)
    for tick, (one, other) in enumerate(ticks):
        if not _equal(one, other):
            return tick
    shorter, longer = sorted((len(first.traces), len(second.traces)))
    if shorter != longer:
        return shorter
    # The state after the last decision belongs to no tick of its own.
    if not _equal(first.reference_states[-1], second.reference_states[-1]):
        return shorter
    return None


def _ticks(run: StudyRun) -> list[tuple[object, ...]]:
    traces = (replace(trace, duration=None) for trace in run.traces)
    return list(zip(run.reference_states[:-1], run.inputs, traces, strict=True))


def _equal(one: object, other: object) -> bool:
    if type(one) is not type(other):
        return False
    if isinstance(one, np.ndarray) and isinstance(other, np.ndarray):
        return np.array_equal(one, other)
    if isinstance(one, tuple) and isinstance(other, tuple):
        return len(one) == len(other) and all(map(_equal, one, other))
    if is_dataclass(one):
        return all(_equal(getattr(one, f.name), getattr(other, f.name)) for f in fields(one))
    return one == other
