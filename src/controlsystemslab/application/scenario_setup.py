"""Turns a scenario into the task of a strategy and the setup of a run."""

import numpy as np

from controlsystemslab.domain.measurements import MeasurementModel
from controlsystemslab.domain.plants.linear import discretise
from controlsystemslab.domain.plants.models import linear_plant
from controlsystemslab.domain.scenarios import Scenario
from controlsystemslab.domain.simulation.closed_loop import LoopSetup
from controlsystemslab.domain.simulation.loop import Limits
from controlsystemslab.domain.simulation.roles import Controller
from controlsystemslab.ports.strategy import StrategyTask

_UNITS = ("1",)


def strategy_task(scenario: Scenario) -> StrategyTask:
    """Return the part of a scenario that a strategy may know before the run."""
    return StrategyTask(
        sample_time=scenario.sample_time,
        output_units=_UNITS,
        action_units=_UNITS,
        low=np.array([scenario.low]),
        high=np.array([scenario.high]),
    )


def scenario_setup(scenario: Scenario, strategy: Controller, *, seed: int) -> LoopSetup:
    """Return the setup of one run.

    Two strategies with the same scenario and seed meet the same noise.

    Args:
        scenario: Case of the dataset.
        strategy: Strategy that was built for the task of this scenario.
        seed: Seed of the sensor noise.
    """
    return LoopSetup(
        plant=discretise(linear_plant(scenario.plant), scenario.sample_time),
        initial_state=scenario.plant.initial_state,
        sample_time=scenario.sample_time,
        set_points=scenario.set_points,
        sensor=MeasurementModel(
            units=_UNITS,
            covariance=np.array([[scenario.variance]]),
            delay=scenario.delay,
            frame_id="plant",
            seed=seed,
        ),
        controller=strategy,
        action_units=_UNITS,
        limits=Limits([scenario.low], [scenario.high]),
        fallback=[scenario.fallback],
        disturbances=scenario.disturbances,
    )
