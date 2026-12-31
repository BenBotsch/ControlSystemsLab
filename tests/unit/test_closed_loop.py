"""Closed loop with delay, observer, limits, fallback and exact replay."""

import gc
import types
from dataclasses import fields, replace
from math import nan

import numpy as np
import pytest
from bb_contracts import Quantity, Timestamp
from numpy.testing import assert_allclose, assert_array_equal

from controlsystemslab.adapters.simulated_clock import SimulatedClock
from controlsystemslab.application.run_study import first_difference, run_study
from controlsystemslab.domain.controllers.pi import PiSettings, pi_step
from controlsystemslab.domain.measurements import MeasurementModel
from controlsystemslab.domain.plants.linear import discretise, linear_system
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.records import ActionStatus
from controlsystemslab.domain.simulation.closed_loop import ClosedLoop, LoopSetup, ProcessNoise
from controlsystemslab.domain.simulation.integrators import rk4_step
from controlsystemslab.domain.simulation.loop import Integration, Limits
from controlsystemslab.domain.simulation.reference_loop import run_reference_loop
from controlsystemslab.domain.simulation.roles import Information, NoActionError
from controlsystemslab.domain.specs import DisturbanceKind, DisturbanceSpec

START = Timestamp.from_json("2026-01-05T00:00:00Z")
PLANT = discretise(pt1(gain=1.0, tau=2.0), 0.1)


class Pi:
    """PI controller that needs a measurement."""

    def __init__(self) -> None:
        self.settings = PiSettings(kp=1.5, ki=0.8, dt=0.1, low=0.0, high=1.2)

    def reset(self) -> None:
        self.integral = 0.0

    def step(self, information, estimate):
        if information.measurement is None:
            raise NoActionError("no_measurement")
        output = information.measurement.read(units=("1",))
        result = pi_step(float(information.set_point[0] - output[0]), self.integral, self.settings)
        self.integral = result.integral
        return [result.requested]


class Script:
    """Controller that plays a fixed list of actions and keeps what it was given."""

    def __init__(self, *actions) -> None:
        self.actions = actions

    def reset(self) -> None:
        self.seen = []

    def step(self, information, estimate):
        self.seen.append((information, estimate))
        action = self.actions[min(information.tick, len(self.actions) - 1)]
        if isinstance(action, Exception):
            raise action
        return action


class Smoother:
    """Observer with a memory."""

    def reset(self) -> None:
        self.value = np.zeros(1)

    def update(self, information):
        if information.measurement is not None:
            self.value = 0.5 * self.value + 0.5 * information.measurement.value
        return self.value


def sensor(**changes) -> MeasurementModel:
    options = {"units": ("1",), "covariance": [[0.0]], "delay": 0.0, "frame_id": "plant", "seed": 5}
    return MeasurementModel(**(options | changes))


def setup(**changes) -> LoopSetup:
    options = {
        "plant": PLANT,
        "initial_state": [0.0],
        "sample_time": 0.1,
        "set_points": np.ones((20, 1)),
        "sensor": sensor(),
        "controller": Pi(),
        "action_units": ("1",),
        "limits": Limits([0.0], [1.2]),
        "fallback": [0.0],
    }
    return LoopSetup(**(options | changes))


def noisy_setup(**changes) -> LoopSetup:
    """Every source of randomness, a delay, an observer and disturbances at once."""
    options = {
        "sensor": sensor(covariance=[[0.01]], delay=0.2),
        "observer": Smoother(),
        "process_noise": ProcessNoise([[0.02]], seed=5),
        "disturbances": (
            DisturbanceSpec(DisturbanceKind.STEP, "action.0", Quantity(0.3, "1"), start=0.5),
            DisturbanceSpec(
                DisturbanceKind.NOISE, "output.0", Quantity(0.1, "1"), start=0.2, seed=5
            ),
        ),
    }
    return setup(**(options | changes))


def run(configuration: LoopSetup, **options):
    clock = SimulatedClock(START, sample_time=0.1)
    return run_study(configuration, clock, **options)


def step_disturbance(channel: str, **options) -> DisturbanceSpec:
    options = {"intensity": Quantity(0.5, "1"), "start": 0.2, "end": 0.4} | options
    return DisturbanceSpec(DisturbanceKind.STEP, channel, **options)


# Replay


def test_replay_is_identical() -> None:
    first, again = run(noisy_setup()), run(noisy_setup())

    assert first_difference(first, again) is None
    assert first.traces[7].action.requested.tobytes() == again.traces[7].action.requested.tobytes()
    assert_array_equal(first.reference_states, again.reference_states)


def test_the_same_objects_can_run_again() -> None:
    # Controller and observer have a memory, which the loop resets before a run.
    configuration = noisy_setup()

    assert first_difference(run(configuration), run(configuration)) is None


@pytest.mark.parametrize(
    ("change", "tick"),
    [
        ({"sensor": sensor(covariance=[[0.01]], delay=0.2, seed=6)}, 2),
        ({"process_noise": ProcessNoise([[0.02]], seed=6)}, 1),
        ({"set_points": np.vstack([np.ones((12, 1)), np.zeros((8, 1))])}, 12),
        ({"set_points": np.ones((15, 1))}, 15),
        ({"disturbances": ()}, 2),
    ],
)
def test_a_changed_run_is_found_at_its_first_different_tick(change, tick: int) -> None:
    assert first_difference(run(noisy_setup()), run(noisy_setup(**change))) == tick


def test_a_different_state_after_the_last_decision_is_found() -> None:
    result = run(noisy_setup())
    states = result.reference_states.copy()
    states[-1] += 1e-12

    assert first_difference(result, replace(result, reference_states=states)) == 20


def test_compute_times_are_no_difference() -> None:
    ticks = iter(range(0, 10_000, 3))
    timed = run(noisy_setup(), timer=lambda: float(next(ticks)))
    untimed = run(noisy_setup())

    assert {trace.duration for trace in timed.traces} == {3.0}
    # An unmeasured duration is None and not zero.
    assert {trace.duration for trace in untimed.traces} == {None}
    assert first_difference(timed, untimed) is None


def test_every_decision_follows_from_the_recorded_inputs() -> None:
    result = run(noisy_setup())
    controller = Pi()
    controller.reset()

    for information, trace in zip(result.inputs, result.traces, strict=True):
        if trace.action.requested is not None:
            assert_array_equal(controller.step(information, trace.estimate), trace.action.requested)


# Isolation of the reference state


def reachable_arrays(root: object) -> list[np.ndarray]:
    """Return all arrays that can be reached from an object without the interpreter stack."""
    skipped = (type, types.ModuleType, types.FunctionType, types.BuiltinFunctionType)
    found, seen, waiting = [], set(), [root]
    while waiting:
        item = waiting.pop()
        if id(item) in seen or isinstance(item, skipped):
            continue
        seen.add(id(item))
        assert not isinstance(item, ClosedLoop | LoopSetup)
        if isinstance(item, np.ndarray):
            found.append(item)
            waiting.append(item.base)
        waiting.extend(gc.get_referents(item))
    return found


def test_reference_state_is_isolated() -> None:
    controller = Script([0.7])
    result = run(noisy_setup(controller=controller, initial_state=[0.4]))

    states = set(result.reference_states.ravel())
    assert len(states) == 21
    for information, estimate in controller.seen:
        arrays = [*reachable_arrays(information), estimate]
        assert len(arrays) >= 3
        assert not states & {float(value) for array in arrays for value in array.ravel()}
    assert {field.name for field in fields(Information)} == {
        "tick",
        "decided_at",
        "set_point",
        "measurement",
        "previous_action",
    }


def test_an_unobservable_state_does_not_reach_the_controller() -> None:
    plant = discretise(linear_system(np.diag([-0.5, -1.0]), [[0.5], [0.0]], [[1.0, 0.0]]), 0.1)
    first = run(setup(plant=plant, initial_state=[0.0, 0.0]))
    other = run(setup(plant=plant, initial_state=[0.0, 100.0]))

    assert first_difference(first, other) == 0
    assert (first.reference_states[:, 1] != other.reference_states[:, 1]).all()
    scorer_only = replace(other, reference_states=first.reference_states)
    assert first_difference(first, scorer_only) is None


def test_the_controller_does_not_see_later_set_points() -> None:
    controller = Script([0.0])
    run(setup(controller=controller, set_points=np.arange(20.0).reshape(-1, 1)))

    for tick, (information, _) in enumerate(controller.seen):
        assert_array_equal(information.set_point, [tick])
        assert max(array.max() for array in reachable_arrays(information)) <= tick


def test_a_controller_cannot_change_the_record() -> None:
    class Vandal(Script):
        def step(self, information, estimate):
            for array in (information.set_point, information.measurement.value):
                with pytest.raises(ValueError, match="read-only"):
                    array[:] = 99.0
            return super().step(information, estimate)

    run(setup(controller=Vandal([0.0])))


# Order of a step


def test_matches_the_reference_loop() -> None:
    result = run(setup(set_points=np.ones((200, 1))))
    reference = run_reference_loop()

    assert_allclose(
        [trace.action.executed[0] for trace in result.traces],
        [action.executed for action in reference.actions],
        atol=1e-12,
    )
    assert result.reference_states[-1, 0] == pytest.approx(reference.final_output, abs=1e-12)


def test_a_continuous_plant_gives_the_same_run() -> None:
    exact = run(setup())
    integrated = run(setup(plant=pt1(gain=1.0, tau=2.0), integration=Integration(rk4_step, 0.01)))

    assert_allclose(integrated.reference_states, exact.reference_states, atol=1e-10)


def test_limits_apply_before_the_step_and_both_actions_are_recorded() -> None:
    controller = Script([5.0], [0.5])
    result = run(setup(controller=controller))

    first, second = result.traces[:2]
    assert_array_equal(first.action.requested, [5.0])
    assert_array_equal(first.action.executed, [1.2])
    assert first.action.status is ActionStatus.LIMITED
    assert second.action.status is ActionStatus.UNCHANGED
    assert result.reference_states[1, 0] == pytest.approx(1.2 * (1 - np.exp(-0.05)))
    # The next decision knows the executed action and not the requested one.
    assert_array_equal(controller.seen[0][0].previous_action, [0.0])
    assert_array_equal(controller.seen[1][0].previous_action, [1.2])


def test_delay_hides_the_latest_measurements() -> None:
    controller = Script([1.0])
    result = run(setup(controller=controller, sensor=sensor(delay=0.2)))

    ticks = [
        None if information.measurement is None else information.measurement.tick
        for information, _ in controller.seen
    ]
    assert ticks == [None, None, *range(18)]
    assert_array_equal(result.inputs[7].measurement.value, result.reference_states[5])


def test_observer_gives_its_estimate_to_controller_and_record() -> None:
    controller = Script([1.0])
    result = run(setup(controller=controller, observer=Smoother(), initial_state=[0.8]))

    assert_allclose(controller.seen[0][1], [0.4])
    assert_allclose(result.traces[0].estimate, [0.4])
    assert run(setup()).traces[0].estimate is None


def test_feedthrough_uses_the_action_before_the_sample() -> None:
    plant = discretise(linear_system([[-1.0]], [[0.0]], [[0.0]], d=[[1.0]]), 0.1)
    result = run(setup(plant=plant, controller=Script([0.1], [0.2], [0.3])))

    values = [information.measurement.value[0] for information in result.inputs[:4]]
    assert values == [0.0, 0.1, 0.2, 0.3]


# Fallback


@pytest.mark.parametrize(
    ("failure", "reason"),
    [
        (NoActionError("infeasible"), "infeasible"),
        ([nan], "action_not_finite"),
    ],
)
def test_fallback_replaces_a_missing_action_for_one_step(failure, reason: str) -> None:
    result = run(setup(controller=Script([0.5], failure, [0.7]), fallback=[0.2]))

    before, failed, after = result.traces[:3]
    assert failed.action.requested is None
    assert_array_equal(failed.action.executed, [0.2])
    assert failed.action.status is ActionStatus.SUBSTITUTED
    assert failed.error_reason == reason
    assert before.error_reason is after.error_reason is None
    assert_array_equal(after.action.executed, [0.7])
    assert_array_equal(result.inputs[2].previous_action, [0.2])


def test_fallback_acts_while_no_measurement_is_available() -> None:
    result = run(setup(sensor=sensor(delay=0.2), fallback=[0.1]))

    reasons = [trace.error_reason for trace in result.traces]
    assert reasons == ["no_measurement"] * 2 + [None] * 18


@pytest.mark.parametrize("value", [NoActionError("diverged"), np.array([nan])])
def test_a_failed_observer_leads_to_the_fallback(value) -> None:
    class Broken(Smoother):
        def update(self, information):
            if isinstance(value, Exception):
                raise value
            return value

    controller = Script([1.0])
    trace = run(setup(controller=controller, observer=Broken())).traces[0]

    assert trace.error_reason in {"diverged", "estimate_not_finite"}
    assert trace.estimate is None
    assert not controller.seen


def test_a_programming_error_ends_the_run() -> None:
    with pytest.raises(ZeroDivisionError):
        run(setup(controller=Script(ZeroDivisionError())))
    with pytest.raises(ValueError, match="action"):
        run(setup(controller=Script([1.0, 2.0])))


# Disturbances and noise


def test_action_disturbance_reaches_the_plant_and_not_the_record() -> None:
    result = run(setup(controller=Script([0.0]), disturbances=(step_disturbance("action.0"),)))

    states = result.reference_states[:, 0]
    assert_array_equal(states[:3], 0.0)
    assert states[3] == pytest.approx(0.5 * (1 - np.exp(-0.05)))
    # It acts in the samples 2 and 3, afterwards the state decays.
    assert states[5] == pytest.approx(states[4] * np.exp(-0.05))
    assert all(trace.action.executed[0] == 0.0 for trace in result.traces)


def test_output_disturbance_reaches_the_measurement_and_not_the_plant() -> None:
    result = run(setup(controller=Script([0.0]), disturbances=(step_disturbance("output.0"),)))

    values = [information.measurement.value[0] for information in result.inputs]
    assert values[:5] == [0.0, 0.0, 0.5, 0.5, 0.0]
    assert_array_equal(result.reference_states, 0.0)


def test_disturbance_starts_at_a_sample_that_binary_fractions_miss() -> None:
    # 3 * 0.7 is less than 2.1 in binary fractions.
    plant = discretise(pt1(gain=1.0, tau=2.0), 0.7)
    configuration = setup(
        plant=plant,
        sample_time=0.7,
        controller=Script([0.0]),
        disturbances=(step_disturbance("output.0", start=2.1, end=2.8),),
    )

    result = run_study(configuration, SimulatedClock(START, sample_time=0.7))

    assert [i.measurement.value[0] for i in result.inputs[:5]] == [0.0, 0.0, 0.0, 0.5, 0.0]


def test_noise_sources_with_the_same_seed_are_independent() -> None:
    steps = 1000
    white = DisturbanceSpec(
        DisturbanceKind.NOISE, "output.1", Quantity(1.0, "1"), start=0.0, seed=5
    )
    plant = discretise(linear_system([[-1000.0]], [[0.0]], [[0.0], [0.0], [0.0]]), 0.1)
    result = run(
        setup(
            plant=plant,
            controller=Script([0.0]),
            set_points=np.zeros((steps, 1)),
            sensor=sensor(units=("1",) * 3, covariance=np.eye(3)),
            process_noise=ProcessNoise([[1.0]], seed=5),
            disturbances=(white, replace(white, channel="output.2")),
        )
    )

    # The plant forgets its state within one sample, so each state is the noise itself.
    sources = np.column_stack(
        [[i.measurement.value for i in result.inputs], result.reference_states[1:]]
    )
    # The outputs 1 and 2 contain the noise of the sensor and of their disturbance. Four
    # standard errors of their variance are 0.36, a shared stream would shift a value by 1.
    assert_allclose(np.cov(sources.T), np.diag([1.0, 2.0, 2.0, 1.0]), atol=0.4)


# Invalid configurations


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"set_points": np.ones((0, 1))}, "set_points"),
        ({"set_points": np.ones(20)}, "set_points"),
        ({"set_points": np.full((20, 1), nan)}, "set_points"),
        ({"initial_state": [0.0, 0.0]}, "initial_state"),
        ({"sample_time": 0.2}, "sample_time"),
        ({"sample_time": 1 / 3}, "sample_time"),
        ({"sample_time": 0.0}, "sample_time"),
        ({"integration": Integration(rk4_step, 0.1)}, "integration"),
        ({"sensor": sensor(units=("1", "1"), covariance=np.eye(2))}, "sensor"),
        ({"action_units": ("1", "1")}, "action_units"),
        ({"limits": Limits([1.0], [0.0])}, "limits"),
        ({"fallback": [2.0]}, "fallback"),
        ({"fallback": [0.0, 0.0]}, "fallback"),
        ({"process_noise": ProcessNoise(np.eye(2), seed=1)}, "process_noise"),
        ({"process_noise": ProcessNoise([[1.0]], seed=-1)}, "seed"),
        ({"disturbances": (step_disturbance("action.1"),)}, "channel"),
        ({"disturbances": (step_disturbance("load"),)}, "channel"),
        ({"disturbances": (step_disturbance("output.00"),)}, "channel"),
        ({"disturbances": (step_disturbance("action.0", intensity=Quantity(1, "W")),)}, "unit"),
    ],
)
def test_invalid_setups_are_rejected(changes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(setup(**changes))


def test_clock_and_setup_must_have_the_same_sample_time() -> None:
    with pytest.raises(ValueError, match="clock"):
        run_study(setup(), SimulatedClock(START, sample_time=0.2))


def test_a_loop_ends_after_its_last_set_point() -> None:
    loop = ClosedLoop(setup(set_points=[[1.0]]))
    loop.step(START, START)

    with pytest.raises(ValueError, match="set point"):
        loop.step(START, START)


def test_a_state_that_is_not_finite_is_reported() -> None:
    plant = discretise(linear_system([[100.0]], [[1.0]], [[1.0]]), 1.0)
    configuration = setup(
        plant=plant, sample_time=1.0, initial_state=[1.0], controller=Script([1.0])
    )

    with pytest.raises(FloatingPointError, match="step"):
        run_study(configuration, SimulatedClock(START, sample_time=1.0))


@pytest.mark.parametrize("reason", ["", "no measurement"])
def test_a_failure_needs_a_reason_that_fits_the_record(reason: str) -> None:
    with pytest.raises(ValueError, match="reason"):
        NoActionError(reason)


def test_an_output_that_is_not_finite_ends_the_run_like_a_state() -> None:
    plant = discretise(linear_system([[0.0]], [[1.0]], [[1e10]]), 0.1)

    with pytest.raises(FloatingPointError, match="output"):
        run(setup(plant=plant, initial_state=[1e300]))
